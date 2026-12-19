
import csv
import argparse
import json
import time
import uuid
from pathlib import Path
from datetime import datetime

import duckdb


# --------------------------------------------------
# PROJECT SETTINGS
# --------------------------------------------------

ROOT = Path(__file__).resolve().parents[1]

RAW_DIR = ROOT / "data" / "raw"
DB_FILE = ROOT / "data" / "processed" / "civicpulse.duckdb"
MONTHLY_GLOB = "KJSL_complaints_????_??.csv"

# OPEN CLIENT POINT (Q8, Q16): how to settle a COMP_NO that appears twice.
# The client has not decided yet, so the rule is a named parameter.
#   "keep_first"     interim rule from Q8: of the rows sharing a COMP_NO, the one
#                    from the earliest file/row is loaded; every other row is set
#                    aside (DUPLICATE_IDENTICAL if its values equal the first row,
#                    DUPLICATE_CONFLICT if they differ). No row is dropped.
#   "set_both_aside" proposal in Q16 (not agreed): identical rows, load one; if the
#                    rows differ, set ALL of them aside until the client decides.
# "First" is decided by (source_file, source_row_number), never by load order, so
# loading in a different order, or loading later months, cannot change an earlier
# month's result.
DUPLICATE_RULES = ("keep_first", "set_both_aside")
DUPLICATE_RULE = "keep_first"
DUPLICATE_CODES = ("DUPLICATE_IDENTICAL", "DUPLICATE_CONFLICT")

EXCLUDED_COLUMNS = {"CONSUMER", "MOBILE"}


# --------------------------------------------------
# DATE PARSING
# --------------------------------------------------

def parse_date(value):
    if not value or not value.strip():
        return None

    value = value.strip()

    formats = [
        "%d-%m-%Y %H:%M",
        "%d-%m-%Y %H:%M:%S",
        "%d/%m/%y %I:%M %p",
        "%Y-%m-%dT%H:%M:%S",
        "%Y-%m-%d %H:%M:%S",
    ]

    for fmt in formats:
        try:
            return datetime.strptime(value, fmt)
        except ValueError:
            pass

    try:
        return datetime.fromisoformat(value)
    except ValueError:
        return None


# --------------------------------------------------
# ROW VALIDATION
# --------------------------------------------------

def check_row(row):
    comp_no = (row.get("COMP_NO") or "").strip()
    comp_type = (row.get("COMP_TYPE") or "").strip()
    reg_text = (row.get("REG_DT") or "").strip()
    close_text = (row.get("CLOSE_DT") or "").strip()

    reg_date = parse_date(reg_text)
    close_date = parse_date(close_text)

    # First failing reason is recorded.
    if not comp_no:
        return "MISSING_COMP_NO", "COMP_NO is empty"

    if not reg_text or not comp_type:
        return "MISSING_REQUIRED", "REG_DT or COMP_TYPE is empty"

    if comp_type.upper() == "TEST":
        return "TEST_RECORD", "COMP_TYPE is TEST"

    if comp_type.upper() == "TANKER REQUEST":
        return "TANKER_REQUEST", "Tanker request is excluded from complaints"

    if not reg_date:
        return "BAD_TIMESTAMP", "REG_DT cannot be parsed"

    if close_text and not close_date:
        return "BAD_TIMESTAMP", "CLOSE_DT cannot be parsed"

    if close_date and close_date < reg_date:
        return "CLOSE_BEFORE_REG", "CLOSE_DT is earlier than REG_DT"

    return None, None


# --------------------------------------------------
# LOAD ONE FILE
# --------------------------------------------------

COMPLAINT_COLUMNS = [
    "source_file", "source_row_number", "COMP_NO",
    "REG_DT", "CLOSE_DT", "COMP_TYPE", "ZONE",
    "STATUS", "SOURCE", "LOCALITY", "RESOLVED_DT"
]


COMPLAINT_DDL = """
            source_file VARCHAR,
            source_row_number INTEGER,
            COMP_NO VARCHAR,
            REG_DT VARCHAR,
            CLOSE_DT VARCHAR,
            COMP_TYPE VARCHAR,
            ZONE VARCHAR,
            STATUS VARCHAR,
            SOURCE VARCHAR,
            LOCALITY VARCHAR,
            RESOLVED_DT VARCHAR
"""


def create_tables(con):
    # Rows that passed the row checks, duplicates still included.
    con.execute(f"CREATE TABLE IF NOT EXISTS staged_complaints ({COMPLAINT_DDL})")
    con.execute("""
        CREATE TABLE IF NOT EXISTS loaded_complaints (
            source_file VARCHAR,
            source_row_number INTEGER,
            COMP_NO VARCHAR,
            REG_DT VARCHAR,
            CLOSE_DT VARCHAR,
            COMP_TYPE VARCHAR,
            ZONE VARCHAR,
            STATUS VARCHAR,
            SOURCE VARCHAR,
            LOCALITY VARCHAR,
            RESOLVED_DT VARCHAR
        )
    """)
    con.execute("""
        CREATE TABLE IF NOT EXISTS rejects (
            source_file VARCHAR,
            source_row INTEGER,
            load_id VARCHAR,
            reason_code VARCHAR,
            reason_detail VARCHAR,
            zone_raw VARCHAR,
            comp_type_raw VARCHAR,
            raw_values VARCHAR
        )
    """)
    con.execute("""
        CREATE TABLE IF NOT EXISTS load_run_log (
            run_id BIGINT,
            file_name VARCHAR,
            rows_read INTEGER,
            rows_loaded INTEGER,
            rows_set_aside INTEGER,
            elapsed_seconds DOUBLE,
            run_time TIMESTAMP
        )
    """)


def read_file(path):
    """Read one CSV. Personal columns are dropped before anything else."""
    loaded_rows = []
    rejected_rows = []
    load_id = str(uuid.uuid4())

    with path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        if not reader.fieldnames:
            raise ValueError(f"{path.name} has no headers.")

        for row_number, original_row in enumerate(reader, start=2):
            safe_raw = {
                key: value
                for key, value in original_row.items()
                if key and key.strip().upper() not in EXCLUDED_COLUMNS
            }

            reason_code, reason_detail = check_row(safe_raw)

            comp_no = (safe_raw.get("COMP_NO") or "").strip()
            comp_type = (safe_raw.get("COMP_TYPE") or "").strip()
            zone = (safe_raw.get("ZONE") or "").strip()

            # Blank zones are retained as Unallocated, not rejected.
            if not zone:
                safe_raw["ZONE"] = "Unallocated"

            if reason_code:
                rejected_rows.append([
                    path.name, row_number, load_id, reason_code,
                    reason_detail, zone or None, comp_type or None,
                    json.dumps(safe_raw, ensure_ascii=False),
                ])
            else:
                loaded_rows.append([
                    path.name, row_number, comp_no,
                    safe_raw.get("REG_DT", ""),
                    safe_raw.get("CLOSE_DT", ""),
                    comp_type,
                    safe_raw.get("ZONE", ""),
                    safe_raw.get("STATUS", ""),
                    safe_raw.get("SOURCE", ""),
                    safe_raw.get("LOCALITY", ""),
                    safe_raw.get("RESOLVED_DT", ""),
                ])

    return loaded_rows, rejected_rows


def settle_duplicates(con, duplicate_rule):
    """Rebuild loaded_complaints from staged_complaints and set duplicates aside.

    Derived from the staged rows only, so the result does not depend on the
    order the files were loaded in. Run inside the caller's transaction.
    """
    if duplicate_rule not in DUPLICATE_RULES:
        raise ValueError(f"Unknown duplicate rule: {duplicate_rule}")

    con.execute("DELETE FROM loaded_complaints")
    con.execute(
        "DELETE FROM rejects WHERE reason_code IN (?, ?)", list(DUPLICATE_CODES)
    )

    con.execute(f"""
        CREATE OR REPLACE TEMP TABLE ranked AS
        WITH s AS (
            SELECT *, concat_ws(chr(31), REG_DT, CLOSE_DT, COMP_TYPE, ZONE,
                                STATUS, SOURCE, LOCALITY, RESOLVED_DT) AS sig
            FROM staged_complaints
        )
        SELECT *,
            row_number() OVER w AS rn,
            first_value(sig) OVER w AS first_sig,
            count(DISTINCT sig) OVER (PARTITION BY COMP_NO) AS n_variants
        FROM s
        WINDOW w AS (PARTITION BY COMP_NO ORDER BY source_file, source_row_number)
    """)

    # keep: rows that are loaded. identical: set-aside rows coded as identical.
    if duplicate_rule == "keep_first":
        keep = "rn = 1"
        identical = "sig = first_sig"  # compared row by row with the kept row
    else:  # set_both_aside: one differing row makes the whole group a conflict
        keep = "rn = 1 AND n_variants = 1"
        identical = "n_variants = 1"

    cols = ", ".join(c for c in COMPLAINT_COLUMNS)
    con.execute(f"INSERT INTO loaded_complaints SELECT {cols} FROM ranked WHERE {keep}")

    con.execute(f"""
        INSERT INTO rejects
        SELECT source_file, source_row_number, ?,
            CASE WHEN {identical}
                 THEN 'DUPLICATE_IDENTICAL' ELSE 'DUPLICATE_CONFLICT' END,
            CASE WHEN {identical}
                 THEN 'Same COMP_NO and identical values as the row kept'
                 ELSE 'Same COMP_NO but different values (rule: ' || ? || ')' END,
            ZONE, COMP_TYPE,
            to_json({{'COMP_NO': COMP_NO, 'REG_DT': REG_DT, 'CLOSE_DT': CLOSE_DT,
                     'COMP_TYPE': COMP_TYPE, 'ZONE': ZONE, 'STATUS': STATUS,
                     'SOURCE': SOURCE, 'LOCALITY': LOCALITY,
                     'RESOLVED_DT': RESOLVED_DT}})
        FROM ranked WHERE NOT ({keep})
    """, ["duplicates:" + duplicate_rule, duplicate_rule])

    # The run log now reports the settled counts for every file loaded so far.
    con.execute("""
        UPDATE load_run_log SET
            rows_loaded = (SELECT count(*) FROM loaded_complaints l
                           WHERE l.source_file = load_run_log.file_name),
            rows_set_aside = (SELECT count(*) FROM rejects r
                              WHERE r.source_file = load_run_log.file_name)
    """)
    bad = con.execute(
        "SELECT file_name FROM load_run_log "
        "WHERE rows_read <> rows_loaded + rows_set_aside"
    ).fetchall()
    if bad:
        raise RuntimeError(f"Row reconciliation failed for {bad}")


def load_file(con, path, duplicate_rule=DUPLICATE_RULE):
    """Load one monthly file. Loading the same file again replaces it.

    Delete, insert and run-log entry happen in one transaction, so a failed
    load leaves the database as it was. Returns (read, loaded, rejected).
    """
    start = time.time()
    loaded_rows, rejected_rows = read_file(path)

    rows_loaded = len(loaded_rows)
    rows_rejected = len(rejected_rows)
    rows_read = rows_loaded + rows_rejected

    con.execute("BEGIN TRANSACTION")
    try:
        for table in ("staged_complaints", "rejects"):
            con.execute(f"DELETE FROM {table} WHERE source_file = ?", [path.name])
        # One run-log entry per file: a reload replaces the old entry.
        con.execute("DELETE FROM load_run_log WHERE file_name = ?", [path.name])

        # executemany refuses an empty list (a file with no rejects, say)
        if loaded_rows:
            con.executemany(
                "INSERT INTO staged_complaints VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                loaded_rows,
            )
        if rejected_rows:
            con.executemany(
                "INSERT INTO rejects VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                rejected_rows,
            )
        con.execute("""
            INSERT INTO load_run_log
            SELECT COALESCE(MAX(run_id), 0) + 1, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP
            FROM load_run_log
        """, [path.name, rows_read, rows_loaded, rows_rejected,
              time.time() - start])
        settle_duplicates(con, duplicate_rule)
        con.execute("COMMIT")
    except Exception:
        con.execute("ROLLBACK")
        raise

    return con.execute(
        "SELECT rows_read, rows_loaded, rows_set_aside "
        "FROM load_run_log WHERE file_name = ?", [path.name]
    ).fetchone()


def find_monthly_files(raw_dir, reverse=False):
    return sorted(raw_dir.glob(MONTHLY_GLOB), reverse=reverse)


def load_all(db_file, raw_dir, reverse=False, duplicate_rule=DUPLICATE_RULE):
    files = find_monthly_files(raw_dir, reverse)
    if not files:
        raise FileNotFoundError(f"No monthly files in {raw_dir}")

    db_file.parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(db_file))
    try:
        create_tables(con)
        for path in files:
            read, loaded, rejected = load_file(con, path, duplicate_rule)
            print(f"{path.name}: read {read} = loaded {loaded} + rejected {rejected}")
    finally:
        con.close()


def main():
    parser = argparse.ArgumentParser(description="Load monthly complaint files.")
    parser.add_argument("--raw-dir", type=Path, default=RAW_DIR)
    parser.add_argument("--db", type=Path, default=DB_FILE)
    parser.add_argument("--reverse", action="store_true",
                        help="load files from the latest month to the earliest")
    parser.add_argument("--duplicate-rule", choices=DUPLICATE_RULES,
                        default=DUPLICATE_RULE,
                        help="open client point Q8/Q16, see DUPLICATE_RULES")
    args = parser.parse_args()
    load_all(args.db, args.raw_dir, args.reverse, args.duplicate_rule)


if __name__ == "__main__":
    main()

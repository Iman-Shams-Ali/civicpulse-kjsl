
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


def create_tables(con):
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


def load_file(con, path):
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
        for table in ("loaded_complaints", "rejects"):
            con.execute(f"DELETE FROM {table} WHERE source_file = ?", [path.name])
        # One run-log entry per file: a reload replaces the old entry.
        con.execute("DELETE FROM load_run_log WHERE file_name = ?", [path.name])

        con.executemany(
            "INSERT INTO loaded_complaints VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            loaded_rows,
        )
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
        con.execute("COMMIT")
    except Exception:
        con.execute("ROLLBACK")
        raise

    return rows_read, rows_loaded, rows_rejected


def find_monthly_files(raw_dir, reverse=False):
    return sorted(raw_dir.glob(MONTHLY_GLOB), reverse=reverse)


def load_all(db_file, raw_dir, reverse=False):
    files = find_monthly_files(raw_dir, reverse)
    if not files:
        raise FileNotFoundError(f"No monthly files in {raw_dir}")

    db_file.parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(db_file))
    try:
        create_tables(con)
        for path in files:
            read, loaded, rejected = load_file(con, path)
            print(f"{path.name}: read {read} = loaded {loaded} + rejected {rejected}")
    finally:
        con.close()


def main():
    parser = argparse.ArgumentParser(description="Load monthly complaint files.")
    parser.add_argument("--raw-dir", type=Path, default=RAW_DIR)
    parser.add_argument("--db", type=Path, default=DB_FILE)
    parser.add_argument("--reverse", action="store_true",
                        help="load files from the latest month to the earliest")
    args = parser.parse_args()
    load_all(args.db, args.raw_dir, args.reverse)


if __name__ == "__main__":
    main()

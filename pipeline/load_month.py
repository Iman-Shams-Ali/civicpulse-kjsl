
import csv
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

RAW_FILE = ROOT / "data" / "raw" / "KJSL_complaints_2025_11.csv"
DB_DIR = ROOT / "data" / "processed"
DB_FILE = DB_DIR / "civicpulse.duckdb"

DB_DIR.mkdir(parents=True, exist_ok=True)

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
# MAIN LOAD
# --------------------------------------------------

def main():
    start = time.time()
    load_id = str(uuid.uuid4())

    if not RAW_FILE.exists():
        raise FileNotFoundError(f"Source file not found: {RAW_FILE}")

    loaded_rows = []
    rejected_rows = []

    with RAW_FILE.open(
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        reader = csv.DictReader(file)
        original_columns = reader.fieldnames or []

        if not original_columns:
            raise ValueError("Source file has no headers.")

        for row_number, original_row in enumerate(reader, start=2):

            # Remove personal information before any database write.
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
                rejected_rows.append({
                    "source_file": RAW_FILE.name,
                    "source_row": row_number,
                    "load_id": load_id,
                    "reason_code": reason_code,
                    "reason_detail": reason_detail,
                    "zone_raw": zone or None,
                    "comp_type_raw": comp_type or None,
                    "raw_values": json.dumps(
                        safe_raw,
                        ensure_ascii=False
                    )
                })

            else:
                loaded_rows.append({
                    "source_file": RAW_FILE.name,
                    "source_row_number": row_number,
                    "COMP_NO": comp_no,
                    "REG_DT": safe_raw.get("REG_DT", ""),
                    "CLOSE_DT": safe_raw.get("CLOSE_DT", ""),
                    "COMP_TYPE": comp_type,
                    "ZONE": safe_raw.get("ZONE", ""),
                    "STATUS": safe_raw.get("STATUS", ""),
                    "SOURCE": safe_raw.get("SOURCE", ""),
                    "LOCALITY": safe_raw.get("LOCALITY", ""),
                    "RESOLVED_DT": safe_raw.get("RESOLVED_DT", "")
                })

    rows_read = len(loaded_rows) + len(rejected_rows)
    rows_loaded = len(loaded_rows)
    rows_rejected = len(rejected_rows)

    if rows_read != rows_loaded + rows_rejected:
        raise RuntimeError("Row reconciliation failed.")

    con = duckdb.connect(str(DB_FILE))

    try:
        con.execute("BEGIN TRANSACTION")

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

        # Replace this month's previous load safely.
        con.execute(
            "DELETE FROM loaded_complaints WHERE source_file = ?",
            [RAW_FILE.name]
        )

        con.execute(
            "DELETE FROM rejects WHERE source_file = ?",
            [RAW_FILE.name]
        )

        complaint_columns = [
            "source_file", "source_row_number", "COMP_NO",
            "REG_DT", "CLOSE_DT", "COMP_TYPE", "ZONE",
            "STATUS", "SOURCE", "LOCALITY", "RESOLVED_DT"
        ]

        for record in loaded_rows:
            con.execute(
                """
                INSERT INTO loaded_complaints
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                [record.get(column, "") for column in complaint_columns]
            )

        for record in rejected_rows:
            con.execute(
                """
                INSERT INTO rejects
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                [
                    record["source_file"],
                    record["source_row"],
                    record["load_id"],
                    record["reason_code"],
                    record["reason_detail"],
                    record["zone_raw"],
                    record["comp_type_raw"],
                    record["raw_values"]
                ]
            )

        elapsed = time.time() - start

        con.execute("""
            INSERT INTO load_run_log
            SELECT
                COALESCE(MAX(run_id), 0) + 1,
                ?, ?, ?, ?, ?, CURRENT_TIMESTAMP
            FROM load_run_log
        """, [
            RAW_FILE.name,
            rows_read,
            rows_loaded,
            rows_rejected,
            elapsed
        ])

        con.execute("COMMIT")

    except Exception:
        con.execute("ROLLBACK")
        raise

    finally:
        con.close()

    print("\nCIVICPULSE NOVEMBER 2025 LOAD")
    print("-" * 50)
    print(f"Rows read:       {rows_read}")
    print(f"Rows loaded:     {rows_loaded}")
    print(f"Rows rejected:   {rows_rejected}")
    print(f"Reconciliation:  {rows_loaded} + {rows_rejected} = {rows_read}")
    print(f"Load ID:         {load_id}")
    print(f"Time taken:      {elapsed:.2f} seconds")
    print(f"Database:        {DB_FILE}")
    print("\nLoad completed successfully.")


if __name__ == "__main__":
    main()

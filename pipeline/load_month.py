import csv
import time
from pathlib import Path
from datetime import datetime

import duckdb

# Project paths
ROOT = Path(__file__).resolve().parents[1]
RAW_FILE = ROOT / "data" / "raw" / "KJSL_complaints_2025_11.csv"
DB_DIR = ROOT / "data" / "processed"
DB_FILE = DB_DIR / "civicpulse.duckdb"

DB_DIR.mkdir(parents=True, exist_ok=True)

# Personal information must not enter the database
EXCLUDED_COLUMNS = {"CONSUMER", "MOBILE"}

def parse_date(value):
    """Parse the date formats observed in the source files."""
    if not value or not value.strip():
        return None

    value = value.strip()
    formats = [
        "%d-%m-%Y %H:%M",
        "%d/%m/%y %I:%M %p",
        "%Y-%m-%dT%H:%M:%S",
        "%Y-%m-%d %H:%M:%S",
        "%d-%m-%Y %H:%M:%S",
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


def main():
    start = time.time()

    if not RAW_FILE.exists():
        raise FileNotFoundError(f"Source file not found: {RAW_FILE}")

    loaded_rows = []
    set_aside_rows = []

    with RAW_FILE.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        original_columns = reader.fieldnames or []

        if not original_columns:
            raise ValueError("The source file has no column headers.")

        columns = [
            c for c in original_columns
            if c.strip().upper() not in EXCLUDED_COLUMNS
        ]

        for row_number, row in enumerate(reader, start=2):
            record = {
                c: (row.get(c) or "").strip()
                for c in columns
            }

            comp_no = record.get("COMP_NO", "").strip()
            comp_type = record.get("COMP_TYPE", "").strip().upper()
            reg_text = record.get("REG_DT", "")
            close_text = record.get("CLOSE_DT", "")

            reg_date = parse_date(reg_text)
            close_date = parse_date(close_text)

            reason = None

            if not comp_no:
                reason = "MISSING_COMP_NO"
            elif comp_type == "TEST":
                reason = "TEST_RECORD"
            elif not reg_date:
                reason = "INVALID_REG_DATE"
            elif close_text and not close_date:
                reason = "INVALID_CLOSE_DATE"
            elif close_date and reg_date and close_date < reg_date:
                reason = "CLOSE_BEFORE_REG"

            record["source_file"] = RAW_FILE.name
            record["source_row_number"] = row_number

            if reason:
                set_aside_rows.append({
                    "source_file": RAW_FILE.name,
                    "source_row_number": row_number,
                    "comp_no": comp_no,
                    "reason_code": reason
                })
            else:
                loaded_rows.append(record)

    rows_read = len(loaded_rows) + len(set_aside_rows)
    rows_loaded = len(loaded_rows)
    rows_set_aside = len(set_aside_rows)

    if rows_read != rows_loaded + rows_set_aside:
        raise RuntimeError("Row reconciliation failed.")

    con = duckdb.connect(str(DB_FILE))

    # Create tables if they do not already exist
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
        CREATE TABLE IF NOT EXISTS set_aside_records (
            source_file VARCHAR,
            source_row_number INTEGER,
            comp_no VARCHAR,
            reason_code VARCHAR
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

    # Make reloading this month idempotent
    con.execute(
        "DELETE FROM loaded_complaints WHERE source_file = ?",
        [RAW_FILE.name]
    )
    con.execute(
        "DELETE FROM set_aside_records WHERE source_file = ?",
        [RAW_FILE.name]
    )

    complaint_columns = [
        "source_file", "source_row_number", "COMP_NO", "REG_DT",
        "CLOSE_DT", "COMP_TYPE", "ZONE", "STATUS", "SOURCE",
        "LOCALITY", "RESOLVED_DT"
    ]

    for record in loaded_rows:
        values = [record.get(c, "") for c in complaint_columns]
        con.execute(
            "INSERT INTO loaded_complaints VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            values
        )

    for record in set_aside_rows:
        con.execute(
            "INSERT INTO set_aside_records VALUES (?, ?, ?, ?)",
            [
                record["source_file"],
                record["source_row_number"],
                record["comp_no"],
                record["reason_code"]
            ]
        )

    elapsed = time.time() - start

    con.execute("""
        INSERT INTO load_run_log
        SELECT
            COALESCE(MAX(run_id), 0) + 1,
            ?, ?, ?, ?, ?, current_timestamp
        FROM load_run_log
    """, [
        RAW_FILE.name,
        rows_read,
        rows_loaded,
        rows_set_aside,
        elapsed
    ])

    con.close()

    print("\nCIVICPULSE NOVEMBER 2025 LOAD")
    print("-" * 45)
    print(f"Rows read:       {rows_read}")
    print(f"Rows loaded:     {rows_loaded}")
    print(f"Rows set aside:  {rows_set_aside}")
    print(f"Reconciliation:  {rows_loaded + rows_set_aside} = {rows_read}")
    print(f"Time taken:      {elapsed:.2f} seconds")
    print(f"Database:        {DB_FILE}")
    print("\nLoad completed.")


if __name__ == "__main__":
    main()
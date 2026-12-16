
from pathlib import Path
import polars as pl

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"
OUTPUT_DIR = PROJECT_ROOT / "data" / "processed"

audit_rows = []

monthly_files = sorted(
    file for file in RAW_DIR.glob("KJSL_complaints_*.csv")
    if file.stem[-7:-3].isdigit()
    and file.stem[-2:].isdigit()
)

for file in monthly_files:
    df = pl.read_csv(
        file,
        infer_schema_length=10000,
        null_values=["", "N/A", "NA", "NULL", "null"]
    )

    if "COMP_NO" not in df.columns:
        continue

    # Exclude blank complaint references from duplicate grouping
    valid = df.filter(
        pl.col("COMP_NO").is_not_null()
        & (pl.col("COMP_NO").cast(pl.String).str.strip_chars() != "")
    )

    duplicates = (
        valid.group_by("COMP_NO")
        .agg(
            pl.len().alias("occurrences"),
            pl.col("SOURCE").n_unique().alias("source_count"),
            pl.col("COMP_TYPE").n_unique().alias("type_count"),
            pl.col("ZONE").n_unique().alias("zone_count"),
            pl.col("REG_DT").n_unique().alias("registration_date_count"),
            pl.col("STATUS").n_unique().alias("status_count")
        )
        .filter(pl.col("occurrences") > 1)
        .sort("occurrences", descending=True)
    )

    for row in duplicates.iter_rows(named=True):
        audit_rows.append({
            "file_name": file.name,
            "complaint_reference": str(row["COMP_NO"]),
            "occurrences": row["occurrences"],
            "source_count": row["source_count"],
            "type_count": row["type_count"],
            "zone_count": row["zone_count"],
            "registration_date_count": row["registration_date_count"],
            "status_count": row["status_count"]
        })

if audit_rows:
    result = pl.DataFrame(audit_rows)
    result.write_csv(OUTPUT_DIR / "duplicate_complaint_audit.csv")

    print("DUPLICATE INVESTIGATION COMPLETED")
    print(f"Duplicate complaint groups: {result.height}")
    print(f"Audit saved: {OUTPUT_DIR / 'duplicate_complaint_audit.csv'}")
else:
    print("No repeated complaint references found.")

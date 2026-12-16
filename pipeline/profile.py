
import csv
from pathlib import Path

import polars as pl

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"
OUTPUT_DIR = PROJECT_ROOT / "data" / "processed"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

monthly_files = sorted(
    file for file in RAW_DIR.glob("KJSL_complaints_*.csv")
    if file.stem[-7:-3].isdigit()
    and file.stem[-2:].isdigit()
)

profile_rows = []
category_rows = []
duplicate_rows = []

print("CivicPulse KJSL DATA PROFILING")
print("=" * 60)

for file in monthly_files:
    df = pl.read_csv(
        file,
        infer_schema_length=10000,
        null_values=["", "N/A", "NA", "NULL", "null"]
    )

    print(f"\n{file.name}: {df.height} rows, {df.width} columns")

    # Missing-value counts by column
    for column in df.columns:
        profile_rows.append({
            "file_name": file.name,
            "column_name": column,
            "row_count": df.height,
            "missing_count": df[column].null_count()
        })

    # Category, zone and status counts
    for column in ["COMP_TYPE", "ZONE", "STATUS"]:
        if column in df.columns:
            counts = (
                df.group_by(column)
                .len()
                .sort("len", descending=True)
            )

            for row in counts.iter_rows(named=True):
                category_rows.append({
                    "file_name": file.name,
                    "field": column,
                    "value": str(row[column]),
                    "record_count": row["len"]
                })

    # Duplicate complaint reference check
    if "COMP_NO" in df.columns:
        duplicate_count = (
            df.height - df["COMP_NO"].n_unique()
        )

        duplicate_rows.append({
            "file_name": file.name,
            "total_rows": df.height,
            "duplicate_comp_no_count": duplicate_count
        })

# Save reports
pl.DataFrame(profile_rows).write_csv(
    OUTPUT_DIR / "column_missing_profile.csv"
)

pl.DataFrame(category_rows).write_csv(
    OUTPUT_DIR / "category_zone_status_profile.csv"
)

pl.DataFrame(duplicate_rows).write_csv(
    OUTPUT_DIR / "duplicate_reference_profile.csv"
)

print("\n" + "=" * 60)
print("DATA PROFILING COMPLETED")
print("Reports saved in data/processed/")
print(f"Monthly files profiled: {len(monthly_files)}")


import csv
from pathlib import Path

# Locate the project and source folders
PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw"
OUTPUT_DIR = PROJECT_ROOT / "data" / "processed"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Expected number of complaint records from the initial inventory
EXPECTED_TOTAL = 31845

# Find monthly complaint files only (exclude the targets file)
files = sorted(
    file for file in RAW_DIR.glob("KJSL_complaints_*.csv")
    if file.stem[-7:-3].isdigit()
    and file.stem[-2:].isdigit()
)

results = []
grand_total = 0

print("CIVICPULSE KJSL - ROW RECONCILIATION")
print("-" * 65)

for file in files:
    with file.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f)
        header = next(reader, None)
        row_count = sum(1 for row in reader)

    grand_total += row_count

    results.append({
        "file_name": file.name,
        "source_rows": row_count,
        "status": "COUNTED" if header else "EMPTY_FILE"
    })

    print(f"{file.name}: {row_count} rows")

# Check the overall source record count
total_status = (
    "MATCH" if grand_total == EXPECTED_TOTAL else "REVIEW"
)

print("-" * 65)
print(f"Monthly files found: {len(files)}")
print(f"Total source rows: {grand_total}")
print(f"Expected source rows: {EXPECTED_TOTAL}")
print(f"Reconciliation status: {total_status}")

# Save the file-level reconciliation report
report_path = OUTPUT_DIR / "row_reconciliation.csv"

with report_path.open("w", encoding="utf-8", newline="") as f:
    writer = csv.DictWriter(
        f,
        fieldnames=["file_name", "source_rows", "status"]
    )
    writer.writeheader()
    writer.writerows(results)

print(f"\nReport saved to: {report_path}")

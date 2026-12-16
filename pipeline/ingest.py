
import csv
from pathlib import Path
import re


PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

MONTHLY_PATTERN = re.compile(
    r"KJSL_complaints_\d{4}_\d{2}\.csv$"
)


def inspect_csv(file_path):
    """Inspect a CSV file without changing the original."""

    try:
        with file_path.open(
            "r",
            encoding="utf-8-sig",
            newline=""
        ) as file:

            reader = csv.reader(file)

            headers = next(reader, None)

            if not headers:
                return {
                    "file_name": file_path.name,
                    "file_type": "unknown",
                    "data_rows": 0,
                    "column_count": 0,
                    "columns": "",
                    "status": "EMPTY_OR_MISSING_HEADER"
                }

            row_count = sum(1 for row in reader)

            if file_path.name == "KJSL_complaints_targets.csv":
                file_type = "targets"
            elif MONTHLY_PATTERN.fullmatch(file_path.name):
                file_type = "monthly_complaints"
            else:
                file_type = "unexpected"

            return {
                "file_name": file_path.name,
                "file_type": file_type,
                "data_rows": row_count,
                "column_count": len(headers),
                "columns": " | ".join(headers),
                "status": "OK"
            }

    except Exception as error:
        return {
            "file_name": file_path.name,
            "file_type": "unknown",
            "data_rows": 0,
            "column_count": 0,
            "columns": "",
            "status": f"ERROR: {error}"
        }


def main():
    print("CivicPulse KJSL Loader started.")

    if not RAW_DIR.exists():
        raise FileNotFoundError(
            f"Raw data folder not found: {RAW_DIR}"
        )

    csv_files = sorted(RAW_DIR.glob("*.csv"))

    if not csv_files:
        raise FileNotFoundError(
            "No CSV files found in data/raw."
        )

    inventory = [
        inspect_csv(file_path)
        for file_path in csv_files
    ]

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    report_path = PROCESSED_DIR / "source_inventory.csv"

    fieldnames = [
        "file_name",
        "file_type",
        "data_rows",
        "column_count",
        "columns",
        "status"
    ]

    with report_path.open(
        "w",
        encoding="utf-8-sig",
        newline=""
    ) as report:

        writer = csv.DictWriter(
            report,
            fieldnames=fieldnames
        )

        writer.writeheader()
        writer.writerows(inventory)

    monthly_files = [
        item for item in inventory
        if item["file_type"] == "monthly_complaints"
    ]

    target_files = [
        item for item in inventory
        if item["file_type"] == "targets"
    ]

    successful_files = [
        item for item in inventory
        if item["status"] == "OK"
    ]

    print("\nSOURCE FILE INVENTORY")
    print("-" * 60)

    for item in inventory:
        print(
            f'{item["file_name"]}: '
            f'{item["data_rows"]} rows | '
            f'{item["column_count"]} columns | '
            f'{item["status"]}'
        )

    print("-" * 60)
    print(f"CSV files discovered: {len(csv_files)}")
    print(f"Monthly complaint files: {len(monthly_files)}")
    print(f"Targets files: {len(target_files)}")
    print(f"Successfully inspected: {len(successful_files)}")

    if len(monthly_files) != 12:
        print("WARNING: Expected 12 monthly complaint files.")

    if len(target_files) != 1:
        print("WARNING: Expected exactly one targets file.")

    monthly_headers = [
        item["columns"]
        for item in monthly_files
        if item["status"] == "OK"
    ]

    if monthly_headers:
        if len(set(monthly_headers)) == 1:
            print("Monthly column structures: CONSISTENT")
        else:
            print("Monthly column structures: DIFFERENT")
            print("Further schema investigation is required.")

    if len(successful_files) != len(csv_files):
        print("WARNING: Some files need investigation.")

    print(f"\nInventory report saved to: {report_path}")
    print("\nLoader inspection completed.")


if __name__ == "__main__":
    main()

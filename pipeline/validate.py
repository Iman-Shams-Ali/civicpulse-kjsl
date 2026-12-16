
from datetime import datetime


def parse_timestamp(value):
    """Parse supported KJSL date formats."""
    if not value or not value.strip():
        return None

    value = value.strip()

    formats = [
        "%d-%m-%Y %H:%M",
        "%d/%m/%y %I:%M %p",
        "%Y-%m-%dT%H:%M:%S",
        "%Y-%m-%d %H:%M:%S",
        "%d-%m-%Y %H:%M:%S",
        "%Y-%m-%d",
    ]

    for fmt in formats:
        try:
            return datetime.strptime(value, fmt)
        except ValueError:
            continue

    try:
        return datetime.fromisoformat(value)
    except ValueError:
        return None


def validate_basic_record(record):
    """
    Perform the first basic KJSL validation checks.

    Returns the first applicable reason code,
    or None when these basic checks pass.
    """

    comp_no = (record.get("COMP_NO") or "").strip()
    reg_dt = (record.get("REG_DT") or "").strip()
    zone = (record.get("ZONE") or "").strip()
    comp_type = (record.get("COMP_TYPE") or "").strip()

    # 1. Complaint number must exist
    if not comp_no:
        return "MISSING_COMP_NO"

    # 2. Required fields must exist
    if not reg_dt or not zone or not comp_type:
        return "MISSING_REQUIRED"

    # 3. Registration timestamp must be valid
    if parse_timestamp(reg_dt) is None:
        return "BAD_TIMESTAMP"

    return None

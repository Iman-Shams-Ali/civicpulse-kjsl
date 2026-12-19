"""Row checks for the KJSL complaint files.

Each check is defined here once. A row gets the first code it fails; rows are
never changed or dropped here.
"""
from datetime import datetime

DATE_FORMATS = [
    "%d-%m-%Y %H:%M",
    "%d-%m-%Y %H:%M:%S",
    "%d/%m/%y %I:%M %p",
    "%Y-%m-%dT%H:%M:%S",
    "%Y-%m-%d %H:%M:%S",
    "%Y-%m-%d",
]


def parse_timestamp(value):
    """Parse supported KJSL date formats. Returns None if none of them fits."""
    if not value or not value.strip():
        return None

    value = value.strip()

    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(value, fmt)
        except ValueError:
            continue

    try:
        return datetime.fromisoformat(value)
    except ValueError:
        return None


def validate_basic_record(record):
    """Return the first applicable reason code, or None if the row passes.

    A blank ZONE is not a failure: BRD rule 5 counts it as "Unallocated".
    """
    comp_no = (record.get("COMP_NO") or "").strip()
    comp_type = (record.get("COMP_TYPE") or "").strip().upper()
    reg_text = (record.get("REG_DT") or "").strip()
    close_text = (record.get("CLOSE_DT") or "").strip()

    if not comp_no:
        return "MISSING_COMP_NO"

    if not reg_text or not comp_type:
        return "MISSING_REQUIRED"

    if comp_type == "TEST":
        return "TEST_RECORD"

    # Not a complaint (Q11); kept with its own code so it can be counted by zone.
    if comp_type == "TANKER REQUEST":
        return "TANKER_REQUEST"

    registered = parse_timestamp(reg_text)
    if registered is None:
        return "BAD_TIMESTAMP"

    if close_text:
        closed = parse_timestamp(close_text)
        if closed is None:
            return "BAD_TIMESTAMP"
        if closed < registered:
            return "CLOSE_BEFORE_REG"

    return None

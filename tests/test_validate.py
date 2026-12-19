import unittest

from pipeline.validate import validate_basic_record


def record(**changes):
    """A synthetic row that passes every check, with the given fields replaced."""
    row = {
        "COMP_NO": "SYN001",
        "REG_DT": "05-11-2025 10:30",
        "CLOSE_DT": "06-11-2025 10:30",
        "ZONE": "Zone 1",
        "COMP_TYPE": "LEAKAGE",
    }
    row.update(changes)
    return row


class TestBasicValidation(unittest.TestCase):

    def check(self, expected, **changes):
        self.assertEqual(validate_basic_record(record(**changes)), expected)

    def test_valid_record(self):
        self.check(None)

    def test_missing_complaint_number(self):
        self.check("MISSING_COMP_NO", COMP_NO="")

    def test_missing_registration_date(self):
        self.check("MISSING_REQUIRED", REG_DT="")

    def test_blank_zone_passes(self):
        self.check(None, ZONE="")

    def test_test_row(self):
        self.check("TEST_RECORD", COMP_TYPE="TEST")

    def test_tanker_request(self):
        self.check("TANKER_REQUEST", COMP_TYPE="TANKER REQUEST")

    def test_invalid_registration_date(self):
        self.check("BAD_TIMESTAMP", REG_DT="invalid-date")

    def test_invalid_close_date(self):
        self.check("BAD_TIMESTAMP", CLOSE_DT="invalid-date")

    def test_open_complaint_passes(self):
        self.check(None, CLOSE_DT="")

    def test_closed_before_registered(self):
        self.check("CLOSE_BEFORE_REG", CLOSE_DT="04-11-2025 10:30")


if __name__ == "__main__":
    unittest.main()

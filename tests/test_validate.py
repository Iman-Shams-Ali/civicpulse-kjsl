import unittest

from pipeline.validate import validate_basic_record


class TestBasicValidation(unittest.TestCase):

    def test_missing_complaint_number(self):
        record = {
            "COMP_NO": "",
            "REG_DT": "05-11-2025 10:30",
            "ZONE": "Zone 1",
            "COMP_TYPE": "Leak Repair"
        }
        self.assertEqual(
            validate_basic_record(record),
            "MISSING_COMP_NO"
        )

    def test_missing_registration_date(self):
        record = {
            "COMP_NO": "TEST001",
            "REG_DT": "",
            "ZONE": "Zone 1",
            "COMP_TYPE": "Leak Repair"
        }
        self.assertEqual(
            validate_basic_record(record),
            "MISSING_REQUIRED"
        )

    def test_invalid_registration_date(self):
        record = {
            "COMP_NO": "TEST002",
            "REG_DT": "invalid-date",
            "ZONE": "Zone 1",
            "COMP_TYPE": "Leak Repair"
        }
        self.assertEqual(
            validate_basic_record(record),
            "BAD_TIMESTAMP"
        )

    def test_valid_record(self):
        record = {
            "COMP_NO": "TEST003",
            "REG_DT": "05-11-2025 10:30",
            "ZONE": "Zone 1",
            "COMP_TYPE": "Leak Repair"
        }
        self.assertIsNone(validate_basic_record(record))


if __name__ == "__main__":
    unittest.main()

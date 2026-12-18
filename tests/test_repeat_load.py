"""Repeat-load test: loading the same month twice must not change any row count.

Uses the team's loader (pipeline/load_month.py) on one small synthetic month.
No real data, no real names or phone numbers. Run with:

    python -m pytest tests/test_repeat_load.py -s -q
"""
import sys
from pathlib import Path

import duckdb
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pipeline"))
import load_month  # noqa: E402

HEADER = "COMP_NO,REG_DT,CLOSE_DT,COMP_TYPE,ZONE,STATUS,SOURCE,CONSUMER,MOBILE,LOCALITY,RESOLVED_DT\n"
MONTH_FILE = "KJSL_complaints_2025_11.csv"


def row(no, reg="01-11-2025 10:00", close="02-11-2025 10:00",
        kind="LEAKAGE", zone="Zone 1"):
    return f"{no},{reg},{close},{kind},{zone},Closed,Phone,Name X,9000000000,Loc,\n"


@pytest.fixture
def raw_dir(tmp_path):
    d = tmp_path / "raw"
    d.mkdir()
    rows = [
        row("R1"),
        row("R2", kind="NO WATER", zone="Zone 2"),
        row("R3", zone=""),                               # blank zone
        row("R4", close="01-11-2025 09:00"),              # closed before registered
        row("R5", kind="TANKER REQUEST"),                 # not a complaint
    ]
    (d / MONTH_FILE).write_text(HEADER + "".join(rows))
    return d


def table_counts(db):
    """Row count of every table in the database."""
    con = duckdb.connect(str(db), read_only=True)
    names = [
        r[0]
        for r in con.execute(
            "SELECT table_name FROM information_schema.tables WHERE table_type = 'BASE TABLE'"
        ).fetchall()
    ]
    counts = {n: con.execute(f'SELECT COUNT(*) FROM "{n}"').fetchone()[0] for n in names}
    con.close()
    return counts


def test_loading_same_month_twice_leaves_row_counts_unchanged(raw_dir, tmp_path):
    db = tmp_path / "repeat.duckdb"

    load_month.load_all(db, raw_dir)
    first = table_counts(db)
    assert sum(first.values()) > 0, f"Nothing was loaded: {first}"

    load_month.load_all(db, raw_dir)
    second = table_counts(db)

    print(f"\nRow counts after first load : {first}")
    print(f"Row counts after second load: {second}")
    assert first == second

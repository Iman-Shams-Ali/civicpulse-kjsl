"""Tests for loading several monthly files. All data here is synthetic."""
import sys
from pathlib import Path

import duckdb
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pipeline"))
import load_month  # noqa: E402

HEADER = "COMP_NO,REG_DT,CLOSE_DT,COMP_TYPE,ZONE,STATUS,SOURCE,CONSUMER,MOBILE,LOCALITY,RESOLVED_DT\n"


def row(no, reg="01-11-2025 10:00", close="02-11-2025 10:00",
        kind="LEAKAGE", zone="Zone 1"):
    return f"{no},{reg},{close},{kind},{zone},Closed,Phone,Name X,9000000000,Loc,\n"


@pytest.fixture
def raw_dir(tmp_path):
    d = tmp_path / "raw"
    d.mkdir()
    months = {
        "2025_11": [row("A1"), row("A2", kind="TEST"), row("A3", zone="")],
        "2025_12": [row("B1"), row("B2", close="01-11-2025 09:00")],
        "2026_01": [row("C1"), row("C2", kind="TANKER REQUEST"), row("C3")],
    }
    for month, rows in months.items():
        (d / f"KJSL_complaints_{month}.csv").write_text(HEADER + "".join(rows))
    (d / "KJSL_complaints_targets.csv").write_text("COMP_TYPE,TIME_ALLOWED_HRS,CLOCK\n")
    return d


def run_log(db):
    con = duckdb.connect(str(db))
    rows = con.sql(
        "SELECT file_name, rows_read, rows_loaded, rows_set_aside "
        "FROM load_run_log ORDER BY file_name"
    ).fetchall()
    con.close()
    return rows


def test_targets_file_is_not_loaded(raw_dir):
    names = [p.name for p in load_month.find_monthly_files(raw_dir)]
    assert len(names) == 3 and "KJSL_complaints_targets.csv" not in names


def test_each_month_once_and_rows_reconcile(raw_dir, tmp_path):
    db = tmp_path / "t.duckdb"
    load_month.load_all(db, raw_dir)
    log = run_log(db)
    assert [r[0] for r in log] == [
        "KJSL_complaints_2025_11.csv",
        "KJSL_complaints_2025_12.csv",
        "KJSL_complaints_2026_01.csv",
    ]
    for _, read, loaded, set_aside in log:
        assert read == loaded + set_aside


def test_reverse_order_gives_same_counts(raw_dir, tmp_path):
    forward, backward = tmp_path / "f.duckdb", tmp_path / "b.duckdb"
    load_month.load_all(forward, raw_dir)
    load_month.load_all(backward, raw_dir, reverse=True)
    assert run_log(forward) == run_log(backward)


def test_loading_twice_changes_nothing(raw_dir, tmp_path):
    db = tmp_path / "t.duckdb"
    load_month.load_all(db, raw_dir)
    first = run_log(db)
    load_month.load_all(db, raw_dir)
    assert run_log(db) == first
    con = duckdb.connect(str(db))
    assert con.execute("SELECT count(*) FROM loaded_complaints").fetchone()[0] == 5
    assert con.execute("SELECT count(*) FROM rejects").fetchone()[0] == 3


def test_no_personal_data_in_database(raw_dir, tmp_path):
    db = tmp_path / "t.duckdb"
    load_month.load_all(db, raw_dir)
    con = duckdb.connect(str(db))
    for table in ("loaded_complaints", "rejects"):
        text = str(con.sql(f"SELECT * FROM {table}").fetchall())
        assert "Name X" not in text and "9000000000" not in text


def test_blank_zone_becomes_unallocated(raw_dir, tmp_path):
    db = tmp_path / "t.duckdb"
    load_month.load_all(db, raw_dir)
    con = duckdb.connect(str(db))
    zone = con.execute("SELECT ZONE FROM loaded_complaints WHERE COMP_NO = 'A3'").fetchone()[0]
    assert zone == "Unallocated"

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


# ---- duplicates: open client point Q8 / Q16, so the rule is a parameter ----

@pytest.fixture
def dup_dir(tmp_path):
    d = tmp_path / "raw_dup"
    d.mkdir()
    (d / "KJSL_complaints_2025_11.csv").write_text(HEADER + "".join([
        row("D1"), row("D1"),                      # identical pair
        row("D2"), row("D2", close="03-11-2025 10:00"),  # differing pair
        row("D3"),
    ]))
    (d / "KJSL_complaints_2025_12.csv").write_text(HEADER + "".join([
        row("D3"),                                  # identical, in a later month
        row("D4"),
    ]))
    return d


def duplicate_keys(db):
    con = duckdb.connect(str(db))
    return con.execute(
        "SELECT COMP_NO FROM loaded_complaints GROUP BY COMP_NO HAVING count(*) > 1"
    ).fetchall()


def reject_codes(db):
    con = duckdb.connect(str(db))
    return con.execute(
        "SELECT source_file, source_row, reason_code FROM rejects "
        "WHERE reason_code LIKE 'DUPLICATE%' ORDER BY 1, 2"
    ).fetchall()


def test_keep_first_rule(dup_dir, tmp_path):
    db = tmp_path / "t.duckdb"
    load_month.load_all(db, dup_dir, duplicate_rule="keep_first")
    assert duplicate_keys(db) == []
    assert reject_codes(db) == [
        ("KJSL_complaints_2025_11.csv", 3, "DUPLICATE_IDENTICAL"),
        ("KJSL_complaints_2025_11.csv", 5, "DUPLICATE_CONFLICT"),
        ("KJSL_complaints_2025_12.csv", 2, "DUPLICATE_IDENTICAL"),
    ]
    for _, read, loaded, set_aside in run_log(db):
        assert read == loaded + set_aside


def test_set_both_aside_rule(dup_dir, tmp_path):
    db = tmp_path / "t.duckdb"
    load_month.load_all(db, dup_dir, duplicate_rule="set_both_aside")
    assert duplicate_keys(db) == []
    codes = reject_codes(db)
    # both rows of the differing pair are set aside, nothing is dropped
    assert codes.count(("KJSL_complaints_2025_11.csv", 4, "DUPLICATE_CONFLICT")) == 1
    assert codes.count(("KJSL_complaints_2025_11.csv", 5, "DUPLICATE_CONFLICT")) == 1
    con = duckdb.connect(str(db))
    assert con.execute(
        "SELECT count(*) FROM loaded_complaints WHERE COMP_NO = 'D2'"
    ).fetchone()[0] == 0


@pytest.mark.parametrize("rule", load_month.DUPLICATE_RULES)
def test_duplicates_do_not_depend_on_load_order_or_reload(dup_dir, tmp_path, rule):
    fwd, rev = tmp_path / "f.duckdb", tmp_path / "r.duckdb"
    load_month.load_all(fwd, dup_dir, duplicate_rule=rule)
    load_month.load_all(rev, dup_dir, reverse=True, duplicate_rule=rule)
    assert run_log(fwd) == run_log(rev)
    assert reject_codes(fwd) == reject_codes(rev)
    before = reject_codes(fwd)
    load_month.load_all(fwd, dup_dir, duplicate_rule=rule)
    assert reject_codes(fwd) == before
    assert run_log(fwd) == run_log(rev)


def test_later_month_does_not_change_earlier_month(dup_dir, tmp_path):
    db = tmp_path / "t.duckdb"
    con = duckdb.connect(str(db))
    load_month.create_tables(con)
    load_month.load_file(con, dup_dir / "KJSL_complaints_2025_11.csv")
    nov_before = con.execute(
        "SELECT rows_read, rows_loaded, rows_set_aside FROM load_run_log"
    ).fetchall()
    load_month.load_file(con, dup_dir / "KJSL_complaints_2025_12.csv")
    nov_after = con.execute(
        "SELECT rows_read, rows_loaded, rows_set_aside FROM load_run_log "
        "WHERE file_name = 'KJSL_complaints_2025_11.csv'"
    ).fetchall()
    assert nov_before == nov_after


@pytest.mark.parametrize("rule, expected", [
    # the repeat of the first row is identical, only the differing row conflicts
    ("keep_first", [(3, "DUPLICATE_IDENTICAL"), (4, "DUPLICATE_CONFLICT")]),
    # nothing is kept, so every row of the group is a conflict
    ("set_both_aside", [(2, "DUPLICATE_CONFLICT"), (3, "DUPLICATE_CONFLICT"),
                        (4, "DUPLICATE_CONFLICT")]),
])
def test_group_with_matching_and_differing_rows(tmp_path, rule, expected):
    d = tmp_path / "raw_mixed"
    d.mkdir()
    (d / "KJSL_complaints_2025_11.csv").write_text(HEADER + "".join([
        row("M1"), row("M1"), row("M1", close="03-11-2025 10:00"),
    ]))
    db = tmp_path / "t.duckdb"
    load_month.load_all(db, d, duplicate_rule=rule)
    assert [(r, code) for _, r, code in reject_codes(db)] == expected

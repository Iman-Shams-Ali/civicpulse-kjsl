"""Each measure against a small hand-made set of rows with a known answer."""
import duckdb
import pytest

from metrics import measures as m

NOV = ("2025-11-01", "2025-12-01")


@pytest.fixture
def con():
    con = duckdb.connect()
    con.execute("""CREATE TABLE complaints (complaint_no VARCHAR, comp_type VARCHAR,
        zone VARCHAR, registered_at TIMESTAMP, stopped_at TIMESTAMP)""")
    # NO WATER is allowed 12 h on the 24x7 clock.
    con.execute("""INSERT INTO complaints VALUES
        ('A', 'NO WATER', 'Zone 1', '2025-11-01 00:00', '2025-11-01 02:00'),  -- 2 h, within
        ('B', 'NO WATER', 'Zone 1', '2025-11-01 00:00', '2025-11-01 12:00'),  -- 12 h, within
        ('C', 'NO WATER', 'Zone 2', '2025-11-02 00:00', '2025-11-03 06:00'),  -- 30 h, late
        ('D', 'NO WATER', 'Zone 2', '2025-11-03 00:00', NULL),                -- open
        ('E', 'NO WATER', 'Zone 1', '2025-11-04 00:00', '2025-11-01 00:00'),  -- bad dates
        ('F', 'LEAKAGE',  'Zone 1', '2025-11-05 00:00', '2025-11-05 05:00'),  -- 5 h, WORKING
        ('G', 'NO WATER', 'Zone 1', '2025-12-01 00:00', '2025-12-01 01:00')   -- December
    """)
    con.execute("""CREATE TABLE targets (comp_type VARCHAR, valid_from TIMESTAMP,
        valid_to TIMESTAMP, hours INTEGER, clock VARCHAR)""")
    con.execute("""INSERT INTO targets VALUES
        ('NO WATER', '2025-01-01', NULL, 12, '24X7'),
        ('LEAKAGE', '2025-01-01', '2026-04-01', 48, 'WORKING'),
        ('LEAKAGE', '2026-04-01', NULL, 24, 'WORKING')
    """)
    return con


def test_volume(con):
    assert m.volume(con, *NOV) == 6
    assert m.volume(con, *NOV, zone="Zone 2") == 2
    assert m.volume(con, *NOV, comp_type="LEAKAGE") == 1


def test_bad_dates(con):
    assert m.bad_dates(con, *NOV) == 1


def test_median_hours(con):
    assert m.median_hours(con, *NOV) == 8.5   # of 2, 5, 12, 30


def test_p90_hours(con):
    assert m.p90_hours(con, *NOV) == pytest.approx(24.6)   # 12 + 0.7 * (30 - 12)


def test_no_usable_rows_gives_none(con):
    assert m.median_hours(con, "2024-01-01", "2024-02-01") is None


def test_open_backlog(con):
    assert m.open_backlog(con, "2025-11-02 00:00") == 0   # A and B done, C not yet in
    assert m.open_backlog(con, "2025-11-03 00:00") == 1   # C
    assert m.open_backlog(con, "2025-11-04 00:00") == 1   # D (C finished on the 3rd)


def test_share_within_time(con):
    share = m.share_within_time(con, *NOV)
    # A and B of A, B, C, D. E has bad dates, F is on the working-hours clock.
    assert share == m.Share(within=2, of=4, percent=50.0, bad_dates=1, no_clock=1)


def test_share_of_resolved_only(con):
    share = m.share_within_time(con, *NOV, denominator="resolved")
    assert (share.within, share.of, share.percent) == (2, 3, 66.7)


def test_share_with_only_working_hours_rows(con):
    share = m.share_within_time(con, *NOV, comp_type="LEAKAGE")
    assert share.percent is None and share.no_clock == 1

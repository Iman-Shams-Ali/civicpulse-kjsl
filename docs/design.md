# CivicPulse Phase 1 – Design Document

Client: Kshipra Jal Seva Limited (KJSL) · Team SDISYRVZ · Owner: Yashwanth R
Status: DRAFT v2 – awaiting mentor approval (due day 7, 11 Dec)

This document follows the client's answers in `docs/client_decisions.md`
(question numbers such as Q2 refer to that file). Where the client has not yet
decided, the behaviour is a named parameter (section 6), never a hard-coded rule.

> Source column names confirmed from the decisions log: COMP_NO, REG_DT,
> RESOLVED_DT, CLOSE_DT, COMP_TYPE, LOCALITY, ZONE, CONSUMER, MOBILE.
> Columns marked *(confirm)* must still be checked against the register header.

## 1. Data flow

```
data/raw/*.csv   (12 monthly files, never in Git; CONSUMER and MOBILE stay here only)
      │  make ingest   (one month at a time, any order)
      ▼
pipeline/validate.py ──fails / tanker requests──► rejects (with reason_code)
      │ passes
      ▼
raw_complaints ──► dimensions + facts (sql/*.sql) ──► daily_summary
      │                                                    │
      └─► run_log (one row per load)         regulator_return (frozen per month)
```

Warehouse file: `data/civicpulse.duckdb` (not in Git).
Raw values of COMP_TYPE, LOCALITY and ZONE are always kept (Q4). Any
normalisation is a separate, documented step in `ref_type_map` (section 2.11).

## 2. Tables

- **raw_complaints**: every row that passed checks, personal fields removed
- **rejects**: every row set aside, with its reason code (includes tanker requests)
- **run_log**: one row per file load
- **dim_zone**: zones with validity dates and a rollup for Zone 7
- **dim_complaint_type**: complaint types and their category flags
- **dim_time_allowed**: time allowed per type, with validity dates
- **dim_date**: calendar with working-day flag (used only once Q7 is answered)
- **fact_complaint**: one row per complaint
- **fact_incident**: one row per incident
- **daily_summary**: one row per date × zone × complaint type
- **regulator_return**: frozen monthly figures
- **ref_type_map**: raw spelling → standard complaint type

### 2.1 raw_complaints

| Column | Type | Meaning |
|---|---|---|
| comp_no | VARCHAR | Complaint number (COMP_NO), unique after checks |
| reg_dt_raw | VARCHAR | REG_DT exactly as in the file |
| reg_at | TIMESTAMP | REG_DT as IST (see time rules, section 4) |
| resolved_dt_raw | VARCHAR NULL | RESOLVED_DT as in the file; exists from Apr 2026 only |
| resolved_at | TIMESTAMP NULL | RESOLVED_DT as IST |
| close_dt_raw | VARCHAR NULL | CLOSE_DT as in the file |
| close_at | TIMESTAMP NULL | CLOSE_DT as IST |
| status *(confirm)* | VARCHAR | Status at export |
| comp_type_raw | VARCHAR | COMP_TYPE as in the file |
| locality_raw | VARCHAR | LOCALITY as in the file |
| zone_raw | VARCHAR | ZONE as in the file |
| source *(confirm)* | VARCHAR | Complaint source / channel |
| time_basis | VARCHAR | `IST`, or `UTC` for the September 2026 file (corrected +5h30) |
| source_file | VARCHAR | File the row came from |
| source_row | INTEGER | Row number in that file |
| load_id | VARCHAR | Links to run_log |

CONSUMER (name) and MOBILE are **not loaded**. They exist only in `data/raw/`.

### 2.2 rejects

| Column | Type | Meaning |
|---|---|---|
| source_file | VARCHAR | File the row came from |
| source_row | INTEGER | Row number in that file |
| load_id | VARCHAR | Links to run_log |
| reason_code | VARCHAR | First check the row failed (section 3) |
| reason_detail | VARCHAR | Column and bad value, without personal data |
| zone_raw | VARCHAR NULL | Zone as in the file, so tanker requests can be counted by zone |
| comp_type_raw | VARCHAR NULL | Type as in the file |
| raw_values | VARCHAR | Non-personal fields as text, unchanged |

Rows are never dropped or silently corrected. Rows set aside for a duplicate
stay visible here (Q8). View `tanker_by_zone` counts `TANKER_REQUEST` rows by zone (Q11).

### 2.3 run_log

| Column | Type | Meaning |
|---|---|---|
| load_id | VARCHAR | Unique id of this load |
| source_file | VARCHAR | File name |
| file_hash | VARCHAR | SHA-256 of the file; same hash = skip |
| data_month | DATE | Month the file covers (registered in that month, Q1) |
| time_basis | VARCHAR | `IST` or `UTC` |
| export_date | DATE NULL | Export date if known; not recorded in the files (Q12) |
| rows_read | INTEGER | Rows in the file |
| rows_loaded | INTEGER | Rows added to raw_complaints |
| rows_rejected | INTEGER | Rows added to rejects (includes tanker requests) |
| status | VARCHAR | OK / SKIPPED_DUPLICATE / FAILED |
| started_at, finished_at | TIMESTAMP | Load times |

Checked on every load: `rows_read = rows_loaded + rows_rejected`.

### 2.4 dim_zone

| Column | Type | Meaning |
|---|---|---|
| zone_key | INTEGER | Surrogate key |
| zone_code | VARCHAR | e.g. 7, 7A, 7B |
| zone_name | VARCHAR | Display name |
| valid_from | DATE | First day the zone exists |
| valid_to | DATE NULL | Last day; NULL if current |
| rollup_code | VARCHAR | `7` for Zone 7, 7A and 7B (Q9, Q15); same as zone_code otherwise |

Zone 7 was split into 7A and 7B on 1 Apr 2026. The 12-month trend uses
`rollup_code` so it compares like with like, and the report says so.
Whether the regulator sees 12 or 13 zones from April is open (Q15).

### 2.5 dim_complaint_type

| Column | Type | Meaning |
|---|---|---|
| type_key | INTEGER | Surrogate key |
| type_name | VARCHAR | Standard complaint type |
| is_leak_repair | BOOLEAN NULL | Counts towards the client's question; open (Q6) |
| is_billing | BOOLEAN NULL | Billing type; open (Q9) |
| is_sewer_overflow | BOOLEAN NULL | 24-hour type per BRD R19; open (Q9) |
| is_no_water | BOOLEAN NULL | 24-hour type per BRD R19; open (Q9) |
| is_tanker | BOOLEAN NULL | Tanker request, not a complaint (Q11) |

### 2.6 dim_time_allowed

| Column | Type | Meaning |
|---|---|---|
| type_key | INTEGER | → dim_complaint_type |
| valid_from | DATE | First registration date this applies to |
| valid_to | DATE NULL | Last registration date; NULL if current |
| allowed_hours | DECIMAL | Time allowed |
| clock | VARCHAR | `24H` or `WORKING` (working clock not built until Q7) |

Looked up by the complaint's **registration date** (Q18). Leak repair: 48 h for
complaints registered before 1 Apr 2026, 24 h from 1 Apr 2026.
CONTAMINATED WATER clock follows the BRD until confirmed (Q17).

### 2.7 dim_date

| Column | Type | Meaning |
|---|---|---|
| date_key | DATE | Calendar date |
| year, month, day | INTEGER | Parts of the date |
| weekday | VARCHAR | Mon–Sun |
| is_working_day | BOOLEAN NULL | Filled when the holiday list arrives (Q7) |

### 2.8 fact_complaint

| Column | Type | Meaning |
|---|---|---|
| comp_no | VARCHAR | Unique complaint |
| incident_id | VARCHAR | Incident it belongs to (own id if standalone) |
| zone_key | INTEGER | → dim_zone |
| type_key | INTEGER | → dim_complaint_type |
| reg_at | TIMESTAMP | Registered time (IST) |
| resolved_at | TIMESTAMP NULL | Clock stop: RESOLVED_DT, or CLOSE_DT − 3 days for Nov 2025–Mar 2026 |
| resolved_is_proxy | BOOLEAN | TRUE when the proxy was used (Q2) |
| proxy_flag | VARCHAR | `NONE`, `REOPENED` or `PROXY_BEFORE_REG` (Q13) |
| allowed_hours | DECIMAL | From dim_time_allowed by registration date |
| hours_to_resolve | DECIMAL NULL | Elapsed hours on the type's clock |
| status_at_export | VARCHAR | Resolved / Pending |
| within_allowed | BOOLEAN NULL | NULL while pending; meaning of pending vs late is open (Q3) |

### 2.9 fact_incident

| Column | Type | Meaning |
|---|---|---|
| incident_id | VARCHAR | Incident id |
| zone_key | INTEGER | Zone of the first complaint |
| type_key | INTEGER | Type of the first complaint |
| first_reg_at | TIMESTAMP | Earliest complaint |
| complaint_count | INTEGER | Complaints in the incident |
| complaints_resolved | INTEGER | Resolved complaints |
| resolved_at | TIMESTAMP NULL | Time the 90% threshold was reached (Q5) |
| small_incident_flag | BOOLEAN | TRUE when 90% of complaint_count is not a whole number (Q14) |
| hours_to_resolve | DECIMAL NULL | On the type's clock |
| within_allowed | BOOLEAN NULL | Incident time allowed is open (Q5) |

An incident is resolved when **90% of its complaints are resolved** (this
replaces BRD R17). Grouping rules (6-hour window, type grouping) are open (Q4).
Client rule: every measure is shown per complaint **and** per incident.

### 2.10 daily_summary

| Column | Type | Meaning |
|---|---|---|
| date_key | DATE | Day |
| zone_key | INTEGER | Zone |
| type_key | INTEGER | Complaint type |
| complaints_received | INTEGER | Complaints registered that day |
| incidents_started | INTEGER | Incidents started that day |
| complaints_resolved | INTEGER | Complaints resolved that day |
| open_backlog_eod | INTEGER | Pending at end of day |

### 2.11 regulator_return and ref_type_map

**regulator_return**

| Column | Type | Meaning |
|---|---|---|
| return_month | DATE | Month reported |
| as_at | TIMESTAMP | Moment of calculation (parameter, Q3) |
| zone_key, type_key | INTEGER | Zone and type |
| basis | VARCHAR | `COMPLAINT` or `INCIDENT` |
| volume | INTEGER | Count |
| median_hours, p90_hours | DECIMAL | Time to resolve |
| pending, late, within_allowed | INTEGER | Counts at `as_at` |
| pct_within_allowed | DECIMAL | Denominator is a parameter (Q3) |
| frozen_at | TIMESTAMP | When written |

Rows for a month are written once and never updated (R23). Loading a later
file must not change an earlier month.

**ref_type_map**

| Column | Type | Meaning |
|---|---|---|
| comp_type_raw | VARCHAR | Spelling as in the file |
| type_key | INTEGER | Standard type it maps to |
| approved_by | VARCHAR NULL | Who approved the mapping (open, Q9) |

## 3. Row-check reason codes

Each failing row gets the first code it fails, in this order.

| Code | Meaning |
|---|---|
| MISSING_COMP_NO | COMP_NO is empty |
| MISSING_REQUIRED | REG_DT, ZONE or COMP_TYPE is empty |
| BAD_TIMESTAMP | A date-time cannot be read in any known format |
| FUTURE_TIMESTAMP | A date-time is later than the export |
| OUT_OF_MONTH | REG_DT is not in the month the file covers |
| RESOLVED_BEFORE_REGISTERED | RESOLVED_DT is earlier than REG_DT |
| STATUS_TIME_MISMATCH | Status says resolved but no resolve or close time, or the reverse |
| UNKNOWN_ZONE | ZONE is not in dim_zone for that date |
| UNKNOWN_TYPE | COMP_TYPE has no entry in ref_type_map |
| BAD_STATUS | Status is not an allowed value |
| TANKER_REQUEST | Tanker request: not a complaint, left out of the return, counted by zone |
| DUPLICATE_IDENTICAL | Same COMP_NO and identical values as a row already loaded |
| DUPLICATE_CONFLICT | Same COMP_NO but different status, close date, zone or source; set aside, not dropped |

Proxy edge cases (reopened complaint, proxy before REG_DT) are **flags** on
fact_complaint, not rejects, and are counted in the report (Q13).

## 4. Loading rules

1. One command per month: `make ingest` (or `--file <path>`); files load in any order.
2. A file whose hash is already in run_log is skipped (SKIPPED_DUPLICATE).
3. Each load is one transaction: raw_complaints, rejects and run_log are all written, or nothing is.
4. September 2026 is in UTC: add 5h30 to all its times. The raw value is kept
   and the correction is a coded rule with this reason (Q10).
5. Nov 2025–Mar 2026 have no RESOLVED_DT: clock stop = CLOSE_DT − 3 days, flagged `resolved_is_proxy` (Q2).
6. CONSUMER and MOBILE are dropped before anything is written to DuckDB.
7. `make rebuild` deletes the warehouse and rebuilds everything from `data/raw/`.
8. Test fixtures with synthetic rows live in `tests/fixtures/` (CSV files elsewhere are git-ignored).

## 5. Measures (defined once in `metrics/`)

Volume, median and 90th-percentile time to resolve, open backlog and share
within time allowed, each shown per complaint and per incident. Late repairs
are shown both ways; "most often" is not reduced to one (Q6). Tanker requests
are excluded and counted separately by zone.

## 6. Parameters for open client points

| Parameter | Default until answered | Question |
|---|---|---|
| proxy_days | 3 days (72 h vs calendar days open) | Q13 |
| incident_resolved_pct | 90, rounding not decided | Q5, Q14 |
| incident_window | not set | Q4 |
| as_at_moment, pending_counts_as_late, pct_denominator | not set | Q3 |
| working_hours_clock | not built | Q7 |
| contaminated_water_clock | as in BRD | Q17 |
| duplicate_rule | keep both rows, set the conflicting one aside | Q8, Q16 |

Other open points: whether a complaint can appear in two files (Q1), which types
are leak repair, billing, sewer overflow or no water, and who approves the type
mapping (Q6, Q9), whether other ISO-format rows are UTC (Q10), whether set-aside
rows may go to the regulator without names and phone numbers (Q11), the export
dates (Q12) and 12 vs 13 zones (Q15). Answers are logged in `docs/client_decisions.md`.

## 7. Approval

| Role | Name | Date | Decision |
|---|---|---|---|
| Mentor | Chandan Mishra | | |
| Client contact | Rekha Chouhan | | |

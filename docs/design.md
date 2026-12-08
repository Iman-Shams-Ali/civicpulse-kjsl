# CivicPulse Phase 1 – Design Document

Client: Kshipra Jal Seva Limited (KJSL) · Team SDISYRVZ · Owner: Yashwanth R
Status: DRAFT – awaiting mentor/client approval (due day 7, 11 Dec)

> Column names marked *(confirm)* are assumptions until checked against the
> complaint register header and the BRD. Update them before approval.

## 1. Data flow

```
data/raw/*.csv|xlsx  (12 monthly files, personal data stays here only)
      │  make ingest   (one month at a time, any order)
      ▼
pipeline/validate.py ──fails──► rejects (with reason_code)
      │ passes
      ▼
raw_complaints  ──► dimensions + facts (sql/*.sql)  ──► daily table
      │                                                   │
      └─► run_log (one row per load)          regulator_return (frozen per month)
                                                          │
                                              dashboard/ + metrics/
```

Warehouse file: `data/civicpulse.duckdb` (not in Git).

## 2. Tables

- **raw_complaints**: every row that passed checks, personal fields removed
- **rejects**: every row that failed a check, with its reason code
- **run_log**: one row per file load
- **dim_zone**: zones / areas
- **dim_complaint_type**: complaint types with their time allowed and clock
- **dim_date**: calendar with working-day flag
- **fact_complaint**: one row per complaint
- **fact_incident**: one row per incident (e.g. one burst main)
- **daily_summary**: one row per date × zone × complaint type
- **regulator_return**: frozen monthly figures sent to the regulator

### 2.1 raw_complaints

| Column | Type | Meaning |
|---|---|---|
| complaint_id *(confirm)* | VARCHAR | Unique complaint reference |
| received_at *(confirm)* | TIMESTAMP | When the complaint was logged |
| closed_at *(confirm)* | TIMESTAMP NULL | When it was closed; NULL if open |
| status *(confirm)* | VARCHAR | Open / Closed / etc. |
| zone_code *(confirm)* | VARCHAR | Zone the complaint belongs to |
| complaint_type *(confirm)* | VARCHAR | e.g. leak, burst main, no supply, quality |
| incident_ref *(confirm)* | VARCHAR NULL | Shared reference linking complaints to one incident |
| channel *(confirm)* | VARCHAR NULL | Phone, web, walk-in |
| source_file | VARCHAR | File the row came from |
| source_row | INTEGER | Row number in that file |
| load_id | VARCHAR | Links to run_log |

Personal fields (customer name, phone, address, account number) are **not**
loaded. They exist only in `data/raw/`.

### 2.2 rejects

| Column | Type | Meaning |
|---|---|---|
| source_file | VARCHAR | File the row came from |
| source_row | INTEGER | Row number in that file |
| load_id | VARCHAR | Links to run_log |
| reason_code | VARCHAR | First check the row failed (see section 3) |
| reason_detail | VARCHAR | Column and bad value, without personal data |
| raw_values | VARCHAR | Non-personal fields as text, unchanged |

Rows are never dropped or silently corrected.

### 2.3 run_log

| Column | Type | Meaning |
|---|---|---|
| load_id | VARCHAR | Unique id of this load |
| source_file | VARCHAR | File name |
| file_hash | VARCHAR | SHA-256 of the file; same hash = skip |
| data_month | DATE | Month the file covers |
| rows_read | INTEGER | Rows in the file |
| rows_loaded | INTEGER | Rows added to raw_complaints |
| rows_rejected | INTEGER | Rows added to rejects |
| status | VARCHAR | OK / SKIPPED_DUPLICATE / FAILED |
| started_at | TIMESTAMP | Load start |
| finished_at | TIMESTAMP | Load end |

Rule checked on every load: `rows_read = rows_loaded + rows_rejected`.

### 2.4 dim_zone

| Column | Type | Meaning |
|---|---|---|
| zone_key | INTEGER | Surrogate key |
| zone_code | VARCHAR | Code as in the register |
| zone_name | VARCHAR | Display name |

### 2.5 dim_complaint_type

| Column | Type | Meaning |
|---|---|---|
| type_key | INTEGER | Surrogate key |
| complaint_type | VARCHAR | Type as in the register |
| allowed_hours | DECIMAL | Time allowed to close (from BRD) |
| clock | VARCHAR | `24H` or `WORKING` |
| is_leak | BOOLEAN | Counts towards "zones that repair leaks late" |

### 2.6 dim_date

| Column | Type | Meaning |
|---|---|---|
| date_key | DATE | Calendar date |
| year, month, day | INTEGER | Parts of the date |
| weekday | VARCHAR | Mon–Sun |
| is_working_day | BOOLEAN | False on weekends and holidays (holiday list from client) |
| work_start, work_end | TIME | Working hours for that day (from BRD) |

### 2.7 fact_complaint

| Column | Type | Meaning |
|---|---|---|
| complaint_id | VARCHAR | Unique complaint |
| incident_id | VARCHAR | Incident it belongs to (own id if standalone) |
| zone_key | INTEGER | → dim_zone |
| type_key | INTEGER | → dim_complaint_type |
| received_date | DATE | → dim_date |
| received_at | TIMESTAMP | Logged time |
| closed_at | TIMESTAMP NULL | Closed time |
| hours_to_close | DECIMAL NULL | Elapsed hours on the type's clock |
| within_allowed | BOOLEAN NULL | hours_to_close ≤ allowed_hours |
| is_open | BOOLEAN | Not yet closed |

### 2.8 fact_incident

| Column | Type | Meaning |
|---|---|---|
| incident_id | VARCHAR | incident_ref, or complaint_id if none |
| zone_key | INTEGER | Zone of the first complaint |
| type_key | INTEGER | Type of the first complaint |
| first_received_at | TIMESTAMP | Earliest complaint in the incident |
| closed_at | TIMESTAMP NULL | Latest close time of its complaints |
| complaint_count | INTEGER | Number of complaints in the incident |
| hours_to_close | DECIMAL NULL | On the type's clock |
| within_allowed | BOOLEAN NULL | Closed within time allowed |

Client rule: a burst main is **one incident and many complaints**, so every
measure is computed from both fact_complaint and fact_incident.

### 2.9 daily_summary

| Column | Type | Meaning |
|---|---|---|
| date_key | DATE | Day |
| zone_key | INTEGER | Zone |
| type_key | INTEGER | Complaint type |
| complaints_received | INTEGER | Complaints logged that day |
| incidents_received | INTEGER | Incidents started that day |
| complaints_closed | INTEGER | Complaints closed that day |
| open_backlog_eod | INTEGER | Complaints open at end of day |

### 2.10 regulator_return

| Column | Type | Meaning |
|---|---|---|
| return_month | DATE | Month reported |
| zone_key | INTEGER | Zone |
| type_key | INTEGER | Complaint type |
| basis | VARCHAR | `COMPLAINT` or `INCIDENT` |
| volume | INTEGER | Count |
| median_hours | DECIMAL | Median time to close |
| p90_hours | DECIMAL | 90th percentile time to close |
| pct_within_allowed | DECIMAL | Share closed within time allowed |
| open_backlog | INTEGER | Open at month end |
| frozen_at | TIMESTAMP | When the return was written |

Client rule: rows for a month are **written once and never updated**. Loading
later months adds new months only.

## 3. Row-check reason codes

Each failing row gets the first code it fails, in this order.

| Code | Meaning |
|---|---|
| MISSING_ID | complaint_id is empty |
| MISSING_REQUIRED | A required field (received_at, zone, type) is empty |
| BAD_TIMESTAMP | received_at or closed_at cannot be read as a date-time |
| FUTURE_TIMESTAMP | A timestamp is later than the load time |
| OUT_OF_MONTH | received_at is not in the month the file covers |
| CLOSED_BEFORE_RECEIVED | closed_at is earlier than received_at |
| CLOSED_WITHOUT_TIME | Status is Closed but closed_at is empty |
| OPEN_WITH_CLOSE_TIME | Status is Open but closed_at is filled |
| UNKNOWN_ZONE | zone_code is not in the zone list |
| UNKNOWN_TYPE | complaint_type is not in the type list |
| BAD_STATUS | status is not an allowed value |
| DUPLICATE_IN_FILE | complaint_id appears more than once in the same file |
| DUPLICATE_ACROSS_FILES | complaint_id was already loaded from another file |

## 4. Loading rules

1. One command per month: `make ingest` (or `--file <path>`).
2. Files load in any order.
3. A file whose hash is already in run_log is skipped (status SKIPPED_DUPLICATE).
4. Each load runs in one transaction: raw_complaints, rejects and run_log are
   all written, or nothing is.
5. `make rebuild` deletes the warehouse and rebuilds everything from `data/raw/`.

## 5. Measures (defined once in `metrics/`)

Volume, median and 90th-percentile time to close, open backlog, and share
closed within time allowed, each shown per complaint and per incident.
Time to close uses the type's clock: elapsed hours for `24H`, working hours
only (from dim_date) for `WORKING`.

## 6. Open questions for the client

1. Exact working hours and the holiday list for the `WORKING` clock.
2. How a burst main is identified in the register (incident_ref column or another rule).
3. If a row for an already-returned month arrives in a later file, should it be
   rejected, counted in the month it arrived, or shown as a restatement?
4. Which complaint types count as "leaks"?
5. Is a reopened complaint a new complaint or the same one?

## 7. Approval

| Role | Name | Date | Decision |
|---|---|---|---|
| Mentor | Chandan Mishra | | |
| Client contact | Rekha Chouhan | | |

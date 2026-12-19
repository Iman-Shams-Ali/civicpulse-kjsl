# Measure definitions (draft for agreement)

**Status:** draft, 19 December 2026. Not yet agreed with KJSL.
"Q" numbers refer to [client_decisions.md](client_decisions.md), "R" numbers to the requirements.

## 1. Two points that block time-based figures

### A. The agreed clock stop does not work on the data

Agreed in Q2: the clock stops at RESOLVED, because CLOSED is a three-day system timer.
In the twelve files:

- From April 2026, CLOSE_DT minus RESOLVED_DT is 72 hours (to within a minute) in all 19,117 rows
  that have both.
- In about 86% of closed complaints, CLOSE_DT is less than 72 hours after registration. From April
  this puts RESOLVED_DT **before** the complaint was registered. The November to March proxy
  (CLOSE_DT minus 3 days) does the same.
- The median time from registration to CLOSE_DT is about 15 hours.

(Counts are over source rows, before duplicates and exclusions.)

So under the agreed rule most complaints would take less than zero hours. CLOSE_DT looks like the
time the work was finished, but that is our reading, not a fact we can check.

**Question for KJSL:** which timestamp records the end of the work? May we stop the clock at
CLOSE_DT? Until you answer, any time figure we show is labelled "provisional, clock stopped at
CLOSE_DT".

### B. Leak repair runs on working hours, which we were asked not to build yet

LEAKAGE, LOW PRESSURE and METER FAULT are on the working-hours clock. Q7 asks us not to build it
until three points are confirmed. Without it we cannot say which zones repair leaks late.

**Question for KJSL:** can you confirm the three points in Q7? If not yet, may we show a
provisional figure with these assumptions, clearly labelled: working hours 10:00 to 17:30, Monday
to Saturday; a complaint registered outside them starts at the next opening; the targets are hours;
no holidays until the list arrives?

## 2. What counts

| Item | Definition |
|---|---|
| Complaint | A row that passed the checks, after the duplicate rule (Q8, Q16: not settled) |
| Left out | TEST rows, billing, tanker requests. Tanker requests are counted separately by zone (Q11) |
| Month | The month of registration |
| Zone | Spellings of one zone are merged; blank is "Unallocated". Zone 7 until 31 March 2026, then 7A and 7B; comparisons use "Zone 7 (7A+7B)" (Q15) |
| Type | Raw spellings are mapped to six types (section 5). The raw value is kept |
| Clock start | REG_DT in IST. September 2026 is corrected by +5h30 (Q10). A reopened complaint keeps its first time |
| Clock stop | See point A |
| Time allowed | By type and by registration date. Leak repair: 48 h before 1 April 2026, 24 h from then (Q18). Others from the targets file |

## 3. Measures

Every measure can be filtered by date, type and zone, and is shown by complaints and by incidents.

| Measure | Definition | Open |
|---|---|---|
| Registered | Number of complaints registered in the period | |
| Resolved | Number whose clock stopped in the period | point A |
| Open backlog | At 24:00 on a day: registered by then, clock not stopped. Age = that moment minus REG_DT | point A |
| Time to resolve | Median and 90th percentile of hours from start to stop, resolved complaints only. Elapsed hours, not working hours. The 90th percentile is interpolated | point A |
| Share within time | Resolved within the time allowed, divided by the denominator below. One decimal place | A, B, Q3, Q17 |
| Late repairs | Number and share of leak repairs past the time allowed, by zone and month. Both are shown (Q6) | A, B, which types are leak repair |
| Overdue list | Open complaints past their time allowed, oldest first, by zone | A, B |

**Regulator's monthly return**, by type, for complaints registered in the month: Registered =
Within time + Late + Pending. Whole numbers. It is calculated only from that month's file, so loading
later months cannot change it.

Not agreed (Q3), so each is a setting:

| Setting | Choices | Shown until agreed |
|---|---|---|
| As-at moment | month end; filing date (10th) | month end |
| Open and past its time | pending; late | pending |
| Denominator of "% within time" | all registered; resolved only | all registered |

"Shown until agreed" is only what a draft displays. It is not a rule.

## 4. Incidents

| Item | Draft definition | Open |
|---|---|---|
| Grouping | Same type, zone and locality within 6 hours of the first complaint | Q4: fixed or rolling window, type grouping, locality spellings, Unallocated |
| Resolved | When 90% of its complaints are resolved (replaces R17) | |
| Fraction | 90% is rounded up (2 complaints need both). Affected incidents are flagged | Q14 |
| Time allowed | The type's time, from the first complaint | Q5 |

## 5. Type mapping (needs approval, Q9)

| Type | Raw values | Clock |
|---|---|---|
| LEAKAGE | LEAKAGE, Leakage, LEAKAGE., Leak, Leakage - Main Line | working hours |
| NO WATER | NO WATER, No Water, NO WATER SUPPLY, No supply | 24x7 |
| LOW PRESSURE | LOW PRESSURE, Low Pressure, LOW PR. | working hours |
| SEWER OVERFLOW | SEWER OVERFLOW, Sewer Overflow, SEWERAGE OVERFLOW, Chamber overflow | 24x7 |
| CONTAMINATED WATER | CONTAMINATED WATER | 24x7 in the targets file, but see Q17 |
| METER FAULT | METER FAULT | working hours |
| Left out | BILLING, TANKER REQUEST, TEST | |

Leak repair is taken to mean the LEAKAGE type above (Q6, not confirmed).

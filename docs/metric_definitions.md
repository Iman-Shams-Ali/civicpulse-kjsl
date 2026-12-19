# Measure definitions (draft for agreement)

**Status:** draft, 19 December 2026. Not yet agreed with KJSL.
"Q" numbers refer to [client_decisions.md](client_decisions.md), "R" numbers to the requirements.

## 1. Two points that block time-based figures

### A. Most complaints have no usable time to resolve

The clock stops at RESOLVED (Q2, confirmed in Q19): RESOLVED_DT from April 2026, CLOSE_DT minus
3 days before. For 22,702 of the 26,477 accepted complaints that have a stop time (85.7%, similar in
every month) this is earlier than registration.

Per Q20 these are a data error: never counted as within time, left out of time figures, not
corrected, and reported separately as a count with complaint numbers. So time figures rest on about
14% of resolved complaints, and every one of them must say so.

**Still open (Q20):** does "set aside" also remove them from Registered and the regulator's return?
Until answered they stay in the counts and are flagged, and are left out of time figures only.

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
| Clock stop | RESOLVED_DT; before April 2026, CLOSE_DT minus 3 days, flagged as proxy (Q2, Q19) |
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

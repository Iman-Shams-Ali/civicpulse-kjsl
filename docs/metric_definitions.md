# Measure definitions (draft for agreement)

**Status:** draft, 19 December 2026. Not yet agreed with KJSL.
"Q" numbers refer to [client_decisions.md](client_decisions.md), "R" numbers to the requirements.

## 1. Two points that block time-based figures

### A. Most complaints have no usable time to resolve

The clock stops at RESOLVED (Q2, confirmed in Q19): RESOLVED_DT from April 2026, CLOSE_DT minus
3 days before. For 22,286 of the 25,981 accepted complaints that have a stop time (85.8%, similar in
every month) this is earlier than registration.

Per Q20 these are a data error: never counted as within time, left out of time figures, not
corrected, and reported separately as a count with complaint numbers. So time figures rest on about
14% of resolved complaints, and every one of them must say so.

They stay in Registered (Q21). Their treatment is provisional again until [regulatory officer] answers (Q27):
the report shows 22,702 (first row of a differing pair counted) and 22,286 (neither counted) as
separate lines, and neither goes to the regulator. The findings report says that the
resolved dates in the register appear to be wrong for them.

### B. Leak repair runs on working hours, which we were asked not to build yet

LEAKAGE, LOW PRESSURE and METER FAULT are on the working-hours clock. Q7 asks us not to build it
until three points are confirmed. Without it we cannot say which zones repair leaks late.

**Answer so far (Q22):** not approved. We may compute working-hours figures for our own testing,
marked as not agreed. They do not appear in the Monday review or the regulator's figures. This
also holds for the hours in BRD business rule 3 (Q23).

## 2. What counts

| Item | Definition |
|---|---|
| Complaint | A row that passed the checks. Identical duplicates count once; differing duplicates are both set aside by default, not agreed (Q25, Q27) |
| Left out | TEST rows, billing, tanker requests. Tanker requests are counted separately by zone (Q11) |
| Month | The month of registration |
| Zone | Spellings of one zone are merged; blank is "Unallocated". Zone 7 until 31 March 2026, then 7A and 7B; comparisons use "Zone 7 (7A+7B)" (Q15) |
| Type | Only exact codes of the official list; others are listed separately (Q24, section 5). The raw value is kept |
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

## 5. Complaint types (not approved, Q24)

The client has not sent the official type list. The only list we hold is the targets file, with six
types, and it is not the full list (Q26). "Leak", "LEAKAGE." and "Leakage - Main Line" are shown as
separate lines next to leakage, not added to it, and the leakage figure is labelled incomplete.
Until the client confirms, only exact codes are matched (letter case ignored, which is our
assumption) and everything else is listed separately. No leak-repair figure is shown until the
leakage group is confirmed.

| Type | Matched codes | Clock |
|---|---|---|
| LEAKAGE | LEAKAGE, Leakage | working hours |
| NO WATER | NO WATER, No Water | 24x7 |
| LOW PRESSURE | LOW PRESSURE, Low Pressure | working hours |
| SEWER OVERFLOW | SEWER OVERFLOW, Sewer Overflow | 24x7 |
| CONTAMINATED WATER | CONTAMINATED WATER | 24x7 in the targets file, but see Q17 |
| METER FAULT | METER FAULT | working hours |
| Listed separately | LEAKAGE., Leak, Leakage - Main Line, No supply, NO WATER SUPPLY, LOW PR., SEWERAGE OVERFLOW, Chamber overflow | none |
| Left out | BILLING, TANKER REQUEST, TEST | |

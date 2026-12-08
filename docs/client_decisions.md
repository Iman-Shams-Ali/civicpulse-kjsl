# Client decisions and open questions

Decision log for the KJSL engagement: every question we sent to the client, the client's
answer in full, and the decision we take from it.

- Client contact: Rekha Chouhan, Head of Customer Services. Many answers defer to
  Sunita Joshi (Regulatory and Quality Officer); those points stay open until she replies.
- Status: 8 Dec 2026 (answers to questions 1 to 11 received by 7 Dec 2026).
- Question and answer texts are verbatim; greetings and signatures are left out.
- Update this file by PR whenever an answer arrives: add the answer verbatim, then the decision.
- Code that depends on an open point must expose the behaviour as a named, documented
  parameter and reference the question here (for example `# open point: Q7`). Do not invent a rule.

## 1. Status at a glance

| Q | Topic | Status | Decision in one line |
|---|---|---|---|
| 1 | Monthly file content | Partly agreed | File = complaints registered that month, status at export. Repeats across files open. |
| 2 | Clock stop (BRD open point 1) | Agreed | Clock stops at RESOLVED; Nov 2025 to Mar 2026 use CLOSE_DT minus 3 days, flagged as proxy. |
| 3 | Regulator's return | Open | As-at moment, pending vs late, and the denominator of % within time all open. |
| 4 | Incident grouping (R15) | Open | Keep raw values; grouping is a separate, documented step. |
| 5 | Incident closure (BRD open point 2) | Partly agreed | Resolved at 90% of its complaints. Incident time allowed open. |
| 6 | Client's question | Partly agreed | Show late repairs by complaint and by incident. Leak types and connections open. |
| 7 | Working-hours clock | Open | Do not build the working-hours clock until answered. |
| 8 | Duplicates (rule 7) | Open | Keep both rows visible; set the conflicting one aside with a reason code. |
| 9 | Reference lists | Open | Zone list must have validity dates: Zone 7 split into 7A/7B on 1 Apr 2026. |
| 10 | Timestamps (BRD open point 6) | Partly agreed | All IST except September 2026 (UTC: add 5h30). Other ISO rows open. |
| 11 | Tanker requests (BRD open point 5) | Partly agreed | Not complaints; out of the return; separate count by zone. Set-aside rows to regulator open. |

## 2. Questions and answers in full

### Q1. Monthly file content (R1, R2, R23)

**Question.**
Does each monthly file hold only complaints REGISTERED in that month, with their status as at the
export date? If a complaint appears in two monthly files with a different status or close date,
which version should we keep? (R1, R2, R23)

**Answer.**
Each monthly file should hold the complaints registered in that month, with the status they had at
the export date. I will check with Sunita Joshi whether any complaints appear in more than one
file, and reply on which version to keep. Whichever rule you choose, a month's return to the
regulator must not change when a later file is loaded.

**Decision.**
- Months do not overlap: a file holds complaints registered in that month; status is frozen at export.
- A month's return must not change when a later file loads (also R23, acceptance 6).

**Open.** Whether a complaint can appear in more than one file, and which version to keep.

### Q2. Clock stop (BRD open point 1)

**Question.**
Clock stop (open point 1): RESOLVED_DT exists only from April 2026. If the clock stops at RESOLVED,
how should November 2025 to March 2026 be measured: by CLOSE_DT, by CLOSE_DT minus 3 days, or
reported separately?

**Answer.**
The clock should stop at RESOLVED, not at CLOSED, because CLOSED is only the system's three-day
timer. RESOLVED_DT does not exist before April 2026, so for November 2025 to March 2026 please use
CLOSE_DT minus three days. Please state in your report that these months use this proxy.

**Decision.**
- The clock stops at RESOLVED_DT.
- Nov 2025 to Mar 2026: clock stop = CLOSE_DT minus 3 days, marked with an `is_proxy` flag.
- The findings report states that these months use the proxy.
- We check the proxy against Apr to Oct 2026, where both RESOLVED_DT and CLOSE_DT exist.

**Open.** Edge cases of the proxy: see follow-up 13.

### Q3. Regulator's return

**Question.**
Regulator's return: as at which moment is it calculated, the last day of the month at midnight or
the filing date (10th)? Is an open complaint already past its time at month end "pending" or
"late"? In the sample, % within time = within time / registered (871 / 1,204 = 72), so the
denominator includes pending. Please confirm.

**Answer.**
I will check with Sunita Joshi on the as-at moment for the regulator's return and on how open
complaints past their time are counted, and I will reply on both. Please do not treat your 72 per
cent as agreed until then. A month's return must still not change when a later file is loaded.

**Decision.**
- Nothing agreed yet. The as-at moment, pending vs late and the denominator are parameters, not rules.
- The 72% (within time / registered) is NOT agreed.
- A month's return must not change when a later file loads.

**Open.** All three points of the question.

### Q4. Incident grouping (R15)

**Question.**
Incidents (R15): is the 6-hour window counted from the first complaint, or does each new complaint
within 6 hours of the previous one extend it? Is "same type" the exact type or a group (e.g.
"Leakage" and "Leakage - Main Line")? May we normalise LOCALITY spellings, and are Unallocated
complaints grouped?

**Answer.**
I will check with Sunita Joshi on the six-hour window, whether "same type" means the exact type or
a group, whether locality spellings may be normalised, and how Unallocated complaints are grouped,
and I will reply on each. Please do not treat any of these as agreed until then. Until I reply,
please keep the raw values in the data and show any grouping as a separate, documented step.

**Decision.**
- Keep raw values (COMP_TYPE, LOCALITY, ZONE) in the data.
- Any normalisation or grouping is a separate, documented step on top of the raw values.
- Window type (fixed or chained), type grouping, LOCALITY normalisation and Unallocated grouping
  are parameters until answered.

**Open.** All four points of the question.

### Q5. Incident closure (BRD open point 2)

**Question.**
Incident closure (open point 2): if an incident is not resolved at its last complaint, what rule
does Ms. Joshi prefer? Is the incident's time allowed the type's time, counted from its first
complaint?

**Answer.**
An incident should count as resolved when 90 per cent of its complaints are resolved. Ms. Joshi
does not want one forgotten complaint to hold an incident open for weeks. I will check with Sunita
Joshi whether the incident's time allowed is the type's time counted from its first complaint, and
I will reply on that.

**Decision.**
- An incident is resolved when 90% of its complaints are resolved. This replaces BRD R17
  ("when its last complaint is resolved").

**Open.** The incident's time allowed (the type's time from its first complaint?). Rounding for
small incidents: see follow-up 14.

### Q6. The client's question

**Question.**
Your question: which complaint types count as leak repair? Should "most often" mean the number of
late repairs or the share that were late, by complaints or by incidents? Can you give us
connections per zone, so large zones are not judged unfairly?

**Answer.**
I will check with Sunita Joshi which complaint types count as leak repair, and I will reply on
that. Our standing requirement is that every measure is shown both by complaint and by incident,
so please show the late-repair figures both ways and do not pick one for "most often". I will also
confirm whether connections per zone can be used alongside the counts, and I will reply on that too.

**Decision.**
- Late-repair figures are shown both by complaint and by incident; we do not pick one for
  "most often" (also R16).

**Open.** Which types count as leak repair; whether connections per zone can be used.
Count vs share of late repairs was not answered directly: show both.

### Q7. Working-hours clock

**Question.**
Working-hours clock: if a complaint is registered outside working hours (e.g. 8 pm or Sunday), does
the clock start at 10 am on the next working day? Is the time allowed in the targets file in hours
or working days? Could you also send the public holiday list?

**Answer.**
I will check with Sunita Joshi whether a complaint registered outside working hours starts its
clock at 10 am on the next working day, and whether the targets file gives hours or working days.
I will also send the public holiday list for the period. Please do not build the working-hours
clock on these assumptions until I reply.

**Decision.**
- Do NOT build the working-hours clock until answered.
- The holiday list will come from the client.

**Open.** Clock start out of hours; hours vs working days in the targets file; holiday list.

### Q8. Duplicates (business rule 7)

**Question.**
Duplicates (rule 7): when two rows share a COMP_NO but differ in status, close date, zone or source,
which row is the complaint? Proposal: the earliest registration time and the latest close time.

**Answer.**
I will check with Sunita Joshi whether the earliest registration time and the latest close time is
the right way to settle a COMP_NO that appears twice, and I will reply on that. Until then, please
keep both rows visible and set the conflicting one aside with a reason code, as the checking rules
require, rather than dropping either row.

**Decision.**
- Until answered: keep both rows visible; set the conflicting one aside with a reason code.
  Never drop either row.

**Open.** The rule for settling a duplicate COMP_NO. A concrete proposal: see follow-up 16.

### Q9. Reference lists

**Question.**
Reference lists: is there an official list of the 12 zones and of complaint types? Which types are
billing (rule 4), and which count as sewer overflow and no water (R19)? Who approves our mapping of
spellings to types?

**Answer.**
I will check with Sunita Joshi on the official zone list, the complaint type list, which types count
as billing and as sewer overflow or no water, and who approves the spelling-to-type mapping, and I
will reply on each. For the zones, please note that Zone 7 was split into 7A and 7B on 1 April 2026,
so the list you use must show both before and after that date.

**Decision.**
- Zone 7 was split into 7A and 7B on 1 Apr 2026. The zone list has validity dates and shows the
  zones both before and after that date.
- The 12-month trend needs a "Zone 7 (7A+7B)" rollup to compare like with like (see follow-up 15).

**Open.** Official zone and type lists; which types are billing, sewer overflow, no water; who
approves the spelling-to-type mapping.

### Q10. Timestamps (BRD open point 6)

**Question.**
Timestamps (open point 6): are all times local (IST)? Could the ISO-format rows (e.g.
2026-03-14T09:00:00) be in UTC? This may explain the month that looks shifted.

**Answer.**
All times in the monthly files are local IST, except the September file. The server was moved that
month and that export came out in UTC, so its times need five and a half hours added. I will check
with Sunita Joshi whether the ISO-format rows in other months carry any different time basis, and I
will reply on that.

**Decision.**
- All files are IST, except September 2026, which is UTC: add 5h30.
- The correction is a rule in code with a stated reason; the raw value is kept.

**Open.** Whether ISO-format rows in other months have a different time basis.

### Q11. Tanker requests (BRD open point 5) and set-aside rows

**Question.**
Tanker requests (open point 5): are they complaints, and do they go into the return? If the
regulator asks for set-aside rows (R5), may we provide them without names and phone numbers
(Annexure A.3)?

**Answer.**
Tanker requests are not complaints. They are requests for service and must be left out of the
complaint return. Mr. Parmar does want a count of tanker requests by zone, shown separately. On
providing set-aside rows to the regulator without names and phone numbers, I will check with Sunita
Joshi against Annexure A.3 and reply on that point.

**Decision.**
- Tanker requests are not complaints and are left out of the complaint return and the measures.
- New small requirement: a separate count of tanker requests by zone.

**Open.** Whether set-aside rows may go to the regulator without names and phone numbers.

## 3. Follow-up questions, not sent yet

The question limit for now is reached. Send these when the channel allows, most important first.

| # | Question | Why we need it | Blocks |
|---|---|---|---|
| 12 | What is the export date of each monthly file? | Needed to decide what counts as still open at export, and for the "pending" figure. | Return, backlog |
| 13 | CLOSE_DT minus 3 days: what about reopened complaints, or when the proxy falls before REG_DT? Is "3 days" exactly 72 hours? | Edge cases of the agreed proxy (Q2). | Time to resolve, Nov 2025 to Mar 2026 |
| 14 | The 90% incident rule for small incidents: round up (an incident of 2 complaints needs both resolved)? | 90% of a small count is not a whole number (Q5). | Incident measures |
| 15 | Zone 7 split: compare pre-April Zone 7 with 7A+7B combined? Does the regulator see 12 or 13 zones from April? | Trend and zone-wise return depend on it (Q9). | Zone ranking, trend |
| 16 | Duplicates: identical rows, load one and set the other aside; differing rows, set both aside until decided (so past months do not change later)? | Proposes a rule for Q8 that keeps returns stable. | Loading, return |
| 17 | The targets file puts CONTAMINATED WATER on the 24-hour clock, but BRD R19 names only sewer overflow and no water as 24-hour. Which is correct? | Source conflict found on 8 Dec. Until answered, the clock per type is read from the targets file and the conflict is flagged. | Time allowed, late repairs |
| 18 | Did the time allowed for any type change during Nov 2025 to Oct 2026? If yes, from which date? | BRD open point 3; never asked. The targets file has no validity dates. | Time allowed, trend |

## 4. BRD open points: where they stand

| BRD open point | Covered by | Status |
|---|---|---|
| 1 Clock stop (RESOLVED or CLOSED) | Q2, follow-up 13 | Agreed, edge cases open |
| 2 Incident resolved | Q5, follow-up 14 | Agreed, rounding open |
| 3 Time allowed changed during the year | follow-up 18 | Not asked yet |
| 4 Non-consumers placed in a zone | Q4, Q9 | Open |
| 5 Tanker requests | Q11 | Agreed |
| 6 September 2026 file | Q10 | Agreed |

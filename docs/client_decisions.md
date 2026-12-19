# Client decisions and open questions

Decision log for the KJSL engagement: every question we sent to the client, the client's
answer in full, and the decision we take from it.

- Client contact: Head of Customer Services. Many answers defer to
  the Regulatory and Quality Officer; those points stay open until she replies.
- Status: 8 Dec 2026 (answers to questions 1 to 11 received by 7 Dec 2026, to follow-ups
  12 to 18 on 8 Dec 2026).
- Question and answer texts are verbatim, except that personal names are replaced by roles in
  [brackets]; greetings and signatures are left out.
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
| 12 | Export date of each file | Open | Use the date from the file's header or metadata if recorded. It is not recorded there. |
| 13 | Proxy edge cases | Open | No proxy time is final; record every edge case met in the report. |
| 14 | 90% rule rounding | Open | Record small incidents separately so the rounding is easy to change. |
| 15 | Zone 7 comparison | Partly agreed | Compare pre-April Zone 7 with 7A+7B combined, and say so in the report. 12 vs 13 zones open. |
| 16 | Duplicate handling proposal | Open | Show the client how a pending decision on differing rows would affect a filed return. |
| 17 | CONTAMINATED WATER clock | Open | BRD is the reference; record the conflict with the targets file. |
| 18 | Targets changed in the year (BRD open point 3) | Agreed | Leak repair: 48 h before 1 Apr 2026, 24 h from then. Time allowed by registration date. |
| 19 | Clock stop on the data | Agreed | Q2 stands: closing date is not used as the finish date. |
| 20 | Resolved before registered | Agreed | Data error: out of time figures, never "within time", counted with numbers. |
| 21 | Set-aside scope | Agreed | Stay in the registered count and the return; left out of time figures only. |
| 22 | Provisional working-hours figures | Open | Own testing only; not in the Monday review or the return. |
| 23 | Working hours in BRD rule 3 | Open | Not agreed either; no working-hours figure in the review or the return. |
| 24 | Type grouping | Open | Exact codes from the official list only; others listed separately. |
| 25 | Differing duplicates | Partly agreed | Count neither row until decided; do not file a month meanwhile. |
| 26 | Type list and leakage lines | Open | Leak variants shown as separate lines; leakage figure labelled incomplete. |
| 27 | Two duplicate rules, two counts | Open | Show both counts with their rules; neither goes to the regulator. |

## 2. Questions and answers in full

### Q1. Monthly file content (R1, R2, R23)

**Question.**
Does each monthly file hold only complaints REGISTERED in that month, with their status as at the
export date? If a complaint appears in two monthly files with a different status or close date,
which version should we keep? (R1, R2, R23)

**Answer.**
Each monthly file should hold the complaints registered in that month, with the status they had at
the export date. I will check with [regulatory officer] whether any complaints appear in more than one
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

**Open.** Edge cases of the proxy: see Q13.

### Q3. Regulator's return

**Question.**
Regulator's return: as at which moment is it calculated, the last day of the month at midnight or
the filing date (10th)? Is an open complaint already past its time at month end "pending" or
"late"? In the sample, % within time = within time / registered (871 / 1,204 = 72), so the
denominator includes pending. Please confirm.

**Answer.**
I will check with [regulatory officer] on the as-at moment for the regulator's return and on how open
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
I will check with [regulatory officer] on the six-hour window, whether "same type" means the exact type or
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
does [regulatory officer] prefer? Is the incident's time allowed the type's time, counted from its first
complaint?

**Answer.**
An incident should count as resolved when 90 per cent of its complaints are resolved. [regulatory officer]
does not want one forgotten complaint to hold an incident open for weeks. I will check with [regulatory officer] whether the incident's time allowed is the type's time counted from its first complaint, and
I will reply on that.

**Decision.**
- An incident is resolved when 90% of its complaints are resolved. This replaces BRD R17
  ("when its last complaint is resolved").

**Open.** The incident's time allowed (the type's time from its first complaint?). Rounding for
small incidents: see Q14.

### Q6. The client's question

**Question.**
Your question: which complaint types count as leak repair? Should "most often" mean the number of
late repairs or the share that were late, by complaints or by incidents? Can you give us
connections per zone, so large zones are not judged unfairly?

**Answer.**
I will check with [regulatory officer] which complaint types count as leak repair, and I will reply on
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
I will check with [regulatory officer] whether a complaint registered outside working hours starts its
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
I will check with [regulatory officer] whether the earliest registration time and the latest close time is
the right way to settle a COMP_NO that appears twice, and I will reply on that. Until then, please
keep both rows visible and set the conflicting one aside with a reason code, as the checking rules
require, rather than dropping either row.

**Decision.**
- Until answered: keep both rows visible; set the conflicting one aside with a reason code.
  Never drop either row.

**Open.** The rule for settling a duplicate COMP_NO. A concrete proposal: see Q16.

### Q9. Reference lists

**Question.**
Reference lists: is there an official list of the 12 zones and of complaint types? Which types are
billing (rule 4), and which count as sewer overflow and no water (R19)? Who approves our mapping of
spellings to types?

**Answer.**
I will check with [regulatory officer] on the official zone list, the complaint type list, which types count
as billing and as sewer overflow or no water, and who approves the spelling-to-type mapping, and I
will reply on each. For the zones, please note that Zone 7 was split into 7A and 7B on 1 April 2026,
so the list you use must show both before and after that date.

**Decision.**
- Zone 7 was split into 7A and 7B on 1 Apr 2026. The zone list has validity dates and shows the
  zones both before and after that date.
- The 12-month trend needs a "Zone 7 (7A+7B)" rollup to compare like with like (see Q15).

**Open.** Official zone and type lists; which types are billing, sewer overflow, no water; who
approves the spelling-to-type mapping.

### Q10. Timestamps (BRD open point 6)

**Question.**
Timestamps (open point 6): are all times local (IST)? Could the ISO-format rows (e.g.
2026-03-14T09:00:00) be in UTC? This may explain the month that looks shifted.

**Answer.**
All times in the monthly files are local IST, except the September file. The server was moved that
month and that export came out in UTC, so its times need five and a half hours added. I will check
with [regulatory officer] whether the ISO-format rows in other months carry any different time basis, and I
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
complaint return. [control room in-charge] does want a count of tanker requests by zone, shown separately. On
providing set-aside rows to the regulator without names and phone numbers, I will check with [regulatory officer] against Annexure A.3 and reply on that point.

**Decision.**
- Tanker requests are not complaints and are left out of the complaint return and the measures.
- New small requirement: a separate count of tanker requests by zone.

**Open.** Whether set-aside rows may go to the regulator without names and phone numbers.

### Q12. Export date of each file

**Question.**
What is the export date of each monthly file?

**Answer.**
I will check with [regulatory officer] for the exact export date of each monthly file and reply on that.
Please use the export date from each file's own header or metadata if it is recorded there, and
tell me in your question if you cannot find it.

**Decision.**
- Use the export date from the file's header or metadata if it is recorded there.
- Checked on 8 Dec 2026: it is not. Each CSV has only a column header row, and all 13 entries in
  the zip carry the same timestamp (26 Nov 2026 06:23), which is when the archive was made, not
  when each month was exported. Not reported back to the client yet.

**Open.** The export date of each file.

### Q13. Proxy edge cases

**Question.**
CLOSE_DT minus 3 days: what about reopened complaints, or when the proxy falls before REG_DT? Is
"3 days" exactly 72 hours?

**Answer.**
I will check with [regulatory officer] on the reopened complaints and on the case where the proxy falls
before the registration date, and I will reply on both. On the three days, the system's timer is
three days, so I will confirm with her whether that means exactly 72 hours or calendar days. Until I
reply, please do not treat any proxy time as final, and record each case you meet in the report.

**Decision.**
- No proxy time is final. "3 days" (72 hours or calendar days) is a parameter.
- Every edge case met (reopened complaint; proxy before REG_DT) is flagged on the row and counted
  in the report.

**Open.** Reopened complaints; proxy before REG_DT; 72 hours vs calendar days.

### Q14. Rounding of the 90% incident rule

**Question.**
The 90% incident rule for small incidents: round up (an incident of 2 complaints needs both
resolved)?

**Answer.**
I will check with [regulatory officer] how she wants a fraction handled, since 90 per cent of two complaints
is 1.8. The rule exists so that one forgotten complaint does not hold an incident open for weeks,
and I will reply on the rounding. Until then, please record the small incidents separately so the
choice is easy to change.

**Decision.**
- Rounding is a parameter.
- Incidents where 90% of the complaint count is not a whole number (for example 2 complaints:
  1.8) are flagged, so results can be shown under either rounding and the choice changed later.

**Open.** How the fraction is handled.

### Q15. Zone 7 comparison

**Question.**
Zone 7 split: compare pre-April Zone 7 with 7A+7B combined? Does the regulator see 12 or 13 zones
from April?

**Answer.**
Zone 7 was split into 7A and 7B on 1 April 2026, so the data before April will show Zone 7 alone.
For comparison, pre-April Zone 7 should be set against 7A and 7B combined, and the report should
say so. On whether the regulator sees 12 or 13 zones from April, I will check with [regulatory officer] and
reply on that point.

**Decision.**
- Before 1 Apr 2026 the data shows Zone 7 only.
- For comparisons over time, pre-April Zone 7 is set against 7A and 7B combined
  ("Zone 7 (7A+7B)" rollup), and the report says so.

**Open.** Whether the regulator sees 12 or 13 zones from April.

### Q16. Duplicate handling proposal

**Question.**
Duplicates: identical rows, load one and set the other aside; differing rows, set both aside until
decided (so past months do not change later)?

**Answer.**
I will check with [regulatory officer] on this, since she owns the duplicate rules. Any approach must leave
each month's return unchanged when later months are loaded, so please show me how a pending decision
on differing rows would affect a return already filed. I will reply on the identical-row case and
the differing-row case separately.

**Decision.**
- Interim handling from Q8 stands: both rows visible, the conflicting one set aside with a reason code.
- Action for us: show the client, with numbers, how a pending decision on differing rows would
  affect a return already filed.

**Open.** Identical-row case and differing-row case (answered separately).

### Q17. CONTAMINATED WATER clock

**Question.**
The targets file puts CONTAMINATED WATER on the 24-hour clock, but BRD R19 names only sewer overflow
and no water as 24-hour. Which is correct?

**Answer.**
I will check with [regulatory officer], since the clock for each complaint type is her decision, and I will
reply on CONTAMINATED WATER. Until then, please treat the Business Requirements Document as the
reference and record the conflict with the targets file in your report. Do not change the clock for
that type until I confirm.

**Decision.**
- The BRD is the reference until confirmed; the conflict with the targets file is recorded in the report.
- The clock for CONTAMINATED WATER is a parameter, not hard-coded.

**Open.** The clock for CONTAMINATED WATER. The answer can be read two ways ("BRD is the
reference" suggests the working-hours clock; "do not change the clock" suggests keeping 24X7 from
the targets file).

### Q18. Time allowed changed during the year (BRD open point 3)

**Question.**
Did the time allowed for any type change during Nov 2025 to Oct 2026? If yes, from which date?

**Answer.**
Yes. Leak repair went from 48 hours to 24 hours on 1 April 2026, when the regulator's rules took
effect. The targets file shows only the new figure, so for complaints before that date you must use
48 hours. Please apply each time allowed by the date the complaint was registered.

**Decision.**
- Time allowed has validity dates. Leak repair: 48 hours for complaints registered before
  1 Apr 2026, 24 hours from 1 Apr 2026 (the targets file shows only the new figure).
- Time allowed is looked up by the complaint's registration date.

**Open.** Which raw types count as leak repair is still Q6.

### Q19. Clock stop on the data (follow-up to Q2)

**Question.** (19 Dec 2026)
Dear [client contact], in your data the date when a complaint was resolved is always 3 days before the date when it was closed, and for most complaints this means it was resolved before it was even registered. May we use the closing date as the date when the work was finished?

**Answer.**
No, please do not use the closing date as the finish date. CLOSED is only the system's automatic three-day timer, so the work finished on the resolved date. For complaints before April 2026, use CLOSE_DT minus three days and say so in the report. From April 2026, use RESOLVED_DT. Please list the complaints where

(The answer arrived cut off after the last word.)

**Decision.**
- Q2 stands: the closing date is not used as the finish date.

**Open.** The end of the last sentence.

### Q20. Complaints resolved before they were registered

**Question.** (19 Dec 2026)
Dear [client contact], we will use the resolved date as you asked. But for most complaints it is earlier than the registration date, so we cannot tell how long the work took. Should these complaints be left out of the time figures and counted separately, or counted as resolved within time?

**Answer.**
Do not count them as resolved within time. Leave them out of the time-to-close figures and report them separately as a count with their complaint numbers, so the Monday review can see how many there are. Where the resolved date is earlier than the registration date, it is a data error, and the row should be set aside with a reason code, not corrected. Please also finish the list you were sending me of complaints where the dates do not make sense.

**Decision.**
- Never counted as resolved within time; left out of time-to-close figures.
- Reported separately: a count with complaint numbers, visible to the Monday review.
- The dates are not corrected.

**Open.** Scope of "set aside": answered in Q21.

### Q21. Set-aside scope and the list of complaints

**Question.** (19 Dec 2026)
Dear [client contact], there are 22,702 complaints that were resolved before they were registered, which is about 86 out of every 100, in every month. We have the list of their numbers, but it is too long for this chat, so how should we send it to you? Also, please confirm one point: should these complaints still be counted as registered complaints in your monthly report to the regulator, and only be left out of the time figures?

**Answer.**
Please send the list as a CSV file with one row per complaint: complaint number, zone, registration date and resolved date. Attach it to your Client tab message or email it to me, and I will pass it to [regulatory officer].

Yes. These complaints stay in the registered count in the monthly report to the regulator. They are left out only of the time-to-close figures, and the report should show them as a separate count with their complaint numbers.

Because the pattern is the same in every month, please also tell us in the report that the resolved dates in the register appear to be wrong for these complaints.

**Decision.**
- These complaints stay in the registered count, including the regulator's return.
- They are left out only of time-to-close figures; the report shows their count and complaint numbers.
- The report states that the resolved dates in the register appear to be wrong for them.
- Action: send the CSV (complaint number, zone, registration date, resolved date). Not sent yet.

**Open.** Nothing on this question.

### Q22. Provisional working-hours figures (follow-up to Q7)

**Question.** (19 Dec 2026)
Dear [client contact], we understand that [regulatory officer] has not yet decided how to count working hours, but without it we cannot tell you which zones repair leaks late. May we show provisional figures, clearly marked as not agreed, counting only 10:00 to 17:30 from Monday to Saturday, without public holidays? We can change this as soon as she decides.

**Answer.**
I will check the working-hours rule with [regulatory officer] and reply once she has answered. Please do not use the 10:00 to 17:30, Monday to Saturday schedule as the basis for any figure yet, because I have not approved it. You may work on provisional figures for your own testing, but mark them clearly as not agreed and keep them out of the Monday review and the regul

(The answer arrived cut off after the last word.)

**Decision.**
- Working-hours figures may be computed for our own testing only, marked as not agreed.
- They are kept out of the Monday review and, as the cut-off sentence indicates, the regulator's return.

**Open.** The working-hours rule (Q7). BRD business rule 3 states 10:00 to 17:30, Monday to Saturday;
this answer says the schedule is not approved.

### Q23. Working hours as stated in BRD business rule 3

**Question.** (19 Dec 2026)
Dear [client contact], the requirements document you reviewed already lists working hours as 10 am to 5.30 pm, Monday to Saturday, among the agreed business rules. May we use that agreed rule, and mark as not agreed only the points about holidays and complaints registered outside working hours?

**Answer.**
I have not yet confirmed the working-hours rule with [regulatory officer], so please keep the 10:00 to 17:30, Monday to Saturday schedule marked as not agreed. The holiday and out-of-hours points are also still open, so you may not treat any of them as agreed. I will reply as soon as [regulatory officer] has decided, and until then the Monday review and the regulator figures should not use it.

**Decision.**
- The whole working-hours rule, including BRD business rule 3, is treated as not agreed.
- No working-hours figure in the Monday review or the regulator's figures until the client replies.

**Open.** The working-hours rule (Q7).

### Q24. Grouping of complaint types (follow-up to Q6, Q9)

**Question.** (19 Dec 2026)
Dear [client contact], the complaint types are written in many different ways, so we plan to group them like this: "Leak" and "Leakage - Main Line" count as leakage, "No supply" and "No water supply" count as no water, "LOW PR." counts as low pressure, and "Chamber overflow" and "Sewerage overflow" count as sewer overflow. For your question about late leak repairs we would count only the leakage group. Is this correct?

**Answer.**
Not yet. I will check the grouping with [regulatory officer] before you use it. Please base each group on the official complaint type list and match the register's exact type codes to it, not on similar names. Leak repair is the target that matters for the late-repair answer, so please confirm with me which types are in the leakage group before any figure is shown. Any type you cannot match should be listed separately, not grouped by guess.

**Decision.**
- The proposed grouping is not approved.
- Types are matched to the official complaint type list by exact code; unmatched types are listed
  separately.
- No leak-repair figure is shown until the client confirms the leakage group.

**Open.** The official complaint type list (also Q9); the members of the leakage group.

### Q25. Differing duplicates and filed returns (follow-up to Q16)

**Question.** (19 Dec 2026)
Dear [client contact], you asked how the duplicate decision affects a filed report. There are 752 complaint numbers that appear twice, each time within the same month: 201 pairs are identical and 551 pairs differ. We now count the first one of each pair. If it is later decided to set both aside when they differ, the registered complaints over the twelve months would be 551 fewer, so reports already filed would change. May we keep counting the first one?

**Answer.**
No. Do not keep counting the first one for the 551 pairs that differ until [regulatory officer] has decided how to treat them. A monthly return to the regulator must not change when later months are loaded, so the rule must be settled before any month is filed.

**Decision.**
- For differing pairs, neither row is counted until [regulatory officer] decides (loader setting
  `set_both_aside`). This replaces the interim reading of Q8.
- No month is treated as ready to file while the rule is open.

**Open.** The final rule for differing rows; the identical-row case (Q16).

### Q26. Official type list and the leakage lines

**Question.** (19 Dec 2026)
Dear [client contact], we do not have the official complaint type list, only the six types in your targets file. Could you send the official list with its codes? Until then we plan to count only complaints written exactly as "Leakage" as leakage, and to list "Leak", "Leakage." and "Leakage - Main Line" separately. Is that correct for the leakage group?

**Answer.**
I will ask [regulatory officer] for the official complaint type list with its codes and send it to you when I have it. Do not use the targets file's six types as the full list, because it does not cover every type in the register.

Your interim plan is not correct. Counting only the exact text "Leakage" would leave out complaints that are clearly leak repairs, so the late-repair answer would be wrong. Please keep "Leak", "Leakage." and "Leakage - Main Line" as separate lines in the report until the official list is confirmed, and do not add them to the leakage figure yet.

**Decision.**
- "Leak", "Leakage." and "Leakage - Main Line" are shown as separate lines and not added to the
  leakage figure.
- Any leakage figure is labelled incomplete until the official list is confirmed.
- The six types of the targets file are not treated as the full list.

**Open.** The official complaint type list with codes.

### Q27. Corrected count of complaints resolved before registration

**Question.** (19 Dec 2026)
Dear [client contact], the number of complaints resolved before they were registered is now 22,286, not the 22,702 I told you before, because we no longer count either row when two rows with the same number differ. The list matches the new number.

**Answer.**
Thank you for the correction. I cannot accept the new figure as settled, because the rule behind it has not been agreed. Dropping both rows whenever two rows with the same number differ is the same decision as setting aside the 551 differing pairs, which [regulatory officer] has still to decide. Please keep the 22,702 count and the 22,286 count as separate lines in the report, each labelled with its rule, until she decides.

On the resolved-before-registered complaints themselves, I will ask [regulatory officer] how these should be treated and reply once she has answered. Please do not use either figure in anything that goes to the regulator.

**Decision.**
- The report shows both counts, each labelled with its rule: 22,702 (first row of a differing pair
  counted) and 22,286 (neither row counted).
- Neither figure goes into anything for the regulator.
- The treatment of complaints resolved before registration, answered in Q20 and Q21, is to be put to
  [regulatory officer]; we treat it as provisional again.

**Open.** The duplicate rule (Q16, Q25); the treatment of resolved-before-registered complaints.
Q25 ruled out counting the first row and this answer does not accept counting neither as settled.

## 3. BRD open points: where they stand

| BRD open point | Covered by | Status |
|---|---|---|
| 1 Clock stop (RESOLVED or CLOSED) | Q2, Q13 | Agreed; edge cases open |
| 2 Incident resolved | Q5, Q14 | Agreed; rounding open |
| 3 Time allowed changed during the year | Q18 | Agreed: leak repair 48 h before 1 Apr 2026, 24 h after |
| 4 Non-consumers placed in a zone | Q4, Q9 | Open |
| 5 Tanker requests | Q11 | Agreed |
| 6 September 2026 file | Q10 | Agreed |

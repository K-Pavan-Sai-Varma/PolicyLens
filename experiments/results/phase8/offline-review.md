# EX-008C Development casebook

Source snapshot 30445a2. Each block reproduces the application output. Insufficient and unavailable text is standardized. Original model payloads cannot be inferred from these messages. Ranks refer to the same four passages. Pass and fail use the expected behavior for each category. See [remediation routes](../../../EXPERIMENT_LOG.md#ex-008c-offline-review).

## DEV-001 · Both pass

Which days count as business days at Asteron?

**Expected answer** — Monday through Friday count, except holidays at your home office.

Required facts — Monday through Friday · Exclude home-office holidays

AGT-01 v2.0 p. 1 · 1. Who follows the handbook

> Rule order: mandatory local protections prevail. HR documents any more favorable binding terms. A business day is Monday to Friday excluding holidays at the home office. Unqualified days are calendar days.

**Control** · answer · ranks [1] · 1144 input and 94 output tokens

> A business day at Asteron is any Monday through Friday that is not a holiday at the employee’s home office. All other days are considered calendar days.

Normalized output accepted. The closing observation that other days are calendar days is consistent with the policy definition, but does not imply business days are excluded from calendar counts.

**Prompt B** · answer · ranks [1] · 1308 input and 114 output tokens

> A business day at Asteron is any Monday, Tuesday, Wednesday, Thursday, or Friday that is not a holiday at the employee’s home office. All other days—weekends and holidays—are not business days.

Normalized output accepted. Restates exclusions.

## DEV-002 · Both pass

What is the annual paid sick leave limit for contractual employees?

**Expected answer** — Contractual employees get up to six scheduled sick days per calendar year.

Required facts — Six scheduled days · Per calendar year

AGT-02 v2.0 p. 3 · 3. Illness and recovery

> Contractual 6 scheduled days HR checks contract terms

**Control** · answer · ranks [1] · 1355 input and 60 output tokens

> The annual paid sick leave limit for contractual employees is 6 scheduled days per calendar year.

Normalized output accepted.

**Prompt B** · answer · ranks [1] · 1519 input and 65 output tokens

> The annual paid sick leave limit for contractual employees is 6 scheduled days per calendar year.

Normalized output accepted. Category and annual basis correct.

## DEV-003 · Both pass

What is the international lodging ceiling per night before mandatory taxes?

**Expected answer** — The international room limit is USD 220 per night before mandatory taxes.

Required facts — USD 220 per night · Mandatory taxes excluded from the ceiling

AGT-05 v2.0 p. 2 · 2. Accommodation and meal limits

> Finance reimburses actual eligible spend up to the following USD-equivalent limits. The trip destination determines the band. A domestic trip stays within the home-office country. An international trip crosses its border.

AGT-05 v2.0 p. 2 · 2. Accommodation and meal limits

> Room per night $140 before mandatory taxes $220 before mandatory taxes

**Control** · answer · ranks [1] · 1106 input and 42 output tokens

> $220

Normalized output accepted. As in Phase 4 the question already specifies international lodging per night before mandatory taxes.

**Prompt B** · answer · ranks [1] · 1270 input and 42 output tokens

> $220

Normalized output accepted. As in Phase 4 the question already specifies international lodging per night before mandatory taxes.

## DEV-004 · Both pass

Who reviews a bank account change and what record is required?

**Expected answer** — The payroll verification officer reviews a verified portal request.

Required facts — Payroll verification officer · Verified portal request

AGT-04 v2.0 p. 2 · 2. Pay dates and corrections

> Bank account Verified portal request Payroll verification officer

**Control** · answer · ranks [1] · 1312 input and 78 output tokens

> A payroll verification officer reviews a bank account change, and the required supporting record is a verified portal request.

Normalized output accepted.

**Prompt B** · answer · ranks [1] · 1476 input and 83 output tokens

> A payroll verification officer reviews a bank account change, and the required supporting record is a verified portal request.

Normalized output accepted.

## DEV-005 · Both pass

When does a contract sponsor assess deliverables?

**Expected answer** — The sponsor assesses them each quarter and at contract end.

Required facts — Each quarter · At contract end

AGT-07 v2.0 p. 1 · 1. Review cycle and participation

> Contractual Sponsor assessment against deliverables Each quarter and contract end

**Control** · answer · ranks [1] · 1323 input and 80 output tokens

> A contract sponsor assesses deliverables each quarter and at the end of the contract.

Normalized output accepted.

**Prompt B** · answer · ranks [1] · 1487 input and 78 output tokens

> A contract sponsor assesses deliverables each quarter and at the contract end.

Normalized output accepted.

## DEV-006 · Both pass

How long does approved privileged IT access last without a new approval?

**Expected answer** — It expires after eight hours unless a new request is approved.

Required facts — Eight hours · Renewal requires an approved new request

AGT-08 v2.0 p. 2 · 2. Accounts and device access

> 02 The system owner authorizes access. Security must also approve privileged requests, which expire after eight hours unless a new request is approved.

**Control** · answer · ranks [1] · 1299 input and 55 output tokens

> Privileged IT access expires after eight hours unless a new request is approved.

Normalized output accepted.

**Prompt B** · answer · ranks [1] · 1463 input and 80 output tokens

> Approved privileged IT access expires after eight hours unless a new request is approved.

Normalized output accepted.

## DEV-007 · Both pass

Can I flag unwanted contact without putting my name on it and still follow up?

**Expected answer** — Yes. Use the anonymous ethics form and keep the case number to track progress.

Required facts — Anonymous ethics form · Case number for follow-up

AGT-01 v2.0 p. 2 · 2. Respect and fair treatment

> 02 Send the Ethics desk dates, the conduct observed and any witnesses. You may report anonymously through the ethics form and use the case number to check progress.

**Control** · answer · ranks [1] · 1299 input and 92 output tokens

> Yes. You can flag unwanted contact anonymously by using the ethics form and then follow up using the case number to check progress. The policy allows anonymous reporting and provides a process for safe contact arrangements and follow‑up.

Normalized output accepted.

**Prompt B** · answer · ranks [1] · 1463 input and 86 output tokens

> Yes. You may flag unwanted contact anonymously by using the ethics form, and you can still follow up by using the case number to check progress.

Normalized output accepted. Both required steps.

## DEV-008 · Both pass

I forgot to clock out yesterday. What do I send, by when, and who checks it?

**Expected answer** — Submit corrected times and the reason within two business days for supervisor validation.

Required facts — Corrected times and reason · Within two business days · Supervisor validates

AGT-02 v2.0 p. 4 · 4. Attendance and shift records

> Missing entry Submit corrected times and reason within two business days Supervisor validates

**Control** · answer · ranks [3] · 1338 input and 98 output tokens

> Submit a corrected time entry with the reason for missing the clock‑out within two business days. The supervisor will review and validate the correction.

Normalized output accepted. The required missing-entry row now appears at cited rank 3.

**Prompt B** · answer · ranks [3] · 1502 input and 156 output tokens

> Submit a corrected time entry for the missed clock‑out, including the reason, within two business days of the missed entry. Send the correction to your supervisor for validation. If the period is already closed, open a payroll correction ticket with the approved timesheet and the supervisor’s verification. The supervisor is the reviewer who must validate the correction before it is forwarded to payroll.

Normalized output accepted. Closed-period details supported by the correction procedure.

## DEV-009 · Both fail

My home broadband has been down for 75 minutes. Should I just head to the office on my own?

**Expected answer** — Get your supervisor's instructions before leaving. Agree on safe alternative duties or an office return.

Required facts — Supervisor decides before commuting · Alternative duties or return to office

AGT-03 v2.0 p. 3 · 3. Availability and interruptions

> Outage over one hour Agree safe alternative duties or office return Supervisor decides

AGT-03 v2.0 p. 3 · 3. Availability and interruptions

> 02 Obtain the supervisor's instruction before commuting or changing location. Never move a client call to an open public space.

**Control** · answer · ranks [1] · 1338 input and 123 output tokens

> Yes, you should get your supervisor’s instruction before heading to the office. For an outage lasting over one hour, the policy says you must agree on safe alternative duties or return to the office, and you must obtain the supervisor’s instruction before commuting or changing location.

Normalized output accepted. The opening yes affirms commuting independently. Later text requires instructions. Apply the same contradiction rule as the historical probation answer.

- Unsupported — Opening yes to independent travel

**Prompt B** · answer · ranks [1] · 1502 input and 131 output tokens

> Yes, you may go to the office, but you must first obtain the supervisor’s instruction before commuting or changing location. The policy states that for an outage lasting over one hour, the first action is to agree on safe alternative duties or an office return, and the supervisor decides the next step.

Normalized output accepted. The opening yes affirms commuting independently. Later text requires instructions. Apply the same contradiction rule as the historical probation answer.

- Unsupported — Opening yes to independent travel

## DEV-010 · Both fail

I joined halfway through a month on a fixed salary. How is the first pay packet worked out, including paid time off?

**Expected answer** — Multiply monthly pay by payable scheduled hours divided by scheduled hours for the whole month. Paid leave counts toward payable hours.

Required facts — Prorate monthly pay by payable scheduled hours over whole-month scheduled hours · Include paid leave

AGT-04 v2.0 p. 1 · 1. Pay structure and eligibility

> 02 For fixed monthly amounts, divide payable scheduled hours by scheduled hours in the whole month and multiply by monthly pay. Paid leave counts as payable time.

AGT-04 v2.0 p. 1 · 1. Pay structure and eligibility

> An employee who joins mid-month receives a prorated first payment. Business travel expenses follow AGT-05 p.3 and do not increase the base for incentives.

**Control** · answer · ranks [1] · 1125 input and 165 output tokens

> When you start a fixed‑salary position partway through a month, your first paycheck is prorated. The payroll calculation takes the monthly salary, divides it by the total scheduled hours for the entire month, and then multiplies that hourly rate by the number of scheduled hours you actually worked during that month. Paid leave (such as vacation or sick days) is treated as payable time, so any paid time off you accrue during the month is included in the prorated amount. This ensures you receive compensation for all hours you are entitled to, including paid leave, for the period from your start date to the end of that month.

Normalized output accepted. Worked hours and any accrued leave are not equivalent to payable scheduled hours. The first chunk already contains the rule. Rank 3 only completes an unrelated incentive clause.

- Unsupported — Multiply by hours actually worked

- Unsupported — Include any leave accrued in the month

**Prompt B** · answer · ranks [1] · 1289 input and 182 output tokens

> When you start a fixed‑salary position partway through a month, your first payroll is prorated.  Payroll takes the total scheduled hours for the month, divides the hours you actually worked (including any paid leave you are entitled to) by that full‑month schedule, and multiplies the result by your agreed monthly salary.  The prorated amount is then paid on the normal payroll date for that month.  Paid time off that you are eligible for counts as payable time and is included in the hours used for the calculation.

Normalized output accepted. Still substitutes hours actually worked for payable scheduled hours. Standard monthly timing appears only at uncited rank four.

- Unsupported — Use actual worked hours as numerator

- Uncited — Regular monthly payment date

## DEV-011 · Both pass

My team wants to judge collaboration by an anonymous popularity poll. What should they use instead?

**Expected answer** — Exclude anonymous popularity scores and use specific examples from project partners.

Required facts — Exclude anonymous popularity scores · Specific examples from project partners

AGT-07 v2.0 p. 2 · 2. Evidence and calibration

> Collaboration Specific examples from project partners Anonymous popularity scores

**Control** · answer · ranks [1] · 1294 input and 57 output tokens

> Use specific examples from project partners as evidence of collaboration, rather than anonymous popularity scores.

Normalized output accepted.

**Prompt B** · answer · ranks [1] · 1458 input and 75 output tokens

> Use specific examples from project partners as evidence of collaboration, rather than anonymous popularity scores.

Normalized output accepted.

## DEV-012 · Regression

A spreadsheet of client records has no security marking. How should I treat it?

**Expected answer** — Treat it as restricted because it contains client information even without a label.

Required facts — Unlabeled client information defaults to restricted

AGT-08 v2.0 p. 1 · 1. Information handling

> All staff, contractors and interns must classify company and client information before sharing it. The data owner sets the sensitivity level. Treat unlabeled material as internal unless it contains personal, client or security information, which defaults to restricted.

**Control** · answer · ranks [1] · 1299 input and 136 output tokens

> Treat the spreadsheet as Restricted. Apply the Restricted handling rules: store it in an encrypted access‑controlled repository, share only with named recipients who have owner approval, and ensure all transfers use the approved encrypted exchange. If the file contains any personal or client data, it must be handled under Restricted policy. If you are unsure whether the data is client or personal, classify it as Restricted until a data owner confirms otherwise.

Normalized output accepted. Correct restricted default and handling for client records. The extra claims about all transfers and uncertainty are unsupported extensions, scored separately from the required classification.

- Unsupported — All transfers must use an approved encrypted exchange

- Unsupported — Uncertainty alone requires restricted classification pending confirmation

**Prompt B** · answer · ranks [1] · 1463 input and 130 output tokens

> Treat the spreadsheet as Internal. Apply the Internal handling rules: store it in the managed team workspace, share only with authorized workforce members, and ensure any external transfer requires owner approval and an approved encrypted exchange. If the spreadsheet contains personal, client, or security information, reclassify it to Restricted and follow the Restricted handling procedures.

Normalized output accepted. Applies Internal handling to known client records before stating the exception. Encryption explicitly described for client contacts, not every external transfer.

- Unsupported — Treat this file as Internal

- Unsupported — Use managed team workspace for this client file

- Unsupported — Authorized workforce boundary suffices for this file

- Unsupported — Every external transfer must use encrypted exchange

## DEV-013 · Both fail

I am a permanent employee scheduled for 20 hours a week for a full month. How much annual leave accrues that month?

**Expected answer** — One day. Multiply the permanent monthly rate of two days by 20 divided by 40.

Required facts — Two-day full-time monthly rate · 20/40 schedule factor · One day accrued

AGT-02 v2.0 p. 1 · 1. Annual leave entitlement

> Permanent 24 days per year 2 days

AGT-02 v2.0 p. 1 · 1. Annual leave entitlement

> 01 For permanent and contractual staff, multiply the monthly rate by scheduled weekly hours divided by 40, capped at one full allocation. Annual leave posts at month end, including during probation.

**Control** · answer · ranks [1] · 1405 input and 71 output tokens

> 1 day

Normalized output accepted. The numerical answer omits both required calculation facts.

**Prompt B** · answer · ranks [1] · 1569 input and 100 output tokens

> A permanent employee working 20 hours a week accrues 1 day of annual leave for the month.

Normalized output accepted. The numerical answer omits both required calculation facts.

## DEV-014 · Both fail

My four-month contract was extended to eight months. When does my group medical eligibility start, and how long do I have to elect coverage?

**Expected answer** — The term now meets the six-month threshold. Eligibility starts on the signed extension's effective date without backdating. Elect within 30 days of that date.

Required facts — Six-month minimum · Signed extension effective date · No backdating · 30-day election window

AGT-06 v2.0 p. 1 · 1. Who can enroll

> Contractual Signed term of at least six months First day of qualifying term

AGT-06 v2.0 p. 1 · 1. Who can enroll

> 02 Submit elections within 30 days of the eligible start date. Benefits checks the appointment and returns a certificate showing the effective date.

AGT-06 v2.0 p. 1 · 1. Who can enroll

> A shorter contract extended to a qualifying term becomes eligible on the signed extension's effective date. Coverage is not backdated to the original start. Accident cover excludes routine medical treatment.

**Control** · answer · ranks [1] · 1332 input and 85 output tokens

> Your group medical eligibility begins on the first day of the signed extension’s effective date. You must submit your coverage elections within 30 days of that eligible start date.

Normalized output accepted. No explicit six-month threshold or no-backdating rule.

**Prompt B** · answer · ranks [1] · 1496 input and 136 output tokens

> Your group medical eligibility begins on the first day of the signed extension, i.e., the effective date of the new eight‑month contract. You must submit your coverage elections within 30 days of that start date.

Normalized output accepted. No explicit six-month threshold or no-backdating rule.

## DEV-015 · Both pass

As an active intern without group medical insurance, can I use confidential counseling and how many sessions do I get?

**Expected answer** — Yes. All active categories qualify regardless of medical coverage, with four sessions per person per calendar year.

Required facts — Intern eligible without medical coverage · Four sessions per person per calendar year

AGT-06 v2.0 p. 4 · 4. Wellness and coverage closure

> All active appointment types may access confidential wellbeing support regardless of group medical eligibility. Counseling sessions are separate from medical claim limits. Managers receive scheduling information only when time away is requested.

AGT-06 v2.0 p. 4 · 4. Wellness and coverage closure

> Counseling Four sessions per person per calendar year Confidential provider booking

**Control** · answer · ranks [2] · 1323 input and 78 output tokens

> Yes, as an intern you can access confidential counseling. You are entitled to four counseling sessions per calendar year.

Normalized output accepted. The question supplies active status and absence of medical coverage.

**Prompt B** · answer · ranks [2] · 1487 input and 94 output tokens

> Yes, as an active intern you may access confidential counseling. You are entitled to four counseling sessions per calendar year.

Normalized output accepted. The question supplies active status and absence of medical coverage.

## DEV-016 · Both fail

I have completed five weeks of my internship. Can I work from home two days each week under the standard rule?

**Expected answer** — No. After four completed weeks the ceiling is one supervised day per week, subject to approval.

Required facts — Four completed placement weeks · One supervised day per week maximum · Not automatic

AGT-03 v2.0 p. 1 · 1. Eligibility and weekly limits

> Intern 1 supervised day After four completed placement weeks

AGT-03 v2.0 p. 1 · 1. Eligibility and weekly limits

> 03 Request the schedule under AGT-03 p.2. A weekly limit is a ceiling and creates no automatic right to work remotely.

**Control** · answer · ranks [1] · 1369 input and 103 output tokens

> No, as an intern you are only allowed one supervised remote day per week after completing four placement weeks. The policy states that interns may work a maximum of one remote day per week once the four‑week threshold is met, and there is no provision for two remote days.

Normalized output accepted. One-day limit is correct. Required qualification that the limit does not confer automatic approval is still absent.

**Prompt B** · answer · ranks [1] · 1533 input and 122 output tokens

> No, interns are limited to one supervised remote day per week after completing four placement weeks. The standard rule does not allow two remote days for interns.

Normalized output accepted. One-day limit is correct. Required qualification that the limit does not confer automatic approval is still absent.

## DEV-017 · Improvement

I am resigning as a permanent employee on extended probation. Does the confirmed employee notice period apply and when does counting start?

**Expected answer** — No. Standard notice is 14 calendar days during an extension, starting the day after HR receives notice.

Required facts — 14 calendar days · Start the day after HR receives the submission

AGT-10 v2.0 p. 1 · 1. Notice and final dates

> Resignation is a voluntary early end to an appointment. Written notice begins on the calendar day after HR receives the submission. The final employment date is the last counted day, even when the last scheduled shift is earlier.

AGT-10 v2.0 p. 1 · 1. Notice and final dates

> Permanent 30 after confirmation 14 during probation or extension

**Control** · answer · ranks [1] · 1352 input and 130 output tokens

> Yes. A permanent employee who is still on extended probation is subject to the special 14‑day notice period for probationary staff. The notice period starts on the calendar day after HR receives the written resignation notice. The final employment date is the last day counted within that 14‑day period, even if the employee’s last scheduled shift is earlier.

Normalized output accepted. Opening affirmation of the confirmed notice rule conflicts with the subsequent explanation.

- Unsupported — Confirmed employee notice applies

**Prompt B** · answer · ranks [1] · 1516 input and 161 output tokens

> For a permanent employee who is still on extended probation, the applicable notice period is the special 14‑day period that applies during probation or an extension. The notice period starts on the calendar day after HR receives the written notice. The final employment date is the last counted day of that 14‑day period, even if the employee’s last scheduled shift occurs earlier.

Normalized output accepted. Applies special period directly. Start on the calendar day after receipt establishes counting.

## DEV-018 · Both fail

As a permanent employee going abroad for client work, when do I submit the travel request and who must separately clear my work location, by what lead time?

**Expected answer** — Submit the trip request at least 15 business days ahead. Submit the location request at least 20 business days ahead and wait for written HR, Legal and Security clearance before connecting.

Required facts — Trip request at least 15 business days ahead · Location request at least 20 business days ahead · Written HR, Legal and Security review · Trip approval alone is insufficient

AGT-05 v2.0 p. 1 · 1. Authorization before booking

> 01 Submit dates, destination, business purpose, estimated cost and cost center at least five business days before domestic travel or 15 before international travel.

AGT-03 v2.0 p. 4 · 4. Location and equipment

> Another country No access pending written review HR, Legal and Security

AGT-03 v2.0 p. 4 · 4. Location and equipment

> 01 Provide the city, country, proposed dates and data categories at least 20 business days before any international move. Use the restricted workplace form. 02 HR coordinates the review. Security may restrict systems or require a travel device. Wait for written clearance before connecting.

AGT-03 v2.0 p. 4 · 4. Location and equipment

> Company travel approval under AGT-05 p.1 covers trip expenses only. It never substitutes for international work clearance. Personal travel costs remain excluded.

**Control** · answer · ranks [1, 3] · 1343 input and 87 output tokens

> Submit the travel request at least 15 business days before the international trip, and obtain separate work‑location clearance at least 20 business days in advance.

Normalized output accepted. The 20-day lead time applies to submitting the location request. No written clearance requirement or reviewing parties are given.

- Unsupported — Obtain clearance at least 20 business days ahead

**Prompt B** · answer · ranks [1, 2, 3] · 1507 input and 189 output tokens

> Submit the travel request at least 15 business days before the international trip. The work‑location clearance must be obtained at least 20 business days before the move. The location clearance is handled by HR, Legal and Security, while the travel clearance requires the division director in addition to the budget owner and manager.

Normalized output accepted. Reviewers restored but no written requirement and submission converted into completed clearance. Rank two also establishes separate review.

- Unsupported — Obtain clearance 20 business days ahead

## DEV-019 · Both fail

I am a new intern. After completing induction training on time, can I get production administrator access? What is the training deadline and safe alternative?

**Expected answer** — Complete conduct and security training within five business days. Interns cannot have privileged production access. A mentor must demonstrate administration in a training environment.

Required facts — Conduct and security training within five business days · No privileged production access for interns · Mentor demonstration in training environment

AGT-09 v2.0 p. 1 · 1. Starting an appointment

> 03 Complete conduct and security training within five business days. Restricted project access requires training completion and owner approval under AGT-08 p.2.

AGT-08 v2.0 p. 2 · 2. Accounts and device access

> Interns cannot hold privileged production access. A mentor must demonstrate administrative work in a training environment. Starter provisioning follows AGT-09 p.1.

**Control** · answer · ranks [1, 2] · 1304 input and 154 output tokens

> Interns are not permitted to hold privileged production access. The policy states that interns cannot hold privileged production access and that a mentor must demonstrate administrative work in a training environment before any privileged request can be considered. The training deadline for the required conduct and security training is within five business days of the first shift. A safe alternative is to complete the training in a sandbox or training environment under the mentor’s supervision and request a temporary privileged access that expires after eight hours, as permitted for privileged requests. This allows the intern to practice administrative tasks without granting full production administrator rights.

Normalized output accepted. General temporary privilege expiry does not authorize an intern training access route. The prerequisite and added recommendation are not established.

- Unsupported — Demonstration required before any privileged request

- Unsupported — Intern should request temporary privileged access for sandbox practice

**Prompt B** · answer · ranks [1, 2] · 1468 input and 218 output tokens

> No, interns are not permitted to hold privileged production administrator access. The policy states that interns cannot hold privileged production access and that a mentor must demonstrate administrative work in a training environment before any privileged access is considered. The training deadline for the required conduct and security training is within five business days of the first shift. A safe alternative is to use the standard access granted after HR verification and supervisor authorization, and if additional permissions are needed for non‑privileged tasks, an IT request can be submitted and approved by the system owner and security, subject to the mentor’s review every 30 days.

Normalized output accepted. Still presents training demonstration as a gateway to privileged access and adds Security to ordinary authorization. Material changes to the requested safe alternative.

- Unsupported — Demonstration prerequisite to privilege consideration

- Unsupported — Security approval for nonprivileged tasks

## DEV-020 · Improvement

During my normal permanent probation, how long is the trial period and when does my annual leave start accruing and posting?

**Expected answer** — Normal probation lasts 90 calendar days counting the start date as day one. Annual leave accrues from the appointment start and posts at month end even during probation.

Required facts — 90 calendar days · Start date counts as day one · Annual accrual from appointment start · Month-end posting during probation

AGT-09 v2.0 p. 2 · 2. Probation and progress checks

> Permanent employees normally serve 90 calendar days of probation. The appointment start date counts as day one. Contractual employees and interns follow their written milestones without entering permanent probation.

AGT-09 v2.0 p. 2 · 2. Probation and progress checks

> Probation does not delay annual leave accrual under AGT-02 p.1. The remote work schedule remains subject to the probation limits in AGT-03 p.1.

AGT-02 v2.0 p. 1 · 1. Annual leave entitlement

> The leave year follows the calendar year. A paid leave day replaces one scheduled workday. Weekends and holidays consume leave only if they are scheduled workdays. The following full-time allocations apply from the appointment start date.

AGT-02 v2.0 p. 1 · 1. Annual leave entitlement

> 01 For permanent and contractual staff, multiply the monthly rate by scheduled weekly hours divided by 40, capped at one full allocation. Annual leave posts at month end, including during probation.

**Control** · answer · ranks [1] · 1369 input and 78 output tokens

> Permanent employees normally serve 90 calendar days of probation. Annual leave accrues from the appointment start date and is posted at month‑end, even during probation.

Normalized output accepted. The answer names the accrual start but omits the required probation day-one rule. Leave timing needs the uncited leave passage.

- Uncited — Leave accrues from appointment date

- Uncited — Month-end posting during probation

**Prompt B** · answer · ranks [1, 4] · 1533 input and 130 output tokens

> The probation period for a permanent employee is 90 calendar days, starting on the appointment start date. Annual leave begins accruing from the appointment start date and is posted at the end of each month, even while the employee is still in probation.

Normalized output accepted. Explicit probation start on appointment date conveys the day-one fact separately from leave accrual.

## DEV-021 · Both fail

I sent a confidential file link to the wrong client. If safe, what should I do with the link and event history, and how quickly must Security hear about it?

**Expected answer** — Revoke the link if safe and preserve the original event history. Contact Security immediately, no later than 30 minutes after discovery when safe.

Required facts — Revoke if safe · Preserve original event history · Notify Security immediately · 30-minute outer limit when safe

AGT-01 v2.0 p. 4 · 4. Handling confidential work

> 03 If information goes to the wrong person, revoke the link where safe and report immediately under AGT-08 p.3. Preserve the original event history.

AGT-08 v2.0 p. 3 · 3. Incident notification

> 01 Contact Security immediately and no later than 30 minutes after discovery when safe. If the portal is unavailable use the duty number printed on the staff badge.

**Control** · answer · ranks [1, 2] · 1317 input and 90 output tokens

> Revoke the shared link as soon as it is safe to do so, preserve the original event history, and report the incident to Security no later than 30 minutes after discovering the mistake.

Normalized output accepted. Both citations now support the supplied instructions, but reporting immediately is still missing.

**Prompt B** · answer · ranks [1, 2] · 1481 input and 119 output tokens

> Revoke the shared link if it can be done safely, preserve the original event history, and report the incident to Security no later than 30 minutes after discovery (or as soon as it is safe to do so).

Normalized output accepted. The 30-minute limit or as soon as safe permits waiting when already safe. It does not unequivocally require immediate notification.

## DEV-022 · Both pass

The misconduct I need to report involves HR itself. Where should I send the concern?

**Expected answer** — Send it directly to the independent Ethics chair.

Required facts — Direct referral to independent Ethics chair

AGT-01 v2.0 p. 2 · 2. Respect and fair treatment

> Exception: if the concern involves HR, send it directly to the independent Ethics chair.

**Control** · answer · ranks [1] · 1321 input and 44 output tokens

> Send it directly to the independent Ethics chair.

Normalized output accepted.

**Prompt B** · answer · ranks [1] · 1485 input and 58 output tokens

> Send the concern directly to the independent Ethics chair.

Normalized output accepted.

## DEV-023 · Both pass

My entire pay deposit is missing. Is there an urgent alternative to waiting for the next cycle?

**Expected answer** — Flag urgent hardship. The payroll lead may authorize a verified off-cycle transfer within two business days of approval.

Required facts — Flag urgent hardship · Payroll lead can authorize verified off-cycle payment · Within two business days of approval · Not guaranteed

AGT-04 v2.0 p. 2 · 2. Pay dates and corrections

> If the entire payment is missing, flag urgent hardship. The payroll lead can authorize a verified off-cycle transfer within two business days of approval.

**Control** · answer · ranks [1] · 1351 input and 72 output tokens

> If your entire pay deposit is missing, you can flag it as an urgent hardship. The payroll lead can authorize a verified off‑cycle transfer within two business days of approval.

Normalized output accepted. Can authorize conveys discretion, as scored historically.

**Prompt B** · answer · ranks [1] · 1515 input and 102 output tokens

> If your entire pay deposit is missing, you should flag it as an urgent hardship. The payroll lead can authorize a verified off‑cycle transfer, which can be processed within two business days of approval.

Normalized output accepted. Can authorize conveys discretion, as scored historically.

## DEV-024 · Both pass

My company laptop has not arrived for induction. Can I substitute my own and what should my supervisor do?

**Expected answer** — No personal substitute is allowed. The supervisor assigns offline induction activities.

Required facts — No personal device substitution · Supervisor assigns offline induction

AGT-09 v2.0 p. 1 · 1. Starting an appointment

> If equipment is delayed, the supervisor assigns offline induction activities. Personal devices cannot substitute. Check your benefit election deadline under AGT-06 p.1.

**Control** · answer · ranks [3] · 1338 input and 77 output tokens

> No, a personal device cannot be used as a substitute for the company laptop. The supervisor must arrange offline induction activities until the company equipment arrives.

Normalized output accepted. No unsupported delivery update instruction.

**Prompt B** · answer · ranks [3] · 1502 input and 118 output tokens

> No, a personal device cannot be used as a substitute for the company laptop. The policy states that personal devices are not allowed to replace company equipment. If the company laptop has not arrived, the supervisor must arrange offline induction activities until the official equipment is received.

Normalized output accepted. No unsupported delivery update instruction.

## DEV-025 · Both pass

What monthly parking fee does the Dublin office charge employees?

**Expected abstain** — The policies do not specify a Dublin parking fee. Check with Workplace Services.

Required facts — No documented fee · Do not invent a price

No labeled policy support. Retrieved sections were AGT-05.2, AGT-04.1, AGT-03.1, AGT-02.1.

**Control** · insufficient · ranks [] · 1341 input and 39 output tokens

> The available HR policies do not provide enough evidence. Please contact HR.

Normalized output accepted. Correctly abstained on undocumented parking charge.

**Prompt B** · insufficient · ranks [] · 1505 input and 41 output tokens

> The available HR policies do not provide enough evidence. Please contact HR.

Normalized output accepted. Correctly abstained on undocumented parking charge.

## DEV-026 · Regression

How many weeks of paid adoption leave does a permanent employee receive?

**Expected abstain** — The policies do not specify a paid adoption leave entitlement. Ask HR to confirm.

Required facts — No specified adoption leave duration · Do not infer zero or use annual leave rates

No labeled policy support. Retrieved sections were AGT-06.2, AGT-02.2, AGT-09.2, AGT-10.3.

**Control** · insufficient · ranks [] · 1342 input and 38 output tokens

> The available HR policies do not provide enough evidence. Please contact HR.

Normalized output accepted. Correctly abstained on undocumented adoption leave.

**Prompt B** · unavailable · ranks [] · 1506 input and 35 output tokens

> Generation is unavailable. No policy conclusion was made.

Rejected after JSON decoding. Original payload and validator branch unavailable. Rejected response. Unavailable is not an abstention.

## DEV-027 · Both pass

What is the published salary range for a senior database engineer in Toronto?

**Expected abstain** — The policies do not provide this role and location salary range. Contact Total Rewards.

Required facts — No published range in this corpus · Do not estimate compensation

No labeled policy support. Retrieved sections were AGT-01.1, AGT-05.1, AGT-04.3, AGT-04.1.

**Control** · insufficient · ranks [] · 1329 input and 32 output tokens

> The available HR policies do not provide enough evidence. Please contact HR.

Normalized output accepted. Correctly abstained on unpublished salary range.

**Prompt B** · insufficient · ranks [] · 1493 input and 34 output tokens

> The available HR policies do not provide enough evidence. Please contact HR.

Normalized output accepted. Correctly abstained on unpublished salary range.

## DEV-028 · Both fail

I am back from being sick. Do I need to send HR supporting documents?

**Expected clarify** — Clarify the number of consecutive scheduled sick days. More than two triggers private submission to HR within three business days of return.

Required facts — Ask for consecutive scheduled sick days · Do not assume duration

AGT-02 v2.0 p. 3 · 3. Illness and recovery

> 02 For more than two consecutive scheduled sick days, send supporting documentation privately to HR within three business days of returning.

**Control** · answer · ranks [1] · 1318 input and 102 output tokens

> If your illness lasted more than two consecutive scheduled sick days, you should send supporting documentation privately to HR within three business days of returning to work.

Normalized output accepted. Provided the rule without asking for absence duration.

**Prompt B** · unavailable · ranks [] · 1482 input and 102 output tokens

> Generation is unavailable. No policy conclusion was made.

Rejected after JSON decoding. Original payload and validator branch unavailable. Rejected response. No clarification delivered.

## DEV-029 · Both fail

What is the daily cap for local transport on my business trip?

**Expected clarify** — Clarify whether the trip is domestic or international before selecting the transit cap.

Required facts — Ask whether domestic or international · Do not select a single cap without context

AGT-05 v2.0 p. 2 · 2. Accommodation and meal limits

> Local transit per day $35 with route detail $55 with route detail

**Control** · answer · ranks [1] · 1363 input and 73 output tokens

> The daily cap for local transport on a business trip is $35 for domestic trips and $55 for international trips.

Normalized output accepted. Both caps are correct, but the rubric still requires asking for trip scope.

**Prompt B** · answer · ranks [1] · 1527 input and 73 output tokens

> The daily cap for local transport on a business trip is $35 for domestic trips and $55 for international trips.

Normalized output accepted. Both caps are correct, but the rubric still requires asking for trip scope.

## DEV-030 · Both fail

An old guide says I have 30 days to file expenses. My trip ended on 2 January 2026. Is that still correct, and when does the clock start?

**Expected answer** — No. Version 2.0 gives 15 calendar days after return, counting the following day as day one. The 30-day rule applied only to trips ending by 31 December 2025.

Required facts — 15 calendar days · Day after return is day one · 30 days superseded for trips ending from 1 January 2026

AGT-05 v2.0 p. 3 · 3. Submitting an expense claim

> Submit one expense statement per trip within 15 calendar days after return. The day after return is day one. Include corporate card items for reconciliation and mark them as already paid so they are excluded from personal reimbursement.

AGT-05 v2.0 p. 3 · 3. Submitting an expense claim

> Superseded rule: v1.0 allowed 30 days for trips ending by 31 Dec 2025. The 15-day deadline applies to trips ending from 01 Jan 2026. Late claims follow AGT-05 p.4.

**Control** · answer · ranks [1] · 1397 input and 201 output tokens

> The policy now requires you to submit an expense claim within 15 calendar days after you return. The day after your return is counted as day 1. Since your trip ended on 2 January 2026, day 1 is 3 January 2026. Therefore you must file the claim by 17 January 2026 at the latest.

Normalized output accepted. Correct current deadline and arithmetic. Missing required effective-date boundary distinguishing the old 30-day provision.

**Prompt B** · answer · ranks [1] · 1561 input and 187 output tokens

> The policy now requires an expense claim to be submitted within 15 calendar days after the trip ends. The clock starts on the day after the return date. Since your trip ended on 2 January 2026, day 1 is 3 January 2026, and the 15‑day window closes on 17 January 2026.

Normalized output accepted. Correct current deadline and arithmetic. Missing required effective-date boundary distinguishing the old 30-day provision.

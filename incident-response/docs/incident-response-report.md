# Incident response report: suspicious email and mailbox activity

**Exercise classification:** Fictional tabletop and synthetic-log analysis · **Organisation:** Harbour Ledger Advisory · **Case:** IR-001 · **Time zone:** UTC, synthetic date 15 January 2027

## 1. Executive summary

A fictitious employee reports an unexpected external message. Subsequent identity and mailbox audit records contain an unfamiliar session and an unapproved mailbox change for the same account and session. The offline correlation rule raises one high-priority investigation alert. A separate simulated finance record says an unverified payment-change request was held. These observations justify prompt triage and safeguarding, but they do not prove phishing success, stolen credentials, data exfiltration, causation, or financial loss. No real organisation, employee, mail system, or bank was contacted.

The exercise response records depict a containment decision 11 minutes after the derived alert, a recovery milestone 53 minutes after the alert, and verification 68 minutes after alert. These times are derived from scripted timestamps, not actual service restoration performance. The independent synthetic awareness dataset contains 12 mock deliveries and 6 reports (50%).

## 2. Preparation and scope

The case uses fictitious identities (staff-01, staff-02, staff-03) and a synthetic asset register. Obtain written lab scope, isolate virtual networking, document ownership, tool versions, approved change windows, escalation contacts, evidence handling, rollback and backups before any real lab work. Record real lab addresses only after verifying them; previously planned Kali 192.168.100.10 and Ubuntu 192.168.100.20 are not confirmed for the current exercise.

This portfolio module intentionally avoids attack execution. Its public repository has no live reconnaissance, targeting, phishing templates, credential-harvesting pages, SET payloads, SMTP campaigns, or real mail. MailHog, GoPhish and SET were named in earlier coursework but are not required to run this offline reference. Any later practical demonstration must be authorised, isolated and limited to safe evidence review and non-credential educational activity.

## 3. Detection and triage

The source evidence is original JSONL; response decisions and awareness data are CSV. The script correlates a reported message, unfamiliar-session signal and unapproved mailbox change for the same account, with the same session ID for the latter two, in time order and within ten minutes. The rule does not assume one alert per packet or message. It avoids raising the reference alert for a separate approved rule or unrelated account.

| Indicator or evidence | Record | Interpretation |
|---|---|---|
| Unexpected-message report | E03 | User observation; content intentionally omitted |
| Unfamiliar sign-in session | E04 | Identity risk signal; verify device, authentication and legitimate travel/changes |
| Unapproved mailbox change | E05 | Same synthetic session; investigate configuration and approval records |
| Held payment request | E06, E09 | Finance exposure to investigate; release not observed |
| Recovery verification signals | E10, E11 | Scripted verification, not real test activity |

**Proposed priority: high for triage, pending validation.** A real analyst should verify timestamps/time zones, account ownership, authorised changes, device and sign-in records, mailbox audit completeness, and whether the payment process was actually affected. An unfamiliar session alone is not evidence of compromise; E07 and E08 illustrate benign new-device activity. The correlation rule is purpose-built for this case, with no measured production sensitivity, specificity or threshold accuracy.

## 4. Incident timeline and response

| UTC (fictional) | Phase | Action or evidence |
|---|---|---|
| 09:04 | Observation | E03: employee report |
| 09:07 | Detect | IR-001: rule correlates E03, E04, E05 |
| 09:10 | Triage | Open case, confirm source time and preserve records |
| 09:12 | Finance safeguard | Finance holds doubtful payment request and independently checks supplier |
| 09:18 | Contain | Proposed identity/session restrictions, authorised temporary safeguard |
| 09:32 | Eradicate | Review mailbox changes, grants and recovery settings; reverse unapproved changes |
| 10:00 | Recover | Planned restoration after identity reset and review |
| 10:15 | Verify | Expected test sign-in, reviewed mailbox settings, and finance hold confirmed in script |
| 11:00 | Improve | Assign technical and human-factor corrective actions |

Containment must be approved and risk-based; actual production account restrictions can disrupt work. Preserve evidence before changes where practical, restrict unnecessary access, involve identity/mail administrators, and document authorisation and rollback. For real suspected account compromise, follow organisational procedures and relevant provider guidance. If money or financial information may be affected, involve the financial institution promptly in accordance with ASD guidance. If evidence suggests personal information was compromised, engage privacy/legal specialists to assess applicable notification requirements; the tabletop does not decide them.

## 5. Human factors and controls

The scenario is designed to explore possible cognitive and organisational pressures, not assert that a real employee displayed a particular bias.

| Risk hypothesis | Control or design improvement |
|---|---|
| Urgency near reporting deadlines | Give staff permission to pause high-risk requests; no penalties for good-faith reporting |
| Authority or trust assumptions | Independently verify unusual payment or account-change requests using a trusted existing contact |
| Habitual approval and workload pressure | Segregate duties, maintain dual approval, and document exception escalation |
| Fear of reporting mistakes | Provide a simple confidential reporting channel and supportive feedback |
| New devices and legitimate work patterns | Correlate identity alerts with service-desk change tickets; avoid penalising ordinary behaviour |

The mock awareness outcomes indicate a 50% reporting rate (6/12), 66.67% viewing rate (8/12) and 25% benign interaction rate (3/12). They illustrate metric definitions only, not staff performance or actual click rates. In an authorised future training program, define delivery, view, interaction, report and denominator consistently; aggregate results where possible; use no real credentials and avoid shaming individuals. Measure change over repeated consented training, not one small sample.

## 6. Evidence integrity and chain of custody

The pipeline writes a SHA-256 manifest for every bundled data file. A hash comparison can show whether a file differs from the reference; it does not establish authenticity, owner identity, or complete chain of custody. For a genuine case, obtain acquisition time, collector, source and authority, preserve originals read-only, log hashes and transfers, restrict access, and record every transformation. The included manifest is regenerated by the local script and applies only to the current synthetic dataset.

## 7. Business and financial risk

Potential consequences include disrupted client services, unauthorised payment, privacy exposure, remediation expense, missed reporting deadlines and loss of client trust. These are hypotheses, not losses demonstrated in the exercise. Finance should verify the payment ledger, supplier change logs and bank status before estimating losses. Calculate measured business effects using authorised records: confirmed diverted payments, verified recovery cost, lost productive time and documented service impacts; do not present speculative amounts as actual loss.

## 8. Recommendations, recovery acceptance and follow-up

- **Preventative:** appropriate MFA, least privilege, approved mailbox configuration change processes and independent payment verification.
- **Detective:** correlate reports, identity and mailbox audit logs; monitor exception events and payment-control anomalies with validation against legitimate activity.
- **Corrective:** documented incident owner, approved containment and reversible actions, restoration only after review, evidence preservation and follow-up.
- **Recovery criteria:** expected identity access, approved mailbox and recovery configuration, finance hold reviewed, no unresolved suspicious activity in available telemetry, service owner sign-off and documented residual risk.
- **Lessons learned:** change approval and payment escalation ownership, staff reporting training, standardised evidence capture, tabletop drills and measured improvement. Track actions, due dates, owners and evidence of completion.

NIST SP 800-61 Rev. 3 integrates incident response into CSF 2.0 risk management; preparation across Govern, Identify and Protect supports Detect, Respond and Recover. This case uses familiar operational stages (preparation, detection, containment, eradication, recovery and improvement) for readability without claiming an exact one-to-one standards certification. See [references](../README.md#standards).

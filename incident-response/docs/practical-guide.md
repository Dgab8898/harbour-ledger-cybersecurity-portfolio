# Practical guided implementation on your Windows VirtualBox lab

## Stage 1 — verify the existing environment

Start Windows, Oracle VirtualBox, Kali Linux and Ubuntu. Use the previously configured host-only lab network only after confirming the actual addresses. Check host-only adapter settings and VM snapshots. Verify network interfaces and local software versions through ordinary administration: `ip -br addr`, `python3 --version`, `git --version`. Use a permitted ping between the VMs only after verifying their addresses. NAT may be used for approved updates, but keep exercises on the isolated lab network. Do not bridge the lab to a shared or production network.

Document the exact machine names, RAM, operating systems, versions and network addresses. Keep system identifiers or private data out of public screenshots. The scripts themselves run on one local machine and need no network connection.

## Stage 2 — observe and document synthetic environment

Extract this repository to your own project folder. Read the incident report and open the original synthetic dataset. Review asset ownership, scope and possible risks. Describe what evidence sources would be needed in a real incident: identity provider, mailbox audit, service desk and finance approvals.

Previous coursework involved MailHog, GoPhish and SET. For this portfolio, record tool familiarity and safe environment verification only. Instead of reproducing or publishing attack mechanics, use the harmless mock awareness records and a defender-focused tabletop. Document clearly that the reference data is simulated and the earlier course material is not included.

## Stage 3 — run the offline exercise

From the portfolio root:

```bash
bash incident-response/run_incident_lab.sh
```

Review:

```bash
cat incident-response/results/alerts.json
cat incident-response/results/summary.json
head -n 8 incident-response/results/timeline.csv
cd incident-response
sha256sum -c results/evidence_sha256.txt
cd ..
```

The hash command is for Kali/Ubuntu. Expected: one alert on staff-01 with events E03, E04 and E05; six tests pass. Check why staff-02 and staff-03 do not generate correlated alerts. Check event time, source, account, session and approved-change fields by inspecting `data/events.jsonl`. All data is fictitious.

## Stage 4 — tabletop incident handling

Act as the defender: record an independent triage decision, evidence required, owner and priority. Walk through the case with the imagined incident manager, identity administrator, mail administrator and finance approver. Discuss alternatives to malicious activity, which records are missing, when to escalate, how to prevent a payment release, how to contain safely, when to restore and how to verify.

Do not change real identities or send real emails. The module's prewritten response records are example decisions, not commands or proof of completed operations. In your written case notes, describe what you would do and what evidence would be required. Verify that response milestones and evidence hashes reproduce.

## Stage 5 — human factors and reflection

Explain why verification under time pressure, staff reporting, non-punitive culture and segregation of duties matter. Independently calculate awareness proportions from the mock data, describe sample-size and measurement limits, and propose three specific finance-oriented improvements. Fill in the personal log.

## Stage 6 — portfolio and demonstration

Once you have run both labs yourself, assemble your approved screenshots, timeline, tests, documentation, and reflections. Present each module in a short walkthrough: problem, evidence, method, findings, limitations, and improvements. Never publish old course slides, student IDs, team submissions, university data, messages, credentials or unauthorised testing evidence. Label AI-assisted reference implementation and your own work transparently.

For GitHub publication, follow the root [lab walkthrough](../../docs/lab-walkthrough.md), using the new suggested repository name **harbour-ledger-cybersecurity-portfolio** instead of the original network-only name. Begin private and review before making public. Both reference pipelines run with `bash run_all.sh`. GitHub Actions is configured but not yet run on GitHub.

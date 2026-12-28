# Human-Factor Security and Incident Response Lab

**Harbour Ledger Advisory (fictional accounting firm)**

An independent defensive tabletop and log-analysis project, extending the companion Network Resilience Lab. The purpose is to demonstrate email-security awareness, incident detection, evidence integrity, response, human factors and financial-risk communication. This is not a live account compromise, credential collection or phishing campaign.

## Run this module

From the portfolio root (Python 3.10+ and Bash; no extra packages for this module):

```bash
bash incident-response/run_incident_lab.sh
```

Or run both projects:

```bash
bash run_all.sh
```

The script writes deterministic, entirely fictitious source records, applies a local correlation rule, verifies evidence hashes and performs six unit tests. All decisions and timing records are deliberately scripted; they are not proof that a real response was executed. The separate network availability study has no causal connection to this incident scenario.

## Results from reference exercise

| Finding | Result |
|---|---:|
| Synthetic identity, mailbox, service desk and finance events | 11 |
| Correlated high-priority triage alerts | 1 |
| Scripted response decisions | 7 |
| Total timeline records (events + alert + decisions) | 19 |
| First suspicious observation to correlated alert | 3 min |
| Alert to triage | 3 min |
| Alert to containment | 11 min |
| Alert to eradication | 25 min |
| Alert to recovery | 53 min |
| Alert to recovery verification | 68 min |

## Separate mock awareness dataset

| Synthetic metric | Result |
|---|---:|
| Delivered mock records | 12 |
| Viewed mock records | 8 (66.67%) |
| Benign interactions | 3 (25%) |
| Reports | 6 (50%) |

These are predefined outcomes, not GoPhish campaign metrics. Viewing, interacting with and reporting a mock item may overlap. No messages were actually sent. No passwords, personal emails or recipient names are included.

## Evidence and documents

- [Incident response case report](docs/incident-response-report.md): investigation, severity, timeline, business risks, controls, response decisions and recovery validation.
- [Practical lab guide](docs/practical-guide.md): replicate the evidence pipeline on Kali Linux and Ubuntu, document environment, examine data, complete a tabletop and build your personal portfolio.
- [Personal evidence and reflection log](docs/personal-log.md): record what you actually did and learned.
- [Synthetic asset inventory](data/asset_inventory.csv): fictional assets and scope.
- [Source evidence](data/events.jsonl), [scripted response actions](data/response_actions.csv), [mock awareness data](data/awareness_outcomes.csv).
- [Alert output](results/alerts.json), [timeline](results/timeline.csv), [metrics](results/summary.json), [SHA-256 manifest](results/evidence_sha256.txt).
- [Reference execution log](docs/reference-run.txt).

## Standards

The response approach is informed by [NIST SP 800-61 Revision 3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) (April 2025; supersedes Rev. 2), [ASD incident response plan guidance](https://www.cyber.gov.au/publication/small-business-cyber-security-handbook/implement-and-test-cyber-security-incident-response-plans), and [ASD business email compromise recovery guidance](https://www.cyber.gov.au/guidance/recover-from-business-email-compromise). MITRE ATT&CK [T1566](https://attack.mitre.org/techniques/T1566/) may be used as a possible defensive classification of suspected phishing, not evidence of attribution.

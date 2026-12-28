# Harbour Ledger Advisory — Cybersecurity & Financial Risk Portfolio

An independent portfolio for a fictional Australian accounting firm, combining network resilience,
digital evidence handling, defensive incident analysis and financial risk modelling.

**Candidate for publication — review before making public.** Practical work was run in a private
VirtualBox laboratory. The analysis scripts and documentation were developed with AI assistance;
the learner configured the environment, performed the experiments, ran the programs and checked
their outputs. The original [synthetic reference project](REFERENCE_README.md) is retained separately.

## What this portfolio demonstrates

- Linux and Windows administration, SSH, SCP, Docker and MailHog.
- Wireshark ICMP and TCP packet capture, application health checks and controlled network degradation.
- Python processing of real lab measurements, offline dashboard generation and SHA-256 verification.
- Defensive email source analysis, local API collection and reproducible log correlation.
- Transparent scenario-based accounting and business risk analysis, with explicit limitations.

## Architecture and methodology

```mermaid
flowchart LR
    W["Windows host · PowerShell"] <-->|SSH / SCP| U["Ubuntu Server · Docker / MailHog"]
    K["Kali · Wireshark / Python"] <-->|Private laboratory network| U
    K --> E["Private raw evidence"]
    E --> A["Python analysis"]
    A --> R["Shareable aggregate results"]
```

The live lab used a host-only virtual network, ordinary ICMP and HTTP requests and explicitly
labelled local test emails. A 100 ms outgoing delay was applied to Ubuntu temporarily and the
original queue configuration was restored. No external system was tested.

## Live network measurements

| Metric | Baseline | 100 ms delay | Recovered |
|---|---:|---:|---:|
| Packets transmitted | 20 | 20 | 20 |
| Packets received | 20 | 20 | 20 |
| Packet loss (%) | 0.0 | 0.0 | 0.0 |
| Mean RTT (ms) | 1.515 | 101.566 | 1.339 |
| TCP connection (ms) | 2.387 | 102.153 | 2.332 |
| HTTP total (ms) | 9.754 | 307.005 | 9.540 |
| HTTP status | 200 | 200 | 200 |

The observed application slowdown was 31.47×
during the controlled delay. Three individual HTTP requests and short ICMP samples do not establish a production SLA.
Read the [network dashboard](live-lab/results/07-performance-dashboard.html) by downloading it and opening it locally,
or inspect the [structured results](live-lab/results/06-performance-summary.csv).

## Email forensics

Two benign test messages were delivered to MailHog, retrieved through its local API and analysed using Python.
The [public aggregate](live-lab/results/09-email-forensic-aggregate.json) omits raw identifiers and message data.
The original captures, emails and evidence manifests remain private. During assembly, all 11
original file hashes were checked successfully. Matching content across separately identified messages
is consistent with repeated test submissions, not proof of compromise.

## Separate synthetic incident response exercise

The [incident-response module](incident-response/README.md) uses fictitious identity, mailbox and finance events.
The local execution reproduced 1 correlated alert and [six passing unit tests](live-lab/results/10-incident-test-summary.txt).
Its detection, containment and recovery timings are scripted, not real response performance.
The live network and email experiments are separate from this fictional incident; no causal connection is claimed.

## Financial cyber risk model

| Scenario | Annual expected loss before | Annual loss after (excl. control cost) | Expected loss avoided | Net expected benefit |
|---|---:|---:|---:|---:|
| Low | AUD 1,100.00 | AUD 680.00 | AUD 420.00 | AUD -3,080.00 |
| Base | AUD 9,250.00 | AUD 3,650.00 | AUD 5,600.00 | AUD 2,100.00 |
| High | AUD 50,000.00 | AUD 17,600.00 | AUD 32,400.00 | AUD 28,900.00 |

The figures use unvalidated hypothetical business assumptions in AUD, not observed fraud losses,
industry statistics or guaranteed returns. The [assumptions](live-lab/results/11-risk-assumptions.json)
are explicit and adjustable. A separate [productivity illustration](live-lab/results/11-latency-cost-scenario.json)
uses measured incremental HTTP delay and hypothetical requests, wages and lost-time assumptions.
Do not add the two loss models without reviewing overlap.

## Reproduce

From the repository root with Python 3.10+ (Bash for the reference module):

```bash
# Offline synthetic defensive incident case and six tests
bash incident-response/run_incident_lab.sh

# Rebuild dashboard and scenario reports from the published aggregate measurements
python3 live-lab/scripts/build_performance_dashboard.py live-lab/results/06-performance-summary.csv live-lab/results/07-performance-dashboard.html
python3 live-lab/scripts/model_cyber_financial_risk.py live-lab/results --assumptions live-lab/results/11-risk-assumptions.json
```

The two raw evidence analysers require the corresponding original lab inputs in a separate private folder.
Those inputs are intentionally not distributed. See [live-lab guide](live-lab/README.md) for file requirements.
The original network modelling module requires matplotlib; see [reference README](REFERENCE_README.md).
The included CI workflow is configured for the reference modules; its hosted execution is not yet verified.

## Repository map

| Location | Purpose |
|---|---|
| `live-lab/scripts/` | New live analysis and financial modelling code |
| `live-lab/results/` | Measured aggregates, dashboard, synthetic test summary and scenario reports |
| `incident-response/` | Independent synthetic defensive tabletop model |
| `data/`, `scripts/`, `results/`, `tests/` | Original offline synthetic network reference experiment |
| `docs/` | Original walkthrough, reports, reference runs and reflection templates |

## Limitations and next steps

- Private live evidence is not supplied; external reviewers can reproduce the published analytical transformations
  and run new captures in an authorised lab, but cannot independently audit the withheld files.
- The original synthetic PCAPs are offline documentation-address fixtures, not the live lab captures.
- Financial inputs and control effectiveness need verified business data before operational use.
- Synthetic events and model outputs do not establish an actual attack, financial loss or production service resilience.
- Review the [publication checklist](REVIEW_BEFORE_PUBLISHING.md), confirm data safety and add a personal reflection.

Harbour Ledger Advisory is fictional. This project is educational and not an audit, certification or penetration test of a real firm.

# Harbour Ledger Cybersecurity Portfolio

**Network resilience, human-factor security, incident response and cyber-financial risk**

Two independent, complementary modules share the same fictional accounting firm. **Module 1** is the original network resilience lab below. **Module 2** is the [Human-Factor Security and Incident Response Lab](incident-response/README.md): suspicious-email evidence, synthetic identity/mailbox/finance logs, correlation, tabletop response, recovery and awareness metrics. Run both with `bash run_all.sh`; the reference run passed 11 automated tests (5 network + 6 incident response).

A reproducible, independent portfolio lab inspired by previous Network Systems coursework. Investigate a fictional accounting firm's unavailable client portal, compare normal and degraded TCP captures, model a four-node network, measure round-trip delay using Linux AWK, and develop an evidence-led incident response plan.

> **Status:** Working reference implementation, executed with synthetic evidence. Complete your own rerun and reflection before presenting this as personal project experience. No university datasets, real client records, credentials, live attack traffic, or copied coursework appear in this repository.

## Business problem

The fictional **Harbour Ledger Advisory** relies on a secure client portal. Staff report that portal access is intermittent around a reporting deadline. Security and IT teams need to determine whether observed TCP connection failures point to availability risk, distinguish security hypotheses from ordinary network faults, and quantify the effect of shared-link congestion on performance.

## Architecture

Two separate experiments are used. Their results complement one another; they do not establish a causal relationship.

```mermaid
flowchart LR
    A["Fictional clients<br/>198.51.100.0/24"] <-->|"Offline TCP header fixtures"| B["Portal<br/>192.0.2.80:443"]
    C["n0: source"] <-->|"32 kb/s · 4 ms each way"| D["n1: router"]
    D <-->|"1 Mb/s · 3 ms each way"| E["n2: competing sink"]
    D <-->|"1 Mb/s · 8 ms each way"| F["n3: measured sink"]
```

The first experiment writes classic PCAP files locally; the second uses a Python discrete-event FIFO queue model. It is **not ns-3**, a production network, a live incident, or an actual TCP congestion-control simulation. All packet addresses are documentation-only; the port is an illustrative HTTPS service port and there is no TLS or HTTP payload.

## Findings from the reference run

### 1. Security analysis

| Metric (60-second synthetic study window) | Baseline | Degraded |
|---|---:|---:|
| Observed TCP packets | 71 | 219 |
| Unique connection attempts | 24 | 96 |
| Completed three-way handshakes | 23 | 16 |
| Incomplete handshakes | 1 | 80 |
| Handshake completion | 95.83% | 16.67% |

![Stacked handshake comparison](results/handshake_comparison.png)

The degraded dataset contains substantially more incomplete observed handshakes. This is compatible with a TCP connection-establishment problem and **possible** availability attack; it does not prove malicious intent, distributed origin, or actual resource exhaustion. Investigate capture completeness, dropped ACKs, server load and normal traffic surges before attributing an incident.

### 2. Performance evaluation

| Model scenario | Valid sample pairs | Minimum RTT (ms) | Average RTT (ms) | Maximum RTT (ms) |
|---|---:|---:|---:|---:|
| Baseline | 60 | 57.54 | 57.54 | 57.54 |
| Competing traffic | 60 | 57.54 | 229.17 | 757.54 |

![Modeled round-trip delay over time](results/rtt_over_time.png)

Within the fixed model, competing traffic shares the source-to-router queue; the mean n3 send-to-ACK interval becomes about 4.0 times the baseline. The result shows queueing, not a measured production service SLA.

## Reproduce

Requirements: Python 3.10+ (reference run used Python 3.12.16), Bash, AWK, and matplotlib. On Windows, use Kali/Ubuntu in VirtualBox, WSL, or a suitable shell; on macOS, use Terminal. Wireshark is optional for manual PCAP inspection.

From the project directory:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
bash run_lab.sh
```

This original network script regenerates evidence and results locally and runs five tests. Run `bash run_all.sh` from the portfolio root for both projects and all 11 tests. It does not send packets. To inspect individual workflow steps, see [the lab walkthrough](docs/lab-walkthrough.md).

## Repository map

| Path | Purpose |
|---|---|
| `data/` | Synthetic PCAP files and two modeled event traces |
| `scripts/` | Offline fixture writer, read-only parser, network queue model, AWK calculation, plotting |
| `results/` | Computed summaries, per-flow evidence, RTT CSVs and charts |
| `tests/` | Automated checks for packet checksums, handshake counts, trace pairing and RTT |
| `docs/incident-report.md` | Technical and management report, mitigation plan and limitations |
| `docs/lab-walkthrough.md` | Step-by-step manual reproduction, Wireshark filters and GitHub workflow |
| `docs/data-dictionary.md` | Evidence provenance, assumptions and field definitions |
| `docs/reference-run.txt` | Executed reference pipeline log and environment versions |
| `docs/portfolio-log.md` | Personal verification, evidence and reflection template |
| `incident-response/` | Independent synthetic incident response and human-factors module with scenario code, evidence and report |
| `run_all.sh` | Reproduce both modules and run 11 tests |
| `.github/workflows/reproduce.yml` | GitHub Actions workflow (configured; not yet executed on GitHub) |

## Module 2 — Incident response outcomes

The independent synthetic incident response module correlates three observations to produce one high-priority triage alert and a 19-record timeline. Scripted elapsed times are 3 minutes from first report to alert, 11 minutes from alert to containment, and 53 minutes from alert to recovery. Mock awareness data records 6 reports out of 12 delivered items (50%). No real email or incident response happened. See [the full module](incident-response/README.md), [report](incident-response/docs/incident-response-report.md), and [practical guide](incident-response/docs/practical-guide.md).

## Skills demonstrated

- TCP connection establishment and packet-level evidence interpretation.
- Baseline-versus-degraded comparison, metric definition and cautious attribution.
- Python, reproducible offline data generation and automated testing.
- Linux AWK processing, four-node network models, RTT validation and visualisation.
- Incident response, business-continuity controls and finance-focused risk communication.
- Human factors, financial-risk awareness, local log correlation and evidence hashing.
- Incident triage, containment, eradication, recovery and post-incident lessons through a scripted tabletop.
- Git documentation, transparent data provenance and responsible scope.

## Responsible use and next steps

Read the [incident report](docs/incident-report.md) and [data dictionary](docs/data-dictionary.md). Reproduce the project locally, inspect both PCAPs in Wireshark, add your own screenshots and conclusions to the portfolio log, and publish only after checking for private information. A later extension may use an authorised isolated VM, with ordinary HTTP health checks, actual packet captures and a separately validated ns-3 model. The reference implementation does not claim these live experiments have been performed.

## Portfolio publication

Suggested repository name for the expanded version: **harbour-ledger-cybersecurity-portfolio**. Follow the network and incident [practical guide](incident-response/docs/practical-guide.md). Do not present reference results as personally executed experiments until you rerun and document your own work.

## References

- [IETF RFC 9293: Transmission Control Protocol](https://www.rfc-editor.org/rfc/rfc9293.html), section 3.5.
- [IETF RFC 5737: IPv4 documentation addresses](https://www.rfc-editor.org/info/rfc5737/).
- [Wireshark TCP display-filter reference](https://www.wireshark.org/docs/dfref/t/tcp.html).
- [Australian Signals Directorate: Preparing for and responding to denial-of-service attacks](https://www.cyber.gov.au/publication/preparing-for-and-responding-to-denial-of-service-attacks).
- [GitHub Docs: Adding locally hosted code to GitHub](https://docs.github.com/en/migrations/importing-source-code/using-the-command-line-to-import-source-code/adding-locally-hosted-code-to-github).

Independent portfolio reference scaffold; adapt and verify it before claiming individual authorship or completion.

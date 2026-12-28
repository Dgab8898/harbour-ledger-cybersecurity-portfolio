# Technical incident investigation and network performance report

**Case:** Harbour Ledger Advisory (fictional) · **Evidence:** deterministic synthetic fixtures and model traces only

## Executive summary

A hypothetical accounting firm's portal is reported unavailable. In the offline exercise, the degraded PCAP contains 96 connection attempts, of which 16 (16.67%) complete the observed TCP handshake. The baseline has 23 completions out of 24 (95.83%). This supports an availability investigation but cannot establish that an attack happened or that a server's backlog was exhausted. In an independent four-node queue model, introducing a competing flow increases average n3 delay from 57.54 to 229.165 ms. The controls recommended here prioritise availability monitoring, upstream resilience, incident response and the protection of legitimate customers.

## 1. Scope and initial triage

The business is fictional. Neither an internet host nor a live accounting client was tested. A real investigation would record the reporting time, impacted users, symptoms, approved assets, maintenance/change history, and a known working baseline. It would use a safe health check from an authorised client, check DNS resolution, confirm that the correct service and port are reachable, and review web/TLS, firewall, host resource, load balancer and upstream provider logs. Direct-IP HTTPS may produce certificate or virtual-host errors; it is not definitive evidence of an outage. No such live checks were performed here.

Evidence assets are `data/baseline.pcap`, `data/degraded.pcap` and the two `trace_*.csv` files. Their provenance, fields and assumptions are set out in [data-dictionary.md](data-dictionary.md). The model and captures are distinct demonstrations.

## 2. Expected TCP operation

A typical TCP connection is established by a SYN from the initiating endpoint, a SYN-ACK acknowledging it from the listening endpoint, and a confirming ACK. If client initial sequence is x and server initial sequence is y, the response ACK is x+1 and the confirming ACK is y+1 (modulo 2^32); SYN occupies one unit of sequence space. TCP uses sequence numbers, acknowledgements, flow control and retransmission for reliable ordered byte delivery; a TCP handshake alone does not indicate successful TLS negotiation or web page delivery. See [RFC 9293, section 3.5](https://www.rfc-editor.org/rfc/rfc9293.html#section-3.5).

## 3. Evidence and analytical method

The parser reads classic Ethernet/IPv4/TCP PCAP records without transmitting anything. It keys each client-to-portal flow on the four-tuple (client IP, client port, server IP, server port). It checks relevant acknowledgement and sequence relationships rather than simply dividing packets. Multiple response packets for one four-tuple do not increase the count of distinct attempts. This method is tailored to these fixtures, where four-tuples are never reused.

| Evidence | Baseline | Degraded |
|---|---:|---:|
| SYN packets | 24 | 96 |
| SYN-ACK packets, including duplicates | 24 | 107 |
| Final client ACK packets | 23 | 16 |
| Unique initiated flows | 24 | 96 |
| Flows with matching server response | 24 | 96 |
| Complete handshakes | 23 | 16 |
| Incomplete handshakes | 1 | 80 |
| Completed / attempted | 95.83% | 16.67% |

Concrete evidence:
- Baseline frames 1–3: client 198.51.100.1:41000 to illustrative server 192.0.2.80:443, with the expected three packets (raw client sequence 10000 and raw server sequence 50000).
- Degraded frames 49–50: a distinct initiated/responded flow from 198.51.100.5:41016, but no matching confirming ACK is present in the fixture. The flow CSV identifies this exact gap.
- Degraded response packets exceed distinct initiated flows (107 vs 96); these extra SYN-ACKs are duplicate responses, which is why packet counts alone are insufficient.

The degradation is consistent with an interruption in TCP connection establishment. If someone intentionally disrupted availability, that would be an active attack rather than passive observation. However, the fixtures only model observed traffic patterns. Capture asymmetry, missing packets, filtering, legitimate surges, server load and routing faults could produce similar symptoms. We cannot assert attack attribution, DDoS, source identity, complete server state, lost revenue or breach of confidential data.

## 4. Security goals and business impact

| Goal | Assessment |
|---|---|
| Availability | Primary simulated concern: legitimate users may not establish a connection. |
| Integrity | No evidence of modified records or transactions in these headers. |
| Confidentiality | No evidence of disclosure; no application payloads or user data were included. |

Potential impacts for an accounting practice include interruption of client lodgements, delayed document access, support and recovery costs, reputational harm and missed service commitments. The actual financial impact is unknown. A finance lead should quantify affected staff time, transactions delayed, contractual obligations and direct response costs using confirmed business records.

## 5. Mitigation and response plan

The recommendations are informed by [ASD guidance on denial-of-service resilience](https://www.cyber.gov.au/publication/preparing-for-and-responding-to-denial-of-service-attacks).

| Control classification | Proposed action | Benefit | Limitation / risk |
|---|---|---|---|
| Preventative | Agree upstream denial-of-service protection, resilience and service-failover arrangements with hosting/network providers; validate capacity and risk-based connection policies. | Can preserve legitimate service and reduce resource pressure. | Cost and contracts; controls may block legitimate demand; cannot guarantee continuity. |
| Detective | Monitor portal health, connection completion, request latency, link utilisation and host resources; correlate anomalies against known baselines. | Early detection, context for triage and improved decision quality. | False positives, incomplete captures and monitoring blind spots. |
| Corrective | Invoke incident response, engage provider, switch to pre-approved resilient service where suitable, maintain customer communications and validate recovery. | Structured restoration and reduced operational disruption. | Failover may be partial or slow; untested changes may increase disruption. |

**Response ownership:** service owner assesses business impact; network/security lead compares traffic and telemetry; hosting provider investigates upstream capacity; incident manager coordinates recovery and communications; finance lead tracks costs and continuity. These roles are proposed, not actual responders.

**Verification:** first confirm capture and telemetry quality. Check healthy service from an approved client, monitor handshake rates and latency, verify normal user transactions, record changes and compare post-recovery observations to a real baseline. Avoid claiming a particular control was implemented or proven effective from this lab. Establish alert thresholds from measured service history; model values are not deployment thresholds.

## 6. Network performance experiment

The independent model has four nodes: n0 source, n1 forwarding router, n2 competing sink, and n3 measured sink. Every direction uses FIFO serialization, fixed propagation and an unbounded queue. The shared n0↔n1 link is 32 kb/s with 4 ms one-way propagation; n1↔n2 is 1 Mb/s and 3 ms; n1↔n3 is 1 Mb/s and 8 ms. The model uses 50-byte payloads with assumed 40-byte IP/TCP headers and 40-byte ACKs, one ACK per data segment. There is no real TCP congestion control, buffering limit, retransmission, delayed/cumulative ACK or drop behaviour.

Each measured data message is assigned a unique ID. AWK pairs n0 SEND with n0 ACK_RECV for n0-n3. RTT is (ACK arrival time − initial source send time) × 1,000 ms. Duplicate/ambiguous and unmatched sends are excluded and reported. For the no-queue baseline, serialization is 90×8/32,000 + 90×8/1,000,000 + 40×8/1,000,000 + 40×8/32,000 seconds; propagation is 2×(0.004+0.008) seconds. The analytical baseline is 57.54 ms, matching the model.

| Modelled scenario | n | Minimum (ms) | Mean (ms) | Maximum (ms) |
|---|---:|---:|---:|---:|
| Baseline | 60 | 57.540 | 57.540 | 57.540 |
| Competing traffic | 60 | 57.540 | 229.165 | 757.540 |

![Model RTT over time](../results/rtt_over_time.png)

The baseline is flat because the model contains no random variation. Additional messages to n2 compete on the shared link, so n3 messages wait in the queue during and after the scheduled burst. Average model delay is about 3.98 times the baseline, and maximum delay is about 13.16 times the baseline. The model deliberately excludes protocol dynamics and cannot predict real traffic behaviour or whether the fictional portal became unavailable.

## 7. Recommendations and next-stage evidence

1. Establish an actual permitted service baseline and documented incident scope.
2. Repeat offline analysis manually in Wireshark, independently checking flows and frames against the CSV.
3. Verify and retain Linux commands, test logs and charts.
4. Extend the performance study with an ns-3 or other validated model if installed, or measure normal traffic in isolated VMs with explicit permission. Keep real captures private unless fully sanitised and authorised.
5. Write a personal reflection on the observed differences, limitations, skills developed and improvements. Do not claim the synthetic results as a real incident or imply the reference implementation is your own unaided work.

## References

See [README](../README.md#references) for linked primary protocol, documentation and Australian guidance.

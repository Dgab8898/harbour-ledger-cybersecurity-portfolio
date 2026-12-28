# Live-lab reproduction guide

Run on an authorised isolated lab. Use Python 3.10+; these four scripts need only the standard library.
Pass the path to your private evidence folder as the first positional argument except for the dashboard
generator, which accepts the CSV path and optional HTML output path.

| Script | Required original inputs |
|---|---|
| analyse_live_network.py | 01-icmp-baseline.pcapng, 02-tcp-handshake.pcapng, 03-network-baseline.txt, 03-http-baseline.txt, 04-latency-100ms.txt, 04-http-100ms.txt, 05-network-recovery.txt, 05-http-recovery.txt |
| analyse_mailhog_evidence.py | 08-mailhog-index.json, 08-mailhog-report-01.eml, 08-mailhog-report-02.eml, 08-email-sha256.txt |
| build_performance_dashboard.py | 06-performance-summary.csv |
| model_cyber_financial_risk.py | 06-performance-summary.csv; optional assumptions JSON |

Keep raw inputs outside Git. The network analyser creates a hash manifest (capture files are hashed,
not decoded); the email analyser verifies the email manifest before parsing. Store any detailed
identifier-bearing outputs privately. The aggregate email report here intentionally has no raw identifiers.

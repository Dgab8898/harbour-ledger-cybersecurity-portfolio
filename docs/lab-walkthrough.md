# Reproduce and publish the portfolio lab

## Phase 1 — environment

Use your own isolated lab or ordinary local workstation. No packet injection, stress testing, public hosts, university accounts or employer systems are required. The offline workflow does not need the VirtualBox machines to communicate.

1. Extract the project ZIP and open Terminal (macOS/Linux) or Kali/Ubuntu terminal.
2. Navigate into the extracted portfolio folder `harbour-ledger-cybersecurity-portfolio`.
3. Confirm the tools and set up a local Python environment:

```bash
python3 --version
awk -W version 2>/dev/null || awk --version
git --version
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

If the AWK version command is unsupported, the workflow can still work if `awk` is available. On Kali/Ubuntu, if Python venv is missing, install the distribution's Python venv package from its official repositories. Wireshark can be installed from [wireshark.org](https://www.wireshark.org/download.html) or the Linux distribution package manager.

Run the reference pipeline:
```bash
bash run_lab.sh
```
Expected: five passing tests and two RTT runs of 60 matched pairs. Save your terminal output for the portfolio log.

## Phase 2 — manual TCP analysis with Wireshark

1. Open Wireshark, select **File > Open**, and choose `data/baseline.pcap`.
2. Apply the display filter `ip.addr == 192.0.2.80 && tcp.port == 443`. It selects illustrative portal traffic.
3. Select frames 1, 2 and 3. Inspect the expanded TCP tree for ports, sequence and acknowledgement values, and flags. Wireshark may display relative sequence numbers by default; compare raw values in the expanded tree where available. Take an evidence screenshot with any unrelated windows or private identifiers removed.
4. Apply `tcp.flags.syn == 1 && tcp.flags.ack == 0 && tcp.dstport == 443` to inspect initiating SYNs.
5. Apply `tcp.flags.syn == 1 && tcp.flags.ack == 1 && tcp.srcport == 443` to inspect observed server responses. Count **packets**, not unique flows.
6. Open `data/degraded.pcap` and repeat. Inspect frame 49 and frame 50, then isolate the flow using `ip.addr == 198.51.100.5 && tcp.port == 41016`. Compare to the corresponding generated flow CSV. Do not infer malicious intent from this example.
7. Record what you independently observe in `docs/portfolio-log.md`. Document tool version and display filters. Compare evidence to the full technical report.

The PCAP files contain only headers; no browser, network or TLS session was used. The Wireshark display-filter reference is linked in README. These filters were reviewed against the documented fields; the Wireshark GUI is not available in the reference execution environment, so run this phase yourself.

## Phase 3 — Python analysis

Run:
```bash
python scripts/generate_captures.py
python scripts/analyze_captures.py
cat results/handshake_summary.json
head results/degraded_flows.csv
```

Explain why a distinct attempted four-tuple is counted once, why raw packet numbers matter, and why an incomplete observation does not prove that a packet was never sent. Check 24/23 and 96/16 attempts/completions.

## Phase 4 — Linux AWK computations

```bash
python scripts/simulate_network.py
head data/trace_baseline.csv
awk -f scripts/rtt.awk data/trace_baseline.csv > results/rtt_baseline.csv
awk -f scripts/rtt_summary.awk results/rtt_baseline.csv > results/rtt_summary_baseline.csv
awk -f scripts/rtt.awk data/trace_busy.csv > results/rtt_busy.csv
awk -f scripts/rtt_summary.awk results/rtt_busy.csv > results/rtt_summary_busy.csv
cat results/rtt_summary_baseline.csv
cat results/rtt_summary_busy.csv
python scripts/plot_results.py
```

Inspect `results/rtt_over_time.png`. Explain shared-link serialization, queueing, one-way propagation, and how ACK arrival is matched to source send. Manually check the first baseline row against the analytical calculation in the incident report. Check both scenarios contain 60 matched samples and no skipped sends.

## Phase 5 — your own evidence and testing

Complete the [portfolio log](portfolio-log.md). Save only safe screenshots of synthetic captures and terminal outputs (e.g., create `docs/evidence/`); review each image for open tabs, usernames, hostnames, private paths or identifying metadata. Include a short explanation under every screenshot. Keep personal/employer network traces out of this public project. Do not post the assessment PDF, old university reports, lab credentials, private IP inventory or other people’s coursework. If you later collect new authorised real evidence, keep originals private and validate any released sanitised derivative.

```bash
python -m unittest discover -s tests -v
git status
```

`git status` requires an initial repository; if not yet initialized, proceed to Phase 6. Record actual environment versions, what you reran, and what you learned. If something differs from the reference, document it honestly.

## Phase 6 — GitHub publication

Suggested repository for the expanded portfolio: **harbour-ledger-cybersecurity-portfolio**.

Start private while checking work and deciding on public visibility. On GitHub create a new, empty repository (do **not** add a README, license or .gitignore in the web UI; those would create a separate initial commit). From the extracted project directory:

```bash
git init -b main
git add .
git status
git diff --cached --stat
git commit -m "Build reproducible cybersecurity portfolio"
git remote add origin https://github.com/YOUR-USERNAME/harbour-ledger-cybersecurity-portfolio.git
git remote -v
git push -u origin main
```

Replace YOUR-USERNAME with your real GitHub handle. Use GitHub's supported authentication workflow; never paste passwords or personal access tokens into project files, terminal screenshots or chat. If Git requests a commit identity, configure your preferred Git author name/email locally; consider GitHub's no-reply email if you want privacy.

After pushing, review the README, PNG charts, Actions tab, project structure and commit content. The workflow is configured to regenerate the project and run tests, but GitHub has not yet executed it. Verify that repository visibility is appropriate before making it public. Choose an open-source license only if you understand its permissions and want to grant them; this starter has no license selected. Pin the repository to your profile once you are proud of it.

See [GitHub's official import documentation](https://docs.github.com/en/migrations/importing-source-code/using-the-command-line-to-import-source-code/adding-locally-hosted-code-to-github).

## Optional live-lab extension (separate, not yet done)

Use an authorised isolated VirtualBox host-only network with a toy web service and a client. Verify normal browser or command-line HTTP requests, capture only that permitted benign traffic, and report actual health-check latency. Keep a clear split between live normal capture and the synthetic degraded PCAP. A separate ns-3 project can be added only after installing and validating the simulator, writing an original model, parsing its actual trace format and recording execution evidence. No live testing or ns-3 results are claimed in the current project.

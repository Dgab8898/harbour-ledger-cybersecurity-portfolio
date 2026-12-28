#!/usr/bin/env python3
"""Build an offline Harbour Ledger dashboard from the live performance CSV."""
import argparse
import csv
from html import escape
from math import isfinite
from pathlib import Path

DEFAULT = Path.home() / "Documents" / "harbour-ledger-evidence" / "06-performance-summary.csv"
ORDER = ("baseline", "degraded_100ms", "recovered")
LABELS = {"baseline": "Baseline", "degraded_100ms": "100 ms delay", "recovered": "Recovered"}
COLORS = {"baseline": "#007f77", "degraded_100ms": "#b85419", "recovered": "#007f77"}
FIELDS = ("packets_sent", "packets_received", "packet_loss_pct", "rtt_min_ms",
          "rtt_avg_ms", "rtt_max_ms", "rtt_mdev_ms", "http_status",
          "tcp_connect_ms", "http_total_ms")

def read_data(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        raw = list(csv.DictReader(f))
    if len(raw) != 3 or {r["condition"] for r in raw} != set(ORDER):
        raise ValueError("Expected exactly one row for each of baseline, degraded_100ms, recovered.")
    rows = {}
    for row in raw:
        values = {k: float(row[k]) for k in FIELDS}
        if not all(isfinite(v) and v >= 0 for v in values.values()):
            raise ValueError("Metrics must be finite and non-negative.")
        if not 0 < values["packets_sent"] or values["packets_received"] > values["packets_sent"]:
            raise ValueError("Invalid packet counts.")
        if not 0 <= values["packet_loss_pct"] <= 100:
            raise ValueError("Invalid packet loss.")
        if not values["rtt_min_ms"] <= values["rtt_avg_ms"] <= values["rtt_max_ms"]:
            raise ValueError("Invalid RTT range.")
        if values["tcp_connect_ms"] > values["http_total_ms"]:
            raise ValueError("Invalid HTTP timings.")
        if any(not values[k].is_integer() for k in ("packets_sent", "packets_received", "http_status")):
            raise ValueError("Packet counts and HTTP status must be integers.")
        rows[row["condition"]] = values
    return rows

def ratio(value, baseline):
    return f"{value / baseline:.2f}×" if baseline > 0 else "N/A"

def render(rows):
    base, degraded, recovery = [rows[k] for k in ORDER]
    total_sent = int(sum(row["packets_sent"] for row in rows.values()))
    total_recv = int(sum(row["packets_received"] for row in rows.values()))
    total_loss = 100 * (total_sent - total_recv) / total_sent
    successful = sum(200 <= row["http_status"] < 300 for row in rows.values())
    def bar_chart(key, heading):
        largest = max(rows[c][key] for c in ORDER)
        blocks = []
        for c in ORDER:
            value = rows[c][key]
            width = 100 * value / largest if largest else 0
            blocks.append(f'<div class="bar-row"><div class="bar-label"><span>{LABELS[c]}</span>'
                          f'<strong>{value:.3f} ms</strong></div>'
                          f'<div class="track" aria-hidden="true"><div class="fill" '
                          f'style="width:{width:.3f}%;background:{COLORS[c]}"></div></div></div>')
        return f'<section class="panel"><h2>{heading}</h2><p class="muted">Lower is better · linear scale</p>{"".join(blocks)}</section>'
    def fmt(row, key):
        if key in ("http_status", "packets_sent", "packets_received"):
            return str(int(row[key]))
        if key == "packet_loss_pct":
            return f'{row[key]:.2f}%'
        return f'{row[key]:.3f}'
    metrics = [
        ("Packets transmitted", "packets_sent"), ("Packets received", "packets_received"),
        ("Packet loss", "packet_loss_pct"), ("Minimum RTT (ms)", "rtt_min_ms"),
        ("Average RTT (ms)", "rtt_avg_ms"), ("Maximum RTT (ms)", "rtt_max_ms"),
        ("RTT mdev (ms)", "rtt_mdev_ms"), ("TCP connection (ms)", "tcp_connect_ms"),
        ("HTTP total time (ms)", "http_total_ms"), ("HTTP status", "http_status"),
    ]
    tbody = "".join(f'<tr><th scope="row">{label}</th>' +
                    "".join(f'<td>{fmt(rows[c], key)}</td>' for c in ORDER) + "</tr>" for label, key in metrics)
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Harbour Ledger | Network resilience report</title>
<style>
:root{{--navy:#122b39;--text:#142b37;--muted:#526572;--line:#d9e3e4;--teal:#007f77;--amber:#b85419}}
*{{box-sizing:border-box}}body{{margin:0;background:#eef3f3;color:var(--text);font-family:system-ui,-apple-system,"Segoe UI",sans-serif;line-height:1.5}}
main{{max-width:1160px;margin:auto;padding:32px}}header{{padding:32px 36px;background:var(--navy);color:white;border-radius:18px;border-top:5px solid #48bcb0}}
header p{{margin:6px 0 0;color:#c4dddd}}h1{{font-size:clamp(1.8rem,4vw,2.7rem);letter-spacing:-.04em;margin:0}}h2{{font-size:1.12rem;line-height:1.3;margin:0 0 8px}}
.brand{{font-size:.85rem;font-weight:700;letter-spacing:.08em;text-transform:uppercase;margin-bottom:12px;color:#75d3ca}}
.kpis{{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px;margin:20px 0}}
.kpi,.panel{{background:white;border:1px solid var(--line);border-radius:14px;padding:20px}}
.kpi .number{{font-size:clamp(1.5rem,3vw,2.2rem);font-weight:750;letter-spacing:-.04em;display:block;line-height:1.2;margin:8px 0 4px;font-variant-numeric:tabular-nums}}
.kpi .warn{{color:var(--amber)}}.kpi .good{{color:var(--teal)}}.muted,.kpi p{{color:var(--muted);font-size:.85rem;margin:3px 0}}
.charts{{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-bottom:18px}}
.bar-row{{margin-top:18px}}.bar-label{{display:flex;justify-content:space-between;gap:12px;font-size:.91rem;margin-bottom:6px}}
.bar-label strong{{font-variant-numeric:tabular-nums}}.track{{height:18px;background:#e6eded;border-radius:4px;overflow:hidden}}
.fill{{height:100%;border-radius:4px}}.table-panel{{margin-bottom:18px}}.table-wrap{{overflow-x:auto}}
table{{border-collapse:collapse;width:100%;min-width:460px;font-size:.9rem}}th,td{{text-align:right;padding:10px 12px;border-bottom:1px solid var(--line);font-variant-numeric:tabular-nums}}
thead th{{color:var(--muted);font-size:.84rem;background:#f3f7f7}}tbody th,thead th:first-child{{text-align:left;font-weight:600}}
td:nth-child(3),thead th:nth-child(3){{background:#fff6ec}}.notes{{display:grid;grid-template-columns:1fr 1fr;gap:14px}}.notes p,.notes li{{font-size:.91rem}}.notes ul{{padding-left:20px;margin:8px 0 0}}.notes p{{margin:10px 0 0}}footer{{font-size:.8rem;color:var(--muted);padding:20px 0}}button{{background:white;color:var(--navy);border:0;border-radius:8px;padding:9px 14px;font:inherit;font-size:.88rem;font-weight:600;cursor:pointer;margin-top:16px}}
@media(max-width:820px){{main{{padding:16px}}.kpis{{grid-template-columns:repeat(2,minmax(0,1fr))}}.charts,.notes{{grid-template-columns:1fr}}header{{padding:24px}}}}
@media(max-width:380px){{.kpi,.panel{{padding:14px}}.kpis{{gap:8px}}}}
@media print{{body{{background:white}}main{{max-width:none;padding:0}}header,.fill,.track,td:nth-child(3){{print-color-adjust:exact;-webkit-print-color-adjust:exact}}button{{display:none}}.panel,.kpi{{break-inside:avoid}}.table-wrap{{overflow:visible}}}}
</style></head><body><main>
<header><div class="brand">Harbour Ledger · Cybersecurity portfolio</div><h1>Network resilience report</h1>
<p>Live isolated virtual lab · Baseline, controlled egress delay and recovery</p>
<button type="button" onclick="window.print()">Print / save as PDF</button></header>
<section class="kpis" aria-label="Key measurements">
<div class="kpi"><p>Average RTT increase</p><span class="number warn">{ratio(degraded['rtt_avg_ms'],base['rtt_avg_ms'])}</span><p>Delay versus baseline</p></div>
<div class="kpi"><p>HTTP response slowdown</p><span class="number warn">{ratio(degraded['http_total_ms'],base['http_total_ms'])}</span><p>Delay versus baseline</p></div>
<div class="kpi"><p>Observed aggregate ping loss</p><span class="number {'good' if total_loss==0 else 'warn'}">{total_loss:.2f}%</span><p>{total_recv} of {total_sent} replies</p></div>
<div class="kpi"><p>HTTP requests successful</p><span class="number {'good' if successful==3 else 'warn'}">{successful}/3</span><p>Single GET per condition</p></div>
</section>
<div class="charts">{bar_chart('rtt_avg_ms','ICMP round-trip latency')}{bar_chart('http_total_ms','HTTP total response time')}</div>
<section class="panel table-panel"><h2>Technical measurements</h2><div class="table-wrap">
<table><thead><tr><th scope="col">Metric</th><th scope="col">Baseline</th><th scope="col">100 ms delay</th><th scope="col">Recovered</th></tr></thead><tbody>{tbody}</tbody></table></div></section>
<div class="notes">
<section class="panel"><h2>Business interpretation</h2>
<p>Recovered average RTT is <strong>{ratio(recovery['rtt_avg_ms'], base['rtt_avg_ms'])}</strong> the baseline and recovered HTTP total time is <strong>{ratio(recovery['http_total_ms'],base['http_total_ms'])}</strong> the baseline.</p>
<p>Latency and HTTP status describe different aspects of service health. Monitor response time alongside availability; a reachable service can still perform poorly.</p>
<p>Establish business-specific service objectives before using a threshold or assigning a financial impact.</p></section>
<section class="panel"><h2>Method and limitations</h2>
<ul><li>Kali and Ubuntu communicate on a private VirtualBox lab network. Ubuntu's egress queue was temporarily configured with a 100 ms netem delay, then restored to fq_codel.</li>
<li>{total_sent} ICMP requests across three conditions; only three individual HTTP GET timings. These samples do not establish a production SLA.</li>
<li>Controlled degradation is not evidence of an attack, actual financial loss, or production outage.</li>
<li>Source: live measurement summary CSV. Packet-capture hashes are produced separately; the dashboard does not decode or verify captures.</li></ul></section></div>
<footer>Source: <code>06-performance-summary.csv</code> · Independent educational lab for a fictional accounting firm · Reproducible offline report</footer>
</main></body></html>"""

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_file", nargs="?", type=Path, default=DEFAULT)
    parser.add_argument("output", nargs="?", type=Path)
    args = parser.parse_args()
    source = args.csv_file.expanduser()
    dest = args.output.expanduser() if args.output else source.with_name("07-performance-dashboard.html")
    try:
        if source.resolve() == dest.resolve():
            raise ValueError("Output must be different from the CSV source.")
        content = render(read_data(source))
        dest.write_text(content, encoding="utf-8")
    except (OSError, KeyError, ValueError) as exc:
        parser.exit(1, f"Dashboard error: {exc}\n")
    print(f"Dashboard created: {dest}")

if __name__ == "__main__":
    main()

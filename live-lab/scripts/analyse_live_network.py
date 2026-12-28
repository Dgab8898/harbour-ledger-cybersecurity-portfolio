#!/usr/bin/env python3
"""Harbour Ledger: read-only analysis of live lab evidence (Python standard library)."""
import argparse
import csv
import hashlib
import re
from pathlib import Path

CONDITIONS = (
    ("baseline", "03-network-baseline.txt", "03-http-baseline.txt"),
    ("degraded_100ms", "04-latency-100ms.txt", "04-http-100ms.txt"),
    ("recovered", "05-network-recovery.txt", "05-http-recovery.txt"),
)
CAPTURES = ("01-icmp-baseline.pcapng", "02-tcp-handshake.pcapng")
NUMBER = r"\d+(?:\.\d+)?"

def match(pattern, content, name):
    result = re.search(pattern, content)
    if not result:
        raise ValueError(f"Required measurement missing from {name}")
    return result.groups()

def analyse(folder, condition, ping_file, http_file):
    p = (folder / ping_file).read_text(encoding="utf-8")
    h = (folder / http_file).read_text(encoding="utf-8")
    sent, received, loss = match(
        rf"(\d+) packets transmitted, (\d+) (?:packets )?received, ({NUMBER})% packet loss",
        p, ping_file)
    rtt = match(
        rf"(?:rtt|round-trip) min/avg/max/(?:mdev|stddev) = "
        rf"({NUMBER})/({NUMBER})/({NUMBER})/({NUMBER}) ms", p, ping_file)
    status, = match(r"(?m)^HTTP Status:[ \t]*(\d{3})[ \t]*$", h, http_file)
    connect, = match(rf"Connection Time:\s*({NUMBER})s", h, http_file)
    total, = match(rf"Total Response Time:\s*({NUMBER})s", h, http_file)
    sent, received = int(sent), int(received)
    rmin, ravg, rmax, mdev = map(float, rtt)
    connect_ms, total_ms = float(connect)*1000, float(total)*1000
    if sent <= 0 or not 0 < received <= sent or not 0 <= float(loss) <= 100:
        raise ValueError(f"Inconsistent packet counts in {ping_file}")
    if not 0 <= rmin <= ravg <= rmax or not 0 <= connect_ms <= total_ms:
        raise ValueError(f"Inconsistent timing values for {condition}")
    return {
        "condition": condition, "packets_sent": sent, "packets_received": received,
        "packet_loss_pct": float(loss), "rtt_min_ms": rmin, "rtt_avg_ms": ravg,
        "rtt_max_ms": rmax, "rtt_mdev_ms": mdev, "http_status": int(status),
        "tcp_connect_ms": round(connect_ms, 3), "http_total_ms": round(total_ms, 3),
        "ping_source": ping_file, "http_source": http_file,
    }

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("evidence", nargs="?", type=Path,
                        default=Path.home() / "Documents" / "harbour-ledger-evidence")
    args = parser.parse_args()
    folder = args.evidence.expanduser()
    names = list(CAPTURES) + [f for _, ping, http in CONDITIONS for f in (ping, http)]
    try:
        records = [analyse(folder, *case) for case in CONDITIONS]
        manifest = [(hashlib.sha256((folder / name).read_bytes()).hexdigest(), name)
                    for name in names]
    except (OSError, ValueError) as error:
        parser.exit(1, f"Evidence error: {error}\nNo analysis files written.\n")

    csv_path = folder / "06-performance-summary.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(records[0]))
        writer.writeheader()
        writer.writerows(records)
    hash_path = folder / "06-evidence-sha256.txt"
    hash_path.write_text("".join(f"{digest}  {name}\n" for digest, name in manifest),
                         encoding="utf-8")

    print("\nHARBOUR LEDGER | LIVE LAB PERFORMANCE")
    print(f"{'Condition':<18} {'Sent/recv':>10} {'Loss %':>8} {'RTT ms':>10} {'TCP ms':>10} {'HTTP ms':>10} {'Status':>7}")
    for r in records:
        count = f"{r['packets_sent']}/{r['packets_received']}"
        print(f"{r['condition']:<18} {count:>10} {r['packet_loss_pct']:8.2f} "
              f"{r['rtt_avg_ms']:10.3f} {r['tcp_connect_ms']:10.3f} "
              f"{r['http_total_ms']:10.3f} {r['http_status']:7d}")
    baseline, degraded, recovered = records
    for key, title in (("rtt_avg_ms", "Average RTT"), ("http_total_ms", "HTTP total time")):
        if baseline[key] > 0:
            print(f"{title}: degraded/baseline = {degraded[key]/baseline[key]:.2f}x; "
                  f"recovered/baseline = {recovered[key]/baseline[key]:.2f}x")
    if len({r["packets_sent"] for r in records}) != 1:
        print("Note: ping sample counts differ across conditions.")
    print("HTTP timings are individual requests, not a long-term SLA.")
    print("Capture files are hashed but not decoded by this program.")
    print(f"\nCreated: {csv_path}\nCreated: {hash_path}")

if __name__ == "__main__":
    main()

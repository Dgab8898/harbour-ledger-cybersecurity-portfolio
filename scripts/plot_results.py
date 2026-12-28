#!/usr/bin/env python3
import csv
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"results"
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":11,"axes.spines.top":False,"axes.spines.right":False,"axes.titleweight":"bold"})
# plot 1
summary=json.loads((OUT/"handshake_summary.json").read_text())
labels=["Baseline","Degraded"]; complete=[summary[k]["completed_handshakes"] for k in ["baseline","degraded"]]
incomplete=[summary[k]["incomplete_handshakes"] for k in ["baseline","degraded"]]
fig,ax=plt.subplots(figsize=(8.8,4.8))
ax.bar(labels,complete,color="#1d7f73",label="Completed handshake",width=.5)
ax.bar(labels,incomplete,bottom=complete,color="#d69b4d",label="Incomplete handshake",width=.5)
for i,k in enumerate(["baseline","degraded"]):
    ax.text(i,complete[i]+incomplete[i]+2,f'{summary[k]["completion_pct"]:.1f}% complete',ha="center",fontweight="bold")
ax.set_ylim(0,116);ax.set_ylabel("Unique observed connection attempts")
ax.set_title("TCP handshake outcomes: baseline vs degraded")
ax.legend(loc="upper left",frameon=False);ax.grid(axis="y",alpha=.18)
fig.text(.5,.01,"Synthetic offline capture fixtures; no live attack or measured outage.",ha="center",fontsize=9,color="#475569")
fig.tight_layout(rect=[0,.04,1,1]);fig.savefig(OUT/"handshake_comparison.png",dpi=180);plt.close(fig)
# plot 2
fig,ax=plt.subplots(figsize=(9,5))
for name,label,color in [("baseline","Baseline","#1d7f73"),("busy","Competing traffic","#2459a6")]:
    with (OUT/f"rtt_{name}.csv").open() as f:
        rows=list(csv.DictReader(f))
    ax.plot([float(r["send_time_s"]) for r in rows],[float(r["rtt_ms"]) for r in rows],label=label,color=color,linewidth=2)
ax.axvspan(1.5,3.5,alpha=.13,color="#d69b4d",label="Competing sends scheduled")
ax.set_title("Modeled RTT to n3 rises when the shared link queues")
ax.set_xlabel("Source send time (s)");ax.set_ylabel("Send-to-ACK delay (ms)")
ax.grid(alpha=.18);ax.legend(frameon=False,loc="upper right")
fig.text(.5,.01,"Deterministic queue model; not ns-3 or measured real TCP performance.",ha="center",fontsize=9,color="#475569")
fig.tight_layout(rect=[0,.04,1,1]);fig.savefig(OUT/"rtt_over_time.png",dpi=180);plt.close(fig)

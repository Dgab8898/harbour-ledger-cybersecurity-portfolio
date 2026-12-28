#!/usr/bin/env python3
"""Deterministic, four-node discrete-event queue model, not ns-3 or real TCP.

Each directional link is FIFO, finite-rate, infinite queue, fixed propagation.
Every modelled data segment receives a single immediate ACK at the sink.
No network traffic is sent and no real application or TCP congestion control
is simulated. All event times are model outputs in seconds.
"""
import csv
import heapq
import itertools
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
LINKS={
    ("n0","n1"):(32000,0.004), ("n1","n0"):(32000,0.004),
    ("n1","n2"):(1000000,0.003), ("n2","n1"):(1000000,0.003),
    ("n1","n3"):(1000000,0.008), ("n3","n1"):(1000000,0.008)
}
def run(competing):
    queue=[]; ctr=itertools.count();free={k:0.0 for k in LINKS}; rows=[]
    def enqueue(t,kind,flow,msg,path,hop,size):
        heapq.heappush(queue,(t,next(ctr),kind,flow,msg,path,hop,size))
    def record(t,event,node,flow,msg,size):
        rows.append((event,f"{t:.9f}",node,flow,msg,size))
    # 60 segments, each 50-byte payload + assumed 40 bytes IP/TCP overhead.
    for i in range(60):
        enqueue(i*.1,"DATA","n0-n3",f"d3-{i:03}",("n0","n1","n3"),0,90)
    # 100 competing n0->n2 segments during a 2-second busy interval.
    if competing:
        for i in range(100):
            enqueue(1.5+i*.02,"DATA","n0-n2",f"d2-{i:03}",("n0","n1","n2"),0,90)
    while queue:
        t,_,kind,flow,msg,path,hop,size=heapq.heappop(queue)
        node=path[hop]
        if hop==0:
            record(t, "SEND" if kind=="DATA" else "ACK_SEND",node,flow,msg,size)
        else:
            record(t,"HOP_ARRIVAL" if hop<len(path)-1 else ("DATA_RECV" if kind=="DATA" else "ACK_RECV"),node,flow,msg,size)
        if hop==len(path)-1:
            if kind=="DATA":
                enqueue(t,"ACK",flow,msg,tuple(reversed(path)),0,40)
            continue
        link=(node,path[hop+1]); bps,prop=LINKS[link]
        start=max(t,free[link]);end=start+size*8/bps;free[link]=end
        enqueue(end+prop,kind,flow,msg,path,hop+1,size)
    return rows

def main():
    (ROOT/"data").mkdir(exist_ok=True)
    for name,busy in [("baseline",False),("busy",True)]:
        with (ROOT/"data"/f"trace_{name}.csv").open("w",newline="") as f:
            w=csv.writer(f,lineterminator="\n");w.writerow(["event","time_s","node","flow","message_id","wire_bytes"]);w.writerows(run(busy))
    print("Created two modeled four-node traces")

if __name__=="__main__":main()

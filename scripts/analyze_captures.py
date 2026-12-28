#!/usr/bin/env python3
"""Read-only classic Ethernet/IPv4/TCP PCAP analyzer for this lab."""
import csv
import json
import struct
import ipaddress
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SERVER, PORT = "192.0.2.80", 443

def packets(path):
    with Path(path).open("rb") as f:
        hdr = f.read(24)
        if len(hdr) != 24 or hdr[:4] != bytes.fromhex("d4c3b2a1"):
            raise ValueError("Expected little-endian classic microsecond PCAP")
        if struct.unpack_from("<I", hdr, 20)[0] != 1:
            raise ValueError("Expected Ethernet link type")
        index = 0
        while record := f.read(16):
            if len(record) != 16:
                raise ValueError("Truncated record header")
            sec, us, incl, orig = struct.unpack("<IIII", record)
            if incl > 65535 or incl > orig:
                raise ValueError("Invalid record length")
            frame = f.read(incl)
            index += 1
            if len(frame) != incl:
                raise ValueError("Truncated packet")
            if len(frame) < 54 or frame[12:14] != b"\x08\x00":
                continue
            if frame[14] >> 4 != 4 or frame[23] != 6:
                continue
            ihl = (frame[14] & 15)*4
            pos = 14+ihl
            if ihl < 20 or len(frame) < pos+20 or struct.unpack_from("!H", frame, 20)[0] & 0x3fff:
                continue
            src, dst = (str(ipaddress.IPv4Address(frame[x:x+4])) for x in (26,30))
            sport,dport,seq,ack=struct.unpack_from("!HHII",frame,pos)
            flags=frame[pos+13]
            yield dict(frame=index, time_s=sec+us/1e6, src=src, dst=dst,
                       sport=sport, dport=dport, seq=seq, ack=ack, flags=flags)

def classify(path):
    states={}
    counts={"syn_packets":0,"synack_packets":0,"ack_packets":0}
    rows=[]
    for p in packets(path):
        rows.append(p)
        src,dst,sp,dp=p["src"],p["dst"],p["sport"],p["dport"]
        flags=p["flags"]
        if dst==SERVER and dp==PORT:
            key=(src,sp,dst,dp)
            if flags&0x02 and not flags&0x10:
                counts["syn_packets"]+=1
                states.setdefault(key, {"client_seq":p["seq"],"syn_frame":p["frame"],"response":False,"complete":False})
            elif flags&0x10 and not flags&0x06:
                counts["ack_packets"]+=1
                st=states.get(key)
                if st and st["response"] and p["seq"]==(st["client_seq"]+1)%2**32 and p["ack"]==(st["server_seq"]+1)%2**32:
                    st["complete"]=True
                    st.setdefault("ack_frame",p["frame"])
        elif src==SERVER and sp==PORT and (flags&0x12)==0x12:
            counts["synack_packets"]+=1
            st=states.get((dst,dp,src,sp))
            if st and p["ack"]==(st["client_seq"]+1)%2**32:
                st["response"]=True
                st.setdefault("server_seq",p["seq"])
                st.setdefault("synack_frame",p["frame"])
    flows=[]
    for key,st in states.items():
        flows.append({"client":key[0],"client_port":key[1],"server":key[2],"server_port":key[3],
             "syn_frame":st["syn_frame"],"synack_frame":st.get("synack_frame",""),
             "ack_frame":st.get("ack_frame",""),"complete":st["complete"]})
    n=len(flows); complete=sum(x["complete"] for x in flows)
    metrics={"observed_tcp_packets":len(rows),"study_window_s":60,"unique_attempts":n, **counts,
             "responded_flows":sum(v["response"] for v in states.values()),
             "completed_handshakes":complete,"incomplete_handshakes":n-complete,
             "completion_pct":round(100*complete/n,2) if n else None}
    return metrics,rows,flows

def main():
    out=ROOT/"results";out.mkdir(exist_ok=True)
    results={}
    for name in ["baseline","degraded"]:
        metrics,rows,flows=classify(ROOT/"data"/f"{name}.pcap")
        results[name]=metrics
        for label,data in [("packets",rows),("flows",flows)]:
            with (out/f"{name}_{label}.csv").open("w",newline="") as f:
                w=csv.DictWriter(f,fieldnames=list(data[0]),lineterminator="\n");w.writeheader();w.writerows(data)
    (out/"handshake_summary.json").write_text(json.dumps(results,indent=2)+"\n")
    print(json.dumps(results,indent=2))

if __name__=="__main__":
    main()

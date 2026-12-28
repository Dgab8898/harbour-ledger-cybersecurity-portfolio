import csv
import importlib.util
import json
import pathlib
import subprocess
import unittest
import tempfile
import struct
import sys
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from analyze_captures import classify
from generate_captures import checksum, frame
from simulate_network import run

class TestLab(unittest.TestCase):
    def test_ipv4_tcp_checksums(self):
        pkt=frame("198.51.100.1","192.0.2.80",41000,443,100,0,2,1)
        self.assertEqual(checksum(pkt[14:34]),0)
        pseudo=pkt[26:34]+struct.pack("!BBH",0,6,len(pkt)-34)
        self.assertEqual(checksum(pseudo+pkt[34:]),0)
    def test_handshake_counts(self):
        for name,n,c in (("baseline",24,23),("degraded",96,16)):
            m,_,flows=classify(ROOT/"data"/f"{name}.pcap")
            self.assertEqual((m["unique_attempts"],m["completed_handshakes"]),(n,c))
            self.assertEqual(m["incomplete_handshakes"],n-c)
            self.assertEqual(m["responded_flows"],n)
        self.assertGreater(classify(ROOT/"data/degraded.pcap")[0]["synack_packets"],96)
    def test_trace_order_and_flow(self):
        for busy in (False,True):
            rows=run(busy)
            self.assertEqual([float(r[1]) for r in rows],sorted(float(r[1]) for r in rows))
            sent=[r for r in rows if r[0]=="SEND" and r[3]=="n0-n3"]
            recv=[r for r in rows if r[0]=="ACK_RECV" and r[3]=="n0-n3"]
            self.assertEqual(len(sent),60)
            self.assertEqual({r[4] for r in sent},{r[4] for r in recv})
    def test_rtt(self):
        stats={}
        for name in ["baseline","busy"]:
            with (ROOT/"results"/f"rtt_summary_{name}.csv").open() as f:
                stats[name]=next(csv.DictReader(f))
            s=stats[name]
            self.assertEqual(int(s["samples"]),60)
            self.assertLessEqual(float(s["min_ms"]),float(s["mean_ms"]))
            self.assertLessEqual(float(s["mean_ms"]),float(s["max_ms"]))
        self.assertGreater(float(stats["busy"]["mean_ms"]),float(stats["baseline"]["mean_ms"]))
        # Baseline propagation + serialization along four directional links.
        self.assertAlmostEqual(float(stats["baseline"]["mean_ms"]),57.54,places=4)
    def test_awk_rejects_duplicate_pairs(self):
        trace="event,time_s,node,flow,message_id,wire_bytes\nSEND,1,n0,n0-n3,a,90\nACK_RECV,1.1,n0,n0-n3,a,40\nACK_RECV,1.2,n0,n0-n3,a,40\nSEND,2,n0,n0-n3,b,90\nACK_RECV,2.05,n0,n0-n3,b,40\n"
        r=subprocess.run(["awk","-f",str(ROOT/"scripts/rtt.awk")],input=trace,text=True,capture_output=True,check=True)
        self.assertIn("b,2.000000000,50.000000",r.stdout)
        self.assertNotIn("\na,",r.stdout)
        self.assertIn("skipped 1",r.stderr)
if __name__=="__main__":unittest.main()

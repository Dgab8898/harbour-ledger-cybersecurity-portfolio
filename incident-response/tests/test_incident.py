import csv
import hashlib
import json
import sys
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from run_scenario import correlate,make_events,minutes,summarize,DATA,OUT

class IncidentTest(unittest.TestCase):
    def test_reference_alert(self):
        result=correlate(make_events())
        self.assertEqual(len(result),1)
        self.assertEqual(result[0]["account"],"staff-01")
        self.assertEqual(result[0]["evidence_event_ids"],["E03","E04","E05"])
    def test_authorised_change_does_not_alert(self):
        events=make_events()
        events[4]["approved_change"]=True
        self.assertEqual(correlate(events),[])
    def test_unrelated_session_does_not_alert(self):
        events=make_events()
        events[4]["session_id"]="independent-session"
        self.assertEqual(correlate(events),[])
    def test_outside_window_does_not_alert(self):
        events=make_events()
        events[4]["timestamp_utc"]="2027-01-15T09:20:00Z"
        self.assertEqual(correlate(events),[])
    def test_timeline_and_metrics(self):
        with (OUT/"timeline.csv").open(newline="") as f: rows=list(csv.DictReader(f))
        self.assertEqual(len(rows),19)
        times=[r["timestamp_utc"] for r in rows]
        self.assertEqual(times,sorted(times))
        s=summarize(correlate(make_events()))
        self.assertEqual(s["detection_to_containment_min"],11)
        self.assertEqual(s["detection_to_recovery_min"],53)
        self.assertEqual(s["awareness"]["reporting_pct"],50.0)
        self.assertEqual(s["awareness"]["interaction_pct"],25.0)
        with self.assertRaises(ValueError):minutes("2027-01-15T09:10:00Z","2027-01-15T09:09:00Z")
    def test_evidence_manifest(self):
        for line in (OUT/"evidence_sha256.txt").read_text().splitlines():
            digest,name=line.split("  ",1)
            self.assertEqual(hashlib.sha256((ROOT/name).read_bytes()).hexdigest(),digest)
if __name__=="__main__":unittest.main()

#!/usr/bin/env python3
"""Generate and analyse a fictional defensive tabletop exercise; offline only.

No email transmission, authentication, credential collection, remote access,
or system configuration changes. All actions in response_actions.csv are
prewritten tabletop records, not executed containment or recovery.
"""
import csv
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable

ROOT = Path(__file__).resolve().parent
DATA, OUT = ROOT / "data", ROOT / "results"

def iso(t):
    return f"2027-01-15T{t}:00Z"

def dt(t):
    return datetime.fromisoformat(t.replace("Z","+00:00"))

def event(i, t, source, kind, account, session="", detail="", authorised=None):
    return dict(event_id=f"E{i:02}", timestamp_utc=iso(t), source=source, type=kind,
                account=account, session_id=session, detail=detail, approved_change=authorised)

def make_events():
    return [
        event(1,"08:53","identity","sign_in","staff-02","sim-normal-1","Known device"),
        event(2,"08:56","mail_audit","rule_change","staff-02","sim-normal-1","Routine approved sorting rule",True),
        event(3,"09:04","user_report","suspicious_message_report","staff-01","","Employee reports unexpected external message; body not retained"),
        event(4,"09:06","identity","unfamiliar_session","staff-01","sim-case-1","Fictional risk alert; device not recognised"),
        event(5,"09:07","mail_audit","rule_change","staff-01","sim-case-1","Unapproved mailbox configuration change",False),
        event(6,"09:08","finance","payment_change_hold","staff-01","","Unverified payee-change request held for independent verification"),
        event(7,"09:09","identity","unfamiliar_session","staff-03","sim-benign-1","New approved workstation; separate account"),
        event(8,"09:11","service_desk","approved_device_verified","staff-03","sim-benign-1","Workstation provisioning ticket confirmed",True),
        event(9,"09:19","finance","payment_hold_verified","staff-01","","Finance records show request not released"),
        event(10,"10:12","identity","normal_sign_in_verified","staff-01","sim-recovered-1","Expected test device and additional verification"),
        event(11,"10:15","service_desk","recovery_check_passed","staff-01","sim-recovered-1","Scripted validation evidence; simulation only")
    ]

def make_actions():
    return [
        ("09:10","triage","incident_coordinator","Open case; confirm scope, time source and preserve evidence","scripted"),
        ("09:12","finance_safeguard","finance_lead","Hold uncertain payment; check approved supplier record using independent contact","scripted"),
        ("09:18","containment","identity_admin","Record approved simulated session restriction and temporary account safeguard","scripted"),
        ("09:32","eradication","mail_admin","Record review of mailbox rules, access grants and recovery settings; remove unauthorised changes in tabletop","scripted"),
        ("10:00","recovery","service_owner","Record planned restoration after controlled identity reset and review","scripted"),
        ("10:15","verification","incident_coordinator","Record verified test sign-in, mailbox review and finance hold confirmation","scripted"),
        ("11:00","lessons_learned","risk_owner","Assign access, awareness and payment-control improvements","scripted"),
    ]

def make_awareness():
    # Separate exercise with synthetic per-participant outcomes. No campaign sent.
    return [
        (f"participant-{i:02}", True, i <= 8, i in (1,2,3), i in (2,4,5,7,9,12))
        for i in range(1,13)
    ]

def write_rows(path, fields, rows):
    with path.open("w", newline="",encoding="utf-8") as f:
        w=csv.writer(f,lineterminator="\n"); w.writerow(fields); w.writerows(rows)

def generate():
    DATA.mkdir(exist_ok=True)
    (DATA/"events.jsonl").write_text("".join(json.dumps(x,sort_keys=True)+"\n" for x in make_events()),encoding="utf-8")
    write_rows(DATA/"response_actions.csv",["timestamp_utc","phase","role","tabletop_decision","status"],
               [(iso(t),phase,role,decision,status) for t,phase,role,decision,status in make_actions()])
    write_rows(DATA/"awareness_outcomes.csv",["participant","delivered_mock","viewed_mock","interacted_mock","reported_mock"],make_awareness())

def read_events():
    return [json.loads(line) for line in (DATA/"events.jsonl").read_text().splitlines() if line]

def correlate(events: Iterable[dict], max_gap_seconds=600):
    """Correlate same-account report, session alert, and unapproved mail change.

    This transparent triage rule is purpose-built for the fixture; it is not
    a production detector or proof of compromise.
    """
    items=sorted(events,key=lambda x: (dt(x["timestamp_utc"]),x["event_id"]))
    reports={}; sessions={}; alerts=[]; seen=set()
    for x in items:
        account=x["account"]; kind=x["type"]; t=dt(x["timestamp_utc"])
        if kind=="suspicious_message_report":
            reports.setdefault(account,[]).append(x)
        elif kind=="unfamiliar_session" and x["session_id"]:
            sessions.setdefault((account,x["session_id"]),[]).append(x)
        elif kind=="rule_change" and x["approved_change"] is False and x["session_id"]:
            session_key=(account,x["session_id"])
            if session_key in seen: continue
            finding=None
            for report in reversed(reports.get(account,[])):
                for login in reversed(sessions.get(session_key,[])):
                    r,l=dt(report["timestamp_utc"]),dt(login["timestamp_utc"])
                    if r <= l <= t and 0 <= (t-r).total_seconds() <= max_gap_seconds:
                        finding={"alert_id":f"IR-{len(alerts)+1:03}","account":account,
                                 "session_id":x["session_id"],"detected_at_utc":x["timestamp_utc"],
                                 "first_observed_at_utc":report["timestamp_utc"],
                                 "evidence_event_ids":[report["event_id"],login["event_id"],x["event_id"]],
                                 "priority":"HIGH","confidence":"triage hypothesis; investigate",
                                 "finding":"Correlated report, unfamiliar session and unapproved mailbox change"}
                        break
                if finding: break
            if finding: alerts.append(finding);seen.add(session_key)
    return alerts

def awareness():
    with (DATA/"awareness_outcomes.csv").open(newline="") as f: rows=list(csv.DictReader(f))
    if len({r["participant"] for r in rows})!=len(rows):raise ValueError("Duplicate participant")
    delivered=[r for r in rows if r["delivered_mock"]=="True"]
    if not delivered: raise ValueError("No delivered mock records")
    counts={k:sum(r[k]=="True" for r in delivered) for k in ("viewed_mock","interacted_mock","reported_mock")}
    return {"synthetic_delivered":len(delivered),**counts,
            "viewed_pct":round(100*counts["viewed_mock"]/len(delivered),2),
            "interaction_pct":round(100*counts["interacted_mock"]/len(delivered),2),
            "reporting_pct":round(100*counts["reported_mock"]/len(delivered),2)}

def minutes(a,b):
    value=(dt(b)-dt(a)).total_seconds()/60
    if value<0:raise ValueError("Milestone time order invalid")
    return value

def summarize(alerts):
    if len(alerts)!=1:raise ValueError("Reference fixture must produce one alert")
    a=alerts[0]
    with (DATA/"response_actions.csv").open(newline="") as f: rows=list(csv.DictReader(f))
    phases={r["phase"]:r["timestamp_utc"] for r in rows}
    detect=a["detected_at_utc"]
    milestones=[detect,phases["triage"],phases["containment"],phases["eradication"],phases["recovery"],phases["verification"]]
    for old,new in zip(milestones,milestones[1:]):minutes(old,new)
    return {"note":"Elapsed times describe fictional scripted events, not actual incident performance.",
            "alerts":len(alerts),"first_observation_to_detection_min":minutes(a["first_observed_at_utc"],detect),
            "detection_to_triage_min":minutes(detect,phases["triage"]),
            "detection_to_containment_min":minutes(detect,phases["containment"]),
            "detection_to_eradication_min":minutes(detect,phases["eradication"]),
            "detection_to_recovery_min":minutes(detect,phases["recovery"]),
            "detection_to_verification_min":minutes(detect,phases["verification"]),
            "awareness":awareness()}

def main():
    generate();OUT.mkdir(exist_ok=True)
    events=read_events(); alerts=correlate(events); summary=summarize(alerts)
    (OUT/"alerts.json").write_text(json.dumps(alerts,indent=2)+"\n")
    (OUT/"summary.json").write_text(json.dumps(summary,indent=2)+"\n")
    timeline=[]
    for x in events:
        timeline.append((x["timestamp_utc"],x["event_id"],x["source"],x["type"],x["account"],x["detail"],"synthetic event"))
    for a in alerts:
        timeline.append((a["detected_at_utc"],a["alert_id"],"local_rule","correlated_alert",a["account"],"; ".join(a["evidence_event_ids"]),"derived from synthetic events"))
    with (DATA/"response_actions.csv").open(newline="") as f:
        for i,r in enumerate(csv.DictReader(f),1):
            timeline.append((r["timestamp_utc"],f"R{i:02}",r["role"],r["phase"],"case",r["tabletop_decision"],"scripted tabletop decision"))
    timeline.sort(key=lambda x:(x[0],x[1]))
    write_rows(OUT/"timeline.csv",["timestamp_utc","record_id","source_or_role","event_or_phase","subject","detail","provenance"],timeline)
    (OUT/"evidence_sha256.txt").write_text("".join(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  data/{p.name}\n" for p in sorted(DATA.iterdir()) if p.is_file()))
    print(json.dumps(summary,indent=2))

if __name__=="__main__":main()

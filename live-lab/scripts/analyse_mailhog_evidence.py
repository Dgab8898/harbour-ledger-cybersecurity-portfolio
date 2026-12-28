#!/usr/bin/env python3
"""Offline analysis of Harbour Ledger's two local MailHog test emails."""
import argparse
import csv
import hashlib
import json
import re
from datetime import timezone
from email import policy
from email.parser import BytesParser
from email.utils import parsedate_to_datetime
from pathlib import Path

DEFAULT = Path.home() / "Documents" / "harbour-ledger-evidence"
INDEX = "08-mailhog-index.json"
EMAILS = ("08-mailhog-report-01.eml", "08-mailhog-report-02.eml")
MANIFEST = "08-email-sha256.txt"

def sha256(data):
    return hashlib.sha256(data).hexdigest()

def verified_inputs(folder):
    expected = {}
    for line in (folder / MANIFEST).read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        match = re.fullmatch(r"([a-fA-F0-9]{64}) [ *](.+)", line)
        if not match:
            raise ValueError("Malformed SHA-256 manifest line")
        digest, filename = match.groups()
        if filename in expected:
            raise ValueError(f"Duplicate manifest entry: {filename}")
        expected[filename] = digest.lower()
    if set(expected) != {INDEX, *EMAILS}:
        raise ValueError("Manifest must list exactly the three expected email files")
    data = {}
    for name, digest in expected.items():
        content = (folder / name).read_bytes()
        if sha256(content) != digest:
            raise ValueError(f"Integrity verification failed: {name}")
        data[name] = content
    return data

def header_values(message, name):
    # Preserve the literal header values rather than treating them as verified identities.
    return [" ".join(value.split()) for key, value in message.raw_items()
            if key.lower() == name.lower()]

def header(message, name):
    return " | ".join(header_values(message, name))

def timestamp(value):
    if not value:
        return ""
    try:
        date = parsedate_to_datetime(value)
        return date.astimezone(timezone.utc).isoformat() if date.tzinfo else ""
    except (ValueError, TypeError, OverflowError):
        return ""

def analyse(name, data, ids):
    message = BytesParser(policy=policy.default).parsebytes(data)
    received = header_values(message, "Received")
    latest = received[0] if received else ""
    received_utc = timestamp(latest.rsplit(";", 1)[-1]) if ";" in latest else ""
    message_id = header(message, "Message-ID").strip("<>")
    body = message.get_body(preferencelist=("plain", "html"))
    body_content = ""
    if body is not None:
        decoded = body.get_content(errors="replace")
        if isinstance(decoded, str):
            body_content = decoded.replace("\r\n", "\n").replace("\r", "\n")
    return {
        "evidence_file": name,
        "sha256": sha256(data),
        "from_header": header(message, "From"),
        "to_header": header(message, "To"),
        "subject": header(message, "Subject"),
        "return_path": header(message, "Return-Path"),
        "message_id": message_id,
        "id_in_mailhog_index": message_id in ids if message_id else False,
        "date_header": header(message, "Date"),
        "date_header_utc": timestamp(header(message, "Date")),
        "received_latest": latest,
        "received_utc": received_utc,
        "received_header_count": len(received),
        "authentication_results_present": bool(header_values(message, "Authentication-Results")),
        "attachment_count": sum(1 for _ in message.iter_attachments()),
        "http_url_count_in_body": len(re.findall(r"https?://[^\s<>]+", body_content, re.I)),
        "decoded_body_sha256": sha256(body_content.encode("utf-8")) if body is not None else "",
        "parser_defects": "; ".join(type(d).__name__ for d in message.defects),
    }

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("evidence", nargs="?", type=Path, default=DEFAULT)
    args = parser.parse_args()
    folder = args.evidence.expanduser()
    try:
        data = verified_inputs(folder)
        index = json.loads(data[INDEX])
        if not isinstance(index, list):
            raise ValueError("Expected MailHog v1 email inventory list")
        ids = {str(row.get("ID", row.get("id", ""))).strip("<>") for row in index}
        records = [analyse(name, data[name], ids) for name in EMAILS]
        for record in records:
            if not record["subject"] or not record["from_header"]:
                raise ValueError(f"No expected email headers in {record['evidence_file']}")
    except (OSError, ValueError, TypeError, AttributeError) as exc:
        parser.exit(1, f"Evidence error: {exc}\nNo new analysis files written.\n")

    first, second = records
    fields = ("from_header", "to_header", "subject", "decoded_body_sha256")
    same_content = bool(first["decoded_body_sha256"]) and all(first[f] == second[f] for f in fields)
    distinct_ids = bool(first["message_id"] and second["message_id"]
                        and first["message_id"] != second["message_id"])
    lines = ["HARBOUR LEDGER | EMAIL FORENSIC ANALYSIS",
             f"Integrity checks passed: {len(data)}/3",
             f"MailHog index entries: {len(index)}",
             f"Messages examined: {len(records)}", ""]
    for record in records:
        lines += [record["evidence_file"],
                  f"  From: {record['from_header']}",
                  f"  To: {record['to_header']}",
                  f"  Subject: {record['subject']}",
                  f"  Message-ID: {record['message_id'] or 'Not present'}",
                  f"  ID in MailHog index: {record['id_in_mailhog_index']}",
                  f"  Received UTC: {record['received_utc'] or 'Not available'}",
                  f"  Date header: {record['date_header'] or 'Not present'}",
                  f"  Attachments: {record['attachment_count']}",
                  f"  HTTP(S) URLs in decoded body: {record['http_url_count_in_body']}",
                  f"  Authentication-Results header present: {record['authentication_results_present']}", ""]
    lines += [f"Matching sender, recipient, subject and decoded body: {same_content}",
              f"Distinct message IDs: {distinct_ids}"]
    if same_content and distinct_ids:
        lines += ["Interpretation: matching content in two separately identified messages; "
                  "consistent with repeated controlled submissions, not proof of an attack."]
    lines += ["Scope: local training messages only. Header values do not authenticate senders.",
              "Missing authentication information is not proof of malicious activity.",
              "URLs and attachments are counted but never opened. No malware or compromise verdict is made.",
              "SHA-256 verifies consistency with the saved manifest, not provenance or authenticity."]
    csv_path = folder / "09-email-forensic-summary.csv"
    with csv_path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(records[0]))
        writer.writeheader()
        writer.writerows(records)
    txt_path = folder / "09-email-forensic-report.txt"
    txt_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print(f"\nCreated: {csv_path}\nCreated: {txt_path}")

if __name__ == "__main__":
    main()

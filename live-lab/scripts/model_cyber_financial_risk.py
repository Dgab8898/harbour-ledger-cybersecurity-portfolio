#!/usr/bin/env python3
"""Harbour Ledger | Illustrative finance-focused cyber risk model (AUD).

Only the HTTP timings come from the live lab. All business exposures, event
frequencies, probabilities, staff costs and control costs are fictional
planning inputs, not estimates inferred from the lab or forecasts.
"""
import argparse
import csv
import json
from decimal import Decimal, ROUND_HALF_UP, InvalidOperation
from pathlib import Path

DEFAULT_DIR = Path.home() / "Documents" / "harbour-ledger-evidence"
DEFAULTS = {
    "currency": "AUD",
    "assumption_note": "Illustrative inputs only; no observed fraud or actual business loss.",
    "annual_control_cost_aud": "3500",
    "fraud_scenarios": [
        {"scenario": "low", "annual_incidents": "0.2", "payment_at_risk_aud": "50000",
         "prob_payment_loss_before": "0.10", "prob_payment_loss_after": "0.03",
         "unrecovered_fraction": "0.60", "response_cost_per_incident_aud": "2500"},
        {"scenario": "base", "annual_incidents": "0.5", "payment_at_risk_aud": "100000",
         "prob_payment_loss_before": "0.20", "prob_payment_loss_after": "0.04",
         "unrecovered_fraction": "0.70", "response_cost_per_incident_aud": "4500"},
        {"scenario": "high", "annual_incidents": "1.0", "payment_at_risk_aud": "150000",
         "prob_payment_loss_before": "0.35", "prob_payment_loss_after": "0.08",
         "unrecovered_fraction": "0.80", "response_cost_per_incident_aud": "8000"},
    ],
    "latency": {"affected_staff": "20", "requests_per_staff_per_day": "100",
                "degraded_workdays_per_year": "10", "loaded_labour_rate_aud_per_hour": "75",
                "fraction_of_delay_that_is_productive_time_lost": "0.50"},
}

def decimal(value):
    val = Decimal(str(value))
    if not val.is_finite() or val < 0:
        raise ValueError("Inputs must be finite and non-negative")
    return val

def probability(value):
    val = decimal(value)
    if val > 1:
        raise ValueError("Probabilities and fractions must be between zero and one")
    return val

def quant(value, precision="0.01"):
    return str(value.quantize(Decimal(precision), rounding=ROUND_HALF_UP))

def money(value):
    return f"{value:,.2f}"

def read_live(folder):
    with (folder / "06-performance-summary.csv").open(encoding="utf-8-sig", newline="") as f:
        rows = {r["condition"]: r for r in csv.DictReader(f)}
    baseline = decimal(rows["baseline"]["http_total_ms"])
    degraded = decimal(rows["degraded_100ms"]["http_total_ms"])
    if baseline <= 0 or degraded < baseline:
        raise ValueError("Expected positive baseline and degraded timing at least as high")
    return baseline, degraded

def fraud_model(assumptions):
    cost = decimal(assumptions["annual_control_cost_aud"])
    rows = []
    cases = assumptions["fraud_scenarios"]
    if len(cases) != 3 or {r["scenario"] for r in cases} != {"low", "base", "high"}:
        raise ValueError("Provide low, base and high scenarios")
    for case in cases:
        frequency = decimal(case["annual_incidents"])
        payment = decimal(case["payment_at_risk_aud"])
        before = probability(case["prob_payment_loss_before"])
        after = probability(case["prob_payment_loss_after"])
        unrecovered = probability(case["unrecovered_fraction"])
        response = decimal(case["response_cost_per_incident_aud"])
        if after > before:
            raise ValueError("Illustrative post-control probability cannot exceed baseline")
        # Frequency and response costs stay constant; control changes payment loss probability only.
        per_before = response + payment * before * unrecovered
        per_after = response + payment * after * unrecovered
        annual_before = frequency * per_before
        annual_after = frequency * per_after
        avoided = annual_before - annual_after
        net = avoided - cost
        saving_per_event = per_before - per_after
        rows.append({
            "scenario": case["scenario"],
            "annual_incident_frequency": str(frequency),
            "payment_at_risk_aud": quant(payment),
            "prob_payment_loss_before": str(before),
            "prob_payment_loss_after": str(after),
            "unrecovered_fraction": str(unrecovered),
            "response_cost_per_incident_aud": quant(response),
            "expected_loss_per_incident_before_aud": quant(per_before),
            "expected_loss_per_incident_after_aud": quant(per_after),
            "expected_annual_loss_before_aud": quant(annual_before),
            "expected_annual_loss_after_excl_control_aud": quant(annual_after),
            "expected_annual_avoided_loss_aud": quant(avoided),
            "annual_control_cost_aud": quant(cost),
            "expected_annual_net_benefit_aud": quant(net),
            "break_even_incidents_per_year": quant(cost / saving_per_event, "0.0001") if saving_per_event > 0 else "",
        })
    return rows

def latency_model(assumptions, baseline, degraded):
    latency = assumptions["latency"]
    staff = decimal(latency["affected_staff"])
    requests = decimal(latency["requests_per_staff_per_day"])
    days = decimal(latency["degraded_workdays_per_year"])
    rate = decimal(latency["loaded_labour_rate_aud_per_hour"])
    wait = probability(latency["fraction_of_delay_that_is_productive_time_lost"])
    delta = degraded - baseline
    hours = staff * requests * days * delta / Decimal("3600000") * wait
    return {
        "observed_baseline_http_ms": str(baseline),
        "observed_degraded_http_ms": str(degraded),
        "observed_incremental_http_ms": str(delta),
        "assumed_total_requests_during_degraded_period": quant(staff * requests * days, "1"),
        "estimated_lost_productive_hours": quant(hours, "0.0001"),
        "illustrative_productivity_cost_aud": quant(hours * rate),
    }

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("evidence", nargs="?", type=Path, default=DEFAULT_DIR)
    parser.add_argument("--assumptions", type=Path, help="Optional JSON file overriding all default assumptions.")
    args = parser.parse_args()
    folder = args.evidence.expanduser()
    try:
        assumptions = json.loads(args.assumptions.read_text(encoding="utf-8")) if args.assumptions else DEFAULTS
        if assumptions["currency"] != "AUD":
            raise ValueError("This educational model uses AUD")
        baseline, degraded = read_live(folder)
        fraud = fraud_model(assumptions)
        latency = latency_model(assumptions, baseline, degraded)
    except (OSError, KeyError, ValueError, TypeError, InvalidOperation) as exc:
        parser.exit(1, f"Risk model error: {exc}\nNo new results written.\n")

    csv_path = folder / "11-cyber-financial-risk.csv"
    with csv_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(fraud[0]))
        writer.writeheader()
        writer.writerows(fraud)
    json_path = folder / "11-risk-assumptions.json"
    json_path.write_text(json.dumps(assumptions, indent=2) + "\n", encoding="utf-8")
    latency_path = folder / "11-latency-cost-scenario.json"
    latency_path.write_text(json.dumps(latency, indent=2) + "\n", encoding="utf-8")
    lines = [
        "HARBOUR LEDGER | FINANCIAL CYBER RISK MODEL (AUD)",
        "Illustrative assumptions only; no observed fraud or actual business loss.",
        "Fraud loss = incident frequency x (response cost + payment at risk x probability of loss x unrecovered fraction).",
        "Post-control loss excludes control cost; net benefit deducts the assumed annual control cost.",
        "Frequency, recovery fraction and per-incident response costs are held constant across before/after comparisons.",
        "", f"{'Scenario':<8} {'Annual before':>14} {'Annual after':>14} {'Avoided loss':>14} {'Net benefit':>14}"]
    for r in fraud:
        amounts = [money(Decimal(r[key])) for key in ("expected_annual_loss_before_aud",
                   "expected_annual_loss_after_excl_control_aud", "expected_annual_avoided_loss_aud",
                   "expected_annual_net_benefit_aud")]
        lines.append(f"{r['scenario']:<8} " + " ".join(f"{v:>14}" for v in amounts))
    lines += ["", "Separate productivity illustration (do not add to fraud model without checking overlap):",
              f"Observed HTTP incremental latency: {latency['observed_incremental_http_ms']} ms",
              f"Assumed affected requests: {latency['assumed_total_requests_during_degraded_period']}",
              f"Illustrative productive hours lost: {latency['estimated_lost_productive_hours']}",
              f"Illustrative productivity cost: AUD {latency['illustrative_productivity_cost_aud']}",
              "", "The lab measured individual HTTP requests, not real staff waiting time.",
              "The financial inputs are unvalidated scenarios rather than estimated probability distributions.",
              "No guaranteed savings, real compromise, actual loss or return is claimed.",
              "Replace assumptions with verified business data before using the model in a decision."]
    report_path = folder / "11-financial-risk-report.txt"
    report_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    for path in (csv_path, json_path, latency_path, report_path):
        print(f"Created: {path}")

if __name__ == "__main__":
    main()

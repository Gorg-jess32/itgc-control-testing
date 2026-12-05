#!/usr/bin/env python3
"""Turn a Lynis report into PASS/FAIL results for two ITGC controls.

Usage: python3 lynis_to_passfail.py evidence/lynis-report.dat
"""
import csv
import datetime
import hashlib
import sys
from pathlib import Path

# Pass/fail thresholds. These match the rules in the Test Plan tab and
# were set BEFORE the scan was run.
MIN_HARDENING_INDEX = 60


def load_report(path):
    """Read lynis-report.dat (key=value lines) into a dict of lists."""
    data = {}
    for line in path.read_text(errors="replace").splitlines():
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        data.setdefault(key, []).append(value)
    return data


def describe(item):
    """Lynis items look like TEST-ID|text|details|... ; keep the useful part."""
    parts = item.split("|")
    detail = parts[2] if len(parts) > 2 and parts[2] not in ("", "-") else ""
    text = parts[1] if len(parts) > 1 else item
    return f"{parts[0]}: {detail or text}"


def main():
    if len(sys.argv) != 2:
        sys.exit("Usage: python3 lynis_to_passfail.py <path to lynis-report.dat>")
    report = Path(sys.argv[1])
    if not report.exists():
        sys.exit(f"Report not found: {report}")

    data = load_report(report)
    findings = data.get("suggestion[]", []) + data.get("warning[]", [])
    host = data.get("hostname", ["unknown"])[0]
    evidence_hash = hashlib.sha256(report.read_bytes()).hexdigest()
    tested_at = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    # AC-01: SSH is securely configured -> PASS if no SSH-related findings
    ssh = [describe(f) for f in findings if f.startswith("SSH-")]
    ac01 = "PASS" if not ssh else "FAIL"
    ac01_detail = "No SSH findings" if not ssh else f"{len(ssh)} SSH finding(s): " + "; ".join(ssh)

    # VM-01: hardening baseline -> PASS if hardening index >= threshold
    try:
        index = int(data.get("hardening_index", ["0"])[0])
    except ValueError:
        index = 0
    vm01 = "PASS" if index >= MIN_HARDENING_INDEX else "FAIL"
    vm01_detail = f"Hardening index {index} (threshold {MIN_HARDENING_INDEX})"

    results = [
        ["AC-01", "SSH remote login is securely configured",
         "PASS if Lynis reports 0 SSH findings", ac01, ac01_detail],
        ["VM-01", "Server meets minimum hardening baseline",
         f"PASS if hardening index >= {MIN_HARDENING_INDEX}", vm01, vm01_detail],
    ]

    out = report.parent / "automated_results.csv"
    with out.open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["control_id", "control", "pass_fail_rule", "result", "detail",
                         "host", "tested_at", "evidence_file", "evidence_sha256"])
        for row in results:
            writer.writerow(row + [host, tested_at, report.name, evidence_hash])

    for control_id, _, rule, result, detail in results:
        print(f"{control_id}  {result:4}  {rule}\n       {detail}")
    print(f"\nResults saved to {out}")
    print(f"Evidence SHA-256: {evidence_hash}")


if __name__ == "__main__":
    main()

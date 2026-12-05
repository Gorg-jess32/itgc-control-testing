# ITGC Control Testing with Automated Evidence

Testing 10 IT general controls on a Linux server the way an IT auditor would: a written test plan, raw evidence behind every result, two automated pass/fail tests, and a findings log with a documented risk exception.

## The job

Built for: **IT Compliance Specialist I, Jabil** (posted November 20, 2026)

## The requirement it proves

The role asks for someone who can:

- test the **design and operating effectiveness of IT controls**
- **define test logic and pass/fail criteria** so testing can be automated
- track **CIS benchmark and vulnerability compliance**

This project does all three on a real Ubuntu server I built and scanned myself.

## What I built

| Part | Where | What it is |
|---|---|---|
| Test workbook | `workbook/ITGC-Control-Testing.xlsx` | 10 IT general controls across access, change, backup, patching, logging and vulnerability management. Each has a repeatable test procedure, a sample method and a pass/fail rule written **before** testing. Includes a findings summary, the approved access list, and sample populations for change and backup testing. |
| 2 automated tests | `automation/lynis_to_passfail.py` | Python script that reads a Lynis scan report and returns PASS/FAIL for SSH configuration (AC-01) and a hardening baseline (VM-01). Records the host, time, and a SHA-256 hash of the evidence file so results can be traced and verified. |
| Raw evidence | `evidence/` | The full Lynis report, log and console output, the script's results, and saved command output for every manual test on the server. |
| Findings and exception | `workbook/` (Findings Log tab) and `findings/` | 4 failed controls logged with condition, criteria, cause, risk, recommendation, owner and target date. A formal risk-acceptance exception for the VM-01 failure. |

## Where the Ubuntu machine came from

I built the test server myself in my own AWS account, so every scan was run on a machine I owned and controlled.

| Item | Detail |
|---|---|
| Platform | Amazon Web Services (AWS) EC2 virtual machine |
| Region | US East (N. Virginia), us-east-1 |
| Operating system | Ubuntu Server 26.04 LTS, Canonical's official image from the AWS launch wizard |
| Size | Free-tier eligible micro instance, 8 GB storage, default settings (no hardening applied before testing) |
| Hostname | ip-172-31-28-107 (instance name `itgc-lab`) |
| Access | SSH with a key pair only (no passwords). The security group allowed SSH only from my own IP address and the AWS EC2 Instance Connect range for us-east-1. |
| Tools | Lynis 3.1.6 installed from Ubuntu's package repository; Python 3 (preinstalled) |
| Lifecycle | Launched, scanned and evidence collected on 2026-12-05, then terminated so no test system was left running |

Testing a fresh, default server was intentional: it shows what a new system looks like before anyone hardens it, which is when controls like AC-01, PM-01 and VM-01 matter most.

## Results: 6 passed, 4 failed

| Control | Area | What was tested | Result |
|---|---|---|---|
| AC-01 | Access | SSH remote login is securely configured | **FAIL** (automated) |
| AC-02 | Access | Admin (sudo) rights only go to approved people | PASS |
| AC-03 | Access | Only approved accounts can log in | PASS |
| CM-01 | Change | Changes are approved before they go live | **FAIL** |
| CM-02 | Change | Software changes on the server are logged | PASS |
| BK-01 | Backup | Daily backups complete successfully | PASS |
| BK-02 | Backup | Backup restores are tested at least once a year | PASS |
| PM-01 | Patching | Security patches are applied | **FAIL** |
| LG-01 | Logging | Login activity is recorded | PASS |
| VM-01 | Vulnerability | Server meets a minimum hardening baseline (CIS-style) | **FAIL** (automated) |

## Findings

| Finding | Control | Severity | Issue | Response |
|---|---|---|---|---|
| F-001 | AC-01 | Medium | 9 SSH settings left at Ubuntu defaults (e.g. MaxAuthTries 6, forwarding enabled) | Remediate |
| F-002 | CM-01 | High | Sampled change CHG-1007 was self-approved and deployed a day before approval | Remediate |
| F-003 | PM-01 | Medium | 38 security updates pending | Remediate |
| F-004 | VM-01 | Medium | Lynis hardening index 59, one point below the baseline of 60 | **Risk accepted** until 2027-02-15 ([exception memo](findings/F-004_exception.md)) |

**Why only one exception?** An exception should be rare and justified. AC-01, CM-01 and PM-01 can be fixed quickly, so they get remediation plans. VM-01 needs weeks of planned hardening work, and compensating controls (key-only SSH login, SSH limited to approved IPs, no production data) reduce the risk in the meantime, so management formally accepted it with an owner and a re-review date.

## How to run the automated tests

Only run this on a machine **you own**. On Ubuntu:

    sudo apt update && sudo apt install -y lynis
    sudo lynis audit system
    mkdir -p evidence
    sudo cp /var/log/lynis-report.dat evidence/
    sudo chown $USER evidence/lynis-report.dat
    python3 automation/lynis_to_passfail.py evidence/lynis-report.dat

Results print to the screen and save to `evidence/automated_results.csv`. The pass/fail thresholds are set at the top of the script and match the rules in the workbook.

## What I would do differently in production

- **Independent testing.** In this lab I was both the system administrator and the tester, which breaks segregation of duties, especially for AC-02 and AC-03, where I reviewed my own access. In production, an independent tester (internal audit or a second-line compliance analyst) would perform the testing, and a separate reviewer would sign off on the results.
- **Scheduled, continuous testing.** Run the scan and script on a schedule (for example weekly with AWS Systems Manager) instead of by hand, and alert when a result changes to FAIL.
- **Map to a full benchmark.** Use the official CIS Benchmark (or OpenSCAP) and map every check to a CIS control ID, instead of Lynis suggestions and a single hardening score.
- **Tamper-proof evidence.** Store evidence in write-once storage (for example S3 with Object Lock) in addition to recording SHA-256 hashes.
- **Real populations.** Pull change and backup samples from the actual ticketing and backup systems, not fictional logs, and size samples based on control frequency.

## What I learned


- Continuous, full-population testing is key. CHG-1007 was self-approved and deployed before approval, and I only caught it because it happened to land in my random sample of 5 out of 10 changes. If the sample had missed it, the control would have passed and the problem would have stayed hidden. Automating the check so it runs on every change, every time, removes that blind spot

- Troubleshooting my SSH connection taught me how a network access control works in practice. Partway through the project, a storm briefly knocked out my internet. The server kept running, but when my connection came back my internet provider had given my Mac a new public IP address. My file downloads started timing out because the AWS security group only allowed SSH from my old IP. Once I recognized that a timeout meant the firewall was blocking me, I updated the inbound rule to my new IP and reconnected. Locking access down to one IP is good security, but it has to be maintained when things change, which is why real access rules need regular review.
## Note

All change, backup and approval data is fictional. Scans were run only on an AWS server I owned, which has since been terminated.

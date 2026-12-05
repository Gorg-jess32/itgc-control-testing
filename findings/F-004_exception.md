# Exception: F-004, VM-01 Hardening baseline

**Date:** 2026-12-05
**Control:** VM-01 Server meets minimum hardening baseline
**Test result:** FAIL (Lynis hardening index [59], threshold 60. See evidence/automated_results.csv)

## What failed
The Lynis hardening index for itgc-lab was below the required baseline of 60. Main gaps flagged by Lynis:
- No audit logging. Lynis suggests enabling auditd.
- No brute-force protection. It suggests installing fail2ban.
- No file integrity monitoring. It suggests installing a file integrity tool.

## Why the risk is accepted for now
- SSH accepts key-based login only; password login is disabled.
- The security group allows SSH only from approved IP addresses.
- The server is a lab system with no production or customer data.

## Compensating controls
Key-only authentication and IP allowlisting reduce the chance that the hardening gaps are exploited while remediation is completed.

## Remediation plan
1. Apply the Lynis hardening suggestions listed above.
2. Rescan with Lynis.
3. Retest VM-01; close the finding when the hardening index is 60 or higher.
4. Add hardening steps to the standard server build so new servers meet the baseline.

**Target date:** 2027-02-15
**Risk owner:** IT Manager (fictional)
**Approved by:** IT Manager (fictional), 2026-12-05
**Re-review date:** 2027-02-15
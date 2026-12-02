# Testing and reproducibility

Use `python -B scripts/verify.py` from the project directory. On Windows,
`powershell -NoProfile -File scripts/verify.ps1` runs the same verifier. The
verifier checks catalog and navigation, executes the full unit suite, and
writes one timed bundled-test receipt per case in a fresh directory under
`bin/verification/`. Receipts record their own run durations and will differ.
Test input generation uses fixed seeds or bounded exhaustive enumeration.

To investigate a failure, run `python -B -m casebook test charge_pairs` for
the case in question. Comparison tests assert equality against the reference
implementation, while fixed expected outputs can reveal a shared assumption.
Add a minimized concrete fixture when a seeded comparison exposes a defect.

Hosted CI runs both Windows and Ubuntu, with read-only contents access. It
tests from clean checkouts, checks the Git-bound package, and uploads receipts
and source artifacts. Its Ubuntu security job checks the license files,
whitespace in reachable commits and secret scan results. A zero-finding scan
does not establish that every disclosure risk has been ruled out.

From a ZIP extraction, run the same Python verifier. The archive helper itself
requires the corresponding Git object database and a full commit ID. See
[release notes](releases/v0.1.0.md) for package verification.

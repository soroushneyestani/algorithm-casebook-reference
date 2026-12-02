# Verification guide

Use CPython 3.13 from the source directory. The casebook and its test suite
use the Python standard library. Git is needed to build an archive from an
exact revision. The hosted matrix uses CPython 3.13.17 on Ubuntu 24.04 and
Windows Server 2025.

## Reproduce the checks

```sh
python --version
python -B -m casebook list --by pattern
python -B -m casebook validate
python -B scripts/verify.py
```

The validation command checks the case inventory, required sections and local
Markdown links. The verifier then discovers and runs the named tests, including
seeded and exhaustive comparisons where applicable. It starts a fresh test
subprocess for each case and saves six timed receipts under
`bin/verification/`. See the [case index](CASEBOOK_INDEX.md),
[solution review](SOLUTION_REVIEW.md) and [testing guide](TESTING.md).

The [GitHub Actions workflow](../.github/workflows/ci.yml) runs the verifier
and checks the exact source archive in each operating system job. The history
job scans for secrets and checks the license documents and committed changes.
The workflow uploads source archives, checksums and machine-readable receipts.

## Check the source ZIP

Use the versioned source ZIP and `SHA256SUMS.txt` in the same directory. On
Ubuntu, run `sha256sum -c SHA256SUMS.txt`. On Windows PowerShell, run
`Get-FileHash -Algorithm SHA256 algorithm-casebook-v0.1.0-source.zip` and
compare its output against the checksum file. Extract the archive and run the
verifier to test the packaged source on your system.

For exact Git provenance, check out the relevant revision and obtain its full
commit ID with `git rev-parse HEAD`. From that checkout use
`python -B scripts/release_source.py build <commit-sha>` to build the ZIP and
`python -B scripts/release_source.py verify <commit-sha>` to verify it. The
verification compares the complete member inventory, file bytes, metadata and
SHA-256 against the reviewed Git tree. The archive comment identifies its
source revision.

## Interpret the evidence

- **Automated algorithm verification** records observed test results for the
  bundled implementations and evidence from reviewing their invariants and
  complexity. Finite tests complement the correctness arguments.
- **Automated timed execution** measures the test subprocess and its setup.
  The receipt records the start and end times, elapsed duration and observed
  test count. The elapsed time does not measure isolated algorithm speed or a
  person's time to derive a solution.
- **Independent human problem solving** requires a genuine attempt under
  declared conditions. There were no submitted independent human practice
  sessions for this release. The receipt assigns no human score, and the
  casebook's implementations were developed with AI assistance.

Refer to the version's release evidence attachments for run links and measured
outcomes. For your own sessions, use the [practice protocol](PRACTICE_PROTOCOL.md)
and [assessment rubric](ASSESSMENT_RUBRIC.md).

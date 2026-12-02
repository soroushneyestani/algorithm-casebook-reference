# 0001. Use a single runtime and distinguish evidence types

- Status: Accepted
- Decision date: 2026-11-30

The casebook combines standalone solutions, test suites, a catalog and a local
practice recorder. Java 21 is suitable for the algorithm implementations and
adds useful practice with fixed-width arithmetic. Python 3.13 supplies the
standard-library tools needed for tests, JSON, clocks and ZIPs, so choosing it for
all four components keeps verification and contributors' setup in one runtime.
Use `unittest` without third-party packages. Use signed input bounds where
important and state where Python's integer model matters. Verify on Windows and
Ubuntu. The included project code is intended for distribution under MIT.

Give each case a plain function contract, an independent baseline, an optimized
implementation, an original write-up and a dedicated test module. The catalog
links them by stable identifiers so a reader can move from a problem contract
to the derivation, implementation and tests for that case.

Keep the timed automated demonstration separate from participant-declared
practice. Record actual automated test results and measured elapsed time.
Attach qualitative manual review to concrete case evidence. Independent
problem solving, timed interview performance and a participant score require
actual human evidence. An automation receipt leaves those dimensions
unassessed.

[LeetCode's study plans](https://leetcode.com/studyplan/) provided a reference
for organizing by pattern. The local casebook provides its own cases,
reference implementations and evidence tools. It has no online judge,
account, solution import, platform API or external service dependency.

# Architecture

Each case is a pure-function exercise with an input validation boundary. The
baseline and optimized functions share a contract and can be called without a
CLI. The baseline uses simpler state or a wider search, providing an
independent comparison of algorithm logic. A shared validation helper within
a case can catch a contract bug in both paths, so tests also include direct
expected results and malformed inputs.

The JSON catalog contains stable IDs, titles, patterns and difficulty. Each ID
maps to a Markdown case, solution module and test module. The validator reads
metadata and source syntax without executing case code. It checks case
structure, local links in the repository's inline Markdown convention, source
entry points and worksheets. The dedicated unit suites exercise function
semantics. The validator does not prove correctness or detect plagiarism.

The CLI lists cases and runs bundled tests. The practice commands use the same
catalog to select a case. The automated path measures a bundled test run
and records observed results. The participant path records declared rules,
timing and submitted notes. It does not execute learner source or audit the
participant's tools. See the [runtime and evidence decision](adr/0001-single-runtime-and-evidence.md)
and [practice protocol](PRACTICE_PROTOCOL.md).

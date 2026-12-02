# Algorithm Casebook

Six original problems with executable reference and optimized solutions. Follow
each case from the input contract through the algorithm choice, correctness,
complexity and tests. Use the same cases for timed practice or a technical
defense.

## Run the casebook

Use CPython 3.13 from the source directory. No package installation is required.

```sh
python -B -m casebook list --by pattern
python -B -m casebook list --by difficulty
python -B -m casebook test charge_pairs
python -B -m casebook test
python -B -m casebook validate
```

Start with [Calibration pair counting](cases/charge_pairs.md). It contrasts
checking all index pairs with counting blocks of eligible pairs using two pointers.
The [case index](docs/CASEBOOK_INDEX.md) groups all cases by pattern and
difficulty. The [documentation guide](docs/README.md) links to the practice,
architecture, tests and Persian learning materials.

## Practice and assessment

```sh
python -B -m casebook practice demo charge_pairs --out bin/practice/charge_pairs.json
python -B -m casebook practice worksheet charge_pairs --out bin/practice/worksheet.json
```

The demo runs bundled tests and records elapsed time and correctness evidence.
Follow the [practice protocol](docs/PRACTICE_PROTOCOL.md) to record a session
and apply the [assessment rubric](docs/ASSESSMENT_RUBRIC.md). Keep your notes,
test output and attempted code in an approved local location.

This repository contains instructional cases, with bounded synthetic tests and
documented contracts. It offers no hosted judge, proctoring or determination of
independent human performance. Timing receipts measure a local test execution
and include interpreter and subprocess overhead. They provide no benchmark
comparison between implementations.

[MIT license](LICENSE) · [Third-party notices](THIRD_PARTY_NOTICES.md) ·
[Changelog](CHANGELOG.md)

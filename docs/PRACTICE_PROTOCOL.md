# Timed practice protocol

## Participant-declared practice

Choose a case from the [casebook index](CASEBOOK_INDEX.md) and read its problem section. Set a time budget and decide which tools and sources are allowed before starting. Use a role or pseudonym for the participant. Keep personal notes and attempted source in a local location such as the ignored `bin/practice/` directory.

```text
python -B -m casebook practice worksheet charge_pairs --out bin/practice/charge-notes.json
python -B -m casebook practice record charge_pairs --notes bin/practice/charge-notes.json --out bin/practice/charge-session.json --minutes 25 --role learner --tool editor --tool Python
```

Press Enter when ready to start. Work in a separate editor or terminal and edit the UTF-8 worksheet while the timer runs. Record the attempted solution or a local reference to it, fixture results, completion status, mistakes, a complexity explanation, and review notes. Use an explicit observation such as `No tests attempted` if evidence is missing. Declare `ai_used` as `true` or `false`. Set `completion_status` to `completed`, `partial`, or `abandoned`. Leave the score `null` for each unassessed dimension. Save the finished worksheet, then press Enter in the timer terminal to finish.

`--tool` is repeatable. `--allow-ai`, `--allow-documentation`, and `--allow-internet` declare permission for this session. They are off by default. Declare actual AI use even when it exceeded the agreed policy. A record with AI use and no AI permission carries `declared_ai_policy_violation: true`.

The saved record contains UTC start and end timestamps and elapsed wall-clock time from the monotonic performance counter. An overrun is marked and preserved. The timer marks the observed interval and relies on the participant to stop at the agreed deadline. It does not sandbox tools, observe activity in other programs, or execute or grade an attempted submission. Notes and scores are participant-reported. A declaration and timer alone do not authenticate independent work. The CLI validates the notes before writing a receipt and refuses to replace an existing receipt.

Keep disclosures specific to the session. A learner might practice independently, request AI assistance, or use reference material after getting stuck. Record the starting policy and what happened. When the evidence can be shared, retain the attempt and test transcript with the record. Independent human ability remains unassessed until authentic participant evidence is available and reviewed.

## Automated demonstration

```text
python -B -m casebook practice demo charge_pairs --out bin/practice/charge-demo.json
python -B -m casebook practice demo signal_hops --out bin/practice/signal-demo.json
python -B -m casebook practice demo battery_route --out bin/practice/battery-demo.json
```

`demo` runs only the bundled `unittest` module selected from the case catalog, with a 60-second subprocess timeout. It records startup-to-completion elapsed time, the command, exit code, observed test count and output. A zero-test result, unsuccessful suite or timeout returns a failing exit status after saving the available evidence. The timing includes process startup and all selected tests. It measures neither algorithm speed in isolation nor time spent devising a solution.

The receipt identifies its participant role as the bundled test runner. It treats successful tests as evidence for the implementation on the exercised inputs. The other rubric dimensions are unassessed in the receipt. The source and explanations were developed with AI assistance, even though the scheduled subprocess itself uses the bundled test code. Use the [assessment rubric](ASSESSMENT_RUBRIC.md) and [engineering defense worksheet](ENGINEERING_DEFENSE.md) for a separate, evidence-based review.

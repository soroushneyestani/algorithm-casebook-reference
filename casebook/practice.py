"""Capture timed practice declarations and reproducible bundled test evidence."""

import argparse
import json
import re
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path
from time import perf_counter_ns

from .catalog import load_catalog

ROOT = Path(__file__).resolve().parents[1]
DEMO_SECONDS = 60
DIMENSIONS = (
    "problem_comprehension",
    "correctness",
    "algorithm_selection",
    "complexity_analysis",
    "edge_case_handling",
    "communication_quality",
    "time_management",
)
NOTE_FIELDS = (
    "attempted_solution",
    "test_results",
    "observed_mistakes",
    "complexity_explanation",
    "review_notes",
)


def _case(case_id):
    case = load_catalog().get(case_id)
    if case is None:
        raise ValueError(f"unknown case: {case_id}")
    return case


def _write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8", newline="\n") as output:
        json.dump(data, output, ensure_ascii=False, indent=2)
        output.write("\n")
    print(path)


def worksheet(case):
    return {
        "schema_version": 1,
        "case_id": case.case_id,
        "ai_used": None,
        "completion_status": "",
        **dict.fromkeys(NOTE_FIELDS, ""),
        "assessment": {dimension: {"score": None, "evidence": ""} for dimension in DIMENSIONS},
    }


def _read_notes(path, case):
    notes = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(notes, dict) or type(notes.get("schema_version")) is not int:
        raise ValueError("practice notes must use worksheet schema version 1")
    if notes["schema_version"] != 1 or notes.get("case_id") != case.case_id:
        raise ValueError("practice notes must use worksheet schema version 1 for the selected case")
    if type(notes.get("ai_used")) is not bool:
        raise ValueError("declare whether AI was used with true or false in ai_used")
    if notes.get("completion_status") not in ("completed", "partial", "abandoned"):
        raise ValueError("completion_status must be completed, partial, or abandoned")
    for field in NOTE_FIELDS:
        if not isinstance(notes.get(field), str) or not notes[field].strip():
            raise ValueError(f"record an observation or indicate no evidence in {field}")
    return notes


def _participant_assessment(notes):
    entries = notes.get("assessment")
    if not isinstance(entries, dict) or entries.keys() != set(DIMENSIONS):
        raise ValueError("assessment must contain all seven worksheet dimensions")
    dimensions = {}
    assessed_scores = []
    for dimension, entry in entries.items():
        if not isinstance(entry, dict) or "score" not in entry or not isinstance(entry.get("evidence"), str):
            raise ValueError(f"invalid assessment entry for {dimension}")
        score = entry["score"]
        if score is not None:
            if type(score) is not int or not 0 <= score <= 2 or not entry["evidence"].strip():
                raise ValueError(f"{dimension} requires an integer score from 0 to 2 with evidence")
            assessed_scores.append(score)
        dimensions[dimension] = {
            "status": "unassessed" if score is None else "participant-reported",
            "score": score,
            "evidence": entry["evidence"],
        }
    return {
        "mode": "participant-reported-rubric",
        "dimensions": dimensions,
        "total_score": sum(assessed_scores) if len(assessed_scores) == len(DIMENSIONS) else None,
    }


def _clock_start():
    return datetime.now(UTC).isoformat(), perf_counter_ns()


def _session(case, start, allowed_seconds):
    start_utc, start_ns = start
    seconds = (perf_counter_ns() - start_ns) / 1_000_000_000
    return {
        "schema_version": 1,
        "case_id": case.case_id,
        "title": case.title,
        "difficulty": case.difficulty,
        "pattern": case.pattern,
        "start_utc": start_utc,
        "end_utc": datetime.now(UTC).isoformat(),
        "duration_seconds": seconds,
        "allowed_duration_seconds": allowed_seconds,
        "time_limit_exceeded": seconds > allowed_seconds,
    }


def _worksheet_command(args):
    _write_json(args.out, worksheet(_case(args.case_id)))


def _record_command(args):
    case = _case(args.case_id)
    if not args.notes.is_file():
        raise ValueError("create a worksheet before starting the timer")
    if args.out.exists() or args.out.is_symlink():
        raise FileExistsError(f"record already exists: {args.out}")
    if not args.role.strip() or any(not tool.strip() for tool in args.tool):
        raise ValueError("participant role and allowed tool names must be nonempty")
    allowed_seconds = args.minutes * 60
    try:
        input(f"Practice {case.title} with a {args.minutes}-minute budget. Press Enter to start. ")
        start = _clock_start()
        input("Timer running. Work and save your notes, then press Enter to finish. ")
    except EOFError as error:
        raise ValueError("no complete timer interval was recorded") from error
    record = _session(case, start, allowed_seconds)
    notes = _read_notes(args.notes, case)
    record.update({
        "kind": "participant-declared-practice",
        "participant_role": args.role.strip(),
        "allowed_tools": args.tool,
        "ai_allowed": args.allow_ai,
        "ai_used": notes["ai_used"],
        "documentation_allowed": args.allow_documentation,
        "internet_allowed": args.allow_internet,
        "declared_ai_policy_violation": notes["ai_used"] and not args.allow_ai,
        "attempted_solution": notes["attempted_solution"],
        "test_results": {"status": "participant-reported", "summary": notes["test_results"]},
        "completion_status": notes["completion_status"],
        "observed_mistakes": notes["observed_mistakes"],
        "complexity_explanation": notes["complexity_explanation"],
        "review_notes": notes["review_notes"],
        "assessment": _participant_assessment(notes),
    })
    _write_json(args.out, record)


def _demo_command(args):
    case = _case(args.case_id)
    if args.out.exists() or args.out.is_symlink():
        raise FileExistsError(f"record already exists: {args.out}")
    command = ["-X", "utf8", "-B", "-m", "unittest", f"tests.test_{case.case_id}"]
    start = _clock_start()
    try:
        run = subprocess.run(
            [sys.executable, *command], cwd=ROOT, stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8", errors="replace",
            timeout=DEMO_SECONDS, check=False,
        )
        output = run.stdout
        exit_code = run.returncode
    except subprocess.TimeoutExpired as error:
        output = (error.stdout or b"").decode("utf-8", errors="replace")
        exit_code = None
    record = _session(case, start, DEMO_SECONDS)
    count = re.search(r"^Ran (\d+) tests? in ", output, re.MULTILINE)
    tests_run = int(count[1]) if count else None
    passed = exit_code == 0 and bool(tests_run)
    status = "passed" if passed else "failed" if exit_code is not None else "timed-out"
    dimensions = {dimension: {"status": "unassessed", "score": None} for dimension in DIMENSIONS}
    if passed or exit_code not in (0, None):
        dimensions["correctness"]["status"] = (
            "verified-by-bundled-tests" if passed else "bundled-tests-unsuccessful"
        )
    record.update({
        "kind": "automated-demonstration",
        "participant_role": "bundled test runner",
        "allowed_tools": ["Python", "unittest", "bundled solution and test files"],
        "ai_allowed": False,
        "ai_used": False,
        "documentation_allowed": False,
        "internet_allowed": False,
        "attempted_solution": f"Bundled reference and optimized functions in casebook/solutions/{case.case_id}.py",
        "test_results": {
            "status": status, "exit_code": exit_code, "tests_run": tests_run,
            "command": ["python", *command], "output": output,
        },
        "completion_status": "completed" if passed else "incomplete",
        "observed_mistakes": "No bundled test failures observed." if passed else "Inspect the test output.",
        "complexity_explanation": f"See cases/{case.case_id}.md for derivation. Unassessed by the runner.",
        "review_notes": "Execution time covers the test subprocess. The bundled solutions were developed with AI assistance.",
        "assessment": {
            "mode": "automated-implementation-evidence",
            "dimensions": dimensions,
            "total_score": None,
        },
    })
    _write_json(args.out, record)
    return 0 if passed else 1


def _minutes(value):
    minutes = int(value)
    if not 1 <= minutes <= 240:
        raise argparse.ArgumentTypeError("minutes must be between 1 and 240")
    return minutes


def register(subparsers):
    practice = subparsers.add_parser("practice", help="create worksheets and timed practice records")
    commands = practice.add_subparsers(dest="practice_command", required=True)
    for name, description, handler in (
        ("worksheet", "generate a blank per-case notes template", _worksheet_command),
        ("record", "time a participant-declared practice session", _record_command),
        ("demo", "time and assess the bundled tests", _demo_command),
    ):
        command = commands.add_parser(name, help=description)
        command.add_argument("case_id")
        command.add_argument("--out", type=Path, required=True, help="write a new UTF-8 JSON file")
        command.set_defaults(func=handler)
        if name == "record":
            command.add_argument("--notes", type=Path, required=True, help="editable worksheet file")
            command.add_argument("--minutes", type=_minutes, required=True)
            command.add_argument("--role", default="learner", help="role or pseudonym")
            command.add_argument("--tool", action="append", default=[], help="allowed tool, repeatable")
            command.add_argument("--allow-ai", action="store_true")
            command.add_argument("--allow-documentation", action="store_true")
            command.add_argument("--allow-internet", action="store_true")

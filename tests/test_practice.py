import argparse
import json
import subprocess
import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from casebook import practice


class PracticeTest(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.folder = Path(scratch.name)
        self.case = SimpleNamespace(
            case_id="charge_pairs", title="Calibration pair counting",
            pattern="Two pointers", difficulty="Intermediate",
        )
        catalog = patch.object(practice, "load_catalog", return_value={self.case.case_id: self.case})
        catalog.start()
        self.addCleanup(catalog.stop)
        self.parser = argparse.ArgumentParser()
        practice.register(self.parser.add_subparsers(required=True))

    def run_command(self, command, *args, case_id="charge_pairs"):
        parsed = self.parser.parse_args(["practice", command, case_id, *map(str, args)])
        with patch("builtins.print"):
            return parsed.func(parsed)

    def read(self, name):
        return json.loads((self.folder / name).read_text(encoding="utf-8"))

    def write_notes(self, **overrides):
        data = practice.worksheet(self.case)
        data.update({
            "ai_used": True,
            "completion_status": "partial",
            "attempted_solution": "Count each pair in order. تجربه",
            "test_results": "Checked a three-reading fixture by hand.",
            "observed_mistakes": "Equal offsets with distinct indices count separately.",
            "complexity_explanation": "The first approach needs two nested scans.",
            "review_notes": "Explain inclusivity on both bounds.",
            **overrides,
        })
        notes = self.folder / "notes.json"
        notes.write_text(json.dumps(data), encoding="utf-8")
        return notes

    def demo(self):
        return self.run_command("demo", "--out", self.folder / "demo.json")

    def record(self, notes, *args):
        return self.run_command(
            "record", "--notes", notes, "--out", self.folder / "record.json", "--minutes", 15, *args,
        )

    def test_blank_worksheet_has_separate_unassessed_dimensions(self):
        output = self.folder / "nested" / "worksheet.json"
        self.run_command("worksheet", "--out", output)
        data = json.loads(output.read_text(encoding="utf-8"))
        self.assertEqual(self.case.case_id, data["case_id"])
        self.assertIsNone(data["ai_used"])
        self.assertEqual(set(practice.DIMENSIONS), data["assessment"].keys())
        self.assertTrue(all(entry["score"] is None for entry in data["assessment"].values()))

    def test_existing_file_is_preserved(self):
        output = self.folder / "earlier.json"
        output.write_bytes(b"existing bytes")
        with self.assertRaises(FileExistsError):
            self.run_command("worksheet", "--out", output)
        self.assertEqual(b"existing bytes", output.read_bytes())

    def test_unknown_case_cannot_run_a_subprocess(self):
        with patch.object(practice.subprocess, "run") as runner:
            with self.assertRaisesRegex(ValueError, "unknown case"):
                self.run_command("demo", "--out", self.folder / "bad.json", case_id="missing")
            runner.assert_not_called()

    def test_successful_demo_reports_automated_evidence_without_human_score(self):
        output = ".\n----------------------------------------------------------------------\nRan 1 test in 0.001s\n\nOK\n"
        with patch.object(practice.subprocess, "run", return_value=SimpleNamespace(stdout=output, returncode=0)) as runner:
            self.assertEqual(0, self.demo())
        data = self.read("demo.json")
        self.assertEqual("tests.test_charge_pairs", runner.call_args.args[0][-1])
        self.assertEqual(practice.ROOT, runner.call_args.kwargs["cwd"])
        self.assertEqual("automated-demonstration", data["kind"])
        self.assertEqual(0, data["test_results"]["exit_code"])
        self.assertEqual(1, data["test_results"]["tests_run"])
        self.assertEqual("passed", data["test_results"]["status"])
        self.assertEqual("verified-by-bundled-tests", data["assessment"]["dimensions"]["correctness"]["status"])
        self.assertEqual("unassessed", data["assessment"]["dimensions"]["complexity_analysis"]["status"])
        self.assertIsNone(data["assessment"]["total_score"])
        self.assertEqual(data["test_results"]["command"][0], "python")
        self.assertGreaterEqual(data["duration_seconds"], 0)
        self.assertEqual(datetime.fromisoformat(data["start_utc"]).utcoffset().total_seconds(), 0)

    def test_demo_cannot_pass_without_a_test(self):
        with patch.object(practice.subprocess, "run", return_value=SimpleNamespace(stdout="Ran 0 tests in 0s\nOK", returncode=0)):
            self.assertEqual(1, self.demo())
        data = self.read("demo.json")
        self.assertEqual("incomplete", data["completion_status"])
        self.assertEqual(0, data["test_results"]["tests_run"])

    def test_demo_preserves_failure_output(self):
        with patch.object(practice.subprocess, "run", return_value=SimpleNamespace(stdout="Ran 5 tests in 0s\nFAILED", returncode=1)):
            self.assertEqual(1, self.demo())
        data = self.read("demo.json")
        self.assertEqual("failed", data["test_results"]["status"])
        self.assertIn("FAILED", data["test_results"]["output"])

    def test_demo_timeout_retains_partial_output(self):
        error = subprocess.TimeoutExpired("bundled suite", 60, output=b"partial output")
        with patch.object(practice.subprocess, "run", side_effect=error):
            self.assertEqual(1, self.demo())
        data = self.read("demo.json")
        self.assertEqual("timed-out", data["test_results"]["status"])
        self.assertEqual("partial output", data["test_results"]["output"])
        self.assertIsNone(data["test_results"]["exit_code"])

    def test_timing_and_help_declarations_remain_participant_reported(self):
        rubric = practice.worksheet(self.case)["assessment"]
        rubric["correctness"] = {"score": 1, "evidence": "One synthetic fixture checked by hand."}
        notes = self.write_notes(assessment=rubric)
        with patch("builtins.input", side_effect=["", ""]), patch.object(
            practice, "perf_counter_ns", side_effect=[4_000_000_000, 905_000_000_000],
        ), patch.object(practice.subprocess, "run") as runner:
            self.record(notes, "--role", "student", "--tool", "editor", "--allow-documentation")
            runner.assert_not_called()
        data = self.read("record.json")
        self.assertEqual("participant-declared-practice", data["kind"])
        self.assertEqual(901, data["duration_seconds"])
        self.assertTrue(data["time_limit_exceeded"])
        self.assertEqual("student", data["participant_role"])
        self.assertEqual(["editor"], data["allowed_tools"])
        self.assertTrue(data["documentation_allowed"])
        self.assertTrue(data["declared_ai_policy_violation"])
        self.assertEqual("participant-reported", data["test_results"]["status"])
        self.assertEqual("participant-reported", data["assessment"]["dimensions"]["correctness"]["status"])
        self.assertIsNone(data["assessment"]["total_score"])
        self.assertIn("تجربه", data["attempted_solution"])

    def test_complete_rubric_is_summed_only_from_explicit_evidence(self):
        rubric = {dimension: {"score": 2, "evidence": "Test-only synthetic evidence."} for dimension in practice.DIMENSIONS}
        data = practice._participant_assessment({"assessment": rubric})
        self.assertEqual(14, data["total_score"])

    def test_invalid_assessment_rejects_scores_without_evidence_and_booleans(self):
        entries = practice.worksheet(self.case)["assessment"]
        for score, evidence in [(2, ""), (True, "claimed"), (3, "claimed")]:
            with self.subTest(score=score, evidence=evidence):
                entries["correctness"] = {"score": score, "evidence": evidence}
                with self.assertRaisesRegex(ValueError, "requires an integer score"):
                    practice._participant_assessment({"assessment": entries})

    def test_record_rejects_other_case_or_missing_ai_declaration(self):
        for changes in ({"case_id": "signal_hops"}, {"ai_used": None}):
            with self.subTest(changes=changes), patch("builtins.input", side_effect=["", ""]):
                with self.assertRaises(ValueError):
                    self.record(self.write_notes(**changes))
        self.assertFalse((self.folder / "record.json").exists())

    def test_incomplete_timer_emits_no_record(self):
        with patch("builtins.input", side_effect=["", EOFError]):
            with self.assertRaisesRegex(ValueError, "no complete timer interval"):
                self.record(self.write_notes())
        self.assertFalse((self.folder / "record.json").exists())

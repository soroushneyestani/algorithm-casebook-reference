"""Verify the documented project entry points and collect actual timed receipts."""

import json
from pathlib import Path
import platform
import subprocess
import sys
from tempfile import mkdtemp


ROOT = Path(__file__).resolve().parents[1]


def run(*args):
    subprocess.run([sys.executable, "-B", *args], cwd=ROOT, check=True)


def main():
    if sys.version_info[:2] != (3, 13):
        sys.exit("Verification requires Python 3.13.")
    print(f"{platform.python_implementation()} {platform.python_version()} on "
          f"{platform.system()} {platform.machine()}", flush=True)
    run("-m", "casebook", "validate")
    run("-m", "casebook", "test")
    destination = ROOT / "bin/verification"
    destination.mkdir(parents=True, exist_ok=True)
    output = Path(mkdtemp(prefix="run-", dir=destination))
    cases = json.loads((ROOT / "catalog.json").read_text(encoding="utf-8"))
    for case in cases:
        case_id = case["case_id"]
        receipt = output / f"{case_id}.json"
        run("-m", "casebook", "practice", "demo", case_id, "--out",
            str(receipt.relative_to(ROOT)))
        data = json.loads(receipt.read_text(encoding="utf-8"))
        if (data["case_id"] != case_id or data["kind"] != "automated-demonstration"
                or data["test_results"]["status"] != "passed"
                or data["test_results"]["tests_run"] <= 0
                or data["assessment"]["total_score"] is not None):
            raise ValueError(f"Invalid automated practice receipt: {case_id}")
        print(f"Practice receipt {case_id}: {data['test_results']['tests_run']} tests, "
              f"{data['duration_seconds']:.6f} seconds", flush=True)
    print(f"Saved {len(cases)} automated practice receipts in {output.relative_to(ROOT)}.")


if __name__ == "__main__":
    main()

"""Browse, validate and test Algorithm Casebook."""

import argparse
import sys
import unittest

from . import practice
from .catalog import load_catalog, validate


def list_cases(args):
    cases = sorted(load_catalog().values(),
                   key=lambda case: (getattr(case, args.by), case.case_id))
    for case in cases:
        print(f"{case.case_id}\t{case.pattern}\t{case.difficulty}\t{case.title}")


def run_tests(args):
    loader = unittest.TestLoader()
    if args.case_id is None:
        suite = loader.discover("tests")
    else:
        if args.case_id not in load_catalog():
            raise ValueError(f"Unknown case: {args.case_id}")
        suite = loader.loadTestsFromName(f"tests.test_{args.case_id}")
    if not suite.countTestCases():
        raise ValueError("No tests discovered. Run this command from the casebook root.")
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    return 0 if result.wasSuccessful() else 1


def check_catalog(_args):
    cases, links = validate()
    print(f"Validated {cases} cases and {links} local documentation links.")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    listing = commands.add_parser("list", help="list case IDs and patterns")
    listing.add_argument("--by", choices=("pattern", "difficulty", "case_id"),
                         default="pattern")
    listing.set_defaults(func=list_cases)
    testing = commands.add_parser("test", help="run all tests or one case suite")
    testing.add_argument("case_id", nargs="?")
    testing.set_defaults(func=run_tests)
    commands.add_parser("validate", help="validate catalog and local links").set_defaults(
        func=check_catalog)
    practice.register(commands)
    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except (OSError, ValueError) as error:
        print(f"casebook: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())

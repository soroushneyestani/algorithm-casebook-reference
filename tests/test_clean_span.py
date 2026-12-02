import itertools
import random
import unittest

from casebook.solutions.clean_span import baseline, optimized


class CleanSpanTests(unittest.TestCase):
    def check_both(self, flagged, allowance, expected):
        self.assertEqual(baseline(flagged, allowance), expected)
        self.assertEqual(optimized(flagged, allowance), expected)

    def test_empty_and_single_readings(self):
        self.check_both([], 3, (0, 0))
        self.check_both((False,), 0, (0, 1))
        self.check_both((True,), 0, (0, 0))
        self.check_both((True,), 1, (0, 1))

    def test_original_fixture_and_end_exclusive(self):
        readings = [True, False, False, True, False, False, True, False]
        self.check_both(readings, 1, (1, 6))

    def test_earliest_start_wins_equal_length_ties(self):
        self.check_both((False, False, True, False, False), 0, (0, 2))
        self.check_both((True, False, False, True, False, False), 0, (1, 3))

    def test_zero_allowance_and_run_of_flags(self):
        self.check_both((True,) * 8, 0, (0, 0))
        self.check_both((True,) * 8, 3, (0, 3))

    def test_all_clean_and_allowance_larger_than_length(self):
        self.check_both((False, False, False), 0, (0, 3))
        self.check_both((True, False, True), 100_000, (0, 3))

    def test_maximum_input_and_no_mutation(self):
        flagged = [False, True] * 50_000
        self.assertEqual(optimized(flagged, 3), (0, 7))
        self.assertEqual(flagged, [False, True] * 50_000)
        small = [False, True, False]
        self.check_both(small, 0, (0, 1))
        self.assertEqual(small, [False, True, False])

    def test_invalid_types(self):
        for solve in (baseline, optimized):
            for arguments in [("true", 1), ([0], 1), ([None], 1), ([False], True)]:
                with self.subTest(solver=solve.__name__, arguments=arguments):
                    with self.assertRaises(TypeError):
                        solve(*arguments)

    def test_invalid_values_and_input_size(self):
        for solve in (baseline, optimized):
            with self.assertRaises(ValueError):
                solve((), -1)
            with self.assertRaises(ValueError):
                solve((), 100_001)
            with self.assertRaises(ValueError):
                solve([False] * 100_001, 3)

    def test_fixed_seed_differential(self):
        rng = random.Random(227063)
        for _ in range(240):
            flagged = [bool(rng.getrandbits(1)) for _ in range(rng.randrange(40))]
            allowance = rng.randint(0, len(flagged) + 2)
            with self.subTest(flagged=flagged, allowance=allowance):
                self.assertEqual(optimized(flagged, allowance), baseline(flagged, allowance))

    def test_exhaustive_small_capture_windows(self):
        for length in range(8):
            for flagged in itertools.product((False, True), repeat=length):
                for allowance in range(length + 2):
                    with self.subTest(flagged=flagged, allowance=allowance):
                        expected = baseline(flagged, allowance)
                        self.assertEqual(optimized(flagged, allowance), expected)

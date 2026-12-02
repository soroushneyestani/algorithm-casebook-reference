import itertools
import random
import unittest

from casebook.solutions.charge_pairs import baseline, optimized


class ChargePairsTests(unittest.TestCase):
    def check_both(self, offsets, low, high, expected):
        self.assertEqual(baseline(offsets, low, high), expected)
        self.assertEqual(optimized(offsets, low, high), expected)

    def test_empty_and_single_reading_have_no_pairs(self):
        self.check_both([], -8, 8, 0)
        self.check_both((-3,), -8, 8, 0)

    def test_both_interval_endpoints_are_inclusive(self):
        self.check_both([-8, -3, -3, 4, 9], 1, 6, 5)

    def test_single_point_interval_counts_distinct_indices(self):
        self.check_both((0, 0, 0, 0), 0, 0, 6)
        self.check_both((0, 0, 0, 0), 1, 1, 0)

    def test_signed_extremes_and_wide_bounds(self):
        smallest = -(1 << 31)
        largest = (1 << 31) - 1
        offsets = (smallest, smallest, largest, largest)
        self.check_both(offsets, smallest * 2, smallest * 2, 1)
        self.check_both(offsets, -1, -1, 4)
        self.check_both(offsets, largest * 2, largest * 2, 1)
        self.check_both(offsets, -(1 << 63), (1 << 63) - 1, 6)
        self.check_both(offsets, -(1 << 63), -(1 << 63), 0)

    def test_maximum_input_yields_count_wider_than_signed_32_bits(self):
        count = 100_000
        self.assertEqual(optimized([0] * count, 0, 0), 4_999_950_000)

    def test_invalid_types(self):
        examples = [(range(2), 0, 1), ([True], 0, 1), ([1.5], 0, 1), ([], False, 1)]
        for solve in (baseline, optimized):
            for arguments in examples:
                with self.subTest(solver=solve.__name__, arguments=arguments):
                    with self.assertRaises(TypeError):
                        solve(*arguments)

    def test_invalid_values_and_ordering(self):
        examples = [([2, 1], 0, 3), ([-(1 << 31) - 1], 0, 0), ([(1 << 31)], 0, 0)]
        examples += [([], 2, 1), ([], -(1 << 63) - 1, 1), ([], 0, 1 << 63)]
        for solve in (baseline, optimized):
            for arguments in examples:
                with self.subTest(solver=solve.__name__, arguments=arguments):
                    with self.assertRaises(ValueError):
                        solve(*arguments)
            with self.assertRaises(ValueError):
                solve([0] * 100_001, 0, 0)

    def test_list_is_unchanged(self):
        offsets = [-5, -2, 1, 3, 8]
        original = offsets.copy()
        self.check_both(offsets, 3, 3, 1)
        self.assertEqual(offsets, original)

    def test_fixed_seed_differential(self):
        rng = random.Random(920541)
        for _ in range(300):
            offsets = sorted(rng.randint(-25, 25) for _ in range(rng.randrange(24)))
            low, high = sorted((rng.randint(-55, 55), rng.randint(-55, 55)))
            with self.subTest(offsets=offsets, low=low, high=high):
                self.assertEqual(optimized(offsets, low, high), baseline(offsets, low, high))

    def test_exhaustive_small_sorted_arrays(self):
        bounds = tuple(itertools.combinations_with_replacement(range(-5, 6), 2))
        for length in range(6):
            for offsets in itertools.combinations_with_replacement((-2, 0, 2), length):
                for low, high in bounds:
                    with self.subTest(offsets=offsets, low=low, high=high):
                        expected = baseline(offsets, low, high)
                        self.assertEqual(optimized(offsets, low, high), expected)

import itertools
import random
import unittest

from casebook.solutions.batch_capacity import baseline, optimized


class BatchCapacityTests(unittest.TestCase):
    def check_both(self, sizes, max_batches, expected):
        self.assertEqual(baseline(sizes, max_batches), expected)
        self.assertEqual(optimized(sizes, max_batches), expected)

    def test_empty_and_single_items(self):
        self.check_both([], 4, 0)
        self.check_both((9,), 1, 9)
        self.check_both((9,), 100_000, 9)

    def test_original_fixture_requires_contiguous_batches(self):
        self.check_both((8, 3, 6, 2, 9), 3, 11)

    def test_extreme_batch_counts(self):
        self.check_both((9, 8, 3, 2), 1, 22)
        self.check_both((9, 8, 3, 2), 4, 9)
        self.check_both((9, 8, 3, 2), 7, 9)

    def test_order_and_repeated_values(self):
        self.check_both((9, 8, 2, 1), 2, 11)
        self.check_both((1, 2, 8, 9), 2, 11)
        self.check_both((4, 4, 4, 4, 4), 2, 12)

    def test_large_loads_and_a_maximum_input(self):
        largest = (1 << 31) - 1
        self.check_both((largest, largest, largest), 2, largest * 2)
        self.assertEqual(optimized([1] * 100_000, 3), 33_334)

    def test_list_is_unchanged(self):
        sizes = [6, 2, 7, 3, 5]
        original = sizes.copy()
        self.check_both(sizes, 3, 8)
        self.assertEqual(sizes, original)

    def test_invalid_types(self):
        for solve in (baseline, optimized):
            for arguments in [(range(1, 3), 1), ([True], 1), ([1.5], 1), ([], False)]:
                with self.subTest(solver=solve.__name__, arguments=arguments):
                    with self.assertRaises(TypeError):
                        solve(*arguments)

    def test_invalid_values_and_input_size(self):
        for solve in (baseline, optimized):
            for arguments in [((), 0), ((), 100_001), ([0], 1), ([-1], 1), ([1 << 31], 1)]:
                with self.subTest(solver=solve.__name__, arguments=arguments):
                    with self.assertRaises(ValueError):
                        solve(*arguments)
            with self.assertRaises(ValueError):
                solve([1] * 100_001, 1)

    def test_fixed_seed_differential(self):
        rng = random.Random(480227)
        for _ in range(240):
            sizes = [rng.randint(1, 64) for _ in range(rng.randrange(12))]
            max_batches = rng.randint(1, len(sizes) + 2)
            with self.subTest(sizes=sizes, max_batches=max_batches):
                self.assertEqual(optimized(sizes, max_batches), baseline(sizes, max_batches))

    def test_exhaustive_small_archive_batches(self):
        for length in range(6):
            for sizes in itertools.product((1, 2, 3), repeat=length):
                for max_batches in range(1, length + 3):
                    with self.subTest(sizes=sizes, max_batches=max_batches):
                        expected = baseline(sizes, max_batches)
                        self.assertEqual(optimized(sizes, max_batches), expected)

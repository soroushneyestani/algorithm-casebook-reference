import itertools
import random
import unittest

from casebook.solutions.audit_slots import MAX_ENDPOINT, MIN_ENDPOINT
from casebook.solutions.audit_slots import baseline, optimized


class AuditSlotsTests(unittest.TestCase):
    def assert_count(self, intervals, expected):
        for solve in (baseline, optimized):
            with self.subTest(solver=solve.__name__):
                self.assertEqual(solve(intervals), expected)

    def test_empty_and_single_interval(self):
        self.assert_count([], 0)
        self.assert_count(([3, 6],), 1)

    def test_documented_example(self):
        self.assert_count([(1, 9), (0, 3), (3, 7), (7, 9), (2, 6)], 3)

    def test_touching_signed_intervals_and_endpoint_bounds(self):
        self.assert_count([(0, MAX_ENDPOINT), (MIN_ENDPOINT, -2), (-2, 0)], 3)

    def test_duplicate_and_nested_slots_conflict(self):
        self.assert_count([(1, 20), (2, 9), (2, 9), (4, 6)], 1)

    def test_equal_finish_time_does_not_change_cardinality(self):
        self.assert_count([(0, 2), (1, 4), (2, 4), (4, 7)], 3)
        self.assert_count([(0, 2), (2, 4), (1, 4), (4, 7)], 3)

    def test_earliest_start_and_shortest_slot_are_bad_rules(self):
        self.assert_count([(0, 20), (1, 6), (5, 7), (6, 12)], 2)

    def test_input_order_is_unchanged(self):
        intervals = [[4, 7], [0, 4], [1, 3]]
        self.assert_count(intervals, 2)
        self.assertEqual(intervals, [[4, 7], [0, 4], [1, 3]])

    def test_rejects_malformed_and_out_of_contract_slots(self):
        for intervals in (
            {(1, 2)},
            [(1,)],
            ["12"],
            [(3, 1)],
            [(3, 3)],
            [(-1, True)],
            [(1, 2.0)],
            [(MIN_ENDPOINT - 1, 0)],
            [(0, MAX_ENDPOINT + 1)],
        ):
            for solve in (baseline, optimized):
                with self.subTest(solver=solve.__name__, intervals=intervals):
                    with self.assertRaises(ValueError):
                        solve(intervals)

    def test_small_interval_domains_against_exhaustive_subsets(self):
        possible = list(itertools.combinations(range(-1, 3), 2))
        for mask in range(1 << len(possible)):
            intervals = [
                slot for offset, slot in enumerate(possible) if (mask >> offset) & 1
            ]
            expected = 0
            for count in range(len(intervals) + 1):
                for subset in itertools.combinations(intervals, count):
                    ordered = sorted(subset)
                    if all(
                        left[1] <= right[0] for left, right in zip(ordered, ordered[1:])
                    ):
                        expected = count
            with self.subTest(mask=mask):
                self.assert_count(intervals, expected)

    def test_fixed_seed_intervals_agree(self):
        rng = random.Random(4603)
        for sample in range(350):
            intervals = []
            for _ in range(rng.randrange(20)):
                start = rng.randrange(-8, 8)
                intervals.append((start, start + rng.randrange(1, 6)))
            rng.shuffle(intervals)
            with self.subTest(sample=sample):
                self.assertEqual(optimized(intervals), baseline(intervals))


if __name__ == "__main__":
    unittest.main()

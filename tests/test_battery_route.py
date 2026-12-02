import itertools
import random
import unittest

from casebook.solutions.battery_route import MAX_CHECKPOINTS, MAX_COST, MIN_COST
from casebook.solutions.battery_route import baseline, optimized


def _enumerate_routes(costs, index=-1):
    """Return all possible suffix costs for small inputs."""
    for next_index in (index + 1, index + 2):
        if next_index == len(costs):
            yield 0
        elif next_index < len(costs):
            for suffix in _enumerate_routes(costs, next_index):
                yield costs[next_index] + suffix


class BatteryRouteTests(unittest.TestCase):
    def assert_cost(self, costs, expected):
        for solve in (baseline, optimized):
            with self.subTest(solver=solve.__name__):
                self.assertEqual(solve(costs), expected)

    def test_empty_route(self):
        self.assert_cost([], 0)

    def test_single_checkpoint_may_be_skipped(self):
        self.assert_cost([4], 0)
        self.assert_cost([0], 0)
        self.assert_cost([-4], -4)

    def test_documented_example(self):
        self.assert_cost((8, -3, 6, -2), -5)

    def test_negative_costs_reward_taking_consecutive_steps(self):
        self.assert_cost([-7, -5, -1], -13)

    def test_cheapest_next_checkpoint_rule_can_be_suboptimal(self):
        self.assert_cost([2, 6, 30, 11], 17)

    def test_sum_can_exceed_signed_32_bit_range(self):
        self.assert_cost([MAX_COST] * 4, 2 * MAX_COST)
        self.assert_cost([MIN_COST] * 3, 3 * MIN_COST)

    def test_maximum_route_without_recursion(self):
        costs = [MIN_COST] * MAX_CHECKPOINTS
        self.assert_cost(costs, MIN_COST * MAX_CHECKPOINTS)

    def test_rejects_malformed_or_oversized_input(self):
        for costs in (None, "9", [True], [2.0], [MIN_COST - 1], [MAX_COST + 1]):
            for solve in (baseline, optimized):
                with self.subTest(solver=solve.__name__, costs=costs):
                    with self.assertRaises(ValueError):
                        solve(costs)
        for solve in (baseline, optimized):
            with self.assertRaises(ValueError):
                solve([0] * (MAX_CHECKPOINTS + 1))

    def test_exhaustive_small_routes_match_path_enumeration(self):
        for length in range(6):
            for costs in itertools.product((-2, 0, 3), repeat=length):
                with self.subTest(costs=costs):
                    self.assert_cost(costs, min(_enumerate_routes(costs)))

    def test_fixed_seed_routes_agree(self):
        rng = random.Random(4607)
        for sample in range(300):
            costs = [rng.randint(-50, 50) for _ in range(rng.randrange(30))]
            with self.subTest(sample=sample):
                self.assertEqual(optimized(costs), baseline(costs))


if __name__ == "__main__":
    unittest.main()

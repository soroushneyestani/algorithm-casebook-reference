import random
import unittest

from casebook.solutions.signal_hops import baseline, optimized


class SignalHopsTests(unittest.TestCase):
    def assert_hops(self, adjacency, source, target, expected):
        for solve in (baseline, optimized):
            with self.subTest(solver=solve.__name__):
                self.assertEqual(solve(adjacency, source, target), expected)

    def test_self_target_with_no_edges(self):
        self.assert_hops([[]], 0, 0, 0)

    def test_documented_example(self):
        self.assert_hops(((1, 2, 2), (3,), (2, 3), (4,), (), (4,)), 0, 4, 3)

    def test_shortcut_wins_even_when_enumerated_last(self):
        self.assert_hops([[1, 3], [2], [4], [4], []], 0, 4, 2)

    def test_directed_reachability(self):
        self.assert_hops([[1], [2], []], 0, 2, 2)
        self.assert_hops([[1], [2], []], 2, 0, None)

    def test_cycle_cannot_reach_disconnected_component(self):
        self.assert_hops([[0, 1, 1], [2], [0], [4], [3]], 0, 4, None)

    def test_round_baseline_does_not_cross_multiple_edges_in_one_round(self):
        self.assert_hops([[1], [2], [3], []], 0, 3, 3)

    def test_deep_chain_requires_no_recursion(self):
        size = 1_500
        adjacency = [(index + 1,) for index in range(size - 1)] + [()]
        self.assertEqual(optimized(adjacency, 0, size - 1), size - 1)

    def test_rejects_malformed_graphs_and_invalid_indices(self):
        for adjacency, source, target in (
            ([], 0, 0),
            ({0: []}, 0, 0),
            ([[]], -1, 0),
            ([[]], 0, 1),
            ([[]], True, 0),
            ([[]], 0, 0.0),
            ([[], {0}], 0, 0),
            ([[], [2]], 0, 0),
            ([[], [-1]], 0, 0),
            ([[], [False]], 0, 0),
        ):
            for solve in (baseline, optimized):
                with self.subTest(solver=solve.__name__, graph=adjacency):
                    with self.assertRaises(ValueError):
                        solve(adjacency, source, target)

    def test_fixed_seed_graphs_agree(self):
        rng = random.Random(4601)
        for sample in range(300):
            size = rng.randint(1, 12)
            adjacency = [
                [rng.randrange(size) for _ in range(rng.randrange(size + 1))]
                for _ in range(size)
            ]
            source, target = rng.randrange(size), rng.randrange(size)
            with self.subTest(sample=sample, source=source, target=target):
                self.assertEqual(
                    optimized(adjacency, source, target),
                    baseline(adjacency, source, target),
                )


if __name__ == "__main__":
    unittest.main()

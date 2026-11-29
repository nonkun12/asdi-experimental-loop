import json
import tempfile
import unittest
from pathlib import Path

from loop import TARGET, objective, run_experiment


class ExperimentLoopTests(unittest.TestCase):
    def test_objective_has_known_optimum(self):
        self.assertEqual(objective(TARGET), 0.0)
        self.assertLess(objective(0.0), objective(TARGET))
        self.assertLess(objective(1.0), objective(TARGET))

    def test_batch_is_bounded_and_persists_evidence(self):
        with tempfile.TemporaryDirectory() as temporary:
            state = Path(temporary)
            summary = run_experiment(5, 19, state)
            self.assertEqual(summary["cycles"], 5)
            rows = [json.loads(line) for line in (state / "history.jsonl").read_text().splitlines()]
            self.assertEqual(len(rows), 5)
            self.assertTrue((state / "best.json").exists())
            best = json.loads((state / "best.json").read_text())
            self.assertEqual(best["score"], summary["best_score"])

    def test_best_candidate_survives_next_batch(self):
        with tempfile.TemporaryDirectory() as temporary:
            state = Path(temporary)
            first = run_experiment(8, 3, state)
            second = run_experiment(3, 4, state)
            self.assertGreaterEqual(second["best_score"], first["best_score"])
            rows = (state / "history.jsonl").read_text().splitlines()
            self.assertEqual(len(rows), 11)

    def test_invalid_batch_size_is_rejected(self):
        with tempfile.TemporaryDirectory() as temporary:
            with self.assertRaises(ValueError):
                run_experiment(0, 1, Path(temporary))
            with self.assertRaises(ValueError):
                run_experiment(101, 1, Path(temporary))


if __name__ == "__main__":
    unittest.main()

#!/usr/bin/env python3
"""A bounded, offline optimization loop using only the Python standard library."""

from __future__ import annotations

import argparse
import json
import math
import random
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

TARGET = 0.731


def objective(x: float) -> float:
    """A transparent toy benchmark with a known optimum at TARGET."""
    return -((x - TARGET) ** 2)


def _read_best(path: Path) -> dict[str, Any] | None:
    if not path.exists():
        return None
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(value, dict) or not isinstance(value.get("x"), (int, float)):
            raise ValueError("best state must contain a numeric x")
        if not isinstance(value.get("score"), (int, float)):
            raise ValueError("best state must contain a numeric score")
        return value
    except (json.JSONDecodeError, OSError) as exc:
        raise ValueError(f"cannot read best state at {path}: {exc}") from exc


def _write_json_atomic(path: Path, value: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    temporary.replace(path)


def run_experiment(cycles: int, seed: int, state_dir: Path) -> dict[str, Any]:
    """Run a finite batch, append evidence, and retain the best candidate."""
    if not 1 <= cycles <= 100:
        raise ValueError("cycles must be between 1 and 100")

    state_dir.mkdir(parents=True, exist_ok=True)
    best_path = state_dir / "best.json"
    history_path = state_dir / "history.jsonl"
    best = _read_best(best_path)
    rng = random.Random(seed)
    improved = 0
    run_started = datetime.now(timezone.utc).isoformat()

    for index in range(cycles):
        # Keep global exploration in every batch; otherwise perturb the incumbent.
        if best is None or index % 4 == 0:
            x = rng.random()
        else:
            x = min(1.0, max(0.0, rng.gauss(float(best["x"]), 0.12)))
        score = objective(x)
        record = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "seed": seed,
            "cycle_in_batch": index + 1,
            "x": x,
            "score": score,
            "improved_best": best is None or score > float(best["score"]),
        }
        if record["improved_best"]:
            best = {"x": x, "score": score, "seed": seed}
            improved += 1
            _write_json_atomic(best_path, best)
        with history_path.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(record, sort_keys=True) + "\n")

    assert best is not None
    summary = {
        "started_at": run_started,
        "cycles": cycles,
        "seed": seed,
        "improvements": improved,
        "best_x": float(best["x"]),
        "best_score": float(best["score"]),
        "history_file": str(history_path),
    }
    print(json.dumps(summary, indent=2, sort_keys=True))
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cycles", type=int, default=12, help="experiments in this bounded batch (1-100)")
    parser.add_argument("--seed", type=int, default=7, help="random seed for reproducibility")
    parser.add_argument("--state-dir", type=Path, default=Path("state"), help="directory for persistent JSON state")
    args = parser.parse_args()
    run_experiment(args.cycles, args.seed, args.state_dir)


if __name__ == "__main__":
    main()

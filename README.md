# ASDI Experimental Loop

An independent, free-first experimental loop for iterative optimization research.

## Scope

This repository is intentionally separate from `nonkun12/line-bot` and does not connect to Loop v2, LoopLab, external model APIs, paid services, or local model runtimes.

The first version is a deterministic, offline optimization harness. It is a research platform, not a claim of artificial general intelligence or superintelligence.

## Planned first milestone

- Python standard library only.
- Bounded experiment batches with reproducible seeds.
- A small benchmark objective and deterministic candidate search.
- Append-only JSONL experiment history and a persisted best result.
- Unit tests and a manually triggered GitHub Actions run before enabling a schedule.
- No self-deploy, no automatic code modification, and no unbounded execution.

## Run locally

```sh
python -m unittest discover -s tests -v
python loop.py --cycles 3 --seed 7
```

Results are written under `state/`.

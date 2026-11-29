# ASDI Experimental Loop

An independent, free-first experimental loop for iterative optimization research.

## Scope

This repository is intentionally separate from `nonkun12/line-bot` and does not connect to Loop v2, LoopLab, external model APIs, paid services, or local model runtimes.

The current version is a deterministic, offline optimization harness. It is a research platform, not a claim of artificial general intelligence or superintelligence.

## Current operation

- Python standard library only; no third-party Python packages.
- GitHub Actions uses the standard `ubuntu-latest` hosted runner in this public repository.
- Scheduled best-effort batch every 5 minutes, plus manual `workflow_dispatch` runs.
- Each batch is bounded to 1-100 experiments (default 12) and the job has a 5-minute timeout.
- Unit tests run before every experiment batch.
- The best candidate is committed only when it improves; per-batch JSONL evidence is retained as a 7-day Actions artifact.
- Concurrent batches are serialized.
- No self-deploy, automatic code modification, external model API, or unbounded execution.

GitHub documents standard hosted runners in public repositories as free. Scheduled events are best-effort: GitHub may delay or drop them under high load, so a 5-minute cron is not a guarantee of exact start times.

## Run locally

```sh
python -m unittest discover -s tests -v
python loop.py --cycles 3 --seed 7
```

Results are written under `state/`.

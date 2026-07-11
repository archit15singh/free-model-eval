# Changelog

## 2026-07-12

### 02:00 — Project created
- Created `~/projects/free-model-eval/`
- Wrote `config.json` with 6 models, 11 variants
- Wrote `tests/coding.jsonl` with 10 test cases
- Wrote `scripts/run_eval.py` (sequential), `grade.py`, `report.py`
- Smoke test passed: Big Pickle on flatten-array

### 02:15 — Parallel eval
- Killed sequential eval after 5 runs (too slow)
- Created `docs/monitoring.md` with machine specs (M1, 8GB, 8 cores)
- Rewrote `run_eval.py` and `grade.py` with ThreadPoolExecutor (8 workers)
- Added rate limiting with global lock

### 02:22 — Eval running
- Started parallel eval (229/540 completed at 7.6 runs/min)
- Spawned 3 subagents:
  1. Created monitoring dashboard + health check
  2. Created docs structure (10 files)
  3. Designed comprehensive 77-test eval suite

### 02:30 — Deep documentation
- Killed running eval (229 solutions complete)
- Audited all docs (found gaps)
- Created: `status.md`, `gotchas.md`, `commands.md`, `architecture.md`, `results-preliminary.md`
- Awaiting user approval for Phase 1 completion, Phase 2 start

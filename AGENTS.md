# AGENTS.md — free-model-eval

Benchmark of free-tier LLM coding assistants via the OpenCode CLI. Python, stdlib only (no `pip install` needed for the core pipeline).

## Pipeline

Three stages, each idempotent (re-running skips completed work via progress JSON files):

```
config.json + tests/coding.jsonl → run_eval.py → grade.py → report.py
  models, variants, delay          solutions      grades     ranking.md/scores.json
```

```bash
cd ~/projects/free-model-eval
python3 scripts/run_eval.py    # generate solutions (~2h, 8 workers)
python3 scripts/grade.py       # grade with cross-model judges (~1h, 6 workers)
python3 scripts/report.py      # aggregate → results/ranking.md + scores.json
python3 scripts/monitor.py      # live terminal dashboard (5s refresh)
bash scripts/check_health.sh    # one-shot health check
```

No venv or API keys required — scripts use stdlib only, models are free via `opencode run`.

## Config (`config.json`)

- `models[]`: id, name, variants (e.g. `["default","high","max"]`)
- `runs_per_test`: 3
- `delay_seconds`: global min seconds between API calls (was 5, now 2)
- `grading.judges_per_solution`: 2 (cross-model, never self)
- `grading.dimensions`: correctness, readability, efficiency, idiomatic, instructions

## Key files

| Path | Purpose |
|------|---------|
| `tests/coding.jsonl` | 10 test cases (JSONL, one JSON per line). Fields: id, category, difficulty, prompt, test_type, test_code, expected |
| `results/solutions/<model_id_with_underscores>/<test_id>/variant=<v>_run=<n>.json` | one solution per model×test×variant×run |
| `results/grades/<test_id>/<model>_variant=<v>_run=<n>_judge<j>.json` | one grade per judge |
| `results/eval_progress.json` | `{completed:[key,...], failed:[]}` — keys: `model_id|variant|test_id|run_idx` |
| `results/grade_progress.json` | same format, keys: `test_id|model|variant|run_idx|judgeN` |
| `scripts/run_one.py` | single model+variant eval (for parallel subagent launches) |

## OpenCode CLI quirks

- **`opencode run --format json` outputs NDJSON**, not a single JSON blob. Parse line-by-line; look for `event["type"] == "text"` (response) and `"step_finish"` (tokens).
- **429 rate limits are silent**: exit code 0, error embedded in stdout JSON. Must check response content, not exit code.
- **Model IDs use `/` in config, `_` in filesystem paths**: `opencode/big-pickle` → `results/solutions/opencode_big-pickle/`.
- **`--variant` only works on reasoning-capable models**. Big Pickle has no variants; passing `--variant` is silently ignored. North Mini Code supports `none` (disables reasoning). Hy3 has no `max` variant.
- **`opencode run` blocks until complete**. Default 120s timeout; scripts use 180s.
- **Input token count includes OpenCode's system prompt (~27K tokens)**; actual user prompt is much smaller.

## Model/variant matrix

| Model | Variants | Notes |
|-------|----------|-------|
| Big Pickle | default only | no reasoning effort, fastest, may produce empty responses on complex tasks |
| DeepSeek V4 Flash | default, high, max | only model with `max` variant |
| Hy3 Free | default, high | no `max` — silently falls back to default |
| MiMo V2.5 Free | default, high | only multimodal model |
| Nemotron 3 Ultra | default, high | 1M context window |
| North Mini Code | default, high | code-specialized; also supports `none` variant |

## Architecture notes

- **ThreadPoolExecutor** (not asyncio) because `subprocess.run` is blocking. Eval uses 8 workers, grading uses 6.
- **Thread safety**: `results/eval_progress.json` and `grade_progress.json` are guarded by `threading.Lock()`. Progress saved after each completion (crash-safe).
- **Rate limiting**: `rate_limit()` uses a global lock enforcing `delay_seconds` between ALL calls across workers. Workers stagger call starts but multiple calls are in-flight simultaneously.
- **Grading is permutation-based**: `get_judges(model_id)` deterministically selects 2 non-author models via `hash(model_id)`. No model grades its own output.
- **`scripts/run_one.py`** enables launching multiple independent eval processes (one per model+variant) for higher throughput than the single `run_eval.py` — 5 processes × 2 workers = 10 concurrent calls (~3x faster). Each writes to its own solution directory, no progress file conflicts.

## .gitignore

`results/solutions/`, `results/grades/`, all progress/log files, and root-level temp output files (`*.js`, `binary_search.py`, etc.) are gitignored. Generated data is ephemeral — re-run the pipeline to regenerate.

## Docs

Full docs in `docs/`: methodology, architecture, gotchas, commands, status, reproducibility, phases, monitoring. Paper outline in `docs/paper/outline.md`.
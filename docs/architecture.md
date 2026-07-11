# Architecture

## System Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                     free-model-eval/                             │
│                                                                 │
│  config.json                                                     │
│  tests/coding.jsonl                                              │
│       │                                                          │
│       ▼                                                          │
│  scripts/run_eval.py  ──── opencode run -m <model> ──► Zen API  │
│       │                        (8 workers)                       │
│       ▼                                                          │
│  results/solutions/<model>/<test>/variant=<v>_run=<n>.json       │
│       │                                                          │
│       ▼                                                          │
│  scripts/grade.py    ──── opencode run -m <judge> ──► Zen API   │
│                           (6 workers, 2 judges/solution)         │
│       │                                                          │
│       ▼                                                          │
│  results/grades/<test>/<model>_variant=<v>_run=<n>_judge<j>.json│
│       │                                                          │
│       ▼                                                          │
│  scripts/report.py   ──── aggregate → ranking.md                 │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

## Data Flow

1. **Config** (`config.json`) defines models, variants, runs-per-test, delays
2. **Tests** (`tests/coding.jsonl`) defines prompts, expected outputs, grading criteria
3. **Runner** (`run_eval.py`) iterates model×variant×test×run, spawns `opencode run`
4. **Solutions** saved as NDJSON-parsed structured JSON
5. **Grader** (`grade.py`) reads solutions, selects 2 non-author models as judges
6. **Grades** saved per-solution with judge model metadata
7. **Report** (`report.py`) aggregates scores, computes rankings, generates markdown

## Key Design Decisions

### Why `opencode run` instead of direct API calls
- Zero auth setup — OpenCode CLI handles Zen API auth
- Consistent format — `--format json` returns structured output
- Model negotiation — CLI handles model routing, variant selection
- No API key needed — free models work out of the box

### Why ThreadPoolExecutor instead asyncio
- `subprocess.run` is blocking — ThreadPoolExecutor is the simplest way to parallelize
- 8 workers matches typical rate limit headroom
- Each worker runs a separate `opencode run` process

### Why permutation grading (not self-grading)
- Avoids self-bias — a model may rate itself higher
- Creates a directed graph of judge→solution relationships
- Each solution gets 2 independent evaluations
- Judges are deterministically selected by model name hash

### Why JSONL for tests
- Append-friendly — new tests can be added without rewriting
- Line-oriented — easy to read/write incrementally
- JSON compatible — no custom parsing

## Execution Model

```python
# Each task is: (model, variant, test, run_idx) → solution file
tasks = []
for model in config["models"]:
    for variant in model["variants"]:
        for test in tests:
            for run in range(runs_per_test):
                tasks.append((model, variant, test, run))

# Processed in parallel with ThreadPoolExecutor
with ThreadPoolExecutor(max_workers=8) as executor:
    futures = {executor.submit(process_one, *task): task for task in tasks}
    for f in as_completed(futures):
        # save result, update progress
```

## File Format Reference

### Solution JSON
```json
{
  "model": "opencode/deepseek-v4-flash-free",
  "model_name": "DeepSeek V4 Flash",
  "variant": "max",
  "test_id": "flatten-array",
  "run_idx": 0,
  "prompt": "Write a JavaScript function...",
  "response": "function flattenArray(arr) { ... }",
  "tokens": {"input": 27608, "output": 39, "reasoning": 22, ...},
  "latency_ms": 3420,
  "cost": 0,
  "error": null
}
```

### Grade JSON
```json
{
  "test_id": "flatten-array",
  "solution_model": "opencode/deepseek-v4-flash-free",
  "solution_variant": "default",
  "run_idx": 0,
  "judge_model": "opencode/hy3-free",
  "grades": {
    "correctness": 5,
    "readability": 5,
    "efficiency": 4,
    "idiomatic": 4,
    "instructions": 5
  },
  "raw_response": "{\"correctness\": 5, ...}",
  "error": null
}
```

### Progress JSON
```json
{
  "completed": [
    "opencode/big-pickle|default|flatten-array|0",
    "opencode/big-pickle|default|flatten-array|1",
    ...
  ]
}
```

## Thread Safety

- `progress["completed"]` and `progress["failed"]` are `list[str]`
- All reads/writes guarded by `threading.Lock()`
- Progress file saved after each completion (crash-safe)
- Re-running skips completed keys (idempotent)

## Rate Limiting Strategy

- Global rate limiter with `threading.Lock()` — ensures minimum delay between ALL calls
- Configurable `delay_seconds` in `config.json`
- Automatic retry with backoff on 429 responses
- Each worker waits before making its API call

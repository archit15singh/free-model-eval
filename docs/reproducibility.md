# Reproducibility Guide

## Prerequisites

- **Python 3.10+**
- **OpenCode CLI** installed and configured
- **Internet connection** (for API calls to free model endpoints)
- **~2 hours** for full eval, ~1 hour for grading

## Step 1: Clone and Setup

```bash
git clone https://github.com/architsingh/free-model-eval.git
cd free-model-eval

# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # macOS/Linux
# .venv\Scripts\activate   # Windows

# Install dependencies
pip install -r requirements.txt
```

If `requirements.txt` doesn't exist:
```bash
pip install matplotlib seaborn  # for figure generation
```

## Step 2: Verify OpenCode CLI

```bash
# Confirm opencode is installed
opencode --version

# Confirm models are accessible
opencode run -m opencode/big-pickle --format json "echo hello" | head -5
```

## Step 3: Run the Evaluation

```bash
# Full eval (all models × all tasks × 3 runs)
python scripts/run_eval.py

# Estimated time: ~2 hours with 8 workers
# Rate limiting: 5-second minimum between API calls
# Resume support: re-running picks up where it left off
```

### What happens:
1. Loads `config.json` for model list and parameters
2. Loads `tests/coding.jsonl` for task definitions
3. Spawns 8 parallel workers
4. Each worker runs `opencode run -m <model> --format json <prompt>`
5. Saves output to `results/solutions/<model>/<test>/variant=<v>_run=<n>.json`
6. Updates `results/eval_progress.json` after each completion

### If rate-limited (429):
The script automatically retries with exponential backoff. You can also reduce `MAX_WORKERS` in `run_eval.py`.

## Step 4: Grade Solutions

```bash
# Grade all solutions with cross-model judges
python scripts/grade.py

# Estimated time: ~1 hour with 6 workers
# Each solution is graded by 2 different models
```

### What happens:
1. Discovers all solutions in `results/solutions/`
2. For each solution, selects 2 judge models (excluding the author)
3. Runs grading prompt through each judge
4. Saves grades to `results/grades/<test>/<model>_variant=<v>_run=<n>_judge<j>.json`

## Step 5: Generate Report

```bash
# Generate summary statistics and tables
python scripts/report.py
```

### Output:
- `results/report.json` — structured results
- `results/report.md` — markdown summary table
- Console output with rankings

## Step 6: Generate Figures (Optional)

```bash
# Generate all publication figures
python scripts/generate_figures.py

# Output to figures/ directory
ls figures/
# model_ranking.png
# radar_dimensions.png
# heatmap_model_task.png
# ... etc
```

## Exact Commands Summary

```bash
# Complete reproduction
cd ~/projects/free-model-eval
source .venv/bin/activate
python scripts/run_eval.py          # ~2h
python scripts/grade.py             # ~1h
python scripts/report.py            # ~1m
python scripts/generate_figures.py  # ~30s
```

## Data Format Reference

### Solution File (`results/solutions/<model>/<test>/variant=<v>_run=<n>.json`)
```json
{
  "model": "opencode/deepseek-v4-flash-free",
  "model_name": "DeepSeek V4 Flash",
  "variant": "default",
  "test_id": "flatten-array",
  "run_idx": 0,
  "prompt": "...",
  "response": "function flattenArray(arr) { ... }",
  "tokens": {"input": 150, "output": 200, "cost": 0},
  "latency_ms": 3420,
  "cost": 0,
  "error": null
}
```

### Grade File (`results/grades/<test>/<model>_variant=<v>_run=<n>_judge<j>.json`)
```json
{
  "test_id": "flatten-array",
  "solution_model": "opencode/deepseek-v4-flash-free",
  "solution_variant": "default",
  "run_idx": 0,
  "judge_model": "opencode/hy3-free",
  "grades": {
    "correctness": 5,
    "readability": 4,
    "efficiency": 4,
    "idiomatic": 4,
    "instructions": 5
  },
  "raw_response": "{\"correctness\": 5, ...}",
  "error": null
}
```

## Troubleshooting

### "opencode: command not found"
Install OpenCode CLI per official instructions.

### Rate limit errors (429)
Reduce `MAX_WORKERS` in `run_eval.py` and `grade.py`, or increase `delay_seconds` in `config.json`.

### Timeout errors
Increase `timeout` parameter in `run_opencode()` (default: 180 seconds).

### Resume after interruption
Both `run_eval.py` and `grade.py` support resume. Re-running automatically skips completed work using `eval_progress.json` and `grade_progress.json`.

### Missing grades
If some solutions lack grades, re-run `grade.py` — it will only grade ungraded solutions.

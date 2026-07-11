# Benchmarking Free LLM Coding Assistants

A systematic evaluation of free-tier large language models on coding tasks, measuring correctness, readability, efficiency, idiomacy, and instruction following.

## Quick Results Summary

| Model | Variant | Avg Score | Best At | Worst At |
|-------|---------|-----------|---------|----------|
| DeepSeek V4 Flash | max | [TBD] | [TBD] | [TBD] |
| DeepSeek V4 Flash | high | [TBD] | [TBD] | [TBD] |
| DeepSeek V4 Flash | default | [TBD] | [TBD] | [TBD] |
| Hy3 Free | high | [TBD] | [TBD] | [TBD] |
| Hy3 Free | default | [TBD] | [TBD] | [TBD] |
| MiMo V2.5 Free | high | [TBD] | [TBD] | [TBD] |
| MiMo V2.5 Free | default | [TBD] | [TBD] | [TBD] |
| Nemotron 3 Ultra | high | [TBD] | [TBD] | [TBD] |
| Nemotron 3 Ultra | default | [TBD] | [TBD] | [TBD] |
| North Mini Code | high | [TBD] | [TBD] | [TBD] |
| North Mini Code | default | [TBD] | [TBD] | [TBD] |
| Big Pickle | default | [TBD] | [TBD] | [TBD] |

## Overview

This benchmark evaluates **6 free-tier LLMs** (with multiple reasoning variants) across **10 coding tasks** spanning 4 categories: writing, debugging, refactoring, and test generation. Each solution is graded by 2 independent LLM judges on 5 dimensions.

### Key Design Decisions

- **Free models only** — no API costs, making the eval reproducible by anyone
- **Multiple runs per task** (3) — captures variance, not just one-off luck
- **Cross-model grading** — each solution graded by 2 different models (not self-grading)
- **Executable + LLM-graded** — 6 tasks have deterministic tests, 4 use LLM judgment
- **Parallel execution** — 8 concurrent workers, rate-limited to avoid 429s

## Reproducing

```bash
# 1. Clone and setup
cd ~/projects/free-model-eval
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt  # if exists, otherwise opencode CLI

# 2. Run the eval (takes ~2 hours with 8 workers)
python scripts/run_eval.py

# 3. Grade solutions (takes ~1 hour)
python scripts/grade.py

# 4. Generate report
python scripts/report.py
```

## Project Structure

```
free-model-eval/
├── config.json              # Models, grading config, test parameters
├── tests/
│   └── coding.jsonl         # 10 coding tasks (prompt + test code)
├── scripts/
│   ├── run_eval.py          # Parallel eval runner
│   ├── grade.py             # Cross-model grader
│   └── report.py            # Results aggregator
├── results/
│   ├── solutions/           # Raw model outputs per task
│   ├── grades/              # Grading results
│   └── eval_progress.json   # Resume state
└── docs/                    # This documentation
```

## Task Categories

| Category | Tasks | Grading |
|----------|-------|---------|
| **Write** | flatten-array, fizzbuzz-mod, binary-search, lru-cache, sql-second-salary, rate-limiter | Executable + LLM |
| **Debug** | debug-off-by-one, debug-null | Executable |
| **Refactor** | refactor-extract | LLM-graded |
| **Test Generation** | write-tests | LLM-graded |

## Citation

```bibtex
@software{free_model_eval_2026,
  title={Benchmarking Free LLM Coding Assistants},
  author={Archit Singh},
  year={2026},
  url={https://github.com/architsingh/free-model-eval}
}
```

## License

MIT

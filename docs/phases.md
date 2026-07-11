# Phased Plan

The eval is organized into 6 phases, each building on the last. Phases can be run independently.

## Phase 1: Foundation (CORE)

**Goal**: Establish baseline coding performance across all 6 models and 11 variants.

| Tests | 10 (write/debug/refactor/test-gen) |
|-------|------|
| Runs | 3 per test |
| Solutions | 540 total |
| Workers | 8 |
| Est. time | ~2h generation, ~1h grading |
| Status | 🔄 42% done |

**Test categories:**
- Write: flatten-array, fizzbuzz-mod, binary-search, lru-cache, sql-second-salary, rate-limiter
- Debug: debug-off-by-one, debug-null
- Refactor: refactor-extract
- Test Gen: write-tests

**Grading**: 5 dimensions (correctness, readability, efficiency, idiomatic, instructions)
**Judges**: 2 per solution (cross-model, non-self)

**Question**: *Which free model is best for general coding?*

---

## Phase 2: Depth (EXPANDED)

**Goal**: Measure specific coding capabilities at a granular level.

**Source**: 77-test suite designed by subagent (9 categories)

| Category | Tests | What it tests |
|----------|-------|---------------|
| Code Generation | 15 | Complexity scaling (trivial→expert) |
| Code Understanding | 10 | Predict output, explain code, trace execution |
| Debugging | 10 | Real-world bugs, stack traces |
| Refactoring | 8 | Code quality, design patterns |
| Multi-step Reasoning | 8 | Planning, architecture decisions |
| Instruction Following | 8 | Format constraints, edge cases, refusals |
| Consistency | 5 | Variance across identical runs |
| Latency Profiling | 5 | Time-to-first-token, generation speed |
| Failure Modes | 8 | Adversarial prompts, edge cases |

**Total new tests**: 77
**New solutions**: 77 × 11 variants × 3 runs = 2,541
**Est. time**: ~5h generation, ~3h grading

**Question**: *Which models excel at which coding sub-skills?*

---

## Phase 3: Grading & Analysis

**Goal**: Transform raw solutions into meaningful scores.

| Stage | Description | Est. time |
|-------|-------------|-----------|
| 3a | Cross-model grading (2 judges/solution) | ~hours |
| 3b | Statistical analysis (CI, effect sizes, ANOVA) | ~10m |
| 3c | Visualizations (radar, heatmap, scatter, box) | ~5m |
| 3d | Findings compilation | ~30m |

**Statistical methods:**
- Bootstrap confidence intervals (10,000 resamples)
- Paired t-tests with Bonferroni correction for pairwise comparisons
- Cohen's d for effect sizes
- ANOVA for category-level differences
- Inter-rater reliability (Cohen's κ) for judge agreement

**Visualizations planned:**
1. Model ranking bar chart (with CIs)
2. Radar chart: dimension profiles per model
3. Heatmap: model × task performance
4. Variant scaling line chart
5. Difficulty distribution box plot
6. Judge agreement scatter plot
7. Latency-quality scatter plot
8. Consistency distribution (variance across runs)
9. Failure mode pie chart
10. Category-level comparison bar chart

---

## Phase 4: Human Evaluation

**Goal**: Validate LLM-as-judge scores with human expert review.

| Stage | Description |
|-------|-------------|
| 4a | Select 10 best/worst/most-disagreed solutions per category |
| 4b | Author blind-rates solutions on same 5 dimensions |
| 4c | Compute human-LLM agreement (Spearman ρ) |
| 4d | Analyze systematic biases in LLM judges |
| 4e | Calibrate LLM scores with human baseline |

**Question**: *Can we trust LLM-as-judge for coding evaluation?*

---

## Phase 5: Paper Writing

**Goal**: Produce a publishable research paper.

Based on paper outline in `docs/paper/outline.md`:
1. Introduction (~1K words)
2. Related Work (~800 words)
3. Methodology (~1.5K words)
4. Results (~1.2K words)
5. Discussion (~1K words)
6. Conclusion (~500 words)

**Target venues:**
- ML evaluation workshops (NeurIPS Eval, ICML ESC)
- Open-source AI journals
- ArXiv preprint

---

## Phase 6: Release

**Goal**: Make the benchmark publicly available and reproducible.

| Item | Description |
|------|-------------|
| GitHub repo | Public, MIT license |
| Zenodo DOI | Permanent archival |
| ArXiv paper | Preprint |
| Twitter/X thread | Results summary |
| Blog post | Deep dive with visualizations |

---

## How to Run a Specific Phase

```bash
# Phase 1 only
python scripts/run_eval.py --phase 1

# Phase 2 only (requires Phase 1 grading infrastructure)
python scripts/run_eval.py --phase 2
python scripts/grade.py
python scripts/report.py

# Just grading (if solutions exist)
python scripts/grade.py
python scripts/report.py

# Just report (if grades exist)
python scripts/report.py
```

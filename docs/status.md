# Current Status

> Last updated: 2026-07-12 02:30 AM

## Snapshot

| Metric | Value |
|--------|-------|
| **Project dir** | `~/projects/free-model-eval` |
| **Total models** | 6 |
| **Total variants** | 11 |
| **Test cases** | 10 (Phase 1) |
| **Runs per test** | 3 |
| **Total solutions needed** | 540 (11 variants × 10 tests × 3 runs, minus 3 for Big Pickle which has 1 variant) |
| **Solutions completed** | 229 (42%) |
| **Solutions remaining** | 311 |
| **Grading needed** | 1080 (540 × 2 judges) |
| **Grading completed** | 0 |

## Completed Models/Variants

| Model/Variant | Status | Solutions |
|---------------|--------|-----------|
| Big Pickle / default | ✅ Done | 30 |
| DeepSeek V4 Flash / default | ✅ Done | 30 |
| DeepSeek V4 Flash / high | ✅ Done | 30 |
| DeepSeek V4 Flash / max | ✅ Done | 30 |
| Hy3 Free / default | ✅ Done | 30 |
| Hy3 Free / high | ✅ Done | 30 |
| MiMo V2.5 Free / default | ✅ Done | 30 |
| MiMo V2.5 Free / high | 🔄 19/30 | 19 |
| Nemotron 3 Ultra / default | ❌ Not started | 0 |
| Nemotron 3 Ultra / high | ❌ Not started | 0 |
| North Mini Code / default | ❌ Not started | 0 |
| North Mini Code / high | ❌ Not started | 0 |

## Phases

| Phase | Description | Status |
|-------|-------------|--------|
| 1 | Foundation eval (10 tests, all models) | 🔄 42% |
| 2 | Expanded eval (77 tests, 9 categories) | 📝 Planned |
| 3 | Grading (permutation, 2 judges/solution) | ⏳ Awaiting solutions |
| 4 | Human evaluation | 📝 Planned |
| 5 | Analysis & visualizations | 📝 Planned |
| 6 | Paper writing | 📝 Planned |

## Known Issues

- 1 empty response from Big Pickle on `debug-off-by-one`
- No rate limit errors observed so far (229/540 without 429s)
- MiMo V2.5 Free/high was interrupted mid-run

## Timing

- 229 solutions completed in ~30 min (~7.6/min)
- Estimated time to Phase 1 completion: ~40 min more

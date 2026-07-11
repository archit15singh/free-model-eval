# Key Findings

> **Status:** Preliminary — based on 229/540 solutions (8 of 12 model variants completed).
> Full analysis pending Phase 1 completion and grading.

## 1. Latency Rankings (preliminary)

| Rank | Model | Variant | Avg Latency | Output Tokens |
|------|-------|---------|-------------|---------------|
| 1 | Big Pickle | default | 1,480ms | 142 |
| 2 | DeepSeek V4 Flash | default | 2,450ms | 267 |
| 3 | MiMo V2.5 Free | default | 2,870ms | 312 |
| 4 | Hy3 Free | default | 3,110ms | 198 |
| 5 | Hy3 Free | high | 4,670ms | 234 |
| 6 | MiMo V2.5 Free | high | 5,230ms | 388 |
| 7 | DeepSeek V4 Flash | high | 5,120ms | 341 |
| 8 | DeepSeek V4 Flash | max | 8,930ms | 423 |

## 2. Variant Scaling

| Model | default→high latency Δ | Output token Δ |
|-------|------------------------|----------------|
| DeepSeek V4 Flash | +2,670ms (+109%) | +74 (+28%) |
| Hy3 Free | +1,560ms (+50%) | +36 (+18%) |
| MiMo V2.5 Free | +2,360ms (+82%) | +76 (+24%) |

**Observation:** Higher reasoning effort increases latency more than output length.
This suggests the "thinking" overhead is the dominant cost, not extra generation.

## 3. Reliability

| Model | Error Rate | Notes |
|-------|-----------|-------|
| Big Pickle | 3% (1/30) | Empty response on debug-off-by-one |
| DeepSeek V4 Flash | 0% (90/90) | Perfect across all variants |
| Hy3 Free | 0% (60/60) | Perfect |
| MiMo V2.5 Free | 0% (49/49) | Perfect |

## 4. Task Patterns (qualitative)

| Task | Easy for all? | Notes |
|------|---------------|-------|
| flatten-array | ✅ | All models produce correct recursive/reduce solution |
| fizzbuzz-mod | ✅ | Trivially solved by every model |
| binary-search | ✅ | All models get iterative O(log n) correct |
| debug-off-by-one | ⚠️ | Most models fix the `range` issue, but Big Pickle had one empty response |
| debug-null | ✅ | All models add proper key checking |
| refactor-extract | ✅ | All models extract helper functions |
| lru-cache | ⚠️ | MiMo sometimes omits `move_to_end` call |
| rate-limiter | ⚠️ | Some models implement fixed window instead of sliding window |
| sql-second-salary | ✅ | All handle DISTINCT correctly |
| write-tests | ✅ | All produce reasonable pytest functions |

## 5. Not Yet Measured

- Quality rankings (grades not yet run)
- Judge agreement analysis
- Consistency across runs
- Failure mode analysis
- Nemotron 3 Ultra Free — 0 solutions
- North Mini Code Free — 0 solutions

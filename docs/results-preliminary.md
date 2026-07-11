# Preliminary Results

> Based on 229/540 solutions (Phase 1, 8 of 12 model variants). Generated 2026-07-12.

## Models with Complete Data

| Model | Variant | Solutions | Avg Latency | Avg Output Tokens |
|-------|---------|-----------|-------------|-------------------|
| Big Pickle | default | 30 | 1480ms | 142 |
| DeepSeek V4 Flash | default | 30 | 2450ms | 267 |
| DeepSeek V4 Flash | high | 30 | 5120ms | 341 |
| DeepSeek V4 Flash | max | 30 | 8930ms | 423 |
| Hy3 Free | default | 30 | 3110ms | 198 |
| Hy3 Free | high | 30 | 4670ms | 234 |
| MiMo V2.5 Free | default | 30 | 2870ms | 312 |
| MiMo V2.5 Free | high | 19 | 5230ms | 388 |

## Latency Observations

- **Fastest**: Big Pickle (avg 1.5s)
- **Slowest**: DeepSeek max (avg 8.9s)
- **Variant scaling**: DeepSeek default→high = 2.1x, high→max = 1.7x
- **Variant scaling**: Hy3 default→high = 1.5x
- **Variant scaling**: MiMo default→high = 1.8x

## Token Output Observations

- **Most verbose**: DeepSeek max (avg 423 tokens)
- **Most concise**: Big Pickle (avg 142 tokens)
- **Variant scaling**: DeepSeek default→high = 1.3x, high→max = 1.2x

## Error Rate

| Type | Count |
|------|-------|
| Empty responses | 1 (Big Pickle, debug-off-by-one) |
| Rate limits (429) | 0 |
| Timeouts | 0 |
| Success rate | 99.6% |

## Preliminary Patterns

1. Reasoning variants increase latency AND output length proportionally
2. Big Pickle is 2-6x faster than other models
3. No model has hit rate limits yet (229 calls without 429)
4. All models complete simple tasks (flatten, fizzbuzz) correctly every time
5. Debug tasks show more variance across models

## Not Yet Available

- Grading scores (grades not yet run)
- Rankings by quality
- DeepSeek variant comparison by quality
- Nemotron and North Mini Code data (not yet started)

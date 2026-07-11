# Gotchas

Every surprise, silent failure, and edge case encountered during the eval.

## OpenCode CLI

### `opencode run --format json` outputs NDJSON (newline-delimited JSON)
Each event is a separate JSON object on its own line. You must parse line-by-line, not as a single JSON blob.
```python
for line in stdout.strip().split("\n"):
    event = json.loads(line)
    if event["type"] == "text":
        response = event["part"]["text"]
```

### Timestamp vs token latency
The response text event has `time.start` and `time.end` in milliseconds. The `step_finish` event has `tokens.total` (sum of input+output+reasoning).
- Use `time.end - time.start` for actual generation latency
- `tokens.total` is the total tokens the model saw, NOT latency

### Variant flag requires tool-calling models
`--variant high` only works on models that support reasoning effort (DeepSeek, Hy3, MiMo, Nemotron, North). Big Pickle has no variants — passing `--variant` silently ignored.

### `opencode run` blocks until complete
The CLI waits for the full response. Timeout default is 120s. Long outputs (e.g., reasoning-heavy) may need `timeout=180` in subprocess calls.

## Eval Pipeline

### Progress file is JSON, not a lock
`results/eval_progress.json` is read/written by multiple threads. Must use `threading.Lock()` to prevent race conditions. Without lock, two threads can write the same key twice.

### `opencode run` captures stdout only
Errors go to stderr but the script captures `stdout` and `stderr` separately. If `stderr` has content, it's a sign of a problem (rate limit, auth error, model crash).

### Rate limits (429) are silent
If the Zen API rate-limits you, `opencode run` returns exit code 0 with a JSON error in stdout. You must check the response content for `error` field, not just the exit code.

### Model names use `/` in config but `_` in filesystem paths
`opencode/big-pickle` becomes `opencode_big-pickle` as a directory name. Keep a mapping consistent.

## Models

### Big Pickle is unique
- Only model with 1 variant (no reasoning effort)
- Smallest model by capability
- Fastest response times
- Can produce empty responses on complex tasks

### DeepSeek V4 Flash is the most configurable
3 variants (default, high, max) with distinct reasoning effort. Testing all 3 is essential for understanding variant scaling.

### Hy3 Free has no `max` variant
Only `default` and `high`. Don't try `--variant max` — it silently falls back to default behavior.

### MiMo V2.5 Free is the only multimodal model
Supports image, audio, and video input. This is not tested in Phase 1 but relevant for Phase 2.

### Nemotron 3 Ultra has the largest context window
1M context — unique for free tiers. Relevant for Phase 2 long-context tests.

### North Mini Code is code-specialized
Has a `none` variant variant (disables reasoning) and a `high` variant. The only model where reasoning effort can be turned off entirely.

## Data Format

### Solution JSON fields
All fields from `opencode run --format json` output are included, plus `model`, `variant`, `test_id`, `run_idx`, and `prompt`.

### Grade JSON fields
Grades are parsed from the judge model's response. The model is instructed to output JSON. If it fails to output valid JSON, the `grades` field will be `null` and `raw_response` contains whatever the model returned.

## Reproducibility

### Results depend on OpenCode Zen API uptime
Free models are hosted by OpenCode and may have downtime, rate limits, or model changes without notice.

### Token counts include system prompt
The `input` token count in `step_finish` includes OpenCode's system prompt (~27K tokens). Actual user prompt is much smaller.

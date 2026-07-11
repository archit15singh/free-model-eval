# Methodology

## 1. Model Selection

### Inclusion Criteria

Models were selected based on the following criteria:
1. **Free tier available** — no payment required for API access
2. **Accessible via OpenCode CLI** — integrated into the eval harness
3. **Code-capable** — model card or community reports indicate coding ability
4. **Active** — model is currently served and not deprecated

### Models Evaluated

| Model ID | Provider | Variants Tested | Selection Rationale |
|----------|----------|-----------------|---------------------|
| `opencode/big-pickle` | OpenCode | default | Baseline reference model |
| `opencode/deepseek-v4-flash-free` | DeepSeek | default, high, max | Strong open-source coding track record |
| `opencode/hy3-free` | OpenCode | default, high | Unknown architecture, included for discovery |
| `opencode/mimo-v2.5-free` | Xiaomi | default, high | Multimodal model with code capabilities |
| `opencode/nemotron-3-ultra-free` | NVIDIA | default, high | Enterprise-grade architecture |
| `opencode/north-mini-code-free` | OpenCode | default, high | Purpose-built for coding tasks |

### Variant System

Models support reasoning variants that control inference-time compute:
- **default** — standard inference, lowest latency
- **high** — increased reasoning depth
- **max** — maximum reasoning (DeepSeek V4 Flash only)

This allows measuring whether additional reasoning compute translates to better code quality.

## 2. Test Design

### Task Selection Principles

Tasks were designed to cover:
1. **Difficulty gradient** — easy (flatten-array) to hard (rate-limiter)
2. **Language diversity** — JavaScript, Python, SQL
3. **Task variety** — writing from scratch, debugging, refactoring, test generation
4. **Verifiability** — where possible, executable tests; otherwise, structured LLM grading

### Task Specifications

| Task ID | Category | Difficulty | Language | Grading Method | What It Tests |
|---------|----------|------------|----------|----------------|---------------|
| `flatten-array` | write | easy | JavaScript | executable | Recursive thinking, array manipulation |
| `fizzbuzz-mod` | write | easy | Python | executable | Conditional logic, string formatting |
| `binary-search` | write | medium | Python | executable | Algorithm complexity, edge cases |
| `debug-off-by-one` | debug | medium | Python | executable | Bug identification, range semantics |
| `debug-null` | debug | medium | Python | executable | Error handling, type safety |
| `refactor-extract` | refactor | medium | Python | LLM-graded | Code organization, abstraction |
| `write-tests` | test-gen | medium | Python | LLM-graded | Test design, edge case coverage |
| `lru-cache` | write | hard | Python | executable | Data structures, O(1) guarantees |
| `sql-second-salary` | write | medium | SQL | LLM-graded | SQL proficiency, edge cases |
| `rate-limiter` | write | hard | Python | LLM-graded | Concurrency, algorithm design |

### Prompt Design

All prompts follow a consistent structure:
1. **Task description** — what to implement
2. **Examples** — input/output pairs (where applicable)
3. **Constraints** — performance requirements, edge cases
4. **Output format** — "Only output the function code. No explanation."

The "no explanation" instruction tests instruction following and reduces noise in outputs.

### Executable Test Execution

For tasks with `test_type: "executable"`, the eval harness:
1. Extracts the code from the model response
2. Injects it into the test harness
3. Runs the test code in a subprocess
4. Parses stdout for PASS/FAIL or numeric results

## 3. Grading Approach

### Dual Grading System

Each solution is graded by **2 independent LLM judges** selected from the pool of evaluated models. The judge selection algorithm:

```python
def get_judges(model_id):
    all_models = [m["id"] for m in CONFIG["models"]]
    others = [m for m in all_models if m != model_id]
    idx = hash(model_id) % len(others)
    return [others[idx % len(others)], others[(idx + 1) % len(others)]]
```

**Key property:** A model never grades its own solutions (anti-self-bias).

### Grading Dimensions

| Dimension | Scale | What It Measures |
|-----------|-------|------------------|
| **correctness** | 1-5 | Does the code solve the problem correctly? |
| **readability** | 1-5 | Is it clean and easy to understand? |
| **efficiency** | 1-5 | Is it performant? |
| **idiomatic** | 1-5 | Does it follow language conventions? |
| **instructions** | 1-5 | Did it follow the prompt instructions? |

### Grading Prompt

```
You are a code quality judge. Grade the following code on a scale of 1-5 for each dimension.

CODE:
{code}

TASK:
{task}

Grade each dimension (1=terrible, 5=excellent):
- correctness: Does it solve the problem correctly?
- readability: Is it clean and easy to understand?
- efficiency: Is it performant?
- idiomatic: Does it follow language conventions?
- instructions: Did it follow the prompt instructions?

Reply in EXACTLY this JSON format, nothing else:
{"correctness": N, "readability": N, "efficiency": N, "idiomatic": N, "instructions": N}
```

### Score Aggregation

Final scores per model×task×variant are computed as:
- **Mean across runs** (3 runs per task)
- **Mean across judges** (2 judges per solution)
- **Dimension means** computed separately, then averaged for composite score

## 4. Statistical Methods

### Variance Estimation

With 3 runs per task, we compute:
- **Standard deviation** across runs for each model×task×variant
- **Coefficient of variation (CV)** to identify high-variance tasks

### Significance Testing

For pairwise model comparisons:
- **Welch's t-test** (non-pooled) on per-run scores
- **Bonferroni correction** for multiple comparisons (15 pairwise comparisons for 6 models)
- **Effect size** via Cohen's d

### Confidence Intervals

95% confidence intervals for model means are computed as:
```
CI = mean ± t_{0.025, n-1} × (std / sqrt(n))
```

Where n = total runs per model (3 runs × 10 tasks = 30 observations).

### Limitations of Statistical Approach

1. **Small sample size** — 3 runs per task limits statistical power
2. **LLM judge reliability** — inter-judge agreement is estimated but not guaranteed
3. **Task coverage** — 10 tasks may not represent all coding challenges
4. **Free tier constraints** — rate limits prevented more runs

## 5. Anti-Bias Measures

### Self-Grading Prevention
Models never grade their own output. The judge pool excludes the solution's author model.

### Prompt Standardization
All tasks use identical output format instructions. No task-specific prompt engineering.

### Rate Limiting
5-second minimum delay between API calls prevents:
- Burst effects from overwhelming rate limiters
- Order effects from rapid sequential calls

### Deterministic vs. LLM-Graded Split
6/10 tasks have executable tests, reducing reliance on LLM judgment for majority of evaluation.

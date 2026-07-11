# Limitations

## 1. Scope Limitations

### Task Coverage
- **10 tasks** is a small sample. Real-world coding involves thousands of distinct problem types.
- **No system design tasks** — all tasks are isolated functions, not multi-file projects.
- **No interaction tasks** — models receive a single prompt, not a multi-turn conversation.
- **Limited language coverage** — only Python, JavaScript, and SQL. No Rust, Go, Java, etc.
- **No debugging of existing codebases** — only isolated bug fixes in small snippets.

### Model Coverage
- **6 models** represents a fraction of available free LLMs.
- **Free tier only** — paid versions of these models may perform differently.
- **OpenCode CLI access** — models accessed through a specific interface, not raw API. Results may differ with direct API calls.

## 2. Methodology Limitations

### Grading Reliability
- **LLM judges are imperfect** — inter-judge agreement is estimated but not guaranteed.
- **Self-grading prevention is partial** — judges are different models but from the same pool, potentially sharing biases.
- **Grading prompt is simple** — a more sophisticated prompt might yield more nuanced grades.
- **1-5 scale coarseness** — small quality differences may not be captured.

### Statistical Power
- **3 runs per task** limits the ability to detect small effect sizes.
- **No statistical significance testing** for individual task-level comparisons (underpowered).
- **Confidence intervals may be wide** due to small n.

### Anti-Bias Measures
- **Rate limiting is heuristic** — 5-second delay may not fully eliminate order effects.
- **No temperature control** — model temperature is determined by OpenCode CLI, not controlled by the eval.
- **No prompt templating** — small variations in prompt formatting could affect results.

## 3. External Validity

### Ecological Validity
- **Artificial prompts** — real coding tasks have more context (codebase, docs, team conventions).
- **No tool use** — models can't use IDE, debugger, or search. Real assistants can.
- **Single-shot generation** — real usage involves iteration and refinement.
- **No time pressure** — models have unlimited time to respond (within timeout).

### Generalizability
- **Free tier models** may differ from their paid counterparts.
- **Results are time-sensitive** — model versions update frequently.
- **OpenCode CLI interface** — other coding assistants may elicit different performance.

## 4. Technical Limitations

### Evaluation Infrastructure
- **Subprocess execution** — test execution in subprocesses may not capture all failure modes.
- **stdout parsing** — model outputs that don't match expected format may be misgraded.
- **No sandboxing** — test code runs with full permissions (acceptable for isolated functions).
- **Timeout of 180 seconds** — may penalize slower-but-better models.

### Data Limitations
- **No ground truth for LLM-graded tasks** — subjective quality assessment.
- **No cost data** — all models are free, so cost comparison is not applicable.
- **No latency-quality trade-off analysis** for paid models.

## 5. Reproducibility Threats

### Model Updates
- Models may be updated between eval runs, making results non-reproducible.
- Free tier availability may change (models deprecated, rate limits modified).
- OpenCode CLI updates may change how models are accessed.

### Environment Dependencies
- OpenCode CLI version affects results.
- Python version and dependencies affect test execution.
- Network conditions affect latency measurements.

### Randomness
- **Temperature not controlled** — model randomness is determined by OpenCode CLI.
- **3 runs** may not capture the full distribution of model outputs.
- **Judge selection** is deterministic but model-specific (hash-based).

## 6. Ethical Limitations

### Bias in Evaluation
- **Tasks are Western-centric** — coding conventions, naming, and examples follow US/EU norms.
- **English-only prompts** — multilingual coding ability is not tested.
- **No demographic analysis** — we don't know if models produce biased code for different user groups.

### Data Usage
- **Model outputs are stored** — responses may contain copyrighted code snippets.
- **No consent from model providers** — eval uses free tier without permission.
- **Results may affect model reputations** —负面结果可能影响模型的采用。

## Mitigation Strategies

| Limitation | Mitigation |
|-----------|-----------|
| Small task set | Future work: expand to 50+ tasks across more categories |
| LLM judge reliability | Cross-validate with executable tests where possible |
| Model updates | Pin model versions if API allows; document exact versions used |
| 3 runs per task | Increase to 10+ runs for production benchmarks |
| No temperature control | Document as limitation; test sensitivity in future work |
| English-only | Include multilingual tasks in future iterations |

## What This Eval IS

- A **snapshot** of free LLM coding ability as of July 2026
- A **reproducible** baseline for future comparisons
- A **starting point** for more comprehensive benchmarks
- A **practical guide** for users choosing free coding assistants

## What This Eval IS NOT

- A definitive ranking of all LLMs
- A replacement for HumanEval, MBPP, or other established benchmarks
- A measure of real-world coding productivity
- An assessment of model safety or alignment

# Ethical Considerations

## 1. Data Usage and Privacy

### Model Outputs
- **All model responses are stored locally** in `results/solutions/`. No data is sent to third parties beyond the model APIs.
- **Responses may contain code snippets** that could be copyrighted. We treat all outputs as generated content, not copied material.
- **No personally identifiable information (PII)** is included in prompts or responses. All tasks are synthetic coding challenges.
- **Outputs may contain sensitive patterns** — models might generate code with hardcoded secrets or credentials. This is unlikely given the synthetic nature of tasks, but we review outputs before publication.

### API Usage
- **Free tier APIs** are used under their respective terms of service.
- **No user data** is collected — all interactions are through the OpenCode CLI, not user accounts.
- **Rate limiting** is respected to avoid burdening model providers.

### Data Retention
- Results are retained indefinitely for reproducibility.
- Raw outputs may be published alongside the paper for transparency.
- No mechanism exists to delete specific model responses from the eval corpus.

## 2. Bias and Fairness

### Task Design Bias
- **English-only prompts** — non-English speakers may be disadvantaged if they use translated coding conventions.
- **Western coding conventions** — variable naming, code style, and examples follow US/EU norms.
- **Algorithmic focus** — tasks emphasize algorithmic reasoning over domain-specific knowledge (e.g., web development, data science).
- **Individual function scope** — tasks are isolated functions, not collaborative projects. This may disadvantage models trained on large-codebase contexts.

### Model Selection Bias
- **Free tier models only** — excludes commercial models that may perform differently.
- **OpenCode CLI access** — models accessed through a specific interface, not representative of all access methods.
- **6 models** is not a comprehensive survey of available models.
- **Provider diversity** — limited to providers that offer free tiers through OpenCode.

### Grading Bias
- **LLM judges may inherit biases** from their training data — e.g., preferring certain coding styles over others.
- **Self-grading prevention** is partial — judges are from the same model pool.
- **Grading prompt simplicity** — a more detailed prompt might reduce bias but increase complexity.
- **Cultural coding norms** — "idiomatic" code varies by community; our definition follows Python/JS conventions.

### Mitigation
- Tasks include diverse problem types (write, debug, refactor, test-gen)
- Multiple runs per task reduce the impact of one-off biases
- Cross-model grading reduces self-serving bias
- Executable tests (6/10 tasks) provide objective grounding

## 3. Environmental Impact

### Energy Consumption
- **~3 hours of API calls** across 6 models × 10 tasks × 3 runs = 180 model invocations for eval, plus 360 for grading.
- **Free tier models** run on shared infrastructure — energy impact is distributed and not directly measurable.
- **Parallel execution** (8 workers) increases instantaneous energy use but reduces total wall time.

### Comparison to Alternatives
- Running the same eval on paid APIs would have similar energy cost.
- Human evaluation would require significantly more energy (human computation + coordination).
- This eval produces reusable infrastructure, reducing future evaluation costs.

### Carbon Footprint
- **Not measured** — we don't have access to model providers' energy data.
- **Relative assessment** — free tier models likely share infrastructure with paid tiers, making per-evaluation carbon footprint small.

## 4. Impact on Model Providers

### Fair Assessment
- We do not claim to provide a definitive ranking — results are specific to our task set and methodology.
- **Negative results** are presented constructively, not as takedowns.
- **Model versions** are documented to avoid attributing current performance to outdated versions.

### Commercial Impact
- Results may influence users' choice of free coding assistants.
- We avoid making purchasing recommendations — this eval covers free tiers only.
- **Provider transparency** — we acknowledge limitations in model documentation.

### Consent and Attribution
- Models are accessed through their public free tiers — no special permission required.
- Model names and providers are attributed in all publications.
- We encourage providers to improve based on findings.

## 5. Reproducibility Ethics

### Open Science
- **Full methodology** is documented in `docs/methodology.md`.
- **All code** is available in the repository.
- **Results data** is structured and machine-readable.
- **Figure generation** is reproducible from the data.

### Version Pinning
- We document exact model IDs and access methods.
- We acknowledge that model updates may change results.
- We commit to re-running the eval if significant model changes occur.

### Attribution
- Tasks are original — not copied from HumanEval, MBPP, or other benchmarks.
- Grading prompt is original, though inspired by common LLM-as-judge approaches.
- Statistical methods follow standard practices.

## 6. Potential Misuse

### Over-Reliance on Results
- **Results are a snapshot, not a guarantee** — model performance varies by task and context.
- **Free tier models change frequently** — rankings may shift with updates.
- **Not a substitute for human evaluation** — real coding tasks require context, judgment, and collaboration.

### Cherry-Picking
- We report aggregate results, not cherry-picked examples.
- **All tasks are reported**, not just those where models performed well.
- **Failure cases** are documented, not hidden.

### Competitive Harm
- **No intent to harm** any model provider's reputation.
- **Constructive framing** — limitations are discussed, not just failures.
- **Right of reply** — providers may submit corrections or clarifications.

## 7. IRB and Institutional Review

- **No human subjects** — all evaluation is automated.
- **No PII collected** — all data is synthetic.
- **No institutional review required** — this is a technical evaluation, not human research.

## 8. Summary of Ethical Principles

| Principle | How We Uphold It |
|-----------|-----------------|
| **Transparency** | Full methodology, code, and data published |
| **Fairness** | Multiple runs, cross-model grading, diverse tasks |
| **Reproducibility** | Exact commands, version pinning, structured data |
| **Constructiveness** | Limitations acknowledged, not hidden |
| **Minimal harm** | Free tier only, no competitive takedowns |
| **Attribution** | Model providers credited, original tasks |

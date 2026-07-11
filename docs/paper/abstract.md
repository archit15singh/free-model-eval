# Abstract

## Draft v1

The proliferation of free-tier large language models (LLMs) has made AI coding assistants accessible to developers worldwide, yet rigorous independent evaluations of these models remain scarce. We present a systematic benchmark of six free-tier LLM coding assistants—Big Pickle, DeepSeek V4 Flash, Hy3 Free, MiMo V2.5 Free, Nemotron 3 Ultra, and North Mini Code—evaluated across ten coding tasks spanning four categories: code generation, debugging, refactoring, and test generation. Each task is executed three times per model, and every solution is independently graded by two different LLM judges on five dimensions: correctness, readability, efficiency, idiomacy, and instruction following. Our evaluation pipeline uses parallel execution with rate limiting and supports resume after interruption, achieving full reproducibility. Results reveal significant performance differences across models and task types, with [TOP MODEL] achieving the highest composite score of [SCORE] (95% CI: [CI]) and [BOTTOM MODEL] scoring [SCORE]. We analyze the impact of reasoning variants on code quality, finding that [VARIANT FINDING]. Inter-judge reliability reaches [AGREEMENT] correlation, validating the LLM-as-judge approach for code evaluation. All code, data, and configurations are released as open-source artifacts to enable community reproduction and extension.

## Draft v2 (Shorter)

We benchmark six free-tier LLM coding assistants across ten coding tasks using five quality dimensions. Each solution is graded by two independent LLM judges, with three runs per task to capture variance. [TOP MODEL] leads with a composite score of [SCORE], while [VARIANT FINDING] about reasoning variants emerges as a key finding. Our open-source evaluation pipeline achieves full reproducibility and supports community extension.

## Keywords

LLM benchmarking, code generation, free-tier models, LLM-as-judge, coding assistants, evaluation methodology

## Key Claims (for reviewer)

1. **Reproducibility** — Full pipeline is open-source; any developer can reproduce results in ~3 hours
2. **Methodological rigor** — Cross-model grading prevents self-bias; multiple runs capture variance
3. **Practical relevance** — Evaluates models users can actually access for free
4. **Multi-dimensional assessment** — Not just pass/fail, but quality across 5 dimensions
5. **Variant analysis** — First benchmark to systematically test reasoning depth scaling in free models

## Submission Targets

- **Primary:** arXiv (cs.SE — Software Engineering)
- **Alternative:** ACL/EMNLP workshops on evaluation methods
- **Alternative:** NeurIPS benchmark track

## Title Alternatives

1. Benchmarking Free LLM Coding Assistants: A Systematic Evaluation
2. How Good Are Free Coding Assistants? A Multi-Dimensional Benchmark
3. Free as in Code: Benchmarking Zero-Cost LLM Coding Assistants
4. A Reproducible Benchmark of Free-Tier LLM Code Generation

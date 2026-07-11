# Research Paper Outline

## Title
**Benchmarking Free LLM Coding Assistants: A Systematic Evaluation of Free-Tier Models on Coding Tasks**

## Authors
Archit Singh

## Abstract
[See `abstract.md`]

---

## 1. Introduction (800-1000 words)

### 1.1 Background
- Rise of LLM coding assistants (GitHub Copilot, Cursor, etc.)
- Growth of free-tier model offerings
- Need for independent, reproducible benchmarks

### 1.2 Motivation
- Commercial benchmarks focus on paid models
- Free tier models are under-evaluated
- Users need practical guidance for choosing free tools

### 1.3 Contributions
1. Benchmark of 6 free-tier LLMs across 10 coding tasks
2. Multi-dimensional evaluation (correctness, readability, efficiency, idiomacy, instructions)
3. Cross-model grading to avoid self-bias
4. Reproducible infrastructure and open data

### 1.4 Paper Organization
- Brief overview of subsequent sections

---

## 2. Related Work (600-800 words)

### 2.1 Code Generation Benchmarks
- HumanEval (Chen et al., 2021)
- MBPP (Austin et al., 2021)
- DS-1000 (Lai et al., 2022)
- SWE-bench (Jimenez et al., 2024)
- LiveCodeBench (Jain et al., 2024)

### 2.2 LLM-as-Judge
- Zheng et al. (2023) — judging LLMs as judges
- Gu et al. (2024) — fine-grained evaluation
- Limitations and biases of LLM judges

### 2.3 Free Model Evaluation
- Open LLM Leaderboard (Hugging Face)
- LMSYS Chatbot Arena
- Gap: no focused evaluation of free-tier coding assistants

### 2.4 Differences from Prior Work
- Free tier focus (zero cost)
- Multi-dimensional scoring (not just pass/fail)
- Cross-model grading design
- Variant scaling analysis

---

## 3. Methodology (1200-1500 words)

### 3.1 Model Selection
- Inclusion criteria (free tier, accessible, code-capable)
- Table of models with provider, variants, known architecture
- Justification for model selection

### 3.2 Task Design
- Task categories: write, debug, refactor, test-generation
- Difficulty gradient: easy → medium → hard
- Language diversity: Python, JavaScript, SQL
- Table of tasks with category, difficulty, grading method
- Prompt design principles

### 3.3 Evaluation Pipeline
- OpenCode CLI integration
- Parallel execution (8 workers)
- Rate limiting and retry logic
- Resume capability

### 3.4 Grading System
- Dual LLM grading (2 judges per solution)
- Anti-self-bias (no self-grading)
- 5-dimension scoring rubric
- Grading prompt design

### 3.5 Statistical Methods
- Score aggregation (mean across runs and judges)
- Confidence intervals
- Effect sizes (Cohen's d)
- Multiple comparison correction (Bonferroni)

---

## 4. Results (1000-1200 words)

### 4.1 Overall Rankings
- Table: model ranking with composite scores and CIs
- Figure 1: Model ranking bar chart

### 4.2 Dimension-Level Analysis
- Table: scores by dimension
- Figure 2: Radar chart of dimension profiles
- Analysis: which dimensions differentiate models

### 4.3 Task-Level Analysis
- Figure 3: Heatmap of model×task performance
- Analysis: which tasks are easy/hard, which models excel where

### 4.4 Variant Scaling
- Figure 4: Variant scaling line chart
- Analysis: does more reasoning compute help?

### 4.5 Difficulty Analysis
- Figure 5: Difficulty distribution box plot
- Analysis: are difficulty labels accurate?

### 4.6 Judge Reliability
- Figure 6: Judge agreement scatter
- Inter-judge correlation analysis

### 4.7 Latency vs. Quality
- Figure 7: Latency-quality scatter
- Analysis: speed-quality trade-off

---

## 5. Discussion (800-1000 words)

### 5.1 Key Findings
- Which model is best overall?
- Which model is best for which task type?
- Do variants help?

### 5.2 Implications for Users
- Practical recommendations for choosing a free coding assistant
- When to use which model

### 5.3 Implications for Model Developers
- What dimensions need improvement?
- Training priorities suggested by results

### 5.4 Limitations
- Task coverage (10 tasks)
- Model coverage (6 models)
- Grading reliability
- External validity

### 5.5 Threats to Validity
- Internal validity (grading bias, variance)
- External validity (ecological validity)
- Construct validity (what we measure vs. what we claim)

---

## 6. Conclusion (400-500 words)

### 6.1 Summary
- Restate contributions
- Key takeaway

### 6.2 Future Work
- Expand task set (50+ tasks)
- Include more models
- Multi-turn evaluation
- Tool-use evaluation
- Long-context evaluation
- Cross-lingual evaluation

### 6.3 Broader Impact
- Democratizing coding assistance
- Informing model development priorities
- Enabling reproducible research

---

## References

[To be compiled — estimated 30-40 references]

---

## Appendices

### A. Complete Task Specifications
- All 10 tasks with prompts and test code

### B. Full Results Tables
- Per-task, per-model, per-variant scores
- Raw grading data

### C. Reproducibility Checklist
- Based on ML Reproducibility Checklist (Pineau et al., 2021)

### D. Grading Prompt Variants
- Alternative grading prompts tested

---

## Estimated Length
- Main text: 4,800-6,000 words
- References: 30-40 entries
- Appendices: 2,000-3,000 words
- Total: 7,000-9,000 words

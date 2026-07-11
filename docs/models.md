# Model Profiles

## Overview

Six models were evaluated across up to 3 reasoning variants each. All models were accessed via the OpenCode CLI free tier.

## Model Profiles

### 1. Big Pickle (`opencode/big-pickle`)

| Attribute | Value |
|-----------|-------|
| Provider | OpenCode |
| Variants | default |
| Architecture | Unknown |
| Parameters | Unknown |
| Context Window | Unknown |
| Training Data Cutoff | Unknown |
| License | Unknown |

**Notes:** Serves as the baseline reference model in this evaluation. Limited to a single variant, suggesting a simpler architecture or fixed inference configuration.

**Known Limitations:**
- Single variant only — no reasoning depth control
- Architecture details not publicly documented

---

### 2. DeepSeek V4 Flash (`opencode/deepseek-v4-flash-free`)

| Attribute | Value |
|-----------|-------|
| Provider | DeepSeek |
| Variants | default, high, max |
| Architecture | Transformer (likely Mixture-of-Experts) |
| Parameters | Unknown (V4 generation) |
| Context Window | 128K tokens (estimated) |
| Training Data Cutoff | 2025 |
| License | DeepSeek Model License |

**Notes:** DeepSeek has a strong track record in coding benchmarks (DeepSeek-Coder, DeepSeek-V3). The "Flash" designation suggests optimized inference. Three variants allow measuring reasoning compute scaling.

**Known Strengths:**
- Strong algorithmic reasoning in prior benchmarks
- Code-specific training data
- Three reasoning tiers for compute scaling analysis

**Known Limitations:**
- Free tier may have rate limits
- Flash variant may sacrifice quality for speed
- "Max" variant availability may be inconsistent

---

### 3. Hy3 Free (`opencode/hy3-free`)

| Attribute | Value |
|-----------|-------|
| Provider | OpenCode |
| Variants | default, high |
| Architecture | Unknown |
| Parameters | Unknown |
| Context Window | Unknown |
| Training Data Cutoff | Unknown |
| License | Unknown |

**Notes:** Included as a discovery model — minimal public information available. Two variants suggest some reasoning depth control.

**Known Limitations:**
- Architecture not publicly documented
- Limited community benchmarking data
- May be a distilled or fine-tuned variant

---

### 4. MiMo V2.5 Free (`opencode/mimo-v2.5-free`)

| Attribute | Value |
|-----------|-------|
| Provider | Xiaomi |
| Variants | default, high |
| Architecture | Transformer (multimodal) |
| Parameters | Unknown |
| Context Window | Unknown |
| Training Data Cutoff | Unknown |
| License | Unknown |

**Notes:** Xiaomi's MiMo series is designed for multimodal tasks. V2.5 suggests iterative improvement. Code capability may be secondary to vision-language tasks.

**Known Strengths:**
- Multimodal architecture may handle code + documentation well
- Two reasoning variants

**Known Limitations:**
- Primarily a multimodal model — code may not be primary training focus
- Limited public coding benchmark data
- Free tier availability may be inconsistent

---

### 5. Nemotron 3 Ultra (`opencode/nemotron-3-ultra-free`)

| Attribute | Value |
|-----------|-------|
| Provider | NVIDIA |
| Variants | default, high |
| Architecture | Transformer (likely based on Llama architecture) |
| Parameters | Unknown (Ultra tier suggests 70B+) |
| Context Window | Unknown |
| Training Data Cutoff | Unknown |
| License | NVIDIA Open Model License |

**Notes:** NVIDIA's Nemotron series is enterprise-focused. "Ultra" designation suggests the largest model in the family. Built on NVIDIA's training infrastructure.

**Known Strengths:**
- Enterprise-grade training infrastructure
- Likely large parameter count (Ultra tier)
- Two reasoning variants

**Known Limitations:**
- May be optimized for enterprise use cases, not general coding
- Free tier may have strict rate limits
- Architecture details not fully public

---

### 6. North Mini Code (`opencode/north-mini-code-free`)

| Attribute | Value |
|-----------|-------|
| Provider | OpenCode |
| Variants | default, high |
| Architecture | Unknown (purpose-built for code) |
| Parameters | Unknown (Mini suggests smaller) |
| Context Window | Unknown |
| Training Data Cutoff | Unknown |
| License | Unknown |

**Notes:** Purpose-built for coding tasks. "Mini" suggests a smaller, faster model optimized for latency. May sacrifice quality for speed.

**Known Strengths:**
- Purpose-built for code — likely strong code-specific training
- Two reasoning variants
- "Mini" suggests low latency

**Known Limitations:**
- Smaller model may have weaker general reasoning
- May struggle with complex multi-step problems
- Architecture not publicly documented

---

## Model Comparison Matrix

| Model | Variants | Purpose-Built | Public Architecture | Community Benchmarks |
|-------|----------|---------------|--------------------|--------------------|
| Big Pickle | 1 | Unknown | No | No |
| DeepSeek V4 Flash | 3 | Partial (code-focused) | Partial | Yes |
| Hy3 Free | 2 | Unknown | No | No |
| MiMo V2.5 Free | 2 | No (multimodal) | Partial | Limited |
| Nemotron 3 Ultra | 2 | No (enterprise) | Partial | Yes |
| North Mini Code | 2 | Yes (code-specific) | No | No |

## Variant Impact Hypothesis

We hypothesize that higher reasoning variants (high, max) will show:
1. **Higher correctness** — more careful reasoning
2. **Lower efficiency** — may over-engineer solutions
3. **Higher latency** — more inference compute
4. **More consistent output** — less variance across runs

This will be tested by comparing variant performance across all models that support multiple variants.

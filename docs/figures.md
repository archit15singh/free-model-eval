# Figures

This document describes all figures to generate for the paper. Each figure includes its data source, chart type, and purpose.

## Figure 1: Model Ranking Bar Chart

**Type:** Horizontal bar chart with error bars
**Data:** Composite scores per model (averaged across all tasks and variants)
**X-axis:** Composite score (1-5)
**Y-axis:** Model name (sorted by score)
**Error bars:** 95% confidence interval
**Purpose:** Primary ranking visualization — shows overall model performance with uncertainty
**File:** `figures/model_ranking.png`

## Figure 2: Radar Chart — Dimension Profiles

**Type:** Radar/spider chart (one line per model)
**Data:** Mean scores across 5 dimensions (correctness, readability, efficiency, idiomatic, instructions)
**Axes:** 5 dimensions, each scaled 1-5
**Purpose:** Shows each model's strengths/weaknesses profile — does a model excel at correctness but sacrifice readability?
**File:** `figures/radar_dimensions.png`

## Figure 3: Heatmap — Model × Task Performance

**Type:** Heatmap with color gradient
**Data:** Composite score for each model×task combination
**Rows:** Models (sorted by overall score)
**Columns:** Tasks (grouped by category)
**Color scale:** Red (1.0) → Yellow (3.0) → Green (5.0)
**Purpose:** Identifies which tasks differentiate models and which are universally easy/hard
**File:** `figures/heatmap_model_task.png`

## Figure 4: Variant Scaling Line Chart

**Type:** Multi-line chart
**Data:** Composite score per variant (default → high → max)
**X-axis:** Reasoning variant (ordered by compute: default, high, max)
**Y-axis:** Composite score
**Lines:** One per model (only models with multiple variants)
**Purpose:** Tests hypothesis that more reasoning compute → better code quality
**File:** `figures/variant_scaling.png`

## Figure 5: Difficulty Distribution Box Plot

**Type:** Box plot (or violin plot)
**Data:** Score distributions grouped by task difficulty
**X-axis:** Difficulty level (easy, medium, hard)
**Y-axis:** Score
**Purpose:** Shows whether difficulty classification is reflected in actual performance
**File:** `figures/difficulty_distribution.png`

## Figure 6: Judge Agreement Scatter

**Type:** Scatter plot
**Data:** Judge 1 score vs. Judge 2 score for each solution
**X-axis:** Judge 1 composite score
**Y-axis:** Judge 2 composite score
**Reference line:** y=x (perfect agreement)
**Purpose:** Visualizes inter-judge reliability — points near the line indicate agreement
**File:** `figures/judge_agreement.png`

## Figure 7: Latency vs. Quality Scatter

**Type:** Scatter plot with regression line
**Data:** Model mean latency vs. composite score
**X-axis:** Mean latency (ms)
**Y-axis:** Composite score
**Points:** One per model (or model×variant)
**Purpose:** Tests whether slower models produce better code
**File:** `figures/latency_quality.png`

## Figure 8: Category Performance Grouped Bar

**Type:** Grouped bar chart
**Data:** Mean score per model, grouped by task category
**X-axis:** Task categories (write, debug, refactor, test-gen)
**Y-axis:** Mean score
**Groups:** Models within each category
**Purpose:** Shows which models excel at which types of coding tasks
**File:** `figures/category_performance.png`

## Figure 9: Consistency Analysis

**Type:** Bar chart with error bars
**Data:** Coefficient of variation (CV) per model across runs
**X-axis:** Models
**Y-axis:** CV (lower = more consistent)
**Error bars:** Standard deviation of CV
**Purpose:** Shows which models produce consistent results vs. which are "lucky" or variable
**File:** `figures/consistency.png`

## Figure 10: Task Completion Waterfall

**Type:** Stacked bar chart
**Data:** For each task, fraction of models that passed (executable tasks) or scored ≥4 (LLM-graded)
**X-axis:** Tasks (sorted by difficulty)
**Y-axis:** Fraction of models passing
**Color:** Pass (green) / Fail (red)
**Purpose:** Shows task difficulty from the model perspective — which tasks were nearly universal vs. discriminating
**File:** `figures/task_completion.png`

## Generation Commands

```bash
# Generate all figures
python scripts/generate_figures.py

# Or individually
python scripts/generate_figures.py --figure model_ranking
python scripts/generate_figures.py --figure radar_dimensions
# ... etc
```

## Chart Library

All figures generated using `matplotlib` with `seaborn` for styling. Consistent color palette across all figures:

```python
MODEL_COLORS = {
    "Big Pickle": "#2ecc71",
    "DeepSeek V4 Flash": "#3498db",
    "Hy3 Free": "#e74c3c",
    "MiMo V2.5 Free": "#9b59b6",
    "Nemotron 3 Ultra": "#f39c12",
    "North Mini Code": "#1abc9c",
}
```

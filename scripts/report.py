#!/usr/bin/env python3
"""Aggregate solutions + grades into a ranking report."""

import json
import statistics
from pathlib import Path
from datetime import datetime

ROOT = Path(__file__).parent.parent
CONFIG = json.loads((ROOT / "config.json").read_text())
TESTS = {json.loads(line)["id"]: json.loads(line) for line in (ROOT / "tests" / "coding.jsonl").read_text().splitlines() if line.strip()}
SOLUTIONS_DIR = ROOT / "results" / "solutions"
GRADES_DIR = ROOT / "results" / "grades"


def load_solutions():
    """Load all solutions grouped by model+variant."""
    solutions = {}
    for model_dir in SOLUTIONS_DIR.iterdir():
        if not model_dir.is_dir():
            continue
        for test_dir in model_dir.iterdir():
            if not test_dir.is_dir():
                continue
            for f in test_dir.glob("variant=*_run=*.json"):
                sol = json.loads(f.read_text())
                key = f"{sol['model']}|{sol['variant']}"
                if key not in solutions:
                    solutions[key] = []
                solutions[key].append(sol)
    return solutions


def load_grades():
    """Load all grades grouped by solution."""
    grades = {}
    for test_dir in GRADES_DIR.iterdir():
        if not test_dir.is_dir():
            continue
        for f in test_dir.glob("*.json"):
            grade = json.loads(f.read_text())
            sol_key = f"{grade['solution_model']}|{grade['solution_variant']}|{grade['run_idx']}"
            if sol_key not in grades:
                grades[sol_key] = []
            if grade.get("grades"):
                grades[sol_key].append(grade["grades"])
    return grades


def compute_scores(solutions, grades):
    """Compute aggregate scores per model+variant."""
    results = {}
    for key, sols in solutions.items():
        model, variant = key.split("|", 1)
        if model not in results:
            results[model] = {}

        # Group by test
        by_test = {}
        for sol in sols:
            by_test.setdefault(sol["test_id"], []).append(sol)

        # Metrics
        latencies = [s["latency_ms"] for s in sols if s.get("latency_ms")]
        total_tokens = sum(s.get("tokens", {}).get("output", 0) for s in sols)
        total_input = sum(s.get("tokens", {}).get("input", 0) for s in sols)
        costs = [s.get("cost", 0) for s in sols]

        # Quality scores from grades
        quality_scores = []
        for sol in sols:
            sol_key = f"{sol['model']}|{sol['variant']}|{sol['run_idx']}"
            sol_grades = grades.get(sol_key, [])
            if sol_grades:
                dims = ["correctness", "readability", "efficiency", "idiomatic", "instructions"]
                avg_per_dim = []
                for d in dims:
                    vals = [g.get(d, 0) for g in sol_grades if g.get(d)]
                    if vals:
                        avg_per_dim.append(statistics.mean(vals))
                if avg_per_dim:
                    quality_scores.append(statistics.mean(avg_per_dim))

        results[model][variant] = {
            "total_runs": len(sols),
            "tests_covered": len(by_test),
            "avg_latency_ms": statistics.mean(latencies) if latencies else 0,
            "median_latency_ms": statistics.median(latencies) if latencies else 0,
            "total_output_tokens": total_tokens,
            "total_input_tokens": total_input,
            "total_cost": sum(costs),
            "avg_quality": statistics.mean(quality_scores) if quality_scores else 0,
            "quality_scores": quality_scores,
        }

    return results


def generate_report(scores):
    """Generate markdown report."""
    lines = [
        "# Free Model Coding Eval Report",
        f"\nGenerated: {datetime.now().strftime('%Y-%m-%d %H:%M')}",
        f"\n## Models Tested: {len(scores)}",
        "",
    ]

    # Build ranking
    ranking = []
    for model, variants in scores.items():
        for variant, metrics in variants.items():
            name = next((m["name"] for m in CONFIG["models"] if m["id"] == model), model)
            ranking.append({
                "model": model,
                "name": name,
                "variant": variant,
                **metrics,
            })

    # Sort by quality (desc), then latency (asc)
    ranking.sort(key=lambda x: (-x["avg_quality"], x["avg_latency_ms"]))

    # Summary table
    lines.append("## Ranking")
    lines.append("")
    lines.append("| Rank | Model | Variant | Quality | Avg Latency | Runs |")
    lines.append("|------|-------|---------|---------|-------------|------|")
    for i, r in enumerate(ranking, 1):
        q = f"{r['avg_quality']:.1f}/5" if r["avg_quality"] else "N/A"
        lat = f"{r['avg_latency_ms']:.0f}ms" if r["avg_latency_ms"] else "N/A"
        lines.append(f"| {i} | {r['name']} | {r['variant']} | {q} | {lat} | {r['total_runs']} |")

    # Detailed per-model
    lines.append("\n## Detailed Results\n")
    for model, variants in scores.items():
        name = next((m["name"] for m in CONFIG["models"] if m["id"] == model), model)
        lines.append(f"### {name} (`{model}`)\n")
        for variant, m in variants.items():
            lines.append(f"**{variant}**:")
            lines.append(f"- Runs: {m['total_runs']}")
            lines.append(f"- Avg latency: {m['avg_latency_ms']:.0f}ms")
            lines.append(f"- Median latency: {m['median_latency_ms']:.0f}ms")
            lines.append(f"- Quality score: {m['avg_quality']:.2f}/5")
            lines.append(f"- Total tokens: {m['total_input_tokens']:,} in / {m['total_output_tokens']:,} out")
            lines.append("")

    # Best per category
    lines.append("## Recommendations\n")
    if ranking:
        best_quality = max(ranking, key=lambda x: x["avg_quality"])
        best_speed = min(ranking, key=lambda x: x["avg_latency_ms"] if x["avg_latency_ms"] > 0 else float("inf"))
        lines.append(f"- **Best quality**: {best_quality['name']} ({best_quality['variant']}) — {best_quality['avg_quality']:.1f}/5")
        lines.append(f"- **Fastest**: {best_speed['name']} ({best_speed['variant']}) — {best_speed['avg_latency_ms']:.0f}ms avg")

    return "\n".join(lines)


def main():
    solutions = load_solutions()
    grades = load_grades()
    scores = compute_scores(solutions, grades)

    # Save raw scores
    (ROOT / "results" / "scores.json").write_text(json.dumps(scores, indent=2, default=str))

    # Generate report
    report = generate_report(scores)
    (ROOT / "results" / "ranking.md").write_text(report)

    print(report)
    print(f"\nReport saved to results/ranking.md")
    print(f"Raw scores saved to results/scores.json")


if __name__ == "__main__":
    main()

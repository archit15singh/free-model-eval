#!/usr/bin/env python3
"""Real-time terminal dashboard for the eval project."""

import json
import os
import sys
import time
from pathlib import Path
from datetime import datetime, timedelta

ROOT = Path(__file__).parent.parent
CONFIG = json.loads((ROOT / "config.json").read_text())
TESTS = [json.loads(line) for line in (ROOT / "tests" / "coding.jsonl").read_text().splitlines() if line.strip()]
EVAL_PROGRESS = ROOT / "results" / "eval_progress.json"
GRADE_PROGRESS = ROOT / "results" / "grade_progress.json"

# ANSI colors
class C:
    RESET   = "\033[0m"
    BOLD    = "\033[1m"
    DIM     = "\033[2m"
    RED     = "\033[31m"
    GREEN   = "\033[32m"
    YELLOW  = "\033[33m"
    BLUE    = "\033[34m"
    MAGENTA = "\033[35m"
    CYAN    = "\033[36m"
    WHITE   = "\033[37m"
    BG_RED  = "\033[41m"
    BG_GREEN= "\033[42m"
    BG_BLUE = "\033[44m"

def clear():
    os.system("clear" if os.name != "nt" else "cls")

def compute_totals():
    """Compute total expected solutions and grades from config."""
    total_solutions = 0
    for model in CONFIG["models"]:
        variants = len(model["variants"])
        total_solutions += len(TESTS) * variants * CONFIG["runs_per_test"]
    total_grades = total_solutions * CONFIG["grading"]["judges_per_solution"]
    return total_solutions, total_grades

def load_progress(path):
    if path.exists():
        return json.loads(path.read_text())
    return {"completed": [], "failed": []}

def count_by_model(progress):
    """Count completed items grouped by model (first part of key before |)."""
    counts = {}
    for key in progress["completed"]:
        model = key.split("|")[0]
        counts[model] = counts.get(model, 0) + 1
    return counts

def parse_model_name(model_id):
    """Extract short name from model ID."""
    return model_id.split("/")[-1] if "/" in model_id else model_id

def progress_bar(done, total, width=40, fill="█", empty="░"):
    if total == 0:
        return f"{empty * width}"
    pct = done / total
    filled = int(width * pct)
    return f"{fill * filled}{empty * (width - filled)}"

def format_eta(seconds):
    if seconds is None or seconds <= 0:
        return "done"
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = int(seconds % 60)
    if h > 0:
        return f"{h}h {m}m {s}s"
    elif m > 0:
        return f"{m}m {s}s"
    else:
        return f"{s}s"

def render():
    eval_prog = load_progress(EVAL_PROGRESS)
    grade_prog = load_progress(GRADE_PROGRESS)

    total_sol, total_grade = compute_totals()
    done_sol = len(eval_prog["completed"])
    done_grade = len(grade_prog["completed"])
    failed_sol = len(eval_prog["failed"])
    failed_grade = len(grade_prog["failed"])
    total_done = done_sol + done_grade
    total_expected = total_sol + total_grade
    total_failed = failed_sol + failed_grade

    # Throughput: count completions per minute from timestamps embedded in keys
    # We approximate by looking at file modification times
    sol_done_by_model = count_by_model(eval_prog)
    grade_done_by_model = count_by_model(grade_prog)

    # Estimate throughput from file mtimes
    now = time.time()
    recent_window = 300  # 5 min window
    recent_count = 0
    for f in (ROOT / "results" / "solutions").rglob("variant=*_run=*.json"):
        if now - f.stat().st_mtime < recent_window:
            recent_count += 1
    for f in (ROOT / "results" / "grades").rglob("*.json"):
        if now - f.stat().st_mtime < recent_window:
            recent_count += 1

    throughput = (recent_count / recent_window) * 60 if recent_window > 0 else 0

    remaining = total_expected - total_done - total_failed
    if throughput > 0:
        eta_seconds = (remaining / throughput) * 60
    else:
        eta_seconds = None

    # Build display
    clear()
    w = 70
    print(f"{C.BOLD}{C.CYAN}{'═' * w}{C.RESET}")
    print(f"{C.BOLD}{C.CYAN}  FREE MODEL EVAL — LIVE DASHBOARD{C.RESET}")
    print(f"{C.DIM}  {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}{C.RESET}")
    print(f"{C.BOLD}{C.CYAN}{'═' * w}{C.RESET}")
    print()

    # Overall progress
    pct = (total_done / total_expected * 100) if total_expected > 0 else 0
    bar = progress_bar(total_done, total_expected, width=50)
    print(f"  {C.BOLD}Overall Progress{C.RESET}  {C.GREEN}{total_done}{C.RESET}/{total_expected} ({pct:.1f}%)")
    print(f"  [{C.GREEN}{bar}{C.RESET}]")
    print()

    # Solution progress
    spct = (done_sol / total_sol * 100) if total_sol > 0 else 0
    sbar = progress_bar(done_sol, total_sol, width=50)
    print(f"  {C.BOLD}Solutions{C.RESET}       {C.CYAN}{done_sol}{C.RESET}/{total_sol} ({spct:.1f}%)")
    print(f"  [{C.CYAN}{sbar}{C.RESET}]")

    # Grade progress
    gpct = (done_grade / total_grade * 100) if total_grade > 0 else 0
    gbar = progress_bar(done_grade, total_grade, width=50)
    print(f"  {C.BOLD}Grades{C.RESET}          {C.MAGENTA}{done_grade}{C.RESET}/{total_grade} ({gpct:.1f}%)")
    print(f"  [{C.MAGENTA}{gbar}{C.RESET}]")
    print()

    # Breakdown by model — solutions
    print(f"  {C.BOLD}{'Model':<30} {'Solutions':>10} {'Grades':>10} {'Status':>10}{C.RESET}")
    print(f"  {C.DIM}{'─' * 60}{C.RESET}")
    for model in CONFIG["models"]:
        mid = model["id"]
        mname = model["name"]
        variants = len(model["variants"])
        model_sol_total = len(TESTS) * variants * CONFIG["runs_per_test"]
        model_sol_done = sol_done_by_model.get(mid, 0)
        # Grades for this model
        model_grade_total = model_sol_total * CONFIG["grading"]["judges_per_solution"]
        model_grade_done = 0
        for k, v in grade_done_by_model.items():
            if mid in k:
                model_grade_done += v
        # Color status
        if model_sol_done >= model_sol_total:
            status = f"{C.GREEN}✓ done{C.RESET}"
        elif model_sol_done > 0:
            status = f"{C.YELLOW}● active{C.RESET}"
        else:
            status = f"{C.DIM}○ idle{C.RESET}"
        print(f"  {mname:<30} {model_sol_done:>6}/{model_sol_total:<4} {model_grade_done:>6}/{model_grade_total:<4} {status}")

    print()

    # Throughput & ETA
    print(f"  {C.BOLD}Throughput{C.RESET}     {C.YELLOW}{throughput:.1f} runs/min{C.RESET}")
    print(f"  {C.BOLD}ETA{C.RESET}            {C.GREEN}{format_eta(eta_seconds)}{C.RESET}")
    print()

    # Errors
    if total_failed > 0:
        print(f"  {C.BOLD}{C.BG_RED}{C.WHITE} ERRORS {C.RESET}  {C.RED}{total_failed} failures{C.RESET}")
    else:
        print(f"  {C.BOLD}Errors{C.RESET}         {C.GREEN}0{C.RESET}")
    print()

    # Recent files
    print(f"  {C.DIM}Press Ctrl+C to exit. Refreshes every 5s.{C.RESET}")
    print(f"{C.CYAN}{'═' * w}{C.RESET}")


def main():
    try:
        while True:
            render()
            time.sleep(5)
    except KeyboardInterrupt:
        print(f"\n{C.DIM}Dashboard stopped.{C.RESET}")
        sys.exit(0)


if __name__ == "__main__":
    main()

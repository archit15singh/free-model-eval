#!/usr/bin/env python3
"""Parallel permutation grader: grade solutions concurrently."""

import json
import subprocess
import time
import os
import threading
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed

ROOT = Path(__file__).parent.parent
CONFIG = json.loads((ROOT / "config.json").read_text())
TESTS = {json.loads(line)["id"]: json.loads(line) for line in (ROOT / "tests" / "coding.jsonl").read_text().splitlines() if line.strip()}
SOLUTIONS_DIR = ROOT / "results" / "solutions"
GRADES_DIR = ROOT / "results" / "grades"
PROGRESS_FILE = ROOT / "results" / "grade_progress.json"

MAX_WORKERS = 6
lock = threading.Lock()
rate_limit_lock = threading.Lock()
last_call_time = 0

GRADING_PROMPT = """You are a code quality judge. Grade the following code on a scale of 1-5 for each dimension.

CODE:
```
{code}
```

TASK:
{task}

Grade each dimension (1=terrible, 5=excellent):
- correctness: Does it solve the problem correctly?
- readability: Is it clean and easy to understand?
- efficiency: Is it performant?
- idiomatic: Does it follow language conventions?
- instructions: Did it follow the prompt instructions?

Reply in EXACTLY this JSON format, nothing else:
{{"correctness": N, "readability": N, "efficiency": N, "idiomatic": N, "instructions": N}}"""


def load_progress():
    if PROGRESS_FILE.exists():
        return json.loads(PROGRESS_FILE.read_text())
    return {"completed": [], "failed": []}


def save_progress(progress):
    PROGRESS_FILE.write_text(json.dumps(progress, indent=2))


def rate_limit():
    global last_call_time
    with rate_limit_lock:
        now = time.time()
        elapsed = now - last_call_time
        if elapsed < CONFIG["delay_seconds"]:
            time.sleep(CONFIG["delay_seconds"] - elapsed)
        last_call_time = time.time()


def get_judges(model_id):
    all_models = [m["id"] for m in CONFIG["models"]]
    others = [m for m in all_models if m != model_id]
    idx = hash(model_id) % len(others)
    return [others[idx % len(others)], others[(idx + 1) % len(others)]]


def run_opencode(model_id, prompt, timeout=180):
    rate_limit()
    cmd = ["opencode", "run", "-m", model_id, "--format", "json", prompt]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, cwd=str(ROOT))
        response_text = ""
        for line in result.stdout.strip().split("\n"):
            if not line.strip():
                continue
            try:
                event = json.loads(line)
                if event.get("type") == "text":
                    response_text = event.get("part", {}).get("text", "")
            except json.JSONDecodeError:
                continue
        return {"response": response_text, "error": None}
    except subprocess.TimeoutExpired:
        return {"response": "", "error": "timeout"}
    except Exception as e:
        return {"response": "", "error": str(e)}


def parse_grades(response):
    text = response.strip()
    start = text.find("{")
    end = text.rfind("}") + 1
    if start != -1 and end > start:
        try:
            return json.loads(text[start:end])
        except json.JSONDecodeError:
            pass
    return None


def grade_one(solution, judge_idx, judge_id, progress):
    key = f"{solution['test_id']}|{solution['model']}|{solution['variant']}|{solution['run_idx']}|judge{judge_idx}"
    with lock:
        if key in progress["completed"]:
            return None

    test = TESTS.get(solution["test_id"], {})
    grader_prompt = GRADING_PROMPT.format(code=solution.get("response", "NO RESPONSE"), task=test.get("prompt", "Unknown task"))

    print(f"  Grade {solution['model'].split('/')[-1]} / {solution['test_id']} with {judge_id.split('/')[-1]}")

    result = run_opencode(judge_id, grader_prompt)
    grades = parse_grades(result.get("response", "")) if result["error"] is None else None

    grade_dir = GRADES_DIR / solution["test_id"]
    grade_dir.mkdir(parents=True, exist_ok=True)
    grade_file = grade_dir / f"{solution['model'].replace('/', '_')}_variant={solution['variant']}_run={solution['run_idx']}_judge{judge_idx}.json"

    output = {"test_id": solution["test_id"], "solution_model": solution["model"], "solution_variant": solution["variant"], "run_idx": solution["run_idx"], "judge_model": judge_id, "grades": grades, "raw_response": result.get("response", ""), "error": result.get("error")}
    grade_file.write_text(json.dumps(output, indent=2))

    with lock:
        progress["completed"].append(key)
        save_progress(progress)
    return key


def main():
    progress = load_progress()

    # Find all solutions
    solutions = []
    for model_dir in SOLUTIONS_DIR.iterdir():
        if not model_dir.is_dir():
            continue
        for test_dir in model_dir.iterdir():
            if not test_dir.is_dir():
                continue
            for f in test_dir.glob("variant=*_run=*.json"):
                sol = json.loads(f.read_text())
                solutions.append(sol)

    # Build grade tasks
    tasks = []
    for solution in solutions:
        judges = get_judges(solution["model"])
        for jidx, jid in enumerate(judges):
            key = f"{solution['test_id']}|{solution['model']}|{solution['variant']}|{solution['run_idx']}|judge{jidx}"
            if key not in progress["completed"]:
                tasks.append((solution, jidx, jid))

    total = len(tasks) + len(progress["completed"])
    print(f"Grading {len(solutions)} solutions: {len(tasks)} remaining, {len(progress['completed'])} done")
    print(f"Workers: {MAX_WORKERS}")

    done_count = len(progress["completed"])

    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        futures = {}
        for solution, jidx, jid in tasks:
            f = executor.submit(grade_one, solution, jidx, jid, progress)
            futures[f] = f"{solution['model']}/{solution['test_id']}/judge{jidx}"

        for f in as_completed(futures):
            try:
                result = f.result()
                if result:
                    done_count += 1
                    if done_count % 20 == 0:
                        print(f"\n--- Grade progress: {done_count}/{total} ---\n")
            except Exception as e:
                print(f"ERROR in {futures[f]}: {e}")

    print(f"\nDone! {len(progress['completed'])} grades completed.")


if __name__ == "__main__":
    main()

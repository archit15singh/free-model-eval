#!/usr/bin/env python3
"""Run coding eval in parallel: spawn opencode run concurrently across models."""

import json
import subprocess
import time
import os
import sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading

ROOT = Path(__file__).parent.parent
CONFIG = json.loads((ROOT / "config.json").read_text())
TESTS = [json.loads(line) for line in (ROOT / "tests" / "coding.jsonl").read_text().splitlines() if line.strip()]
SOLUTIONS_DIR = ROOT / "results" / "solutions"
PROGRESS_FILE = ROOT / "results" / "eval_progress.json"

MAX_WORKERS = 8  # parallel opencode run processes
lock = threading.Lock()
rate_limit_lock = threading.Lock()
last_call_time = 0


def load_progress():
    if PROGRESS_FILE.exists():
        return json.loads(PROGRESS_FILE.read_text())
    return {"completed": [], "failed": []}


def save_progress(progress):
    PROGRESS_FILE.write_text(json.dumps(progress, indent=2))


def rate_limit():
    """Enforce minimum delay between API calls."""
    global last_call_time
    with rate_limit_lock:
        now = time.time()
        elapsed = now - last_call_time
        if elapsed < CONFIG["delay_seconds"]:
            time.sleep(CONFIG["delay_seconds"] - elapsed)
        last_call_time = time.time()


def run_opencode(model_id, variant, prompt, timeout=180):
    """Run opencode and return parsed result."""
    rate_limit()
    cmd = ["opencode", "run", "-m", model_id, "--format", "json"]
    if variant != "default":
        cmd.extend(["--variant", variant])
    cmd.append(prompt)

    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, cwd=str(ROOT))

        response_text = ""
        tokens = {}
        timestamps = []
        for line in result.stdout.strip().split("\n"):
            if not line.strip():
                continue
            try:
                event = json.loads(line)
                if event.get("type") == "text":
                    response_text = event.get("part", {}).get("text", "")
                    t = event.get("part", {}).get("time", {})
                    if t:
                        timestamps.append(t)
                elif event.get("type") == "step_finish":
                    tokens = event.get("part", {}).get("tokens", {})
            except json.JSONDecodeError:
                continue

        latency_ms = 0
        if timestamps:
            t0 = timestamps[0].get("start", 0)
            t1 = timestamps[-1].get("end", 0)
            if t0 and t1:
                latency_ms = t1 - t0

        return {"response": response_text, "tokens": tokens, "latency_ms": latency_ms, "cost": tokens.get("cost", 0), "error": None}
    except subprocess.TimeoutExpired:
        return {"response": "", "tokens": {}, "latency_ms": 0, "cost": 0, "error": "timeout"}
    except Exception as e:
        return {"response": "", "tokens": {}, "latency_ms": 0, "cost": 0, "error": str(e)}


def process_one(model, variant, test, run_idx, progress):
    """Process a single model×test×run combination."""
    key = f"{model['id']}|{variant}|{test['id']}|{run_idx}"

    with lock:
        if key in progress["completed"]:
            return None

    out_dir = SOLUTIONS_DIR / model["id"].replace("/", "_") / test["id"]
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / f"variant={variant}_run={run_idx}.json"

    if out_file.exists():
        with lock:
            progress["completed"].append(key)
            save_progress(progress)
        return None

    print(f"[run] {model['name']} ({variant}) / {test['id']} / run {run_idx}")

    result = None
    for attempt in range(CONFIG["max_retries"] + 1):
        result = run_opencode(model["id"], variant, test["prompt"])
        if result["error"] is None:
            break
        if "429" in str(result.get("error", "")):
            wait = CONFIG["delay_seconds"] * (attempt + 2)
            print(f"  429 on {model['name']}, waiting {wait}s...")
            time.sleep(wait)
        else:
            break

    output = {"model": model["id"], "model_name": model["name"], "variant": variant, "test_id": test["id"], "run_idx": run_idx, "prompt": test["prompt"], **result}
    out_file.write_text(json.dumps(output, indent=2))

    with lock:
        progress["completed"].append(key)
        save_progress(progress)

    return key


def main():
    progress = load_progress()

    # Build all tasks
    tasks = []
    for model in CONFIG["models"]:
        for variant in model["variants"]:
            for test in TESTS:
                for run_idx in range(CONFIG["runs_per_test"]):
                    key = f"{model['id']}|{variant}|{test['id']}|{run_idx}"
                    if key not in progress["completed"]:
                        tasks.append((model, variant, test, run_idx))

    total = len(tasks) + len(progress["completed"])
    print(f"Starting parallel eval: {len(tasks)} remaining, {len(progress['completed'])} done, {total} total")
    print(f"Workers: {MAX_WORKERS}")

    done_count = len(progress["completed"])

    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        futures = {}
        for model, variant, test, run_idx in tasks:
            f = executor.submit(process_one, model, variant, test, run_idx, progress)
            futures[f] = f"{model['name']}/{variant}/{test['id']}"

        for f in as_completed(futures):
            try:
                result = f.result()
                if result:
                    done_count += 1
                    if done_count % 10 == 0:
                        print(f"\n--- Progress: {done_count}/{total} ---\n")
            except Exception as e:
                print(f"ERROR in {futures[f]}: {e}")

    print(f"\nDone! {len(progress['completed'])} runs completed.")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Run eval for a single model+variant. Skip existing outputs. No global progress file."""

import json, subprocess, time, sys, os
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading

ROOT = Path(__file__).parent.parent
TESTS = [json.loads(line) for line in (ROOT / "tests" / "coding.jsonl").read_text().splitlines() if line.strip()]
SOLUTIONS_DIR = ROOT / "results" / "solutions"

model_id = sys.argv[1]
variant = sys.argv[2]
workers = int(sys.argv[3]) if len(sys.argv) > 3 else 3
delay = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0

rate_lock = threading.Lock()
last_call = 0

def rate_limit():
    global last_call
    with rate_lock:
        now = time.time()
        elapsed = now - last_call
        if elapsed < delay:
            time.sleep(delay - elapsed)
        last_call = time.time()

def run_one(args):
    test, run_idx = args
    out_dir = SOLUTIONS_DIR / model_id.replace("/", "_") / test["id"]
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / f"variant={variant}_run={run_idx}.json"
    if out_file.exists():
        return f"skip {test['id']}/{run_idx}"

    rate_limit()
    cmd = ["opencode", "run", "-m", model_id, "--format", "json"]
    if variant != "default":
        cmd.extend(["--variant", variant])
    cmd.append(test["prompt"])

    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=180, cwd=str(ROOT))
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

        output = {"model": model_id, "variant": variant, "test_id": test["id"],
                  "run_idx": run_idx, "prompt": test["prompt"],
                  "response": response_text, "tokens": tokens,
                  "latency_ms": latency_ms, "cost": 0, "error": None}
    except subprocess.TimeoutExpired:
        output = {"model": model_id, "variant": variant, "test_id": test["id"],
                  "run_idx": run_idx, "prompt": test["prompt"],
                  "response": "", "tokens": {}, "latency_ms": 0, "cost": 0, "error": "timeout"}
    except Exception as e:
        output = {"model": model_id, "variant": variant, "test_id": test["id"],
                  "run_idx": run_idx, "prompt": test["prompt"],
                  "response": "", "tokens": {}, "latency_ms": 0, "cost": 0, "error": str(e)}

    out_file.write_text(json.dumps(output, indent=2))
    status = "done" if output["error"] is None else f"ERROR: {output['error']}"
    return f"{status} {test['id']}/{run_idx}"

tasks = [(test, run_idx) for test in TESTS for run_idx in range(3)]
print(f"Running {model_id} / {variant}: {len(tasks)} tasks, {workers} workers, {delay}s delay")

with ThreadPoolExecutor(max_workers=workers) as executor:
    futures = {executor.submit(run_one, t): t for t in tasks}
    done = 0
    for f in as_completed(futures):
        done += 1
        print(f"  [{done}/{len(tasks)}] {f.result()}")

print(f"Complete: {model_id} / {variant}")
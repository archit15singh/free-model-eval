# Command Reference

All commands used in this project, copy-pasteable.

## Project Setup

```bash
# Create project
mkdir -p ~/projects/free-model-eval/{tests,scripts,results/solutions,results/grades}
cd ~/projects/free-model-eval

# Python venv
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies (for figures/reporting)
# pip install openai matplotlib seaborn pandas
```

## Model Discovery

```bash
# List all available models
opencode models

# List models with details (cost, limits, capabilities)
opencode models --verbose

# List models from a specific provider prefix
opencode models opencode
```

## Running a Single Test

```bash
# Basic run with JSON output
opencode run -m opencode/big-pickle --format json "Write a function"
opencode run -m opencode/deepseek-v4-flash-free --format json "Write a function"

# With reasoning variant
opencode run -m opencode/deepseek-v4-flash-free --variant high --format json "Write a function"
opencode run -m opencode/deepseek-v4-flash-free --variant max --format json "Write a function"

# Disable reasoning (north-mini-code only)
opencode run -m opencode/north-mini-code-free --variant none --format json "Write a function"

# Attach a file
opencode run -m opencode/deepseek-v4-flash-free -f results/solutions/...json --format json "Review this code"
```

## Running the Eval

```bash
# Start eval (generates all solutions)
cd ~/projects/free-model-eval && python3 scripts/run_eval.py

# Check progress
cat results/eval_progress.json | python3 -c "import json,sys; d=json.load(sys.stdin); print(f'{len(d[\"completed\"])} runs')"

# Breakdown by model
cat results/eval_progress.json | python3 -c "
import json
d = json.load(open('results/eval_progress.json'))
models = {}
for k in d['completed']:
    m = k.split('|')[0].split('/')[-1]
    models[m] = models.get(m, 0) + 1
for m, c in sorted(models.items()):
    print(f'  {m}: {c}')
"

# Check for errors
find results/solutions -name "*.json" -exec python3 -c "
import json, sys
d = json.load(open(sys.argv[1]))
if d.get('error'): print(f'ERROR: {d[\"model\"]} / {d[\"test_id\"]} - {d[\"error\"]}')
" {} \; 2>/dev/null

# Kill eval
ps aux | grep run_eval | grep -v grep | awk '{print $2}' | xargs kill

# Resume (just re-run, auto-skips completed)
python3 scripts/run_eval.py
```

## Grading

```bash
# Grade all solutions
cd ~/projects/free-model-eval && python3 scripts/grade.py

# Check grade progress
cat results/grade_progress.json 2>/dev/null | python3 -c "
import json,sys; d=json.load(sys.stdin); print(f'{len(d[\"completed\"])} grades')" 2>/dev/null || echo "No grades yet"
```

## Reporting

```bash
# Generate report
cd ~/projects/free-model-eval && python3 scripts/report.py

# Check ranking
cat results/ranking.md
```

## Monitoring

```bash
# Live dashboard (auto-refresh every 5s)
cd ~/projects/free-model-eval && python3 scripts/monitor.py

# Health check (one-shot)
cd ~/projects/free-model-eval && bash scripts/check_health.sh
```

## System Monitoring

```bash
# CPU/memory/process overview
top -l 1 | head -12

# Live process viewer (press q to quit)
htop

# Memory status
memory_pressure

# Disk space
df -h ~/projects/free-model-eval

# Check opencode processes
ps aux | grep opencode | grep -v grep

# Check Python processes
ps aux | grep python3 | grep -v grep

# Network monitoring (press q to quit)
# sudo apt install nettop  # Not available on macOS
# Use Activity Monitor instead

# Open Activity Monitor
open -a "Activity Monitor"
```

## Git & Repo

```bash
# Initialize repo
cd ~/projects/free-model-eval
git init
git add .
git commit -m "init: free model benchmark eval"

# Create GitHub repo
gh repo create free-model-eval --public --source=. --push
```

## Environment

```bash
# Check env vars (none needed for free models)
env | grep -iE '(API_KEY|TOKEN|OPENCODE)' || echo "No API keys set"
```

## Quick Validation

```bash
# Verify model works
opencode run -m opencode/big-pickle --format json "say hello" | grep '"text"'

# Verify opencode CLI works
opencode --version

# Verify Python
python3 --version

# List all JSON solution files
find results/solutions -name "*.json" | wc -l

# Check total solutions by model
for m in big-pickle deepseek-v4-flash-free hy3-free mimo-v2.5-free nemotron-3-ultra-free north-mini-code-free; do
    count=$(find results/solutions -path "*opencode_${m}*" -name "*.json" 2>/dev/null | wc -l)
    echo "$m: $count"
done
```

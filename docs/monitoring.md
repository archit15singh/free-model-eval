# Monitoring Guide

## Quick Start

```bash
# Live dashboard (auto-refreshes every 5s)
python scripts/monitor.py

# Health check (one-shot)
bash scripts/check_health.sh
```

---

## System Monitoring (macOS)

### htop (recommended)

```bash
# Install
brew install htop

# Run — shows CPU, memory, processes sorted by CPU
htop

# Filter by process name
htop -F python
```

**What to watch:**
- **CPU%** — eval runs are CPU-bound during grading (LLM parsing), I/O-bound during API waits
- **MEM** — each `opencode run` subprocess holds ~50-100MB; 8 parallel workers = ~400-800MB
- **Tasks** — total process count; if it spikes well above MAX_WORKERS+10, something is spawning too many

### top (built-in)

```bash
# Interactive — press M to sort by memory, P for CPU
top -o cpu

# One-shot snapshot
top -l 1 -n 10 | head -30
```

### Activity Monitor (GUI)

1. Open **Activity Monitor** (Spotlight → "Activity Monitor")
2. Go to **CPU** tab — sort by % CPU
3. Go to **Memory** tab — watch for memory pressure (yellow/red)
4. Go to **Network** tab — watch bytes in/out during API calls
5. **Process Count** at bottom — compare against expected worker count

### Network Monitoring

```bash
# Watch network connections to opencode.ai
lsof -i -P | grep opencode.ai

# Check DNS resolution time
dig opencode.ai | grep "Query time"

# HTTP latency test
curl -o /dev/null -s -w "HTTP %{http_code} | DNS: %{time_namelookup}s | Connect: %{time_connect}s | TLS: %{time_appconnect}s | Total: %{time_total}s\n" https://opencode.ai
```

---

## What to Watch For

### CPU

| Symptom | Likely cause | Fix |
|---------|-------------|-----|
| CPU pinned at 100% | Too many workers | Reduce `MAX_WORKERS` in `run_eval.py` / `grade.py` |
| CPU idle but no progress | Rate-limit sleep or API stall | Check logs for 429 errors |
| CPU spikes during grading | LLM response parsing | Normal — grading is compute-bound |

### Memory

| Symptom | Likely cause | Fix |
|---------|-------------|-----|
| Memory climbing steadily | Subprocess output buffered in memory | Reduce `MAX_WORKERS` |
| OOM kill | Too many concurrent API responses | Reduce workers, increase `delay_seconds` |
| Swap usage high | System running low on RAM | Close other apps or reduce workers |

### Network

| Symptom | Likely cause | Fix |
|---------|-------------|-----|
| Timeouts increasing | Network congestion or opencode.ai overload | Increase timeout, check `curl` latency |
| 429 errors spiking | API rate limit hit | Increase `delay_seconds` in config.json |
| Connection refused | opencode.ai down | Check status at opencode.ai/status |

### Process Count

```bash
# Count opencode processes
ps aux | grep -c "opencode run"

# Should be at most MAX_WORKERS + 1 (eval script itself)
# If much higher → zombie processes, kill them:
ps aux | grep "opencode run" | grep -v grep | awk '{print $2}' | xargs kill
```

---

## Diagnosing Issues

### Eval not making progress

```bash
# 1. Check if eval process is running
ps aux | grep run_eval.py | grep -v grep

# 2. Check progress file
cat results/eval_progress.json | python3 -c "import sys,json; d=json.load(sys.stdin); print(f'Completed: {len(d[\"completed\"])}, Failed: {len(d[\"failed\"])}')"

# 3. Check for recent solution files
find results/solutions -name "*.json" -mmin -5 | wc -l

# 4. Check for errors
grep -r "ERROR" results/ 2>/dev/null | tail -5
```

### Grading stuck

```bash
# Check grade progress
cat results/grade_progress.json | python3 -c "import sys,json; d=json.load(sys.stdin); print(f'Completed: {len(d[\"completed\"])}, Failed: {len(d[\"failed\"])}')"

# Check for partial grades (solutions without matching grades)
ls results/grades/ | wc -l
```

### OpenCode server check

```bash
# Check if opencode is installed and accessible
which opencode
opencode --version

# Test a single run
echo "Write a function that returns 42" | timeout 30 opencode run -m opencode/big-pickle --format json

# Check network to opencode.ai
curl -s -o /dev/null -w "%{http_code}" https://opencode.ai
```

### Network latency to opencode.ai

```bash
# Quick latency test
curl -o /dev/null -s -w "DNS: %{time_namelookup}s | Connect: %{time_connect}s | TLS: %{time_appconnect}s | TTFB: %{time_starttransfer}s | Total: %{time_total}s\n" https://opencode.ai

# Continuous ping
ping -c 10 opencode.ai

# Traceroute
traceroute opencode.ai | head -15
```

---

## Automated Health Check

```bash
# Run the health check script
bash scripts/check_health.sh

# Cron: check every 5 minutes
*/5 * * * * cd ~/projects/free-model-eval && bash scripts/check_health.sh >> logs/health.log 2>&1
```

---

## Disk Space

```bash
# Check results directory size
du -sh results/

# Check free disk space
df -h .

# If disk is filling up, check for large solution files
find results/ -name "*.json" -size +1M -ls
```

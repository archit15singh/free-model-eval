#!/usr/bin/env bash
set -euo pipefail

# Colors
RED='\033[31m'
GREEN='\033[32m'
YELLOW='\033[33m'
BLUE='\033[34m'
CYAN='\033[36m'
BOLD='\033[1m'
DIM='\033[2m'
RESET='\033[0m'

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
PASS=0
WARN=0
FAIL=0

check() {
    local label="$1"
    local result="$2"  # ok, warn, fail
    local detail="$3"
    case "$result" in
        ok)   echo -e "  ${GREEN}✓${RESET} ${label}: ${detail}"; PASS=$((PASS + 1)) ;;
        warn) echo -e "  ${YELLOW}⚠${RESET} ${label}: ${detail}"; WARN=$((WARN + 1)) ;;
        fail) echo -e "  ${RED}✗${RESET} ${label}: ${detail}"; FAIL=$((FAIL + 1)) ;;
    esac
}

echo -e "${BOLD}${CYAN}═══════════════════════════════════════════════${RESET}"
echo -e "${BOLD}${CYAN}  EVAL HEALTH CHECK${RESET}"
echo -e "${BOLD}${CYAN}  $(date '+%Y-%m-%d %H:%M:%S')${RESET}"
echo -e "${BOLD}${CYAN}═══════════════════════════════════════════════${RESET}"
echo

# --- 1. Eval process ---
echo -e "${BOLD}Process${RESET}"
EVAL_PID=$(pgrep -f "run_eval.py" 2>/dev/null || true)
GRADE_PID=$(pgrep -f "grade.py" 2>/dev/null || true)

if [ -n "$EVAL_PID" ]; then
    check "eval process" ok "running (PID: $EVAL_PID)"
else
    check "eval process" warn "not running"
fi

if [ -n "$GRADE_PID" ]; then
    check "grade process" ok "running (PID: $GRADE_PID)"
else
    check "grade process" warn "not running"
fi

if [ -z "$EVAL_PID" ] && [ -z "$GRADE_PID" ]; then
    check "overall" warn "no eval or grade processes active"
fi
echo

# --- 2. Progress ---
echo -e "${BOLD}Progress${RESET}"
if [ -f "$ROOT/results/eval_progress.json" ]; then
    SOL_DONE=$(python3 -c "import json; d=json.load(open('$ROOT/results/eval_progress.json')); print(len(d['completed']))")
    SOL_FAIL=$(python3 -c "import json; d=json.load(open('$ROOT/results/eval_progress.json')); print(len(d['failed']))")
    check "solutions" ok "${SOL_DONE} completed, ${SOL_FAIL} failed"
else
    check "solutions" warn "eval_progress.json not found"
    SOL_DONE=0
    SOL_FAIL=0
fi

if [ -f "$ROOT/results/grade_progress.json" ]; then
    GRADE_DONE=$(python3 -c "import json; d=json.load(open('$ROOT/results/grade_progress.json')); print(len(d['completed']))")
    GRADE_FAIL=$(python3 -c "import json; d=json.load(open('$ROOT/results/grade_progress.json')); print(len(d['failed']))")
    check "grades" ok "${GRADE_DONE} completed, ${GRADE_FAIL} failed"
else
    check "grades" warn "grade_progress.json not found"
    GRADE_DONE=0
    GRADE_FAIL=0
fi

# Recent activity
RECENT_SOL=$(find "$ROOT/results/solutions" -name "*.json" -mmin -5 2>/dev/null | wc -l | tr -d ' ')
RECENT_GRADE=$(find "$ROOT/results/grades" -name "*.json" -mmin -5 2>/dev/null | wc -l | tr -d ' ')
if [ "$RECENT_SOL" -gt 0 ] || [ "$RECENT_GRADE" -gt 0 ]; then
    check "recent activity" ok "${RECENT_SOL} solutions, ${RECENT_GRADE} grades in last 5 min"
else
    check "recent activity" warn "no files written in last 5 minutes"
fi
echo

# --- 3. Errors ---
echo -e "${BOLD}Errors${RESET}"
if [ "$SOL_FAIL" -gt 0 ]; then
    check "solution errors" fail "${SOL_FAIL} failed solutions"
else
    check "solution errors" ok "none"
fi

if [ "$GRADE_FAIL" -gt 0 ]; then
    check "grade errors" fail "${GRADE_FAIL} failed grades"
else
    check "grade errors" ok "none"
fi

# Check for ERROR in recent logs (search only progress files and recent solutions)
ERROR_LOGS=0
if [ -f "$ROOT/results/eval_progress.json" ]; then
    ERROR_LOGS=$((ERROR_LOGS + $(python3 -c "import json; d=json.load(open('$ROOT/results/eval_progress.json')); print(len(d.get('failed',[])))" 2>/dev/null || echo 0)))
fi
if [ -f "$ROOT/results/grade_progress.json" ]; then
    ERROR_LOGS=$((ERROR_LOGS + $(python3 -c "import json; d=json.load(open('$ROOT/results/grade_progress.json')); print(len(d.get('failed',[])))" 2>/dev/null || echo 0)))
fi
if [ "$ERROR_LOGS" -gt 0 ]; then
    check "error in logs" warn "${ERROR_LOGS} files contain error keywords"
else
    check "error in logs" ok "clean"
fi
echo

# --- 4. Disk space ---
echo -e "${BOLD}Disk Space${RESET}"
DISK_FREE=$(df -h "$ROOT" | tail -1 | awk '{print $4}')
DISK_PCT=$(df -h "$ROOT" | tail -1 | awk '{print $5}' | tr -d '%')
if [ "$DISK_PCT" -lt 80 ]; then
    check "disk free" ok "${DISK_FREE} available (${DISK_PCT}% used)"
elif [ "$DISK_PCT" -lt 90 ]; then
    check "disk free" warn "${DISK_FREE} available (${DISK_PCT}% used)"
else
    check "disk free" fail "${DISK_FREE} available (${DISK_PCT}% used) — LOW"
fi

RESULTS_SIZE=$(du -sh "$ROOT/results" 2>/dev/null | cut -f1)
check "results size" ok "${RESULTS_SIZE}"
echo

# --- 5. Network ---
echo -e "${BOLD}Network${RESET}"
if command -v curl &>/dev/null; then
    HTTP_CODE=$(curl -o /dev/null -s -w "%{http_code}" --connect-timeout 5 https://opencode.ai 2>/dev/null || echo "000")
    if [ "$HTTP_CODE" = "200" ] || [ "$HTTP_CODE" = "301" ] || [ "$HTTP_CODE" = "302" ]; then
        check "opencode.ai" ok "reachable (HTTP ${HTTP_CODE})"
    elif [ "$HTTP_CODE" = "000" ]; then
        check "opencode.ai" fail "unreachable (connection failed)"
    else
        check "opencode.ai" warn "returned HTTP ${HTTP_CODE}"
    fi

    # Latency
    LATENCY=$(curl -o /dev/null -s -w "%{time_total}" --connect-timeout 5 https://opencode.ai 2>/dev/null || echo "N/A")
    if [ "$LATENCY" != "N/A" ]; then
        LATENCY_MS=$(echo "$LATENCY * 1000" | bc 2>/dev/null || echo "$LATENCY")
        check "latency" ok "${LATENCY_MS}ms total"
    fi
else
    check "opencode.ai" warn "curl not installed"
fi

# DNS
if command -v dig &>/dev/null; then
    DNS_TIME=$(dig opencode.ai +short 2>/dev/null | tail -1)
    check "DNS resolve" ok "$DNS_TIME"
fi
echo

# --- 6. OpenCode CLI ---
echo -e "${BOLD}OpenCode CLI${RESET}"
if command -v opencode &>/dev/null; then
    OC_VERSION=$(opencode --version 2>/dev/null || echo "unknown")
    check "opencode" ok "installed (${OC_VERSION})"
else
    check "opencode" fail "not found in PATH"
fi
echo

# --- Summary ---
echo -e "${BOLD}${CYAN}═══════════════════════════════════════════════${RESET}"
TOTAL=$((PASS + WARN + FAIL))
echo -e "  ${GREEN}✓ ${PASS} passed${RESET}  ${YELLOW}⚠ ${WARN} warnings${RESET}  ${RED}✗ ${FAIL} failed${RESET}  (${TOTAL} total)"
echo -e "${BOLD}${CYAN}═══════════════════════════════════════════════${RESET}"

# Exit code: 1 if any failures, 2 if any warnings, 0 if all pass
if [ "$FAIL" -gt 0 ]; then
    exit 1
elif [ "$WARN" -gt 0 ]; then
    exit 2
else
    exit 0
fi

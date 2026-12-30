#!/usr/bin/env bash
# Run every factory gate and record a real CLI smoke flow.
# Evidence goes in factory-evidence/ (gitignored). Exit nonzero on any failure.
#
# Recording: when `script` and `ffmpeg` are on PATH, the smoke flow is captured
# with util-linux `script` and rendered to factory-evidence/smoke.mp4 by
# scripts/render_terminal_mp4.py. Keep the mp4 under about 10 MB.
# This script is for Unix hosts. Windows CI is issue #1; do not require it there.
set -u

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

OUT="${1:-factory-evidence}"
mkdir -p "$OUT"

if [[ -x "$ROOT/.venv/bin/python" ]]; then
  PY="$ROOT/.venv/bin/python"
  export PATH="$ROOT/.venv/bin:$PATH"
else
  PY="${PYTHON:-python3}"
fi

fail() {
  echo "factory_check: $*" >&2
  exit 1
}

run_gate() {
  local name="$1"
  shift
  echo "== $name =="
  if ! "$@" >"$OUT/${name}.txt" 2>&1; then
    cat "$OUT/${name}.txt" >&2
    fail "$name failed"
  fi
  tail -n 3 "$OUT/${name}.txt"
}

run_gate pytest "$PY" -m pytest -q -rs --cov=agentdream --cov-report=term-missing
run_gate ruff ruff check src tests examples
run_gate mypy mypy
run_gate mypy310 mypy --python-version 3.10
run_gate verify_helpers "$ROOT/scripts/verify_helpers_check.sh"

echo "== cli smoke =="
WORK="$(mktemp -d "${TMPDIR:-/tmp}/agentdream-smoke.XXXXXX")"
SMOKE_LOG="$OUT/smoke.log"
SMOKE_TYPESCRIPT="$OUT/smoke.typescript"
SMOKE_SCRIPT="$OUT/smoke_flow.sh"

cat >"$SMOKE_SCRIPT" <<EOF
#!/usr/bin/env bash
set -euo pipefail
export PATH="$PATH"
export AGENTDREAM_HOME="$WORK/home"
cd "$WORK"
agentdream --version
agentdream demo --dir "$WORK/demo"
cd "$WORK/demo"
JOB=\$(ls .agentdream/jobs | head -n 1)
JOBS="$WORK/demo/.agentdream/jobs"
agentdream show "\$JOB" --jobs-dir "\$JOBS"
agentdream accept "\$JOB" --jobs-dir "\$JOBS" --only correct-2ec6281c
grep -q "south of the gym" memory/MEMORY.md
agentdream restore "\$JOB" --jobs-dir "\$JOBS"
grep -q "north of the gym" memory/MEMORY.md
echo "smoke flow ok: \$JOB"
EOF
chmod +x "$SMOKE_SCRIPT"

if command -v script >/dev/null 2>&1; then
  if ! script -q -e -c "$SMOKE_SCRIPT" "$SMOKE_TYPESCRIPT" >"$SMOKE_LOG" 2>&1; then
    cat "$SMOKE_LOG" >&2
    fail "CLI smoke flow failed"
  fi
else
  if ! "$SMOKE_SCRIPT" >"$SMOKE_LOG" 2>&1; then
    cat "$SMOKE_LOG" >&2
    fail "CLI smoke flow failed"
  fi
fi
cat "$SMOKE_LOG"
grep -q "smoke flow ok" "$SMOKE_LOG" || fail "CLI smoke flow did not finish"

if command -v ffmpeg >/dev/null 2>&1; then
  echo "== record mp4 =="
  SRC="$SMOKE_TYPESCRIPT"
  [[ -f "$SRC" ]] || SRC="$SMOKE_LOG"
  if ! "$PY" "$ROOT/scripts/render_terminal_mp4.py" "$SRC" "$OUT/smoke.mp4" >"$OUT/record.txt" 2>&1; then
    cat "$OUT/record.txt" >&2
    fail "mp4 recording failed"
  fi
  cat "$OUT/record.txt"
  [[ -f "$OUT/smoke.mp4" ]] || fail "smoke.mp4 missing"
else
  echo "ffmpeg not found; skipped mp4. Install ffmpeg to record a watchable video." | tee "$OUT/record.txt"
fi

echo "== cli fuzz =="
if ! "$PY" "$ROOT/scripts/cli_fuzz.py" --seconds 20 --out "$OUT/fuzz" >"$OUT/fuzz.txt" 2>&1; then
  cat "$OUT/fuzz.txt" >&2
  fail "cli fuzz failed"
fi
cat "$OUT/fuzz.txt"

rm -rf "$WORK"
echo "all gates passed"
echo "evidence: $OUT"

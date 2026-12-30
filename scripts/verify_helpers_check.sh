#!/usr/bin/env bash
# Fail if verify-agentdream helpers hide launch vars from child processes
# or overwrite evidence from two drives in the same second.
# Also fail if two launches in the same second share one evidence directory.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

if [[ -x "$ROOT/.venv/bin/python" ]]; then
  PY="$ROOT/.venv/bin/python"
  export PATH="$ROOT/.venv/bin:$PATH"
else
  PY="${PYTHON:-python3}"
fi

fail() {
  echo "verify_helpers_check: $*" >&2
  exit 1
}

LAUNCH="$ROOT/.cursor/skills/verify-agentdream/scripts/launch.sh"
DRIVE="$ROOT/.cursor/skills/verify-agentdream/scripts/drive.sh"
CLEANUP="$ROOT/.cursor/skills/verify-agentdream/scripts/cleanup.sh"
ENV_FILE="$ROOT/factory-evidence/verify-latest.env"

"$CLEANUP" >/dev/null 2>&1 || true
unset VERIFY_ROOT VERIFY_WORK VERIFY_EVIDENCE VERIFY_STAMP AGENTDREAM_HOME

"$LAUNCH" >/dev/null
# shellcheck disable=SC1090
source "$ENV_FILE"

"$PY" -c 'import os; print(os.environ["VERIFY_WORK"])' >/dev/null \
  || fail "after launch and source, child processes cannot read VERIFY_WORK. Export the vars in factory-evidence/verify-latest.env."

"$PY" -c 'import os; print(os.environ["AGENTDREAM_HOME"])' >/dev/null \
  || fail "after launch and source, child processes cannot read AGENTDREAM_HOME. Export the vars in factory-evidence/verify-latest.env."

FIRST_EVIDENCE="$VERIFY_EVIDENCE"
[[ -d "$FIRST_EVIDENCE" ]] || fail "launch did not create VERIFY_EVIDENCE"

"$DRIVE" -- agentdream --version >/dev/null
"$DRIVE" -- agentdream list --jobs-dir "$VERIFY_WORK/empty-jobs" >/dev/null

mapfile -t metas < <(find "$VERIFY_EVIDENCE" -maxdepth 1 -name 'drive-*.meta' | sort)
if [[ "${#metas[@]}" -lt 2 ]]; then
  fail "two drive.sh calls left ${#metas[@]} drive-*.meta file(s). Give each drive a unique evidence name, not a one-second timestamp."
fi

commands="$(cat "${metas[@]}")"
echo "$commands" | grep -q 'agentdream --version' \
  || fail "drive evidence lost the --version command"
echo "$commands" | grep -q 'agentdream list' \
  || fail "drive evidence lost the list command"

"$CLEANUP" >/dev/null
[[ -d "$FIRST_EVIDENCE" ]] || fail "cleanup removed evidence $FIRST_EVIDENCE"

unset VERIFY_ROOT VERIFY_WORK VERIFY_EVIDENCE VERIFY_STAMP AGENTDREAM_HOME
"$LAUNCH" >/dev/null
# shellcheck disable=SC1090
source "$ENV_FILE"
SECOND_EVIDENCE="$VERIFY_EVIDENCE"
if [[ "$FIRST_EVIDENCE" == "$SECOND_EVIDENCE" ]]; then
  fail "two launches reused evidence directory $FIRST_EVIDENCE. Give each launch a unique evidence directory."
fi
"$CLEANUP" >/dev/null
[[ -d "$FIRST_EVIDENCE" && -d "$SECOND_EVIDENCE" ]] \
  || fail "cleanup removed a launch evidence directory"

echo "verify_helpers_check: ok"

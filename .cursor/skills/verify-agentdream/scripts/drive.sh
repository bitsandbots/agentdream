#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../../../.." && pwd)"
ENV_FILE="$ROOT/factory-evidence/verify-latest.env"
if [[ ! -f "$ENV_FILE" ]]; then
  echo "drive: launch first" >&2
  exit 1
fi
# shellcheck disable=SC1090
source "$ENV_FILE"
if [[ "${1:-}" == "--" ]]; then
  shift
fi
if [[ "$#" -eq 0 ]]; then
  echo "drive: pass a command after --" >&2
  exit 1
fi
mkdir -p "$VERIFY_EVIDENCE"
BASE="$(mktemp "$VERIFY_EVIDENCE/drive-XXXXXX")"
rm -f "$BASE"
export AGENTDREAM_HOME
export VERIFY_WORK
export VERIFY_EVIDENCE
export PATH
cd "$VERIFY_WORK"
set +e
"$@" >"$BASE.stdout" 2>"$BASE.stderr"
code=$?
set -e
{
  echo "command: $*"
  echo "cwd: $VERIFY_WORK"
  echo "exit: $code"
} >"$BASE.meta"
echo "drive: exit $code"
echo "drive: stdout $BASE.stdout"
echo "drive: stderr $BASE.stderr"
exit "$code"

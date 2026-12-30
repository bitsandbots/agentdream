#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../../../.." && pwd)"
cd "$ROOT"
STAMP="$(date -u +%Y%m%dT%H%M%SZ)"
WORK="$(mktemp -d "${TMPDIR:-/tmp}/agentdream-verify.XXXXXX")"
EVIDENCE="$ROOT/factory-evidence/verify-$STAMP"
mkdir -p "$EVIDENCE" "$WORK/home"
ENV_FILE="$ROOT/factory-evidence/verify-latest.env"
mkdir -p "$ROOT/factory-evidence"
cat >"$ENV_FILE" <<EOF
VERIFY_ROOT=$ROOT
VERIFY_WORK=$WORK
VERIFY_EVIDENCE=$EVIDENCE
VERIFY_STAMP=$STAMP
AGENTDREAM_HOME=$WORK/home
EOF
{
  echo "launched $STAMP"
  echo "work $WORK"
  echo "evidence $EVIDENCE"
  if command -v agentdream >/dev/null 2>&1; then
    agentdream --version
  else
    echo "agentdream is not on PATH" >&2
    exit 1
  fi
} | tee "$EVIDENCE/launch.txt"
echo "source $ENV_FILE"

#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../../../.." && pwd)"
cd "$ROOT"
STAMP="$(date -u +%Y%m%dT%H%M%SZ)"
WORK="$(mktemp -d "${TMPDIR:-/tmp}/agentdream-verify.XXXXXX")"
mkdir -p "$ROOT/factory-evidence"
EVIDENCE="$(mktemp -d "$ROOT/factory-evidence/verify-${STAMP}.XXXXXX")"
mkdir -p "$WORK/home"
ENV_FILE="$ROOT/factory-evidence/verify-latest.env"
cat >"$ENV_FILE" <<EOF
export VERIFY_ROOT=$ROOT
export VERIFY_WORK=$WORK
export VERIFY_EVIDENCE=$EVIDENCE
export VERIFY_STAMP=$STAMP
export AGENTDREAM_HOME=$WORK/home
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

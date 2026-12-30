#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../../../.." && pwd)"
ENV_FILE="$ROOT/factory-evidence/verify-latest.env"
if [[ ! -f "$ENV_FILE" ]]; then
  echo "doctor: launch first; missing $ENV_FILE" >&2
  exit 1
fi
# shellcheck disable=SC1090
source "$ENV_FILE"
fail=0
if ! command -v agentdream >/dev/null 2>&1; then
  echo "doctor: agentdream not on PATH" >&2
  fail=1
fi
if ! version="$(agentdream --version 2>/dev/null)"; then
  echo "doctor: agentdream --version failed" >&2
  fail=1
else
  echo "doctor: $version"
fi
if [[ ! -d "${VERIFY_WORK:-}" ]]; then
  echo "doctor: work directory missing: ${VERIFY_WORK:-}" >&2
  fail=1
fi
if [[ "${AGENTDREAM_HOME:-}" != "${VERIFY_WORK:-}/home" ]]; then
  echo "doctor: AGENTDREAM_HOME is not inside the verify work directory" >&2
  fail=1
fi
if [[ ! -d "${VERIFY_EVIDENCE:-}" ]]; then
  echo "doctor: evidence directory missing: ${VERIFY_EVIDENCE:-}" >&2
  fail=1
fi
if [[ "$fail" -ne 0 ]]; then
  exit 1
fi
echo "doctor: ok"
echo "doctor: work $VERIFY_WORK"
echo "doctor: evidence $VERIFY_EVIDENCE"

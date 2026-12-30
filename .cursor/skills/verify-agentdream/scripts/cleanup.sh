#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../../../.." && pwd)"
ENV_FILE="$ROOT/factory-evidence/verify-latest.env"
if [[ ! -f "$ENV_FILE" ]]; then
  echo "cleanup: nothing to clean"
  exit 0
fi
# shellcheck disable=SC1090
source "$ENV_FILE"
if [[ -n "${VERIFY_MCP_PID:-}" ]] && kill -0 "$VERIFY_MCP_PID" 2>/dev/null; then
  kill "$VERIFY_MCP_PID" || true
fi
if [[ -n "${VERIFY_HTTP_PID:-}" ]] && kill -0 "$VERIFY_HTTP_PID" 2>/dev/null; then
  kill "$VERIFY_HTTP_PID" || true
fi
if [[ -n "${VERIFY_WORK:-}" && -d "$VERIFY_WORK" ]]; then
  rm -rf "$VERIFY_WORK"
fi
if [[ -d "${VERIFY_EVIDENCE:-}" ]]; then
  echo "cleanup: kept evidence $VERIFY_EVIDENCE"
  ls -la "$VERIFY_EVIDENCE"
else
  echo "cleanup: evidence directory missing" >&2
  exit 1
fi

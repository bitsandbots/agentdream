# serve-mcp

`agentdream serve-mcp` runs a stdio MCP server. Tools: `dream`, `dream_status`, `accept`, `discard`, `list_dreams`, `show_report`.

## Sub-features

- `mcp-initialize` answers `initialize` with protocol version `2025-06-18`.
- `mcp-tools` lists six tools.
- `mcp-dream` runs a dry-run dream through `tools/call`.
- `mcp-bad-json` returns parse error `-32700`.

## How to get to it (user POV)

- Run `agentdream serve-mcp`.
- Point an MCP client at that command.

## Driving it with agentdream CLI

Preconditions:

- Copy example memory and sessions into `$VERIFY_WORK/mcp/`.
- `AGENTDREAM_HOME` is the verify home.

- **Stdio session.** Write newline-delimited JSON-RPC to the process stdin: `initialize`, `notifications/initialized`, `tools/list`, then `tools/call` for `dream` with the copied memory and sessions. Close stdin. Exit code `0`. The `tools/list` result contains six tools. The dream result status is `completed`.
- **Bad JSON.** Send `not json` after the requests. The last response error code is `-32700`.
- **Proof.** Save stdin, stdout, and stderr under the evidence directory.

Example driver:

```bash
python3 - <<'PY'
import json, os, subprocess
from pathlib import Path
work = Path(os.environ["VERIFY_WORK"]) / "mcp"
reqs = [
    {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18"}},
    {"jsonrpc": "2.0", "method": "notifications/initialized"},
    {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
]
stdin = "\n".join(json.dumps(r) for r in reqs) + "\n"
r = subprocess.run(["agentdream", "serve-mcp"], input=stdin, capture_output=True, text=True, timeout=30)
print(r.stdout)
raise SystemExit(r.returncode)
PY
```

## Gotchas

- The server speaks newline-delimited JSON-RPC, not Content-Length frames.
- Closing stdin ends the process. Do not leave `serve-mcp` running after the proof.

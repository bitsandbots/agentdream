---
name: verify-agentdream
description: Drive the agentdream CLI the way a user does, capture terminal evidence, and keep that evidence after cleanup. Use when verifying a CLI, API, MCP, hook, or site change in this repo.
---

# Verify agentdream

Primary surface: the `agentdream` CLI. Also drive the Python API `dream()`, the MCP stdio server, and `site/` with Playwright. There is no review web page until issue #17 lands.

Read [features/README.md](features/README.md) before driving. Use the matching feature file as the recipe. A proof that only runs `demo` is incomplete when the change touches another mapped action.

## Launch

From the repo root:

```bash
python3 -m venv .venv
.venv/bin/pip install -e ".[dev]"
.venv/bin/pip install "git+https://github.com/systemagents-ai/stancelog"
export PATH="$PWD/.venv/bin:$PATH"
.cursor/skills/verify-agentdream/scripts/launch.sh
```

`launch.sh` creates a fresh work directory, sets `AGENTDREAM_HOME` inside it, and writes exported paths to `factory-evidence/verify-latest.env`. Source that file before any recipe. Child processes such as Python then see `VERIFY_WORK`. Ready means `agentdream --version` prints `agentdream` and a version, and `agentdream demo --help` exits 0.

Each drive is a short-lived CLI process. There is no server to keep alive, except `serve-mcp` and `schedule` without `--once`. Start those only for their feature files, and stop the process you started.

Teardown is Cleanup below. Launch does not delete `factory-evidence/`.

## Doctor

```bash
.cursor/skills/verify-agentdream/scripts/doctor.sh
```

Doctor is read-only. It checks that `agentdream` is on `PATH`, `--version` works, the work directory from launch still exists, and `AGENTDREAM_HOME` points inside that directory. Run it before the first drive, after any failed drive, and whenever a result looks wrong.

## Drive

```bash
.cursor/skills/verify-agentdream/scripts/drive.sh -- agentdream demo --dir "$VERIFY_WORK/demo"
```

`drive.sh` runs one command in the isolated work directory, records stdout, stderr, and the exit code under a unique name in the current evidence directory, and returns the command's exit code. Two drives in the same second keep both proofs.

Isolate every run. Do not point `--jobs-dir` or `--memory` at a developer's real store. Set `AGENTDREAM_HOME` to the launch work directory so jobs do not leak into `./.agentdream`.

For the site:

```bash
python3 -m http.server 8765 --directory site
```

Then drive `http://127.0.0.1:8765/` with Playwright. Stop the server you started. Do not use Playwright for CLI commands.

## Evidence

Evidence lives in `factory-evidence/verify-<utc-timestamp>.<unique>/`. Launch writes that path into `factory-evidence/verify-latest.env` as `VERIFY_EVIDENCE`.

Capture:

- the command, stdout, stderr, and exit code
- hashes of the input store before and after a dry run
- the store bytes after accept and after restore when the change touches review
- a terminal typescript or `factory-evidence/smoke.mp4` from `scripts/factory_check.sh` when the change is user-visible on the CLI

Proof standards:

- Drive the real CLI, API, MCP process, or site. Do not call internal setters.
- Capture the action and the resulting state. A success line alone is not proof.
- A dry-run `dream` must leave the input store hash unchanged. Confirm by hashing, not by trusting the word "dry".
- `accept` then `restore` must return the original store bytes.

`scripts/factory_check.sh` is the repo gate. It runs pytest with coverage, ruff, mypy, `scripts/verify_helpers_check.sh`, a recorded CLI smoke flow, and the CLI fuzzer.

## Cleanup

```bash
.cursor/skills/verify-agentdream/scripts/cleanup.sh
```

Cleanup removes the work directory and any MCP or HTTP server this run started. It never deletes `factory-evidence/`. After cleanup, confirm the evidence directory still exists.

Never kill by process name. Kill only PIDs this run recorded.

## Helpers

All helpers are executable. Source `factory-evidence/verify-latest.env` after launch to export `VERIFY_WORK`, `VERIFY_EVIDENCE`, and `AGENTDREAM_HOME` into the current shell and its child processes.

| Helper | Invocation |
|---|---|
| Launch | `.cursor/skills/verify-agentdream/scripts/launch.sh` |
| Doctor | `.cursor/skills/verify-agentdream/scripts/doctor.sh` |
| Drive | `.cursor/skills/verify-agentdream/scripts/drive.sh -- agentdream --version` |
| Cleanup | `.cursor/skills/verify-agentdream/scripts/cleanup.sh` |

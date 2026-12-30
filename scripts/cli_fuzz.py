#!/usr/bin/env python3
"""Time-boxed CLI fuzzer for agentdream.

Properties, confirmed against the CLI on 0.2.0:
- A run exits 0, 1, or 2 and prints no traceback.
- A dry-run dream leaves the input store bytes unchanged.
- accept followed by restore returns the original store bytes.

Usage:
  python scripts/cli_fuzz.py [--seconds 20] [--seed 7] [--out factory-evidence/fuzz]
"""

from __future__ import annotations

import argparse
import hashlib
import os
import random
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COMMANDS = [
    "demo",
    "dream",
    "check",
    "status",
    "list",
    "show",
    "accept",
    "pending",
    "discard",
    "restore",
    "cancel",
    "schedule",
    "config",
    "hook",
    "benchmark",
]
FLAGS = [
    "--json",
    "--full",
    "--apply",
    "--force",
    "--include-insights",
    "--once",
    "--diff",
    "--dismiss",
]


def agentdream_bin() -> list[str]:
    venv = ROOT / ".venv" / "bin" / "agentdream"
    if venv.is_file():
        return [str(venv)]
    found = shutil.which("agentdream")
    if found:
        return [found]
    return [sys.executable, "-m", "agentdream"]


def tree_digest(path: Path) -> str:
    digest = hashlib.sha256()
    files = [path] if path.is_file() else sorted(p for p in path.rglob("*") if p.is_file())
    for file in files:
        digest.update(file.relative_to(path if path.is_dir() else file.parent).as_posix().encode())
        digest.update(file.read_bytes())
    return digest.hexdigest()


def run(argv: list[str], cwd: Path, env: dict[str, str], timeout: float = 8.0) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        argv,
        cwd=cwd,
        env=env,
        capture_output=True,
        text=True,
        timeout=timeout,
        stdin=subprocess.DEVNULL,
    )


def write_store(root: Path) -> tuple[Path, Path]:
    memory = root / "memory"
    sessions = root / "sessions"
    memory.mkdir()
    sessions.mkdir()
    (memory / "MEMORY.md").write_text(
        "- Use pytest.\n- The API server listens on port 8080.\n",
        encoding="utf-8",
    )
    (sessions / "1.jsonl").write_text('{"role":"user","content":"Use pytest."}\n', encoding="utf-8")
    return memory, sessions


def check_no_crash(proc: subprocess.CompletedProcess[str], argv: list[str]) -> str | None:
    text = (proc.stdout or "") + (proc.stderr or "")
    if proc.returncode not in (0, 1, 2):
        return f"exit {proc.returncode} for {argv!r}"
    if "Traceback (most recent call last)" in text:
        return f"traceback for {argv!r}: {text[-300:]}"
    return None


def property_round_trip(ad: list[str], work: Path, env: dict[str, str]) -> str | None:
    memory, sessions = write_store(work)
    before = tree_digest(memory)
    dream = run(
        ad + ["dream", "--memory", str(memory), "--sessions", str(sessions), "--jobs-dir", str(work / "jobs")],
        work,
        env,
        timeout=20,
    )
    crash = check_no_crash(dream, ["dream"])
    if crash:
        return crash
    if dream.returncode != 0:
        return f"dream failed: {dream.stderr or dream.stdout}"
    if tree_digest(memory) != before:
        return "dry-run dream changed the input store"
    job_id = None
    for line in (dream.stdout or "").splitlines():
        if line.startswith("job "):
            job_id = line.split()[1].rstrip(":")
            break
    if not job_id:
        return f"could not parse job id from: {dream.stdout}"
    accept = run(ad + ["accept", job_id, "--jobs-dir", str(work / "jobs")], work, env, timeout=20)
    crash = check_no_crash(accept, ["accept", job_id])
    if crash:
        return crash
    if accept.returncode != 0:
        return f"accept failed: {accept.stderr or accept.stdout}"
    restore = run(ad + ["restore", job_id, "--jobs-dir", str(work / "jobs")], work, env, timeout=20)
    crash = check_no_crash(restore, ["restore", job_id])
    if crash:
        return crash
    if restore.returncode != 0:
        return f"restore failed: {restore.stderr or restore.stdout}"
    if tree_digest(memory) != before:
        return "accept followed by restore did not return the original store bytes"
    return None


def random_argv(ad: list[str], work: Path, rng: random.Random) -> list[str]:
    memory, sessions = write_store(work)
    cmd = rng.choice(COMMANDS)
    argv = ad + [cmd]
    if cmd in ("dream", "check", "schedule"):
        if rng.random() < 0.75:
            argv += ["--memory", str(memory if rng.random() < 0.8 else work / "missing")]
        if cmd != "check" and rng.random() < 0.75:
            argv += ["--sessions", str(sessions)]
        if cmd == "schedule":
            argv.append("--once")
            if rng.random() < 0.5:
                argv += ["--every", rng.choice(["1s", "nope", "30m"])]
    if cmd in ("show", "accept", "discard", "restore", "cancel"):
        argv.append(rng.choice(["no-such-job", "dream-x"]))
    if cmd == "demo":
        argv += ["--dir", str(work / "demo")]
    if cmd == "benchmark":
        argv += ["--facts", "1"]
    if cmd == "hook":
        pass
    if rng.random() < 0.4:
        argv.append(rng.choice(FLAGS))
    if rng.random() < 0.4:
        argv += ["--jobs-dir", str(work / "jobs")]
    if rng.random() < 0.15:
        argv.append(rng.choice(["--not-a-flag", ""]))
    return argv


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seconds", type=float, default=20.0)
    parser.add_argument("--seed", type=int, default=7)
    parser.add_argument("--out", type=Path, default=ROOT / "factory-evidence" / "fuzz")
    args = parser.parse_args()

    args.out.mkdir(parents=True, exist_ok=True)
    log_path = args.out / "fuzz.log"
    ad = agentdream_bin()
    rng = random.Random(args.seed)
    deadline = time.monotonic() + args.seconds
    failures: list[str] = []
    runs = 0

    with tempfile.TemporaryDirectory(prefix="agentdream-fuzz-") as tmp:
        base = Path(tmp)
        env = os.environ.copy()
        env["AGENTDREAM_HOME"] = str(base / "home")
        env.pop("ANTHROPIC_API_KEY", None)
        env.pop("OPENAI_API_KEY", None)

        prop_dir = base / "properties"
        prop_dir.mkdir()
        prop_error = property_round_trip(ad, prop_dir, env)
        if prop_error:
            failures.append(prop_error)

        while time.monotonic() < deadline:
            runs += 1
            work = base / f"r{runs}"
            work.mkdir()
            argv = random_argv(ad, work, rng)
            try:
                proc = run(argv, work, env)
            except subprocess.TimeoutExpired:
                failures.append(f"timeout: {argv!r}")
                continue
            error = check_no_crash(proc, argv)
            if error:
                failures.append(error)

    lines = [
        f"seed={args.seed} seconds={args.seconds} runs={runs} failures={len(failures)}",
        *failures,
    ]
    log_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(lines[0])
    for failure in failures:
        print(failure, file=sys.stderr)
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())

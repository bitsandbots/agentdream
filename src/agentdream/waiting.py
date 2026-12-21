"""Staged changes that still wait for a review, read straight from the jobs folder.

This runs at the start of every Claude Code session, so it reads the small JSON files itself, changes
nothing (``DreamJob.load`` may mark a dead job failed) and hashes each store once."""

from __future__ import annotations

import json
import os
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .util import hash_path

_LABELS = (("correct", "correction"), ("contradiction", "reversed preference"), ("replace", "replacement"),
           ("merge", "merge"), ("insight", "insight"))


@dataclass
class Waiting:
    job_id: str
    review: str
    memory: str
    operations: list[dict[str, str]]  # id, type, summary

    def to_dict(self) -> dict[str, Any]:
        return self.__dict__.copy()


def _read(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def waiting(jobs_dir: str | os.PathLike[str]) -> list[Waiting]:
    """Completed jobs, newest first, with operations nobody applied, discarded or dismissed, whose store
    is still the one they were made for. An operation staged by several jobs is listed for the newest."""
    jd = Path(jobs_dir)
    if not jd.is_dir():
        return []
    hashes: dict[str, str] = {}
    seen: set[str] = set()
    jobs = []
    for d in jd.iterdir():
        job = _read(d / "job.json")
        if isinstance(job, dict) and job.get("status") == "completed" and not job.get("dismissed"):
            jobs.append((job.get("created_ns") or 0, d, job))
    jobs.sort(key=lambda j: (j[0], j[1].name), reverse=True)
    out = []
    for _, d, job in jobs:
        review = job.get("review")
        if review in ("pending", "restored"):
            store, expected = str((job.get("config") or {}).get("memory") or ""), job.get("input_hash")
        elif review == "partially_accepted":
            store, expected = str(job.get("applied_to") or ""), job.get("applied_hash")
        else:
            continue
        store = store.removeprefix("stancelog:")
        if not store or not expected:
            continue
        if store not in hashes:
            try:
                hashes[store] = hash_path(store)
            except OSError:
                hashes[store] = ""
        if hashes[store] != expected:
            continue
        ops = _read(d / "operations.json")
        done = set(job.get("accepted_ops") or []) if review == "partially_accepted" else set()
        left = [{"id": str(o["id"]), "type": str(o.get("type")), "summary": str(o.get("summary") or "")}
                for o in (ops if isinstance(ops, list) else [])
                if isinstance(o, dict) and o.get("id") and (o.get("remove") or o.get("upsert"))
                and o["id"] not in done and o["id"] not in seen]
        if left:
            seen.update(o["id"] for o in left)
            out.append(Waiting(d.name, str(review), store, left))
    return out


def describe(items: list[Waiting]) -> str:
    """``"2 corrections and 1 insight are waiting for review"``, or "" when nothing is."""
    counts = Counter(o["type"] for w in items for o in w.operations)
    parts = [f"{counts[t]} {name}{'s' if counts[t] > 1 else ''}" for t, name in _LABELS if counts[t]]
    if not parts:
        return ""
    text = parts[0] if len(parts) == 1 else ", ".join(parts[:-1]) + " and " + parts[-1]
    return f"{text} {'is' if sum(counts.values()) == 1 else 'are'} waiting for review"

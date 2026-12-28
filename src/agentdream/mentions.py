"""Notes that no session has mentioned for a while, listed in the report for a person to look at.

A dream changes a note only when a transcript gives evidence. A note nobody mentions stays forever,
and may be stale. This counts, per note, the sessions since one last mentioned it. A dream usually
reads only the newest sessions, so the counts are kept between dreams in ``<jobs>/.mentions/`` (hashes,
counts and dates, never note text). Sessions are counted, not days: a project nobody opens does not age.

Not mentioned is not the same as unused: an agent can follow a note without a word about it. So this
never proposes an operation, and when in doubt a note counts as mentioned."""

from __future__ import annotations

import hashlib
import json
import re
from collections import defaultdict
from pathlib import Path
from typing import Any

from .context import DreamContext
from .models import MemoryEntry, Transcript
from .text import claims_in, fold, is_prose_note, normalize, split_sentences, strip_dates, strip_markup, token_set
from .util import atomic_write_json, now_iso, parse_timestamp

_SPAN = re.compile(r"(?<!`)`([^`\n]+)`(?!`)")
#: a name of two or more capitalised words
_NAME = re.compile(r"\b[A-Z][\w-]*(?: [A-Z][\w-]*)+")
#: session ids kept per note; a report says "200+" beyond it
_KEEP = 200
#: a note repeated word for word is looked up by this many first words; shorter notes are not looked for
_START = 4


def _digest(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8", "replace")).hexdigest()[:12]


def _state_path(ctx: DreamContext) -> Path | None:
    if ctx.jobs_dir is None or not ctx.config.memory:
        return None
    return ctx.jobs_dir / ".mentions" / f"{_digest(str(ctx.config.memory))}.json"


def _load(path: Path | None) -> dict[str, dict[str, Any]]:
    """note key -> {"unseen": [session, ...], "last": date or None}. Anything unreadable is a fresh start."""
    if path is None:
        return {}
    try:
        notes = json.loads(path.read_text(encoding="utf-8"))["notes"]
        return {k: {"unseen": [str(s) for s in v["unseen"]], "last": v.get("last")} for k, v in notes.items()}
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return {}


def _literals(content: str) -> list[str]:
    """Text that is a mention wherever it turns up: backticked paths, commands and names, and the first
    capitalised name in the note, which is usually what the note is about."""
    out = _SPAN.findall(content)
    plain = strip_markup(_SPAN.sub(" ", content)).strip()
    name = _NAME.search(plain)
    if name:
        words = name.group(0).split()
        # the capital that starts a sentence is not part of the name: "The Release Train", "Use Release Please"
        out.append(" ".join(words[1:] if name.start() == 0 and len(words) > 2 else words))
    return [t for t in (fold(x.strip()) for x in out) if len(t) >= 4]


def mentioned_in(ctx: DreamContext, contents: list[str]) -> list[set[int]]:
    """For each note, the indexes of the transcripts that mention it."""
    recs, index = ctx.sentences(), ctx.sentence_index()
    by_start: dict[tuple[str, ...], list[str]] = defaultdict(list)
    for n in sorted({normalize(c) for c in contents}):
        words = n.split()
        if len(words) >= _START:
            by_start[tuple(words[:_START])].append(n)
    texts: list[str] = []
    listings: set[tuple[int, int]] = set()
    for ti, t in enumerate(ctx.transcripts):
        kept = []
        for mi, m in enumerate(t.messages):
            # a message that repeats two or more notes word for word is a listing of the memory (a dream's
            # report, a pasted CLAUDE.md), which says nothing about whether the notes matter
            text = normalize(m.content)
            words = text.split()
            starts = {tuple(words[i:i + _START]) for i in range(len(words) - _START + 1)}
            if sum(n in text for start in starts & by_start.keys() for n in by_start[start]) >= 2:
                listings.add((ti, mi))
            else:
                kept.append(fold(m.content))
        texts.append("\n".join(kept))
    out = []
    for content in contents:
        positions: set[int] = set()
        for claim in claims_in(content):
            positions |= index.with_all(claim.subject_core)
        for sentence in split_sentences(content):
            toks = token_set(strip_dates(strip_markup(sentence)))
            need = max(min(3, len(toks)), (len(toks) + 1) // 2)
            if toks:
                positions |= {p for p, n in index.overlap_counts(toks).items() if n >= need}
        hits = {recs[p].t_index for p in positions if (recs[p].t_index, recs[p].m_index) not in listings}
        for literal in _literals(content):
            hits |= {i for i, text in enumerate(texts) if literal in text}
        out.append(hits)
    return out


def _counts_against(t: Transcript, entry: MemoryEntry) -> bool:
    """Whether a session that does not mention ``entry`` says anything: not when part of it was cut off,
    nor when it is older than the note."""
    if t.metadata.get("truncated_messages") or not t.messages:
        return False
    started, written = parse_timestamp(t.started_at), parse_timestamp(entry.updated_at or entry.created_at)
    return started is None or written is None or started >= written


def phase_mentions(ctx: DreamContext) -> None:
    """Update the counts and put the notes over ``unseen_sessions`` in ``ctx.stats["unseen"]``."""
    limit = ctx.config.unseen_sessions
    if not limit or ctx.redactor is None:
        return
    entries = [(e, text) for e in ctx.original_entries for text in [ctx.redactor.redact(e.content)]
               if is_prose_note(text)]
    path = _state_path(ctx)
    before = _load(path)
    sessions = [_digest(f"{t.source_path}\n{t.id}") for t in ctx.transcripts]
    hits = mentioned_in(ctx, [text for _e, text in entries]) if ctx.transcripts else [set() for _ in entries]
    keep = max(_KEEP, limit)
    changed = {i for op in ctx.ops for i in [*op.targets, *op.remove]}
    after: dict[str, dict[str, Any]] = {}
    unseen = []
    for (entry, text), found in zip(entries, hits, strict=True):
        key = _digest(normalize(text))
        old = before.get(key, {"unseen": [], "last": None})
        ids, last = list(old["unseen"]), old["last"]
        for i, t in enumerate(ctx.transcripts):  # oldest first
            if i in found:
                ids, last = [], (t.started_at or now_iso())[:10]
            elif sessions[i] not in ids and _counts_against(t, entry):
                ids.append(sessions[i])
        after[key] = {"unseen": ids[-keep:], "last": last}
        if len(ids) >= limit and entry.id not in changed:
            unseen.append({"id": entry.id, "content": text, "sessions": min(len(ids), keep),
                           "more": len(ids) >= keep, "last_mentioned": last})
    unseen.sort(key=lambda u: -u["sessions"])
    ctx.stats["unseen"] = {"after": limit, "notes": unseen,
                           "longest": max((len(v["unseen"]) for v in after.values()), default=0)}
    if path is not None:
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            atomic_write_json(path, {"version": 1, "notes": after})
        except OSError as exc:
            ctx.warn(f"could not save the mention counts: {exc}")


__all__ = ["mentioned_in", "phase_mentions"]

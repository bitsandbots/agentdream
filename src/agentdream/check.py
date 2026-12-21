"""``agentdream check``: a read-only report on a memory store. No transcripts, no model, nothing written.

Duplicates and conflicting values come from the same rules a dream uses. Paths and commands are checked
against the repository, and only when they are in backticks. The rule for those is to stay silent when
unsure (a path git ignores, a Makefile that includes others, a note saying the thing is gone): this
runs in CI, where a false alarm costs more than a miss."""

from __future__ import annotations

import json
import os
import re
import shlex
import subprocess
from collections.abc import Iterator
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

from .adapters import get_adapter
from .context import DreamConfig, DreamContext
from .engine.deterministic import consolidate
from .models import MemoryEntry
from .pipeline import make_redactor
from .text import claims_in, is_negated, measured_value, shorten, split_sentences

KINDS = {"duplicate": "Duplicate notes", "conflict": "Different values for the same subject",
         "path": "Paths not found", "command": "Commands with no target"}


@dataclass
class Finding:
    kind: str  # a key of KINDS
    message: str
    entries: list[str]
    notes: list[str]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class CheckResult:
    memory: str
    repo: str
    entries: int
    findings: list[Finding] = field(default_factory=list)

    @property
    def clean(self) -> bool:
        return not self.findings

    def to_dict(self) -> dict[str, Any]:
        return {**asdict(self), "clean": self.clean}

    def render(self) -> str:
        head = f"{self.memory}: {self.entries} note{'' if self.entries == 1 else 's'} checked against {self.repo}"
        if self.clean:
            return f"{head}\nnothing found\n"
        lines = [head]
        for kind, title in KINDS.items():
            group = [f for f in self.findings if f.kind == kind]
            if group:
                lines += ["", f"{title} ({len(group)})"]
            for f in group:
                lines.append(f"  {f.message}")
                lines += [f"    {i}: {shorten(n, 160)}" for i, n in zip(f.entries, f.notes, strict=True)]
        n = len(self.findings)
        return "\n".join([*lines, "", f"{n} finding{'' if n == 1 else 's'}; nothing was changed"]) + "\n"


def check(memory: str | os.PathLike[str], repo: str | os.PathLike[str] = ".", memory_format: str | None = None,
          config: DreamConfig | None = None) -> CheckResult:
    """Report duplicates, conflicting values, missing paths and dead commands in ``memory``."""
    root = Path(repo)
    if not root.is_dir():
        raise ValueError(f"repository {root} is not a directory")
    cfg = config or DreamConfig(memory=str(memory), sessions=[])
    entries = get_adapter(str(memory), memory_format).load()
    red = make_redactor(cfg)
    ctx = DreamContext(cfg)
    ctx.original_entries = entries
    ctx.entries = [_with(e, red.redact(e.content)) for e in entries]
    shown = {e.id: e.content for e in ctx.entries}
    result = CheckResult(str(memory), str(root), len(entries))

    repo_view = _Repo(root)
    ctx.entries = [e for e in ctx.entries if _is_note(e.content)]
    named = [f for e in ctx.entries for f in _references(e, repo_view)]
    ctx.entries = [e for e in ctx.entries if len(split_sentences(e.content)) <= 2]
    consolidate(ctx)
    for op in ctx.ops:
        ids = [t for t in dict.fromkeys(op.targets) if t in shown]
        kind = "duplicate" if op.type == "merge" else "conflict"
        if op.type == "replace" and not all(_states_a_value(shown[i]) for i in ids):
            continue
        text = (f"{len(ids)} notes say the same thing" if kind == "duplicate" else
                "opposite preferences" if op.type == "contradiction" else f"{len(ids)} notes give different values")
        result.findings.append(Finding(kind, text, ids, [shown[i] for i in ids]))
    result.findings += named
    order = list(KINDS)
    result.findings.sort(key=lambda f: order.index(f.kind))
    return result


def _is_note(text: str) -> bool:
    """Prose, as opposed to a table, a code block, an HTML comment, a bare link or the lead-in to a list."""
    t = text.strip()
    return bool(t) and not (t.startswith(("|", "```", "~~~", "<!--")) or "\n|" in t or t.endswith(":")
                            or re.fullmatch(r"!?\[[^\]]*\]\([^)]*\)", t))


def _states_a_value(text: str) -> bool:
    """"The port is 8080" does; "Token counts are estimates (about four characters per token)" explains.
    Two explanations with different words are not a conflict."""
    if measured_value(text):
        return True
    claims = claims_in(text)
    return bool(claims) and len(claims[0].value_tokens) <= 4


def _with(e: MemoryEntry, content: str) -> MemoryEntry:
    c = e.copy()
    c.content = content
    return c


# ------------------------------------------------------------------ what a note names

_FENCED = re.compile(r"(```|~~~).*?(?:\1|\Z)", re.S)
_SPAN = re.compile(r"(?<!`)`([^`\n]+)`(?!`)")
#: the note itself says the thing is absent, or is made by something: not finding it is expected
_ABSENT = re.compile(
    r"\b(?:remov\w+|delet\w+|renam\w+|moved|replac\w+|former\w*|used to|old|legacy|obsolete|missing|gone|without|"
    r"instead of|creat\w+|generat\w+|writ(?:e|es|ten)|output\w*|produc\w+|sav(?:e|es|ed)|if|e\.g|example|"
    r"optional\w*|gitignored?|ignored)\b", re.I)
_PATH = re.compile(r"\.{0,2}[\w.+-]*(?:/[\w.+@-]+)+/?|[\w.+-]+/")
_EXT = re.compile(r"\w[\w.+-]*\.[A-Za-z][A-Za-z0-9]{0,5}")
_PLACEHOLDER = re.compile(r"(?:^|/)(?:path|to|foo|bar|baz|your|my|some|example|xxx+)(?:/|$)|/{2,}|\.{3}", re.I)
_MIME = re.compile(r"(?:application|text|image|audio|video|multipart|font)/", re.I)


def _references(e: MemoryEntry, repo: _Repo) -> Iterator[Finding]:
    seen: set[str] = set()
    for sentence in split_sentences(_FENCED.sub(" ", e.content)):
        spans = [s.strip() for s in _SPAN.findall(sentence)]
        around = _SPAN.sub(" ", sentence)
        if not spans or is_negated(around) or _ABSENT.search(around):
            continue
        for span in spans:
            if span in seen:
                continue
            seen.add(span)
            problem = repo.dead_command(span)
            if problem:
                yield Finding("command", f"`{span}`: {problem}", [e.id], [e.content])
            elif " " not in span and repo.missing_path(span):
                yield Finding("path", f"`{span}`: not found", [e.id], [e.content])


# ------------------------------------------------------------------ the repository

_SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "__pycache__", ".tox", ".mypy_cache"}
_MAX_FILES = 200_000
_MAKEFILES = ("GNUmakefile", "makefile", "Makefile")
_RUNNERS = {"python", "python3", "bash", "sh", "zsh", "node", "ruby", "perl"}


class _Repo:
    def __init__(self, root: Path):
        self.root = root.resolve()
        self._tree: set[str] | None = None
        self._complete = True

    def tree(self) -> set[str]:
        """Every file and folder, as posix paths relative to the root (built on first use)."""
        if self._tree is None:
            self._tree = set()
            for base, dirs, files in os.walk(self.root):
                dirs[:] = [d for d in dirs if d not in _SKIP_DIRS]
                rel = Path(base).relative_to(self.root)
                self._tree.update((rel / n).as_posix() for n in (*dirs, *files))
                if len(self._tree) > _MAX_FILES:
                    self._complete = False
                    break
        return self._tree

    def named(self, *names: str) -> list[Path]:
        return [self.root / p for p in sorted(self.tree()) if p.rsplit("/", 1)[-1] in names]

    # -- paths
    def missing_path(self, text: str) -> bool:
        p = re.sub(r"(?::\d+(?:[-:]\d+)*|#[\w-]+)$", "", text)
        if not _PATH.fullmatch(p) or p.startswith(("/", "../", "..")) or _PLACEHOLDER.search(p) or _MIME.match(p):
            return False
        rel = p.removeprefix("./").rstrip("/")
        first, _, rest = rel.partition("/")
        if not rel or (rest and "." in first.lstrip(".")):  # example.com/docs
            return False
        # "origin/main", "owner/repo" and "and/or" look like paths too: want a trailing slash, a file
        # extension, or a first folder that is really there
        if not (p.endswith("/") or _EXT.fullmatch(rel.rsplit("/", 1)[-1]) or (self.root / first).is_dir()):
            return False
        if any(part.startswith(".") for part in rel.split("/")) and not self._exists(rel):
            return False  # ".cursor/mcp.json", "jobs/.locks/": per-user or runtime files, rarely committed
        return not self._exists(rel) and not self._ignored(p.removeprefix("./"))

    def _exists(self, rel: str) -> bool:
        if (self.root / rel).exists():
            return True
        # a path given from inside a package ("src/api.py" in packages/web) counts as found
        tail = "/" + rel
        return any(t.endswith(tail) for t in self.tree()) or not self._complete

    def _ignored(self, rel: str) -> bool:
        """Git ignores it (build output, local state): absent from a checkout by design."""
        try:
            done = subprocess.run(["git", "-C", str(self.root), "check-ignore", "-q", "--", rel],
                                  capture_output=True, timeout=10, check=False)
        except (OSError, subprocess.SubprocessError):
            return False
        return done.returncode == 0

    # -- commands
    def dead_command(self, text: str) -> str | None:
        """Why the command cannot run here, or None (it can, or that is not known)."""
        for part in re.split(r"&&|\|\||[;|]", text):
            try:
                words = shlex.split(part)
            except ValueError:
                return None
            while words and re.fullmatch(r"[A-Z_][A-Z0-9_]*=.*", words[0]):
                words.pop(0)
            if len(words) < 2:
                continue
            if words[0] == "cd":
                return None  # the rest runs somewhere else
            tool, args = words[0], words[1:]
            problem = None
            if tool == "make":
                problem = self._make(args)
            elif tool in ("npm", "pnpm", "yarn", "bun") and args[0] in ("run", "run-script", "test"):
                script = "test" if args[0] == "test" else next(iter(args[1:]), "")
                problem = self._script(script)
            elif tool in _RUNNERS and "/" in args[0] and _EXT.fullmatch(args[0].rsplit("/", 1)[-1]):
                problem = f"{args[0]} not found" if self.missing_path(args[0]) else None
            if problem:
                return problem
        return None

    def _make(self, args: list[str]) -> str | None:
        if any(a.startswith("-") for a in args):  # -C dir, -f file, -j 4
            return None
        targets = [a for a in args if "=" not in a]
        if not targets or not all(re.fullmatch(r"[\w./-]+", t) for t in targets):
            return None
        files = self.named(*_MAKEFILES)
        if not files:
            return "no Makefile found" if self._complete else None
        known: set[str] = set()
        for f in files:
            try:
                text = f.read_text(encoding="utf-8", errors="replace")
            except OSError:
                return None
            if re.search(r"^\s*-?s?include\b|\$[({]eval\b", text, re.M):
                return None  # targets may come from elsewhere
            for m in re.finditer(r"^([^\s#:=][^#:=\n]*?)\s*::?(?!=)", text, re.M):
                if "%" in m.group(1) or "$" in m.group(1):
                    return None
                known.update(m.group(1).split())
        dead = [t for t in targets if t not in known and not (self.root / t).exists()]
        return f"no target {', '.join(dead)} in the Makefile" if dead else None

    def _script(self, name: str) -> str | None:
        if not re.fullmatch(r"[\w:.-]+", name) or name.startswith("-"):
            return None
        files = self.named("package.json")
        if not files:
            return "no package.json found" if self._complete else None
        for f in files:
            try:
                data = json.loads(f.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                return None
            scripts = data.get("scripts") if isinstance(data, dict) else None
            if isinstance(scripts, dict) and name in scripts:
                return None
        return f"no script {name} in package.json"


__all__ = ["CheckResult", "Finding", "check"]

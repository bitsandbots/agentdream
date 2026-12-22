"""Replacing a stale value must not silently take the rest of the note with it."""


import pytest

from agentdream import accept, dream
from agentdream.review import policy_split
from agentdream.text import left_out

from conftest import write

SAFE = {"types": ["merge", "replace"], "min_confidence": 0.75}


def run(tmp_path, *notes, **kw):
    memory = write(tmp_path / "MEMORY.md", "".join(f"- {n}\n" for n in notes))
    session = write(tmp_path / "s.jsonl", '{"role": "user", "content": "unrelated chatter"}\n')
    return memory, dream(str(memory), [str(session)], jobs_dir=str(tmp_path / "jobs"), **kw)


@pytest.mark.parametrize("old, new, lost", [
    ("The queue worker runs on port 6000.", "The queue worker runs on port 7000.", False),
    ("The primary database is Postgres 14.", "The primary database is MySQL.", False),
    ("**Port**: the API uses `8080`. (2025-01-01)", "Port: the API uses 9090. (2026-01-01)", False),
    ("Cache entries expire after 5 minutes. Entries live in Redis.",
     "Cache entries expire after 9 minutes. The entries live in Redis.", False),
    ("The queue worker runs on port 6000. Drain it before each deploy.", "The queue worker runs on port 7000.", True),
    ("The queue worker runs on port 6000 and must be drained with `qctl drain` before every deploy.",
     "The queue worker runs on port 7000.", True),
])
def test_left_out(old, new, lost):
    assert bool(left_out(old, new)) is lost


def test_a_note_that_says_more_waits_for_review(tmp_path):
    memory, job = run(
        tmp_path,
        "The API server listens on port 8080. Restart it with `svc restart api`, never mid-migration. (2025-01-01)",
        "The API server listens on port 9090. (2026-01-01)")
    before = memory.read_text()
    [op] = job.operations
    assert op.type == "replace" and op.confidence < 0.75
    assert "svc restart api" in op.reason and "Review this one" in op.reason
    good, _ = policy_split(job.operations, **SAFE)
    assert not good
    assert memory.read_text() == before


def test_a_plain_stale_value_is_still_replaced_automatically(tmp_path):
    memory, job = run(tmp_path, "The API server listens on port 8080. (2025-01-01)",
                      "The API server listens on port 9090. Restart it with `svc restart api`. (2026-01-01)")
    [op] = job.operations
    assert op.confidence >= 0.75 and "Review" not in op.reason
    accept(job, **SAFE)
    assert "8080" not in memory.read_text() and "svc restart api" in memory.read_text()

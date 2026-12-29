"""Notes no session has mentioned for a while are listed for review, never changed."""

import json

import pytest

from agentdream import dream
from agentdream.cli import main

from conftest import hash_tree, write

NOTES = ["Build artifacts are uploaded to the `acme-builds` bucket.", "Deploys need approval from the release captain.",
         "The API server listens on port 8080."]


def session(tmp_path, n, *lines, day=None):
    stamp = f"2026-03-{day or n:02d}T10:00:00Z"
    return str(write(tmp_path / "s" / f"s{n:02d}.jsonl", "".join(
        json.dumps({"role": "user", "content": x, "timestamp": stamp}) + "\n"
        for x in (lines or ("Fix the footer.",)))))


def memory(tmp_path, notes=NOTES):
    return write(tmp_path / "MEMORY.md", "".join(f"- {n}\n" for n in notes))


def run(tmp_path, sessions, **kw):
    job = dream(str(tmp_path / "MEMORY.md"), sessions, jobs_dir=str(tmp_path / "jobs"),
                **{"unseen_sessions": 3, **kw})
    assert job.status == "completed", job.error
    return job


def listed(job):
    return {n["content"]: n["sessions"] for n in (job.report["unseen"] or {"notes": []})["notes"]}


def test_counts_add_up_across_dreams_and_change_nothing(tmp_path):
    mem = memory(tmp_path)
    before = hash_tree(tmp_path / "MEMORY.md") if mem.is_dir() else mem.read_bytes()
    first = run(tmp_path, [session(tmp_path, 1), session(tmp_path, 2)])
    assert listed(first) == {} and "the longest so far is 2" in (first.out_dir / "report.md").read_text()
    second = run(tmp_path, [session(tmp_path, 3, "Why does the API server on port 8080 time out?")])
    assert listed(second) == {NOTES[0]: 3, NOTES[1]: 3}
    text = (second.out_dir / "report.md").read_text()
    assert "## Not mentioned recently (2)" in text and "release captain" in text
    assert second.counts["unseen"] == 2 and not second.operations and mem.read_bytes() == before


def test_the_same_session_is_counted_once(tmp_path):
    memory(tmp_path)
    s = [session(tmp_path, 1), session(tmp_path, 2)]
    for _ in range(4):
        job = run(tmp_path, s)
    assert listed(job) == {}


def test_a_mention_starts_the_count_again(tmp_path):
    memory(tmp_path)
    run(tmp_path, [session(tmp_path, n) for n in (1, 2, 3)])
    job = run(tmp_path, [session(tmp_path, 4, "aws s3 ls s3://acme-builds/nightly")])
    assert set(listed(job)) == {NOTES[1], NOTES[2]}
    job = run(tmp_path, [session(tmp_path, n) for n in (5, 6, 7)])
    [note] = [n for n in job.report["unseen"]["notes"] if n["content"] == NOTES[0]]
    assert note["sessions"] == 3 and note["last_mentioned"] == "2026-03-04"


@pytest.mark.parametrize("line", [
    "The release captain gave approval for the deploys.",
    "who is the release captain that needs to approve deploys today",
])
def test_other_wording_is_a_mention(tmp_path, line):
    memory(tmp_path)
    job = run(tmp_path, [session(tmp_path, n, line) for n in (1, 2, 3)])
    assert NOTES[1] not in listed(job)


@pytest.mark.parametrize(("note", "line"), [
    ("The Harbor Desk hands out visitor badges on weekdays.", "I left my laptop next to the Harbor Desk."),
    ("Use Release Please for tagging every version.", "release please opened another pull request"),
])
def test_naming_what_the_note_is_about_is_a_mention(tmp_path, note, line):
    memory(tmp_path, [note, NOTES[0]])
    assert set(listed(run(tmp_path, [session(tmp_path, n, line) for n in (1, 2, 3)]))) == {NOTES[0]}


def test_a_listing_of_the_memory_is_not_a_mention(tmp_path):
    memory(tmp_path)
    job = run(tmp_path, [session(tmp_path, n, "\n".join(f"- {x}" for x in NOTES)) for n in (1, 2, 3)])
    assert set(listed(job)) == set(NOTES)


def test_sessions_that_prove_nothing_are_not_counted(tmp_path):
    memory(tmp_path, ["Deploys need approval from the release captain. (2026-03-10)"])
    assert listed(run(tmp_path, [session(tmp_path, n) for n in (1, 2, 3)])) == {}, "older than the note"
    memory(tmp_path, [NOTES[1]])
    long = [session(tmp_path, n, *(f"Filler line {i} about the footer." for i in range(40))) for n in (4, 5, 6)]
    assert listed(run(tmp_path, long, max_bytes_per_transcript=200)) == {}, "partly read"


def test_threshold_one_lists_every_note_without_evidence_and_zero_turns_it_off(tmp_path):
    memory(tmp_path)
    s = [session(tmp_path, 1, "The API server listens on port 8080.")]
    assert set(listed(run(tmp_path, s, unseen_sessions=1))) == {NOTES[0], NOTES[1]}
    off = run(tmp_path, s, unseen_sessions=0)
    assert off.report["unseen"] is None and "Not mentioned" not in (off.out_dir / "report.md").read_text()
    assert dream(str(tmp_path / "MEMORY.md"), s, jobs_dir=str(tmp_path / "jobs"), unseen_sessions=-1).status == "failed"


def test_a_note_the_dream_already_changes_is_not_listed_too(tmp_path):
    memory(tmp_path, ["The queue worker runs on port 6000. (2026-01-01)",
                      "The queue worker runs on port 7000. (2026-02-01)"])
    job = run(tmp_path, [session(tmp_path, n) for n in (1, 2, 3)])
    assert [o.type for o in job.operations] == ["replace"] and listed(job) == {}


def test_the_saved_counts_hold_no_note_text_and_survive_damage(tmp_path):
    memory(tmp_path)
    run(tmp_path, [session(tmp_path, n) for n in (1, 2)])
    [state] = (tmp_path / "jobs" / ".mentions").iterdir()
    assert "captain" not in state.read_text() and "acme" not in state.read_text()
    state.write_text('{"notes": [1, 2]}')
    assert listed(run(tmp_path, [session(tmp_path, 3)])) == {}


def test_project_config_and_flag_set_the_threshold(tmp_path, monkeypatch, capsys):
    memory(tmp_path)
    session(tmp_path, 1)
    session(tmp_path, 2)
    write(tmp_path / ".agentdream.toml", "[limits]\nunseen_sessions = 2\n")
    monkeypatch.chdir(tmp_path)
    args = ["dream", "-m", "MEMORY.md", "-s", "s"]
    assert main(args) == 0
    assert "3 note(s) not mentioned" in capsys.readouterr().out
    assert main([*args, "--unseen-sessions", "9"]) == 0
    assert "not mentioned" not in capsys.readouterr().out

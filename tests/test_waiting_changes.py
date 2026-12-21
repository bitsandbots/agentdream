"""Insights stay staged by default, a partial accept can be continued, and waiting changes are announced."""

import io
import json
import time

import pytest

from agentdream import accept, dream
from agentdream import claude_hook as ch
from agentdream.cli import main
from agentdream.jobs import DreamJob
from agentdream.mcp_server import MCPServer
from agentdream.review import ReviewError, discard, restore

from conftest import hash_tree, write, write_jsonl


def setup(tmp_path, notes=("Use pytest for tests.", "Use pytest for tests!", "The default branch is master.",
                           "The default branch is main.", "The cache server is north of the gym.")):
    """A store whose dream has a merge, a replace, a correction and at least one insight."""
    mem = write(tmp_path / "CLAUDE.md", "".join(f"- {n}\n" for n in notes))
    logs = tmp_path / "logs"
    for i in (1, 2):
        write_jsonl(logs / f"{i}.jsonl", [
            {"role": "user", "content": "Always use type hints in Python code."},
            {"role": "assistant", "content": "Walked north of the gym. No cache server here."},
            {"role": "assistant", "content": "Found the cache server! It is south of the gym."}])
    return mem, logs


def staged(tmp_path, **kw):
    mem, logs = setup(tmp_path, **kw)
    job = dream(str(mem), [str(logs)], jobs_dir=str(tmp_path / ".agentdream" / "jobs"))
    return mem, job


def ids(job, *types):
    return {o.id for o in job.operations if o.type in types}


# ------------------------------------------------------------------ insights are opt-in

def test_accept_leaves_insights_staged_by_default(tmp_path):
    mem, job = staged(tmp_path)
    assert ids(job, "insight") and ids(job, "correct") and ids(job, "merge")
    res = accept(job)
    assert set(res.insights_left_out) == ids(job, "insight")
    assert set(res.applied_ops) == {o.id for o in job.operations} - ids(job, "insight")
    assert "type hints" not in mem.read_text() and "south of the gym" in mem.read_text()
    assert job.review == "partially_accepted"


@pytest.mark.parametrize("how", ["flag", "types", "only"])
def test_insights_are_applied_when_asked_for(tmp_path, how):
    _mem, job = staged(tmp_path)
    kw = {"flag": {"include_insights": True}, "types": {"types": "insight"},
          "only": {"only": sorted(ids(job, "insight"))}}[how]
    res = accept(job, **kw)
    assert ids(job, "insight") <= set(res.applied_ops) and not res.insights_left_out


def test_cli_and_report_say_how_to_include_insights(tmp_path, capsys):
    _mem, job = staged(tmp_path)
    assert "--include-insights" in job.report_md
    jd = ["--jobs-dir", str(job.jobs_dir)]
    assert main(["accept", job.id, *jd]) == 0
    out = capsys.readouterr().out
    assert "left staged" in out and f"agentdream accept {job.id}" in out and "--include-insights" in out
    assert main(["accept", job.id, *jd, "--include-insights"]) == 0
    assert "left staged" not in capsys.readouterr().out
    assert DreamJob.load(job.id, job.jobs_dir).review == "accepted"


def test_only_insights_and_no_flag_changes_nothing(tmp_path, capsys):
    mem, logs = setup(tmp_path, notes=("Deploys happen on Fridays.",))
    before = hash_tree(mem)
    argv = ["dream", "--memory", str(mem), "--sessions", str(logs), "--jobs-dir", str(tmp_path / "j")]
    assert main([*argv, "--apply"]) == 0
    assert "--include-insights" in capsys.readouterr().out
    job = dream(str(mem), [str(logs)], jobs_dir=str(tmp_path / "j"), apply=True)
    assert {o.type for o in job.operations} == {"insight"} and job.review == "pending"
    with pytest.raises(ReviewError, match="--include-insights"):
        accept(job)
    assert hash_tree(mem) == before


def test_mcp_accept_leaves_insights_out_unless_asked(tmp_path):
    _mem, job = staged(tmp_path)
    server = MCPServer(job.jobs_dir)
    assert set(server._accept({"job_id": job.id})["insights_left_out"]) == ids(job, "insight")
    assert ids(job, "insight") <= set(server._accept({"job_id": job.id, "include_insights": True})["applied_ops"])


# ------------------------------------------------------------------ continuing a partial accept

def test_partial_accept_can_be_continued_and_undone_at_once(tmp_path):
    mem, job = staged(tmp_path)
    before = mem.read_text()
    accept(job, types="merge,replace")
    assert "north of the gym" in mem.read_text()
    res = accept(DreamJob.load(job.id, job.jobs_dir), only=sorted(ids(job, "correct")))
    text = mem.read_text()
    assert "south of the gym" in text and text.count("pytest") == 1 and "master" not in text
    assert ids(job, "merge", "replace", "correct") <= set(res.applied_ops)
    restore(job.id, jobs_dir=job.jobs_dir)
    assert mem.read_text() == before


def test_continuing_refuses_when_the_store_was_edited_or_nothing_is_left(tmp_path):
    mem, job = staged(tmp_path)
    accept(job)
    with pytest.raises(ReviewError, match="nothing more to apply"):
        accept(job)
    mem.write_text(mem.read_text() + "- Written by hand.\n")
    with pytest.raises(ReviewError, match="changed since"):
        accept(job, include_insights=True)
    assert "Written by hand." in mem.read_text()


# ------------------------------------------------------------------ the notice at session start

def notice(tmp_path, capsys, raw=None):
    data = json.dumps({"session_id": "s", "cwd": str(tmp_path), "hook_event_name": "SessionStart",
                       "source": "startup"}) if raw is None else raw
    assert ch.run_notice(ch.HookOptions(), io.StringIO(data), environ={"CLAUDE_PROJECT_DIR": str(tmp_path)}) == 0
    out = capsys.readouterr().out
    return json.loads(out)["systemMessage"] if out else ""


def test_notice_for_a_pending_job_counts_by_kind(tmp_path, capsys):
    staged(tmp_path)
    msg = notice(tmp_path, capsys)
    assert "1 correction" in msg and "1 merge" in msg and "waiting for review" in msg
    assert "agentdream pending" in msg  # no /dream skill in this project
    ch.install_skill("project", tmp_path)
    assert "/dream" in notice(tmp_path, capsys)


def test_notice_after_a_safe_accept_names_only_what_is_left(tmp_path, capsys):
    _, job = staged(tmp_path)
    accept(job, types="merge,replace", min_confidence=0.5)
    msg = notice(tmp_path, capsys)
    assert "1 correction" in msg and "merge" not in msg


@pytest.mark.parametrize("state", ["none", "accepted", "discarded", "edited", "edited-after-accept", "deleted"])
def test_notice_is_silent_when_nothing_can_be_reviewed(tmp_path, capsys, state):
    if state != "none":
        mem, job = staged(tmp_path)
        if state == "accepted":
            accept(job, include_insights=True)
        elif state == "discarded":
            discard(job)
        elif state == "deleted":
            mem.unlink()
        else:
            if state == "edited-after-accept":
                accept(job)
            mem.write_text(mem.read_text() + "- Written by hand.\n")
    assert notice(tmp_path, capsys) == ""


def test_same_change_staged_by_two_dreams_is_counted_once(tmp_path, capsys):
    mem, job = staged(tmp_path)
    dream(str(mem), [str(tmp_path / "logs")], jobs_dir=str(job.jobs_dir))
    assert "1 correction," in notice(tmp_path, capsys)


def test_notice_survives_bad_input_and_corrupt_jobs(tmp_path, capsys):
    _, job = staged(tmp_path)
    write(job.jobs_dir / "dream-20990101-000000-aaaaaa" / "job.json", "{not json")
    write(job.jobs_dir / "dream-20990101-000000-bbbbbb" / "job.json", "[]")
    assert "1 correction" in notice(tmp_path, capsys)
    assert "1 correction" in notice(tmp_path, capsys, raw="not json")
    write(job.dir / "operations.json", "{broken")
    assert notice(tmp_path, capsys) == ""


def test_notice_is_fast_with_many_jobs(tmp_path, capsys):
    _mem, job = staged(tmp_path)
    for i in range(200):
        d = job.jobs_dir / f"dream-20250101-000000-{i:06x}"
        write(d / "job.json", job.path.read_text())
        write(d / "operations.json", (job.dir / "operations.json").read_text())
    t0 = time.perf_counter()
    assert "1 correction" in notice(tmp_path, capsys)
    assert time.perf_counter() - t0 < 0.5  # the target is 0.2 s with interpreter start; slack for busy CI


def test_pending_command_lists_and_dismisses(tmp_path, capsys):
    _, job = staged(tmp_path)
    jd = ["--jobs-dir", str(job.jobs_dir)]
    assert main(["pending", *jd]) == 0
    out = capsys.readouterr().out
    assert job.id in out and "agentdream show" in out
    assert main(["pending", "--json", *jd]) == 0
    assert json.loads(capsys.readouterr().out)[0]["job_id"] == job.id
    assert main(["pending", "--dismiss", *jd]) == 0
    capsys.readouterr()
    assert notice(tmp_path, capsys) == ""
    assert main(["pending", *jd]) == 0
    assert "nothing" in capsys.readouterr().out
    assert DreamJob.load(job.id, job.jobs_dir).review == "pending"  # still there to accept


def test_installer_adds_and_removes_the_notice(tmp_path):
    settings = write(tmp_path / ".claude" / "settings.json", json.dumps(
        {"hooks": {"SessionStart": [{"hooks": [{"type": "command", "command": "echo hi"}]}]}}))
    original = json.loads(settings.read_text())
    ch.install("project", tmp_path)
    assert not ch.install("project", tmp_path).changed  # idempotent
    hooks = json.loads(settings.read_text())["hooks"]
    ours = [g for g in hooks["SessionStart"] if "agentdream" in json.dumps(g)]
    assert len(ours) == 1 and ours[0]["hooks"][0]["command"].endswith("hook --notice")
    assert len(hooks["SessionEnd"]) == 1
    ch.install("project", tmp_path, notice=False)
    assert "agentdream" not in json.dumps(json.loads(settings.read_text())["hooks"]["SessionStart"])
    ch.install("project", tmp_path)
    assert ch.uninstall("project", tmp_path).removed == 2
    assert json.loads(settings.read_text()) == original

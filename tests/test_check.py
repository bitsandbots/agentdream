"""`agentdream check`: finds what is wrong, stays silent when unsure, and changes nothing."""

import json
import shutil
import subprocess

import pytest

from agentdream.check import check
from agentdream.cli import main

from conftest import EXAMPLES, hash_tree, write

ROOT = EXAMPLES.parent


def kinds(result):
    return [f.kind for f in result.findings]


def project(tmp_path, *notes, files=()):
    for name, text in dict(files).items():
        write(tmp_path / name, text)
    return write(tmp_path / "CLAUDE.md", "".join(f"- {n}\n" for n in notes))


def run(tmp_path, *notes, files=()):
    return check(project(tmp_path, *notes, files=files), tmp_path)


def test_finds_each_kind_of_problem_and_writes_nothing(tmp_path):
    project(tmp_path, "Test fixtures live in `tests/data/`.", "Run the suite with `make test` before committing.",
            "Run the tests with `make test` before every commit.", "The API server listens on port 8080. (2025-12-01)",
            "The API server listens on port 9090. (2026-02-10)", "Uploads fail above 10 MB files. (2025-01-01)",
            "Uploads fail above 25 MB files. (2026-01-01)", files={"tests/test_a.py": ""})
    before = hash_tree(tmp_path)
    result = check(tmp_path / "CLAUDE.md", tmp_path)
    assert kinds(result) == ["duplicate", "conflict", "conflict", "path", "command", "command"]
    assert "no Makefile found" in result.render() and "tests/data/" in result.render()
    assert hash_tree(tmp_path) == before


def test_bundled_example_has_the_duplicate_and_the_port_conflict():
    result = check(EXAMPLES / "memory", EXAMPLES)
    assert kinds(result) == ["duplicate", "conflict"]
    assert any("8080" in n for n in result.findings[1].notes)


@pytest.mark.parametrize("doc", ["README.md", "CONTRIBUTING.md", "SPEC.md", "docs", "plugin",
                                 "src/agentdream/skill/SKILL.md"])
def test_no_false_alarms_on_this_repository(doc):
    result = check(ROOT / doc, ROOT)
    assert result.clean, result.render()


@pytest.mark.parametrize("note", [
    "Handlers are in `src/api.py`.",                               # there
    "Handlers are in `src/api.py:12`.",                            # with a line number
    "Web pages start at `app/page.tsx`.",                          # inside packages/web
    "Handlers are in src/gone.py.",                                # not in backticks
    "We deleted `src/gone.py` in March.",                          # the note says so
    "There is no `src/gone.py`.",
    "The build writes `out/report.html`.",                         # made by something
    "Logs go to `/var/log/app/x.log` and `~/x/y.log`.",            # outside the repo
    "Shared code is in `../shared/lib.py`.",
    "Push to `origin/main`; the image is `acme/api`.",             # not paths
    "Responses use `application/problem+json` from `example.com/docs/x.html`.",
    "Match files with `src/**/*.py`, for example `path/to/file.py`.",
    "Personal settings are in `.cursor/mcp.json`.",
    "Coverage data is in `ignored/cov.xml`.",                      # git ignores it
])
def test_paths_that_are_fine_or_unknown_are_not_reported(tmp_path, note):
    files = {"src/api.py": "", "packages/web/app/page.tsx": "", ".gitignore": "ignored/\n"}
    memory = project(tmp_path, note, files=files)
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    assert check(memory, tmp_path).clean


@pytest.mark.parametrize("command, files, found", [
    ("make lint", {"Makefile": "test:\n\tpytest\n"}, "no target lint"),
    ("make test", {"Makefile": ".PHONY: test\ntest: deps\n\tpytest\n"}, None),
    ("make a b", {"Makefile": "a b: x\n\techo\n"}, None),
    ("make lint", {"Makefile": "include common.mk\ntest:\n\tpytest\n"}, None),
    ("make lint", {"Makefile": "%: x\n\techo\n"}, None),
    ("make -C sub lint", {}, None),
    ("make deploy", {"infra/Makefile": "deploy:\n\techo\n"}, None),
    ("CI=1 make lint", {"Makefile": "test:\n\tpytest\n"}, "no target lint"),
    ("cd infra && make lint", {"Makefile": "test:\n\tpytest\n"}, None),
    ("npm run lint", {"package.json": '{"scripts": {"test": "x"}}'}, "no script lint"),
    ("npm test", {"package.json": '{"scripts": {"test": "x"}}'}, None),
    ("pnpm run lint", {}, "no package.json"),
    ("npm run lint", {"package.json": '{}', "web/package.json": '{"scripts": {"lint": "x"}}'}, None),
    ("npm run lint", {"package.json": "{broken"}, None),
    ("python scripts/gone.py --all", {"scripts/here.py": ""}, "scripts/gone.py not found"),
    ("python scripts/here.py --all", {"scripts/here.py": ""}, None),
    ("pytest -q", {}, None),
    ("make 'unclosed", {}, None),
])
def test_commands(tmp_path, command, files, found):
    result = run(tmp_path, f"Before a commit, run `{command}`.", files=files)
    if found is None:
        assert result.clean, result.render()
    else:
        assert kinds(result) == ["command"] and found in result.findings[0].message


def test_secrets_are_redacted_in_the_report(tmp_path):
    key = "ghp_" + "a1B2c3D4e5F6g7H8i9J0k1L2m3N4o5P6q7R8"
    result = run(tmp_path, f"Upload with `python scripts/gone.py` and token {key}.", files={"scripts/a.py": ""})
    assert result.findings and key not in result.render() + json.dumps(result.to_dict())


def test_cli_exit_codes_json_and_default_memory(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    assert main(["check"]) == 2
    assert "no memory store" in capsys.readouterr().err
    project(tmp_path, "Handlers are in `src/gone.py`.", files={"src/a.py": ""})
    assert main(["check", "--json"]) == 1
    data = json.loads(capsys.readouterr().out)
    assert data["clean"] is False and data["findings"][0]["kind"] == "path"
    write(tmp_path / "src/gone.py", "")
    assert main(["check"]) == 0
    assert "nothing found" in capsys.readouterr().out
    assert main(["check", "--repo", str(tmp_path / "nope"), "--memory", "CLAUDE.md"]) == 2
    assert not (tmp_path / ".agentdream").exists()


def test_works_without_git(tmp_path, monkeypatch):
    monkeypatch.setenv("PATH", str(tmp_path / "empty"))
    assert shutil.which("git") is None
    assert kinds(run(tmp_path, "Handlers are in `src/gone.py`.", files={"src/a.py": ""})) == ["path"]

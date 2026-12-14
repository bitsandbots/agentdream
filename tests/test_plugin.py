"""The Claude Code plugin in plugin/ and the marketplace in .claude-plugin/ stay in step with the package."""

import importlib.util
import json
import re
import shutil
import subprocess

import pytest

import agentdream

from conftest import ROOT

PLUGIN = ROOT / "plugin"


def _build_module():
    spec = importlib.util.spec_from_file_location("build_plugin", ROOT / "scripts" / "build_plugin.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_plugin_skill_is_built_from_the_package_skill():
    built = _build_module().build()
    assert (PLUGIN / "skills" / "dream" / "SKILL.md").read_text(encoding="utf-8") == built, \
        "plugin/skills/dream/SKILL.md is stale: run python scripts/build_plugin.py"


def test_plugin_skill_runs_every_command_through_the_launcher():
    text = (PLUGIN / "skills" / "dream" / "SKILL.md").read_text(encoding="utf-8")
    assert text.startswith("---\nname: dream\n")
    code = "\n".join(re.findall(r"```bash\n(.*?)```", text, re.S))
    commands = [ln for ln in code.splitlines() if ln.strip() and not ln.startswith(" ")]
    assert commands and all(ln.startswith('"${CLAUDE_PLUGIN_ROOT}/scripts/agentdream" ') for ln in commands)
    assert not re.search(r"`agentdream [a-z]", text), "a bare `agentdream ...` command was left in the plugin skill"


def test_plugin_manifest_and_marketplace():
    manifest = json.loads((PLUGIN / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
    assert manifest["name"] == "agentdream"
    assert manifest["version"] == agentdream.__version__, "bump plugin.json with the package version"
    market = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
    (entry,) = market["plugins"]
    assert entry["name"] == "agentdream" and (ROOT / entry["source"]).resolve() == PLUGIN.resolve()
    assert (PLUGIN / ".claude-plugin" / "icon.png").is_file()
    assert not (PLUGIN / "bin").exists(), "a bin/ folder keeps the plugin off claude.ai and Cowork"
    assert not (PLUGIN / "hooks").exists(), "the plugin must not run anything the user did not ask for"


def test_launcher_requires_the_current_version():
    text = (PLUGIN / "scripts" / "agentdream").read_text(encoding="utf-8")
    assert f'MIN="agentdream>={agentdream.__version__}"' in text
    assert (PLUGIN / "scripts" / "agentdream").stat().st_mode & 0o111, "the launcher must be executable"


@pytest.mark.skipif(shutil.which("bash") is None, reason="needs bash")
def test_launcher_is_valid_bash_and_explains_a_missing_install(tmp_path):
    launcher = PLUGIN / "scripts" / "agentdream"
    assert subprocess.run(["bash", "-n", str(launcher)]).returncode == 0
    empty = tmp_path / "bin"
    empty.mkdir()
    res = subprocess.run([shutil.which("bash"), str(launcher), "--version"], capture_output=True, text=True,
                         env={"PATH": str(empty)})
    assert res.returncode == 127 and "pip install agentdream" in res.stderr

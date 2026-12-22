"""The Claude Code plugin in plugin/ and the marketplace in .claude-plugin/ stay in step with the package."""

import importlib.util
import json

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


def test_plugin_skill_asks_before_installing_the_package():
    text = (PLUGIN / "skills" / "dream" / "SKILL.md").read_text(encoding="utf-8")
    assert text.startswith("---\nname: dream\n")
    assert "agentdream --version" in text and "Only after they agree" in text
    minimum = tuple(map(int, _build_module().MIN_VERSION.split(".")))
    assert minimum <= tuple(map(int, agentdream.__version__.split(".")[:3]))


def test_plugin_holds_only_files_the_directory_accepts():
    """Anthropic's plugin directory takes scripts and programs only from Verified organizations."""
    files = {p.relative_to(PLUGIN).as_posix() for p in PLUGIN.rglob("*") if p.is_file() and p.name != ".DS_Store"}
    assert files == {".claude-plugin/plugin.json", ".claude-plugin/icon.png", "README.md", "skills/dream/SKILL.md"}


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

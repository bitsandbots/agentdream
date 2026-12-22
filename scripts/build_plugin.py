"""Build the Claude Code plugin's skill from the package's skill.

    python scripts/build_plugin.py

src/agentdream/skill/SKILL.md is the source. The plugin can be installed before the package is, so its
first section also checks the version and offers to install agentdream. The plugin holds no script:
Anthropic's plugin directory accepts scripts only from Verified organizations. A test fails if
plugin/skills/dream/SKILL.md drifts.
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "src" / "agentdream" / "skill" / "SKILL.md"
TARGET = ROOT / "plugin" / "skills" / "dream" / "SKILL.md"
#: the oldest package with every command the skill uses
MIN_VERSION = "0.2.0"

MISSING = re.compile(r"Run `agentdream --version`\. If it is missing,.*?and stop\.\n", re.S)
PLUGIN_MISSING = f"""Run `agentdream --version`. This skill needs {MIN_VERSION} or newer. If agentdream is missing or older, tell
the user that the skill uses the agentdream Python package from PyPI, and ask whether to install it.
Only after they agree, run `uv tool install --upgrade agentdream` (or, without uv,
`pipx install agentdream`, or `pip install --upgrade agentdream`), then check the version again. If they
say no, stop.
"""


def build() -> str:
    text, n = MISSING.subn(PLUGIN_MISSING, SOURCE.read_text(encoding="utf-8"))
    if n != 1:
        raise SystemExit("could not find the `agentdream --version` check in the package skill")
    return text


if __name__ == "__main__":
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    TARGET.write_text(build(), encoding="utf-8")
    print(f"wrote {TARGET.relative_to(ROOT)}")

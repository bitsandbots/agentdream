"""Build the Claude Code plugin's skill from the package's skill.

    python scripts/build_plugin.py

src/agentdream/skill/SKILL.md is the source. In the plugin, agentdream may not be installed, so every
`agentdream` command in the skill is rewritten to call the plugin's launcher
(plugin/scripts/agentdream), which uses an installed copy, uvx or pipx. Claude Code substitutes
${CLAUDE_PLUGIN_ROOT} when it loads the skill. A test fails if plugin/skills/dream/SKILL.md drifts.
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "src" / "agentdream" / "skill" / "SKILL.md"
TARGET = ROOT / "plugin" / "skills" / "dream" / "SKILL.md"
LAUNCHER = '"${CLAUDE_PLUGIN_ROOT}/scripts/agentdream"'

CHECK_SECTION = re.compile(r"## 1\. Check the tool\n.*?(?=\n## 2\.)", re.S)
PLUGIN_CHECK = f"""## 1. Run the tool through the plugin's launcher

Run agentdream as {LAUNCHER}, exactly as written in the commands below. The launcher uses an
installed `agentdream` if there is one; otherwise it runs the published package through `uvx` or
`pipx`, and the first run downloads it. If it prints that agentdream is not installed, tell the user
to run `pip install agentdream` (or `uv tool install agentdream`) and stop.

If the user only wants to see what a dream does, run `{LAUNCHER} demo` and summarise its output. It
dreams over a bundled example in a new folder and changes nothing of theirs.

Then run `{LAUNCHER} pending`. If changes from an earlier dream are waiting, offer to review those
first: go to step 4 with the job ids it prints. If the user does not want them, run
`{LAUNCHER} pending --dismiss` to stop the reminder.
"""


HOOK_NOTE = """
The hook needs agentdream installed permanently (`uv tool install agentdream` or `pip install
agentdream`), because it records the path of the Python that runs it. Run through `uvx` or `pipx`,
`install-claude-hook` refuses and says so.
"""


def build() -> str:
    out, in_code = [], False
    for line in SOURCE.read_text(encoding="utf-8").split("\n"):
        if line.startswith("```"):
            in_code = not in_code
        elif in_code:
            line = re.sub(r"^agentdream(?= |$)", LAUNCHER, line)
        else:
            line = re.sub(r"`agentdream(?=[ `])", "`" + LAUNCHER, line)
        out.append(line)
    text, n = CHECK_SECTION.subn(PLUGIN_CHECK.replace("\\", "\\\\"), "\n".join(out))
    if n != 1:
        raise SystemExit("could not find the '## 1. Check the tool' section in the package skill")
    return text + HOOK_NOTE


if __name__ == "__main__":
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    TARGET.write_text(build(), encoding="utf-8")
    print(f"wrote {TARGET.relative_to(ROOT)}")

---
name: dream
description: Consolidate this project's agent memory with agentdream. Merges duplicate notes, replaces stale values, corrects notes that recent session transcripts contradict (with citations), and surfaces recurring patterns. Use when the user asks to dream, consolidate, clean up, deduplicate or fact-check memory, CLAUDE.md or memory notes, or asks what a past dream changed.
---

# Dream: consolidate agent memory

agentdream reads a memory store and recent session transcripts and stages a new store plus a
report. Nothing is changed until a dream is accepted, and every accept makes a backup first.

## 1. Run the tool through the plugin's launcher

Run agentdream as "${CLAUDE_PLUGIN_ROOT}/scripts/agentdream", exactly as written in the commands below. The launcher uses an
installed `agentdream` if there is one; otherwise it runs the published package through `uvx` or
`pipx`, and the first run downloads it. If it prints that agentdream is not installed, tell the user
to run `pip install agentdream` (or `uv tool install agentdream`) and stop.

If the user only wants to see what a dream does, run `"${CLAUDE_PLUGIN_ROOT}/scripts/agentdream" demo` and summarise its output. It
dreams over a bundled example in a new folder and changes nothing of theirs.

Then run `"${CLAUDE_PLUGIN_ROOT}/scripts/agentdream" pending`. If changes from an earlier dream are waiting, offer to review those
first: go to step 4 with the job ids it prints. If the user does not want them, run
`"${CLAUDE_PLUGIN_ROOT}/scripts/agentdream" pending --dismiss` to stop the reminder.

## 2. Find the memory and the sessions

Use what the user named. Otherwise:

* If `.agentdream.toml` exists (or `pyproject.toml` has `[tool.agentdream]`), `"${CLAUDE_PLUGIN_ROOT}/scripts/agentdream" dream`
  needs no arguments; `"${CLAUDE_PLUGIN_ROOT}/scripts/agentdream" config` shows the effective values.
* Sessions for this project are `~/.claude/projects/<project>/*.jsonl`, where `<project>` is the
  absolute project path with every `/` replaced by `-` (`/home/me/repo` becomes `-home-me-repo`).
  Confirm with `ls ~/.claude/projects`.
* Memory, in this order: `~/.claude/projects/<project>/memory/` if it exists, else `CLAUDE.md`,
  else `.claude/CLAUDE.md`.

If there are no session files, a dream has nothing to verify notes against. Run the read-only check
instead, tell the user what it found, and stop:

```bash
"${CLAUDE_PLUGIN_ROOT}/scripts/agentdream" check --memory <memory> --repo <project>
```

It reports duplicates, conflicting values, and backticked paths and commands that are not in the
repository. Use it too when the user only asks whether their notes are still right. It never edits
anything: propose the edits yourself, and say "not found" rather than "wrong", since a path can live
elsewhere.

## 3. Run a dry-run dream

```bash
"${CLAUDE_PLUGIN_ROOT}/scripts/agentdream" dream --memory <memory> --sessions "<sessions-dir>/*.jsonl" --max-sessions 20
```

This prints a job id. It is a dry run: the memory store is not modified. The default backend is
rule-based and offline. Add `--backend claude-cli` only if the user asks for a model-backed dream;
it sends redacted memory and transcript text to the model through their Claude Code login.

## 4. Show the user what it found

```bash
"${CLAUDE_PLUGIN_ROOT}/scripts/agentdream" show <job-id>
```

Summarise the report for the user, grouped by kind, each with its operation id:

* **merge** and **replace**: low risk. Say what was folded together or which value won.
* **correct** and **contradiction**: quote the before and after text and the cited transcript lines.
  Read the cited lines yourself and say whether the evidence really supports the change.
* **insight**: new notes. Say plainly if one looks like noise.

Report any warnings in the report, especially one saying an operation rewrites a note that held a
redacted secret: that operation must be excluded or the secret restored by hand.

## 5. Apply only what the user approves

Never accept without the user's explicit go-ahead in this conversation.

If an operation's reason says "Review this one", accepting it also deletes other text from the older
note. Quote that text to the user. To keep it, leave the operation out with `--exclude` and offer to
edit the note by hand.

```bash
"${CLAUDE_PLUGIN_ROOT}/scripts/agentdream" accept <job-id>                                   # everything except insights
"${CLAUDE_PLUGIN_ROOT}/scripts/agentdream" accept <job-id> --include-insights                # insights too, only if the user wants them
"${CLAUDE_PLUGIN_ROOT}/scripts/agentdream" accept <job-id> --only <op-id>,<op-id>            # chosen operations
"${CLAUDE_PLUGIN_ROOT}/scripts/agentdream" accept <job-id> --exclude <op-id>                 # everything but
"${CLAUDE_PLUGIN_ROOT}/scripts/agentdream" accept <job-id> --types merge,replace --min-confidence 0.75   # low-risk only
"${CLAUDE_PLUGIN_ROOT}/scripts/agentdream" discard <job-id>                                  # throw the dream away
"${CLAUDE_PLUGIN_ROOT}/scripts/agentdream" restore <job-id>                                  # undo an accept from its backup
```

Accepting the same job again later adds more of its operations, as long as the store has not changed.

After an accept, report the number of operations applied and the backup path it printed. If accept
refuses because the store changed since the dream, re-run the dream rather than passing `--force`.

## Jobs created by the hook

If the project has the auto-dream hook installed, its jobs live in `.agentdream/jobs`. Add
`--jobs-dir .agentdream/jobs` to `list`, `show`, `accept`, `discard` and `restore`, and read
`.agentdream/hook.log` to see what the last background dream did.

## Setting up automatic dreams

Only when the user asks for it:

```bash
"${CLAUDE_PLUGIN_ROOT}/scripts/agentdream" install-claude-hook --every 3          # dry runs after every third session
"${CLAUDE_PLUGIN_ROOT}/scripts/agentdream" install-claude-hook --every 3 --safe   # also auto-apply merges and replacements;
                                                  # corrections and insights stay staged for review
"${CLAUDE_PLUGIN_ROOT}/scripts/agentdream" uninstall-claude-hook
```

The hook needs agentdream installed permanently (`uv tool install agentdream` or `pip install
agentdream`), because it records the path of the Python that runs it. Run through `uvx` or `pipx`,
`install-claude-hook` refuses and says so.

---
name: dream
description: Consolidate this project's agent memory with agentdream. Merges duplicate notes, replaces stale values, corrects notes that recent session transcripts contradict (with citations), and surfaces recurring patterns. Use when the user asks to dream, consolidate, clean up, deduplicate or fact-check memory, CLAUDE.md or memory notes, or asks what a past dream changed.
---

# Dream: consolidate agent memory

agentdream reads a memory store and recent session transcripts and stages a new store plus a
report. Nothing is changed until a dream is accepted, and every accept makes a backup first.

## 1. Check the tool

Run `agentdream --version`. This skill needs 0.2.0 or newer. If agentdream is missing or older, tell
the user that the skill uses the agentdream Python package from PyPI, and ask whether to install it.
Only after they agree, run `uv tool install --upgrade agentdream` (or, without uv,
`pipx install agentdream`, or `pip install --upgrade agentdream`), then check the version again. If they
say no, stop.

If the user only wants to see what a dream does, run `agentdream demo` and summarise its output. It
dreams over a bundled example in a new folder and changes nothing of theirs.

Then run `agentdream pending`. If changes from an earlier dream are waiting (a session may have opened
with a line saying so), offer to review those first: go to step 4 with the job ids it prints. If the
user does not want them, `agentdream pending --dismiss` stops the reminder.

## 2. Find the memory and the sessions

Use what the user named. Otherwise:

* If `.agentdream.toml` exists (or `pyproject.toml` has `[tool.agentdream]`), `agentdream dream`
  needs no arguments; `agentdream config` shows the effective values.
* Sessions for this project are `~/.claude/projects/<project>/*.jsonl`, where `<project>` is the
  absolute project path with every `/` replaced by `-` (`/home/me/repo` becomes `-home-me-repo`).
  Confirm with `ls ~/.claude/projects`.
* Memory, in this order: `~/.claude/projects/<project>/memory/` if it exists, else `CLAUDE.md`,
  else `.claude/CLAUDE.md`.

If there are no session files, a dream has nothing to verify notes against. Run the read-only check
instead, tell the user what it found, and stop:

```bash
agentdream check --memory <memory> --repo <project>
```

It reports duplicates, conflicting values, and backticked paths and commands that are not in the
repository. Use it too when the user only asks whether their notes are still right. It never edits
anything: propose the edits yourself, and say "not found" rather than "wrong", since a path can live
elsewhere.

## 3. Run a dry-run dream

```bash
agentdream dream --memory <memory> --sessions "<sessions-dir>/*.jsonl" --max-sessions 20
```

This prints a job id. It is a dry run: the memory store is not modified. The default backend is
rule-based and offline. Add `--backend claude-cli` only if the user asks for a model-backed dream;
it sends redacted memory and transcript text to the model through their Claude Code login.

## 4. Show the user what it found

```bash
agentdream show <job-id>
```

Summarise the report for the user, grouped by kind, each with its operation id:

* **merge** and **replace**: low risk. Say what was folded together or which value won.
* **correct** and **contradiction**: quote the before and after text and the cited transcript lines.
  Read the cited lines yourself and say whether the evidence really supports the change.
* **insight**: new notes. Say plainly if one looks like noise.

If the report has notes under "Not mentioned recently", list them last and ask which are still right. They
are not proven wrong, and an agent can follow a note without mentioning it, so never call them unused.
Edit or delete one only when the user says so.

Report any warnings in the report, especially one saying an operation rewrites a note that held a
redacted secret: that operation must be excluded or the secret restored by hand.

## 5. Apply only what the user approves

Never accept without the user's explicit go-ahead in this conversation.

If an operation's reason says "Review this one", accepting it also deletes other text from the older
note. Quote that text to the user. To keep it, leave the operation out with `--exclude` and offer to
edit the note by hand.

```bash
agentdream accept <job-id>                                   # everything except insights
agentdream accept <job-id> --include-insights                # insights too, only if the user wants them
agentdream accept <job-id> --only <op-id>,<op-id>            # chosen operations
agentdream accept <job-id> --exclude <op-id>                 # everything but
agentdream accept <job-id> --types merge,replace --min-confidence 0.75   # low-risk only
agentdream discard <job-id>                                  # throw the dream away
agentdream restore <job-id>                                  # undo an accept from its backup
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
agentdream install-claude-hook --every 3          # dry runs after every third session
agentdream install-claude-hook --every 3 --safe   # also auto-apply merges and replacements;
                                                  # corrections and insights stay staged for review
agentdream uninstall-claude-hook
```

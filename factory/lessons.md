# Factory lessons

Judgment calls that cannot be an automated check. Read this file before you change agentdream.

## Entry format

```
### YYYY-MM-DD
- Lesson: one sentence
- Evidence: URL or repo path
```

## Entries

### 2026-12-21
- Lesson: A miss in the Claude Code evaluation is reported in the docs. Do not patch it with a rule that only fits that case.
- Evidence: CONTRIBUTING.md ("Do not tune the engine to the evaluation") and https://github.com/mvplab-ai/agentdream/issues/19 ("Do not special-case the word coverage")

### 2026-12-28
- Lesson: Notes that no session has mentioned are flagged for review. Do not auto-delete them. Rare notes such as deploy checklists stay until a person accepts a change.
- Evidence: https://github.com/mvplab-ai/agentdream/issues/32 and https://github.com/mvplab-ai/agentdream/pull/33

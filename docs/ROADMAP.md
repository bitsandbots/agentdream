# Roadmap

What is planned, why, and where to help. Each item links to its issue, which has the detail and the
definition of done. The order comes from the Claude Code evaluation in [BENCHMARK.md](BENCHMARK.md):
the things that most change whether an agent does a task correctly come first.

Last reviewed: 2026-12-21, at version 0.2.0.

## Next

| | Why | Issue |
|---|---|---|
| `agentdream check`: a read-only report on a memory store | A no-risk first step that needs no transcripts and can run in CI; catches notes that name a missing path or a dead command | [#15](https://github.com/mvplab-ai/agentdream/issues/15) |

## Later

| | Why | Issue |
|---|---|---|
| AGENTS.md, Cursor rules and other agents' session logs | Only the Claude Code path finds memory and sessions on its own | [#16](https://github.com/mvplab-ai/agentdream/issues/16) |
| `agentdream review`: a local page to accept or reject each change | Review is the step that matters and should be the easiest | [#17](https://github.com/mvplab-ai/agentdream/issues/17) |
| Evaluate dreams on real, messy transcripts | The published result uses sessions that state each truth plainly; real ones do not | [#20](https://github.com/mvplab-ai/agentdream/issues/20) |
| Add Windows to the CI matrix | Windows is supported in code but not tested | [#1](https://github.com/mvplab-ai/agentdream/issues/1) |
| Shell completions for bash, zsh and fish | | [#2](https://github.com/mvplab-ai/agentdream/issues/2) |

## Not planned

* **A rule that merges paraphrased notes without a model.** Every rule tried so far would also merge
  different facts about the same subject, which is the note-deleting defect fixed in 0.1.1. Use a model
  backend for paraphrases.
* **A hosted service.** agentdream runs on your machine against memory on your disk.
* **Required runtime dependencies.** The core stays standard library only.

## Good places to start

* [#2](https://github.com/mvplab-ai/agentdream/issues/2) needs no knowledge of the engine.
* [#20](https://github.com/mvplab-ai/agentdream/issues/20) needs labelled cases more than code.
* A new memory adapter or transcript loader: see "Extending" in [CONTRIBUTING.md](../CONTRIBUTING.md).

Comment on an issue before you start so two people do not do the same work.

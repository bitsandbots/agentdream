# agentdream agent instructions

Restate the issue in one line before you change anything.

## Ground rules

From [CONTRIBUTING.md](CONTRIBUTING.md):

- The core stays stdlib-only. No required runtime dependencies.
- Never mutate the input store. Adapters write a new store.
- Heuristics must be general, with a test that uses different wording from the motivating example.
- Every operation carries a reason. Corrections and insights carry transcript evidence (`file:line` plus a quote).

## Factory workflow

- Never push to `main`. Branch as `factory/<issue>-<slug>`. Open the PR ready for review.
- One bug or one change per pull request.
- Run the check commands below before you open the PR.
- Record the real CLI flow for the change and link the recording in the PR.
- You do not verify your own PR. A separate agent that did not write the code runs [`.cursor/skills/verify-agentdream/`](.cursor/skills/verify-agentdream/SKILL.md).
- The maintainer approves every merge after watching the recording.

Judgment calls that cannot be a check live in [`factory/lessons.md`](factory/lessons.md). Read that file before you start.

## Checks

```bash
python -m pytest -q -rs
python -m pytest -q -m edge
python -m pytest -q --cov=agentdream --cov-report=term-missing
ruff check src tests examples
mypy
mypy --python-version 3.10
scripts/factory_check.sh
scripts/verify_helpers_check.sh
```

`scripts/factory_check.sh` runs the gates, records a CLI smoke flow, and runs the time-boxed CLI fuzzer. Evidence goes in `factory-evidence/` and stays out of git. The script is for Unix hosts. Windows CI is issue #1.

## Rule table

| Rule | Enforced by |
|---|---|
| Core has no runtime dependencies | CI step "Check the core has no runtime dependencies"; `pyproject.toml` `dependencies = []` |
| Input store never changes | `tests/test_safety.py` hash check; `tests/edge/test_properties.py` |
| Heuristics stay general | `tests/test_pokemon.py::test_correction_is_general_not_hardcoded` |
| Corrections and insights cite transcripts | `tests/test_insights.py`; `tests/edge/test_contradictions.py` |
| Coverage stays at or above 94% | `pyproject.toml` `fail_under` |
| Docs examples and CLI lines parse | `tests/test_docs.py` |
| `demo_data/` matches `examples/` | `tests/test_demo.py` |
| Site `index.html` matches `page.html` | `tests/test_docs.py` |
| Plugin skill matches `src/agentdream/skill/SKILL.md` | `tests/test_plugin.py` |
| Lint and types | CI lint job: `ruff check src tests examples`, `mypy`, `mypy --python-version 3.10` |
| Never push to main; one change per PR; recording required | Factory workflow above. Maintainer review. |
| Verify helpers export launch vars and keep every drive proof | `scripts/verify_helpers_check.sh` |

## After a fixed mistake

When a mistake is fixed, turn it into a check in this order:

1. Fix the root cause.
2. Delete every old bad example of the pattern so the next change cannot copy it.
3. Encode the rule as a test, a ruff rule, a script, or a CI check. The error message says what to do instead.
4. Prove the new check fails on the old code and passes on the fix.
5. Add a row to the rule table: rule, what enforces it, where.

If the lesson needs judgment and cannot be a check, add an entry to `factory/lessons.md` with the date, the lesson, and an evidence link.

## What

<!-- A short description of the change. -->

## Why

<!-- The bug, limitation, or use case this addresses. Link the issue if there is one. -->

## How you checked

- [ ] `python -m pytest -q`
- [ ] `ruff check src tests examples`
- [ ] `mypy`
- [ ] Docs updated if the change is user-visible (`README.md` or `docs/`)

The core must stay stdlib-only. If you added an adapter or backend, include tests and (for adapters) the hash-before/after check in `tests/test_safety.py`.

## Verification

- [ ] Full suite, ruff, and mypy on this head (paste the summary line)
- [ ] New tests fail on main and pass here
- [ ] Recording of the real CLI flow (link)
- [ ] Breaker run: hypothesis / fuzz results
- [ ] Verifier verdict by an agent that did not write the code


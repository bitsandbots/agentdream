# check

`agentdream check` reads a memory store and reports duplicates, conflicting values, missing paths, and dead commands. It changes nothing. It exits 1 when it finds something.

## Sub-features

- `check-findings` reports problems in `examples/memory` and exits 1.
- `check-json` prints the same findings as JSON.
- `check-clean` exits 0 on a store with no findings.
- `check-missing` exits 2 when the store path does not exist.

## How to get to it (user POV)

- Run `agentdream check --memory CLAUDE.md --repo .`
- Add `--json` for machine-readable output.

## Driving it with agentdream CLI

Preconditions:

- Doctor reports ok.
- Repo root is available as `--repo`.

- **Findings.** Run `drive.sh -- agentdream check --memory "$VERIFY_ROOT/examples/memory" --repo "$VERIFY_ROOT"`. Exit code `1`. Stdout contains `Duplicate notes` and `nothing was changed`.
- **JSON.** Repeat with `--json`. Exit code `1`. Stdout parses as JSON.
- **Missing store.** Run `drive.sh -- agentdream check --memory /no/such --repo .`. Exit code `2`. Stderr contains `memory store not found`.
- **Proof.** Hash `examples/memory` before and after. The digest is unchanged.

## Gotchas

- Exit code `1` means findings, not a crash.
- Default memory is config `memory`, then `CLAUDE.md`. Pass `--memory` in verification so the result does not depend on the checkout.

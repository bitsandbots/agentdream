# benchmark

`agentdream benchmark` scores a dream on a labelled synthetic store and prints before and after results.

## Sub-features

- `benchmark-default` runs the deterministic backend.
- `benchmark-json` prints JSON.
- `benchmark-facts` rejects `--facts` outside 1 to 12 with exit 2.
- `benchmark-keep` writes the generated store when `--keep` is set.

## How to get to it (user POV)

- Run `agentdream benchmark`.
- Add `--json`, `--facts`, `--seed`, `--keep`, or `--backend`.

## Driving it with agentdream CLI

Preconditions:

- Doctor reports ok.
- Use `--facts 1` for a short run.

- **Short run.** Run `drive.sh -- agentdream benchmark --facts 1`. Exit code `0`. Stdout is non-empty.
- **JSON.** Repeat with `--json`. Exit code `0`. Stdout parses as JSON.
- **Bad facts.** Run `drive.sh -- agentdream benchmark --facts 0`. Exit code `2`. Stderr contains `--facts must be between 1 and 12`.
- **Proof.** Keep stdout. If engine numbers changed, `docs/BENCHMARK.md` must be updated in the same PR.

## Gotchas

- Default `--facts` is 10 and is slower. Use `--facts 1` unless the change is about scoring.
- `--ask` calls a model and is not part of the default verification path.

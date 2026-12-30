# config

`agentdream config` prints the effective configuration and where each value comes from.

## Sub-features

- `config-text` prints keys, values, and sources.
- `config-json` prints files, dream, schedule, hook, sources, and warnings as JSON.

## How to get to it (user POV)

- Run `agentdream config`.
- Add `--json`.
- Add `--config <file>` to load a specific file.

## Driving it with agentdream CLI

Preconditions:

- Doctor reports ok.
- `AGENTDREAM_HOME` is the verify home so a developer config does not leak in.

- **Text.** Run `drive.sh -- agentdream config`. Exit code `0`. Stdout contains `config files:`.
- **JSON.** Run `drive.sh -- agentdream config --json`. Exit code `0`. Stdout parses as JSON and contains `dream` and `sources`.
- **Proof.** Keep stdout.

## Gotchas

- Values come from CLI flags, `AGENTDREAM_*` env vars, project config, user config, then defaults. Isolate the environment.

# Python API

`agentdream.dream()` runs the same pipeline as the CLI. Dry-run is the default. `dream_async()` starts a job in a background thread.

## Sub-features

- `api-dream` returns a completed job and a report.
- `api-hash` leaves the input store unchanged.
- `api-apply` accepts after the dream when `apply=True`, leaving insights staged.
- `api-async` returns a started job when `wait=False`.

## How to get to it (user POV)

- `from agentdream import dream`
- `dream(memory="./memory", sessions=["./sessions"]).report`

## Driving it with agentdream CLI

Preconditions:

- Copy examples into `$VERIFY_WORK/api/`.
- Use the venv Python.

- **Dry run.** Run:

```bash
.venv/bin/python - <<'PY'
from agentdream import dream
from pathlib import Path
import hashlib, os
mem = Path(os.environ["VERIFY_WORK"]) / "api" / "memory"
ses = Path(os.environ["VERIFY_WORK"]) / "api" / "sessions"
jobs = Path(os.environ["VERIFY_WORK"]) / "api" / "jobs"
def digest(p):
    h = hashlib.sha256()
    for f in sorted(p.rglob("*")):
        if f.is_file():
            h.update(f.read_bytes())
    return h.hexdigest()
before = digest(mem)
job = dream(mem, [ses], jobs_dir=str(jobs))
assert job.status == "completed", job.error
assert digest(mem) == before
print(job.id, job.status)
PY
```

- **Proof.** Keep the printed job id and the hash assertion.

## Gotchas

- `apply=True` requires `wait=True`.
- Pass `jobs_dir` so the job does not land in a shared default directory.

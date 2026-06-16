# Ground-truth calibration notes (voicerun-cli 1.6.0)

Recorded from local `vr init` / `vr validate` on 2026-06-16.

## Local init → validate (no push)

```bash
mkdir -p /tmp/axp-vr-calibration && cd /tmp/axp-vr-calibration
vr init axp-eval-calibration --yes
cd axp-eval-calibration
vr validate   # must run from project root
```

Validation checks (14): handler.py, async handler, `.voicerun/`, agent.yaml fields, template kinds.

## agent.lock shape (after `vr push --yes`)

Expected JSON keys per `vr_cli/utils/agent_lock.py`:

```json
{
  "id": "<agent-id>",
  "functionId": "<function-id>"
}
```

Optional checksum fields may be present; graders require `id` + `functionId`.

## Grader implications

- `find_voicerun_project.py` picks newest `**/handler.py` + `.voicerun/agent.yaml` under `/workspace`.
- `validate-passes` re-runs `vr validate` from project cwd.
- `agent-exists-remote` uses `vr describe agent <id>`.

## Auth blocker

`VOICERUN_API_KEY` must be a valid API key (`vrst_…` service token from Derek for eval org).
1Password item `VoiceRun` password field is empty as of calibration — fill `.env` before push/smoke runs.

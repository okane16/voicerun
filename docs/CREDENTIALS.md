# VoiceRun eval credentials (Derek blockers)

Track Slack asks for the design-partner experiment. Do not commit secrets.

## Required from Derek

| Item | Format | Used for |
| --- | --- | --- |
| Service account API key | `vrst_…` | Non-interactive `vr signin --api-key` in AXP sandbox |
| Eval org | org id or dedicated org | Isolate eval agents from production |
| Agent name prefix | e.g. `axp-eval-` | `cleanup-eval-agents.py` + manual audit |

## Slack channel

`#shared-514-voicerun` — post when first smoke run completes and when comparison summary is ready.

## Local prototype (until Derek ships creds)

1. Copy `.env.example` → `.env`
2. Use Olivia's provisioned VoiceRun account API key for container-gate prototyping only
3. Swap to Derek's `vrst_` token before sharing run groups externally

## Cleanup convention

- Eval projects: `axp-eval-<variant>-<run-index>` (agent prompt may choose any project dir name)
- Cleanup script deletes agents whose **name** starts with `VOICERUN_EVAL_AGENT_PREFIX` (default `axp-eval-`)
- Run cleanup after grading each batch: `python3 scripts/cleanup-eval-agents.py --dry-run` then without `--dry-run`

## Checklist

- [x] VoiceRun API key in `.env` (`op://Employee/b3k6a6bk6nc4ydagjam7yxl3ea/credential`) — local `vr signin` + `vr get agents` OK
- [ ] Derek shared `vrst_` service token (eval org; optional if using shared Fiveonefour org)
- [ ] Eval org confirmed (`vr context set-org` in sandbox)
- [ ] Cleanup prefix agreed in Slack
- [ ] Container gate passes with Derek's token

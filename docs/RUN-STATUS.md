# Run status (2026-06-16)

## Completed

| Step | Run group | Result |
| --- | --- | --- |
| EDGAR warmup (skill Sonnet 4.6 vs skill Opus 4.8, n=1) | `01KV8G2Q8N0YFF24JEY9BR067N` | 2/2 pass, uploaded |
| Experiment YAML validate | — | `axp validate` passes |
| Skill bundle pinned | — | voicerun-cli 1.6.0, 12 skills + index |
| Local init → validate calibration | — | see [GROUND-TRUTH.md](GROUND-TRUTH.md) |

## Blocked

| Step | Blocker | Action |
| --- | --- | --- |
| VoiceRun smoke / n=5 / n=10 | Was local Docker host-mount flake; was missing remote `files:` on old CLI | AXP 0.4.4 + `files:` in experiment YAML; use `axp run` (platform default) |

## Next commands

```bash
cd /Users/oliviakane/evals/voicerun

op run --env-file=.env -- axp run experiments/voicerun-init-validate-push-skill-opus-4-6-vs-4-8.yaml \
  --variant skill-opus-4-6 -n 1

op run --env-file=.env -- axp run experiments/voicerun-init-validate-push-skill-opus-4-6-vs-4-8.yaml \
  -n 5

python3 scripts/analyze-command-chain.py --run-group .axp/runs/<id> -o reports/command-chain.json
python3 scripts/cleanup-eval-agents.py --dry-run
```

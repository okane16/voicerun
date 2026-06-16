# VoiceRun × AXP design-partner experiment

Cross-model comparison for Derek Caneja (VoiceRun): **scaffold → validate → push** with the `vr setup` skill bundle, Opus 4.6 vs Opus 4.8.

## Prerequisites

1. Copy `.env.example` → `.env` and set `VOICERUN_API_KEY` (1Password: VoiceRun API → `credential`).
2. `axp auth login` (required for remote runs).
3. Optional: `VOICERUN_EVAL_ORG_ID` to pin org in graders.
4. See [docs/CREDENTIALS.md](docs/CREDENTIALS.md).

## Run (AXP platform — default)

`axp run` submits to the platform (managed sandboxes). AXP **0.4.4+** stages `files:` before `setup` via content-addressed upload — skills and grader scripts are declared in the experiment YAML.

```bash
# Validate
axp validate experiments/voicerun-init-validate-push-skill-opus-4-6-vs-4-8.yaml

# Smoke
op run --env-file=.env -- axp run experiments/voicerun-init-validate-push-skill-opus-4-6-vs-4-8.yaml \
  --variant skill-opus-4-6 -n 1

# First results set (pre-pairing)
op run --env-file=.env -- axp run experiments/voicerun-init-validate-push-skill-opus-4-6-vs-4-8.yaml \
  -n 5

# Upload + analyze (platform runs are already in the org; use for partial local runs)
axp upload <run-group-id>
python3 scripts/analyze-command-chain.py --run-group .axp/runs/<run-group-id> -o reports/command-chain.json
```

Local Docker: `axp local run experiments/...yaml -j 2` (artifacts under `.axp/runs/`).

## Cleanup

```bash
python3 scripts/cleanup-eval-agents.py --dry-run
python3 scripts/cleanup-eval-agents.py
```

## Layout

- `experiments/` — AXP experiment definitions
- `skills/voicerun-cli/` — verbatim `vr setup --claude-code` skill bundle (voicerun-cli 1.6.0)
- `scripts/` — grader helpers, trace analysis, agent cleanup

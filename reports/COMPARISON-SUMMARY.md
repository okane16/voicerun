# VoiceRun init → validate → push: comparison summary template

Fill after `n=5` (or `n=10`) per variant. Upload run group with `axp upload <id>` before pairing.

## EDGAR warmup (AXP proof)

Run group `01KV8G2Q8N0YFF24JEY9BR067N` — skill Sonnet 4.6 vs skill Opus 4.8, n=1 each, **2/2 pass**, uploaded.

Trace analysis: [reports/edgar-warmup-command-chain.json](edgar-warmup-command-chain.json)

## VoiceRun experiment status

See [docs/RUN-STATUS.md](../docs/RUN-STATUS.md) — blocked on `VOICERUN_API_KEY` until Derek shares `vrst_…` token.

## Headline

| Variant | Model | Skill | Pass rate (4/4 tests) | Avg off-skill `vr` rate | Failed commands | Avg cost |
| --- | --- | --- | --- | --- | --- | --- |
| skill-opus-4-6 | Opus 4.6 | yes | _TBD_ | _TBD_ | _TBD_ | _TBD_ |
| skill-opus-4-8 | Opus 4.8 | yes | _TBD_ | _TBD_ | _TBD_ | _TBD_ |
| baseline-opus-4-6 | Opus 4.6 | no | _TBD_ | _TBD_ | _TBD_ | _TBD_ |
| baseline-opus-4-8 | Opus 4.8 | no | _TBD_ | _TBD_ | _TBD_ | _TBD_ |

**Skill lift (skill − baseline), same Opus version:**

- Opus 4.6: _TBD_ pass-rate delta; _TBD_ off-skill delta
- Opus 4.8: _TBD_ pass-rate delta; _TBD_ off-skill delta

## Interpretation (2–3 bullets)

1. _Does the vr setup skill hold from Opus 4.6 → 4.8 on scaffold→validate→push?_
2. _Where do models wander off-skill (extra commands, retries, wrong order)?_
3. _Any platform flakes vs model failures?_

## Trace examples

### Example A — skill-opus-4-6 run _N_

- Expected chain: `vr init` → `vr validate` → `vr push --yes`
- Observed: _paste trace excerpt or link to AXP trace_
- Takeaway: _TBD_

### Example B — skill-opus-4-8 run _N_

- Observed: _TBD_
- Takeaway: _TBD_

## Platform failures (exclude from model comparison)

| Run | Variant | Failure mode |
| --- | --- | --- |
| _none yet_ | | |

## Next slice (pairing decision)

- [ ] `vr debug --headless` one scripted turn
- [ ] Handler edit + validate
- [ ] `vr simulate` loop

## Commands used

```bash
python3 scripts/analyze-command-chain.py --run-group .axp/runs/<RUN_GROUP_ID> -o reports/command-chain.json
axp upload <RUN_GROUP_ID>
python3 scripts/cleanup-eval-agents.py --dry-run
```

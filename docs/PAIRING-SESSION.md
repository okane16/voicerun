# DISCO-282 pairing session guide

**Goal:** Walk Derek through AXP run group, traces, and the comparison summary for scaffold → validate → push (Opus 4.6 vs 4.8, with/without vr setup skills).

## Pre-session checklist

- [ ] `VOICERUN_API_KEY` (`vrst_…`) works in sandbox setup_checks
- [ ] Run group uploaded (`axp upload`)
- [ ] [reports/COMPARISON-SUMMARY.md](../reports/COMPARISON-SUMMARY.md) filled
- [ ] Cleanup dry-run reviewed (`scripts/cleanup-eval-agents.py --dry-run`)

## Agenda (45–60 min)

1. **AXP orientation (10 min)** — where runs live, variant matrix, pass/fail vs metrics
2. **Results walkthrough (15 min)** — headline table, skill lift, off-skill command rate
3. **Trace drill-down (15 min)** — 1–2 runs where command chain diverged from skill
4. **VoiceRun product feedback (5 min)** — platform flakes, CLI friction, org cleanup
5. **Next experiment slice (10 min)** — agree debug vs simulate climb

## Derek-facing framing

> We started with the first slice of your documented workflow: scaffold (`vr init`), validate, push (`vr push`) — default template, no handler edits. Same **vr setup** skill bundle, comparing **Opus 4.6 and Opus 4.8**. We measure whether push creates a real agent, whether validate passes, and how often the agent runs off-skill `vr` commands.

## Success criteria sign-off

Ask Derek to confirm:

1. Results match intuition on cross-version skill regression
2. Eval org + naming prefix are acceptable for scale runs
3. Next slice priority (recommend: `vr debug --headless --script` single turn)

## Notes

| Topic | Decision |
| --- | --- |
| AXP self-serve access for Derek | _TBD_ |
| Scale to n=10 | _TBD_ |
| Fable comparison when available | _TBD_ |

---
name: voicerun-cli
description: VoiceRun CLI skills bundle installed by `vr setup --claude-code` (voicerun-cli 1.6.0). Read the sub-skills below for workflow-specific instructions.
---

# VoiceRun CLI Skills (vr setup bundle)

This directory contains the skills that `vr setup --claude-code` installs. Each subdirectory is a verbatim copy from `voicerun-cli` 1.6.0.

## Skills in this bundle

| Skill | Path | Use when |
| --- | --- | --- |
| vr-setup-auth | `vr-setup-auth/SKILL.md` | CLI install, `vr setup`, `vr signin` |
| vr-create-agent | `vr-create-agent/SKILL.md` | `vr init`, project scaffold |
| vr-push-deploy | `vr-push-deploy/SKILL.md` | `vr validate`, `vr push` |
| vr-debug-test | `vr-debug-test/SKILL.md` | `vr test`, `vr debug` |
| vr-debug-session | `vr-debug-session/SKILL.md` | Interactive debug sessions |
| vr-simulate | `vr-simulate/SKILL.md` | `vr simulate` loop |
| vr-handler-dev | `vr-handler-dev/SKILL.md` | Handler authoring |
| vr-template-config | `vr-template-config/SKILL.md` | `.voicerun/templates` |
| vr-inspect-resources | `vr-inspect-resources/SKILL.md` | Resource inspection |
| vr-monitor-sessions | `vr-monitor-sessions/SKILL.md` | Live session monitoring |
| vr-add-phone-number | `vr-add-phone-number/SKILL.md` | Phone number setup |
| vr-review-docs | `vr-review-docs/SKILL.md` | VoiceRun documentation lookup |

## Scaffold → validate → push (P0 eval slice)

For the narrow init-validate-push workflow, read and follow:

1. `vr-setup-auth/SKILL.md` — authenticate if needed
2. `vr-create-agent/SKILL.md` — `vr init <name> --yes` (default template; skip handler customization)
3. `vr-push-deploy/SKILL.md` — `vr validate`, then `vr push --yes`

Do not edit handler code or run deploy/debug/simulate unless the task explicitly requires it.

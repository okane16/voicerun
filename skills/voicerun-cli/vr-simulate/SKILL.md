---
name: vr-simulate
description: Author and run a VoiceRun Simulation end-to-end — define a Simulation resource in .voicerun/templates/, push the code, create a release, and execute the simulation. Use when the user wants to load-test, regression-test, or stress-test a voice agent with a simulated caller.
---

# Create and Run a VoiceRun Simulation

You are helping the user author a `Simulation` resource and drive it through the full VoiceRun lifecycle: write the template, push the code, create a release, and run the simulation. A `Simulation` is an AI driven caller that exercises the agent's live `/ws/entrypoint` route — exactly like a real user would, but scripted by a system prompt.

The four steps below are a hard ordering: `vr simulate` requires an active release for `(agent, environment)`, and a release points at the function created by `vr push`. Skipping a step will fail.

## Step 1: Author the Simulation template

Create or edit a file in `.voicerun/templates/` (e.g. `.voicerun/templates/simulation.yaml`) containing a `kind: Simulation` document. If the project was scaffolded with `vr init`, a starter `simulation.yaml` already exists — edit it rather than creating a duplicate.

Minimum viable shape:

```yaml
apiVersion: voicerun/v1
kind: Simulation
metadata:
  name: happy-path
spec:
  systemPrompt: |
    You are a customer calling support. Ask to reset your password.
    Keep turns short and realistic. Hang up once the issue is resolved.
  numberOfSimulations: 1
```

Multiple simulations can live in the same file (separated by `---`) or in separate files. Each one needs a unique `metadata.name` — that's the handle passed to `vr simulate --name <NAME>`.

### Authoring guidance

- **`spec.systemPrompt` is required.** It drives the simulated caller's behavior turn by turn. Be specific about persona, goal, and exit condition (when to hang up). Vague prompts produce drifting conversations that never terminate.
- **`spec.numberOfSimulations`** sets the fan-out. Each run is a separate `AgentSession`. The CLI does not have a flag to override it at invocation — adjust the value in the template (or in a `values.<env>.yaml` overlay) and `vr release` to change the count.
- **Helm templating is supported** — values from `.voicerun/values.yaml` (and any `values.<env>.yaml` overlay) are interpolated. The starter template uses `{{ .Values.simulation.numberOfSimulations | default 1 }}` so the count can be tuned per environment without editing the template.
- **Test prompt iterations cheaply** by setting `numberOfSimulations: 1` first. Only scale up once a single run looks right.

### List what's currently defined

To see every Simulation resource the project will render (without running anything):

```bash
vr simulate <ENVIRONMENT>
```

Without `--name`, the command renders the templates and prints the available simulations, then exits.

## Step 2: Push the code

```bash
vr push
```

This packages the project, uploads it, and updates `agent.lock` with the new function ID and code checksum. The release in step 3 defaults to whatever function ID is in `agent.lock`, so push **before** releasing if the handler or templates have changed.

If only the simulation template changed (no handler edits), pushing is still required — the release snapshots the rendered manifest, and templates are part of the project bundle.

For full push options (versions, `--new`, `--name`), defer to the **vr-push-deploy** skill.

## Step 3: Create a release

```bash
vr release <ENVIRONMENT>
```

A release ties the just-pushed function to an org-scoped environment at a point in time. The latest release for `(agent, environment)` is implicitly active — that's the one `vr simulate` calls into.

Common variations:

```bash
# Explicit agent + environment
vr release my-agent production

# Use an environment-specific values overlay
vr release production --values prod.yaml

# Skip the unpushed-changes confirmation
vr release production --yes
```

If the user has unpushed local changes, `vr release` warns and prompts — push first unless they specifically want to release the previously-pushed code.

The release prewarms the sandbox before returning, which can take ~30s on a cold environment. That delay is normal.

## Step 4: Run the simulation

```bash
vr simulate <ENVIRONMENT> --name <SIMULATION_NAME>
```

This POSTs the rendered Simulation spec to `/v1/simulations`. The API pre-creates `numberOfSimulations` agent sessions (origin: `simulation`, status: `connecting`) and the `voicerun-simulations` service drives each one as a Gemini-Live caller. The command returns the run ID and the spawned session IDs immediately.

### Common invocations

```bash
# Single run against the active release
vr simulate production --name happy-path

# Explicit agent + pin to a specific release ID
vr simulate my-agent production --name happy-path --release 550e8400-e29b-41d4-a716-446655440000

# Overlay a values file (for local listing/preview) and block until done
vr simulate production --name happy-path --values prod.yaml --wait

# Bulk run, skipping the cost-guardrail prompt
vr simulate production --name stress-test --yes
```

### Simulate options

| Option | Description |
|--------|-------------|
| `--name` | Simulation resource name. Required to actually run; without it, lists available simulations and exits. |
| `--release`, `-r` | Pin to a specific release ID. Defaults to the latest release for `(agent, environment)`. |
| `--values`, `-v` | Values file in `.voicerun/` to overlay for local listing/preview (e.g. `prod.yaml`). The server uses the release's manifest regardless. |
| `--wait` | Block until every spawned session reaches `completed` or `failed`, printing aggregate `k/N terminal` progress. Default: return immediately. |
| `--yes`, `-y` | Skip the cost-guardrail prompt that fires when `spec.numberOfSimulations` > 10. |

### Cost guardrail

If `spec.numberOfSimulations` exceeds 10, the command prompts before queueing — each run consumes STT, TTS, and LLM minutes. Pass `--yes` only when the user has explicitly acknowledged the cost.

## Step 5: Inspect the results

The simulate output prints the run ID and a list of session IDs. Drill in with:

```bash
vr describe session <SESSION_ID>     # full session detail (transcript, events)
vr metrics session <SESSION_ID>      # custom metrics recorded during the run
vr experiments funnel <EXPERIMENT>   # when simulations are tied to an experiment
```

For deep timeline analysis (per-turn latency, errored tool calls, interrupted turns), defer to the **vr-debug-session** skill.

## End-to-end example

```bash
# 1. Edit .voicerun/templates/simulation.yaml — add a `password-reset` simulation.
# 2. Push the updated bundle.
vr push

# 3. Cut a release into staging.
vr release staging

# 4. List what's available, then run one.
vr simulate staging
vr simulate staging --name password-reset --wait

# 5. Inspect a session from the run.
vr describe session <SESSION_ID>
```

## Troubleshooting

- **"No `Simulation` resources found in .voicerun/templates/"** — Add a `kind: Simulation` document to a file under `.voicerun/templates/`. The starter template lives at `.voicerun/templates/simulation.yaml` if the project was scaffolded with `vr init`.
- **"Simulation '<name>' has no spec.systemPrompt"** — Every Simulation requires a non-empty `spec.systemPrompt`. The simulated caller has nothing to do without one.
- **"Simulation not found: <name>"** — The `--name` doesn't match any rendered `metadata.name`. Run `vr simulate <ENVIRONMENT>` (no `--name`) to see what's actually defined after Helm rendering.
- **"Helm is required to render .voicerun/templates/"** — Run `vr setup` to install Helm. Templates are rendered locally before submission.
- **"Environment not found"** — The environment doesn't exist for this org. List with `vr get environments` or create with `vr create environment <name>`.
- **Simulation runs queue but never connect** — The target environment likely has no active release for this agent. Confirm with `vr get releases` and run `vr release <ENVIRONMENT>` if missing. Simulations call the live `/ws/entrypoint`, so a release is mandatory.
- **"Local changes have not been pushed"** during `vr release` — The on-disk code differs from the last `vr push`. Re-push first, or pass `--yes` if the user explicitly wants to release the previously-pushed function.
- **Cost-guardrail prompt fires unexpectedly** — `spec.numberOfSimulations` exceeded 10. Pass `--yes` only after confirming the cost with the user.
- **Run hangs in `--wait` mode** — `--wait` polls for up to 10 minutes. If the run hasn't terminated by then, it times out with a warning; the run continues server-side and can still be inspected by ID.

Walk the user through steps 1–4 in order. Confirm each step succeeded before moving on — a missing release or stale push is the most common cause of a simulation that queues but never produces useful sessions.

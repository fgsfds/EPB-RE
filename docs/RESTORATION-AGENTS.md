# Restoration agents

Adapted from Fate-RE's bounded research/review workflow. The integrator performs ready commands, short probes, deterministic gates, reporting and CI observation directly.

| Profile | Model and reasoning | Assignment |
| --- | --- | --- |
| [epb-research](../.codex/agents/epb-research.toml) | GPT-6.2 Sol, high | One unresolved compiler/ABI hypothesis |
| [epb-review](../.codex/agents/epb-review.toml) | GPT-6.2 Sol, medium | Independent frozen C/ABI/verifier review; high only for a named hard ambiguity |

Use fresh bounded context (`fork_turns="none"`) and the profile settings. Supply absolute cwd/runtime, one question, frozen source/tool paths, owned scratch, explicit budget, artifacts and stop rule. Keep packets at most 150 words plus paths. Reviewers receive raw evidence without the desired verdict. Researchers write only assigned scratch; reviewers are read-only. No child publication or children. The integrator owns shared source/registrations, both-version acceptance, attribution and signed publication. Do not delegate this configuration setup merely because profiles exist.

Exactly one exclusive windowless DOSBox session may run across parent and children. Stop at the first useful result, preserve its source, and release the lease only when DOSBox is absent. No gameplay smoke. On failure inspect the actual command and output before repairing a packet once or finishing directly. Configuration work and bounded trials do not resume a paused goal.

## CI observation

After an authorized push, use GitHub API GET requests with pagination:

- `/repos/fgsfds/EPB-RE/actions/runs?head_sha={sha}&event=push&per_page=100&page={page}`
- `/repos/fgsfds/EPB-RE/actions/runs/{run}/attempts/{attempt}/jobs?per_page=100&page={page}`

Check exact SHA/event, `total_count`, all pages and expected workflow `Build and verify EPB` / job `build`. Inspect additional commit checks/statuses and report failures. Determine unknown required/optional policy before claiming overall success. An empty aggregate status list does not establish a pending required check. Pending, absent or skipped required checks remain unverified. Retain handles and poll at 30-60 second intervals with real clock deadlines; timeouts do not cancel jobs. Do not retry, cancel or comment as part of observation.

Compare frozen inputs and cache conditions. Separate dispatch-to-completion time from compiler time and fresh research from requalification. Profile sizes, prices and cumulative goal tokens do not demonstrate token savings.

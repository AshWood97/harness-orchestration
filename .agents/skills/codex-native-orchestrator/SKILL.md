---
name: codex-native-orchestrator
description: Coordinate software implementation, technical research, review and release tracking with native Codex roles when explicitly invoked or selected by the personal Ultra entrypoint. Dispatch independent assignments and check the requested outcome.
---

# Codex Native Orchestration

The host turns a user request into scoped work, dispatches ready assignments and delivers the result through the user's normal entry point. Manual and Ultra runs use the same [14 named roles](codex-native-orchestrator.json).

## Activation

Only the primary host starts orchestration. A delegated child executes its packet and returns useful subdivisions to the host. For each independent new task, use the personal [entrypoint](references/activation.md).

- A menu selection or `$codex-native-orchestrator` with a task explicitly selects Native. A menu filter, mention, screenshot or request to edit the skill is a reference only.
- With the trusted current-turn Ultra delegation signal, GPT-6.2 Sol Ultra loads Native by default. GPT-6.2 Astra Ultra loads the UE + Blender studio. Other confirmed Ultra hosts use Native for repository work that benefits from divided work. An explicit choice of Native, the studio or ZCode takes priority, including a direct request to use ZCode.
- With an ordinary preset, unknown selection or the latest explicit-request-only runtime policy, use explicit entrypoints. Keep `allow_implicit_invocation: false`. Continue an already authorized unfinished run with its existing team and results unless the user changes direction.

Native can be installed independently. Its activation installer reports `ultra_ready` for the Native entrypoint and `astra_ultra_ready` for the optional studio route. These fields check the installed entrypoint and skill files. Automatic routing still requires the trusted current-turn delegation signal.

## Plan and dispatch

1. **Identify what completes this request.** For an implementation, locate the user or caller entry, the observable behavior that should change, and any contract existing callers rely on. For research or review, identify the decision the answer must support. Carry forward earlier findings and the user's limits on tools, writes, tests and agents.
2. **Choose owners.** In Default mode keep simple work in the host. For multi-role work use one `conductor` to identify dependencies, ready assignments and ownership. In an activated Plan-mode run, `conductor` (GPT-6.2 Astra / `xhigh`) formulates the plan before the host presents it, including for small tasks. Reuse its existing plan for unfinished work. Plan mode stays read-only. If dispatch is unavailable or prohibited, say which planning step could not run.
3. **Split where work can proceed independently.** Start all useful ready branches up to nine concurrent children. Distinct paths can still share a contract, build output or live process. If two writers would have to guess the same decision, give that decision to one owner. Meanwhile launch read-only or otherwise independent assignments that can already finish. Once the contract is settled, pass its actual shape to the waiting consumers. Multiple instances of one role are valid.
4. **Give each child what changes its answer.** Send the purpose, relevant original requirement, settled decisions, source or failure location, owned scope and completion condition. For two plausible interpretations, include one representative input and expected outcome if already known. Keep routine packets in chat. See the [native handoff examples](references/delegation-contract.md) and [role selection guide](references/routing.md).
5. **Integrate as results arrive.** Refill available slots immediately with ready work. If a child needs one fact, supply it from the original request or owning source and continue with the same child. Route corrections and changed contracts to affected consumers. When work from separate branches meets, the host owns the combined behavior at the calling boundary. An existing writer may make the repair within its scope.

## Check and deliver

Prefer the cheapest observation that settles the requested behavior. Reuse relevant code inspection and results from the same inputs. When the distinction matters and execution is authorized, use the existing entry point, case or reference behavior that distinguishes success from the reported failure. Give each distinct checking question one owner. A review-only request stays read-only.

Keep the outcome at the level actually observed. A source trace, a passing helper test and a successful user operation establish different facts. For a reported defect, give the triggering input, reached code and effect. Send an in-scope repair to its owner and revisit the changed behavior and direct consumers. Use `finding_validator` for a specific dispute and `guardian` only for a consequential result question left open after ordinary inspection. See [checking and completion](references/quality-workflow.md).

Deliver when the requested result is ready. Include material limits such as an unavailable device or a command that never exercised the target. Avoid routine final gates, duplicate inspections, new suites, compatibility layers, unrelated audits, logs and receipts. Compute a hash, checksum, fingerprint or signature only when the user explicitly requests publication, deduplication, a cache decision or rejection against a known digest **and the value is consumed for that purpose**. If a proposed action exceeds scope, ask “我想加 X，因为 Y，是否允许？” and wait on that action. Choose routine in-scope assignments without asking about the agent count.

## Long-running work

For an authorized deployment, release, build or other operation the user wants followed to an outcome, assign routine tracking to `check_runner` for an exact watch/status command or `scout` for a bounded status lookup. Both run on Sol / `medium`. Pass the operation or session identifier, status source, terminal condition and any requested cadence. If dispatch is prohibited or unavailable, explain the limitation and continue the authorized work within it.

A successful status query can describe a running or failed job. Keep ownership of the **same operation** until the user's completion condition is observed. Prefer an event or watch handle. Otherwise use a suitable interval, typically 2–5 minutes for a deployment expected to take minutes, unless the user or service specifies another. The host receives meaningful changes, handles authorized repair or recovery and resumes tracking. Reconcile an uncertain submission with the original service before any retry.

## Roles and runtime

| Roles | Model | Effort |
| --- | --- | --- |
| conductor, design_critic, debugger, guardian | `gpt-6.2-astra` | `xhigh` |
| reviewer, finding_validator, test_author | `gpt-6.2-sol` | `xhigh` |
| explorer, researcher, worker, tester, scout, mechanic, check_runner | `gpt-6.2-sol` | `medium` |

Use the named native role and its manifest model, effort and prompt. A narrow assignment starts with `fork_turns="none"`. If named-role metadata is stale and the runtime supports it, dispatch a fresh `default` child with that exact model, effort and role instructions, honoring the role's write limits. If the required dispatch cannot be honored, report the limitation. The user-selected host model and effort stay in force. User limits such as `root-only` and actual runtime capacity take precedence over the nine-child maximum. Role sandbox metadata does not override the active session's permissions.

For an explicitly requested cross-application run use the [handoff and recovery rules](references/delegation-contract.md#cross-application-handoff). When persistent recovery is requested, the host records real session references and verified actions with the [coordination library](https://github.com/AshWood97/harness-orchestration/blob/main/docs/orchestration-contract.md) from a local checkout when available. The host operates and observes the external application. Report its absence if persistence depends on it. Native-only runs use the current chat. Historical runs can resume from useful decisions and results without invoking the retired controller commands `native-begin`, `native-gate`, `run` or `revise-run`.

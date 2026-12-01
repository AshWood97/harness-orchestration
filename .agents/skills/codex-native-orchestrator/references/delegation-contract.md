# Delegating and receiving work

The role prompt defines the child's method and permissions. The packet supplies what this child needs to finish the assignment. Use chat for native work.

## A packet the recipient can act on

Give the user-facing goal and the narrow result this owner owes. Say who will use the result and which decision it unlocks when those facts change the search or implementation. Include the relevant original requirement, paths or version, established evidence and the observable completion condition. For writers, identify owned files or resources, shared contracts and any concurrent neighbor. Carry over the user's limits. A short packet is sufficient when inputs are settled.

For example, a useful `explorer` assignment would be “Trace where keyboard Save Data reaches disk in the desktop client. The menu already preserves the selected profile. The writer needs the first point where the keyboard path drops it. Return the handler, the call into persistence and the relevant field. Read only.” Once the answer is available the writer can reuse it directly.

Dispatch narrow work with `fork_turns="none"` when supported. Send the exact recipe to `mechanic` and the exact command, working directory and completion condition to `check_runner`. When a child has enough information to start, dispatch it immediately. If context is missing from the packet, the child tells the host which fact it needs and what work it has already finished.

## What the host does with the reply

| Child's actual situation | Host action |
| --- | --- |
| An answer or change is complete | Use the returned path, behavior or observed result. Pass the decision and relevant evidence to its actual consumer. |
| One input or interface decision is missing | Retrieve it from the request, source or responsible owner. Use `send_message` for a running child or `followup_task` for a finished child whose context still fits. Only the user's own decision or an actual scope change goes back to the user. |
| A useful part is complete and another part failed | Keep the completed part. Identify the cause, affected work and next authorized repair. If a shared input changes, notify and recheck only the affected consumers. |
| A command finished while the operation continues, or its outcome is unknown | Keep the session or job identifier and last observed service state. Follow the same operation to the requested terminal condition. Reconcile a lost response before any resubmission that could repeat a write. |

Reports can be ordinary prose. Return the answer, what it rests on, and any material gap. Use a direct source location or a short observation so the next owner can use it without replaying an entire transcript. On a correction, pass the changed requirement to the active owner. When repeated exchanges expose a shared decision, put the dependent work under one owner and continue independent branches. A result based on the earlier requirement still describes that earlier work.

Children work only on their packet and return useful further subdivisions to the host. Read-only roles deliver evidence. Writers keep within their assigned ownership. For a command that needs to accept messages while running, use a short initial yield and preserve the session. Select wait intervals that allow timely follow-up while avoiding duplicate polling. Each user request retains its own limits on scope, tests and side effects.

## Cross-application handoff

When the user requests coordination across applications, associate each logical task with a stable `task_id` and each execution or retry with its own `attempt`. Carry `plan_revision` and the relevant interface or input artifact revisions, plus the real provider, entrypoint and native session reference when available. Never invent a platform session ID. Include the objective, completion conditions, `verification_owner`, workspace, `owned_paths` and `shared_resources`, `effective_constraints` (applicable user and project rules, allowed actions and prohibited actions), and the allocated `child_budget` for the resources actually used. Native-only tasks may keep their existing concise in-conversation packet.

A result identifies its task and attempt, gives `status` as `completed`, `partial`, `blocked`, `failed` or `cancelled`, and reports a summary, actual changes and checks, unresolved items and artifact references. Include a `delivery_revision` that identifies the specific delivery when one exists. Add `verdict` only when the assignment asks for a judgment. Execution completion is not acceptance: the designated verifier accepts or requests repair against that delivery. Retain an unparseable result and check the original session instead of repeating a write to obtain a cleaner response.

The host retains overall budget and assigns portions for external sessions, internal agents, shared resources, writers, retries, time and UI control as applicable. Treat these as coordination constraints unless the actual host enforces them; reserve the allocated internal capacity when usage cannot be observed. Each shared path or resource has one active writer; independent scopes may proceed concurrently. A task's cancellation or loss of contact does not prove the writer stopped, so retain its ownership until stopped or use an isolated workspace and reconcile before integration.

For requested persistent cross-application coordination, keep only the minimum recovery state outside the repository: task and attempt identity, real session references, current ownership, dependency and delivery revisions, accepted results and pending interactions. Reconcile an uncertain submission in the original host before retrying. A late result from a superseded attempt does not replace the current result or unblock downstream work. When an interface or delivery changes, invalidate only affected consumers and checks; if the impact is unknown, recheck direct consumers. Do not treat a base commit alone as identifying uncommitted changes.

Design reference for ongoing review: [DeepSeek dsh-superagent research prototype](https://github.com/deepseek-ai/dsh-superagent-prototype), especially its execution and authorization documentation. It is experimental and runs on DeepSeek Harness; adapt relevant ideas to Codex and the user's constraints rather than treating it as a runtime dependency.

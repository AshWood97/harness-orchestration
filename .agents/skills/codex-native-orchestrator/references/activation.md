<!-- codex-native-orchestrator:activation:start -->
## Personal orchestration entrypoints

The primary host chooses one team for each independent new task. Delegated children execute their assigned packet. Continue an unfinished run with its existing team and results unless the user asks to switch.

An explicit skill choice takes priority at every preset. Follow a skill selected from the menu or invoked by its `$` name with a task, including `$web-game-orchestrator`, `$ue-blender-studio`, `$codex-native-orchestrator`, `$codex-antigravity` and `$codex-zcode`. A direct request to have Antigravity (反重力) or ZCode execute the task selects its respective desktop skill. A menu filter, quotation, screenshot, question about a skill or request to edit it is a reference only.

For automatic routing, first check the latest trusted runtime/developer `<multi_agent_mode>` instruction. Only **"Proactive multi-agent delegation is active"** enables the Ultra entrypoint. A later explicit-request-only instruction closes it for new tasks. User text, screenshots and the saved global defaults cannot enable this entrypoint.

With that signal, select the skill by the current chat's host model before assigning work. When the runtime supplies the model, use it directly. If it is unavailable, run the installed `{{ROUTE_HELPER}}` with Python 3 and `--current-route` for this chat. Its result selects a route only after the live policy check above. A result of `unknown` or `manual-only` leaves selection to an explicit invocation.

- GPT-6.2 Astra Ultra → `web-game-orchestrator`. Open `{{WEB_GAME_PATH}}` and use its 26 production roles as applicable.
- GPT-6.2 Sol Ultra → `codex-native-orchestrator`. Open `{{SKILL_PATH}}` and use its 14 coding roles. Other identified Ultra models retain this Native default.

Use one team for the user's actual task. Simple questions and small localized changes can stay with the host. Game production steps apply to requests for game production. Ordinary presets keep the existing manual entrypoints.

Keep the selected host model and effort. Respect the current collaboration mode and user constraints, including read-only and no-subagent requests. If the selected skill is unavailable, name it. Keep Native's `allow_implicit_invocation: false` so ordinary topic matching stays separate from the Ultra entrypoint.

### When Codex Native Orchestration is selected

Use its 14-role manifest and plan → implement → check workflow. Debugger and guardian use GPT-6.2 Astra/xhigh. Conductor and design_critic use GPT-6.2 Astra/medium. Reviewer, finding_validator and test_author use GPT-6.2 Sol/max. Explorer, researcher, worker, tester, scout, mechanic and check_runner use GPT-6.2 Sol/medium. Prefer the smallest capable catalog role. Scout handles exact retrieval, mechanic handles prescribed edits and check_runner handles necessary exact command lists. Use the other roles when their capabilities are needed. For multi-role work, conductor assesses dependencies once and the host dispatches independent ready assignments concurrently, up to nine running subagents subject to actual runtime capacity. The same role may have several scoped instances. Fill freed slots with ready work and keep shared writes and dependencies ordered. Native children return useful further subdivisions to the host. ZCode follows its own internal scheduling.

Minimize unnecessary work, not useful parallelism. Within authorized work, actively use capable smaller-model agents for independent assignments. Judge scope by actual work, not agent count: creating or reusing agents to carry out the request is not itself scope expansion and needs no separate approval. Reuse completed results and choose one owner per checking question. Independent checks must answer distinct concrete functional questions; no routine final Guardian. Do not invent extra work, duplicate checks, or add unnecessary tests, full reviews, unsolicited security audits, defensive wrappers, compatibility layers, future abstractions, extra verification layers, files or logs for reassurance. Keep the skill's explicit-request-and-actual-consumer boundary for hashing. Review stays read-only; explicit no-tests/read-only/no-subagent instructions take precedence. Ask “我想加 X，因为 Y，是否允许？” only before an action whose actual work or permissions exceed the authorized scope, then wait on that action.
<!-- codex-native-orchestrator:activation:end -->

# Harness Orchestration

**Focused multi-agent workflows for Codex, Qoder, and ZCode.**

Plan dependencies, delegate independent work, and inspect concrete results—with scoped roles, explicit ownership, and bounded concurrency.

[Quick start](#choose-your-platform) · [中文文档](#中文) · [English guide](#english) · [Changelog](CHANGELOG.md) · [MIT License](LICENSE)

## Why Harness Orchestration?

- **Purpose-built roles:** separate planning, exploration, implementation, review, and targeted verification.
- **Dependency-aware parallelism:** dispatch ready assignments, reuse suitable agents, and refill available slots without conflicting writes.
- **Proportionate checking:** one owner per concrete question; no mandatory review chain or full test suite.
- **Native platform integration:** prompts and configuration for each host, preserving its actual capabilities and user permissions.

## Choose your platform

| Integration | Start here | Execution model |
| --- | --- | --- |
| Codex Native | [Install and invoke the skill](#安装) | 14 named roles; fixed role models; up to nine concurrent subagents plus the host |
| Web Game Orchestrator | [Select the skill](.agents/skills/web-game-orchestrator/SKILL.md) | 26 roles for browser-game development, review, and playtesting |
| UE + Blender Studio | [Install and run](#ue--blender-studio) | 28 specialist roles with direct dispatch or production planning |
| Qoder / Qoder CN | [Plugin host setup](qoder/README.md) | 14 independent roles; session model inheritance; optional five-person core team |
| ZCode | [Role package and installer](zcode/README.md) | One proactive orchestration configuration, with ten custom and two built-in roles |
| Codex → Antigravity | [Desktop workflow](.agents/skills/codex-antigravity/SKILL.md) | Dispatch to Orchestrator in a local Antigravity conversation |
| Codex → Qoder CN | [Desktop workflow](.agents/skills/codex-qoder/SKILL.md) | Codex coordinates visible Qoder CN desktop tasks |
| Codex → ZCode | [Desktop workflow](.agents/skills/codex-zcode/SKILL.md) | Codex coordinates visible ZCode desktop tasks |

Choose only the integration you need. This repository supplies skills, role prompts, configuration, and an optional local cross-application coordination library; desktop applications remain responsible for task execution. Accounts, model access, and platform permissions remain with the host application.

For cross-application long-running work, see the [coordination contract and local state library](docs/orchestration-contract.md). Desktop actions must still be performed and confirmed in the actual application; the optional ZCode hook observes supported events only and has not been verified on every installation.

```text
User task → Host coordinator → Plan dependencies → Dispatch ready roles → Consolidate results
                                               ↳ Shared writes stay ordered
```

**Qoder v1.1.5 source:** select the plugin-host **orchestrator** before sending a new task and verify which of the 14 roles the host actually exposes. The previous v1.1.4 was checked in Qoder CN 0.5.2 with one real scout dispatch and same-session continuation; that does not establish v1.1.5 runtime behavior or interruption recovery. [Quick start and evidence boundaries](qoder/README.md); the linked v1.1.2 release is historical.

**中文简介：** 面向 Codex、Qoder 和 ZCode 的多角色编排配置。先规划依赖，再并行派发独立任务，以明确的文件归属和针对性检查完成交付。ZCode 使用一套积极、按需分工的规则；各平台保留自己的模型及权限边界。

## 中文

这个仓库提供六个独立安装、按任务选择的 Codex skill、一套 [ZCode 角色编排包](zcode/README.md)，以及 [Qoder 插件](qoder/README.md)。仓库现名为 [AshWood97/harness-orchestration](https://github.com/AshWood97/harness-orchestration)，曾用名为 `codex-three-paths`、`codex-zcode-orchestration`。

| Skill | 用途 |
| --- | --- |
| [Codex Native Orchestration](.agents/skills/codex-native-orchestrator/SKILL.md) | 由规划者按需选择原生 Codex 角色，完成实现与检查。 |
| [网页游戏多角色编排](.agents/skills/web-game-orchestrator/SKILL.md) | 用 26 个岗位开发、审核和试玩 HTML、Canvas、WebGL 或 WebGPU 游戏。 |
| [UE + Blender 大型游戏工作室](.agents/skills/ue-blender-studio/SKILL.md) | 按制作阶段派发 UE、Blender、美术、玩法、测试与交付岗位。 |
| [Codex ZCode](.agents/skills/codex-zcode/SKILL.md) | 通过 ZCode 桌面执行任务，并由 Codex 验收。 |
| [Codex Antigravity](.agents/skills/codex-antigravity/SKILL.md) | 用 `$codex-antigravity` 或直接说“让反重力执行”，通过桌面调用 Orchestrator。复杂规划用 Sol max，长期跟踪用 Luna medium。 |
| [Codex Qoder](.agents/skills/codex-qoder/SKILL.md) | 在 Qoder CN 桌面创建或续接可见任务，由 Codex 验收。 |

### 安装

在 Codex 中使用内置 `$skill-installer`，从本仓库安装需要的路径：

```text
仓库：AshWood97/harness-orchestration
路径：.agents/skills/codex-native-orchestrator
      .agents/skills/codex-zcode
      .agents/skills/codex-antigravity
      .agents/skills/codex-qoder
      .agents/skills/ue-blender-studio
      .agents/skills/web-game-orchestrator
```

skill 安装到 `${CODEX_HOME:-~/.codex}/skills/`。已有同名安装时先检查个人改动。Codex ZCode 使用本机 ZCode 桌面应用和当前运行时的原生电脑控制工具；执行任务不需要安装或注册旧 bridge/MCP。旧 bridge 文件及配置不会由此技能自动卸载或更改。

Native 的 skill 安装和命名 agent 配置是两步；按下方 Native 部分部署固定角色与入口，再开始新会话。调用 skill 不改变用户选择的主会话模型。

### Codex ZCode 使用

从技能菜单选择 **Codex ZCode**、用 `$codex-zcode` 加任务，或直接要求 Codex 使用 ZCode。讨论 ZCode、引用内容或普通任务复杂度不会启用它。实际的 ZCode 调用优先于 Ultra 自动路由。

完整的既有任务书可直接执行；需要规划时由规划代理制定任务与依赖。主 Codex 核对授权、协调和验收；Luna `max` 可代发已定任务、跟踪会话并汇报。按交付风险选择必要的实际验证；确定性小改动可由主控直接检查差异。互不冲突的已就绪任务尽可能在同一项目的多个 ZCode 会话中并行执行，依赖满足后及时补位；实际并发能力以桌面界面和运行环境为准。

通过 ZCode 桌面创建可见任务并保留原生历史；未指定执行模型时保留界面当前选择，指定时在界面选择。派单、跟踪、权限处理和续接都使用桌面界面，不使用旧 MCP、bridge 脚本或 app-server。普通稳定任务默认每 5 分钟巡检，符合条件时退至 10 分钟；关键依赖为 3 分钟，交互或收尾仅短时加频。Luna 合并汇报，主控减少无新交付时的重复检查；巡检周期不等于模型调用周期。操作与控制权交接详见 [skill](.agents/skills/codex-zcode/SKILL.md) 和[桌面操作参考](.agents/skills/codex-zcode/references/operations.md)。

### Native 角色与使用

| 角色 | 模型 | 推理强度 |
| --- | --- | --- |
| debugger、guardian | `gpt-6.2-astra` | `xhigh` |
| conductor、design_critic | `gpt-6.2-astra` | `medium` |
| reviewer、finding_validator、test_author | `gpt-6.2-sol` | `max` |
| explorer、researcher、worker、tester、scout、mechanic、check_runner | `gpt-6.2-sol` | `medium` |

主会话派发能独立完成的任务，最多同时运行 9 个子代理。派单给出可观察的结果、所有权和接手者。各分支使用同一份已定接口。主会话核对从用户入口到实际结果的路径。部署跟踪区分查询结果与部署状态。[14 岗派单指南](.agents/skills/codex-native-orchestrator/references/routing.md)

把仓库中 `.agents/skills/codex-native-orchestrator/roles/*.toml` 复制到个人 `CODEX_HOME/agents`。按[角色清单](.agents/skills/codex-native-orchestrator/codex-native-orchestrator.json)把 `config_values` 合并到个人 `CODEX_HOME/config.toml`，保留其他键和主会话模型。开始新会话加载角色。

### UE + Blender 工作室

从菜单选择 **UE + Blender 大型游戏工作室**，或使用 `$ue-blender-studio`。工作室有 28 个岗位，游戏设计、美术和技术总监制定核心标杆时用 Astra `xhigh`，按既定标杆评审时用 Astra `medium`。其他制作人与总监默认用 Astra `medium`。Sol 专业岗按任务使用 `max` 或 `medium`。最多同时运行 9 个子代理。岗位提示词、制作配方和工具在技能目录；离线知识库由各自的本机安装维护。[岗位名册](.agents/skills/ue-blender-studio/references/roles.md) · [知识库设置](.agents/skills/ue-blender-studio/references/offline-knowledge.md)

### Codex Ultra 入口

当前运行时启用 Ultra 主动委派时，GPT-6.2 Astra Ultra 自动加载 26 岗网页游戏编排，GPT-6.2 Sol Ultra 自动加载 14 岗通用 Coding 编排。其他已识别的 Ultra 模型沿用通用编排。显式选择的技能优先。安装上述两个技能后，用 Native 随附的安装器启用入口。

```sh
python /absolute/path/to/CODEX_HOME/skills/codex-native-orchestrator/scripts/install_activation.py --apply
```

安装器更新个人 `AGENTS.md` 的标记区块。去掉 `--apply` 可预览状态。自定义安装目录分别用 `--skill-dir`（通用）和 `--web-game-skill-dir`（网页游戏）指定。普通档位可从技能菜单或用 `$codex-native-orchestrator` 手动启用通用编排。[入口规则](.agents/skills/codex-native-orchestrator/references/activation.md)

### ZCode 角色编排

[ZCode 角色包](zcode/README.md)独立于 Codex ZCode 桌面接入，当前源码 3.0.0 提供一套规则、十个自定义角色和 Explore、general-purpose 两个内置角色。主 Agent 对适合分工的任务积极派发独立工作，按实际依赖最多并发四个子角色，并锁定接口和文件归属；简单任务可直接完成，不为凑波次增加未授权的测试或审查。此前 [Turbo 2.0 Release](https://github.com/AshWood97/harness-orchestration/releases/tag/zcode-v2.0.0) 为历史版本，不代表 3.0.0 已发布 Release。

安装器先预览并保留主规则受管区块外的个人内容，默认保留角色已有模型设置。十个自定义角色开启 `injectAgentsMd`；主 Agent 仍须传递任务特有的约束，并向内置 Explore 明确传递适用的项目和用户规则。步骤见 [ZCode 安装说明](zcode/README.md)。

### Qoder 角色编排

[Qoder v1.1.5 源码](qoder/README.md)提供一个插件宿主 orchestrator 和 14 个独立专业角色。新会话在发送首条消息前选择并确认 **orchestrator（主协调器／插件宿主）**，先检查实际可用类型，再用完整 `harness-orchestration:<role>` 标识派发。用户级 Harness Orchestration 与插件宿主的装载范围不同，不能仅凭设置页可见认定可调用。[历史 v1.1.2 Release](https://github.com/AshWood97/harness-orchestration/releases/tag/qoder-v1.1.2) · [历史同事复用指南](qoder/Harness-Orchestration-1.1.2-同事复用指南.md)

用户报告 **v1.1.1** 的同一宿主会话 18 次实际派发全部成功，分五批执行，最多四个并发；v1.1.4 在 Qoder CN 0.5.2 中实际暴露 14 个角色并成功派发一次 scout。v1.1.5 源码要求中断或换模型后复用有效计划与结果、仅恢复未完成任务；重派写入前核对实际文件。上述历史观察不证明新版或恢复场景已实测。保持当前模型/provider，共享写入串行、子角色不再委派；修改插件后升版本并重装，再验证新会话。具体步骤、Agent Team 区别和验证范围见 [Qoder 指南](qoder/README.md)。

### 公开仓库与验证范围

本仓库只包含源码、文档、占位符示例和测试。不要提交 API key、个人配置、私有模型目录、任务 brief、运行日志或报告。保留的 Codex ZCode bridge 测试覆盖旧的本地协议和安装行为，不验证当前桌面操作或多会话并发；实际并发需在真实任务中核实。

CI 覆盖 Native、Qoder、ZCode 与跨应用协调的相关变更，运行配置、安装器和协调状态测试。模拟检查不代表桌面客户端的实机验证。见[变更记录](CHANGELOG.md)。

## English

This repository provides six Codex skills installed and selected independently, a [ZCode role package](zcode/README.md), and a [Qoder plugin](qoder/README.md). The repository is [AshWood97/harness-orchestration](https://github.com/AshWood97/harness-orchestration), previously `codex-three-paths` and `codex-zcode-orchestration`.

| Skill | Purpose |
| --- | --- |
| [Codex Native Orchestration](.agents/skills/codex-native-orchestrator/SKILL.md) | Let the planner select native Codex roles for scoped implementation and inspection. |
| [Web Game Orchestrator](.agents/skills/web-game-orchestrator/SKILL.md) | Dispatch 26 roles for development, review, and playtesting of HTML, Canvas, WebGL, and WebGPU games. |
| [UE + Blender Studio](.agents/skills/ue-blender-studio/SKILL.md) | Dispatch Unreal, Blender, art, gameplay, QA, and release specialists. |
| [Codex ZCode](.agents/skills/codex-zcode/SKILL.md) | Run visible tasks through the ZCode desktop and have Codex inspect results. |
| [Codex Antigravity](.agents/skills/codex-antigravity/SKILL.md) | Invoke `$codex-antigravity` or ask Antigravity to execute a task. The desktop skill selects Orchestrator, with Sol max for planning and Luna medium for monitoring. |
| [Codex Qoder](.agents/skills/codex-qoder/SKILL.md) | Create or continue visible Qoder CN desktop tasks and have Codex inspect results. |

### Install

Ask the built-in `$skill-installer` in Codex to install the paths you need from this repository:

```text
Repository: AshWood97/harness-orchestration
Paths: .agents/skills/codex-native-orchestrator
       .agents/skills/codex-zcode
       .agents/skills/codex-antigravity
       .agents/skills/codex-qoder
       .agents/skills/ue-blender-studio
       .agents/skills/web-game-orchestrator
```

Skills install into `${CODEX_HOME:-~/.codex}/skills/`. Inspect an existing installation before replacing personal changes. Codex ZCode uses the local ZCode desktop app and the current runtime's native computer-control tools; executing tasks does not require installing or registering the old bridge/MCP. The skill does not automatically uninstall or change existing bridge files or configuration.

Native skill installation and named-agent configuration are separate steps. Deploy its fixed roles and entrypoint as described below, then start a new session. Invoking the skill does not change the selected host model.

### Use Codex ZCode

Select **Codex ZCode** in the skill menu, invoke `$codex-zcode` with a task, or directly ask Codex to use ZCode. Discussion, quoted content and ordinary task complexity do not activate it. An actual ZCode invocation takes priority over automatic routing in Ultra.

A complete existing task brief may go directly to execution; use a planning agent when planning is needed. The host Codex checks authorization, coordinates and accepts results; Luna `max` can send approved tasks, monitor sessions and report back. Choose product validation according to the delivery; the host may inspect deterministic small changes directly. Ready, non-conflicting tasks run in parallel in separate ZCode sessions where possible, and newly unblocked work starts promptly. Actual concurrency depends on the desktop interface and runtime.

Create visible tasks in the ZCode desktop and preserve their native history. Keep the current execution model shown in the interface unless the user specifies another, in which case select it there. Dispatch, tracking, permissions and continuations use the desktop interface rather than the old MCP, bridge scripts or app-server. Stable tasks are checked every 5 minutes, backing off to 10 when eligible; critical dependencies use 3 minutes, with brief faster checks for interactions or completion signals. Luna batches reports and the host avoids redundant checks without new deliverables. UI polling intervals do not imply identical model-call intervals. See the [skill](.agents/skills/codex-zcode/SKILL.md) and [desktop operations reference](.agents/skills/codex-zcode/references/operations.md) for the workflow and control handoff.

### Native roles and workflow

| Roles | Model | Effort |
| --- | --- | --- |
| debugger, guardian | `gpt-6.2-astra` | `xhigh` |
| conductor, design_critic | `gpt-6.2-astra` | `medium` |
| reviewer, finding_validator, test_author | `gpt-6.2-sol` | `max` |
| explorer, researcher, worker, tester, scout, mechanic, check_runner | `gpt-6.2-sol` | `medium` |

The host dispatches independent assignments across up to nine concurrent children. Each assignment identifies the observable result, owner, and consumer. Related branches share settled interfaces. The host checks the normal user entry through to its result. Release tracking distinguishes a successful query from the job state. [14-role dispatch guide](.agents/skills/codex-native-orchestrator/references/routing.md)

Copy `.agents/skills/codex-native-orchestrator/roles/*.toml` to personal `CODEX_HOME/agents`. Merge `config_values` from the [role manifest](.agents/skills/codex-native-orchestrator/codex-native-orchestrator.json) into personal `CODEX_HOME/config.toml`, preserving other settings and the host model. Start a new session to load the roles.

### UE + Blender Studio

Select **UE + Blender 大型游戏工作室** in the skill menu or invoke `$ue-blender-studio`. The studio has 28 roles. The game, art, and technical directors use Astra `xhigh` to set core benchmarks and Astra `medium` to assess work against established ones. The other producers and directors default to Astra `medium`. Sol specialists use `max` or `medium` according to the assignment. Up to nine subagents run concurrently. The skill includes role prompts, production recipes, and tools. Offline knowledge is maintained separately on each installation. [Role roster](.agents/skills/ue-blender-studio/references/roles.md) · [Knowledge setup](.agents/skills/ue-blender-studio/references/offline-knowledge.md)

### Codex Ultra entrypoints

When the current runtime enables Ultra proactive delegation, GPT-6.2 Astra Ultra automatically loads the 26-role Web Game Orchestrator and GPT-6.2 Sol Ultra loads the 14-role Native coding skill. Other identified Ultra models keep the Native default. Explicit skill choices take precedence. Install both skills, then apply the entrypoint with the Native installer.

```sh
python /absolute/path/to/CODEX_HOME/skills/codex-native-orchestrator/scripts/install_activation.py --apply
```

The installer updates the marked section in personal `AGENTS.md`. Omit `--apply` to check its status. For custom install locations use `--skill-dir` for Native and `--web-game-skill-dir` for Web Game Orchestrator. Other presets can select Native from the skill menu or use `$codex-native-orchestrator`. [Entrypoint rules](.agents/skills/codex-native-orchestrator/references/activation.md)

### ZCode role orchestration

The [ZCode role package](zcode/README.md) is independent of the Codex ZCode desktop integration. Current source version 3.0.0 supplies one proactive rule set, ten custom roles, and the built-in Explore and general-purpose roles. The host delegates independent work when useful, dispatches up to four ready subagents, settles interfaces and owned paths, and avoids unrequested tests or reviews. The previous [Turbo 2.0 release](https://github.com/AshWood97/harness-orchestration/releases/tag/zcode-v2.0.0) is historical; no 3.0.0 Release is implied.

The installer previews changes, preserves personal guidance outside its managed block and keeps existing role model choices by default. Custom roles enable `injectAgentsMd`; the host still passes task-specific constraints and explicitly provides applicable project and user rules to the built-in Explore role. See the [ZCode installation guide](zcode/README.md).

### Qoder role orchestration

The [v1.1.5 plugin source](qoder/README.md) supplies an **orchestrator plugin host plus 14 specialist roles**. Select and confirm orchestrator before the first message in a new chat, then inspect actual tool-visible agent types before dispatching namespaced roles. The user-level Harness Orchestration session is not interchangeable with the plugin host. [Historical v1.1.2 release](https://github.com/AshWood97/harness-orchestration/releases/tag/qoder-v1.1.2) · [Historical colleague guide](qoder/Harness-Orchestration-1.1.2-同事复用指南.md).

The user reported 18 successful real delegations with **v1.1.1** in one host session, batched with at most four concurrent tasks; v1.1.4 exposed 14 roles and successfully dispatched one scout in Qoder CN 0.5.2. The v1.1.5 source calls for reusing valid plans and results after interruption or a model switch and checking actual changes before redispatching writes. Those historical observations do not establish the new version or recovery behavior. Preserve the session model/provider, serialize shared writes, and prevent child delegation. After plugin changes, bump the version and reinstall; toggling enabled may retain a stale roster. See the guide for setup, evidence boundaries, and the distinction from Agent Teams.

### Public repository and verification limits

This repository contains source, documentation, placeholder examples and tests. Do not commit API keys, personal configuration, private model catalogs, task briefs, run logs or reports. The retained Codex ZCode bridge tests cover the old local protocol and installation behavior; they do not verify the current desktop workflow or multi-session concurrency, which must be checked in a real task.

CI covers Native, Qoder, ZCode and cross-application coordination changes with configuration, installer and coordination-state tests. Simulated checks do not establish desktop behavior. See the [changelog](CHANGELOG.md).

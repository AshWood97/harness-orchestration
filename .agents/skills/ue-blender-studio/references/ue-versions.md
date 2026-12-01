# 按引擎版本查资料和派单

先记录工程 `.uproject` 的 EngineAssociation、编辑器 `Engine/Build/Build.version` 的补丁与 Changelist，以及目标包日志中的版本。自编译分支另记提交。没有升级任务时沿用工程版本。

优先使用项目资料、目标编辑器和同版官网。已有本机知识库时，可按工程版本选用。[同版资料与可选知识设置](offline-knowledge.md)

| 版本 | 官方入口 | 社区入口与使用条件 |
| --- | --- | --- |
| UE 5.8 | [Epic 5.8 手册](https://dev.epicgames.com/documentation/unreal-engine/unreal-engine-5-8-documentation?application_version=5.8) · [读取原生编辑器技能](editor-control.md#读取项目实际提供的-epic-技能) | 查实际制作问题及对应的工具和平台条件。按实际启用的插件和工具 schema 编辑，保存后重新加载并在玩家路线验收。 [Epic 5.8 发布说明](https://www.unrealengine.com/news/unreal-engine-5-8-is-now-available?lang=zh-CN) |
| UE 5.9 | [Epic 5.9 手册](https://dev.epicgames.com/documentation/unreal-engine/unreal-engine-5-9-documentation?application_version=5.9)。逐条核对 API 参考的版本和工具成熟度。 | Blueprint 图、Chooser、StateTree、Dataflow、Unreal MCP、Unreal Canvas 或 Wasm 试验要记具体 Preview 构建，并用同版副本确认入口和可玩结果。 [Epic Preview 2 公告与构建号](https://forums.unrealengine.com/t/preview-2-unreal-engine-5-9-preview/2852840?page=3) |
| UE6 | 以 Epic 公告核对开发分支、适用范围与手册状态。 | 可做迁移影响梳理。Epic 2026-11-20修订了 6 月的 Blueprint 与 Actor 并存安排，明确 UE6 及其 Early Access 的 Gameplay 框架采用 Verse 与 Scene Graph。 [Epic 11 月更新](https://www.unrealengine.com/news/an-update-on-blueprints-and-the-path-to-ue6) · [Epic 6 月路线图](https://www.unrealengine.com/news/the-road-to-ue-6) |

## 把检索结果变成游戏内验收

| 岗位 | 官方检索问题与社区专题 | 游戏内回传 |
| --- | --- | --- |
| 美术总监、材质灯光、特效、性能 | 查当前渲染路径对 Lumen、MegaLights、Substrate 或 Niagara 的平台条件。从当前项目的渲染条件和玩家镜头选代表问题。 | 同镜头静帧与运动片段，附实际渲染路径。涉及手游预算时提供目标设备帧时和剪影、脸部阴影或预警可读性。 [渲染选择与 A/B](render-decisions.md) |
| 角色、绑定、动画、管线 | 核对 Blender 的网格或绑定 API，以及同版 UE 的 Skeletal Mesh、Control Rig、IK Retargeter、Sequencer 或导入接口。对照本项目的骨架约定、导入预设和在用动作。 | 正式骨架、重导入引用和代表动作结果。交回玩家镜头中可见的接触、变形或演出后的控制状态。 [编辑器控制](editor-control.md) |
| 环境、关卡 | 核对 World Partition、PCG、HLOD 与项目实际使用的流送设置。选择玩家实际跨区路线。 | 正式角色从入口走到地标并返程，附跨边界的加载、碰撞和可见结果。 |
| 技术、玩法工程、QA、构建发布 | 查同版 Blueprint、状态或资产打包章节。5.9 试验用对应 Preview 的 [Epic 发行说明](https://dev.epicgames.com/documentation/unreal-engine/unreal-engine-5-9-release-notes?application_version=5.9) 和当前工具确认。 | 在目标版本、候选包和目标平台走正常入口。记录输入、结果、日志与剩余缺口。 [交付专题](delivery-tools.md) |

把实际版本与平台、目标对象、官方章节、社区章节或原作者出处、验收步骤写进任务单。补做社区研究时查原作者的发行记录、源码或制作日志，记录日期、明确的版本或提交、平台、证据范围和许可。把候选做法带回同版官方条件和目标工程，用现有工具走一段可以回放的玩家路线。第三方上游技能只作研究参考。跨版材料标作 `transferable`，每条实测结论附本次实际使用的引擎、构建、平台和运行记录。

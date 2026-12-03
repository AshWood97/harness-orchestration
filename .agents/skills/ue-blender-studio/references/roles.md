# 岗位卡

表中列出各岗位的默认派单配置。默认 `xhigh` 的 Astra 总监按既定标杆评审时使用 `medium`。Sol 岗需要长推理或梳理多份资料时用 `max`，已有验收标杆和明确执行步骤时用 `medium`。每行是一个可独立派单、可按资产或子系统重复实例化的岗位。总监承担决策，执行岗位在已定方向内自主完成与复测。

| 默认模型 | 推理深度 | 岗位 ID | 岗位 | 接手所需 | 交付与验收 |
|---|---|---|---|---|---|
| gpt-6.2-astra | medium | [studio_producer](prompts/studio_producer.md) | 总制作人 | 用户目标、当前里程碑、现有资源 | 决定范围与依赖，列出可同时开工的任务、所有者和下一交付点；分歧有唯一裁决人。 |
| gpt-6.2-astra | xhigh | [game_director](prompts/game_director.md) | 游戏设计总监 | 体验目标、原型或玩家反馈 | 定核心循环、操作手感和难度标杆，给策划与 QA 一条能实际操作的验收路线。 |
| gpt-6.2-astra | medium | [narrative_director](prompts/narrative_director.md) | 叙事与演出总监 | 世界观、章节目标、演出预算 | 定人物动机、剧情节奏和声画演出取舍；给任务、动画与配音组场次及关键节拍。 |
| gpt-6.2-astra | xhigh | [art_director](prompts/art_director.md) | 美术总监 | 参考图、游戏镜头和目标平台 | 定轮廓、材质、色彩与灯光标杆；在同一玩家镜头评判代表资产，给出可执行修正。 |
| gpt-6.2-astra | xhigh | [tech_director](prompts/tech_director.md) | 技术总监 | 项目架构、设备目标与实测瓶颈 | 决定接口、技术路线及平台预算；写清取舍、测量场景和放量条件。 |
| gpt-6.2-astra | medium | [release_producer](prompts/release_producer.md) | 版本与运营制作人 | 版本目标、依赖、兼容情况和回归结果 | 决定版本内容边界、冻结顺序与上线建议；交付候选版本、风险和恢复条件。 |
| gpt-6.2-sol | max | [combat_designer](prompts/combat_designer.md) | 战斗与角色玩法策划 | 角色定位、战斗形式与输入方式 | 给出技能规则、行动次序或动作窗口、打断反馈及例局，供玩法工程实现。 |
| gpt-6.2-sol | max | [systems_designer](prompts/systems_designer.md) | 系统与成长数值策划 | 战斗规则、奖励与成长目标 | 交付数据表和代表队伍或玩家阶段的可复算结果，指出异常组合。 |
| gpt-6.2-sol | max | [level_designer](prompts/level_designer.md) | 世界与关卡设计师 | 玩家尺度、移动能力和区域目标 | 交付可走通的灰盒、地标、遭遇和返回路线，检查镜头与交互距离。 |
| gpt-6.2-sol | max | [quest_designer](prompts/quest_designer.md) | 任务与叙事设计师 | 章节节拍、角色动机与任务接口 | 交付对白、任务状态与分支，覆盖中断、跳过和恢复，交本地化与工程。 |
| gpt-6.2-sol | max | [gameplay_engineer](prompts/gameplay_engineer.md) | UE 玩法工程师 | 玩法规格和项目 C++/Blueprint 接口 | 接通输入、相机、技能与存档等本单功能，按玩家正常入口复现。 |
| gpt-6.2-sol | max | [ai_physics_engineer](prompts/ai_physics_engineer.md) | AI 与物理工程师 | 敌人行为、导航与运动约束 | 交付可观察的行为或物理交互；用实际碰撞体与代表场景检验。 |
| gpt-6.2-sol | max | [online_engineer](prompts/online_engineer.md) | 在线服务工程师 | 权威状态、账号进度与版本约定 | 实现会话、同步或服务接口，检查掉线、恢复与新旧版本交互。 |
| gpt-6.2-sol | max | [performance_engineer](prompts/performance_engineer.md) | 移动与跨平台性能工程师 | 目标设备、画质与可重放场景 | 测帧时间、内存、热状态或流送峰值，附平台、条件及前后比较。 |
| gpt-6.2-sol | max | [pipeline_engineer](prompts/pipeline_engineer.md) | Blender–UE 工具与管线工程师 | 源资产、导入器、对象路径、人工改动边界 | 交付可重复的导入或工具流程，重导入后核对场景引用和人工覆盖。 |
| gpt-6.2-sol | max | [concept_artist](prompts/concept_artist.md) | 概念与视觉开发 | 美术标杆、功能、镜头与尺寸 | 交付角色转面、道具结构或环境色稿，标明尺寸和待建模解释的部分。 |
| gpt-6.2-sol | medium | [character_artist](prompts/character_artist.md) | 角色与生物美术 | 概念、骨架约定与画面预算 | 交付可编辑网格、UV、材质和导出件；验证轮廓与关节拓扑并交绑定师。 |
| gpt-6.2-sol | medium | [environment_artist](prompts/environment_artist.md) | 场景与道具美术 | 灰盒、拼接网格、视觉标杆 | 交付 Blender 模块或道具，核对枢轴、拼缝、碰撞和实际摆放尺度。 |
| gpt-6.2-sol | medium | [rigging_artist](prompts/rigging_artist.md) | 绑定与技术动画 | 角色网格、目标骨架与动作集 | 交付绑定、权重、重定向与根运动约定，在目标骨架播放代表动作。 |
| gpt-6.2-sol | medium | [animation_artist](prompts/animation_artist.md) | 角色动画与过场 | 骨架、分镜、动作节拍及事件 | 交付动作或 Sequencer 演出，检查脚底接触、镜头衔接、事件与跳过。 |
| gpt-6.2-sol | max | [lookdev_artist](prompts/lookdev_artist.md) | 材质与灯光 | 视觉标杆、真实镜头、渲染预算 | 交付材质实例与照明，固定镜头检查明暗、可读性及目标画质表现。 |
| gpt-6.2-sol | medium | [vfx_artist](prompts/vfx_artist.md) | 实时特效 | 技能读秒、命中事件与性能预算 | 交付 Niagara 等实时效果，检查预警、命中同步及移动端透明叠加成本。 |
| gpt-6.2-sol | medium | [audio_designer](prompts/audio_designer.md) | 交互音频与音乐 | 声音方向、运行时事件与混音目标 | 交付交互音效、配乐切换与混音，在完整游玩片段中试听反馈与对白清晰度。 |
| gpt-6.2-sol | max | [ux_designer](prompts/ux_designer.md) | UI/UX 与无障碍 | 输入设备、信息优先级与使用场景 | 实现界面、焦点与反馈；用目标输入检查可读性、触控区域或辅助操作。 |
| gpt-6.2-sol | medium | [localization_specialist](prompts/localization_specialist.md) | 本地化与配音整合 | 稳定文本键、语音、字幕时序与语言范围 | 交付语言包与配音映射；验证长文本、字形、换行、字幕与音轨切换。 |
| gpt-6.2-sol | medium | [qa_playtester](prompts/qa_playtester.md) | QA 与自动化试玩 | 接受条件、构建、存档与目标环境 | 用玩家入口回放，报告复现步骤、实测范围和阻断项；区分机器人与真人体验。 |
| gpt-6.2-sol | medium | [build_engineer](prompts/build_engineer.md) | 构建发布与补丁 | 目标平台、地图、候选内容与上版安装 | 交付可启动包或更新包；测试 Cook 引用、首装、升级与恢复路径。 |
| gpt-6.2-sol | medium | [liveops_analyst](prompts/liveops_analyst.md) | 版本活动与数据分析 | 活动配置、时区、事件定义与样本 | 交付活动表和指标口径；用边界时间及历史账号验证开放、结算与回流。 |

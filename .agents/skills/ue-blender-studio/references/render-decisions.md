# 按玩家画面选渲染路径

## 起点

从 .uproject、DefaultEngine.ini、设备配置、启动日志与运行时回读分别确认引擎补丁、活动地图、RHI、Shader Model、适配器、插件版本、抗锯齿、屏幕百分比与动态分辨率。INI 表示请求；启动日志与运行时状态说明这个包实际采用的路径。蓝图、用户设置和设备配置可能覆盖项目默认值。记录基础帧率、GPU/CPU 逐帧时间以及测试分辨率。

把美术意见翻成可检验的观察。如人物安全帽和工服有相似的高光，先读实际网格、材质槽、法线贴图的颜色空间、粗糙度输入及材质实例覆盖。固定曝光、距离、动作和主光，检查世界法线、粗糙度与最终着色，再决定改贴图分布、切线、几何轮廓或光源。若远景读不清，先看轮廓尺寸、明暗分组、视线遮挡和层次。提高采样率不能改变角色的剪影设计。

## UE 5.8 选择表

| 玩家可见的问题 | 可尝试的路径 | 实测与交付 |
|---|---|---|
| 室内外间接光、反射或遮蔽影响人物可读性 | 对照 Lumen Scene、Surface Cache 和最终色；先修曝光、材质与光比，再比较项目支持的软件追踪、硬件追踪或 Lumen Lite | 同路径进出门口，记录暗部细节、反射稳定性、运动噪声和 GPU 成本。Lumen Lite 按实际 PC/平台支持查询 |
| 大量有阴影的动态区域灯引起开销或噪声 | 在支持的 DX12 路径查询 MegaLights 的依赖和可调试项，比较同组灯在现行方案和 MegaLights 下的可见差异 | 检查遮挡、阴影和动态画面中的噪声；UE 5.8 将 MegaLights 标为 Production-Ready |
| 环境几何、重复或流送突兀 | 区分轮廓、材质重复与加载问题；按实况选择 Nanite、虚拟阴影贴图、PCG 的非破坏性美术覆盖、World Partition/HLOD。Mesh Terrain、程序化植被编辑器、Fast Geometry Streaming 在 5.8 属实验路径 | 验证实例实际启用、细枝与遮挡、流送边界回程、VRAM 和 GPU 时间。路面交互件保留正确碰撞 |
| 角色形体、接触、表情或演出失真 | Blender 检查拓扑、绑定姿势、蒙皮和贴图；UE 查 IK Retargeter、Control Rig 和 Sequencer。需面部/身体重定形时评估 Mesh to MetaHuman 的资产成本 | 比较游戏镜头中的眼口、脚底接触、轮廓和动作轨迹，检查跳过演出后的状态。Movie Render Graph 成片单列为离线输出 |
| 手游动漫角色光照斑驳、轮廓消失 | 从手机材质、脸部阴影设计、法线约定和角色投影尺寸入手；5.8 实验性的 Substrate 卡通着色器可在代表角色上与项目现有材质比较 | 用移动渲染路径与目标设备验证剪影、脸部阴影、特效过绘和持续帧时间；记录预览环境与真机差异 |

在离线库检索上述特性英文名并读取当前版本的依赖、成熟度和准确设置。发布状态来自 [Epic 5.8 中文发布说明](https://www.unrealengine.com/news/unreal-engine-5-8-is-now-available?lang=zh-CN)。

## PC 的 DX12 与 NVIDIA

先在 Cook 的 Windows Development 包查看 LogRHI、LogD3D12RHI、实际 Shader Model、设备特性和插件运行日志。DX12 是接口；Nanite、虚拟阴影、Lumen 硬件追踪等以各自设备要求、渲染器路径和项目启用状态为准。用 PSO Precaching 与冷启动重复经过同一资源区分编译卡顿和持续 GPU 昂贵帧。Unreal Insights 的 Game/Render/RHI/GPU 时间比单个平均 FPS 更有诊断力。需要精确到 draw、render target 或像素历史时查 PIX 专题。

在目标机查询插件支持结果，区分五类操作：SR 改变内部渲染分辨率并重建；DLAA 在原生输入上抗锯齿；Ray Reconstruction 依赖相应光追输入及集成；FG/MFG 产生显示帧；Reflex 用于延迟管理。针对重建，固定输出分辨率，记录各自实际内部分辨率，在运动、遮挡变化、细丝与 UI 上对照。针对生成帧，记录 FG 关闭时的真实帧时间，并单列 FG 后显示速率和可测的延迟。独立测量条件相同，预热、一段相同操作和重复次数写进结果。

2026-11 核查的官方 UE 5.8 普通下载项为 DLSS 4.5；既有一项验证中的插件 8.9.0、NGX 310.9.16 和 Streamline 2.14.16 是一个版本实例。DLSS 5 的 3D-Guided Neural Rendering 单独检索官方开发记录。具体工程以官方适配包、开发授权、硬件支持与运行时功能回读判定可用性。[NVIDIA 集成入口](https://developer.nvidia.com/rtx/dlss)

## A、B、C 验收

A 用原包或干净副本重放。B 保持渲染设置，改 Blender 资产或 UE 材质与布光。C 从 B 起逐项调一个渲染变量。三者统一镜头、时间、种子、光照条件和 HUD 状态；布光本身是实验变量时描述改动并固定其他条件。保留同机位静帧、短运动段、对应玩家操作和设备数据。分开报告逐帧百分位与每秒均值百分位。择优保留有可见改善且符合当前项目预算的组合。

## 按画面症状选择对照

- **角色太小、边缘拉伸或转向丢失目标。** 保留项目既定视角，先记玩家镜头的画幅、FOV 与约束轴、相机距离或正交宽度。若构图本身有问题，从 A 起只改一个镜头参数，比较全景、近景和同路线横移中的脸、剪影、提示与遮挡。选定镜头后固定它，再做 B 和 C。 [Epic 5.8 相机设置](https://dev.epicgames.com/documentation/unreal-engine/using-cameras-in-unreal-engine?application_version=5.8)
- **环境想加强，角色身份或材质层次开始漂移。** 先用 B 定住脸、衣装色组、材质差别和关键提示。项目实际支持 DLSS 5 3D-Guided Neural Rendering 时，C 每次只改结构强度、色调强度或遮罩中的一项。可先给角色设保护遮罩，再单试环境增强，在同一段转身、跨光区和遮挡变化中确认身份、提示和配色仍可读。 [Everstone 美术与引擎团队访谈](https://developer.nvidia.com/blog/qa-how-everstone-brings-where-winds-meet-to-life-with-nvidia-dlss-5/) · [NVIDIA 强度与遮罩说明](https://developer.nvidia.com/blog/whats-new-for-game-developers-dlss-5-with-3d-guided-neural-rendering-nvidia-ace-updates-and-new-rtx-kit-capabilities/)
- **横移背景回跳或发梢规律闪动。** 关闭 FG，在支持的 30/60/120 档重放同一段匀速横移和急停。FancyFurret 的《Celeste》修复保留默认 60 Hz 游戏更新。整图亚像素平移使非 1:1 视差背景在整像素边界回跳，分层合成可修正。发梢闪动则能在仿真输入中出现，90 px/s 匀速下锚点走出 1、2 像素交替步进，传入亚像素余量变化可稳定发链。背景先比相机与各层的取样和合成时刻，发梢先比骨骼锚点、求解时刻及暂停恢复首帧。一次只改单处。 [作者分层合成说明](https://github.com/FancyFurret/celeste-motion-smoothing/blob/cae587f6b52f7bbda391e9d2e2c141e08622b3ff/README.md#implementation-details-for-mod-authors) · [作者发链源码](https://github.com/FancyFurret/celeste-motion-smoothing/blob/cae587f6b52f7bbda391e9d2e2c141e08622b3ff/Source/Utilities/HairStabilizer.cs#L7-L24)
- **借鉴 Bodycam 的摄影感。** 拍片可在 Sequencer 选择广角、持机运动、曝光变化和快门观感，再用 Movie Render Pipeline 导出。可玩包用项目的玩家镜头在转身、瞄准、触控跟随或进出亮暗交界时比较，优先保留画面可读、镜头可控且符合帧预算的设置。镜头晃动、曝光和运动模糊各有独立 A/B。 [Reissad 镜头参考](https://www.reissad.com/bodycam) · [Epic 5.8 离线电影渲染](https://dev.epicgames.com/documentation/unreal-engine/movie-render-pipeline-in-unreal-engine?application_version=5.8)
- **运动边缘破碎、拖影或帧时超预算。** 先以原生分辨率、FG 关闭重放。边缘或遮挡残影先在固定输出下对照现行抗锯齿或重建档，记实际内部分辨率。基础帧时与操控达标后，才测 FG 的显示速率和延迟。PC 单机若是 GPU 超时，C 优先单改分辨率或最贵的一项效果。手机若持续热降频，先试设备支持且可持续的帧率档，再按 GPU、CPU 或流送瓶颈选择降渲染成本、动画开销或资源负载。以真机呈现节奏和持续帧时选档。 [Epic 5.8 逐帧分析](https://dev.epicgames.com/documentation/unreal-engine/using-the-frames-panel-in-unreal-insights-for-unreal-engine?application_version=5.8) · [Epic 5.8 移动帧节奏](https://dev.epicgames.com/documentation/unreal-engine/frame-pacing-for-mobile-devices-in-unreal-engine?application_version=5.8)

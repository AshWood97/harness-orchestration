# 角色保型、发片与分层特效操作配方

适用 UE 5.8.4 与 Blender。工单先给自制角色、可用骨架、代表动作、实际玩家相机和目标档；特效另给玩法命中事件、环境有效视距与 GPU 预算。下面的命名供派单时映射到项目中真实对象。已有项目标杆时，记录其引擎、资产和玩家镜头。

## 建立源文件与运行对象的映射

| 输出 | 起始对象 | 要读回的值 |
| --- | --- | --- |
| 角色 | Blender 的 `OriginalCharacter.blend`，面部、睫毛、粗发束与软边分别可选；头部骨骼挂点由绑定岗指定 | 参考姿态、求值后的轮廓、法线、UV、蒙皮权重、现有骨名及分离的发片边 |
| UE 角色 | `/Game/Studio/CharacterEffects/SK_OriginalCharacter.SK_OriginalCharacter`，关卡 Actor `BP_CE_Subject`，命名槽 `Face`、`Lashes`、`HairCore`、`HairSoftEdge` | Skeleton、LOD 与 Section 到 Slot 的映射、组件覆盖、实例父材质；运行时动态实例由写入方回读当前值 |
| 场景与相机 | `L_CharacterEffects`，`CAM_CE_Close`、`CAM_CE_Play`、`DL_CE_Key`、`PP_CE_Look` | 实际地图、相机姿态与 FOV、手动曝光、主光方向和强度单位、RHI、AA、内部分辨率、实际画质档 |
| 效果 | `SM_CE_RiftMask`、`PP_CE_Impact`、`NS_CE_Rift`，环境的 `SM_CE_WaterBody`、`SM_CE_StreamFoam`、`NS_CE_WaterSplash` | 遮罩写入者和读取者、命中的事件与帧、Niagara Renderer 绑定、LOD 和实际激活的效果档 |

1. 在 Blender 按正式骨架核对脸部和发片的求值网格。以侧脸、眨眼、转头姿势查近远眼、发片空隙和颈部接缝。保存原始可编辑网格、骨架、贴图与槽位表；选定要交接的网格和骨架，按项目轴向、单位及参考姿态导出 FBX。若用镜头驱动的 Blender 节点检视修型，UE 依下文重建实时控制；少量定镜头的姿态也可作 Morph Target 单独导入。
2. 在目标编辑器用 `list_toolsets` 和 `describe_toolset` 取得实际 schema。通过 `ToolsetRegistry.AgentSkillToolset` 的 `ListSkills` 和 `GetSkills` 读取注册的材质、布光、Niagara 渲染器与 Blueprint 绑定技能。按 [编辑器控制](../editor-control.md) 传回真实 `refPath`。使用 `SceneTools.get_current_level` 与 `find_actors` 对应上表标签，后用 `ActorTools.get_root_component` 或 `get_components` 定位网格和光源组件。
3. `SkeletalMeshTools.import_file` 用编辑器可读的 FBX 绝对路径，已有 Skeleton 就传其对象引用。读取 `get_bounds`、`get_lod_count` 和 `get_material_slots`。资产槽用 `set_material` 与 `get_material` 成对核对；每个 LOD 的 Section 映射在 Skeletal Mesh Editor 读回。再以 `ObjectTools.list_properties` 和 `get_properties` 检查组件实际网格与材质覆盖，确认正常动画入口仍使用这些槽。
4. `MaterialTools.get_property_input` 查父材质连线；改引脚后编译并回读。已存在的 MIC 标量用 `MaterialInstanceTools.set_scalar_parameter` 后 `get_scalar_parameter`；Blueprint 生成的 MID 则从对应 MID 的 Getter 回读。光源与相机改动按实际反射属性名保存与核对。只保存本次指定的资产包，再由实际场景重新加载。诊断时拍 Lit、Roughness 和 World Normal，实际使用 Lumen 时补 Lumen Scene 或 Surface Cache。在渲染的原生视口可用 `EditorToolset.EditorAppToolset.CaptureViewport` 固定机位；动作与目标设备另用当前项目的正常入口取帧。[固定机位与画质 A/B](../render-decisions.md)

## 面部保型

在 Blender Armature 后可用 Geometry Nodes 验证受控头部位移。让相机和头部锚点的 Object Info 采用同一坐标系，用 Set Position 的 Offset 输出。角色岗交 `Face`、`Lashes` 与贴脸发束的同一修型权重范围，并核实耳与颈的过渡。

UE 使用 `M_CE_Face` 的 World Position Offset 和 `MI_CE_Face` 的 `PerspectiveCorrectionAmount`。Blueprint 从当前玩家主相机和头部骨骼或 Socket 提供世界坐标；用未叠加材质偏移的顶点位置。令 `D = 顶点位置 − 头部锚点`、`N = normalize(主相机位置 − 头部锚点)`，偏移为 `−dot(D, N) × N × 权重`。权重由角色顶点遮罩、头高和半径衰减控制。同一变形影响的睫毛和发束需共用锚点与权重约定。明确使用的主相机位置，检查反射、阴影、裁剪包围盒和速度缓冲的结果。[Epic World Position Offset](https://dev.epicgames.com/documentation/unreal-engine/material-inputs-in-unreal-engine)

**机位与反例。** 固定近景广角和曝光，录从正脸经过左右三分之二侧脸的相机轨迹，再复播同一眨眼与快速转头。将强度 0 与候选强度并排，标记近远眼宽比、下颌投影、睫毛与眼球接缝。若五官滑动、侧脸轮廓缩塌或头颈断开，减弱区域并回到原始形体。低档在玩家常用距离用已通过的原始轮廓；必须用广角特写的过场可用通过该角度的局部 Morph Target。

## 发片时间稳定

给 `MI_CE_HairCore` 保留独立 Masked 的粗束覆盖。逐槽读取 `MP_OpacityMask`、Mask Clip Value 与压缩后有效 alpha。贴图远距 mip 覆盖丢失时，先比较沿用现有 mip 与启用 Alpha Coverage 的候选，阈值取实际用作遮罩的通道。先对比时序抖动与固定裁剪；软边确需保留时用 `MI_CE_HairSoftEdge` 在窄边资产上测试透明或 DepthFade。开启前核对当前渲染器可用的材质和深度输入。核心、软边与 LOD 变化按单项测试。保留项目现有动态实例和 Sections 的读回。[Epic Masked 材质](https://dev.epicgames.com/documentation/en-us/unreal-engine/material-blend-modes-in-unreal-engine) · [Epic 5.8 TSR 调试](https://dev.epicgames.com/documentation/unreal-engine/temporal-super-resolution-in-unreal-engine)

**机位与反例。** `CAM_CE_Play` 固定画质重放走动与快速转头，背景经浅墙、暗墙及新露出的窗边，再沿同一路线跨发片 LOD 距离并返回。看镂空、边缘像素和脸眼遮挡随帧变化；若补边全头重复绘制、细发消失、阴影滞后或接近镜头时排序翻转，比较拆层前后的渲染时间后退回对应参数。低档保留粗发束剪影、有覆盖的 mip 和眼睛边界，将透明软边留给能显示其收益的镜头。

## 裂口与冲击帧

为自制招式从 Blender 交裂口轮廓与单独的边缘带，用近景与标准玩家距离确认尺寸。UE 中 `SM_CE_RiftMask` 绑定 Masked 材质，写入工程分配的 Custom Depth Stencil 值。条件性高档用 `M_PP_CE_Rift` 读取 Stencil，按效果所在深度与主场景深度确认前景遮挡；裂口内景可用指定 RT 或本地贴图。把读取 Stencil 与绘制内景做配对开关；先核对目标渲染器支持的后期处理位置和场景纹理。遮罩网格保持 Custom Depth 写入，关闭主颜色绘制并读回实际标志。

`BP_CE_Effect` 以同一玩法确认事件驱动 `NS_CE_Rift` 的命中段与 `PP_CE_Impact` 的混合强度。在 Niagara 中分配预警、命中和收束到命名发射器，读回 User 参数类型、Renderer 材质与启用条件，必要时用当前 Niagara 工具提供的读取操作核实值。蓝图用对应类型的 `Set Niagara Variable` 更新组件，按结束或中断路径恢复冲击强度，复播和复用检查归零。区分预警和命中，冲击峰值由实际命中帧校准。[从目标编辑器查 NiagaraBlueprintInteropSkill](../editor-control.md#读取项目实际提供的-epic-技能) · [Epic 后期处理材质](https://dev.epicgames.com/documentation/unreal-engine/post-process-materials-in-unreal-engine)

**机位与反例。** 固定玩家帧记录预警、命中、消散，另录横移穿过柱后和两个效果同场的短段。对比遮罩、相机处前景与最终画面。若特效透过前景、相近角色被其他 Stencil 覆盖、冲击持续到回合结束或预警消失，修投射关系、时序或归零。低档使用局部网格与遮罩贴图保留裂口方向、预警和命中形状，内景用一个简化表面。满屏高对比处理和多层闪光由目标设备档决定。

## 环境水效分层

Blender 按水体、流动亮纹、贴流泡沫、底部泡沫和溅水组织自制资产。可读的主体几何先用 Opaque 或 Masked；只给确实需要摆动的泡沫边缘留 WPO 顶点和独立 LOD。UE 的 `M_CE_WaterBody` 与 `M_CE_StreamFoam` 实例分别回读颜色、流速、泡沫遮罩和 WPO；`MPC_CE_WaterPalette` 跟实际日夜控制一致。`NS_CE_WaterSplash` 的粒子量、生命周期与 Renderer 材质按设备档检查。让每层可独立开关。[Epic Niagara Effect Type](https://dev.epicgames.com/documentation/unreal-engine/performance-budgeting-using-effect-types-in-niagara-for-unreal-engine)

**机位与反例。** 走同一条路线从侧面远景到下游近景并回程，日照和逆光各留一段。单层移除时观察水是否还连着落点、是否可读流向、背景能否分出地标。低档固定保留主色块、下降方向、底部接触泡沫，远处裁减次级亮纹、溅水与边缘顶点位移。水像悬空、纹样重复、流向倒读或多个水体一起造成过绘时，用同机位的分层图和成本定位相应层。

## 接收人和证据

角色岗交 .blend、骨架与槽位表，标出最接近穿插的帧；材质与灯光岗交 MIC、父图引脚和固定 EV 的同机位对照；特效岗交 Niagara、玩法事件帧与档位保留项。渲染性能岗收最高屏占的玩家视角、实际绘制与 GPU pass，QA 收同起点的动作短片和目标设备配置。分别记录编辑器出图与包体/真机结果，按实际启用的渲染路径做结论。[设备与包体交付](../delivery-tools.md)

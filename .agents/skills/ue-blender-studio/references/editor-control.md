# Unreal Editor 与 Blender 精细编辑

每次先读取正在编辑的工程、场景和目标对象。记录改动前的值、坐标空间和单位，按资产边界修改并立即回读，只保存本轮目标。关闭文件或编辑器后重新打开，再用同一对象路径或唯一标签核对。涉及画面的改动另外固定相机、分辨率和渲染设置，检查实际出图。

## Blender

### 选择控制路径

- 交互式 `.blend` 使用 Blender Lab MCP 扩展，先在扩展首选项确认 **Start MCP Bridge Server** 已启动，并让 MCP 客户端连接到同一实例。用 `mcp__blender__get_blendfile_summary_path_info({})` 确认文件，再用 `get_objects_summary({})` 或 `get_object_detail_summary({name})` 缩小范围。编辑优先用已有专用工具，精细网格和节点操作用 `mcp__blender__execute_blender_code({code})`，把对象名、路径和数字等 JSON 可序列化的值赋给 `result` 字典。
- 文件任务可使用 `mcp__blender__execute_blender_code_for_cli({blend_file, code})`，参数为 Blender 进程可读的绝对 `.blend` 路径。后台连接不支持用 `check_is_finished` 延迟返回。遇到后端超时或无法访问本机路径时，用已安装的 `blender.exe --background` 打开该文件，执行脚本、保存和分进程回读。
- Blender Lab 扩展自身也可直接启动本机 TCP 桥接。扩展启用时，运行 `blender --background <文件.blend> --command blender_mcp --host 127.0.0.1 --port <空闲端口>`。桥接客户端通常由 Blender Lab MCP 服务端充当。需要单独验证桥接时，可在本机发送以 `\0` 结束的 UTF-8 JSON，字段为 `type: "execute"`、`strict_json: true`、`code`。读至 `\0` 并检查 `status` 和 `result`，这与 MCP 客户端调用是两层连接。[Blender Lab 扩展源码](https://projects.blender.org/lab/blender_mcp/src/branch/main/addon/blender_mcp_addon/cli.py)

### 精细修改与保存

1. 读取 `bpy.data.filepath`、场景单位与 `scale_length`、选中对象与活动对象、模式、父级、变换及共享数据块用户数。脚本只修改期望的对象。需要单独修改共享网格时，先复制 mesh datablock 后再编辑本对象。
2. 局部网格编辑使用 `bmesh.from_edit_mesh(obj.data)`，改完调用 `bmesh.update_edit_mesh(obj.data)`，切回 Object Mode 后再通过 `obj.data` 检查或导出。通过数据 API 明确设置 UV layer、材质节点参数、修改器及它们的顺序。拓扑验收同时记录原始网格和依赖图求值后的网格。[Blender 5.3 BMesh API](https://docs.blender.org/api/5.3/bmesh.html)
3. 更新依赖图后检查计算值。用 `bpy.context.view_layer.update()` 刷新，再取 `obj.evaluated_get(bpy.context.evaluated_depsgraph_get())` 的网格或 `obj.matrix_world`。保存到确认过的绝对路径，检查 `bpy.ops.wm.save_as_mainfile(filepath=...)` 返回 `FINISHED`，再由独立进程回读网格、材质和 UV。
4. 交接给 UE 时保留 `.blend`，导出明确选定的网格，同时记录轴向、单位、原点、碰撞和材质槽。此次静态网格使用 `bpy.ops.export_scene.fbx`，以 `use_selection=True`、`use_mesh_modifiers=True`、`axis_forward="-Y"`、`axis_up="Z"` 导出。进 UE 后检查厘米包围盒、LOD0 三角面和材质槽。材质图在目标引擎验证。

原生后台脚本在 PowerShell 中可按以下顺序执行。变量使用实际绝对路径，`readScript` 只读并断言预期值，`editScript` 保存到 `outputBlend`。

```powershell
& $blender --background $inputBlend --python-exit-code 3 --python $editScript -- $outputBlend
if ($LASTEXITCODE -ne 0) { throw 'Blender edit failed' }
& $blender --background $outputBlend --python-exit-code 3 --python $readScript
if ($LASTEXITCODE -ne 0) { throw 'Blender readback failed' }
```

## Unreal Editor

### 读取项目实际提供的 Epic 技能

UE 5.8.4 的隔离工程启用 AllToolsets 后，通过原生 MCP 实测发现 20 份技能及各自的引擎对象路径。处理路灯或角色材质时，在目标项目的注册结果中查 `DefaultOutdoorLightingSkill` 或 `MaterialBasicsSkill`。程序化环境查 `Skill_PCGGraphGeneration_C`，GPU 粒子预算查 `NiagaraOptimizationSkill`。

在目标工程调用 `list_toolsets`，再用 `describe_toolset` 读取 `ToolsetRegistry.AgentSkillToolset` 的 schema。5.8.4 实测在 `call_tool` 中分别传 `toolset_name="ToolsetRegistry.AgentSkillToolset"` 与 `tool_name="ListSkills"`，从返回的 `returnValue` 取实际技能路径。然后以 `tool_name="GetSkills"`、`arguments={"skillPaths":["<上一步返回的路径>"]}` 获取该路径下的 `instructions`。每个岗位只读本次会用到的技能。插件组合和项目自定义技能会改变列表。

### 启动与工具发现

- 首先从 `.uproject`、进程命令行和 `Saved/Logs` 确认工程与引擎版本。UE 5.8 原生连接使用 `ModelContextProtocol` 插件，`AllToolsets` 提供默认工具集。插件变更后重新打开编辑器。优先使用现有项目配置和实际注册的工具集。[Epic Unreal MCP 5.8 文档](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-mcp-in-unreal-editor?application_version=5.8)
- 测试或隔离实例可设独占端口。启动前查监听端口，启动后对照端口的进程及启动日志中的工程。UE 5.8.4 实测只指定端口时不会启动关闭了自动启动的服务。显式传入 `-ModelContextProtocolStartServer`，或在现有编辑器控制台执行 `ModelContextProtocol.StartServer <端口>`。本地地址默认是 `http://127.0.0.1:8000/mcp`。测试项目可在 `Config/DefaultEngine.ini` 的 `[HTTPServer.Listeners]` 分段设置 `DefaultBindAddress=127.0.0.1` 并检查实际监听地址。

```powershell
$mcpPort = 18172
& $ueEditor $uproject -NoSplash -Unattended -NoSourceControl -NullRHI -NoSound `
    -ModelContextProtocolStartServer "-ModelContextProtocolPort=$mcpPort"
```

`-NullRHI` 用于资产和数值验证。画面任务使用启用图形渲染的实例，按现场工具定义调用 `EditorToolset.EditorAppToolset` 的视口截图或用项目自身的出图步骤取证。

如果当前会话已注册 UE MCP 工具，直接用该工具读当前关卡。也可以用本机 Streamable HTTP 客户端调用编辑器。按下列顺序在同一个会话串行请求。

1. 向 `/mcp` POST JSON-RPC `initialize`，带 `Content-Type: application/json` 和 `Accept: application/json, text/event-stream`。记录返回的 `Mcp-Session-Id` 与 `result.protocolVersion`。本机握手实际协商 `2025-11-25`。
2. 带 `Mcp-Session-Id` 和协商后的 `MCP-Protocol-Version` 发送 `notifications/initialized`，该通知返回 HTTP `202`。后续请求继续带这两个头。关闭客户端时发送带会话头的 `DELETE /mcp`。
3. `tools/list` 在工具搜索模式下列出 `list_toolsets`、`describe_toolset` 和 `call_tool`。调用 `list_toolsets({})`，再调用 `describe_toolset({toolset_name})` 获取该引擎实际的入参 schema。用 `call_tool({toolset_name, tool_name, arguments})` 触发编辑，`tool_name` 填末段方法名。
4. HTTP 成功后检查 JSON-RPC `error` 和 MCP `isError`，再读 `structuredContent` 或 `content` 里的数据。本机工具的 JSON 文本载荷常包在 `returnValue` 中，返回空值的操作用配对读工具验证。

以下是连接以后读取实际关卡的请求体。保存之前同样核对当前世界。

```json
{
  "jsonrpc": "2.0",
  "id": 2,
  "method": "tools/call",
  "params": {
    "name": "call_tool",
    "arguments": {
      "toolset_name": "editor_toolset.toolsets.scene.SceneTools",
      "tool_name": "get_current_level",
      "arguments": {}
    }
  }
}
```

### 已验证的精细操作

下表类名位于 `editor_toolset.toolsets` 下，分别在 `.scene`、`.actor`、`.asset`、`.object`、`.material`、`.material_instance` 和 `.static_mesh` 模块。UObject 和 UClass 入参用 `{"refPath":"..."}`，直接保留工具回传的引用。`/Game/Folder/Asset.Asset` 是可加载对象路径，`/Game/Folder/Asset` 是包路径。

| 编辑范围 | 5.8.4 的调用与读回 |
| --- | --- |
| 关卡与定位 | `SceneTools.get_current_level()`、`load_level(level_path)`，然后 `find_actors(name, tag, collision_channels=[])` 查询目标。导入网格后可用 `add_to_scene_from_asset(asset_path, name, xform)` 放置。传 `{}` 使用默认变换。 |
| Actor 变换 | `ActorTools.get_actor_transform(actor)` → `set_actor_transform(actor, xform, worldspace=true)` → `get_actor_transform(actor)`。`xform` 支持 `location` 和 `scale` 的 `{x,y,z}`，`rotation` 为 `{pitch,yaw,roll}`。位置以 cm、旋转以度、缩放为倍率。保持 `worldspace` 与任务一致并用容差核对。 |
| 静态网格 | `StaticMeshTools.import_file(folder_path, asset_name, source_file, import_materials=false, import_textures=false, combine_meshes=true)`。`source_file` 为编辑器可读的磁盘绝对路径。用 `get_bounds(mesh)`、`get_triangle_count(mesh, lod_index=0)` 和 `get_material_slots(mesh)` 回读。`set_material(mesh, slot_name, material)` 后用 `get_material(mesh, slot_name)` 核对引用。 |
| 材质图 | `MaterialTools.create_material(folder_path, asset_name)`。用 `add_expression(material_or_function, expression_class, x, y)` 加表达式，例如 `/Script/Engine.MaterialExpressionScalarParameter`。改好节点后用 `connect_to_output(expression, output_name="", material_property="MP_Roughness")`、`recompile(material_or_function)`，再以 `get_property_input(material, material_property)` 确认表达式连接。 |
| 对象属性 | `ObjectTools.list_properties(instance)` 查精确属性名，`get_properties(instance, properties)` 回读。`set_properties(instance, values)` 的 `values` 是 JSON 字符串，解码后是属性字典。标量参数节点实测 `{"parameterName":"SurfaceRoughness","defaultValue":0.62}`，再读回这两个属性。 |
| 材质实例 | `MaterialInstanceTools.create(folder_path, asset_name, parent)`，`set_scalar_parameter(instance, name, value)` 后用 `get_scalar_parameter(instance, name)` 核对有效值。 |
| 保存 | `AssetTools.save_assets(asset_paths=[包路径...])` 保存指定资产。普通关卡也实测可用该工具保存指定 `.umap`。`AssetTools.is_dirty(asset_path)` 使用包路径检查。本机用带 `.Asset` 的对象路径查 `is_dirty` 得到了误报。保存后重新加载资产和关卡作独立验收。 |

World Partition 外部 Actor 可按已注册的 `SceneTools.save_actor(actor)` schema 保存自己的 Actor 包。普通关卡中的 Actor 应随 `.umap` 保存。`AssetTools.save_assets(asset_paths=[])` 会保存所有脏包，单项编辑时传入明确的路径。

### 恢复与原生脚本

- 连接失败先查看日志中的实际端口、URL、启动参数和注册的工具集。编辑器重启后重新握手，不沿用会话头。工具搜索发现暂缺时，等待启动完成并重新发现。重连后重新读取工程、关卡和对象引用，遇到响应超时先判断上一次修改是否已应用，再决定是否重试。
- 一项能力缺少 MCP 工具时，可使用 Python Script Plugin 在编辑器执行已有的单用途脚本。用 `-ExecutePythonScript="<绝对路径>"` 启动完整编辑器能取得 `unreal.LevelEditorSubsystem`。脚本内先断言 `.uproject` 路径，创建或加载范围明确的关卡，然后 `save_current_level()` 并重新读取。需要脚本结束后继续同一编辑器会话时调用 `unreal.EditorPythonScripting.set_keep_python_script_alive(True)`。也可由项目的 C++、Editor Utility 或原生命令行接管某项操作，记录实际入口、保存目标和回读依据。
- 对 Blender 的模式或上下文错误，先验证活动对象、选择和模式再执行 `bpy.ops`，并从独立进程核对保存结果。对 UE 的属性类型、关卡或引用错误，重读 schema 和 `refPath` 再改。避免在两个编辑器进程同时写同一 `.blend`、`.uasset` 或 `.umap`。

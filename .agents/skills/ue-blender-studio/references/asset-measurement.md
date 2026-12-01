# 资产测量

先在 Blender 用相机视图、UV Editor、变换面板以及 File > External Data > Report Missing Files 检查当前资产。需要并排评审或批量巡检时，调用下面的脚本，把输出放到项目本轮的评审目录。

## 参考图和固定机位轮廓

按参考图对齐投影类型、相机位置、角度、视野和画幅。记录相机、帧与输出分辨率。渲染同尺寸的透明背景 PNG，让 alpha 只覆盖待比主体。参考图优先使用同画幅的带 alpha 抠图。无 alpha 时，脚本从四角估算背景色，适合纯色底图。复杂背景先抠出主体。

使用能导入 Pillow 的 Python。在项目中运行示例时，先把 `$studioSkill` 设为这个技能的实际绝对路径。也可以在 Blender 合成器用两张图像输入和 Mix Color 叠图，检查同画幅的轮廓。

```powershell
$reviewTools = Join-Path $studioSkill 'tools/asset-review'
python -B -X utf8 (Join-Path $reviewTools 'compose_review.py') --ref '.\ref\front-mask.png' --render '.\review\pass-02\front-alpha.png' --out '.\review\pass-02\front-compare.png' --no-crop --measure
```

`--no-crop` 保留对照图中的完整画幅，用叠图区检查位置、占画比例和构图。`--measure` 的 JSON 按各自的轮廓包围框裁取、等高缩放并居中，再计算交并比（IoU）、宽高比和从上到下十个高度处的宽度差。空掩模会跳过测量 JSON。以本轮终端的 measure 输出确认数值。需要缩略展示时，`--gameplay-px 128` 可附上 128 像素高的对照。结合 `--no-crop` 时，这里的高度指整个画幅。绝对尺寸从 Blender 的标尺、对象尺寸或带尺度的正交参考核对。游戏中的轮廓可读性以目标机位、分辨率和引擎画面复核。

## 交付前 Blender 场景检查

对实际交付的 `.blend` 执行只读检查。Blender 未加入 PATH 时，将 `$reviewBlender` 设为所用 Blender 可执行文件的实际路径。按打开的活动场景读取对象及依赖图求值后的网格，报告 UV 层数、对象本地缩放和旋转、拓扑及三角面数量，并扫描整个文件中的未打包外部 `FILE` 图像。需要缩小对象范围时，保存好所选对象后加 `--selected`。项目已有单网格三角面预算时，可加 `--max-tris N`。

```powershell
$reviewTools = Join-Path $studioSkill 'tools/asset-review'
$reviewBlender = (Get-Command blender -ErrorAction Stop).Source
$reviewOutput = '.\review\pass-02'
New-Item -ItemType Directory -Path $reviewOutput -Force | Out-Null
& $reviewBlender --background --factory-startup --disable-autoexec '.\ArtSource\Asset.blend' --python-exit-code 1 --python (Join-Path $reviewTools 'scene_audit.py') -- --json (Join-Path $reviewOutput 'scene-audit.json')
```

看报告的 `summary`、`scene_issues` 和各对象 `issues` 判断发现项。进程退出码用于识别运行错误，资产问题的严重程度记录在 JSON 内。按实际导出约定判断需处理的缩放、旋转和拓扑。用 UV Editor 复核重叠、拉伸和边距。在 Blender 与 Unreal 回读中复核链接库的贴图路径、UDIM、颜色空间、实际 UV 通道和材质。

## 上游版本与许可

- `compose_review.py` 原样收录自 `majidmanzarpour/blender-game-skills` 的 `f0ef29385a03de139957e6f700b801cdc00b7e29`。 [固定版本源码](https://github.com/majidmanzarpour/blender-game-skills/blob/f0ef29385a03de139957e6f700b801cdc00b7e29/skills/blender-image-to-3d/scripts/compose_review.py) · [随附 MIT 许可](../tools/asset-review/blender-game-skills.LICENSE)
- `scene_audit.py` 原样收录自 `flxnsee/gamedev-toolkit` 的 `v0.4.0`（`b792782bc281b99f7748fe9f8229d671f2a4f85a`）。 [固定版本源码](https://github.com/flxnsee/gamedev-toolkit/blob/b792782bc281b99f7748fe9f8229d671f2a4f85a/plugins/blender/skills/blender-scene-audit/scripts/scene_audit.py) · [随附 MIT 许可](../tools/asset-review/gamedev-toolkit.LICENSE)

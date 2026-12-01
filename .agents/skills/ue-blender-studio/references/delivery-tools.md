# 交付岗的最小工具集

| 需要交付的结果 | 先走项目已有路径 | 扩展条件 |
|---|---|---|
| Win64 C++ 可玩包 | 从 .uproject 找引擎，按项目已有 Target/配置用 UBT、UAT BuildCookRun；核对 MSVC 与 Windows SDK，项目副本使用独立输出和 UserDir。检查首图与软引用、真实操作、存档重启 | 仅当目标平台编译或签名出现实际缺口时补对应工具链 |
| 二进制资产协作 | 先确认现有版本管理。Git 项目读 .gitattributes 与 LFS 跟踪状态，确认本机取到真实资产；Perforce 项目按实际锁与变更列表工作。每个二进制包只有一个写入者 | 本机有 git-lfs 并不代表项目已启用 LFS；独立副本可直接作为一次受控实验 |
| Windows 帧时间 | 用 Unreal Insights 区分游戏、渲染和 GPU 开销；比较相同负载。冷启动卡顿结合 PSO 验证 | D3D12 某个像素、绘制或资源状态需要进一步定位时查微软 PIX；按具体问题启动工具 |
| Android/iOS 构建 | Android 按对应 UE 版本用 Turnkey 检查 SDK/NDK/JDK，真机部署并持续测试帧时、内存及温度。iOS 核对当前版本要求的 macOS、Xcode、签名与目标设备，Windows 可采用已配置的远程 Mac | 桌面预览的记录只归入预览结果；按实际目标硬件补真机结果 |
| 长线资源交付 | 先用项目的分块/清单机制，验证首装、上版升级、下载中断恢复、可选语音包及旧进度 | 设计需要跨设备存档或下载章节时才接实际存储或内容托管，服务供应商依项目选择 |

内容生产优先 Blender 建模、UV、烘焙、绑定及 UE 材质、PCG、Niagara、Sequencer、Control Rig、MetaSounds。只在现有流程遇到可复现且影响交付的瓶颈时评估专业外部软件，按节约的制作工时或增加的可测质量决定是否纳入。

[Android 平台要求](https://dev.epicgames.com/documentation/unreal-engine/android-support-for-unreal-engine?application_version=5.8) · [iOS 平台要求](https://dev.epicgames.com/documentation/en-us/unreal-engine/ios-ipados-and-tvos-development-requirements-for-unreal-engine?application_version=5.8) · [Git LFS](https://git-lfs.com/) · [Windows PIX](https://devblogs.microsoft.com/pix/gpu-captures/)

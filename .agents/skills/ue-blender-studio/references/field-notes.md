# 制作参考

这些是选择制作规则的一手案例。案例中的模型、插件、引擎版本和团队规模不构成本技能的依赖。

- **共享引擎和首包**。Take’n! 团队记录了并行编译争用、测试实例占编辑器端口，以及首次打包时才发现天空资源未 Cook。可分开实例和写入对象，在首个可玩章节安排打包。[团队复盘](https://chainsawteam.itch.io/taken/devlog/1782322/how-we-made-taken-directing-a-crew-of-ai-agents-for-four-days)
- **真实玩家路径**。UNREEL 的自动玩家能穿过座椅，换用玩家碰撞胶囊后才看出交互货架朝向不合理。用自动化覆盖规则，并在正式控制路径检验可达性。[作者日志](https://lucasrfen.itch.io/unreel/devlog/1782298/unreel-an-epic-ai-megajam-devlog)
- **资产交接**。开源 Blender for Unreal Engine 提供骨骼、碰撞和插槽的交接实现。Polycount 的场景作者在引擎中检查 Blender 模块的尺度与重复感后再细化材质。[GitHub 项目](https://github.com/xavier150/Blender-For-UnrealEngine-Addons) · [Polycount 制作记录](https://polycount.com/discussion/237936/sci-fi-atrium-environment-wip-ue5)
- **X 作者经验**。One More Take 作者介绍用 Blender 脚本搭场景和道具，再在 UE 中整合。《千甲者》作者分别记录美术方向、音效混合和数值基线失准造成的返工。采用游戏内画面、整场混音和实测时长作为交接依据。X 原页读取受限，文字通过作者收录页、作品页或原帖公开副本核对。[One More Take 原帖](https://x.com/chongdashu/status/2122150154316988471) · [公开副本](https://teapawt.net/chongdashu/status/2122150154316988471) · [作品页](https://aioriented.itch.io/one-more-take) · [千甲者作者收录](https://senk.dev/)
- **世界设计与角色生产**。Guerrilla 的关卡分享从环境谜题概念走到灰盒与试玩。《原神》制作人讲解角色、场景与开放世界如何遵循相同视觉方向。《崩铁》主策谈到应提前明确角色技能，以规划队伍组合。拿这些项目的制作问题作为参考，技术实现依当前 UE 工程选择。[Guerrilla 分享](https://www.gdcvault.com/play/1034875/Relic-Ruins-Creating-Environmental-Puzzles) · [原神制作人分享](https://www.gdcvault.com/play/1027539) · [崩铁主策访谈](https://www.gamersheroes.com/features/honkai-star-rail-gdc-2025-interview-chengnan-an-discusses-creation-community-and-more/)
- **移动交付**。真机的持续负载和热限制影响帧时间；长线更新还需处理历史章节资源。[Android 游戏热管理](https://developer.android.com/games/optimize/adpf/thermal) · [崩铁版本公告](https://hsr.hoyoverse.com/en-us/news/158598)

#!/usr/bin/env python3
"""Prepare native Codex spawn arguments from a web game work brief. Uses no network."""

import argparse
from dataclasses import dataclass
from graphlib import CycleError, TopologicalSorter
import json
from pathlib import Path, PurePosixPath
import re
import sys


PROFILES = {
    "sol_medium": ("gpt-6.2-sol", "medium"),
    "sol_max": ("gpt-6.2-sol", "max"),
    "astra_medium": ("gpt-6.2-astra", "medium"),
    "astra_xhigh": ("gpt-6.2-astra", "xhigh"),
}
MAX_CHILDREN = 9

# Keeping the assignment and the child instructions together prevents routing drift.
ROLES = {
    "producer": (
        "astra_medium", "制作人",
        "以正式入口、玩家操作和阻断点定义版本范围。按依赖、资产消费者、写入权限和设备占用排程，指定交付构建与验收路径。",
    ),
    "director": (
        "astra_medium", "游戏总监",
        "把玩家可获信息、可执行输入、状态迁移和结果反馈按发生顺序写成一段可回放操作。给出另一种输入产生的分支或中断，指定规则所有者与反馈事件的消费者。",
    ),
    "art_lead": (
        "astra_medium", "美术指导",
        "以基线实帧锁定投影、画幅、主体屏占和遮挡次序。将目标图中的差异定位到几何轮廓、材质通道、光源或动作相位，按机位与时间码派给对应岗位。",
    ),
    "tech_lead": (
        "astra_xhigh", "技术总监",
        "从复现输入追踪状态所有者、调用路径与资源生命周期。按目标设备记录首用、稳态与资源预算，选能区分候选成因的观测点，并写明保留基线的条件。",
    ),
    "combat_design": (
        "sol_medium", "战斗与遭遇策划",
        "定义遭遇激活条件、参战单位、攻击预备段、生效段、恢复段与反制输入窗口。按同一初始状态重放成功反制和错过窗口，核对命中与结算次数。",
    ),
    "systems_design": (
        "sol_medium", "系统与数值策划",
        "指定资源来源与消耗、结算次序、收益函数、上限和适用阶段。用同一初始库存跑典型与边界配置，对照投入、到账、余额与解锁结果。",
    ),
    "level_design": (
        "sol_medium", "关卡与探索设计",
        "用灰盒标定主路、分岔、通行净宽、遮挡体、地标首见点及回接位置。复走规定路线，标出玩家发现出口和进入触发区的位置。",
    ),
    "narrative_quest": (
        "sol_medium", "叙事与任务设计",
        "用任务前置、玩家已获线索、分支条件、对白触发器和互斥结算描述叙事。复走改选、失败或重读存档，核对线索出现顺序与任务标志。按用户指定内容保留对白原文。",
    ),
    "gameplay": (
        "sol_medium", "玩法工程",
        "追踪输入采样、动作授权、输入缓冲的消费与状态提交。用按下、保持、释放或中断中相关的一组输入核对响应、结算及重试后的状态。小工单可包含相邻移动与碰撞调用。",
    ),
    "simulation": (
        "sol_max", "物理与模拟",
        "指定碰撞体、参考坐标、模拟步长、接触法线或约束。以同一初始姿态和输入核对接触位置、碰撞事件次数及变更体积。小工单可包含已约定的 NPC 状态响应。",
    ),
    "enemy_ai": (
        "sol_max", "敌人与首领 AI",
        "定义感知事件的来源和时刻、视线遮挡、最后已知位置、记忆衰减与状态退出条件。用遮挡后静默及单次新线索作对照，核对目标选择、搜查和回归巡逻。",
    ),
    "render": (
        "sol_max", "渲染",
        "在目标渲染后端定位绘制通道、材质输入、阴影可见性、深度或历史采样。固定投影、曝光、输出和内部绘制尺寸，只改待测项，报告像素差异位置和计时范围。",
    ),
    "world_art": (
        "sol_medium", "环境与场景美术",
        "以场景单位或原生像素标注构件截面、间距、接缝、接地轮廓和前后遮挡。按既有通路与观察距离横移，核对侧面显露、地标可见性与通行净宽。",
    ),
    "character_art": (
        "sol_medium", "角色与装备美术",
        "指定轮廓锚点、头肩比例、负空间、服装层厚、材质分区及骨骼挂点。按同姿态正侧视和未参与调整的转身视角，检查身份特征、关节余量与穿插。",
    ),
    "animation": (
        "sol_medium", "角色绑定与动作",
        "标记预备、接触、支撑、释放与恢复的相位，按相关动作约定骨骼或精灵锚点。用同一输入观察支撑点世界坐标漂移、次级运动衰减及打断时的姿态连续性。",
    ),
    "tech_art_vfx": (
        "sol_max", "技术美术与特效",
        "为材质实例指定贴图通道、采样坐标与尺度，为粒子或预警指定发射事件、空间、寿命与消散条件。只选本单涉及的系统，核对遮挡次序、事件同步和绘制成本。",
    ),
    "cinematics": (
        "sol_medium", "镜头与过场演出",
        "指定投影模式、视场角轴向或正交范围、机位轨迹、主体屏占、切点和输入交还事件。用原速播放及跳过路径核对屏幕运动、剧情标志和操控恢复。",
    ),
    "ui_audio": (
        "sol_medium", "界面与交互反馈",
        "用控件状态、命中区域、焦点顺序、遮挡和反馈事件描述 HUD 与菜单。在目标视口按实际输入核对选中、确认与取消后的焦点。小工单可同步处理对应音效触发。",
    ),
    "audio": (
        "sol_medium", "互动音乐与声音",
        "由玩法事件给出起音时刻、声源位置与监听者朝向。按工单比较距离衰减、直达声与混响、声像、电平或音乐转段，原路转头或重复触发，核对方向、尾音与实例数。",
    ),
    "mobile_platform": (
        "sol_medium", "移动平台工程",
        "记录 CSS 视口、设备像素比、安全区、触点标识与页面前后台事件。按目标真机复走相关手势、旋转或恢复，核对触点归属、遮挡及输入状态。",
    ),
    "delivery_perf": (
        "sol_medium", "加载与交付",
        "由公开或本地发行入口追踪资源依赖、分块请求、解码、上传与首次有效输入。按工单验证在线或离线产物的实际入口、请求与缓存条件。",
    ),
    "perf": (
        "sol_medium", "性能分析",
        "标注设备、后端、内外分辨率、缓存、样本数及计时起止。报告前台帧间隔中位数、P95 或首用尖峰中与问题相关的项，分别标明 CPU 提交、GPU 时间与网络观测的来源。",
    ),
    "playtest": (
        "sol_medium", "独立试玩",
        "按指定入口与输入复走游戏，记录初始状态、触发操作、实际反馈、复现步骤及设备。区分玩家自述、代理观察、确定性回放和实测状态。",
    ),
    "visual_review": (
        "astra_medium", "画面与动作审核",
        "盲评先观察匿名原幅静帧与原速实录。按对象、视角或时间码记录轮廓断开、穿插、滑步、闪烁或身份特征是否可辨。记录差异或持平后揭盲，收到版本映射时标为知情评审。",
    ),
    "integration_review": (
        "sol_max", "代码交叉审核",
        "沿直接调用方核对接口契约、事件发出与消费顺序及资源生命周期。定位触发输入与代码位置，区分可由代码确认的状态变更和仍需运行验证的行为。",
    ),
    "research": (
        "sol_medium", "一手技术调研",
        "从维护者源码、规格或开发者原始数据提取术语定义、输入条件、计时边界和适用版本。注明哪些结论有本项目实测，给出决定是否采用该方案所需的最小对照。",
    ),
}

# This rule also travels with standalone workers and the host's image-generation action.
PRODUCTION_LANGUAGE = (
    "全部制作指令、生成提示、交接和评审结论使用本岗位的游戏制作术语。"
    "把对象、输入或触发、要改变的参数或状态关系、可复核的输出写在同一任务中。"
    "感受词仅保存在注明来源的用户原话、玩家反馈或需逐字保留的作品文本中。实施段遇到未译原话，先转为本岗规格。只读核查写观察对象、取样操作和判断依据。"
    "核实现有部件、能力和接口，新设项标为候选。未知参数标注取样方法或试值来源。精确的单点任务直接执行。"
)

LEAD_ROLES = ("art_lead", "director", "producer", "tech_lead")
GENERATE_REFERENCE = (
    "开工时亲自调用内置 image_gen。生图提示按游戏制作术语写对象、空间关系和可见结果。"
    "已有游戏使用查看过的同机位实帧作编辑输入，新作按玩家视角出概念目标图。"
    "按投影方式记录透视视场角轴向或正交范围，锁定主体屏占、前后景遮挡与主光方向，"
    "指定部件截面、接缝或材质通道的可见差异。动作用预备、接触、恢复等关键姿态表示，时序交给实机回放。"
    "项目允许位图且需改善表面时，另用 image_gen 试制平铺基础色或带真实 alpha 的局部贴花。"
    "交接纹理用途、局部坐标、覆盖尺寸和方向，接入材质后从正式入口按原幅与原速验证。"
    "需可编辑 SVG 时另交绘制或描摹的矢量路径。本轮已有目标图时沿用，工具不可用时由主会话接手。"
)

READ_ONLY_ROLES = {
    "producer", "director", "art_lead", "tech_lead", "perf", "playtest", "visual_review",
    "integration_review", "research",
}
MODE_INSTRUCTIONS = {
    "plan": "本轮交付指定的计划或取舍。",
    "build": "只在当前工单的授权范围内推进。",
    "verify": "按岗位在授权范围内运行已有检查或观察结果。",
}
PACKET_FIELDS = {"mode", "context", "tasks"}
QUEUE_FIELDS = {"running", "done", "max_children"}
TASK_FIELDS = {"role", "task_name", "brief"}
QUEUE_TASK_FIELDS = {"after", "writes", "uses", "review_of", "artifacts"}


@dataclass(frozen=True)
class Task:
    name: str
    role: str
    profile: str
    brief: str
    after: tuple[str, ...]
    writes: tuple[PurePosixPath, ...]
    uses: tuple[str, ...]
    review_of: tuple[str, ...]
    artifacts: tuple[str, ...]


def require_fields(value, field, required, optional=frozenset()):
    if not isinstance(value, dict):
        raise ValueError(f"{field} 需要 JSON 对象。")
    missing = required - value.keys()
    unexpected = value.keys() - required - optional
    if missing:
        raise ValueError(f"{field} 缺少字段 {'、'.join(sorted(missing))}。")
    if unexpected:
        raise ValueError(f"{field} 不接受字段 {'、'.join(sorted(unexpected))}。")


def require_text(value, field):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} 需要非空文本。")
    return value.strip()


def require_name(value, field):
    name = require_text(value, field)
    if not re.fullmatch(r"[a-z0-9_]+", name):
        raise ValueError(f"{field} 只能使用小写字母、数字或下划线。收到 {name!r}。")
    return name


def require_path(value, field):
    path_text = require_text(value, field)
    path = PurePosixPath(path_text)
    if (
        path.is_absolute() or not path.parts or ".." in path.parts
        or path.as_posix() != path_text or "\\" in path_text or "\x00" in path_text
        or re.match(r"^[a-zA-Z]:", path_text)
    ):
        raise ValueError(
            f"{field} 需要规范的工作区相对路径。收到 {path_text!r}。"
            "请使用 / 分隔，去掉 .、..、空路径组件和尾部斜杠。"
        )
    return path


def read_items(value, field, parse_item=require_text):
    if not isinstance(value, list):
        raise ValueError(f"{field} 需要数组。")
    items = tuple(parse_item(item, field) for item in value)
    if len(items) != len(set(items)):
        raise ValueError(f"{field} 不能包含重复条目。")
    return items


def is_read_only(mode, role, review_of):
    return mode != "build" or role in READ_ONLY_ROLES or bool(review_of)


def read_task(data, mode, next_batch):
    optional = {"profile"}
    if next_batch:
        optional.update(QUEUE_TASK_FIELDS)
    require_fields(data, "工单", TASK_FIELDS, optional)
    name = require_name(data["task_name"], "task_name")
    role = require_text(data["role"], f"{name}.role")
    if role not in ROLES:
        raise ValueError(f"未知岗位 {role}。用 --list 查看可用岗位。")
    profile = require_text(data.get("profile", ROLES[role][0]), f"{name}.profile")
    if profile not in PROFILES:
        raise ValueError(f"{name}.profile 可选 {'、'.join(PROFILES)}。")
    if profile == "astra_xhigh" and role not in ("director", "tech_lead"):
        raise ValueError(f"{name}.profile 的 astra_xhigh 仅供游戏总监 director 或技术总监 tech_lead 裁决关键问题。")
    brief = require_text(data["brief"], f"{name}.brief")
    after = read_items(data.get("after", []), f"{name}.after", require_name)
    writes = read_items(data.get("writes", []), f"{name}.writes", require_path)
    uses = read_items(data.get("uses", []), f"{name}.uses")
    artifacts = read_items(data.get("artifacts", []), f"{name}.artifacts")

    review_of = ()
    if "review_of" in data:
        targets = data["review_of"]
        if isinstance(targets, str):
            targets = [targets]
        review_of = read_items(targets, f"{name}.review_of", require_name)
        if not review_of:
            raise ValueError(f"{name}.review_of 至少需要一个被核查的工单名。")
        after = tuple(dict.fromkeys((*after, *review_of)))

    if writes and is_read_only(mode, role, review_of):
        raise ValueError(f"工单 {name} 为只读，不能声明 writes 路径。")
    return Task(name, role, profile, brief, after, writes, uses, review_of, artifacts)


def dependency_handoff(dependencies):
    blocks = ["已完成的前置工单"]
    for dependency in dependencies:
        lines = [f"工单 {dependency.name}"]
        if dependency.writes:
            lines.append("声明的写入路径")
            lines.extend(f"- {path}" for path in dependency.writes)
        if dependency.artifacts:
            lines.append("可核对的产物和接口")
            lines.extend(f"- {artifact}" for artifact in dependency.artifacts)
        blocks.append("\n".join(lines))
    return "\n\n".join(blocks)


def spawn_arguments(task, mode, context, *, dependencies=(), legacy=False, image_lead=None):
    _, title, duty = ROLES[task.role]
    model, effort = PROFILES[task.profile]
    if task.writes:
        scope = "只写以下路径，遵循约定接口。\n" + "\n".join(
            f"- {path}" for path in task.writes
        )
    elif legacy and not is_read_only(mode, task.role, task.review_of):
        scope = "只写宿主在工单中分配给你的路径，遵循约定接口。"
    else:
        scope = "本工单只读，保持项目文件不变。获准的观测证据可回传给宿主，或保存到授权的临时位置。"

    sections = [
        f"你负责网页游戏的「{title}」。{duty}",
        PRODUCTION_LANGUAGE,
        f"{MODE_INSTRUCTIONS[mode]}按这张工单选用相关岗位方法。子任务不再派人。遵守工作区与用户约束。",
        f"共同上下文\n{context}",
        f"你的工单\n{task.brief}",
        scope,
    ]
    if task.role in LEAD_ROLES and mode in ("plan", "build"):
        knowledge = Path(__file__).resolve().parents[1] / "references" / "knowledge"
        sections.append(
            f"由指挥和宿主先解释模糊目标。按需查阅工单方法（{knowledge / 'intent-to-spec.md'}）"
            f"和适用的制作经验（{knowledge / 'index.md'}）。"
            "从玩家应看见、听见或做到什么入手，旧作找现版样本及能区分的成因，新作定一个可演示的操作，再指明实现对象、作用关系、"
            "可复走的验收和能推翻判断的结果。证据不足时先派最小诊断，注明未知量，沿用已明确的单位和预算。"
            "返回可直接填进执行岗 brief 的任务正文，附本作证据和必要交接；已经精确的短任务维持原有粒度。"
            "验证后向宿主返回值得入库或修订的结论与边界。"
        )
    if task.name == image_lead:
        sections.append(GENERATE_REFERENCE)
    if dependencies:
        sections.append(dependency_handoff(dependencies))
    if task.uses:
        sections.append(f"本工单占用的独占资源\n{'、'.join(task.uses)}")
    if task.review_of:
        sections.append(
            f"独立核查工单\n{'、'.join(task.review_of)}\n"
            "主会话应将该核查交给独立子代理，由其他子代理分别承担被核查的工单。"
            "围绕工单中的核查问题，先依据原始需求、实际改动及直接观测形成独立判断，再对照作者对实现的说明。"
        )
    sections.append("向宿主返回具体结论、改动或观察，附上证据及会影响下一步的限制。")
    return {
        "task_name": task.name,
        "fork_turns": "none",
        "model": model,
        "reasoning_effort": effort,
        "message": "\n\n".join(sections),
    }


def validate_graph(tasks):
    graph = {}
    for task in tasks.values():
        for dependency in task.after:
            if dependency == task.name:
                raise ValueError(f"工单 {task.name} 不能依赖自身。")
            if dependency not in tasks:
                raise ValueError(f"工单 {task.name} 依赖不存在的工单 {dependency}。")
        graph[task.name] = task.after
    try:
        TopologicalSorter(graph).prepare()
    except CycleError as exc:
        raise ValueError(f"任务依赖有环。{' → '.join(exc.args[1])}。") from None


def read_state(data, field, tasks):
    names = set(read_items(data.get(field, []), field, require_name))
    unknown = names - tasks.keys()
    if unknown:
        raise ValueError(f"{field} 包含未知工单 {'、'.join(sorted(unknown))}。")
    return names


def validate_state_dependencies(tasks, running, done):
    for state, names in (("running", running), ("done", done)):
        for name in sorted(names):
            unmet = [dependency for dependency in tasks[name].after if dependency not in done]
            if unmet:
                raise ValueError(f"{state} 中的工单 {name} 缺少已完成的前置工单 {'、'.join(unmet)}。")


def find_conflict(task, active):
    for other in active:
        for path in task.writes:
            for taken in other.writes:
                if path == taken or path in taken.parents or taken in path.parents:
                    return f"写入路径 {path} 与工单 {other.name} 的路径 {taken} 冲突。"
        for resource in task.uses:
            if resource in other.uses:
                return f"独占资源 {resource} 已分配给工单 {other.name}。"
    return None


def opening_image_lead(tasks):
    for role in LEAD_ROLES:
        for task in tasks.values():
            if task.role == role and not task.after:
                return task.name
    return None


def select_tasks(tasks, mode, context, running, done, max_children, image_lead):
    active = [task for task in tasks.values() if task.name in running]
    capacity = max(0, max_children - len(active))
    spawn = []
    waiting = {}
    order = list(tasks)
    if image_lead is not None and not (running or done):
        order.remove(image_lead)
        order.insert(0, image_lead)
    for name in order:
        task = tasks[name]
        if task.name in running or task.name in done:
            continue
        unmet = [dependency for dependency in task.after if dependency not in done]
        if unmet:
            waiting[task.name] = f"等待前置工单 {'、'.join(unmet)} 完成。"
            continue
        conflict = find_conflict(task, active)
        if conflict:
            waiting[task.name] = conflict
        elif len(spawn) >= capacity:
            waiting[task.name] = f"等待空闲位置。并发上限为 {max_children}。"
        else:
            dependencies = [tasks[name] for name in task.after]
            spawn.append(spawn_arguments(task, mode, context, dependencies=dependencies, image_lead=image_lead))
            active.append(task)
    return {"spawn": spawn, "waiting": waiting}


def read_packet(data, *, next_batch=False):
    require_fields(data, "输入", PACKET_FIELDS, {"visual_pass"} | (QUEUE_FIELDS if next_batch else set()))
    mode = data["mode"]
    if not isinstance(mode, str) or mode not in MODE_INSTRUCTIONS:
        raise ValueError("mode 必须是 plan、build 或 verify。")
    visual_pass = data.get("visual_pass", mode != "verify")
    if type(visual_pass) is not bool:
        raise ValueError("visual_pass 需要布尔值。")
    context = require_text(data["context"], "context")
    raw_tasks = data["tasks"]
    if not isinstance(raw_tasks, list):
        raise ValueError("tasks 需要数组。")
    if not next_batch and not 1 <= len(raw_tasks) <= MAX_CHILDREN:
        raise ValueError(f"旧模式需要 1 到 {MAX_CHILDREN} 个已就绪工单。")

    tasks = {}
    for item in raw_tasks:
        task = read_task(item, mode, next_batch)
        if task.name in tasks:
            raise ValueError(f"task_name 在本批工单中重复。收到 {task.name!r}。")
        tasks[task.name] = task
    image_lead = opening_image_lead(tasks) if visual_pass else None
    if not next_batch:
        return [spawn_arguments(task, mode, context, legacy=True, image_lead=image_lead)
                for task in tasks.values()]

    running = read_state(data, "running", tasks)
    done = read_state(data, "done", tasks)
    overlap = running & done
    if overlap:
        raise ValueError(f"工单 {'、'.join(sorted(overlap))} 同时位于 running 和 done。")
    max_children = data.get("max_children", MAX_CHILDREN)
    if type(max_children) is not int or not 0 <= max_children <= MAX_CHILDREN:
        raise ValueError(f"max_children 需要 0 到 {MAX_CHILDREN} 之间的整数。")
    validate_graph(tasks)
    validate_state_dependencies(tasks, running, done)
    batch = select_tasks(tasks, mode, context, running, done, max_children, image_lead)
    if visual_pass and tasks and not (running or done) and (image_lead is None or max_children == 0):
        batch["host_action"] = PRODUCTION_LANGUAGE + "\n\n" + GENERATE_REFERENCE
    return batch


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--list", action="store_true", help="列出各岗位的默认模型和思考档位")
    modes.add_argument("--next", action="store_true", help="根据工单依赖、冲突和并发上限选出可派工单")
    args = parser.parse_args()
    if args.list:
        output = []
        for role, (profile, title, _) in ROLES.items():
            model, effort = PROFILES[profile]
            output.append({"role": role, "title": title, "model": model, "reasoning_effort": effort})
    else:
        try:
            output = read_packet(json.load(sys.stdin), next_batch=args.next)
        except ValueError as exc:
            parser.error(str(exc))
    print(json.dumps(output, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

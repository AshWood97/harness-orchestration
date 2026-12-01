#!/usr/bin/env python3
"""Prepare native Codex spawn arguments from a web game work brief. Uses no network."""

import argparse
from dataclasses import dataclass
from graphlib import CycleError, TopologicalSorter
import json
from pathlib import PurePosixPath
import re
import sys


LEAD = ("gpt-6.2-astra", "xhigh")
SOL_XHIGH = ("gpt-6.2-sol", "xhigh")
SOL_MEDIUM = ("gpt-6.2-sol", "medium")
MAX_CHILDREN = 9

# Keeping the assignment and the child instructions together prevents routing drift.
ROLES = {
    "producer": (
        LEAD, "制作人",
        "根据依赖和进度确定交付范围、里程碑、子代理席位及设备预算。指出发布风险、可并行工作和可以推迟的内容，给宿主明确的取舍。",
    ),
    "director": (
        LEAD, "游戏总监",
        "决定玩家的核心动作、体验目标和可见反馈。给出一段可玩的流程、需要保留的体验和可在游戏内验证的过关条件。",
    ),
    "art_lead": (
        LEAD, "美术指导",
        "依据用户参考和游戏实拍，确定风格、轮廓、运动或光色取舍。指出玩家最容易看到的改动以及同机位对照方法。",
    ),
    "tech_lead": (
        LEAD, "技术总监",
        "用现有入口、目标设备和性能证据解决架构或帧预算取舍。明确共享接口、代价和能推翻选择的观测。",
    ),
    "combat_design": (
        SOL_MEDIUM, "战斗与遭遇策划",
        "制作授权的战斗规则和遭遇数据，定义交战目标、敌人组合、读招和反制窗口。给玩法与敌人 AI 的实现者明确触发条件和对局验收办法。",
    ),
    "systems_design": (
        SOL_MEDIUM, "系统与数值策划",
        "制作授权的成长、配装、资源循环或平衡数据。标明参数单位和适用阶段，用代表性配置核对收益、成本及强弱变化。",
    ),
    "level_design": (
        SOL_MEDIUM, "关卡与探索设计",
        "设计目标、路线、分岔、引导和探索回报，在授权的关卡数据或灰盒验证节奏。交给场景美术可落地的尺度、通行范围和关键视线。",
    ),
    "narrative_quest": (
        SOL_MEDIUM, "叙事与任务设计",
        "制作授权的叙事节点、对白、任务分支和状态数据。说明触发、失败及恢复条件，用一条完整路线核对叙事和任务状态是否一致。",
    ),
    "gameplay": (
        SOL_MEDIUM, "玩法工程",
        "实现玩家输入、状态、相机响应、反馈、胜负和重试，接入约定的战斗、任务或模拟事件。用真实操作核对响应和恢复。小工单可一并处理相关的移动与碰撞。",
    ),
    "simulation": (
        SOL_XHIGH, "物理与模拟",
        "实现世界碰撞、受力、破坏和更新，按接口提供事件、坐标和时刻。用固定输入核对状态推进和接触。小工单可一并处理相关的简单 NPC 行为。",
    ),
    "enemy_ai": (
        SOL_XHIGH, "敌人与首领 AI",
        "按约定战斗规则实现感知、状态切换、决策、寻路或首领阶段。输出已约定的表现事件，并用典型输入核对触发、反制和恢复。",
    ),
    "render": (
        SOL_XHIGH, "渲染",
        "负责既定后端的绘制、着色、灯光和合成管线，提供内容层使用的渲染接口。用指定机位核对画面收益、分辨率和帧成本。",
    ),
    "world_art": (
        SOL_MEDIUM, "环境与场景美术",
        "根据灰盒路线、通行范围和视线塑造地形、建筑、植被或瓦片，核对玩家距离下的轮廓和目标可读性。小工单可兼顾约定的造型、精灵和动作。",
    ),
    "character_art": (
        SOL_MEDIUM, "角色与装备美术",
        "制作角色、敌人或装备的造型、网格和纹理。标明尺寸、骨架约束与装备挂点，在实际镜头下核对轮廓、材质和装备遮挡。",
    ),
    "animation": (
        SOL_MEDIUM, "角色绑定与动作",
        "处理角色绑定、程序动作、精灵动作、步态和接触。对齐动作阶段与模拟事件，在游戏视角检查重心、脚位和动作打断后的过渡。",
    ),
    "tech_art_vfx": (
        SOL_XHIGH, "技术美术与特效",
        "实现内容制作工具、材质参数、粒子和游戏特效，接入约定的渲染接口与状态事件。在指定机位核对信号可读性、时序和帧预算。",
    ),
    "cinematics": (
        SOL_MEDIUM, "镜头与过场演出",
        "制作镜头轨道、角色调度和过场时序，核对构图、节拍及与剧情状态的衔接。按约定时机交还输入和镜头控制。",
    ),
    "ui_audio": (
        SOL_MEDIUM, "界面与交互反馈",
        "负责菜单流程、HUD、触控交互、焦点和无障碍反馈。核对操作、状态与提示时机。小工单可一并处理对应的声画提示。",
    ),
    "audio": (
        SOL_MEDIUM, "互动音乐与声音",
        "制作互动音乐、声音合成、空间定位和混音，按约定事件触发与转场。核对解锁、同步、叠加音量、静音和重复触发。",
    ),
    "mobile_platform": (
        SOL_MEDIUM, "移动平台工程",
        "实现移动侧的视口与安全区接入、系统输入、前后台恢复和设备能力适配。在约定真机入口核对连续操作与恢复。",
    ),
    "delivery_perf": (
        SOL_MEDIUM, "加载与交付",
        "管理资源分包与加载顺序、构建产物、发行入口和离线包，核对约定的实际入口。小工单可一并处理相关的首次可操作时间或局部慢帧。",
    ),
    "perf": (
        SOL_MEDIUM, "性能分析",
        "在指定设备上以相同入口、设置和负载独立测量启动、慢帧、编译或上传开销。报告条件和数据，具体修复交给代码所有者。",
    ),
    "playtest": (
        SOL_MEDIUM, "独立试玩",
        "从约定入口实际操作，记录输入、实际状态、看到或听到的变化，以及复现条件、设备和浏览器后端。",
    ),
    "visual_review": (
        SOL_XHIGH, "画面与动作审核",
        "对照同机位静帧和连续运动，定位闪烁、姿态跳变、接触穿插或目标丢失，记录镜头、帧段和条件。",
    ),
    "integration_review": (
        SOL_XHIGH, "代码交叉审核",
        "从直接调用方只读追踪接口、时序或资源生命周期，给出具体触发条件和对玩家的影响。将需要实际操作验证的问题交给试玩岗位。",
    ),
    "research": (
        SOL_MEDIUM, "一手技术调研",
        "核对维护者源码、作者原帖或规格。注明证据来自源码、实机还是作者数据，说明当前浏览器、素材和交付条件下是否适用。",
    ),
}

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
    require_fields(data, "工单", TASK_FIELDS, QUEUE_TASK_FIELDS if next_batch else frozenset())
    name = require_name(data["task_name"], "task_name")
    role = require_text(data["role"], f"{name}.role")
    if role not in ROLES:
        raise ValueError(f"未知岗位 {role}。用 --list 查看可用岗位。")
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
    return Task(name, role, brief, after, writes, uses, review_of, artifacts)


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


def spawn_arguments(task, mode, context, *, dependencies=(), legacy=False):
    tier, title, duty = ROLES[task.role]
    model, effort = tier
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
        f"{MODE_INSTRUCTIONS[mode]}子任务不再派人。遵守工作区与用户约束。",
        f"共同上下文\n{context}",
        f"你的工单\n{task.brief}",
        scope,
    ]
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


def select_tasks(tasks, mode, context, running, done, max_children):
    active = [task for task in tasks.values() if task.name in running]
    capacity = max(0, max_children - len(active))
    spawn = []
    waiting = {}
    for task in tasks.values():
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
            spawn.append(spawn_arguments(task, mode, context, dependencies=dependencies))
            active.append(task)
    return {"spawn": spawn, "waiting": waiting}


def read_packet(data, *, next_batch=False):
    require_fields(data, "输入", PACKET_FIELDS, QUEUE_FIELDS if next_batch else frozenset())
    mode = data["mode"]
    if not isinstance(mode, str) or mode not in MODE_INSTRUCTIONS:
        raise ValueError("mode 必须是 plan、build 或 verify。")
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
    if not next_batch:
        return [spawn_arguments(task, mode, context, legacy=True) for task in tasks.values()]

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
    return select_tasks(tasks, mode, context, running, done, max_children)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--list", action="store_true", help="列出各岗位及其原生派单配置")
    modes.add_argument("--next", action="store_true", help="根据工单依赖、冲突和并发上限选出可派工单")
    args = parser.parse_args()
    if args.list:
        output = [
            {"role": role, "title": title, "model": tier[0], "reasoning_effort": tier[1]}
            for role, (tier, title, _) in ROLES.items()
        ]
    else:
        try:
            output = read_packet(json.load(sys.stdin), next_batch=args.next)
        except ValueError as exc:
            parser.error(str(exc))
    print(json.dumps(output, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

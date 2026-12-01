"""Build an offline review folder and a separate private answer key."""

import argparse
import csv
from contextlib import ExitStack
from dataclasses import dataclass
from html import escape
import json
from pathlib import Path
from secrets import SystemRandom
from shutil import copyfileobj


MEDIA_TYPES = {".png": "image/png", ".mp4": "video/mp4", ".wav": "audio/wav"}


@dataclass(frozen=True)
class Variant:
    identifier: str
    source: Path


@dataclass(frozen=True)
class Case:
    identifier: str
    question: str
    variants: tuple[Variant, Variant]


def text_field(record: object, field: str, context: str) -> str:
    if not isinstance(record, dict):
        raise ValueError(f"{context}应为 JSON 对象。")
    value = record.get(field)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{context}的 {field} 需要非空文本。")
    return value


def read_variant(record: object, base: Path, context: str) -> Variant:
    identifier = text_field(record, "id", context)
    source = (base / text_field(record, "file", context)).resolve()
    if source.suffix.lower() not in MEDIA_TYPES:
        raise ValueError(f"{context}仅支持 PNG、MP4 和 WAV。")
    if not source.is_file() or source.stat().st_size == 0:
        raise ValueError(f"{context}的媒体文件缺失或为空：{source}")
    return Variant(identifier, source)


def load_cases(spec: Path) -> list[Case]:
    spec = spec.expanduser().resolve(strict=True)
    payload = json.loads(spec.read_text(encoding="utf-8-sig"))
    records = payload.get("cases") if isinstance(payload, dict) else None
    if not isinstance(records, list) or not records:
        raise ValueError("JSON 需要至少一题，放在 cases 数组中。")

    cases = []
    seen = set()
    for number, record in enumerate(records, start=1):
        context = f"第 {number} 题"
        identifier = text_field(record, "id", context)
        question = text_field(record, "question", context)
        if identifier in seen:
            raise ValueError(f"题目 id 重复：{identifier}")
        seen.add(identifier)

        variants = record.get("variants")
        if not isinstance(variants, list) or len(variants) != 2:
            raise ValueError(f"{context}需要恰好两个版本。")
        first = read_variant(variants[0], spec.parent, f"{context}的第一个版本")
        second = read_variant(variants[1], spec.parent, f"{context}的第二个版本")
        if first.identifier == second.identifier:
            raise ValueError(f"{context}的两个版本需要不同的 id。")
        if first.source.suffix.lower() != second.source.suffix.lower():
            raise ValueError(f"{context}的两个版本需要相同的媒体格式。")
        cases.append(Case(identifier, question, (first, second)))
    return cases


def new_output_path(path: Path) -> Path:
    path = path.expanduser()
    if path.exists() or path.is_symlink():
        raise FileExistsError(f"输出已存在：{path}")
    path = path.resolve()
    if not path.parent.is_dir():
        raise FileNotFoundError(f"输出的父目录不存在：{path.parent}")
    return path


def render_option(number: int, name: str) -> str:
    label = f"选项 {number}"
    src = escape(f"media/{name}", quote=True)
    suffix = Path(name).suffix
    if suffix == ".png":
        media = f'<img src="{src}" alt="{label}">'
    else:
        tag = "video" if suffix == ".mp4" else "audio"
        media = (
            f'<{tag} controls preload="metadata" aria-label="{label}">'
            f'<source src="{src}" type="{MEDIA_TYPES[suffix]}">'
            f'</{tag}> <a href="{src}">打开媒体文件</a>'
        )
    return f"<figure><figcaption>{label}</figcaption>{media}</figure>"


def render_case(review_id: str, question: str, names: list[str]) -> str:
    options = "\n".join(render_option(number, name) for number, name in enumerate(names, 1))
    return (
        f'<section aria-labelledby="{review_id}">'
        f'<h2 id="{review_id}">{review_id}</h2>'
        f'<p class="question">{escape(question)}</p>'
        f'<div class="options">{options}</div></section>'
    )


def render_page(sections: list[str]) -> str:
    return """<!doctype html>
<html lang="zh-CN">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>离线盲评</title>
<style>
:root { color-scheme: light dark; font: 16px/1.6 system-ui, sans-serif; }
main { max-width: 72rem; margin: auto; padding: 1rem; }
section { margin-block: 2rem; }
.question { white-space: pre-wrap; }
.options { display: grid; gap: 1rem; grid-template-columns: repeat(auto-fit, minmax(min(100%, 22rem), 1fr)); }
figure { min-width: 0; margin: 0; }
figcaption { margin-bottom: .5rem; font-weight: 600; }
img, video, audio { display: block; width: 100%; }
img, video { height: auto; }
</style>
<main>
<h1>离线盲评</h1>
<p>按题比较两个选项。在答卷的 choice 填 1、2 或 tie，可在 note 记录理由。</p>
<p><a href="answers.csv" download>下载空白答卷 CSV</a></p>
""" + "\n".join(sections) + "\n</main>\n</html>\n"


def write_package(cases: list[Case], public_dir: Path, private_map: Path) -> None:
    public_dir = new_output_path(public_dir)
    private_map = new_output_path(private_map)
    if private_map.is_relative_to(public_dir):
        raise ValueError("请把私有映射放在公开评审目录之外。")

    rng = SystemRandom()
    sections = []
    key = {}
    media_dir = public_dir / "media"
    with ExitStack() as rollback:
        with private_map.open("x", encoding="utf-8") as mapping:
            rollback.callback(private_map.unlink, missing_ok=True)
            public_dir.mkdir()
            rollback.callback(public_dir.rmdir)
            media_dir.mkdir()
            rollback.callback(media_dir.rmdir)

            for number, case in enumerate(cases, start=1):
                review_id = f"Q{number:03d}"
                order = list(case.variants)
                rng.shuffle(order)
                names = []
                options = {}
                for choice, variant in enumerate(order, start=1):
                    name = f"{review_id.lower()}-{choice}{variant.source.suffix.lower()}"
                    target = media_dir / name
                    with variant.source.open("rb") as incoming, target.open("xb") as outgoing:
                        rollback.callback(target.unlink, missing_ok=True)
                        copyfileobj(incoming, outgoing)
                    names.append(name)
                    options[str(choice)] = {
                        "variant_id": variant.identifier,
                        "source_file": str(variant.source),
                    }

                sections.append(render_case(review_id, case.question, names))
                key[review_id] = {"case_id": case.identifier, "choices": options}

            answers_path = public_dir / "answers.csv"
            with answers_path.open("x", encoding="utf-8", newline="") as output:
                rollback.callback(answers_path.unlink, missing_ok=True)
                writer = csv.writer(output)
                writer.writerow(("case_id", "choice", "note"))
                writer.writerows((review_id, "", "") for review_id in key)

            page_path = public_dir / "index.html"
            with page_path.open("x", encoding="utf-8") as output:
                rollback.callback(page_path.unlink, missing_ok=True)
                output.write(render_page(sections))

            json.dump(key, mapping, ensure_ascii=False, indent=2)
            mapping.write("\n")
        rollback.pop_all()


def main() -> None:
    parser = argparse.ArgumentParser(description="从同条件的媒体对照生成离线盲评包。")
    parser.add_argument("--spec", type=Path, required=True, help="主评使用的题目 JSON")
    parser.add_argument("--out", type=Path, required=True, help="新建的公开评审目录")
    parser.add_argument("--private-map", type=Path, required=True, help="公开目录之外的新真值 JSON")
    args = parser.parse_args()
    try:
        write_package(load_cases(args.spec), args.out, args.private_map)
    except (ValueError, OSError) as error:
        parser.error(str(error))

    print(f"评审页：{args.out / 'index.html'}")
    print(f"私有映射：{args.private_map}")


if __name__ == "__main__":
    main()

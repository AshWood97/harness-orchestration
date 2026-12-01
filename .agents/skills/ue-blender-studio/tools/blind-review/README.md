# 离线盲评

用两份已对齐的媒体出一道盲评题。工具使用 Python 3.10 或更新版本的标准库，生成可离线打开的评审目录和单独的真值映射。

## 出题与生成

把下面的最小示例存为主评私有的 `review-spec.json`，替换媒体路径与问题。可在 `cases` 中追加题目。题目 `id` 在清单中须唯一，每题恰好有两个不同的版本 `id`。同一题使用相同格式的 PNG、MP4 或 WAV。媒体路径可为绝对路径，也可相对于 JSON 文件所在目录。

```json
{
  "cases": [
    {
      "id": "roughness",
      "question": "哪一组中，人物头盔与衣物的材质区分更清楚？",
      "variants": [
        {"id": "baseline", "file": "captures/baseline.png"},
        {"id": "candidate", "file": "captures/candidate.png"}
      ]
    }
  ]
}
```

把 `$studioSkill` 设为这个技能的实际绝对路径，然后在保存清单的目录运行以下命令。

```powershell
$blindReview = Join-Path $studioSkill 'tools/blind-review/blind_review.py'
python -B -X utf8 $blindReview --spec '.\review-spec.json' --out '.\review-round-1' --private-map '.\review-round-1-key.json'
```

`--out` 为新的公开目录。`--private-map` 为公开目录之外的一个新文件。两个输出的父目录须已存在。已存在的目录或文件会报错。

## 评审与揭盲

把整个公开目录交给评审。评审双击 `index.html`，按题查看画面或分别播放片段。使用包内的 `answers.csv` 填写 `choice`（`1`、`2` 或 `tie`），需要时填写 `note`。主评收回答卷后，在私有映射里用答卷的 `case_id` 和选项号找到真实版本。出题 JSON 和映射都由主评保管。

页面、媒体文件名和答卷使用工具分配的题号与随机选项号，原始路径和版本名保存在私有映射中。问题文字会显示给评审。媒体按原样复制，出题前检查并处理媒体内部的片头、HUD、水印、字幕、对白、音轨命名和嵌入元数据。视频与声音在本地浏览器播放，出题时使用浏览器支持的编码。采集、剪辑、对时和实测判定沿用项目的工作流程。

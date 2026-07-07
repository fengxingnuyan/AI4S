#!/usr/bin/env python3
"""Generate draft signal cards from indexed offline/local materials.

Use this after index_local_materials.py. The script turns local-material-index
records into per-material markdown cards and a lightweight cross-material
workbench so screenshots, meeting notes, and local files can feed directly
into mentor distillation instead of remaining as a raw upload list.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any


SIGNAL_PATTERNS = {
    "problem_selection": [
        r"值得做",
        r"问题",
        r"意义",
        r"motivation",
        r"novel",
        r"interesting",
        r"重要",
    ],
    "method_pushback": [
        r"不行",
        r"太弱",
        r"空泛",
        r"baseline",
        r"ablation",
        r"why",
        r"怎么证明",
        r"convinc",
    ],
    "evaluation_standard": [
        r"实验",
        r"验证",
        r"evidence",
        r"metric",
        r"benchmark",
        r"error analysis",
        r"robust",
        r"比较",
    ],
    "writing_feedback": [
        r"标题",
        r"摘要",
        r"claim",
        r"写法",
        r"表达",
        r"figure",
        r"table",
    ],
}


def now_iso() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()


def normalize_ws(value: str) -> str:
    return re.sub(r"\s+", " ", value or "").strip()


def slugify(value: str, max_len: int = 80) -> str:
    value = value.lower()
    value = re.sub(r"[^a-z0-9\u4e00-\u9fff]+", "-", value).strip("-")
    return value[:max_len].strip("-") or "material"


def sentenceish_chunks(text: str) -> list[str]:
    if not text:
        return []
    text = text.replace("\r", "\n")
    parts = re.split(r"[\n。！？!?]+", text)
    return [normalize_ws(part) for part in parts if 8 <= len(normalize_ws(part)) <= 220]


def pick_hits(text: str, patterns: list[str], limit: int = 5) -> list[str]:
    chunks = sentenceish_chunks(text)
    regex = re.compile("|".join(patterns), flags=re.IGNORECASE)
    hits = []
    for chunk in chunks:
        if regex.search(chunk):
            hits.append(chunk)
        if len(hits) >= limit:
            break
    return hits


def infer_material_role(record: dict[str, Any]) -> str:
    category = record.get("category", "")
    preview = (record.get("preview") or "").lower()
    if category in {"聊天截图", "聊天记录", "邮件导出"}:
        return "反馈与判断痕迹"
    if category in {"会议截图", "会议纪要"}:
        return "讨论与决策痕迹"
    if category in {"本地 PDF", "本地文档"} and any(token in preview for token in ("abstract", "introduction", "method", "实验", "结论")):
        return "论文或正式文档"
    if any(token in preview for token in ("checklist", "sop", "模板", "清单")):
        return "模板与流程约束"
    return "待人工判定材料"


def confidence_hint(record: dict[str, Any]) -> str:
    risk = record.get("context_risk")
    kind = record.get("kind")
    if kind == "screenshot":
        return "低置信直接证据或待验证线索"
    if risk == "高":
        return "低置信直接证据"
    if risk == "中":
        return "中置信直接证据"
    return "可作为用户资料型直接证据"


def signal_counts(record: dict[str, Any]) -> Counter:
    preview = record.get("preview") or ""
    counter = Counter()
    for signal, patterns in SIGNAL_PATTERNS.items():
        counter[signal] = len(pick_hits(preview, patterns, limit=20))
    return counter


def render_card(record: dict[str, Any]) -> str:
    preview = record.get("preview") or ""
    signals = {
        "问题选择": pick_hits(preview, SIGNAL_PATTERNS["problem_selection"]),
        "方法质疑或 pushback": pick_hits(preview, SIGNAL_PATTERNS["method_pushback"]),
        "评价标准": pick_hits(preview, SIGNAL_PATTERNS["evaluation_standard"]),
        "写作反馈": pick_hits(preview, SIGNAL_PATTERNS["writing_feedback"]),
    }
    lines = [
        f"# 材料信号卡：{record['name']}",
        "",
        "## 元数据",
        "",
        f"- 路径：`{record['path']}`",
        f"- 类型：{record['category']}",
        f"- 载体：{record['kind']}",
        f"- 上下文风险：{record['context_risk']}",
        f"- 材料角色：{infer_material_role(record)}",
        f"- 证据建议：{confidence_hint(record)}",
        "",
        "## 预览",
        "",
    ]
    if preview:
        lines.extend([preview, ""])
    else:
        lines.extend(["- 暂无可自动抽取文本，建议人工查看原始材料。", ""])

    lines.extend(["## 蒸馏信号", ""])
    for title, hits in signals.items():
        lines.extend([f"### {title}", ""])
        if hits:
            lines.extend(f"- {hit}" for hit in hits)
        else:
            lines.append("- 当前未自动命中明显信号，建议人工补充。")
        lines.append("")

    lines.extend(
        [
            "## Agent 待补充笔记",
            "",
            "- 这份材料对应什么任务或场景：",
            "- 它体现了什么稳定判断动作：",
            "- 它暴露了什么评价标准：",
            "- 它反对了什么常见做法：",
            "- 是否需要用户补一句背景：",
            "- 最终证据等级：直接证据 / 强推断 / 启发性外推",
            "",
        ]
    )
    return "\n".join(lines)


def render_workbench(records: list[dict[str, Any]], generated_at: str) -> str:
    by_category: dict[str, list[dict[str, Any]]] = defaultdict(list)
    totals = Counter()
    for record in records:
        by_category[record["category"]].append(record)
        totals.update(signal_counts(record))

    lines = [
        "# 本地材料蒸馏工作台",
        "",
        f"- 生成时间：{generated_at}",
        f"- 材料数：{len(records)}",
        "",
        "## 跨材料信号线索",
        "",
    ]
    for key, label in (
        ("problem_selection", "问题选择"),
        ("method_pushback", "方法质疑 / pushback"),
        ("evaluation_standard", "评价标准"),
        ("writing_feedback", "写作反馈"),
    ):
        lines.append(f"- {label}：{totals[key]} 条命中")

    lines.extend(["", "## 按材料类型观察", ""])
    for category, items in sorted(by_category.items()):
        lines.extend([f"### {category}", ""])
        lines.append(f"- 材料数：{len(items)}")
        risks = Counter(item["context_risk"] for item in items)
        lines.append("- 上下文风险分布：" + ", ".join(f"{k}={v}" for k, v in sorted(risks.items())))
        for item in items[:8]:
            lines.append(f"- {item['name']}：{infer_material_role(item)}")
        lines.append("")

    lines.extend(
        [
            "## Agent 综合检查清单",
            "",
            "- 先把截图、会议纪要、聊天记录里的判断动作提炼出来，再决定是否能提升为稳定方法论。",
            "- 截图和高风险材料默认更保守，优先要求最少背景补充。",
            "- 如果本地材料和公开论文信号冲突，先保留张力，不要强行统一。",
            "- 只有反复出现的反馈，才提升为方向共性或导师稳定标准。",
            "",
        ]
    )
    return "\n".join(lines)


def render_report(records: list[dict[str, Any]], generated_at: str) -> str:
    lines = [
        "# 本地材料抽取报告",
        "",
        f"- 生成时间：{generated_at}",
        f"- 材料数：{len(records)}",
        "",
        "| File | Category | Context Risk | Role |",
        "|---|---|---|---|",
    ]
    for record in records:
        lines.append(
            "| {name} | {category} | {risk} | {role} |".format(
                name=record["name"].replace("|", "\\|"),
                category=record["category"],
                risk=record["context_risk"],
                role=infer_material_role(record).replace("|", "\\|"),
            )
        )
    lines.append("")
    return "\n".join(lines)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--index-json", type=Path, required=True, help="由 index_local_materials.py 生成的 local-material-index.json")
    parser.add_argument("--output-dir", type=Path, required=True, help="输出目录，会写入材料信号卡和工作台")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    payload = json.loads(args.index_json.read_text(encoding="utf-8"))
    records = payload.get("records", [])
    output_dir = args.output_dir.resolve()
    cards_dir = output_dir / "material-signal-cards"
    cards_dir.mkdir(parents=True, exist_ok=True)

    for idx, record in enumerate(records, start=1):
        basename = f"{idx:03d}-{slugify(record.get('name', 'material'))}.md"
        (cards_dir / basename).write_text(render_card(record), encoding="utf-8")

    generated_at = now_iso()
    (output_dir / "material-workbench.md").write_text(render_workbench(records, generated_at), encoding="utf-8")
    (output_dir / "material-extraction-report.md").write_text(render_report(records, generated_at), encoding="utf-8")
    print(f"已生成 {len(records)} 份材料信号卡到 {output_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

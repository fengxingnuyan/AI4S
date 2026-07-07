#!/usr/bin/env python3
"""Synthesize public-paper and local-material evidence into one workbench.

Use this after extract_fulltext.py and/or index_local_materials.py. The script
creates a combined evidence snapshot so public paper signals and offline/local
signals can be reasoned about together instead of living in separate tracks.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any


LOCAL_SIGNAL_PATTERNS = {
    "problem_selection": [r"值得做", r"问题", r"意义", r"motivation", r"novel", r"important"],
    "method_pushback": [r"不行", r"太弱", r"空泛", r"baseline", r"ablation", r"why", r"怎么证明", r"convinc"],
    "evaluation_standard": [r"实验", r"验证", r"evidence", r"metric", r"benchmark", r"error analysis", r"robust", r"比较"],
    "writing_feedback": [r"标题", r"摘要", r"claim", r"写法", r"表达", r"figure", r"table"],
}


def now_iso() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()


def normalize_ws(value: str) -> str:
    return re.sub(r"\s+", " ", value or "").strip()


def pick_hits(text: str, patterns: list[str], limit: int = 10) -> list[str]:
    text = normalize_ws(text)
    if not text:
        return []
    parts = re.split(r"[。！？!?]+|\n+", text)
    hits = []
    regex = re.compile("|".join(patterns), flags=re.IGNORECASE)
    for part in parts:
        part = normalize_ws(part)
        if 6 <= len(part) <= 240 and regex.search(part):
            hits.append(part)
        if len(hits) >= limit:
            break
    return hits


def load_json(path: Path | None) -> dict[str, Any]:
    if not path:
        return {}
    for encoding in ("utf-8", "utf-8-sig", "gb18030", "latin-1"):
        try:
            return json.loads(path.read_text(encoding=encoding))
        except UnicodeDecodeError:
            continue
        except json.JSONDecodeError:
            if encoding == "latin-1":
                raise
            continue
    return {}


def summarize_fulltext(payload: dict[str, Any]) -> dict[str, Any]:
    papers = payload.get("papers", [])
    directions = Counter()
    tags = Counter()
    warnings = Counter()
    for paper in papers:
        directions[paper.get("direction") or "unknown"] += 1
        tags.update(paper.get("method_tags") or {})
        for warning in paper.get("warnings") or []:
            warnings[warning] += 1
    return {
        "count": len(papers),
        "directions": directions,
        "method_tags": tags,
        "warnings": warnings,
        "papers": papers,
    }


def summarize_local(payload: dict[str, Any]) -> dict[str, Any]:
    records = payload.get("records", [])
    categories = Counter()
    risks = Counter()
    signals = Counter()
    representative_hits: dict[str, list[str]] = defaultdict(list)
    for record in records:
        categories[record.get("category") or "unknown"] += 1
        risks[record.get("context_risk") or "unknown"] += 1
        preview = record.get("preview") or ""
        for key, patterns in LOCAL_SIGNAL_PATTERNS.items():
            hits = pick_hits(preview, patterns, limit=3)
            signals[key] += len(hits)
            if hits and len(representative_hits[key]) < 8:
                representative_hits[key].extend(hits[: max(0, 8 - len(representative_hits[key]))])
    return {
        "count": len(records),
        "categories": categories,
        "risks": risks,
        "signals": signals,
        "representative_hits": representative_hits,
        "records": records,
    }


def infer_alignment(fulltext: dict[str, Any], local: dict[str, Any]) -> list[str]:
    notes = []
    paper_tags = fulltext.get("method_tags", Counter())
    local_signals = local.get("signals", Counter())
    if paper_tags.get("evaluation-and-ablation", 0) > 0 and local_signals.get("evaluation_standard", 0) > 0:
        notes.append("公开论文和本地材料都在强调评价标准，说明“证据门槛”很可能是稳定偏好。")
    if local_signals.get("method_pushback", 0) > 0:
        notes.append("本地材料里出现明显 pushback，可用于补论文里看不出的真实批评风格。")
    if local_signals.get("writing_feedback", 0) > 0:
        notes.append("本地材料补充了写作层反馈，适合和论文中的 title/abstract/claim 风格一起蒸馏。")
    if fulltext.get("count", 0) == 0 and local.get("count", 0) > 0:
        notes.append("当前主要依赖离线材料，应保持更保守的证据口径，并优先标注上下文缺口。")
    if fulltext.get("count", 0) > 0 and local.get("count", 0) == 0:
        notes.append("当前主要依赖公开论文，方法论骨架较强，但真实 mentoring pushback 仍可能偏弱。")
    if not notes:
        notes.append("当前两类来源尚未形成明显共振，建议继续补代表论文或高代表性本地材料。")
    return notes


def render_workbench(fulltext: dict[str, Any], local: dict[str, Any], generated_at: str) -> str:
    lines = [
        "# Combined Evidence Workbench",
        "",
        f"- Generated: {generated_at}",
        f"- Public paper signals: {fulltext['count']}",
        f"- Local material signals: {local['count']}",
        "",
        "## Coverage Snapshot",
        "",
        f"- Fulltext directions: {', '.join(f'{k}={v}' for k, v in fulltext['directions'].most_common()) or 'none'}",
        f"- Local categories: {', '.join(f'{k}={v}' for k, v in local['categories'].most_common()) or 'none'}",
        f"- Local context risks: {', '.join(f'{k}={v}' for k, v in local['risks'].most_common()) or 'none'}",
        "",
        "## Public Paper Seeds",
        "",
    ]
    if fulltext["method_tags"]:
        for tag, count in fulltext["method_tags"].most_common(12):
            lines.append(f"- {tag}: {count}")
    else:
        lines.append("- none")

    lines.extend(["", "## Local Material Seeds", ""])
    for key, label in (
        ("problem_selection", "问题选择"),
        ("method_pushback", "方法质疑 / pushback"),
        ("evaluation_standard", "评价标准"),
        ("writing_feedback", "写作反馈"),
    ):
        lines.append(f"- {label}: {local['signals'][key]}")

    lines.extend(["", "## Representative Local Signals", ""])
    for key, label in (
        ("problem_selection", "问题选择"),
        ("method_pushback", "方法质疑 / pushback"),
        ("evaluation_standard", "评价标准"),
        ("writing_feedback", "写作反馈"),
    ):
        lines.extend([f"### {label}", ""])
        hits = local["representative_hits"].get(key) or []
        if hits:
            lines.extend(f"- {hit}" for hit in hits[:6])
        else:
            lines.append("- none")
        lines.append("")

    lines.extend(["## Cross-Source Alignment Notes", ""])
    lines.extend(f"- {note}" for note in infer_alignment(fulltext, local))
    lines.extend(
        [
            "",
            "## Agent Synthesis Checklist",
            "",
            "- 先看公开论文能否支撑稳定方法论，再用本地材料补真实 pushback、写作反馈和判断门槛。",
            "- 如果本地材料与公开论文冲突，先记录张力，不要急着统一人格。",
            "- 截图、聊天、会议材料默认更容易缺上下文，提升为稳定规则前优先做最少背景确认。",
            "- 只有跨来源重复出现的信号，才更适合升级为核心 methodology 或稳定 evaluation taste。",
            "",
        ]
    )
    return "\n".join(lines)


def render_report(fulltext: dict[str, Any], local: dict[str, Any], generated_at: str) -> str:
    lines = [
        "# Combined Synthesis Report",
        "",
        f"- Generated: {generated_at}",
        f"- Public paper count: {fulltext['count']}",
        f"- Local material count: {local['count']}",
        "",
        "## Source Strengths",
        "",
    ]
    if fulltext["count"]:
        lines.append("- Public papers are available and can anchor methodology, direction split, and evaluation expectations.")
    else:
        lines.append("- Public paper evidence is absent or not yet extracted.")
    if local["count"]:
        lines.append("- Local materials are available and can补充真实反馈、会议判断和写作层偏好。")
    else:
        lines.append("- Local materials are absent or not yet indexed.")

    lines.extend(["", "## Current Risks", ""])
    if not fulltext["count"] and not local["count"]:
        lines.append("- No evidence sources were provided.")
    if local["risks"].get("高", 0) > 0:
        lines.append(f"- {local['risks']['高']} local materials have high context risk and need manual review.")
    if fulltext["warnings"]:
        lines.append("- Some public-paper extraction warnings exist and should be checked before high-confidence claims.")
    if not lines[-1].startswith("-"):
        lines.append("- none")
    lines.append("")
    return "\n".join(lines)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fulltext-index", type=Path, help="fulltext-index.json from extract_fulltext.py")
    parser.add_argument("--local-index", type=Path, help="local-material-index.json from index_local_materials.py")
    parser.add_argument("--output-dir", type=Path, required=True, help="Directory for combined evidence outputs")
    args = parser.parse_args()
    if not args.fulltext_index and not args.local_index:
        parser.error("provide --fulltext-index or --local-index")
    return args


def main() -> int:
    args = parse_args()
    output_dir = args.output_dir.resolve()
    output_dir.mkdir(parents=True, exist_ok=True)

    fulltext = summarize_fulltext(load_json(args.fulltext_index))
    local = summarize_local(load_json(args.local_index))
    generated_at = now_iso()

    combined_json = {
        "generated_at": generated_at,
        "public_paper_count": fulltext["count"],
        "local_material_count": local["count"],
        "public_directions": dict(fulltext["directions"]),
        "public_method_tags": dict(fulltext["method_tags"]),
        "local_categories": dict(local["categories"]),
        "local_context_risks": dict(local["risks"]),
        "local_signal_counts": dict(local["signals"]),
        "alignment_notes": infer_alignment(fulltext, local),
    }
    (output_dir / "combined-evidence-index.json").write_text(
        json.dumps(combined_json, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    (output_dir / "combined-evidence-workbench.md").write_text(
        render_workbench(fulltext, local, generated_at),
        encoding="utf-8",
    )
    (output_dir / "combined-synthesis-report.md").write_text(
        render_report(fulltext, local, generated_at),
        encoding="utf-8",
    )
    print(f"已写入合并证据工作台到 {output_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

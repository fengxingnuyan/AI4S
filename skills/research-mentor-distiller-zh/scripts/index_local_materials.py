#!/usr/bin/env python3
"""Index offline/local source materials for mentor distillation.

Use this when the user cannot browse the web, public sources are sparse, or
the distillation should rely on local screenshots, meeting notes, chat exports,
PDFs, emails, and other user-provided files. The script inventories a folder,
extracts safe previews from text-like files, classifies materials, and writes
an index plus a manual-review queue for screenshots and weak-context items.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


TEXT_EXTENSIONS = {
    ".md",
    ".txt",
    ".json",
    ".csv",
    ".tsv",
    ".yaml",
    ".yml",
    ".log",
    ".eml",
    ".mbox",
}

DOCUMENT_EXTENSIONS = {".pdf", ".doc", ".docx", ".ppt", ".pptx", ".xls", ".xlsx"}
IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".gif"}


def now_iso() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()


def normalize_ws(value: str) -> str:
    return re.sub(r"\s+", " ", value or "").strip()


def safe_read_text(path: Path, limit: int) -> str:
    for encoding in ("utf-8", "utf-8-sig", "gb18030", "latin-1"):
        try:
            text = path.read_text(encoding=encoding)
            return text[:limit]
        except Exception:
            continue
    return ""


def classify_path(path: Path) -> tuple[str, str]:
    suffix = path.suffix.lower()
    name = path.name.lower()
    if suffix in IMAGE_EXTENSIONS:
        if any(token in name for token in ("chat", "wechat", "slack", "feishu", "ding", "message")):
            return "聊天截图", "screenshot"
        if any(token in name for token in ("meeting", "group", "zoom", "teams", "minutes", "whiteboard")):
            return "会议截图", "screenshot"
        return "图片或截图", "screenshot"
    if suffix in TEXT_EXTENSIONS:
        if suffix in {".eml", ".mbox"}:
            return "邮件导出", "email"
        if any(token in name for token in ("meeting", "minutes", "纪要", "组会")):
            return "会议纪要", "text"
        if any(token in name for token in ("chat", "wechat", "slack", "feishu", "ding")):
            return "聊天记录", "text"
        return "本地文本文件", "text"
    if suffix in DOCUMENT_EXTENSIONS:
        if suffix == ".pdf":
            return "本地 PDF", "document"
        return "本地文档", "document"
    return "其他本地材料", "other"


def context_risk(category: str, kind: str, preview: str) -> str:
    low_preview = preview.lower()
    if kind == "screenshot":
        return "高"
    if category in {"聊天记录", "邮件导出"}:
        return "中"
    if category == "会议纪要" and len(preview) < 120:
        return "中"
    if any(token in low_preview for token in ("todo", "tbd", "截图", "见上", "如前所述")):
        return "中"
    return "低"


def preview_for_path(path: Path, kind: str, limit: int) -> str:
    if kind == "text":
        return normalize_ws(safe_read_text(path, limit))
    if kind == "email":
        preview = safe_read_text(path, limit * 2)
        preview = re.sub(r"(?im)^(from|to|subject|date):.*$", "", preview)
        return normalize_ws(preview)
    return ""


def build_record(path: Path, root: Path, preview_chars: int) -> dict[str, Any]:
    category, kind = classify_path(path)
    preview = preview_for_path(path, kind, preview_chars)
    risk = context_risk(category, kind, preview)
    return {
        "path": str(path.resolve()),
        "relative_path": str(path.resolve().relative_to(root.resolve())),
        "name": path.name,
        "suffix": path.suffix.lower(),
        "bytes": path.stat().st_size,
        "category": category,
        "kind": kind,
        "context_risk": risk,
        "preview": preview,
        "needs_manual_review": kind == "screenshot" or risk == "高",
    }


def render_index(records: list[dict[str, Any]], metadata: dict[str, Any]) -> str:
    lines = [
        "# 本地材料索引",
        "",
        f"- 生成时间：{metadata['generated_at']}",
        f"- 扫描目录：{metadata['input_dir']}",
        f"- 材料数：{metadata['file_count']}",
        "",
        "| Category | File | Kind | Context Risk | Preview |",
        "|---|---|---|---|---|",
    ]
    for record in records:
        preview = normalize_ws(record.get("preview") or "")[:100]
        lines.append(
            "| {category} | `{path}` | {kind} | {risk} | {preview} |".format(
                category=record["category"],
                path=record["relative_path"],
                kind=record["kind"],
                risk=record["context_risk"],
                preview=preview.replace("|", "\\|"),
            )
        )
    lines.append("")
    return "\n".join(lines)


def render_preview(records: list[dict[str, Any]]) -> str:
    lines = ["# 材料预览", ""]
    for idx, record in enumerate(records, start=1):
        lines.extend(
            [
                f"## {idx}. {record['name']}",
                "",
                f"- 类型：{record['category']}",
                f"- 路径：`{record['path']}`",
                f"- 上下文风险：{record['context_risk']}",
                "",
            ]
        )
        if record["preview"]:
            lines.extend(["### 文本预览", "", record["preview"], ""])
        else:
            lines.extend(["### 文本预览", "", "- 该文件类型暂不自动抽文本，建议人工查看。", ""])
    return "\n".join(lines)


def render_manual_queue(records: list[dict[str, Any]]) -> str:
    queue = [record for record in records if record["needs_manual_review"]]
    lines = [
        "# 人工检查队列",
        "",
        "优先人工检查截图、照片、以及上下文风险高的材料。先补最少背景，再把它们提升为证据。",
        "",
    ]
    if not queue:
        lines.extend(["当前没有必须人工补看的材料。", ""])
        return "\n".join(lines)
    for idx, record in enumerate(queue, start=1):
        lines.extend(
            [
                f"## {idx}. {record['name']}",
                "",
                f"- 类型：{record['category']}",
                f"- 路径：`{record['path']}`",
                f"- 上下文风险：{record['context_risk']}",
                "- 建议补问：",
                "  - 这份材料对应的对象是谁？",
                "  - 这段内容是在什么任务或会议里出现的？",
                "  - 这是一次性反馈，还是反复出现的标准？",
                "",
            ]
        )
    return "\n".join(lines)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir", type=Path, required=True, help="用户上传材料所在目录")
    parser.add_argument("--output-dir", type=Path, required=True, help="索引和预览输出目录")
    parser.add_argument("--preview-chars", type=int, default=1200, help="单个文本文件最多抽取多少字符用于预览")
    parser.add_argument("--include-hidden", action="store_true", help="包含隐藏文件")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    input_dir = args.input_dir.resolve()
    output_dir = args.output_dir.resolve()
    output_dir.mkdir(parents=True, exist_ok=True)

    paths = []
    for path in sorted(input_dir.rglob("*")):
        if not path.is_file():
            continue
        if not args.include_hidden and any(part.startswith(".") for part in path.relative_to(input_dir).parts):
            continue
        paths.append(path)

    records = [build_record(path, input_dir, args.preview_chars) for path in paths]
    counts = Counter(record["category"] for record in records)
    metadata = {
        "generated_at": now_iso(),
        "input_dir": str(input_dir),
        "file_count": len(records),
        "category_counts": dict(counts),
    }

    (output_dir / "local-material-index.json").write_text(
        json.dumps({"metadata": metadata, "records": records}, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    (output_dir / "local-material-index.md").write_text(render_index(records, metadata), encoding="utf-8")
    (output_dir / "material-preview.md").write_text(render_preview(records), encoding="utf-8")
    (output_dir / "manual-review-queue.md").write_text(render_manual_queue(records), encoding="utf-8")
    print(f"已索引 {len(records)} 份本地材料到 {output_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

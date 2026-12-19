#!/usr/bin/env python3
"""
Second Brain Knowledge Index Updater (零外部依賴)
掃描 01_Knowledge/ 下的所有知識卡片（Markdown + YAML frontmatter），
自動重建 01_Knowledge/INDEX.md 供代理與人類快速檢索與去重。
"""

from __future__ import annotations

import sys
from collections import Counter
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parent.parent
KNOWLEDGE_DIR = ROOT / "01_Knowledge"
INDEX_PATH = KNOWLEDGE_DIR / "INDEX.md"


def parse_frontmatter(text: str) -> dict[str, str]:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}
    meta: dict[str, str] = {}
    for line in lines[1:]:
        if line.strip() == "---":
            break
        if ":" not in line:
            continue
        k, v = line.split(":", 1)
        val = v.strip().strip('"').strip("'")
        meta[k.strip()] = val
    return meta


def escape_cell(val: str) -> str:
    return (val or "-").replace("|", "\\|").replace("\n", " ").strip()


def main() -> int:
    entries: list[dict] = []
    for md in sorted(KNOWLEDGE_DIR.rglob("*.md")):
        if md.name.upper() == "INDEX.MD":
            continue
        text = md.read_text(encoding="utf-8", errors="replace")
        meta = parse_frontmatter(text)
        rel = md.relative_to(KNOWLEDGE_DIR).as_posix()
        entries.append(
            {
                "date": meta.get("date", "0000-00-00"),
                "domain": meta.get("domain", md.parent.name),
                "title": meta.get("title", md.stem),
                "credibility": meta.get("credibility", "-"),
                "practicality": meta.get("practicality", "-"),
                "source_type": meta.get("source_type", "-"),
                "source_url": meta.get("source_url", ""),
                "distilled": meta.get("distilled_to_skill", "none"),
                "rel_path": rel,
            }
        )

    entries.sort(key=lambda x: (x["date"], x["rel_path"]), reverse=True)
    domain_counts = Counter(e["domain"] for e in entries)
    cred_counts = Counter(e["credibility"] for e in entries)

    lines = [
        "# 第二大腦知識庫索引 (Knowledge Index)",
        "",
        "> 此檔案由 `python scripts/update_index.py` 自動維護，記錄所有已查核並歸檔的知識卡片，供快速檢索與避免重複收錄。",
        "",
        "## 統計總覽",
        f"- 總條目數：{len(entries)}",
    ]
    if domain_counts:
        dom_str = "｜".join(f"{k}: {v}" for k, v in sorted(domain_counts.items()))
        lines.append(f"- 領域分布：{dom_str}")
    if cred_counts:
        cred_str = "｜".join(f"{k}: {v}" for k, v in sorted(cred_counts.items()))
        lines.append(f"- 可信度分布：{cred_str}")

    lines.extend(
        [
            "",
            "## 條目清單",
            "",
            "| 日期 | 領域 | 標題 | 可信度 | 實用度 | 來源類型 | 技能化 | 檔案 |",
            "| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :--- |",
        ]
    )

    for e in entries:
        skill_badge = e["distilled"] if e["distilled"] and e["distilled"] != "none" else "-"
        file_link = f"[{Path(e['rel_path']).name}](./{e['rel_path']})"
        lines.append(
            "| "
            + " | ".join(
                [
                    escape_cell(e["date"]),
                    escape_cell(e["domain"]),
                    escape_cell(e["title"]),
                    escape_cell(e["credibility"]),
                    escape_cell(e["practicality"]),
                    escape_cell(e["source_type"]),
                    escape_cell(skill_badge),
                    file_link,
                ]
            )
            + " |"
        )

    INDEX_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"已更新 {INDEX_PATH}（共 {len(entries)} 筆條目）。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

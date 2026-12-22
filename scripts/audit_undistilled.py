#!/usr/bin/env python3
r"""
Second Brain Knowledge-to-Skill Auditor (零外部依賴)
掃描 01_Knowledge/ 中所有可信度 S/A/B 且實用度 High/Medium、但尚未內化成技能（distilled_to_skill == none）的卡片，
供每日排程與第二大腦代理主動整理並內化為標準跨代理技能（sb-*）。
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parent.parent
KNOWLEDGE_DIR = ROOT / "01_Knowledge"
ELIGIBLE_CREDS = {"S", "A", "B"}
ELIGIBLE_PRACS = {"High", "Medium"}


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
        meta[k.strip()] = v.strip().strip('"').strip("'")
    return meta


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit undistilled eligible knowledge cards")
    parser.add_argument("--format", choices=["json", "text"], default="json")
    args = parser.parse_args()

    pending: list[dict] = []
    skipped_low_trust: list[dict] = []
    distilled_count = 0

    for md in sorted(KNOWLEDGE_DIR.rglob("*.md")):
        if md.name.upper() == "INDEX.MD":
            continue
        meta = parse_frontmatter(md.read_text(encoding="utf-8", errors="replace"))
        cred = meta.get("credibility", "").upper()
        prac = meta.get("practicality", "").capitalize()
        skill = meta.get("distilled_to_skill", "none").strip()
        rel = md.relative_to(ROOT).as_posix()

        if skill and skill.lower() != "none":
            distilled_count += 1
            continue

        entry = {
            "date": meta.get("date", ""),
            "domain": meta.get("domain", md.parent.name),
            "title": meta.get("title", md.stem),
            "credibility": cred,
            "practicality": prac,
            "path": rel,
        }
        if cred in ELIGIBLE_CREDS and prac in ELIGIBLE_PRACS:
            pending.append(entry)
        else:
            skipped_low_trust.append(entry)

    payload = {
        "distilled_count": distilled_count,
        "pending_distill_count": len(pending),
        "excluded_low_trust_or_low_value_count": len(skipped_low_trust),
        "pending_items": pending,
    }

    if args.format == "json":
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(
            f"已技能化：{distilled_count} 篇｜待主動內化（S/A/B + High/Medium）：{len(pending)} 篇｜安全排除（C/D 或 Low）：{len(skipped_low_trust)} 篇"
        )
        for p in pending:
            print(f"- [{p['credibility']}/{p['practicality']}] {p['title']} ({p['path']})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
r"""
Second Brain Cross-Agent Skill Sync (零外部依賴)
功能：
  1. 掃描 P:\第二大腦\.agents\skills\ 下的所有標準 Agent Skills（SKILL.md）
  2. 同步鏡像至本機 Antigravity 全域技能目錄（~/.gemini/config/skills/）
     以及選用的其他代理技能目錄（--extra-target）
  3. 自動更新 P:\第二大腦\SKILLS_REGISTRY.md，確保所有其他代理皆可無縫發現與讀取
"""

from __future__ import annotations

import argparse
import datetime as dt
import shutil
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parent.parent
WORKSPACE_SKILLS_DIR = ROOT / ".agents" / "skills"
GLOBAL_GEMINI_SKILLS_DIR = Path.home() / ".gemini" / "config" / "skills"
REGISTRY_PATH = ROOT / "SKILLS_REGISTRY.md"
MARKER_FILE = ".second-brain-managed"


def parse_skill_meta(skill_md: Path) -> dict[str, str]:
    text = skill_md.read_text(encoding="utf-8", errors="replace")
    lines = text.splitlines()
    meta = {"name": skill_md.parent.name, "description": ""}
    if not lines or lines[0].strip() != "---":
        return meta

    in_desc_block = False
    desc_lines: list[str] = []
    for line in lines[1:]:
        if line.strip() == "---":
            break
        if in_desc_block:
            if line.startswith(" ") or line.startswith("\t"):
                desc_lines.append(line.strip())
                continue
            else:
                in_desc_block = False
        if ":" in line:
            k, v = line.split(":", 1)
            key = k.strip()
            val = v.strip()
            if key == "name" and val:
                meta["name"] = val.strip('"').strip("'")
            elif key == "description":
                if val in (">-", ">", "|-", "|", ""):
                    in_desc_block = True
                else:
                    desc_lines.append(val.strip('"').strip("'"))
    if desc_lines:
        meta["description"] = " ".join(desc_lines).strip()
    return meta


def sync_to_target(skill_dirs: list[Path], target_root: Path) -> tuple[list[str], list[str]]:
    target_root.mkdir(parents=True, exist_ok=True)
    active_names = {d.name for d in skill_dirs}
    synced: list[str] = []
    removed: list[str] = []

    # 清除已從第二大腦移除、但先前由此腳本同步過去的技能（絕不誤刪其他來源的技能）
    for existing in target_root.iterdir():
        if existing.is_dir() and (existing / MARKER_FILE).exists() and existing.name not in active_names:
            shutil.rmtree(existing)
            removed.append(existing.name)

    for src in skill_dirs:
        dst = target_root / src.name
        if dst.exists():
            shutil.rmtree(dst)
        shutil.copytree(src, dst)
        (dst / MARKER_FILE).write_text(
            f"Synced from {src}\nUpdated at {dt.datetime.now().isoformat(timespec='seconds')}\n",
            encoding="utf-8",
        )
        synced.append(src.name)

    return synced, removed


def write_registry(skills_info: list[dict], target_dirs: list[Path]) -> None:
    now = dt.datetime.now(dt.timezone(dt.timedelta(hours=8))).strftime("%Y-%m-%d %H:%M %Z")
    lines = [
        "# 第二大腦跨代理技能總表 (Skills Registry)",
        "",
        f"> 最後同步時間：{now}（由 `python scripts/sync_skills.py` 自動產生）",
        "> 所有技能皆採用開放 **Agent Skills (`SKILL.md`)** 標準，供 Antigravity、Claude Code、Cursor、Codex 等各類代理直接讀取。",
        "",
        "## 同步目標路徑",
        f"- 工作區主目錄：`{WORKSPACE_SKILLS_DIR}`",
    ]
    for td in target_dirs:
        lines.append(f"- 跨專案全域同步：`{td}`")

    lines.extend(
        [
            "",
            "## 已內化與作業技能清單",
            "",
            "| 技能名稱 | 類型 | 觸發與用途說明 | 工作區路徑 |",
            "| :--- | :---: | :--- | :--- |",
        ]
    )

    for s in skills_info:
        kind = "知識內化" if s["name"].startswith("sb-") else "核心作業"
        desc = (s["description"] or "-").replace("|", "\\|")
        rel = f".agents/skills/{s['folder']}/SKILL.md"
        lines.append(f"| `{s['name']}` | {kind} | {desc} | [{rel}](./{rel}) |")

    REGISTRY_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Sync Second Brain skills to global agent directories")
    parser.add_argument(
        "--extra-target",
        action="append",
        default=[],
        help="額外同步的代理技能目錄（可重複指定，例如 C:\\Users\\...\\.claude\\skills）",
    )
    parser.add_argument("--no-global", action="store_true", help="僅更新 SKILLS_REGISTRY.md，不同步至全域目錄")
    args = parser.parse_args()

    skill_dirs: list[Path] = []
    skills_info: list[dict] = []

    if WORKSPACE_SKILLS_DIR.exists():
        for d in sorted(WORKSPACE_SKILLS_DIR.iterdir()):
            skill_md = d / "SKILL.md"
            if d.is_dir() and skill_md.exists():
                skill_dirs.append(d)
                meta = parse_skill_meta(skill_md)
                meta["folder"] = d.name
                skills_info.append(meta)

    targets: list[Path] = []
    if not args.no_global:
        targets.append(GLOBAL_GEMINI_SKILLS_DIR)
    for extra in args.extra_target:
        targets.append(Path(extra).expanduser())

    for target in targets:
        synced, removed = sync_to_target(skill_dirs, target)
        print(f"已同步 {len(synced)} 個技能至 {target}（移除過期：{len(removed)}）")

    write_registry(skills_info, targets)
    print(f"已更新跨代理技能總表：{REGISTRY_PATH}（共 {len(skills_info)} 個技能）")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

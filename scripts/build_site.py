#!/usr/bin/env python3
r"""
Second Brain Static Site Builder (零外部依賴)
掃描 P:\第二大腦 的知識庫、每日簡報、靈感庫、外部工具與已內化技能，
將 Markdown 預先轉為乾淨 HTML 並輸出至 docs/data.js 與 docs/data.json，
供 GitHub Pages 及本機直接開啟 docs/index.html 使用。
"""

from __future__ import annotations

import datetime as dt
import html
import json
import re
import subprocess
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parent.parent
DOCS_DIR = ROOT / "docs"
SITE_CFG_PATH = ROOT / "config" / "site.json"
DOMAINS_CFG_PATH = ROOT / "config" / "domains.json"


def detect_github_repo(configured: str) -> str:
    if configured:
        return configured.strip().strip("/")
    try:
        out = subprocess.check_output(
            ["git", "-C", str(ROOT), "remote", "get-url", "origin"],
            stderr=subprocess.DEVNULL,
            text=True,
            timeout=5,
        ).strip()
        m = re.search(r"github\.com[:/]([^/]+/[^/.]+?)(?:\.git)?$", out)
        if m:
            return m.group(1)
    except Exception:
        pass
    return ""


def parse_frontmatter(text: str) -> tuple[dict, str]:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}, text
    meta: dict = {}
    end_idx = 0
    in_multiline_key: str | None = None
    multiline_buf: list[str] = []

    for i in range(1, len(lines)):
        line = lines[i]
        if line.strip() == "---":
            end_idx = i
            break
        if in_multiline_key:
            if line.startswith(" ") or line.startswith("\t"):
                multiline_buf.append(line.strip())
                continue
            else:
                meta[in_multiline_key] = " ".join(multiline_buf).strip()
                in_multiline_key = None
                multiline_buf = []
        if ":" not in line:
            continue
        k, v = line.split(":", 1)
        key = k.strip()
        val = v.strip()
        if val in (">-", ">", "|-", "|"):
            in_multiline_key = key
            multiline_buf = []
        elif val.startswith("[") and val.endswith("]"):
            inner = val[1:-1].strip()
            if not inner:
                meta[key] = []
            else:
                meta[key] = [x.strip().strip('"').strip("'") for x in inner.split(",") if x.strip()]
        else:
            meta[key] = val.strip('"').strip("'")

    if in_multiline_key:
        meta[in_multiline_key] = " ".join(multiline_buf).strip()

    body = "\n".join(lines[end_idx + 1 :]).lstrip("\n") if end_idx > 0 else text
    return meta, body


def render_inline(text: str) -> str:
    # 先保護 inline code
    code_tokens: list[str] = []

    def stash_code(m: re.Match) -> str:
        idx = len(code_tokens)
        code_tokens.append(f"<code>{html.escape(m.group(1))}</code>")
        return f"\x00CODE{idx}\x00"

    text = re.sub(r"`([^`]+)`", stash_code, text)
    escaped = html.escape(text)

    # Markdown links [label](url)
    def repl_link(m: re.Match) -> str:
        label = m.group(1)
        url = m.group(2)
        if re.match(r"^(https?://|mailto:|#|\./|\.\./)", url):
            target = ' target="_blank" rel="noopener noreferrer"' if url.startswith("http") else ""
            return f'<a href="{url}"{target}>{label}</a>'
        return f"{label} ({url})"

    escaped = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", repl_link, escaped)
    # Bold & Italic
    escaped = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", escaped)
    escaped = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", escaped)

    # Restore inline code
    for idx, tok in enumerate(code_tokens):
        escaped = escaped.replace(f"\x00CODE{idx}\x00", tok)
    return escaped


def is_table_sep(line: str) -> bool:
    s = line.strip()
    if "|" not in s:
        return False
    parts = [p.strip() for p in s.strip("|").split("|")]
    return bool(parts) and all(re.match(r"^:?-{2,}:?$", p) for p in parts)


def split_table_row(line: str) -> list[str]:
    s = line.strip().strip("|")
    return [c.strip() for c in re.split(r"(?<!\\)\|", s)]


def md_to_html(md: str) -> str:
    lines = md.splitlines()
    out: list[str] = []
    i = 0
    n = len(lines)

    while i < n:
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        # Fenced code block
        if stripped.startswith("```"):
            lang = html.escape(stripped[3:].strip())
            code_lines: list[str] = []
            i += 1
            while i < n and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            i += 1  # skip closing fence
            code_body = html.escape("\n".join(code_lines))
            cls = f' class="lang-{lang}"' if lang else ""
            out.append(f"<pre><code{cls}>{code_body}</code></pre>")
            continue

        # Horizontal rule
        if re.match(r"^([-*_])\1{2,}$", stripped):
            out.append("<hr>")
            i += 1
            continue

        # Headings
        hm = re.match(r"^(#{1,4})\s+(.*)$", stripped)
        if hm:
            lvl = len(hm.group(1))
            out.append(f"<h{lvl}>{render_inline(hm.group(2).strip())}</h{lvl}>")
            i += 1
            continue

        # Blockquote
        if stripped.startswith(">"):
            bq_lines: list[str] = []
            while i < n and lines[i].strip().startswith(">"):
                bq_lines.append(re.sub(r"^>\s?", "", lines[i].strip()))
                i += 1
            inner = "<br>".join(render_inline(x) for x in bq_lines if x != "")
            out.append(f"<blockquote>{inner}</blockquote>")
            continue

        # Table
        if "|" in line and i + 1 < n and is_table_sep(lines[i + 1]):
            headers = split_table_row(line)
            i += 2
            rows: list[list[str]] = []
            while i < n and "|" in lines[i] and lines[i].strip():
                rows.append(split_table_row(lines[i]))
                i += 1
            thead = "".join(f"<th>{render_inline(h)}</th>" for h in headers)
            tbody_rows = []
            for r in rows:
                cells = "".join(f"<td>{render_inline(c)}</td>" for c in r)
                tbody_rows.append(f"<tr>{cells}</tr>")
            out.append(
                f'<div class="table-wrap"><table><thead><tr>{thead}</tr></thead><tbody>{"".join(tbody_rows)}</tbody></table></div>'
            )
            continue

        # Unordered / task list
        if re.match(r"^[-*+]\s+", stripped):
            items_html: list[str] = []
            while i < n and re.match(r"^\s*[-*+]\s+", lines[i]):
                item_txt = re.sub(r"^\s*[-*+]\s+", "", lines[i])
                cb_m = re.match(r"^\[([ xX])\]\s+(.*)$", item_txt)
                if cb_m:
                    checked = "checked" if cb_m.group(1).lower() == "x" else ""
                    items_html.append(
                        f'<li class="task-item"><input type="checkbox" disabled {checked}> <span>{render_inline(cb_m.group(2))}</span></li>'
                    )
                else:
                    items_html.append(f"<li>{render_inline(item_txt)}</li>")
                i += 1
            out.append(f"<ul>{''.join(items_html)}</ul>")
            continue

        # Ordered list
        if re.match(r"^\d+\.\s+", stripped):
            items_html = []
            while i < n and re.match(r"^\s*\d+\.\s+", lines[i]):
                item_txt = re.sub(r"^\s*\d+\.\s+", "", lines[i])
                items_html.append(f"<li>{render_inline(item_txt)}</li>")
                i += 1
            out.append(f"<ol>{''.join(items_html)}</ol>")
            continue

        # Paragraph
        para_lines: list[str] = []
        while i < n:
            cur = lines[i].strip()
            if (
                not cur
                or cur.startswith("#")
                or cur.startswith(">")
                or cur.startswith("```")
                or re.match(r"^([-*_])\1{2,}$", cur)
                or re.match(r"^[-*+]\s+", cur)
                or re.match(r"^\d+\.\s+", cur)
                or ("|" in lines[i] and i + 1 < n and is_table_sep(lines[i + 1]))
            ):
                break
            para_lines.append(cur)
            i += 1
        out.append(f"<p>{render_inline(' '.join(para_lines))}</p>")

    return "\n".join(out)


def extract_summary(body: str, max_len: int = 130) -> str:
    # 優先取「極簡結論」或「核心概念」底下的 blockquote
    m = re.search(r"##\s*(?:極簡結論|核心概念)[^\n]*\n+\s*>\s*([^\n]+)", body)
    if m:
        return m.group(1).strip()
    # 其次取第一個 blockquote
    m = re.search(r"^>\s*([^\n]+)", body, re.MULTILINE)
    if m:
        txt = m.group(1).strip()
        if len(txt) > max_len:
            return txt[: max_len - 1] + "…"
        return txt
    # 最後取第一段純文字
    for line in body.splitlines():
        s = line.strip()
        if not s or s.startswith("#") or s.startswith("|") or s.startswith("---") or s.startswith("```"):
            continue
        s = re.sub(r"^[-*+]\s+", "", s)
        s = re.sub(r"\*\*([^*]+)\*\*", r"\1", s)
        s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)
        if len(s) > max_len:
            return s[: max_len - 1] + "…"
        return s
    return ""


def strip_first_h1(body: str) -> str:
    return re.sub(r"^\s*#\s+[^\n]+\n*", "", body, count=1)


def collect_knowledge(domain_labels: dict[str, str]) -> list[dict]:
    items: list[dict] = []
    base = ROOT / "01_Knowledge"
    if not base.exists():
        return items
    for md in sorted(base.rglob("*.md")):
        if md.name.upper() == "INDEX.MD":
            continue
        raw = md.read_text(encoding="utf-8", errors="replace")
        meta, body = parse_frontmatter(raw)
        domain_key = meta.get("domain") or md.parent.name
        title = meta.get("title") or md.stem
        rel = md.relative_to(ROOT).as_posix()
        items.append(
            {
                "id": f"k-{rel}",
                "section": "knowledge",
                "title": title,
                "date": str(meta.get("date", "")),
                "domain": domain_key,
                "domain_label": domain_labels.get(domain_key, domain_key),
                "credibility": str(meta.get("credibility", "")),
                "practicality": str(meta.get("practicality", "")),
                "source_type": str(meta.get("source_type", "")),
                "source_url": str(meta.get("source_url", "")),
                "source_name": str(meta.get("source_name", "")),
                "distilled_to_skill": str(meta.get("distilled_to_skill", "none")),
                "tags": meta.get("tags", []) if isinstance(meta.get("tags"), list) else [],
                "summary": extract_summary(body),
                "path": rel,
                "html": md_to_html(strip_first_h1(body)),
            }
        )
    items.sort(key=lambda x: (x["date"], x["id"]), reverse=True)
    return items


def collect_digests() -> list[dict]:
    items: list[dict] = []
    base = ROOT / "02_Digests"
    if not base.exists():
        return items
    for md in sorted(base.glob("*.md"), reverse=True):
        raw = md.read_text(encoding="utf-8", errors="replace")
        meta, body = parse_frontmatter(raw)
        h1 = re.search(r"^#\s+(.+)$", body, re.MULTILINE)
        title = meta.get("title") or (h1.group(1).strip() if h1 else md.stem)
        date_val = str(meta.get("date") or md.stem)
        rel = md.relative_to(ROOT).as_posix()
        items.append(
            {
                "id": f"d-{md.stem}",
                "section": "digests",
                "title": title,
                "date": date_val,
                "summary": extract_summary(body),
                "path": rel,
                "html": md_to_html(strip_first_h1(body)),
            }
        )
    items.sort(key=lambda x: x["date"], reverse=True)
    return items


def collect_ideas() -> list[dict]:
    items: list[dict] = []
    base = ROOT / "04_Ideas"
    if not base.exists():
        return items
    for md in sorted(base.glob("*.md")):
        if md.name.upper() == "INDEX.MD":
            continue
        raw = md.read_text(encoding="utf-8", errors="replace")
        meta, body = parse_frontmatter(raw)
        rel = md.relative_to(ROOT).as_posix()
        items.append(
            {
                "id": f"idea-{meta.get('id', md.stem)}",
                "code": str(meta.get("id", "")),
                "section": "ideas",
                "title": meta.get("title") or md.stem,
                "date": str(meta.get("date", "")),
                "category": str(meta.get("category", "未分類")),
                "status": str(meta.get("status", "萌芽")),
                "tags": meta.get("tags", []) if isinstance(meta.get("tags"), list) else [],
                "summary": extract_summary(body),
                "path": rel,
                "html": md_to_html(strip_first_h1(body)),
            }
        )
    items.sort(key=lambda x: (x["date"], x["id"]), reverse=True)
    return items


def collect_external_designs() -> list[dict]:
    items: list[dict] = []
    base = ROOT / "05_External_Designs"
    if not base.exists():
        return items
    for md in sorted(base.glob("*.md")):
        if md.name.upper() == "INDEX.MD":
            continue
        raw = md.read_text(encoding="utf-8", errors="replace")
        meta, body = parse_frontmatter(raw)
        rel = md.relative_to(ROOT).as_posix()
        items.append(
            {
                "id": f"ext-{meta.get('id', md.stem)}",
                "code": str(meta.get("id", "")),
                "section": "external",
                "title": meta.get("title") or md.stem,
                "date": str(meta.get("date", "")),
                "source_type": str(meta.get("source_type", "")),
                "tags": meta.get("tags", []) if isinstance(meta.get("tags"), list) else [],
                "summary": extract_summary(body),
                "path": rel,
                "html": md_to_html(strip_first_h1(body)),
            }
        )
    items.sort(key=lambda x: (x["date"], x["id"]), reverse=True)
    return items


def collect_skills() -> list[dict]:
    items: list[dict] = []
    base = ROOT / ".agents" / "skills"
    if not base.exists():
        return items
    for d in sorted(base.iterdir()):
        skill_md = d / "SKILL.md"
        if not (d.is_dir() and skill_md.exists()):
            continue
        raw = skill_md.read_text(encoding="utf-8", errors="replace")
        meta, body = parse_frontmatter(raw)
        name = str(meta.get("name") or d.name)
        desc = str(meta.get("description") or "")
        rel = skill_md.relative_to(ROOT).as_posix()
        items.append(
            {
                "id": f"skill-{name}",
                "section": "skills",
                "name": name,
                "title": name,
                "kind": "知識內化" if name.startswith("sb-") else "核心作業",
                "summary": desc,
                "path": rel,
                "html": md_to_html(strip_first_h1(body)),
            }
        )
    return items


def main() -> int:
    site_cfg = {}
    if SITE_CFG_PATH.exists():
        site_cfg = json.loads(SITE_CFG_PATH.read_text(encoding="utf-8"))

    domains_cfg = {"domains": []}
    if DOMAINS_CFG_PATH.exists():
        domains_cfg = json.loads(DOMAINS_CFG_PATH.read_text(encoding="utf-8"))

    domain_labels = {"Uncategorized": "跨領域／其他"}
    domain_list = []
    for d in domains_cfg.get("domains", []):
        folder_key = Path(d["folder"]).name
        domain_labels[folder_key] = d["name"]
        domain_list.append({"key": folder_key, "id": d["id"], "name": d["name"]})

    github_repo = detect_github_repo(site_cfg.get("github_repo", ""))
    tz = dt.timezone(dt.timedelta(hours=8))
    built_at = dt.datetime.now(tz).strftime("%Y-%m-%d %H:%M")

    knowledge = collect_knowledge(domain_labels)
    digests = collect_digests()
    ideas = collect_ideas()
    external = collect_external_designs()
    skills = collect_skills()

    payload = {
        "meta": {
            "title": site_cfg.get("site_title", "第二大腦"),
            "subtitle": site_cfg.get("site_subtitle", "個人知識庫・事實查核簡報・靈感與技能系統"),
            "built_at": built_at,
            "github_repo": github_repo,
            "inbox_label": site_cfg.get("inbox_label", "inbox"),
        },
        "domains": domain_list,
        "stats": {
            "digests": len(digests),
            "knowledge": len(knowledge),
            "ideas": len(ideas),
            "external": len(external),
            "skills": len(skills),
        },
        "digests": digests,
        "knowledge": knowledge,
        "ideas": ideas,
        "external": external,
        "skills": skills,
    }

    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    nojekyll = DOCS_DIR / ".nojekyll"
    if not nojekyll.exists():
        nojekyll.write_text("", encoding="utf-8")

    json_str = json.dumps(payload, ensure_ascii=False, indent=2)
    (DOCS_DIR / "data.json").write_text(json_str, encoding="utf-8")
    (DOCS_DIR / "data.js").write_text(f"window.SECOND_BRAIN_DATA = {json_str};\n", encoding="utf-8")

    print(
        f"已建置靜態網站資料：{DOCS_DIR} "
        f"(簡報 {len(digests)}｜知識 {len(knowledge)}｜靈感 {len(ideas)}｜外部工具 {len(external)}｜技能 {len(skills)})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

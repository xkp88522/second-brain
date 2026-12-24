#!/usr/bin/env python3
r"""
Ingest Applicable GitHub Daily Top 10 Repos into 01_Knowledge/ (零外部依賴)
讀取 github-daily-top10 的最新榜單，排除已收錄於 01_Knowledge/ 的專案後，
呼叫 Gemini API 篩選具備高度實用性與可應用性的專案，查核並寫入 01_Knowledge/<Domain>/。
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parent.parent
KNOWLEDGE_DIR = ROOT / "01_Knowledge"
SITE_CFG_PATH = ROOT / "config" / "site.json"

DEFAULT_BASE_URL = "https://xkp88522.github.io/github-daily-top10"
VALID_DOMAINS = {"AI_Tech", "Finance", "Psychology", "Business", "Productivity"}
VALID_CREDS = {"S", "A", "B", "C", "D"}
VALID_PRACS = {"High", "Medium", "Low"}


def load_base_url() -> str:
    if SITE_CFG_PATH.exists():
        try:
            cfg = json.loads(SITE_CFG_PATH.read_text(encoding="utf-8"))
            url = (cfg.get("github_top10_base_url") or "").strip().rstrip("/")
            if url:
                return url
        except Exception:
            pass
    return DEFAULT_BASE_URL


def fetch_json(url: str, timeout: int = 12) -> dict | None:
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "SecondBrainTop10Ingest/1.0", "Accept": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except Exception as e:
        print(f"[警告] 讀取 {url} 失敗：{e}", file=sys.stderr)
        return None


def collect_existing_urls() -> set[str]:
    urls: set[str] = set()
    if not KNOWLEDGE_DIR.exists():
        return urls
    for md in KNOWLEDGE_DIR.rglob("*.md"):
        if md.name.upper() == "INDEX.MD":
            continue
        txt = md.read_text(encoding="utf-8", errors="replace")
        m = re.search(r'^source_url:\s*["\']?([^"\'\r\n]+)["\']?', txt, re.MULTILINE)
        if m:
            urls.add(m.group(1).strip().rstrip("/").lower())
    return urls


def sanitize_slug(raw: str, fallback: str = "github-project") -> str:
    s = re.sub(r"[^a-zA-Z0-9-]+", "-", (raw or "").strip().lower()).strip("-")
    s = re.sub(r"-{2,}", "-", s)
    return (s[:48].strip("-")) or fallback


def call_gemini(prompt: str, api_key: str, model: str) -> str:
    models = list(dict.fromkeys([model, "gemini-3.5-flash-lite", "gemini-3.6-flash", "gemini-3.8-flash"]))
    attempts = []
    for m in models:
        attempts.append((m, True))
        attempts.append((m, False))

    last_err: Exception | None = None
    for m, use_search in attempts:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent"
        payload: dict = {
            "contents": [{"role": "user", "parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": 0.2, "maxOutputTokens": 4096},
        }
        if use_search:
            payload["tools"] = [{"google_search": {}}]
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json", "x-goog-api-key": api_key},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=45) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            parts = data["candidates"][0]["content"]["parts"]
            return "\n".join(p.get("text", "") for p in parts if "text" in p).strip()
        except urllib.error.HTTPError as e:
            last_err = e
            if e.code in (400, 403, 404, 429):
                continue
            raise
        except Exception as e:
            last_err = e
            continue
    raise RuntimeError(f"Gemini API 呼叫失敗：{last_err}")


def extract_json_array(raw: str) -> list[dict]:
    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw.strip(), flags=re.IGNORECASE | re.MULTILINE)
    m = re.search(r"\[.*\]", cleaned, re.DOTALL)
    if not m:
        return []
    data = json.loads(m.group(0))
    return data if isinstance(data, list) else []


def write_knowledge_card(item: dict, date_str: str) -> Path | None:
    url = str(item.get("url") or "").strip()
    if not url:
        return None
    domain = item.get("domain") if item.get("domain") in VALID_DOMAINS else "AI_Tech"
    cred = str(item.get("credibility") or "B").upper()
    if cred not in VALID_CREDS:
        cred = "B"
    prac = str(item.get("practicality") or "Medium").title()
    if prac not in VALID_PRACS:
        prac = "Medium"

    slug = sanitize_slug(item.get("slug") or item.get("repo_name", "").replace("/", "-"))
    target_dir = KNOWLEDGE_DIR / domain
    target_dir.mkdir(parents=True, exist_ok=True)
    target = target_dir / f"{date_str}_github-{slug}.md"
    if target.exists():
        return None

    title = str(item.get("title") or item.get("repo_name") or slug).replace('"', "'")
    repo_name = str(item.get("repo_name") or "GitHub").replace('"', "'")
    tags = [str(t).strip() for t in (item.get("tags") or []) if str(t).strip()][:5]
    tags_yaml = ", ".join(tags)
    summary = str(item.get("summary") or "").strip()
    points = [str(p).strip() for p in (item.get("points") or []) if str(p).strip()][:3]
    basis = str(item.get("verification_basis") or "GitHub Trending 官方榜單與開源倉庫資訊。").strip()
    limitations = str(item.get("limitations") or "需依實際專案授權與硬體/API 環境評估導入成本。").strip()
    prac_note = str(item.get("practicality_note") or "可直接評估導入個人或團隊工作流。").strip()

    points_md = "\n".join(f"- **重點 {idx}** ：{pt}" for idx, pt in enumerate(points, 1))
    if not points_md:
        points_md = "- **重點 1**：詳見原始 GitHub 專案說明。"

    md_text = f"""---
title: "{title}"
date: {date_str}
domain: "{domain}"
source_type: "active-daily"
source_url: "{url}"
source_name: "GitHub ({repo_name})"
credibility: "{cred}"
practicality: "{prac}"
tags: [{tags_yaml}]
distilled_to_skill: "none"
---

# {title}

## 極簡結論（30～80 字）
> {summary}

## 核心重點（最多 3 點）
{points_md}

## 真實性與實用性查核
- **可信度評級**：`{cred}` — {basis}
- **交叉比對來源**：
  1. [GitHub - {repo_name}]({url}) — 一手開源倉庫與 README 說明
- **潛在偏誤或限制**：{limitations}
- **實用性評估**：`{prac}` — {prac_note}

## 技能內化筆記（若具備高度複用價值）
- **可抽象化的方法論 / 規則 / 檢查清單**：待後續執行 `audit_undistilled.py` 評估是否併入 `sb-opensource-ai-tool-eval` 或相關工作流技能。
- **對應技能**：`無`
"""
    target.write_text(md_text, encoding="utf-8")
    return target


def main() -> int:
    parser = argparse.ArgumentParser(description="Ingest applicable GitHub Top 10 projects into 01_Knowledge/")
    parser.add_argument("--date", help="指定同步日期 YYYY-MM-DD（預設讀取 latest.json）")
    parser.add_argument("--max-items", type=int, default=3, help="單日最多收錄幾項（預設 3）")
    parser.add_argument("--soft-fail", action="store_true", help="缺少金鑰或網路錯誤時安全退出 0")
    args = parser.parse_args()

    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        print("[略過] 未設定 GEMINI_API_KEY，略過 Top 10 自動篩選收錄知識庫。")
        return 0 if args.soft_fail else 1

    base_url = load_base_url()
    endpoint = f"{base_url}/archive/{args.date}.json" if args.date else f"{base_url}/latest.json"
    payload = fetch_json(endpoint)
    if not payload or not payload.get("repos"):
        print(f"[略過] 找不到 {endpoint} 的專案資料。")
        return 0 if args.soft_fail else 1

    date_str = str(payload.get("date") or args.date or "").strip()
    existing_urls = collect_existing_urls()
    candidates = [
        r for r in payload["repos"]
        if str(r.get("url") or "").strip().rstrip("/").lower() not in existing_urls
    ]
    if not candidates:
        print(f"GitHub Top 10 ({date_str}) 所有專案皆已檢查或收錄過。")
        return 0

    prompt = f"""你是「第二大腦」知識庫策展編輯。請從以下 {date_str} 的 GitHub Daily Top 10 候選專案中，挑選出「對個人開發者、AI Agent 工作流、內容生產力或投資研究**最直接可應用**」的專案（最多 {args.max_items} 個；純底層 C++ 分散式檔案系統、無實際說明的空專案或偏門研究請直接排除）。

候選清單：
{json.dumps(candidates, ensure_ascii=False, indent=2)}

請以嚴格 JSON 陣列回傳（不要加額外說明文字），每個元素格式如下：
[
  {{
    "repo_name": "owner/repo",
    "url": "https://github.com/owner/repo",
    "slug": "short-english-slug",
    "title": "繁體中文精煉標題",
    "domain": "AI_Tech | Finance | Productivity | Business | Psychology",
    "credibility": "S | A | B",
    "practicality": "High | Medium",
    "tags": ["標籤1", "標籤2", "標籤3"],
    "summary": "30到80字繁體中文極簡結論，直指核心功能、星數熱度與實務應用價值",
    "points": ["重點1", "重點2", "重點3"],
    "verification_basis": "說明為何給予此可信度（例如官方組織、星數與開源實作）",
    "limitations": "潛在偏誤、硬體/API 門檻或授權限制",
    "practicality_note": "如何實際應用在個人或團隊工作流"
  }}
]
"""
    model = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash-lite")
    try:
        raw = call_gemini(prompt, api_key, model)
        selected = extract_json_array(raw)[: args.max_items]
    except Exception as e:
        print(f"[警告] Gemini 篩選失敗：{e}", file=sys.stderr)
        return 0 if args.soft_fail else 1

    created = []
    for item in selected:
        p = write_knowledge_card(item, date_str)
        if p:
            created.append(p.name)

    print(f"已從 GitHub Top 10 ({date_str}) 收錄 {len(created)} 項可應用專案至知識庫：{created}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

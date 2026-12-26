#!/usr/bin/env python3
r"""
Second Brain Cloud Inbox Processor (零外部依賴，專為 GitHub Actions 設計)
當使用者透過 LINE（經 Cloudflare Worker）或網頁建立 GitHub Issue 時自動執行：
  1. 讀取 Issue 內容（並視需要嘗試抓取第一個網址的頁面文字作為補充）
  2. 呼叫 Gemini API（開啟 google_search 聯網查核）依 fact-check-rubric.md 進行交叉比對與評級
  3. 歸檔為知識卡片（01_Knowledge/）或靈感卡片（04_Ideas/）
  4. 若可信度 S/A/B 且實用度 High 且具高度複用方法論，自動內化為標準跨代理技能（.agents/skills/sb-*/）
  5. 寫入 00_Inbox/archive/ 避免本機重複處理，並執行 update_index.py / sync_skills.py --no-global / build_site.py
  6. 在 GitHub Issue 留言回報結果並關閉 Issue；若有設定 LINE Secrets，主動推送結果與網頁直達連結至 LINE
"""

from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = ROOT / "scripts"
RUBRIC_PATH = ROOT / ".agents" / "skills" / "second-brain-workflow" / "references" / "fact-check-rubric.md"
SKILLS_REGISTRY_PATH = ROOT / "SKILLS_REGISTRY.md"
SITE_CFG_PATH = ROOT / "config" / "site.json"
ARCHIVE_DIR = ROOT / "00_Inbox" / "archive"

VALID_DOMAINS = {"AI_Tech", "Finance", "Psychology", "Business", "Productivity", "Uncategorized"}
VALID_CREDS = {"S", "A", "B", "C", "D"}
VALID_PRACS = {"High", "Medium", "Low"}
URL_RE = re.compile(r"https?://[^\s<>\"'）)」】]+")


def taipei_now() -> dt.datetime:
    return dt.datetime.now(dt.timezone(dt.timedelta(hours=8)))


def fetch_url_preview(url: str, max_chars: int = 3500) -> str:
    # 針對 YouTube 連結優先呼叫官方免費 oEmbed 取得精確標題與頻道
    if "youtube.com/watch" in url or "youtu.be/" in url:
        try:
            oembed_url = f"https://www.youtube.com/oembed?url={urllib.parse.quote(url, safe='')}&format=json"
            req = urllib.request.Request(oembed_url, headers={"User-Agent": "SecondBrainCloud/1.0"})
            with urllib.request.urlopen(req, timeout=10) as resp:
                info = json.loads(resp.read().decode("utf-8"))
                return f"YouTube 影片標題：{info.get('title', '')}\n頻道作者：{info.get('author_name', '')}\n頻道網址：{info.get('author_url', '')}"
        except Exception:
            pass

    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (compatible; SecondBrainCloud/1.0)",
            "Accept": "text/html,application/xhtml+xml,text/plain;q=0.9,*/*;q=0.8",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            ctype = resp.headers.get("Content-Type", "")
            if "text" not in ctype and "html" not in ctype and "json" not in ctype:
                return ""
            raw = resp.read(200_000).decode("utf-8", errors="replace")
    except Exception:
        return ""

    title_m = re.search(r"<title[^>]*>(.*?)</title>", raw, re.IGNORECASE | re.DOTALL)
    title = html.unescape(re.sub(r"\s+", " ", title_m.group(1)).strip()) if title_m else ""

    cleaned = re.sub(r"<(script|style|noscript|svg)[^>]*>.*?</\1>", " ", raw, flags=re.IGNORECASE | re.DOTALL)
    cleaned = re.sub(r"<[^>]+>", " ", cleaned)
    cleaned = html.unescape(re.sub(r"\s+", " ", cleaned)).strip()
    if len(cleaned) > max_chars:
        cleaned = cleaned[:max_chars] + "…"
    return f"網頁標題：{title}\n網頁內文摘錄：{cleaned}" if cleaned else ""


def sanitize_slug(raw: str, fallback: str = "note") -> str:
    s = re.sub(r"[^a-zA-Z0-9-]+", "-", (raw or "").strip().lower()).strip("-")
    s = re.sub(r"-{2,}", "-", s)
    return (s[:48].strip("-")) or fallback


def call_gemini(prompt: str, api_key: str, model: str) -> tuple[str, list[dict], bool]:
    candidates_models = list(
        dict.fromkeys([model, "gemini-3.5-flash-lite", "gemini-3.6-flash", "gemini-3.8-flash"])
    )
    # 先嘗試含 google_search 聯網查核；若免費方案對搜尋外掛額度為 0 (429/400/403)，自動降級為純免費文字模式
    attempts: list[tuple[str, bool]] = []
    for m in candidates_models:
        attempts.append((m, True))
        attempts.append((m, False))

    last_err: Exception | None = None
    data = None
    used_grounding = False

    for m, use_search in attempts:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent"
        payload: dict = {
            "contents": [{"role": "user", "parts": [{"text": prompt}]}],
            "generationConfig": {
                "temperature": 0.2,
                "maxOutputTokens": 4096,
            },
        }
        if use_search:
            payload["tools"] = [{"google_search": {}}]
        else:
            payload["generationConfig"]["responseMimeType"] = "application/json"

        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "x-goog-api-key": api_key,
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=90) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                used_grounding = use_search
                mode = "聯網查核" if use_search else "免費純文本初審"
                print(f"[Info] 使用模型：{m}（模式：{mode}）")
                break
        except urllib.error.HTTPError as e:
            err_body = e.read().decode("utf-8", errors="replace")
            last_err = RuntimeError(f"Gemini API ({m}, search={use_search}) HTTP {e.code}: {err_body[:500]}")
            if e.code in (400, 403, 404, 429, 500, 502, 503, 504):
                print(f"[警告] {m} (search={use_search}) 回傳 HTTP {e.code}，嘗試下一個備援組合…", file=sys.stderr)
                if e.code in (429, 503):
                    time.sleep(2)
                continue
            raise last_err from e
        except Exception as e:
            last_err = RuntimeError(f"Gemini API ({m}, search={use_search}) 連線異常：{e}")
            print(f"[警告] {m} (search={use_search}) 發生連線異常，嘗試下一個備援組合…", file=sys.stderr)
            continue

    if data is None:
        raise last_err or RuntimeError("所有 Gemini 模型與備援模式皆呼叫失敗。")

    candidates = data.get("candidates") or []
    if not candidates:
        raise RuntimeError(f"Gemini 回應無 candidates：{json.dumps(data, ensure_ascii=False)[:400]}")

    parts = (candidates[0].get("content") or {}).get("parts") or []
    text = "\n".join(p.get("text", "") for p in parts if p.get("text")).strip()

    grounding_sources: list[dict] = []
    gm = candidates[0].get("groundingMetadata") or {}
    for ch in gm.get("groundingChunks") or []:
        web = ch.get("web") or {}
        if web.get("uri"):
            grounding_sources.append(
                {
                    "title": (web.get("title") or web["uri"]).strip(),
                    "url": web["uri"].strip(),
                }
            )
    return text, grounding_sources, used_grounding


def call_github_models(prompt: str, gh_token: str) -> tuple[str, list[dict], bool, str]:
    models_to_try = ["openai/gpt-4o-mini", "openai/gpt-4.1-mini", "meta/llama-3.3-70b-instruct"]
    last_err: Exception | None = None
    for m in models_to_try:
        req = urllib.request.Request(
            "https://models.github.ai/inference/chat/completions",
            data=json.dumps(
                {
                    "model": m,
                    "messages": [
                        {
                            "role": "system",
                            "content": "你是使用者的第二大腦（Second Brain），嚴格遵守繁體中文（台灣用語）與 JSON 輸出格式，絕不捏造不存在的來源或數據。",
                        },
                        {"role": "user", "content": prompt},
                    ],
                    "temperature": 0.2,
                    "max_tokens": 3500,
                }
            ).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {gh_token}",
                "Content-Type": "application/json",
                "Accept": "application/vnd.github+json",
                "User-Agent": "SecondBrainCloud/1.0",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=90) as resp:
                raw_body = resp.read().decode("utf-8", errors="replace").strip()
                if not raw_body:
                    raise RuntimeError(f"GitHub Models ({m}) 回傳空內容（HTTP {resp.status}）")
                data = json.loads(raw_body)
                choices = data.get("choices") or []
                if choices:
                    content = ((choices[0].get("message") or {}).get("content") or "").strip()
                    if content:
                        print(f"[Info] 使用 GitHub Models 免費備援引擎：{m}")
                        return content, [], False, f"GitHub Models ({m})"
                last_err = RuntimeError(f"GitHub Models ({m}) 回應無有效內容：{raw_body[:300]}")
        except urllib.error.HTTPError as e:
            err_body = e.read().decode("utf-8", errors="replace")
            last_err = RuntimeError(f"GitHub Models ({m}) HTTP {e.code}: {err_body[:400]}")
            print(f"[警告] GitHub Models {m} 回傳 HTTP {e.code}，嘗試下一個模型…", file=sys.stderr)
            continue
        except Exception as e:
            last_err = e
            print(f"[警告] GitHub Models {m} 失敗：{e}", file=sys.stderr)
            continue
    raise last_err or RuntimeError("GitHub Models 備援引擎全部呼叫失敗。")


def call_ai_engine(prompt: str, gemini_key: str, gemini_model: str, gh_token: str) -> tuple[str, list[dict], bool, str]:
    gemini_err: Exception | None = None
    if gemini_key:
        try:
            text, grounding, used_search = call_gemini(prompt, gemini_key, gemini_model)
            return text, grounding, used_search, f"Gemini ({gemini_model})"
        except Exception as e:
            gemini_err = e
            print(f"[警告] Gemini API 全部備援皆不可用，改切換至 GitHub Models 免費引擎：{e}", file=sys.stderr)

    if gh_token:
        return call_github_models(prompt, gh_token)

    raise gemini_err or RuntimeError("缺少可用的 AI 引擎金鑰（GEMINI_API_KEY 或 GITHUB_TOKEN）。")
def _escape_control_chars_in_strings(raw_json: str) -> str:
    """將 JSON 字串值內未跳脫的控制字元（換行、Tab 等）轉成合法跳脫序列。"""
    out: list[str] = []
    in_string = False
    escaped = False
    for ch in raw_json:
        if escaped:
            out.append(ch)
            escaped = False
            continue
        if ch == "\\" and in_string:
            out.append(ch)
            escaped = True
            continue
        if ch == '"':
            in_string = not in_string
            out.append(ch)
            continue
        if in_string and ord(ch) < 0x20:
            if ch == "\n":
                out.append("\\n")
            elif ch == "\r":
                out.append("\\r")
            elif ch == "\t":
                out.append("\\t")
            else:
                out.append(f"\\u{ord(ch):04x}")
            continue
        out.append(ch)
    return "".join(out)


def extract_json_object(text: str) -> dict:
    # 1. 優先移除外層 ```json ... ``` 圍欄（使用貪婪比對避免內文含 ``` 時截斷）
    cleaned = text.strip()
    fence_m = re.match(r"^```(?:json)?\s*\n?(.*)\n?\s*```$", cleaned, re.DOTALL | re.IGNORECASE)
    candidate = fence_m.group(1) if fence_m else cleaned

    # 2. 取最外層 { ... }
    start = candidate.find("{")
    end = candidate.rfind("}")
    if start == -1 or end == -1 or end <= start:
        raise ValueError(f"無法從模型輸出解析 JSON：{text[:300]}")
    raw_json = candidate[start : end + 1]

    for attempt in (
        lambda s: json.loads(s),
        lambda s: json.loads(s, strict=False),
        lambda s: json.loads(re.sub(r",(\s*[}\]])", r"\1", _escape_control_chars_in_strings(s)), strict=False),
    ):
        try:
            res = attempt(raw_json)
            if isinstance(res, dict):
                return res
        except json.JSONDecodeError:
            continue

    return json.loads(raw_json)


def build_prompt(issue_title: str, issue_body: str, urls: list[str], url_preview: str) -> str:
    rubric = RUBRIC_PATH.read_text(encoding="utf-8") if RUBRIC_PATH.exists() else ""
    registry = SKILLS_REGISTRY_PATH.read_text(encoding="utf-8") if SKILLS_REGISTRY_PATH.exists() else ""
    today = taipei_now().strftime("%Y-%m-%d")

    return f"""你是使用者的「第二大腦（Second Brain）」。請務必使用 Google Search 工具進行網路交叉查核，不可只採信單一來源，也絕不可捏造不存在的來源或數據。
請一律使用「繁體中文（台灣用語）」，保留必要英文專有名詞。今天日期：{today}。

## 查核與評分標準（必須嚴格遵守）
{rubric}

## 現有技能清單（避免重複建立相同技能）
{registry}

## 使用者投遞內容
- 標題：{issue_title}
- 擷取到的連結：{", ".join(urls) if urls else "無"}
- 原文內容：
{issue_body}

{f"## 連結頁面預覽（參考用）\n{url_preview}" if url_preview else ""}

## 任務與輸出格式
請上網查核上述內容的真實性、原始一手來源、第三方獨立佐證或反駁、潛在偏誤與實用價值。
判斷這則投遞屬於：
- `"knowledge"`：外部新聞、文章、研究、影片整理、方法論或工具分析（歸入 01_Knowledge）
- `"idea"`：使用者自己的原創點子或商業靈感（歸入 04_Ideas）

請只輸出一個合法的 JSON 物件，包在 ```json ... ``` 區塊中，Schema 如下：
```json
{{
  "note_type": "knowledge 或 idea",
  "title": "精煉繁體中文標題（15~38字）",
  "slug": "short-english-kebab-slug",
  "domain": "AI_Tech | Finance | Psychology | Business | Productivity | Uncategorized（若為 idea 則填 Uncategorized）",
  "idea_category": "若為 idea 填入簡短分類如 行銷成長／產品點子，否則空字串",
  "source_url": "最權威的一手連結或原始投遞連結（若無則空字串）",
  "source_name": "原始作者或媒體名稱",
  "credibility": "S | A | B | C | D",
  "credibility_reason": "一句話說明評級依據",
  "practicality": "High | Medium | Low",
  "practicality_reason": "一句話說明實用價值與應用場景",
  "tags": ["標籤1", "標籤2", "標籤3"],
  "summary": "極簡結論（嚴格控制在 30~80 個中文字，直指核心事實、真偽判斷與行動意義）",
  "key_points": [
    {{"heading": "重點標題1", "detail": "精簡說明"}},
    {{"heading": "重點標題2", "detail": "精簡說明"}},
    {{"heading": "重點標題3", "detail": "精簡說明"}}
  ],
  "cross_check_sources": [
    {{"name": "來源名稱", "url": "https://...", "finding": "證實／補充／質疑的重點"}}
  ],
  "biases_and_limits": "潛在偏誤、利益衝突、法規或適用條件限制",
  "should_distill_skill": true,
  "skill": {{
    "slug": "既有或新建的 sb-short-english-topic（優先複用現有技能清單中的相近 slug 做增量補充）",
    "title": "技能中文名稱",
    "description": "Third-person English description of when any AI agent should load this skill.",
    "when_to_use": ["適用情境1", "適用情境2"],
    "principles": ["原則一：具體可執行規則", "原則二：..."],
    "checklist": ["檢查項目1", "檢查項目2"],
    "anti_patterns": ["陷阱：說明與替代做法"]
  }}
}}
```

### 主動技能內化規則（務必嚴格遵守）
- 凡 `note_type == "knowledge"` 且 `credibility` 為 `S` / `A` / `B` 且 `practicality` 為 `High` 或 `Medium` 時，**預設必須主動整理並內化為技能**（`should_distill_skill: true`）。
- **優先整併（Merge-First）**：先比對上方「現有技能清單」，若主題或工具領域相近，**必須直接沿用該既有 `sb-*` 的 slug**，並在 `principles` / `checklist` / `anti_patterns` 中提供本次新增的可執行補充要點（系統會自動增量附加，不會覆蓋既有內容）；僅在屬全新獨立領域方法論時建立新 `sb-<topic-slug>`。
- 僅當 `credibility` 為 `C` / `D`（未證實、誇大、不實或無法解析之連結）或 `practicality == "Low"`（純一次性雜訊）時，才設為 `"should_distill_skill": false, "skill": null`。
"""


def yaml_escape(s: str) -> str:
    return (s or "").replace("\\", "\\\\").replace('"', '\\"').replace("\n", " ").strip()


def write_knowledge_note(data: dict, grounding_sources: list[dict], today: str, skill_slug: str) -> tuple[Path, str]:
    domain = data.get("domain", "Uncategorized")
    if domain not in VALID_DOMAINS:
        domain = "Uncategorized"
    cred = str(data.get("credibility", "B")).upper()
    if cred not in VALID_CREDS:
        cred = "B"
    prac = str(data.get("practicality", "Medium")).capitalize()
    if prac not in VALID_PRACS:
        prac = "Medium"

    slug = sanitize_slug(data.get("slug", ""), fallback="note")
    folder = ROOT / "01_Knowledge" / domain
    folder.mkdir(parents=True, exist_ok=True)

    target = folder / f"{today}_{slug}.md"
    suffix = 2
    while target.exists():
        target = folder / f"{today}_{slug}-{suffix}.md"
        suffix += 1

    tags = [str(t).strip().lstrip("#") for t in (data.get("tags") or []) if str(t).strip()][:6]
    tags_yaml = "[" + ", ".join(tags) + "]"

    kp_lines = []
    for kp in (data.get("key_points") or [])[:3]:
        if isinstance(kp, dict):
            kp_lines.append(f"- **{kp.get('heading', '重點')}**：{kp.get('detail', '')}")
        else:
            kp_lines.append(f"- {kp}")
    if not kp_lines:
        kp_lines.append(f"- {data.get('summary', '')}")

    src_lines = []
    seen_urls: set[str] = set()
    for s in data.get("cross_check_sources") or []:
        if not isinstance(s, dict):
            continue
        u = (s.get("url") or "").strip()
        n = (s.get("name") or u or "外部來源").strip()
        f = (s.get("finding") or "").strip()
        if u.startswith("http"):
            seen_urls.add(u)
            src_lines.append(f"  {len(src_lines) + 1}. [{n}]({u}) — {f}")
        elif n:
            src_lines.append(f"  {len(src_lines) + 1}. {n} — {f}")

    # 補充 Google Search Grounding 實際檢索到的佐證連結（避免無連結）
    for gs in grounding_sources[:4]:
        if gs["url"] not in seen_urls and len(src_lines) < 5:
            seen_urls.add(gs["url"])
            src_lines.append(f"  {len(src_lines) + 1}. [{gs['title']}]({gs['url']}) — Google Search 查核檢索來源")
    if not src_lines:
        src_lines.append("  1. （本次查核未檢索到額外公開網頁連結）")

    skill_section = (
        f"- **對應技能**：[{skill_slug}](../../.agents/skills/{skill_slug}/SKILL.md)"
        if skill_slug and skill_slug != "none"
        else "- **對應技能**：無（未達技能內化門檻或屬單次事件資訊）"
    )

    md = f"""---
title: "{yaml_escape(data.get('title', '未命名知識卡片'))}"
date: {today}
domain: "{domain}"
source_type: "passive-line"
source_url: "{yaml_escape(data.get('source_url', ''))}"
source_name: "{yaml_escape(data.get('source_name', 'LINE 投遞'))}"
credibility: "{cred}"
practicality: "{prac}"
tags: {tags_yaml}
distilled_to_skill: "{skill_slug or 'none'}"
---

# {data.get('title', '未命名知識卡片')}

## 極簡結論（30～80 字）
> {data.get('summary', '').strip()}

## 核心重點（最多 3 點）
{chr(10).join(kp_lines)}

## 真實性與實用性查核
- **可信度評級**：`{cred}` — {data.get('credibility_reason', '')}
- **交叉比對來源**：
{chr(10).join(src_lines)}
- **潛在偏誤或限制**：{data.get('biases_and_limits', '無特別限制。')}
- **實用性評估**：`{prac}` — {data.get('practicality_reason', '')}

## 技能內化筆記
{skill_section}
"""
    target.write_text(md, encoding="utf-8")
    rel = target.relative_to(ROOT).as_posix()
    return target, f"k-{rel}"


def write_idea_note(data: dict, raw_body: str, today: str) -> tuple[Path, str]:
    ideas_dir = ROOT / "04_Ideas"
    ideas_dir.mkdir(parents=True, exist_ok=True)
    max_num = 0
    for f in ideas_dir.glob("*.md"):
        m = re.match(r"^(\d+)-", f.name)
        if m:
            max_num = max(max_num, int(m.group(1)))
    next_id = f"{max_num + 1:03d}"
    slug = sanitize_slug(data.get("slug", ""), fallback="idea")
    target = ideas_dir / f"{next_id}-{slug}.md"

    tags = [str(t).strip().lstrip("#") for t in (data.get("tags") or []) if str(t).strip()][:6]
    tags_yaml = "[" + ", ".join(tags) + "]"
    kp_lines = [
        f"- **{kp.get('heading', '重點')}**：{kp.get('detail', '')}" if isinstance(kp, dict) else f"- {kp}"
        for kp in (data.get("key_points") or [])[:3]
    ]
    md = f"""---
id: "{next_id}"
title: "{yaml_escape(data.get('title', '未命名靈感'))}"
date: {today}
category: "{yaml_escape(data.get('idea_category') or '一般靈感')}"
status: "萌芽"
tags: {tags_yaml}
---

# #{next_id} {data.get('title', '未命名靈感')}

## 核心概念（一句話）
> {data.get('summary', '').strip()}

## 延伸拆解
{chr(10).join(kp_lines)}

## 潛在風險與現實檢核
- {data.get('biases_and_limits', '待進一步驗證市場需求與執行成本。')}

## 原始紀錄（來自 LINE）
> {raw_body.replace(chr(10), chr(10) + '> ')}
"""
    target.write_text(md, encoding="utf-8")
    return target, f"idea-{next_id}"


def write_distilled_skill(data: dict, note_path: Path, today: str) -> str:
    cred = str(data.get("credibility", "")).upper()
    prac = str(data.get("practicality", "")).capitalize()
    skill = data.get("skill")
    if not (
        data.get("should_distill_skill")
        and cred in ("S", "A", "B")
        and prac in ("High", "Medium")
        and isinstance(skill, dict)
    ):
        return "none"

    raw_slug = sanitize_slug(skill.get("slug", ""), fallback="")
    if not raw_slug:
        return "none"
    slug = raw_slug if raw_slug.startswith("sb-") else f"sb-{raw_slug}"

    skill_dir = ROOT / ".agents" / "skills" / slug
    refs_dir = skill_dir / "references"
    refs_dir.mkdir(parents=True, exist_ok=True)
    skill_md_path = skill_dir / "SKILL.md"
    sources_md_path = refs_dir / "sources.md"
    rel_note = note_path.relative_to(ROOT).as_posix()

    when_items = [str(x).strip() for x in (skill.get("when_to_use") or []) if str(x).strip()]
    prin_items = [str(x).strip() for x in (skill.get("principles") or []) if str(x).strip()]
    chk_items = [str(x).strip() for x in (skill.get("checklist") or []) if str(x).strip()]
    anti_items = [str(x).strip() for x in (skill.get("anti_patterns") or []) if str(x).strip()]

    if skill_md_path.exists():
        # 安全增量整併（Merge-First）：保留原有技能內容，於證據來源區前附加本次新原則與檢查點
        existing_md = skill_md_path.read_text(encoding="utf-8")
        existing_md = re.sub(r"(> 最後更新：)[^\n]+", rf"\g<1>{today}", existing_md, count=1)

        note_title = (data.get("title") or note_path.stem).strip()
        add_blocks = [f"### 增量補充（{today}：{note_title}）"]
        if prin_items:
            add_blocks.extend(f"- {p}" for p in prin_items)
        if chk_items:
            add_blocks.append("- **補充檢查點**：")
            add_blocks.extend(f"  - [ ] {c}" for c in chk_items)
        if anti_items:
            add_blocks.append("- **補充避坑提醒**：")
            add_blocks.extend(f"  - {a}" for a in anti_items)
        addition = "\n".join(add_blocks) + "\n\n"

        anchor = "## 證據來源 (References)"
        if anchor in existing_md:
            existing_md = existing_md.replace(anchor, addition + anchor, 1)
        else:
            existing_md = existing_md.rstrip() + "\n\n" + addition
        skill_md_path.write_text(existing_md, encoding="utf-8")

        # 追加來源紀錄（避免重複）
        new_src_line = f"- [{note_path.name}](../../../{rel_note})（可信度：`{cred}`｜實用度：`{prac}`）"
        if sources_md_path.exists():
            src_text = sources_md_path.read_text(encoding="utf-8")
            if note_path.name not in src_text:
                if "## 本地查核筆記" in src_text:
                    src_text = src_text.replace("## 本地查核筆記\n", f"## 本地查核筆記\n{new_src_line}\n", 1)
                else:
                    src_text = src_text.rstrip() + f"\n{new_src_line}\n"
                sources_md_path.write_text(src_text, encoding="utf-8")
        else:
            sources_md_path.write_text(
                f"# 證據來源 (References)\n\n## 本地查核筆記\n{new_src_line}\n",
                encoding="utf-8",
            )
        return slug

    when_lines = "\n".join(f"- {x}" for x in (when_items or ["設計或審查相關領域工作流時"]))
    prin_lines = "\n".join(f"{i}. {x}" for i, x in enumerate(prin_items or [data.get("summary", "")], start=1))
    chk_lines = "\n".join(f"- [ ] {x}" for x in (chk_items or ["已依核心原則逐項檢核"]))
    anti_lines = "\n".join(f"- {x}" for x in (anti_items or ["避免未經查核直接套用誇張案例"]))

    desc = (skill.get("description") or f"Reusable distilled playbook from Second Brain: {skill.get('title', slug)}.").replace("\n", " ").strip()
    skill_md = f"""---
name: {slug}
description: >-
  {desc}
---

# {skill.get('title', slug)}

> 來源：由第二大腦雲端主動內化（可信度 `{cred}`｜實用度 `{prac}`）。
> 最後更新：{today}

## 適用情境 (When to Use)
{when_lines}

## 核心原則 / 決策框架
{prin_lines}

## 操作檢查清單 (Checklist)
{chk_lines}

## 常見陷阱與反模式 (Anti-Patterns)
{anti_lines}

## 證據來源 (References)
- 詳見 [references/sources.md](./references/sources.md)
"""
    skill_md_path.write_text(skill_md, encoding="utf-8")

    src_md = f"""# 證據來源 (References)

## 本地查核筆記
- [{note_path.name}](../../../{rel_note})（可信度：`{cred}`｜實用度：`{prac}`）

## 原始來源
- {data.get('source_name', '外部來源')}：{data.get('source_url') or '（見筆記內交叉比對來源）'}
"""
    sources_md_path.write_text(src_md, encoding="utf-8")
    return slug


def archive_issue(issue_number: int, issue_url: str, raw_body: str, urls: list[str]) -> None:
    ARCHIVE_DIR.mkdir(parents=True, exist_ok=True)
    month_file = ARCHIVE_DIR / f"{taipei_now().strftime('%Y-%m')}.json"
    existing = []
    if month_file.exists():
        try:
            existing = json.loads(month_file.read_text(encoding="utf-8"))
        except Exception:
            existing = []
    item_id = f"gh-{issue_number}"
    if any(x.get("id") == item_id for x in existing):
        return
    existing.append(
        {
            "id": item_id,
            "issue_number": issue_number,
            "issue_url": issue_url,
            "received_at": taipei_now().isoformat(timespec="seconds"),
            "processed_at": taipei_now().isoformat(timespec="seconds"),
            "source": "github-issue-cloud",
            "text": raw_body[:1000],
            "urls": urls,
            "status": "done",
        }
    )
    month_file.write_text(json.dumps(existing, ensure_ascii=False, indent=2), encoding="utf-8")


def gh_api(repo: str, path: str, token: str, method: str = "GET", payload: dict | None = None) -> dict:
    url = f"https://api.github.com/repos/{repo}{path}"
    headers = {
        "Accept": "application/vnd.github+json",
        "Authorization": f"Bearer {token}",
        "User-Agent": "SecondBrainCloud/1.0",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    data = None
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def push_line_message(token: str, user_id: str, text: str) -> bool:
    if not token or not user_id:
        return False
    req = urllib.request.Request(
        "https://api.line.me/v2/bot/message/push",
        data=json.dumps({"to": user_id, "messages": [{"type": "text", "text": text[:4900]}]}).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            return 200 <= resp.status < 300
    except Exception as e:
        print(f"[警告] LINE Push 推播失敗：{e}", file=sys.stderr)
        return False


def get_site_url(repo: str) -> str:
    if repo and "/" in repo:
        owner, name = repo.split("/", 1)
        return f"https://{owner}.github.io/{name}/"
    return "https://xkp88522.github.io/second-brain/"


def run_local_script(script_name: str, extra_args: list[str] | None = None) -> None:
    cmd = [sys.executable, str(SCRIPTS_DIR / script_name)] + (extra_args or [])
    res = subprocess.run(cmd, cwd=str(ROOT), text=True, capture_output=True, encoding="utf-8", errors="replace")
    if res.stdout.strip():
        print(res.stdout.strip())
    if res.returncode != 0:
        raise RuntimeError(f"{script_name} 失敗：{res.stderr.strip()}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Second Brain Cloud Issue Processor")
    parser.add_argument("--issue-number", type=int, help="要處理的 GitHub Issue 編號")
    parser.add_argument("--dry-run-parse", help="測試解析指定 JSON 檔案（不呼叫 API）")
    args = parser.parse_args()

    if args.dry_run_parse:
        parsed = extract_json_object(Path(args.dry_run_parse).read_text(encoding="utf-8"))
        print(json.dumps({"ok": True, "keys": list(parsed.keys())}, ensure_ascii=False))
        return 0

    repo = os.environ.get("GITHUB_REPOSITORY", "").strip()
    if not repo and SITE_CFG_PATH.exists():
        repo = json.loads(SITE_CFG_PATH.read_text(encoding="utf-8")).get("github_repo", "")
    gh_token = os.environ.get("GITHUB_TOKEN", "").strip()
    gemini_key = os.environ.get("GEMINI_API_KEY", "").strip()
    gemini_model = os.environ.get("GEMINI_MODEL", "").strip() or "gemini-3.5-flash-lite"

    if not gemini_key and not gh_token:
        print("錯誤：至少需要 GEMINI_API_KEY 或 GITHUB_TOKEN（GitHub Models）。", file=sys.stderr)
        return 1

    # 讀取 Issue 資料
    issue_num = args.issue_number
    issue_title = ""
    issue_body = ""
    issue_url = ""

    event_path = os.environ.get("GITHUB_EVENT_PATH", "")
    if event_path and Path(event_path).exists() and not issue_num:
        ev = json.loads(Path(event_path).read_text(encoding="utf-8"))
        iss = ev.get("issue") or {}
        if iss:
            issue_num = int(iss["number"])
            issue_title = iss.get("title") or ""
            issue_body = iss.get("body") or ""
            issue_url = iss.get("html_url") or ""

    if issue_num and not issue_body:
        if not (repo and gh_token):
            print("錯誤：指定 --issue-number 時必須提供 GITHUB_REPOSITORY 與 GITHUB_TOKEN。", file=sys.stderr)
            return 1
        iss = gh_api(repo, f"/issues/{issue_num}", gh_token)
        issue_title = iss.get("title") or ""
        issue_body = iss.get("body") or ""
        issue_url = iss.get("html_url") or ""

    if not issue_num:
        print("錯誤：找不到要處理的 Issue。", file=sys.stderr)
        return 1

    urls_raw = URL_RE.findall(issue_body) or URL_RE.findall(issue_title)
    urls = list(dict.fromkeys(u.rstrip("….,;)") for u in urls_raw if not u.endswith("…")))
    url_preview = fetch_url_preview(urls[0]) if urls else ""

    prompt = build_prompt(issue_title, issue_body, urls, url_preview)
    raw_reply, grounding_sources, used_grounding, engine_label = call_ai_engine(
        prompt, gemini_key, gemini_model, gh_token
    )
    data = extract_json_object(raw_reply)
    if not used_grounding:
        note_tag = f"（註：本次由免費雲端引擎 {engine_label} 初審完成，未啟用即時聯網搜尋外掛；如需深度多源交叉核實，可於本機第二大腦複核。）"
        data["biases_and_limits"] = ((data.get("biases_and_limits") or "").strip() + " " + note_tag).strip()

    today = taipei_now().strftime("%Y-%m-%d")
    note_type = (data.get("note_type") or "knowledge").strip().lower()

    skill_slug = "none"
    if note_type == "idea":
        note_path, item_id = write_idea_note(data, issue_body, today)
    else:
        # 先寫入知識卡片，若有達標再內化技能並回填
        note_path, item_id = write_knowledge_note(data, grounding_sources, today, "none")
        skill_slug = write_distilled_skill(data, note_path, today)
        if skill_slug != "none":
            content = note_path.read_text(encoding="utf-8")
            content = content.replace('distilled_to_skill: "none"', f'distilled_to_skill: "{skill_slug}"')
            content = content.replace(
                "- **對應技能**：無（未達技能內化門檻或屬單次事件資訊）",
                f"- **對應技能**：[{skill_slug}](../../.agents/skills/{skill_slug}/SKILL.md)",
            )
            note_path.write_text(content, encoding="utf-8")

    archive_issue(issue_num, issue_url, issue_body, urls)

    # 重建索引、跨代理技能總表與靜態網站
    run_local_script("update_index.py")
    run_local_script("sync_skills.py", ["--no-global"])
    run_local_script("build_site.py")

    site_url = get_site_url(repo)
    deep_link = f"{site_url}#item={urllib.parse.quote(item_id, safe='')}"
    cred = str(data.get("credibility", "-")).upper()
    prac = str(data.get("practicality", "-"))
    title = data.get("title", issue_title)
    summary = (data.get("summary") or "").strip()
    rel_note = note_path.relative_to(ROOT).as_posix()

    # 留言並關閉 GitHub Issue
    if repo and gh_token:
        skill_note = f"`{skill_slug}`" if skill_slug != "none" else "無"
        comment_body = (
            f"🧠 **第二大腦雲端查核完成！**\n\n"
            f"- **標題**：{title}\n"
            f"- **極簡結論**：{summary}\n"
            f"- **評級**：可信度 `{cred}`｜實用度 `{prac}`\n"
            f"- **歸檔位置**：`{rel_note}`\n"
            f"- **內化技能**：{skill_note}\n"
            f"- **網頁直達**（約 30 秒上線）：{deep_link}\n"
        )
        try:
            gh_api(repo, f"/issues/{issue_num}/comments", gh_token, method="POST", payload={"body": comment_body})
            gh_api(repo, f"/issues/{issue_num}", gh_token, method="PATCH", payload={"state": "closed"})
        except Exception as e:
            print(f"[警告] 回寫或關閉 GitHub Issue 失敗：{e}", file=sys.stderr)

    # 選用：推播完成通知到使用者的 LINE（需設定 GitHub Secrets）
    line_token = os.environ.get("LINE_CHANNEL_ACCESS_TOKEN", "").strip()
    line_uid = os.environ.get("LINE_USER_ID", "").strip()
    if line_token and line_uid:
        skill_line = f"\n⚡ 已內化新技能：{skill_slug}" if skill_slug != "none" else ""
        line_msg = (
            f"✅ 第二大腦查核完成！\n\n"
            f"📌 {title}\n"
            f"🏷️ 可信度 {cred}｜實用度 {prac}{skill_line}\n\n"
            f"💡 極簡結論：\n{summary}\n\n"
            f"🔗 完整查核卡片（約 30 秒更新）：\n{deep_link}"
        )
        push_line_message(line_token, line_uid, line_msg)

    print(
        json.dumps(
            {
                "ok": True,
                "issue_number": issue_num,
                "note_path": rel_note,
                "item_id": item_id,
                "credibility": cred,
                "practicality": prac,
                "skill_slug": skill_slug,
                "deep_link": deep_link,
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

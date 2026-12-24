#!/usr/bin/env python3
r"""
Sync GitHub Daily Top 10 into Second Brain Daily Digests (零外部依賴)
從 xkp88522/github-daily-top10 的 GitHub Pages JSON 端點抓取每日 Top 10，
自動建立或增量合併至 02_Digests/YYYY-MM-DD.md。
"""

from __future__ import annotations

import argparse
import json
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
DIGESTS_DIR = ROOT / "02_Digests"
SITE_CFG_PATH = ROOT / "config" / "site.json"

DEFAULT_BASE_URL = "https://xkp88522.github.io/github-daily-top10"
MARKER_START = "<!-- GITHUB-TOP10-START -->"
MARKER_END = "<!-- GITHUB-TOP10-END -->"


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
        headers={"User-Agent": "SecondBrainTop10Sync/1.0", "Accept": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        if e.code != 404:
            print(f"[警告] 讀取 {url} 失敗 (HTTP {e.code})", file=sys.stderr)
        return None
    except Exception as e:
        print(f"[警告] 無法連線至 {url}：{e}", file=sys.stderr)
        return None


def clean_cell(text: str) -> str:
    return re.sub(r"\s+", " ", str(text or "")).strip().replace("|", "\\|")


def render_top10_block(payload: dict, base_url: str) -> str:
    date_str = str(payload.get("date") or "").strip()
    generated_at = str(payload.get("generated_at") or "").strip()
    repos = payload.get("repos") or []

    lines: list[str] = [
        MARKER_START,
        "## 🔥 GitHub 每日熱門 Top 10",
        "",
        f"> 來源：[GitHub Daily Top 10]({base_url}/)（同步時間：`{generated_at or date_str}`｜共 {len(repos)} 個專案）",
        "",
        "| 排名 | 專案 | 語言 | 總 Stars | 今日新增 | 簡介 |",
        "| :---: | :--- | :---: | :---: | :---: | :--- |",
    ]

    for r in repos:
        rank = r.get("rank", "")
        name = clean_cell(r.get("name", ""))
        url = str(r.get("url") or "").strip()
        lang = clean_cell(r.get("language") or "-")
        total_stars = clean_cell(r.get("total_stars") or "-")
        stars_today = clean_cell(r.get("stars_today") or "-")
        desc = clean_cell(r.get("description") or "")
        repo_link = f"[{name}]({url})" if url else name
        lines.append(f"| {rank} | {repo_link} | {lang} | {total_stars} | {stars_today} | {desc} |")

    lines.extend(["", MARKER_END])
    return "\n".join(lines)


def upsert_digest(payload: dict, base_url: str, force: bool = False) -> str:
    date_str = str(payload.get("date") or "").strip()
    repos = payload.get("repos") or []
    if not re.match(r"^\d{4}-\d{2}-\d{2}$", date_str) or not repos:
        return "skipped_invalid"

    DIGESTS_DIR.mkdir(parents=True, exist_ok=True)
    target = DIGESTS_DIR / f"{date_str}.md"
    block = render_top10_block(payload, base_url)

    top1 = repos[0]
    top1_name = str(top1.get("name") or "").strip()
    top1_stars = str(top1.get("stars_today") or "").strip()
    top1_note = f"今日榜首：`{top1_name}`（{top1_stars}）" if top1_name else f"共收錄 {len(repos)} 項專案"

    if not target.exists():
        content = (
            f"# 🧠 第二大腦每日簡報｜{date_str}\n\n"
            f"> GitHub 每日熱門 Top 10 自動同步｜{top1_note}\n\n"
            f"{block}\n"
        )
        target.write_text(content, encoding="utf-8")
        return "created"

    existing = target.read_text(encoding="utf-8")
    if MARKER_START in existing and MARKER_END in existing:
        if not force:
            return "exists"
        pattern = re.compile(re.escape(MARKER_START) + r".*?" + re.escape(MARKER_END), re.DOTALL)
        updated = pattern.sub(lambda _: block, existing, count=1)
        if updated == existing:
            return "unchanged"
        target.write_text(updated, encoding="utf-8")
        return "updated"

    sep = "\n\n---\n\n" if not existing.endswith("\n\n") else "---\n\n"
    updated = existing.rstrip() + sep + block + "\n"
    target.write_text(updated, encoding="utf-8")
    return "appended"


def main() -> int:
    parser = argparse.ArgumentParser(description="Sync GitHub Daily Top 10 into 02_Digests/")
    parser.add_argument("--all", action="store_true", help="同步 history.json 中的所有歷史日期")
    parser.add_argument("--days", type=int, default=3, help="預設同步最近 N 天（預設 3）")
    parser.add_argument("--force", action="store_true", help="若已存在區塊則強制覆寫更新")
    parser.add_argument("--soft-fail", action="store_true", help="網路異常時僅警告並回傳 0")
    args = parser.parse_args()

    base_url = load_base_url()
    history = fetch_json(f"{base_url}/history.json")
    latest = fetch_json(f"{base_url}/latest.json")

    if history is None and latest is None:
        msg = "[警告] 無法取得 GitHub Top 10 資料，略過本次同步。"
        print(msg, file=sys.stderr)
        return 0 if args.soft_fail else 1

    payloads_by_date: dict[str, dict] = {}
    if latest and latest.get("date"):
        payloads_by_date[str(latest["date"])] = latest

    dates = (history or {}).get("dates") or []
    target_dates = dates if args.all else dates[: max(1, args.days)]
    for d in target_dates:
        d_str = str(d).strip()
        if d_str in payloads_by_date:
            continue
        item = fetch_json(f"{base_url}/archive/{d_str}.json")
        if item:
            payloads_by_date[d_str] = item

    stats = {"created": 0, "appended": 0, "updated": 0, "exists": 0}
    for d_str in sorted(payloads_by_date.keys()):
        res = upsert_digest(payloads_by_date[d_str], base_url, force=args.force)
        if res in stats:
            stats[res] += 1

    print(
        f"已同步 GitHub Daily Top 10 至 02_Digests/："
        f"新增 {stats['created']}｜附加 {stats['appended']}｜更新 {stats['updated']}｜已存在略過 {stats['exists']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

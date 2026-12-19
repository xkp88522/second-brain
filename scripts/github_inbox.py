#!/usr/bin/env python3
r"""
Second Brain GitHub Issues Inbox Bridge (零外部依賴)
透過 GitHub Issues 作為「手機／電腦隨時丟連結」的免伺服器收件匣：
  - pull      : 讀取 GitHub Repo 中帶有 `inbox` 標籤的開啟中 Issues，寫入 00_Inbox/queue.json
  - mark-done : 將指定 ID 的項目封存至 00_Inbox/archive/（若有設定 GITHUB_TOKEN，亦可自動關閉對應 Issue）
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parent.parent
SITE_CFG_PATH = ROOT / "config" / "site.json"
ENV_PATH = ROOT / "config" / "github.env"
QUEUE_PATH = ROOT / "00_Inbox" / "queue.json"
ARCHIVE_DIR = ROOT / "00_Inbox" / "archive"
URL_RE = re.compile(r"https?://[^\s<>\"'）)」】]+")


def now_iso() -> str:
    tz = dt.timezone(dt.timedelta(hours=8))
    return dt.datetime.now(tz).isoformat(timespec="seconds")


def load_token() -> str:
    if os.environ.get("GITHUB_TOKEN"):
        return os.environ["GITHUB_TOKEN"].strip()
    if ENV_PATH.exists():
        for raw in ENV_PATH.read_text(encoding="utf-8").splitlines():
            line = raw.strip()
            if line.startswith("GITHUB_TOKEN="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    return ""


def get_repo_and_label() -> tuple[str, str]:
    cfg = {}
    if SITE_CFG_PATH.exists():
        cfg = json.loads(SITE_CFG_PATH.read_text(encoding="utf-8"))
    repo = cfg.get("github_repo", "").strip().strip("/")
    label = cfg.get("inbox_label", "inbox").strip() or "inbox"
    if not repo:
        try:
            out = subprocess.check_output(
                ["git", "-C", str(ROOT), "remote", "get-url", "origin"],
                stderr=subprocess.DEVNULL,
                text=True,
                timeout=5,
            ).strip()
            m = re.search(r"github\.com[:/]([^/]+/[^/.]+?)(?:\.git)?$", out)
            if m:
                repo = m.group(1)
        except Exception:
            pass
    return repo, label


def gh_request(url: str, token: str = "", method: str = "GET", payload: dict | None = None) -> dict | list:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "SecondBrainInbox/1.0",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    data = None
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode("utf-8"))


def load_queue() -> dict:
    if not QUEUE_PATH.exists():
        return {"updated_at": None, "items": []}
    try:
        return json.loads(QUEUE_PATH.read_text(encoding="utf-8"))
    except Exception:
        return {"updated_at": None, "items": []}


def save_queue(data: dict) -> None:
    QUEUE_PATH.parent.mkdir(parents=True, exist_ok=True)
    data["updated_at"] = now_iso()
    QUEUE_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def known_archived_ids() -> set[str]:
    seen: set[str] = set()
    if ARCHIVE_DIR.exists():
        for f in ARCHIVE_DIR.glob("*.json"):
            try:
                for it in json.loads(f.read_text(encoding="utf-8")):
                    if it.get("id"):
                        seen.add(it["id"])
            except Exception:
                pass
    return seen


def cmd_pull(_args: argparse.Namespace) -> int:
    repo, label = get_repo_and_label()
    if not repo:
        print(
            json.dumps(
                {
                    "ok": True,
                    "configured": False,
                    "new_items": [],
                    "message": "尚未設定 GitHub Repo（請於 config/site.json 填入 github_repo 或設定 git remote origin）",
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return 0

    token = load_token()
    owner = repo.split("/", 1)[0].lower()
    q = urllib.parse.urlencode({"state": "open", "per_page": 30})
    url = f"https://api.github.com/repos/{repo}/issues?{q}"
    try:
        issues = gh_request(url, token=token)
    except urllib.error.HTTPError as e:
        print(
            json.dumps(
                {
                    "ok": False,
                    "configured": True,
                    "message": f"無法讀取 GitHub Issues（HTTP {e.code}，若為私有 Repo 請於 config/github.env 設定 GITHUB_TOKEN）",
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return 0
    except Exception as e:
        print(json.dumps({"ok": False, "message": f"連線失敗：{e}"}, ensure_ascii=False, indent=2))
        return 0

    queue = load_queue()
    existing_ids = {x.get("id") for x in queue.get("items", [])} | known_archived_ids()
    new_items: list[dict] = []

    for iss in issues:
        if "pull_request" in iss:
            continue
        author = (iss.get("user") or {}).get("login", "").lower()
        if owner and author != owner:
            continue
        iss_labels = {l.get("name", "").lower() for l in iss.get("labels", [])}
        title = (iss.get("title") or "").strip()
        if label.lower() not in iss_labels and "[投遞]" not in title and iss_labels:
            continue
        item_id = f"gh-{iss['number']}"
        if item_id in existing_ids:
            continue
        body = (iss.get("body") or "").strip()
        combined = f"{title}\n{body}".strip()
        urls = URL_RE.findall(combined)
        item = {
            "id": item_id,
            "issue_number": iss["number"],
            "issue_url": iss.get("html_url", ""),
            "received_at": iss.get("created_at") or now_iso(),
            "source": "github-issue",
            "text": combined,
            "urls": urls,
            "status": "pending",
        }
        queue["items"].append(item)
        new_items.append(item)

    if new_items:
        save_queue(queue)

    pending_total = sum(1 for x in queue["items"] if x.get("status") == "pending")
    print(
        json.dumps(
            {
                "ok": True,
                "configured": True,
                "repo": repo,
                "pulled_count": len(new_items),
                "pending_total": pending_total,
                "new_items": new_items,
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


def cmd_mark_done(args: argparse.Namespace) -> int:
    ids = {x.strip() for x in args.ids.split(",") if x.strip()}
    queue = load_queue()
    remaining: list[dict] = []
    archived: list[dict] = []

    repo, _ = get_repo_and_label()
    token = load_token()

    for item in queue.get("items", []):
        if item.get("id") in ids:
            item["status"] = "done"
            item["processed_at"] = now_iso()
            archived.append(item)
            if repo and token and item.get("issue_number"):
                try:
                    gh_request(
                        f"https://api.github.com/repos/{repo}/issues/{item['issue_number']}",
                        token=token,
                        method="PATCH",
                        payload={"state": "closed"},
                    )
                except Exception:
                    pass
        else:
            remaining.append(item)

    if archived:
        ARCHIVE_DIR.mkdir(parents=True, exist_ok=True)
        month_file = ARCHIVE_DIR / f"{dt.date.today().strftime('%Y-%m')}.json"
        existing = []
        if month_file.exists():
            try:
                existing = json.loads(month_file.read_text(encoding="utf-8"))
            except Exception:
                existing = []
        existing.extend(archived)
        month_file.write_text(json.dumps(existing, ensure_ascii=False, indent=2), encoding="utf-8")

    queue["items"] = remaining
    save_queue(queue)
    print(
        json.dumps(
            {"ok": True, "archived_count": len(archived), "remaining_count": len(remaining)},
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Second Brain GitHub Issues Inbox Bridge")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("pull", help="拉取 GitHub Issues (inbox) 待處理項目")
    p_done = sub.add_parser("mark-done", help="將佇列項目封存為已完成")
    p_done.add_argument("--ids", required=True, help="以逗號分隔的項目 ID（例如 gh-1,gh-2）")

    args = parser.parse_args()
    return {"pull": cmd_pull, "mark-done": cmd_mark_done}[args.command](args)


if __name__ == "__main__":
    raise SystemExit(main())

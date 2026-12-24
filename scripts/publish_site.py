#!/usr/bin/env python3
r"""
Second Brain Build & GitHub Pages Publish Pipeline (零外部依賴)
依序執行：
  1. scripts/update_index.py  (更新 01_Knowledge/INDEX.md)
  2. scripts/sync_skills.py   (同步跨代理技能並更新 SKILLS_REGISTRY.md)
  3. scripts/build_site.py    (重新生成 docs/ 靜態網站資料)
  4. git add + commit + push  (若已綁定 GitHub remote origin 且未指定 --no-push)
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import subprocess
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"


def run_step(cmd: list[str], cwd: Path = ROOT) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, cwd=str(cwd), text=True, capture_output=True, encoding="utf-8", errors="replace")


def has_git_remote() -> bool:
    if not (ROOT / ".git").exists():
        return False
    res = run_step(["git", "remote", "get-url", "origin"])
    return res.returncode == 0 and bool(res.stdout.strip())


def main() -> int:
    parser = argparse.ArgumentParser(description="Build and publish Second Brain website to GitHub Pages")
    parser.add_argument("--no-push", action="store_true", help="僅更新本地索引、技能與網站，不執行 git push")
    parser.add_argument("--skip-top10", action="store_true", help="略過同步 GitHub Daily Top 10")
    parser.add_argument("--message", help="自訂 git commit 訊息")
    args = parser.parse_args()

    # 若已綁定遠端且允許連線，先拉回雲端（如 LINE -> GitHub Actions）新增的筆記與技能，避免推送衝突
    if not args.no_push and has_git_remote():
        pull_res = run_step(["git", "pull", "--rebase", "--autostash", "origin", "main"])
        if pull_res.returncode != 0 and "couldn't find remote ref" not in (pull_res.stderr or "").lower():
            print(f"[提醒] git pull --rebase 略過：{pull_res.stderr.strip()}", file=sys.stderr)

    if not args.skip_top10 and (SCRIPTS / "sync_github_top10.py").exists():
        t_res = run_step([sys.executable, str(SCRIPTS / "sync_github_top10.py"), "--soft-fail"])
        if t_res.stdout.strip():
            print(t_res.stdout.strip())
        if t_res.stderr.strip():
            print(t_res.stderr.strip(), file=sys.stderr)

    for script in ("update_index.py", "sync_skills.py", "build_site.py"):
        res = run_step([sys.executable, str(SCRIPTS / script)])
        if res.stdout.strip():
            print(res.stdout.strip())
        if res.returncode != 0:
            print(res.stderr.strip(), file=sys.stderr)
            return res.returncode

    if args.no_push:
        print(json.dumps({"ok": True, "pushed": False, "reason": "--no-push"}, ensure_ascii=False))
        return 0

    if not has_git_remote():
        print(
            json.dumps(
                {
                    "ok": True,
                    "pushed": False,
                    "message": "網站已建置完成（docs/index.html），但尚未設定 GitHub remote origin，略過自動推送。",
                },
                ensure_ascii=False,
            )
        )
        return 0

    run_step(["git", "add", "-A"])
    status = run_step(["git", "status", "--porcelain"])
    if not status.stdout.strip():
        print(json.dumps({"ok": True, "pushed": False, "message": "沒有新變更需要推送。"}, ensure_ascii=False))
        return 0

    tz = dt.timezone(dt.timedelta(hours=8))
    msg = args.message or f"chore(brain): update digest & site {dt.datetime.now(tz).strftime('%Y-%m-%d %H:%M')}"
    c_res = run_step(["git", "commit", "-m", msg])
    if c_res.returncode != 0:
        print(json.dumps({"ok": False, "stage": "commit", "error": c_res.stderr.strip()}, ensure_ascii=False))
        return 1

    p_res = run_step(["git", "push", "-u", "origin", "HEAD"])
    if p_res.returncode != 0:
        print(json.dumps({"ok": False, "stage": "push", "error": p_res.stderr.strip()}, ensure_ascii=False))
        return 1

    print(json.dumps({"ok": True, "pushed": True, "commit_message": msg}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

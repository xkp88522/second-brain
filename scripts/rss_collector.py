#!/usr/bin/env python3
"""
Second Brain RSS Collector (零外部依賴)
依 config/domains.json 並行抓取各領域精選媒體 RSS / Atom，
篩選近 N 小時內的最新候選文章，供第二大腦代理進行去重、篩選與網路交叉查核。
"""

from __future__ import annotations

import argparse
import concurrent.futures
import datetime as dt
import email.utils
import html
import json
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parent.parent
DOMAINS_PATH = ROOT / "config" / "domains.json"
TAG_RE = re.compile(r"<[^>]+>")


def strip_html(text: str, max_len: int = 240) -> str:
    cleaned = html.unescape(TAG_RE.sub(" ", text or ""))
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    if len(cleaned) > max_len:
        return cleaned[: max_len - 1] + "…"
    return cleaned


def parse_date(raw: str | None) -> dt.datetime | None:
    if not raw:
        return None
    raw = raw.strip()
    try:
        parsed = email.utils.parsedate_to_datetime(raw)
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=dt.timezone.utc)
        return parsed.astimezone(dt.timezone.utc)
    except Exception:
        pass
    try:
        iso = raw.replace("Z", "+00:00")
        parsed = dt.datetime.fromisoformat(iso)
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=dt.timezone.utc)
        return parsed.astimezone(dt.timezone.utc)
    except Exception:
        return None


def local_name(tag: str) -> str:
    return tag.split("}", 1)[-1] if "}" in tag else tag


def fetch_feed(domain_id: str, domain_name: str, feed: dict, timeout: int = 12) -> tuple[list[dict], str | None]:
    url = feed["url"]
    name = feed["name"]
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (compatible; SecondBrainRSS/1.0)",
            "Accept": "application/rss+xml, application/atom+xml, application/xml, text/xml;q=0.9, */*;q=0.8",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw_xml = resp.read()
        root = ET.fromstring(raw_xml)
    except Exception as e:
        return [], f"{name} ({url}): {e}"

    items: list[dict] = []
    root_tag = local_name(root.tag).lower()

    if root_tag == "feed":
        # Atom
        for entry in root.findall("./*"):
            if local_name(entry.tag).lower() != "entry":
                continue
            title = ""
            link = ""
            summary = ""
            pub_raw = None
            for child in entry:
                cname = local_name(child.tag).lower()
                if cname == "title" and child.text:
                    title = child.text.strip()
                elif cname == "link":
                    href = child.attrib.get("href", "").strip()
                    rel = child.attrib.get("rel", "alternate")
                    if href and (not link or rel == "alternate"):
                        link = href
                elif cname in ("summary", "content") and child.text and not summary:
                    summary = strip_html(child.text)
                elif cname in ("published", "updated") and child.text and not pub_raw:
                    pub_raw = child.text.strip()
            if title and link:
                pub_dt = parse_date(pub_raw)
                items.append(
                    {
                        "domain_id": domain_id,
                        "domain_name": domain_name,
                        "source": name,
                        "title": html.unescape(title),
                        "url": link,
                        "published": pub_dt.isoformat() if pub_dt else None,
                        "_ts": pub_dt.timestamp() if pub_dt else 0.0,
                        "snippet": summary,
                    }
                )
    else:
        # RSS 2.0 / RDF
        for item in root.iter():
            if local_name(item.tag).lower() != "item":
                continue
            title = ""
            link = ""
            summary = ""
            pub_raw = None
            for child in item:
                cname = local_name(child.tag).lower()
                if cname == "title" and child.text:
                    title = child.text.strip()
                elif cname == "link" and child.text:
                    link = child.text.strip()
                elif cname in ("description", "encoded") and child.text and not summary:
                    summary = strip_html(child.text)
                elif cname in ("pubdate", "date", "published") and child.text and not pub_raw:
                    pub_raw = child.text.strip()
            if title and link:
                pub_dt = parse_date(pub_raw)
                items.append(
                    {
                        "domain_id": domain_id,
                        "domain_name": domain_name,
                        "source": name,
                        "title": html.unescape(title),
                        "url": link,
                        "published": pub_dt.isoformat() if pub_dt else None,
                        "_ts": pub_dt.timestamp() if pub_dt else 0.0,
                        "snippet": summary,
                    }
                )
    return items, None


def main() -> int:
    parser = argparse.ArgumentParser(description="Second Brain RSS Collector")
    parser.add_argument("--hours", type=int, default=48, help="優先篩選近 N 小時內文章（預設 48）")
    parser.add_argument("--limit", type=int, default=4, help="每個領域最多輸出幾則候選（預設 4）")
    parser.add_argument("--domain", help="僅抓取指定領域 id（例如 ai-tech）")
    parser.add_argument("--format", choices=["json", "md"], default="json", help="輸出格式")
    args = parser.parse_args()

    cfg = json.loads(DOMAINS_PATH.read_text(encoding="utf-8"))
    domains = cfg.get("domains", [])
    if args.domain:
        domains = [d for d in domains if d["id"] == args.domain]

    cutoff = dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=args.hours)
    cutoff_ts = cutoff.timestamp()

    tasks = []
    for d in domains:
        for feed in d.get("rss_feeds", []):
            tasks.append((d["id"], d["name"], feed))

    by_domain: dict[str, list[dict]] = {d["id"]: [] for d in domains}
    errors: list[str] = []

    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        futs = [pool.submit(fetch_feed, did, dname, feed) for did, dname, feed in tasks]
        for fut in concurrent.futures.as_completed(futs):
            items, err = fut.result()
            if err:
                errors.append(err)
            for it in items:
                by_domain[it["domain_id"]].append(it)

    result_domains: list[dict] = []
    seen_urls: set[str] = set()

    for d in domains:
        raw_items = by_domain.get(d["id"], [])
        raw_items.sort(key=lambda x: x["_ts"], reverse=True)

        recent = [x for x in raw_items if x["_ts"] >= cutoff_ts]
        pool_items = recent if len(recent) >= args.limit else raw_items

        chosen: list[dict] = []
        for it in pool_items:
            if it["url"] in seen_urls:
                continue
            seen_urls.add(it["url"])
            clean = {k: v for k, v in it.items() if not k.startswith("_")}
            chosen.append(clean)
            if len(chosen) >= args.limit:
                break

        result_domains.append(
            {
                "id": d["id"],
                "name": d["name"],
                "folder": d["folder"],
                "candidates": chosen,
            }
        )

    if args.format == "json":
        print(
            json.dumps(
                {
                    "collected_at": dt.datetime.now(dt.timezone(dt.timedelta(hours=8))).isoformat(timespec="seconds"),
                    "hours_window": args.hours,
                    "domains": result_domains,
                    "feed_errors": errors,
                },
                ensure_ascii=False,
                indent=2,
            )
        )
    else:
        lines = [f"# RSS 候選清單（近 {args.hours} 小時）", ""]
        for d in result_domains:
            lines.append(f"## {d['name']} (`{d['folder']}`)")
            if not d["candidates"]:
                lines.append("- （無候選文章）")
            for c in d["candidates"]:
                pub = (c["published"] or "")[:10]
                lines.append(f"- [{c['title']}]({c['url']}) — *{c['source']}* ({pub})")
                if c["snippet"]:
                    lines.append(f"  > {c['snippet']}")
            lines.append("")
        if errors:
            lines.append("## 抓取失敗來源")
            for e in errors:
                lines.append(f"- {e}")
        print("\n".join(lines))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

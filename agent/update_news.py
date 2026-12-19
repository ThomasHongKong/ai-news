#!/usr/bin/env python3
"""Zero-dependency helper for the Daily Global Tech & Finance News Remote Agent.

Fetches Hong Kong Chinese RSS/Atom feeds, cleans HTML and broadcaster boilerplate,
deduplicates against `news.json`, refreshes the hourly digest/topics, and pushes
`news.json` directly via the GitHub Contents REST API (no local git required).
"""

from __future__ import annotations

import argparse
import base64
import email.utils
import html
import json
import os
import re
import sys
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

HK_TZ = timezone(timedelta(hours=8))
USER_AGENT = "HKHourlyPulseAgent/1.0 (+https://github.com/ThomasHongKong/ai-news)"
MAX_ITEMS = 40
MAX_NEW_PER_RUN = 12
DEFAULT_WINDOW_HOURS = 24
FALLBACK_WINDOW_HOURS = 48

FEEDS: list[dict[str, str]] = [
    {
        "source": "CNBC Finance",
        "category": "財經",
        "url": "https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id=10000664",
    },
    {
        "source": "CNBC Investing",
        "category": "財經",
        "url": "https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id=15839069",
    },
    {
        "source": "MarketWatch",
        "category": "財經",
        "url": "https://feeds.marketwatch.com/marketwatch/topstories/",
    },
    {
        "source": "BBC Business",
        "category": "財經",
        "url": "https://feeds.bbci.co.uk/news/business/rss.xml",
    },
    {"source": "TechCrunch", "category": "科技", "url": "https://techcrunch.com/feed/"},
    {"source": "The Verge", "category": "科技", "url": "https://www.theverge.com/rss/index.xml"},
    {"source": "Ars Technica", "category": "科技", "url": "https://feeds.arstechnica.com/arstechnica/index"},
    {"source": "Wired", "category": "科技", "url": "https://www.wired.com/feed/rss"},
]

BOILERPLATE_PATTERNS = [
    r"電台及電視台當值宣布員注意[：:]?\s*",
    r"請立即播出下列特別報告[，,、\s]*(?:並[^\n。：:]{0,20})?[：:]?\s*",
    r"請立即廣播下列特別報告[：:]?\s*",
    r"以下是.*?新聞稿[：:]?\s*",
    r"[—–\-－]{3,}",
]

TOPIC_KEYWORDS = [
    "AI", "人工智能", "OpenAI", "Google", "Apple", "Microsoft", "Meta", "Amazon",
    "Nvidia", "Tesla", "半導體", "晶片", "科技", "雲端", "網絡安全", "Crypto",
    "比特幣", "加密貨幣", "美股", "納指", "標普", "道指", "股市", "聯儲局", "Fed",
    "減息", "加息", "通脹", "債市", "原油", "黃金", "匯率", "美元", "財報",
    "併購", "IPO", "經濟", "關稅", "貿易",
]


def http_request(
    url: str,
    *,
    method: str = "GET",
    headers: dict[str, str] | None = None,
    data: bytes | None = None,
    timeout: int = 20,
) -> bytes:
    req_headers = {"User-Agent": USER_AGENT}
    if headers:
        req_headers.update(headers)
    req = urllib.request.Request(url, data=data, headers=req_headers, method=method)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def clean_text(raw: str) -> str:
    if not raw:
        return ""
    text = html.unescape(html.unescape(raw))
    text = re.sub(r"<script[^>]*>.*?</script>", " ", text, flags=re.S | re.I)
    text = re.sub(r"<style[^>]*>.*?</style>", " ", text, flags=re.S | re.I)
    text = re.sub(r"<[^>]+>", " ", text)
    for pattern in BOILERPLATE_PATTERNS:
        text = re.sub(pattern, " ", text)
    text = text.replace("\u3000", " ").replace("\xa0", " ")
    text = re.sub(r"\s+", " ", text).strip()
    return text.strip("「」\"' ")


def truncate_sentences(text: str, max_sentences: int = 2, max_chars: int = 160) -> str:
    text = clean_text(text)
    if not text:
        return ""
    parts = [p.strip() for p in re.split(r"(?<=[。！？!?])", text) if p.strip()]
    summary = "".join(parts[:max_sentences]).strip() or text
    if len(summary) > max_chars:
        summary = summary[: max_chars - 1].rstrip("，,、；; ") + "…"
    return summary


def parse_pub_date(raw: str | None, tz_fix: str | None = None) -> datetime | None:
    if not raw:
        return None
    raw = raw.strip()
    if tz_fix == "yahoo_utc_as_hkt":
        # Yahoo HK RSS emits UTC clock times mislabeled with +0800; interpret as UTC.
        raw = re.sub(r"\s*[+-]0800\s*$", " +0000", raw)
    try:
        dt = email.utils.parsedate_to_datetime(raw)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(HK_TZ)
    except Exception:
        pass
    for fmt in ("%Y-%m-%dT%H:%M:%S%z", "%Y-%m-%dT%H:%M:%SZ", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M"):
        try:
            dt = datetime.strptime(raw.replace("Z", "+0000"), fmt)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc if tz_fix == "yahoo_utc_as_hkt" else HK_TZ)
            return dt.astimezone(HK_TZ)
        except Exception:
            continue
    return None


def local_tag(tag: str) -> str:
    return tag.split("}", 1)[-1] if "}" in tag else tag


def parse_feed(xml_bytes: bytes, feed_meta: dict[str, str]) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    root = ET.fromstring(xml_bytes)
    for elem in root.iter():
        if local_tag(elem.tag) not in ("item", "entry"):
            continue
        title = link = description = pub_raw = ""
        for child in elem:
            ctag = local_tag(child.tag)
            ctext = (child.text or "").strip()
            if ctag == "title" and not title:
                title = clean_text(ctext)
            elif ctag == "link" and not link:
                link = child.attrib.get("href", "").strip() or ctext
            elif ctag in ("description", "summary", "content") and not description:
                description = ctext
            elif ctag in ("pubDate", "published", "updated", "date") and not pub_raw:
                pub_raw = ctext
        if not title or not link:
            continue
        dt = parse_pub_date(pub_raw, tz_fix=feed_meta.get("tz_fix"))
        items.append(
            {
                "dt": dt,
                "date": dt.strftime("%Y-%m-%d %H:%M") if dt else "",
                "title": title,
                "raw_summary": clean_text(description),
                "url": link,
                "source": feed_meta["source"],
                "category": feed_meta["category"],
            }
        )
    return items


def normalize_url(url: str) -> str:
    return url.strip().rstrip("/").lower()


def normalize_title(title: str) -> str:
    return re.sub(r"[\s\W_]+", "", title.lower())


def infer_category(source: str) -> str:
    if any(k in source.upper() for k in ("CNBC", "MARKETWATCH", "BBC", "FINANCE", "財經", "經濟")):
        return "財經"
    return "科技"


def extract_topics(items: list[dict[str, Any]], limit: int = 5) -> list[str]:
    counts: Counter[str] = Counter()
    for item in items[:15]:
        blob = f"{item.get('title', '')} {item.get('summary', '')}"
        for kw in TOPIC_KEYWORDS:
            if kw.lower() in blob.lower():
                counts[kw] += 1
    return [kw for kw, _ in counts.most_common(limit)]


def build_extractive_digest(items: list[dict[str, Any]]) -> str:
    top = items[:4]
    if not top:
        return "今日暫無新增全球科技及財經重點新聞。"
    highlights = "；".join(item["title"] for item in top)
    sources = len({item.get("source", "") for item in items[:12] if item.get("source")})
    return f"過去 24 小時共彙整來自 {sources} 個全球科技與財經來源的重點報道。焦點包括：{highlights}。"


def load_existing_local(path: Path) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    if not path.exists():
        return {}, []
    raw = json.loads(path.read_text(encoding="utf-8-sig"))
    if isinstance(raw, list):
        return {}, raw
    if isinstance(raw, dict):
        return raw, list(raw.get("items", []))
    return {}, []


def fetch_existing_github(repo: str, file_path: str, branch: str) -> tuple[str | None, list[dict[str, Any]]]:
    token = os.environ.get("GITHUB_TOKEN", "").strip()
    api_url = f"https://api.github.com/repos/{repo}/contents/{file_path}?ref={branch}"
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    try:
        data = json.loads(http_request(api_url, headers=headers).decode("utf-8"))
        sha = data.get("sha")
        decoded = base64.b64decode(data.get("content", "")).decode("utf-8-sig")
        raw = json.loads(decoded)
        if isinstance(raw, list):
            return sha, raw
        if isinstance(raw, dict):
            return sha, list(raw.get("items", []))
        return sha, []
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return None, []
        raise


def clean_existing_items(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    cleaned: list[dict[str, Any]] = []
    seen_urls: set[str] = set()
    seen_titles: set[str] = set()
    for item in items:
        url = str(item.get("url", "")).strip()
        title = clean_text(str(item.get("title", "")))
        if not url or not title:
            continue
        nu = normalize_url(url)
        nt = normalize_title(title)
        if nu in seen_urls or nt in seen_titles:
            continue
        seen_urls.add(nu)
        seen_titles.add(nt)
        cleaned.append(
            {
                "date": str(item.get("date", "")).strip(),
                "title": title,
                "summary": truncate_sentences(str(item.get("summary", ""))) or title,
                "url": url,
                "source": str(item.get("source", "")).strip(),
                "category": item.get("category") or infer_category(str(item.get("source", ""))),
            }
        )
    cleaned.sort(key=lambda x: x.get("date", ""), reverse=True)
    return cleaned[:MAX_ITEMS]


def push_via_github_api(repo: str, file_path: str, content_text: str, commit_message: str, branch: str, sha: str | None) -> None:
    token = os.environ.get("GITHUB_TOKEN", "").strip()
    if not token:
        raise RuntimeError("GITHUB_TOKEN is required for --push-api")
    api_url = f"https://api.github.com/repos/{repo}/contents/{file_path}"
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "Content-Type": "application/json",
    }
    payload: dict[str, Any] = {
        "message": commit_message,
        "content": base64.b64encode(content_text.encode("utf-8")).decode("ascii"),
        "branch": branch,
    }
    if sha:
        payload["sha"] = sha
    resp = json.loads(
        http_request(api_url, method="PUT", headers=headers, data=json.dumps(payload).encode("utf-8"), timeout=30).decode("utf-8")
    )
    commit_sha = resp.get("commit", {}).get("sha", "")[:7]
    print(f"[ok] Pushed {file_path} via GitHub API (commit {commit_sha}): {commit_message}")


def fetch_recent_candidates(now_hkt: datetime, window_hours: int) -> list[dict[str, Any]]:
    cutoff = now_hkt - timedelta(hours=window_hours)
    candidates: list[dict[str, Any]] = []
    for feed in FEEDS:
        try:
            parsed = parse_feed(http_request(feed["url"], timeout=20), feed)
            kept = [item for item in parsed if item["dt"] is None or item["dt"] >= cutoff]
            print(f"[feed] {feed['source']}: {len(parsed)} total, {len(kept)} within {window_hours}h")
            candidates.extend(kept)
        except Exception as exc:
            print(f"[warn] Failed to fetch {feed['source']} ({feed['url']}): {exc}", file=sys.stderr)
    return candidates


def main() -> int:
    parser = argparse.ArgumentParser(description="Daily global tech and finance news Remote Agent helper")
    parser.add_argument("--output", default="news.json", help="Path to news.json")
    parser.add_argument("--window-hours", type=int, default=DEFAULT_WINDOW_HOURS, help="Primary lookback window in hours")
    parser.add_argument("--push-api", action="store_true", help="Read and push news.json directly via GitHub Contents REST API")
    parser.add_argument("--repo", default=os.environ.get("GITHUB_REPOSITORY", "ThomasHongKong/ai-news"), help="GitHub repo (owner/name)")
    parser.add_argument("--branch", default=os.environ.get("GITHUB_REF_NAME", "main"), help="Target branch for API push")
    parser.add_argument("--clean-existing", action="store_true", help="Clean existing items and rebuild digest without fetching feeds")
    parser.add_argument("--dry-run", action="store_true", help="Preview changes without writing or pushing")
    args = parser.parse_args()

    output_path = Path(args.output)
    now_hkt = datetime.now(HK_TZ)
    timestamp_str = now_hkt.strftime("%Y-%m-%d %H:%M")

    sha: str | None = None
    if args.push_api and not args.clean_existing:
        sha, raw_existing = fetch_existing_github(args.repo, str(args.output).replace("\\", "/"), args.branch)
    else:
        _, raw_existing = load_existing_local(output_path)

    existing_items = clean_existing_items(raw_existing)

    new_items: list[dict[str, Any]] = []
    if not args.clean_existing:
        seen_urls = {normalize_url(i["url"]) for i in existing_items}
        seen_titles = {normalize_title(i["title"]) for i in existing_items}
        candidates = fetch_recent_candidates(now_hkt, args.window_hours)
        if not candidates and not existing_items:
            candidates = fetch_recent_candidates(now_hkt, FALLBACK_WINDOW_HOURS)
        candidates.sort(key=lambda x: x.get("date", ""), reverse=True)
        for item in candidates:
            nu = normalize_url(item["url"])
            nt = normalize_title(item["title"])
            if nu in seen_urls or nt in seen_titles:
                continue
            seen_urls.add(nu)
            seen_titles.add(nt)
            new_items.append(
                {
                    "date": item["date"] or timestamp_str,
                    "title": item["title"],
                    "summary": truncate_sentences(item["raw_summary"]) or item["title"],
                    "url": item["url"],
                    "source": item["source"],
                    "category": item["category"],
                }
            )
            if len(new_items) >= MAX_NEW_PER_RUN:
                break
        if not new_items:
            print("[info] No new stories found. No commit needed.")
            return 0

    final_items = sorted(new_items + existing_items, key=lambda x: x.get("date", ""), reverse=True)[:MAX_ITEMS]
    payload = {
        "updated_at": timestamp_str,
        "timezone": "Asia/Hong_Kong",
        "summarizer": "Antigravity Remote Agent",
        "digest": build_extractive_digest(final_items),
        "topics": extract_topics(final_items),
        "items": final_items,
    }
    content_text = json.dumps(payload, ensure_ascii=False, indent=2) + "\n"

    if args.dry_run:
        print(f"[dry-run] Would write {len(final_items)} items ({len(new_items)} new).")
        return 0

    if args.push_api:
        commit_msg = f"Update global tech and finance news {timestamp_str}"
        push_via_github_api(args.repo, str(args.output).replace("\\", "/"), content_text, commit_msg, args.branch, sha)
    else:
        output_path.write_text(content_text, encoding="utf-8")
        print(f"[ok] Wrote {output_path} ({len(final_items)} total, {len(new_items)} new).")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

# Hourly Global Tech & Financial News Update Instructions (Remote Agent)

This is the dedicated Markdown instruction file executed every hour by **Antigravity Automation** using a **Remote Agent** (no local PC required).

## Goal

Collect recent **global technology and financial news** from the last 1–2 hours, produce concise Traditional Chinese summaries and an hourly executive digest, merge into `news.json` (keeping the latest 40 items), and push updates directly to **GitHub Pages** via the **GitHub Contents REST API**.

## Target Repository

- **Owner / Repo**: `ThomasHongKong/ai-news`
- **Branch**: `main`
- **File**: `news.json`
- **Timezone**: `Asia/Hong_Kong` (HKT, UTC+8)

## Required Environment / Credentials

- `GITHUB_TOKEN`: GitHub personal access token (or installation token) with **Contents: Read and write** permission on `ThomasHongKong/ai-news`.

> No local filesystem checkout or local PC is required. Read and write `news.json` directly through the GitHub REST API.

## Step-by-Step Procedure

1. **Read existing `news.json` and `sha` from the GitHub REST API**
   - Send `GET https://api.github.com/repos/ThomasHongKong/ai-news/contents/news.json?ref=main` with headers:
     - `Authorization: Bearer $GITHUB_TOKEN`
     - `Accept: application/vnd.github+json`
     - `X-GitHub-Api-Version: 2022-11-28`
   - Base64-decode the `content` field as UTF-8 JSON and store the `sha` string for Step 6.
   - Support both the enriched schema (`{ updated_at, timezone, summarizer, digest, topics, items }`) and the legacy array format (`[...]`).
   - If the response is `404`, start with an empty item list and omit `sha` when creating the file.

2. **Fetch recent global tech & financial RSS/Atom feeds (last 1–2 hours)**
   - **Global Finance (`財經`)**
     - CNBC Finance: `https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id=10000664`
     - CNBC Investing: `https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id=15839069`
     - MarketWatch Top Stories: `https://feeds.marketwatch.com/marketwatch/topstories/`
     - BBC Business: `https://feeds.bbci.co.uk/news/business/rss.xml`
   - **Global Tech (`科技`)**
     - TechCrunch: `https://techcrunch.com/feed/`
     - The Verge: `https://www.theverge.com/rss/index.xml`
     - Ars Technica: `https://feeds.arstechnica.com/arstechnica/index`
     - Wired: `https://www.wired.com/feed/rss`

3. **Clean & Deduplicate**
   - Strip HTML tags, decode HTML entities, and remove boilerplate promo text.
   - Convert all publication timestamps accurately to `Asia/Hong_Kong` (HKT, UTC+8).
   - Skip duplicates already in `news.json` by normalized `url` or `title`.
   - Select up to **12** of the most important new global tech and financial stories (aim for a balanced mix of `科技` and `財經`).
   - **If there are zero new stories, stop and make no commit.**

4. **Summarize in Traditional Chinese (Hong Kong phrasing)**
   - For each new story, produce:
     - `date`: `"YYYY-MM-DD HH:MM"` (`Asia/Hong_Kong`)
     - `title`: concise Traditional Chinese headline
     - `summary`: 2 concise Traditional Chinese sentences summarizing the key facts
     - `url`: direct article link from the feed
     - `source`: publication name (e.g., `CNBC Finance`, `MarketWatch`, `BBC Business`, `TechCrunch`, `The Verge`, `Ars Technica`, `Wired`)
     - `category`: `科技` or `財經`
   - Refresh the top-level fields:
     - `updated_at`: current `"YYYY-MM-DD HH:MM"` (`Asia/Hong_Kong`)
     - `timezone`: `"Asia/Hong_Kong"`
     - `summarizer`: `"Antigravity Remote Agent"`
     - `digest`: 2–3 sentence Traditional Chinese executive briefing of the past hour's top global tech & financial stories
     - `topics`: 3–5 concise Traditional Chinese topic tags

5. **Merge, Sort, Trim & Validate**
   - Merge new stories with existing `items`, sort newest first by `date`, and keep only the latest **40** items.
   - Verify the serialized JSON is valid UTF-8 (no BOM) and follows the schema above.

6. **Push Update via GitHub Contents REST API**
   - Base64-encode the validated UTF-8 JSON content (no line breaks).
   - Send `PUT https://api.github.com/repos/ThomasHongKong/ai-news/contents/news.json` with headers:
     - `Authorization: Bearer $GITHUB_TOKEN`
     - `Accept: application/vnd.github+json`
     - `X-GitHub-Api-Version: 2022-11-28`
     - `Content-Type: application/json`
   - JSON request body:
     ```json
     {
       "message": "Update global tech and finance news YYYY-MM-DD HH:MM",
       "content": "<base64-encoded UTF-8 news.json>",
       "sha": "<current file sha from Step 1>",
       "branch": "main"
     }
     ```
   - Verify HTTP `200` (updated) or `201` (created) and report the resulting commit SHA and number of new stories added.

## Optional Zero-Dependency Helper (When Running in a Remote Container)

If the Remote Agent environment has Python 3, it may invoke `agent/update_news.py --push-api`:

```bash
python3 agent/update_news.py --push-api --repo ThomasHongKong/ai-news --branch main
```

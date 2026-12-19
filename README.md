# 香港即時新聞 · HK Hourly Pulse

An agent-based static website hosted on **GitHub Pages** that summarizes hourly Hong Kong Chinese news and automatically pushes updates every hour via the **GitHub Contents REST API**.

The entire workflow runs via **Antigravity Automation** using a **Remote Agent** (no local PC required) executing the dedicated Markdown instruction file [`UPDATE_HK_NEWS.md`](UPDATE_HK_NEWS.md).

## Architecture

```
Antigravity Automation (Remote Agent · CRON_TZ=Asia/Hong_Kong 0 * * * *)
        │
        ▼ executes
UPDATE_HK_NEWS.md                     ← Dedicated Markdown instruction file
        │
        ├── GET  /repos/ThomasHongKong/ai-news/contents/news.json
        ├── Fetch 7 HK Chinese RSS feeds + clean + deduplicate + summarize
        └── PUT  /repos/ThomasHongKong/ai-news/contents/news.json
        │
        ▼ auto-deploys
GitHub Pages (`index.html`, `styles.css`, `app.js`, `news.json`)
```

### Files

- `UPDATE_HK_NEWS.md` — Dedicated Markdown instruction file executed every hour by the Remote Agent.
- `index.html` / `styles.css` / `app.js` — Zero-build responsive Traditional Chinese dashboard (light/dark mode, hourly digest card, topic tags, source filter pills, instant search, 15-minute client auto-refresh).
- `news.json` — Structured data store (`updated_at`, `timezone`, `summarizer`, `digest`, `topics`, `items`).
- `agent/update_news.py` — Optional zero-dependency Python 3 helper script for RSS fetching, cleaning, deduplication, JSON validation, and GitHub REST API pushing.

## Setup

### 1. Enable GitHub Pages
1. Commit and push these files to the `main` branch of `ThomasHongKong/ai-news`.
2. In **Settings → Pages**, set **Source** to **Deploy from a branch** → `main` / `/ (root)`.

### 2. Configure Antigravity Remote Agent Automation
Create an hourly **Remote Agent** automation in Antigravity with:
- **Name**: `Hourly Hong Kong News Update`
- **Schedule**: `CRON_TZ=Asia/Hong_Kong 0 * * * *` (top of every hour, Hong Kong time)
- **Repository**: `ThomasHongKong/ai-news` (branch `main`)
- **Required Secret / Token**: `GITHUB_TOKEN` with **Contents: Read and write** permission on `ThomasHongKong/ai-news`
- **Prompt / Instructions**:
  > Read and execute the full procedure in `UPDATE_HK_NEWS.md` from `ThomasHongKong/ai-news` (`main` branch). Read `news.json` and its `sha` via the GitHub REST API, fetch Hong Kong Chinese news from the last 1–2 hours, clean and deduplicate, summarize up to 12 new stories in 2 concise Traditional Chinese sentences each, refresh the hourly `digest` and `topics`, validate UTF-8 JSON, and push `news.json` via `PUT /repos/ThomasHongKong/ai-news/contents/news.json` if new stories were added.

### 3. Verify Delivery
- Open the **Automations** dashboard and click **Run Now** once to verify the Remote Agent reads `UPDATE_HK_NEWS.md`, summarizes stories, and pushes a commit via the GitHub REST API.
- Check the GitHub Pages site after deployment completes; the **最後更新** timestamp and **本小時焦點摘要** card will reflect the latest run.

## Local Testing (Optional)

```bash
# Clean/migrate existing news.json and rebuild digest
python3 agent/update_news.py --clean-existing

# Preview fetched stories without writing or pushing
python3 agent/update_news.py --dry-run

# Push directly via GitHub Contents REST API (requires GITHUB_TOKEN)
python3 agent/update_news.py --push-api --repo ThomasHongKong/ai-news --branch main
```

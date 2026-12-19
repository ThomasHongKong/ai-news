# 香港即時新聞 · HK Hourly Pulse

An agent-based static website hosted on **GitHub Pages** that summarizes hourly **Hong Kong Chinese news** and automatically pushes updates every hour via the **GitHub Contents REST API**.

The entire workflow runs via **Antigravity Automation** using a **Remote Agent** (no local PC required) executing the dedicated Markdown instruction file [`UPDATE_HK_NEWS.md`](UPDATE_HK_NEWS.md).

## Sources

- RTHK 即時本地新聞 (`港聞`)
- RTHK 即時財經新聞 (`財經`)
- RTHK 即時大中華新聞 (`大中華`)
- RTHK 即時國際新聞 (`國際`)
- Yahoo 香港新聞 (`港聞`, with UTC-to-HKT timestamp fix)
- 香港政府新聞公報 (`政務`)
- UNWIRE.HK (`科技`)

## Architecture

```
Antigravity Automation (Remote Agent · CRON_TZ=Asia/Hong_Kong 0 * * * *)
        │
        ▼ executes
UPDATE_HK_NEWS.md                     ← Dedicated Markdown instruction file
        │
        ├── GET  /repos/ThomasHongKong/ai-news/contents/news.json
        ├── Fetch 7 HK Chinese RSS feeds (last 1–2h) + clean + deduplicate + summarize
        └── PUT  /repos/ThomasHongKong/ai-news/contents/news.json
        │
        ▼ auto-deploys
GitHub Pages (`index.html`, `styles.css`, `app.js`, `news.json`)
```

## Setup

1. Commit and push these files to the `main` branch of `ThomasHongKong/ai-news`.
2. In **Settings → Pages**, deploy from branch `main` / `/ (root)`.
3. Ensure your Antigravity Remote Agent Automation runs hourly (`CRON_TZ=Asia/Hong_Kong 0 * * * *`), executes `UPDATE_HK_NEWS.md`, and has `GITHUB_TOKEN` (`Contents: Read and write`).

## Local Testing (Optional)

```bash
# Preview fetched stories without writing or pushing
python3 agent/update_news.py --dry-run

# Push directly via GitHub Contents REST API (requires GITHUB_TOKEN)
python3 agent/update_news.py --push-api --repo ThomasHongKong/ai-news --branch main
```

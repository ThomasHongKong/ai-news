# 全球科技與財經每日新聞 · Global Tech & Finance Daily

An agent-based static website hosted on **GitHub Pages** that summarizes daily **global technology and financial news** (in Traditional Chinese) and automatically pushes updates once a day via the **GitHub Contents REST API**.

The entire workflow runs via **Antigravity Automation** using a **Remote Agent** (no local PC required) executing the dedicated Markdown instruction file [`UPDATE_HK_NEWS.md`](UPDATE_HK_NEWS.md).

## Sources

### Global Finance (`財經`)
- CNBC Finance
- CNBC Investing
- MarketWatch Top Stories
- BBC Business

### Global Tech (`科技`)
- TechCrunch
- The Verge
- Ars Technica
- Wired

## Architecture

```
Antigravity Automation (Remote Agent · Daily, e.g. CRON_TZ=Asia/Hong_Kong 0 8 * * *)
        │
        ▼ executes
UPDATE_HK_NEWS.md                     ← Dedicated Markdown instruction file
        │
        ├── GET  /repos/ThomasHongKong/ai-news/contents/news.json
        ├── Fetch 8 global tech & finance RSS feeds (last 24h) + clean + deduplicate + summarize
        └── PUT  /repos/ThomasHongKong/ai-news/contents/news.json
        │
        ▼ auto-deploys
GitHub Pages (`index.html`, `styles.css`, `app.js`, `news.json`)
```

## Setup

1. Commit and push these files to the `main` branch of `ThomasHongKong/ai-news`.
2. In **Settings → Pages**, deploy from branch `main` / `/ (root)`.
3. Update your Antigravity Remote Agent Automation schedule from **hourly** to **daily** (e.g., `CRON_TZ=Asia/Hong_Kong 0 8 * * *`). It continues executing `UPDATE_HK_NEWS.md` with `GITHUB_TOKEN` (`Contents: Read and write`).

## Local Testing (Optional)

```bash
# Preview fetched stories without writing or pushing
python3 agent/update_news.py --dry-run

# Push directly via GitHub Contents REST API (requires GITHUB_TOKEN)
python3 agent/update_news.py --push-api --repo ThomasHongKong/ai-news --branch main
```

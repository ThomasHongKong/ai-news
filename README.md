# 全球科技與財經即時新聞 · Global Tech & Finance Pulse

An agent-based static website hosted on **GitHub Pages** that summarizes hourly **global technology and financial news** (in Traditional Chinese) and automatically pushes updates every hour via the **GitHub Contents REST API**.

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
Antigravity Automation (Remote Agent · CRON_TZ=Asia/Hong_Kong 0 * * * *)
        │
        ▼ executes
UPDATE_HK_NEWS.md                     ← Dedicated Markdown instruction file
        │
        ├── GET  /repos/ThomasHongKong/ai-news/contents/news.json
        ├── Fetch 8 global tech & finance RSS feeds + clean + deduplicate + summarize
        └── PUT  /repos/ThomasHongKong/ai-news/contents/news.json
        │
        ▼ auto-deploys
GitHub Pages (`index.html`, `styles.css`, `app.js`, `news.json`)
```

## Setup

1. Commit and push these files to the `main` branch of `ThomasHongKong/ai-news`.
2. In **Settings → Pages**, deploy from branch `main` / `/ (root)`.
3. Ensure your Antigravity Remote Agent Automation executes `UPDATE_HK_NEWS.md` hourly (`CRON_TZ=Asia/Hong_Kong 0 * * * *`) with `GITHUB_TOKEN` (`Contents: Read and write`).

## Local Testing (Optional)

```bash
# Preview fetched stories without writing or pushing
python3 agent/update_news.py --dry-run

# Push directly via GitHub Contents REST API (requires GITHUB_TOKEN)
python3 agent/update_news.py --push-api --repo ThomasHongKong/ai-news --branch main
```

# Daily Hong Kong AI News Update

1. Fetch items published in the last 24 hours from these Hong Kong RSS/Atom feeds:
   - SCMP Hong Kong: https://www.scmp.com/rss/2/feed
   - SCMP Tech: https://www.scmp.com/rss/36/feed
   - RTHK Local News (EN): https://rthk.hk/rthk/news/rss/e_expressnews_elocal.xml
   - RTHK Finance News (EN): https://rthk.hk/rthk/news/rss/e_expressnews_efinance.xml
   - Hong Kong Free Press: https://www.hongkongfp.com/feed/
   - HKSAR Gov Press Releases (EN): https://www.info.gov.hk/gia/rss/general_en.xml
   - UNWIRE.HK: https://feeds.feedburner.com/unwirelife/
2. Read the existing `news.json`.
3. Filter strictly for **AI news in Hong Kong only** (AI policy, research, startups, adoption, events, or regulation in Hong Kong—exclude non-Hong Kong AI stories and non-AI Hong Kong news). Pick up to 8 of the most important stories from the last 24 hours (skip duplicates already in `news.json` by `url` or `title`).
4. For each new story, add an object with:
   - `date`: "YYYY-MM-DD" (Asia/Hong_Kong)
   - `title`: concise headline
   - `summary`: 2-sentence plain-English summary (or Traditional Chinese if you prefer)
   - `url`: direct article link from the feed
   - `source`: publication name
5. Sort newest first and keep only the latest 40 items in `news.json`.
6. Verify `news.json` is valid JSON.
7. If new items were added, commit with `Update Hong Kong AI news YYYY-MM-DD` and push to the default branch. Otherwise make no commit.
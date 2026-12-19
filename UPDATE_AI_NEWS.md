# Hourly Hong Kong Chinese News Update

1. Fetch items published in the last 1–2 hours from these Hong Kong Chinese RSS/Atom feeds:
   - RTHK 即時本地新聞: https://rthk.hk/rthk/news/rss/c_expressnews_clocal.xml
   - RTHK 即時財經新聞: https://rthk.hk/rthk/news/rss/c_expressnews_cfinance.xml
   - 明報即時港聞: https://news.mingpao.com/rss/ins/s00001.xml
   - 明報即時經濟: https://news.mingpao.com/rss/ins/s00002.xml
   - Yahoo 香港新聞 (港聞): https://hk.news.yahoo.com/rss/hong-kong
   - 香港政府新聞公報 (繁體中文): https://www.info.gov.hk/gia/rss/general_zh.xml
   - UNWIRE.HK: https://feeds.feedburner.com/unwirelife/
2. Read the existing `news.json`.
3. Pick up to 8 of the most important recent Chinese news stories in Hong Kong (skip duplicates already in `news.json` by `url` or `title`).
4. For each new story, add an object with:
   - `date`: "YYYY-MM-DD HH:MM" (Asia/Hong_Kong)
   - `title`: concise Traditional Chinese headline
   - `summary`: 2-sentence Traditional Chinese summary
   - `url`: direct article link from the feed
   - `source`: publication name
5. Sort newest first and keep only the latest 40 items in `news.json`.
6. Verify `news.json` is valid JSON.
7. If new items were added, commit with `Update Hong Kong Chinese news YYYY-MM-DD HH:MM` (Asia/Hong_Kong) and push to the default branch. Otherwise make no commit.
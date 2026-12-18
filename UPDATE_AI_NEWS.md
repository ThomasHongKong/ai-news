# Daily Chinese AI News Update

1. Fetch items published in the last 24 hours from these Chinese AI & tech RSS/Atom feeds:
   - 機器之心 (JiQizhixin): https://www.jiqizhixin.com/rss
   - 量子位 (QbitAI): https://www.qbitai.com/feed
   - 36Kr (36氪): https://36kr.com/feed
   - InfoQ China: https://www.infoq.cn/feed
   - TechNews 科技新報: https://technews.tw/feed/
   - iThome: https://www.ithome.com.tw/rss.xml
   - UNWIRE.HK: https://feeds.feedburner.com/unwirelife/
2. Read the existing `news.json`.
3. Pick up to 8 of the most important AI stories from the last 24 hours (skip non-AI articles and duplicates already in `news.json` by `url` or `title`).
4. For each new story, add an object with:
   - `date`: "YYYY-MM-DD" (Asia/Hong_Kong)
   - `title`: concise Chinese headline
   - `summary`: 2-sentence Chinese summary (Traditional Chinese preferred, or Simplified Chinese)
   - `url`: direct article link from the feed
   - `source`: publication name
5. Sort newest first and keep only the latest 40 items in `news.json`.
6. Verify `news.json` is valid JSON.
7. If new items were added, commit with `Update Chinese AI news YYYY-MM-DD` and push to the default branch. Otherwise make no commit.
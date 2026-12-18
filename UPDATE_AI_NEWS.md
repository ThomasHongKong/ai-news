# Daily AI News Update

1. Fetch items published in the last 24 hours from these RSS/Atom feeds:
   - OpenAI News: https://openai.com/news/rss.xml
   - Google AI Blog: https://blog.google/innovation-and-ai/technology/ai/rss/
   - Hugging Face Blog: https://huggingface.co/blog/feed.xml
   - The Verge AI: https://www.theverge.com/rss/ai-artificial-intelligence/index.xml
   - MIT Technology Review AI: https://www.technologyreview.com/topic/artificial-intelligence/feed/
   - MarkTechPost: https://www.marktechpost.com/feed/
2. Read the existing `news.json`.
3. Pick up to 8 of the most important AI stories from the last 24 hours (skip duplicates already in `news.json` by `url` or `title`).
4. For each new story, add an object with:
   - `date`: "YYYY-MM-DD" (Asia/Hong_Kong)
   - `title`: concise headline
   - `summary`: 2-sentence plain-English summary (or Traditional Chinese if you prefer)
   - `url`: direct article link from the feed
   - `source`: publication name
5. Sort newest first and keep only the latest 40 items in `news.json`.
6. Verify `news.json` is valid JSON.
7. If new items were added, commit with `Update AI news YYYY-MM-DD` and push to the default branch. Otherwise make no commit.
# Daily Hong Kong AI Job Vacancies Update

1. Search and fetch newly posted AI-related job vacancies in Hong Kong (published in the last 24–48 hours) from Hong Kong job sources, such as:
   - HKSTP Talent Pool / Open Data: https://talentapi.hkstp.org/
   - JobsDB HK (AI / Machine Learning / Data Science in Hong Kong): https://hk.jobsdb.com/
   - Indeed HK (AI / Machine Learning in Hong Kong): https://hk.indeed.com/
   - CTgoodjobs (AI / IT in Hong Kong): https://www.ctgoodjobs.hk/
   - Cyberport Careers / Startups: https://www.cyberport.hk/
   - HKSAR Government / data.gov.hk job vacancy datasets
2. Read the existing `news.json`.
3. Filter strictly for **AI-related job vacancies in Hong Kong only** (e.g., AI Engineer, Machine Learning Engineer, GenAI / LLM Engineer, Data Scientist, AI Research Scientist, MLOps, AI Product Manager, or roles with core AI/ML responsibilities based in Hong Kong—exclude non-Hong Kong roles and general IT roles without AI focus). Pick up to 8 of the most relevant new vacancies (skip duplicates already in `news.json` by `url` or `title`).
4. For each new job vacancy, add an object with:
   - `date`: "YYYY-MM-DD" (Asia/Hong_Kong)
   - `title`: concise job title and company name (e.g., "AI Engineer — Company")
   - `summary`: 2-sentence plain-English summary (or Traditional Chinese if you prefer) covering key responsibilities, required skills, and Hong Kong location/work arrangement
   - `url`: direct job posting link
   - `source`: job board or employer name
5. Sort newest first and keep only the latest 40 items in `news.json`.
6. Verify `news.json` is valid JSON.
7. If new items were added, commit with `Update Hong Kong AI jobs YYYY-MM-DD` and push to the default branch. Otherwise make no commit.
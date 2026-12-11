# Session 142 - Flagged for Later

## More Job Sources (Deferred)

**Status:** FLAGGED - not urgent for demo

**Reason for deferral:**
- Remotive, Arbeitnow, Himalayas are 90% US/Europe remote jobs
- Target audience: Indian college students (Rs 4-8 LPA placement)
- Current 1,826 India-focused jobs (Adzuna + Naukri + JSearch + Techmap) are the right fit
- Adding US remote jobs would dilute the pitch ("1,800 India jobs" > "3,000 global jobs")

**When to revisit:**
- After the demo (if TPOs specifically ask for more job sources)
- Or when expanding to international college market (US/UK/AU colleges)
- Or when building a separate "Remote Jobs for Indian Students" product line

**What to add when revisited:**

### 1. Remotive (Free, no auth)
- URL: https://remotive.com/api/remote-jobs
- Params: category, search, limit
- Filter: country=IN or location contains "India"
- Expected: ~200-400 India-relevant jobs

### 2. Arbeitnow (Free, no auth, DE-focused)
- URL: https://www.arbeitnow.com/api/job-board-api
- Params: page, per_page
- Filter: location contains "India"
- Expected: ~50-100 India-relevant jobs (low yield)

### 3. Himalayas (Free tier available)
- URL: https://himalayas.app/jobs/api
- Params: limit, offset
- Filter: location contains "India" or "Remote (India)"
- Expected: ~300-500 India-relevant jobs

### 4. Additional India-specific sources:
- Foundit (Monster India) - paid API
- Indeed India - via RapidAPI (paid)
- Shine.com - scraping (careful with ToS)
- TimesJobs - public API possible
- Instahyre - India-focused, paid

**Expected outcome if revisited:**
- 1,826 -> 2,500-3,000 India jobs
- But only if sources return genuinely India-located jobs

**Code location:**
- Add new fetchers to job_aggregator_engine.py
- Follow the pattern of AdzunaClient, JSearchClient
- Add to refresh_all_sources list
- Run refresh_all_sources once to test

**Current job count:** 1,826 verified India jobs (strong for demo)

**Session 142 status:** CLOSED (flagged)

**Next session when revisited:** Session 145 (after demo)
"""
Multi-Source Job Aggregator - Session 120
Pulls jobs from Adzuna and future sources.
"""
import os
import json
import logging
import requests
import psycopg2
from database import db

logger = logging.getLogger("charvakit.job_aggregator")


class AdzunaClient:
    """Free Adzuna API ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â India coverage."""
    
    BASE_URL = "https://api.adzuna.com/v1/api/jobs/in/search/1"
    
    def __init__(self):
        self.app_id = os.getenv("ADZUNA_APP_ID", "")
        self.app_key = os.getenv("ADZUNA_APP_KEY", "")
    
    def is_configured(self) -> bool:
        return bool(self.app_id and self.app_key)
    
    def fetch_jobs(self, keyword: str = "software engineer", limit: int = 250) -> list:
        if not self.is_configured():
            logger.warning("[adzuna] Not configured - missing ADZUNA_APP_ID or ADZUNA_APP_KEY")
            return []

        all_jobs = []
        max_pages = min(5, (limit + 49) // 50)  # ceil(limit/50), capped at 5 pages

        for page in range(1, max_pages + 1):
            url = f"https://api.adzuna.com/v1/api/jobs/in/search/{page}"
            params = {
                "app_id": self.app_id,
                "app_key": self.app_key,
                "results_per_page": 50,
                "what": keyword,
                "content-type": "application/json"
            }
            try:
                resp = requests.get(url, params=params, timeout=30)
                if resp.status_code != 200:
                    logger.error(f"[adzuna] page {page} API error {resp.status_code}: {resp.text[:200]}")
                    break
                jobs = resp.json().get("results", [])
                if not jobs:
                    break
                all_jobs.extend(jobs)
                logger.info(f"[adzuna] page {page}: fetched {len(jobs)} (total {len(all_jobs)})")
                if len(all_jobs) >= limit:
                    break
            except Exception as e:
                logger.error(f"[adzuna] page {page} fetch failed: {e}")
                break

        return all_jobs[:limit]


class JobAggregatorEngine:
    def __init__(self):
        self.adzuna = AdzunaClient()
        # Session 131: Naukri + LinkedIn clients (defined at bottom of file)
        # Lazy-loaded because NaukriClient/LinkedInClient are defined after this class
        self._naukri = None
        self._linkedin = None

    @property
    def naukri(self):
        if self._naukri is None:
            # NaukriClient is defined at module bottom ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â use globals()
            self._naukri = globals()["NaukriClient"]()
        return self._naukri

    @property
    def linkedin(self):
        if self._linkedin is None:
            self._linkedin = globals()["LinkedInClient"]()
        return self._linkedin
    
    def sync_adzuna(self, keyword: str = "software engineer", limit: int = 250) -> dict:
        """Fetch jobs from Adzuna and insert into charvak_jobs."""
        if not self.adzuna.is_configured():
            return {"status": "error", "message": "Adzuna not configured"}
        
        raw_jobs = self.adzuna.fetch_jobs(keyword=keyword, limit=limit)
        if not raw_jobs:
            return {"status": "error", "message": "No jobs fetched from Adzuna"}
        
        conn = db.get_connection()
        cur = conn.cursor()
        inserted = 0
        skipped = 0
        
        try:
            for job in raw_jobs:
                external_id = str(job.get("id", ""))
                job_id = f"JOB-ADZUNA-{external_id[:12]}"
                title = (job.get("title") or "").strip()
                company = (job.get("company", {}).get("display_name") or "").strip()
                location = (job.get("location", {}).get("display_name") or "India").strip()
                description = (job.get("description") or "")[:5000]
                posted = job.get("created", "")
                salary_min = job.get("salary_min")
                salary_max = job.get("salary_max")
                
                if not title or not company:
                    skipped += 1
                    continue
                
                if salary_min and salary_max:
                    salary = f"Rs {int(salary_min):,} - Rs {int(salary_max):,}"
                elif salary_min:
                    salary = f"Rs {int(salary_min):,}+"
                else:
                    salary = None
                
                try:
                    cur.execute("""
                        INSERT INTO charvak_jobs 
                        (job_id, title, company, location, description, salary, status, source, posted_date, raw_json)
                        VALUES (%s, %s, %s, %s, %s, %s, 'active', 'adzuna', %s, %s)
                        ON CONFLICT (job_id) DO NOTHING
                    """, (job_id, title, company, location, description, salary, posted, json.dumps(job)))
                    if cur.rowcount > 0:
                        inserted += 1
                    else:
                        skipped += 1
                except Exception as e:
                    logger.error(f"[adzuna] Insert failed for {title[:40]}: {e}")
                    skipped += 1
            
            conn.commit()
        finally:
            cur.close()
            conn.close()
        
        return {
            "status": "success",
            "source": "adzuna",
            "fetched": len(raw_jobs),
            "inserted": inserted,
            "skipped": skipped
        }
    
    def get_stats(self) -> dict:
        """Report job counts by source."""
        conn = db.get_connection()
        cur = conn.cursor()
        try:
            cur.execute("""
                SELECT source, COUNT(*) 
                FROM charvak_jobs 
                WHERE status = 'active'
                GROUP BY source
                ORDER BY COUNT(*) DESC
            """)
            return {row[0] or "unknown": row[1] for row in cur.fetchall()}
        finally:
            cur.close()
            conn.close()


job_aggregator = JobAggregatorEngine()

# ============================================================
# SESSION 131: NAUKRI + LINKEDIN INDIA CLIENTS
# Appended without modifying existing Adzuna or JobAggregatorEngine
# ============================================================
import re as _re_131


class NaukriClient:
    """Naukri India ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â public search API (no auth required)."""
    BASE_URL = "https://www.naukri.com/jobapi/v3/search"

    def __init__(self):
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Accept": "application/json",
            "appid": "109",
            "systemid": "Naukri",
        }

    def fetch_jobs(self, keyword: str = "software engineer", location: str = "india", limit: int = 30) -> list:
        params = {
            "noOfResults": min(limit, 30),
            "urlType": "search_by_keyword",
            "searchType": "adv",
            "keyword": keyword,
            "location": location,
            "pageNo": 1,
        }
        try:
            resp = requests.get(self.BASE_URL, params=params, headers=self.headers, timeout=30)
            if resp.status_code != 200:
                logger.warning(f"[naukri] HTTP {resp.status_code}")
                return []
            data = resp.json()
            return data.get("jobDetails", [])
        except Exception as e:
            logger.error(f"[naukri] Fetch failed: {e}")
            return []


class LinkedInClient:
    """LinkedIn public guest job search ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â no auth required."""
    BASE_URL = "https://www.linkedin.com/jobs-guest/jobs/api/seeMoreJobPostings/search"

    def __init__(self):
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        }

    def fetch_jobs(self, keyword: str = "software engineer", location: str = "india", limit: int = 20) -> list:
        params = {"keywords": keyword, "location": location, "start": 0}
        try:
            resp = requests.get(self.BASE_URL, params=params, headers=self.headers, timeout=30)
            if resp.status_code != 200:
                logger.warning(f"[linkedin] HTTP {resp.status_code}")
                return []

            html = resp.text
            jobs = []

            def strip_html(s):
                """Remove all HTML tags and normalize whitespace."""
                if not s:
                    return ""
                # Remove <a>...</a> tags but keep text content
                s = _re_131.sub(r'<[^>]+>', ' ', s)
                # Collapse multiple whitespace
                s = _re_131.sub(r'\s+', ' ', s)
                return s.strip()

            title_pattern = _re_131.compile(r'<h3 class="base-search-card__title">\s*(.*?)\s*</h3>', _re_131.DOTALL)
            company_pattern = _re_131.compile(r'<h4 class="base-search-card__subtitle">\s*(.*?)\s*</h4>', _re_131.DOTALL)
            location_pattern = _re_131.compile(r'<span class="job-search-card__location">\s*(.*?)\s*</span>', _re_131.DOTALL)
            link_pattern = _re_131.compile(r'<a class="base-card__full-link" href="(.*?)"', _re_131.DOTALL)

            for block in _re_131.findall(r'<li>(.*?)</li>', html, _re_131.DOTALL)[:limit]:
                t = title_pattern.search(block)
                c = company_pattern.search(block)
                l = location_pattern.search(block)
                lk = link_pattern.search(block)
                if t and c:
                    company_clean = strip_html(c.group(1))
                    title_clean = strip_html(t.group(1))
                    location_clean = strip_html(l.group(1)) if l else "India"

                    if title_clean and company_clean:
                        jobs.append({
                            "title": title_clean,
                            "company": company_clean,
                            "location": location_clean,
                            "url": lk.group(1).strip() if lk else "",
                        })
            logger.info(f"[linkedin] Parsed {len(jobs)} clean jobs from {limit} requested")
            return jobs
        except Exception as e:
            logger.error(f"[linkedin] Fetch failed: {e}")
            return []


# ============================================================
# Extend JobAggregatorEngine with Naukri + LinkedIn sync methods
# ============================================================
def _sync_naukri(self, keyword: str = "software engineer", limit: int = 30) -> dict:
    """Naukri public API ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â may return HTTP 406 if blocked. Fails gracefully."""
    client = NaukriClient()
    try:
        raw_jobs = client.fetch_jobs(keyword=keyword, limit=limit)
    except Exception as e:
        logger.warning(f"[naukri] Fetch failed (skipping): {e}")
        return {"status": "skipped", "source": "naukri", "reason": "API blocked or unavailable"}

    if not raw_jobs:
        logger.info("[naukri] API returned 0 jobs (likely blocked) ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â skipping")
        return {"status": "skipped", "source": "naukri", "reason": "API blocked or no results"}

    conn = db.get_connection()
    cur = conn.cursor()
    inserted = 0
    try:
        for job in raw_jobs:
            external_id = str(job.get("jobId", ""))
            job_id = f"JOB-NAUKRI-{external_id[:12]}"
            title = (job.get("title") or "").strip()
            company = (job.get("companyName") or "").strip()
            location = "India"
            placeholders = job.get("placeholders") or []
            for p in placeholders:
                if p.get("type") == "location":
                    location = p.get("label", "India")
                    break
            description = (job.get("jobDescription") or "")[:5000]
            salary = job.get("salary", "")
            posted = (job.get("footerPlaceholderLabel") or "")

            if not title or not company:
                continue

            try:
                cur.execute("""
                    INSERT INTO charvak_jobs
                    (job_id, title, company, location, description, salary, status, source, posted_date, raw_json)
                    VALUES (%s, %s, %s, %s, %s, %s, 'active', 'naukri', %s, %s)
                    ON CONFLICT (job_id) DO NOTHING
                """, (job_id, title, company, location, description, salary, posted, json.dumps(job)))
                if cur.rowcount > 0:
                    inserted += 1
            except Exception as e:
                logger.error(f"[naukri] insert failed for {title[:40]}: {e}")
        conn.commit()
    finally:
        cur.close()
        conn.close()
    return {"status": "success", "source": "naukri", "inserted": inserted}


def _sync_linkedin(self, keyword: str = "software engineer", limit: int = 20) -> dict:
    client = LinkedInClient()
    raw_jobs = client.fetch_jobs(keyword=keyword, limit=limit)
    if not raw_jobs:
        return {"status": "error", "message": "No jobs fetched from LinkedIn"}

    conn = db.get_connection()
    cur = conn.cursor()
    inserted = 0
    try:
        for job in raw_jobs:
            job_id = f"JOB-LINKEDIN-{hash(job.get('url', '')) & 0xFFFFFFFF:08x}"
            title = (job.get("title") or "").strip()
            company = (job.get("company") or "").strip()
            location = job.get("location", "India")

            if not title or not company:
                continue

            # Filter out clearly non-India locations
            if location and any(x in location.lower() for x in ["united states", "canada", "united kingdom", "u.k.", "europe"]):
                continue

            try:
                cur.execute("""
                    INSERT INTO charvak_jobs
                    (job_id, title, company, location, description, status, source, raw_json)
                    VALUES (%s, %s, %s, %s, %s, 'active', 'linkedin', %s)
                    ON CONFLICT (job_id) DO NOTHING
                """, (job_id, title, company, location, "", json.dumps(job)))
                if cur.rowcount > 0:
                    inserted += 1
            except Exception as e:
                logger.error(f"[linkedin] insert failed for {title[:40]}: {e}")
        conn.commit()
    finally:
        cur.close()
        conn.close()
    return {"status": "success", "source": "linkedin", "inserted": inserted}


# Attach methods to the existing instance (avoids rewriting class)
job_aggregator.sync_naukri = _sync_naukri.__get__(job_aggregator, JobAggregatorEngine)
job_aggregator.sync_linkedin = _sync_linkedin.__get__(job_aggregator, JobAggregatorEngine)


def _sync_jsearch(self, keyword: str = "software engineer", limit: int = 100) -> dict:
    """Session 137.2: JSearch fetcher (RapidAPI) Ã¢â‚¬â€ paginated via num_pages=5."""
    client = JSearchClient()
    raw_jobs = client.fetch_jobs(keyword=keyword, location="India", limit=limit)
    if not raw_jobs:
        return {"status": "error", "message": "No jobs fetched from JSearch"}

    conn = db.get_connection()
    cur = conn.cursor()
    inserted = 0
    skipped = 0
    try:
        for job in raw_jobs:
            ext_id = str(job.get("job_id") or job.get("job_apply_link", ""))
            job_id = f"JOB-JSEARCH-{hash(ext_id) & 0xFFFFFFFF:08x}"
            title = (job.get("job_title") or "").strip()
            company = (job.get("employer_name") or "").strip()
            city = (job.get("job_city") or "").strip()
            country = (job.get("job_country") or "").upper()
            location = f"{city}, India" if city and country == "IN" else (city or "India")
            description = (job.get("job_description") or "")[:5000]
            posted = job.get("job_posted_at_datetime_utc", "")

            if not title or not company:
                skipped += 1
                continue

            try:
                cur.execute("""
                    INSERT INTO charvak_jobs
                    (job_id, title, company, location, description, status, source, posted_date, raw_json)
                    VALUES (%s, %s, %s, %s, %s, 'active', 'jsearch', %s, %s)
                    ON CONFLICT (job_id) DO NOTHING
                """, (job_id, title, company, location, description, posted, json.dumps(job)))
                if cur.rowcount > 0:
                    inserted += 1
                else:
                    skipped += 1
            except Exception as e:
                logger.error(f"[jsearch] insert failed for {title[:40]}: {e}")
                skipped += 1
        conn.commit()
    finally:
        cur.close()
        conn.close()
    return {"status": "success", "source": "jsearch", "fetched": len(raw_jobs), "inserted": inserted, "skipped": skipped}


job_aggregator.sync_jsearch = _sync_jsearch.__get__(job_aggregator, JobAggregatorEngine)

logger.info("[job_aggregator] Naukri + LinkedIn clients attached")


# ============================================================
# Unified refresh ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â runs all India sources, skips failures
# ============================================================
def _refresh_all_sources(self, keyword: str = "software engineer") -> dict:
    """Run Adzuna + LinkedIn + Naukri (Naukri may skip). Returns per-source status."""
    results = {}
    for source_name, method_name in [
        ("adzuna", "sync_adzuna"),
        ("linkedin", "sync_linkedin"),
        ("naukri", "sync_naukri"),
        ("jsearch", "sync_jsearch"),
    ]:
        try:
            method = getattr(self, method_name, None)
            if not method:
                results[source_name] = {"status": "unavailable", "message": f"{method_name} not defined"}
                continue
            results[source_name] = method(keyword=keyword)
        except Exception as e:
            logger.error(f"[{source_name}] refresh failed: {e}")
            results[source_name] = {"status": "error", "message": str(e)[:200]}
    return results


job_aggregator.refresh_all_sources = _refresh_all_sources.__get__(job_aggregator, JobAggregatorEngine)


# ============================================================
# SESSION 137.2.5: Multi-keyword refresh for Adzuna coverage
# ============================================================
DEFAULT_KEYWORDS = [
    "software engineer",
    "data analyst",
    "python developer",
    "react developer",
    "devops engineer",
    "business analyst",
    "java developer",
    "qa engineer",
    "machine learning engineer",
    "full stack developer",
    "cloud engineer",
    "android developer",
]


def _refresh_multi_keyword(self, keywords: list = None, adzuna_limit_per_kw: int = 100) -> dict:
    """Session 137.2.5: Run Adzuna across multiple keywords for wider coverage.
    Only runs Adzuna (the source that yields the most per query)."""
    if keywords is None:
        keywords = DEFAULT_KEYWORDS

    results = {}
    total_inserted = 0
    for kw in keywords:
        try:
            res = self.sync_adzuna(keyword=kw, limit=adzuna_limit_per_kw)
            results[kw] = res
            total_inserted += res.get("inserted", 0)
            logger.info(f"[multi-keyword] {kw}: inserted {res.get('inserted', 0)}")
        except Exception as e:
            logger.error(f"[multi-keyword] {kw} failed: {e}")
            results[kw] = {"status": "error", "message": str(e)[:200]}

    return {
        "status": "success",
        "keywords_processed": len(keywords),
        "total_inserted": total_inserted,
        "per_keyword": results,
    }


job_aggregator.refresh_multi_keyword = _refresh_multi_keyword.__get__(job_aggregator, JobAggregatorEngine)


# ============================================================
# SESSION 132: JSearch (RapidAPI) + Foundit (Monster India)
# Appended at end of file ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â preserves all existing methods
# ============================================================


class JSearchClient:
    """JSearch via RapidAPI ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â aggregates Indeed, LinkedIn, Glassdoor."""
    BASE_URL = "https://jsearch.p.rapidapi.com/search-v2"

    def __init__(self):
        self.api_key = os.getenv("RAPIDAPI_KEY", "")

    def is_configured(self) -> bool:
        return bool(self.api_key)

    def fetch_jobs(self, keyword: str = "software engineer", location: str = "India", limit: int = 20) -> list:
        if not self.is_configured():
            logger.warning("[jsearch] RAPIDAPI_KEY not set ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â skipping")
            return []
        headers = {
            "X-RapidAPI-Key": self.api_key,
            "X-RapidAPI-Host": "jsearch.p.rapidapi.com",
        }
        params = {
            "query": keyword + " in " + location,
            "page": "1",
            "num_pages": "5",  # Session 137.2: 5x more jobs per sync
            "country": "in",
            "date_posted": "week",
        }
        try:
            resp = requests.get(self.BASE_URL, headers=headers, params=params, timeout=30)
            if resp.status_code != 200:
                logger.warning(f"[jsearch] HTTP {resp.status_code}: {resp.text[:200]}")
                return []
            data = resp.json()
            # New /search-v2 endpoint returns {"status":"OK", "data": {"jobs": [...]}}
            inner = data.get("data") or {}
            if isinstance(inner, dict):
                jobs = inner.get("jobs") or []
            elif isinstance(inner, list):
                # Fallback for old endpoint shape (array)
                jobs = inner
            else:
                jobs = []
            return jobs
        except Exception as e:
            logger.error(f"[jsearch] Fetch failed: {e}")
            return []


class FounditClient:
    """Foundit (Monster India) ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â public search API."""
    BASE_URL = "https://www.foundit.in/middleware/jobsearch"

    def __init__(self):
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Accept": "application/json",
            "Content-Type": "application/json",
        }

    def fetch_jobs(self, keyword: str = "software engineer", location: str = "India", limit: int = 20) -> list:
        try:
            payload = {
                "query": keyword,
                "locations": [location],
                "limit": min(limit, 20),
                "offset": 0,
            }
            resp = requests.post(self.BASE_URL, headers=self.headers, json=payload, timeout=30)
            if resp.status_code != 200:
                logger.warning(f"[foundit] HTTP {resp.status_code}: {resp.text[:200]}")
                return []
            data = resp.json()
            return data.get("jobSearchResult", []) or data.get("jobs", [])
        except Exception as e:
            logger.error(f"[foundit] Fetch failed: {e}")
            return []


def _sync_jsearch(self, keyword: str = "software engineer", limit: int = 20) -> dict:
    client = JSearchClient()
    if not client.is_configured():
        return {"status": "skipped", "source": "jsearch", "reason": "RAPIDAPI_KEY not set"}

    raw_jobs = client.fetch_jobs(keyword=keyword, limit=limit)
    if not raw_jobs:
        return {"status": "skipped", "source": "jsearch", "reason": "no jobs returned"}

    conn = db.get_connection()
    cur = conn.cursor()
    inserted = 0
    try:
        for job in raw_jobs:
            external_id = str(job.get("job_id", ""))[:15]
            if not external_id:
                continue
            job_id = "JOB-JSEARCH-" + external_id
            title = (job.get("job_title") or "").strip()
            company = (job.get("employer_name") or "").strip()
            city = job.get("job_city") or ""
            state = job.get("job_state") or ""
            country = job.get("job_country") or "India"
            location = ", ".join([x for x in [city, state, country] if x]) or "India"
            description = (job.get("job_description") or "")[:5000]

            if not title or not company:
                continue

            try:
                cur.execute("""
                    INSERT INTO charvak_jobs
                    (job_id, title, company, location, description, salary, status, source, posted_date, raw_json)
                    VALUES (%s, %s, %s, %s, %s, %s, 'active', 'jsearch', %s, %s)
                    ON CONFLICT (job_id) DO NOTHING
                """, (job_id, title, company, location, description, "",
                      job.get("job_posted_at_datetime_utc", "")[:10] if job.get("job_posted_at_datetime_utc") else "",
                      json.dumps(job)))
                if cur.rowcount > 0:
                    inserted += 1
            except Exception as e:
                logger.error(f"[jsearch] insert failed for {title[:40]}: {e}")
        conn.commit()
    finally:
        cur.close(); conn.close()
    return {"status": "success", "source": "jsearch", "inserted": inserted}


def _sync_foundit(self, keyword: str = "software engineer", limit: int = 20) -> dict:
    client = FounditClient()
    try:
        raw_jobs = client.fetch_jobs(keyword=keyword, limit=limit)
    except Exception as e:
        return {"status": "skipped", "source": "foundit", "reason": "error: " + str(e)[:100]}

    if not raw_jobs:
        return {"status": "skipped", "source": "foundit", "reason": "no jobs (API blocked or empty)"}

    conn = db.get_connection()
    cur = conn.cursor()
    inserted = 0
    try:
        for job in raw_jobs:
            external_id = str(job.get("jobId") or job.get("id") or "")[:15]
            if not external_id:
                continue
            job_id = "JOB-FOUNDIT-" + external_id
            title = (job.get("title") or "").strip()
            company = (job.get("companyName") or job.get("company") or "").strip()
            location = job.get("location") or "India"
            description = (job.get("description") or job.get("jobDescription") or "")[:5000]

            if not title or not company:
                continue

            try:
                cur.execute("""
                    INSERT INTO charvak_jobs
                    (job_id, title, company, location, description, status, source, raw_json)
                    VALUES (%s, %s, %s, %s, %s, 'active', 'foundit', %s)
                    ON CONFLICT (job_id) DO NOTHING
                """, (job_id, title, company, location, description, json.dumps(job)))
                if cur.rowcount > 0:
                    inserted += 1
            except Exception as e:
                logger.error(f"[foundit] insert failed for {title[:40]}: {e}")
        conn.commit()
    finally:
        cur.close(); conn.close()
    return {"status": "success", "source": "foundit", "inserted": inserted}


# Attach new methods to existing instance
job_aggregator.sync_jsearch = _sync_jsearch.__get__(job_aggregator, JobAggregatorEngine)
job_aggregator.sync_foundit = _sync_foundit.__get__(job_aggregator, JobAggregatorEngine)

# Extend refresh_all_sources to include new sources
_original_refresh = job_aggregator.refresh_all_sources

def _refresh_all_v2(self, keyword: str = "software engineer") -> dict:
    results = _original_refresh(keyword=keyword)
    for source_name, method_name in [
        ("jsearch", "sync_jsearch"),
        ("foundit", "sync_foundit"),
    ]:
        try:
            method = getattr(self, method_name, None)
            if method:
                results[source_name] = method(keyword=keyword)
            else:
                results[source_name] = {"status": "unavailable"}
        except Exception as e:
            logger.error(f"[{source_name}] failed: {e}")
            results[source_name] = {"status": "error", "message": str(e)[:200]}
    return results

job_aggregator.refresh_all_sources = _refresh_all_v2.__get__(job_aggregator, JobAggregatorEngine)

logger.info("[job_aggregator] JSearch + Foundit clients attached (Session 132)")

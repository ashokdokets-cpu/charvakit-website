"""AI JD Analyzer (Session 173).

Takes a job description (JD) and returns:
  - extracted role, industry, level
  - required skills, nice-to-have skills
  - match % against the student's verified skills (from compute_skill_matrix)
  - missing skills
  - recommended actions (links to /ai-assessment, /coding-practice)

Fully additive — reads only, no writes. Reuses Phase 2's compute_skill_matrix.
"""

import re
from collections import Counter

from skill_matrix_engine import compute_skill_matrix, ROLE_SKILLS, GENERIC_ROLE_SKILLS

# Known role keywords to detect role from JD
# Order matters — more specific/likely patterns first.
# This list is sorted so that concrete role titles (java developer, python developer, etc.)
# beat broader roles like "software engineer" and "devops engineer" when both appear in a JD.
ROLE_PATTERNS = [
    # Full stack
    ("full stack developer", "Full Stack Developer"),
    ("full-stack developer", "Full Stack Developer"),
    ("full stack engineer", "Full Stack Developer"),
    ("full-stack", "Full Stack Developer"),
    # Frontend
    ("frontend developer", "Frontend Developer"),
    ("front-end developer", "Frontend Developer"),
    ("front end developer", "Frontend Developer"),
    ("react developer", "Frontend Developer"),
    ("angular developer", "Frontend Developer"),
    ("ui developer", "Frontend Developer"),
    # Backend
    ("backend developer", "Backend Developer"),
    ("back-end developer", "Backend Developer"),
    ("back end developer", "Backend Developer"),
    ("backend engineer", "Backend Developer"),
    # Language-specific (high precision)
    ("java developer", "Java Developer"),
    ("java engineer", "Java Developer"),
    ("spring boot developer", "Java Developer"),
    ("java backend", "Java Developer"),
    ("python developer", "Python Developer"),
    ("python engineer", "Python Developer"),
    ("django developer", "Python Developer"),
    ("node.js developer", "Node.js Developer"),
    ("node developer", "Node.js Developer"),
    (".net developer", ".NET Developer"),
    ("dotnet developer", ".NET Developer"),
    # Mobile
    ("android developer", "Android Developer"),
    ("android engineer", "Android Developer"),
    ("ios developer", "iOS Developer"),
    ("ios engineer", "iOS Developer"),
    ("flutter developer", "Flutter Developer"),
    ("mobile developer", "Mobile Developer"),
    # SDE / general software
    ("sde-1", "Software Engineer"),
    ("sde 1", "Software Engineer"),
    ("sde-2", "Software Engineer"),
    ("sde 2", "Software Engineer"),
    ("sde", "Software Engineer"),
    ("software engineer", "Software Engineer"),
    ("software developer", "Software Engineer"),
    # Data
    ("data engineer", "Data Engineer"),
    ("data analyst", "Data Analyst"),
    ("data scientist", "Data Scientist"),
    ("machine learning engineer", "Machine Learning Engineer"),
    ("ml engineer", "Machine Learning Engineer"),
    ("analytics engineer", "Data Engineer"),
    # DevOps / cloud
    ("devops engineer", "DevOps Engineer"),
    ("site reliability", "DevOps Engineer"),
    ("sre", "DevOps Engineer"),
    ("platform engineer", "DevOps Engineer"),
    ("cloud engineer", "DevOps Engineer"),
    ("infrastructure engineer", "DevOps Engineer"),
    ("devops", "DevOps Engineer"),
    # Business / PM / QA
    ("business analyst", "Business Analyst"),
    ("product manager", "Product Manager"),
    ("product owner", "Product Manager"),
    ("qa engineer", "QA Engineer"),
    ("qa analyst", "QA Engineer"),
    ("quality assurance", "QA Engineer"),
    ("test engineer", "QA Engineer"),
    ("automation test", "QA Engineer"),
]

INDUSTRY_PATTERNS = [
    ("fintech", "FinTech"), ("financial", "FinTech"),
    ("healthcare", "Healthcare"), ("health tech", "Healthcare"),
    ("e-commerce", "E-Commerce"), ("ecommerce", "E-Commerce"),
    ("edtech", "EdTech"), ("education", "EdTech"),
    ("banking", "Banking"), ("insurance", "Insurance"),
    ("retail", "Retail"), ("logistics", "Logistics"),
    ("saas", "SaaS"), ("telecom", "Telecom"),
    ("it / tech", "IT / Tech"), ("information technology", "IT / Tech"),
]

LEVEL_PATTERNS = [
    (r"\b(intern|fresher|trainee|student)\b", "intern"),
    (r"\b(junior|jr\.?|1\+?\s*year|0[-–]2\s*year)", "junior"),
    (r"\b(mid[- ]?level|mid|2[-–]5\s*year|3\+?\s*year)", "mid"),
    (r"\b(senior|sr\.?|5\+?\s*year|lead)\b", "senior"),
    (r"\b(staff|principal|architect)\b", "staff"),
]

# Known tech / soft skills — we look for these in the JD text
SKILL_KEYWORDS = {
    "python", "java", "javascript", "typescript", "react", "angular", "vue", "node.js", "nodejs",
    "sql", "postgresql", "mysql", "mongodb", "redis", "django", "fastapi", "flask", "spring boot",
    "aws", "azure", "gcp", "docker", "kubernetes", "terraform", "ci/cd", "jenkins", "github actions",
    "spark", "airflow", "hadoop", "etl", "kafka", "pandas", "numpy", "pytorch", "tensorflow",
    "machine learning", "deep learning", "nlp", "llm", "statistics", "excel", "power bi", "tableau",
    "jira", "agile", "scrum", "rest api", "rest apis", "graphql", "microservices", "linux",
    "selenium", "pytest", "unit testing", "git", "html", "css", "tailwind", "next.js", "nextjs",
    "communication", "problem solving", "leadership", "teamwork", "mentoring",
    # SESSION 173c: expanded for management/lead JDs
    "coaching", "continuous delivery", "continuous integration", "tdd",
    "test-driven development", "cloud-native", "cloud native", "cloud development",
    "application security", "resiliency", "resilience", "agile software",
    "software development lifecycle", "sdlc", "automated testing", "automation",
    "security", "cloud", "devsecops", "microservices architecture",
    "distributed systems", "scalability", "coaching and mentoring",
    "thought leadership", "engOps", "devops culture", "sre",
    "code review", "design review", "architecture", "system design",
}

# Map lowercase skill -> display form
SKILL_DISPLAY = {
    "python": "Python", "java": "Java", "javascript": "JavaScript", "typescript": "TypeScript",
    "react": "React", "angular": "Angular", "vue": "Vue", "node.js": "Node.js", "nodejs": "Node.js",
    "sql": "SQL", "postgresql": "PostgreSQL", "mysql": "MySQL", "mongodb": "MongoDB", "redis": "Redis",
    "django": "Django", "fastapi": "FastAPI", "flask": "Flask", "spring boot": "Spring Boot",
    "aws": "AWS", "azure": "Azure", "gcp": "GCP", "docker": "Docker", "kubernetes": "Kubernetes",
    "terraform": "Terraform", "ci/cd": "CI/CD", "jenkins": "Jenkins", "github actions": "GitHub Actions",
    "spark": "Spark", "airflow": "Airflow", "hadoop": "Hadoop", "etl": "ETL", "kafka": "Kafka",
    "pandas": "Pandas", "numpy": "NumPy", "pytorch": "PyTorch", "tensorflow": "TensorFlow",
    "machine learning": "Machine Learning", "deep learning": "Deep Learning", "nlp": "NLP", "llm": "LLM",
    "statistics": "Statistics", "excel": "Excel", "power bi": "Power BI", "tableau": "Tableau",
    "jira": "Jira", "agile": "Agile", "scrum": "Scrum", "rest api": "REST APIs", "rest apis": "REST APIs",
    "graphql": "GraphQL", "microservices": "Microservices", "linux": "Linux",
    "selenium": "Selenium", "pytest": "Pytest", "unit testing": "Unit Testing", "git": "Git",
    "html": "HTML", "css": "CSS", "tailwind": "Tailwind", "next.js": "Next.js", "nextjs": "Next.js",
    "communication": "Communication", "problem solving": "Problem Solving", "leadership": "Leadership",
    "teamwork": "Teamwork", "mentoring": "Mentoring",
    "coaching": "Coaching", "continuous delivery": "Continuous Delivery",
    "continuous integration": "Continuous Integration",
    "tdd": "TDD", "test-driven development": "Test-Driven Development",
    "cloud-native": "Cloud-Native", "cloud native": "Cloud-Native",
    "cloud development": "Cloud Development",
    "application security": "Application Security",
    "resiliency": "Resiliency", "resilience": "Resilience",
    "agile software": "Agile Software",
    "software development lifecycle": "SDLC",
    "sdlc": "SDLC",
    "automated testing": "Automated Testing",
    "automation": "Automation",
    "security": "Security", "cloud": "Cloud",
    "devsecops": "DevSecOps",
    "microservices architecture": "Microservices Architecture",
    "distributed systems": "Distributed Systems",
    "scalability": "Scalability",
    "coaching and mentoring": "Coaching & Mentoring",
    "thought leadership": "Thought Leadership",
    "engops": "EngOps",
    "devops culture": "DevOps Culture",
    "sre": "SRE",
    "code review": "Code Review",
    "design review": "Design Review",
    "architecture": "Architecture",
    "system design": "System Design",
}


def _extract_role(jd_lower):
    """Detect role from JD.

    Strategy (SESSION 173b):
      1. Look at the first 2 non-empty lines (usually the title) — if a specific role matches there,
         return it immediately (highest precision).
      2. Otherwise scan the full JD in ROLE_PATTERNS order (specific → generic).
    """
    # First: scan the title lines (first ~200 chars, non-empty lines)
    lines = [ln.strip().lower() for ln in jd_lower.split("\n") if ln.strip()]
    title_chunk = " ".join(lines[:2])[:200] if lines else ""
    if title_chunk:
        for pattern, display in ROLE_PATTERNS:
            if pattern in title_chunk:
                return display

    # Fallback: scan full JD in pattern order
    for pattern, display in ROLE_PATTERNS:
        if pattern in jd_lower:
            return display
    return None


def _extract_industry(jd_lower):
    for pattern, display in INDUSTRY_PATTERNS:
        if pattern in jd_lower:
            return display
    return None


def _extract_level(jd_lower):
    """Detect experience level from JD (SESSION 173b — improved).

    Order:
      1. Explicit level words (intern / fresher / junior / senior / staff / principal).
      2. Numeric year ranges ("2-5 years", "3+ years", "4 years experience").
    """
    # 1) Explicit keyword first (highest confidence)
    for pattern, key in LEVEL_PATTERNS:
        if re.search(pattern, jd_lower):
            return key

    # 2) Numeric range patterns
    # "N+ years" → map based on N
    m = re.search(r"(\d+)\s*\+\s*(?:years?|yrs?)", jd_lower)
    if m:
        n = int(m.group(1))
        if n >= 5: return "senior"
        if n >= 2: return "mid"
        if n >= 1: return "junior"
        return "intern"

    # "N-M years" → map based on the max M
    m = re.search(r"(\d+)\s*[-–to]+\s*(\d+)\s*(?:years?|yrs?)", jd_lower)
    if m:
        n = int(m.group(2))
        if n >= 5: return "mid"
        if n >= 2: return "mid"
        if n >= 1: return "junior"
        return "intern"

    # "N years of experience"
    m = re.search(r"(\d+)\s*years?\s*(?:of\s+)?experience", jd_lower)
    if m:
        n = int(m.group(1))
        if n >= 5: return "senior"
        if n >= 2: return "mid"
        if n >= 1: return "junior"
        return "intern"

    return None


def _extract_skills(jd_lower):
    """Detect known skill keywords in JD text. Returns list of (lower, display) tuples."""
    found = []
    for skill in SKILL_KEYWORDS:
        # Word-boundary match for short ASCII keys; fallback substring for multi-word
        if re.match(r"^[a-zA-Z0-9 ./\-]+$", skill):
            if re.search(r"\b" + re.escape(skill) + r"\b", jd_lower):
                found.append(skill)
        else:
            if skill in jd_lower:
                found.append(skill)
    return found


def _detect_required_vs_nice(jd_text):
    """Split detected skills into required vs nice-to-have based on context.

    Heuristic:
      - If the JD has a "required" / "must have" / "must-have" section → those terms within it are required.
      - If the JD has a "nice to have" / "preferred" / "bonus" section → terms there are nice-to-have.
      - Otherwise, all detected skills are treated as required (conservative).
    """
    required_skills = set()
    nice_skills = set()
    jd_lower = jd_text.lower()

    # Detect "nice to have" section boundaries
    nice_headers = ["nice to have", "nice-to-have", "preferred", "bonus", "good to have"]
    required_headers = ["required", "must have", "must-have", "requirements", "qualifications"]

    lines = jd_lower.split("\n")
    section = "required"  # default
    for line in lines:
        line_l = line.strip()
        # Section header?
        if any(h in line_l for h in nice_headers):
            section = "nice"
            # Anything after the header on the same line
            after = line_l.split(":", 1)[-1] if ":" in line_l else ""
            if after:
                for sk in _extract_skills(after):
                    nice_skills.add(sk)
            continue
        if any(h in line_l for h in required_headers):
            section = "required"
            after = line_l.split(":", 1)[-1] if ":" in line_l else ""
            if after:
                for sk in _extract_skills(after):
                    required_skills.add(sk)
            continue

        for sk in _extract_skills(line_l):
            if section == "nice":
                nice_skills.add(sk)
            else:
                required_skills.add(sk)

    # If nothing explicitly marked, treat all detected skills as required
    all_detected = set(_extract_skills(jd_lower))
    if not required_skills and not nice_skills:
        required_skills = all_detected

    # Overlap resolution: required wins
    nice_skills -= required_skills

    return (
        [SKILL_DISPLAY.get(s, s.title()) for s in sorted(required_skills)],
        [SKILL_DISPLAY.get(s, s.title()) for s in sorted(nice_skills)],
    )


def analyze_jd(jd_text, student_email=None):
    """Analyze a JD. Optionally compare against the student's verified skills."""
    jd_text = (jd_text or "").strip()
    if not jd_text or len(jd_text) < 60:
        return {"status": "error", "message": "JD text is too short (min 60 chars)"}
    if len(jd_text) > 50000:
        jd_text = jd_text[:50000]

    jd_lower = jd_text.lower()
    role = _extract_role(jd_lower)
    industry = _extract_industry(jd_lower)
    level = _extract_level(jd_lower)

    required_skills, nice_skills = _detect_required_vs_nice(jd_text)
    all_required = required_skills or []

    # Compare against student verified skills (if email provided)
    have_skills = []
    missing_skills = []
    match_pct = None
    if student_email:
        try:
            matrix_data = compute_skill_matrix(student_email)
            verified = {(m["skill"] or "").strip().lower() for m in matrix_data.get("matrix", [])}
        except Exception:
            verified = set()

        for sk in all_required:
            if sk.lower() in verified:
                have_skills.append(sk)
            else:
                missing_skills.append(sk)
        if all_required:
            match_pct = round(100 * len(have_skills) / len(all_required))

    # Recommended actions
    recommended = []
    if role and industry and level:
        recommended.append({
            "label": f"Take a {role} assessment",
            "url": f"/ai-assessment?role={role}&industry={industry}&level={level}",
            "detail": "Skill-gap analysis + certificate (free for 85+)",
        })
    if missing_skills:
        recommended.append({
            "label": "Close skill gaps with coding practice",
            "url": "/coding-practice",
            "detail": f"Practice: {', '.join(missing_skills[:5])}",
        })
    recommended.append({
        "label": "See jobs matching your verified skills",
        "url": "/job-hunter",
        "detail": "1,800+ verified India jobs ranked by your skills",
    })

    # "In-demand" extras — if the student doesn't have these role-default skills
    extra_opps = []
    if role:
        role_key = role.lower()
        role_skills = ROLE_SKILLS.get(role_key, [])
        if not role_skills:
            # Try soft match by first token (e.g., "full stack" role default)
            for key in ROLE_SKILLS:
                if key in role_key or role_key in key:
                    role_skills = ROLE_SKILLS[key]
                    break
        for rs in role_skills[:5]:
            if rs.lower() not in {s.lower() for s in all_required}:
                extra_opps.append(rs)

    return {
        "status": "success",
        "role": role,
        "industry": industry,
        "level": level,
        "required_skills": required_skills,
        "nice_to_have_skills": nice_skills,
        "have_skills": have_skills,
        "missing_skills": missing_skills,
        "match_pct": match_pct,
        "recommended_actions": recommended,
        "in_demand_extra": extra_opps[:5],
    }

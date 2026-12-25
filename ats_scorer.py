"""Deterministic ATS scoring engine (Session 171).

No LLM calls for the score itself. Pure keyword/structure heuristics:
- keyword match against JD (or a default role keyword set)
- section completeness (experience, education, skills, projects)
- action-verb + measurable-impact detection
- readability (sentence length, bullet density)
- contact/formatting checks

Output: ATS score 0-100 + breakdown + missing keywords + JD match %.
"""

import re

# Common action verbs and impact cues
ACTION_VERBS = {
    "built","designed","developed","implemented","led","managed","created","improved",
    "reduced","increased","optimized","automated","launched","delivered","architected",
    "migrated","integrated","deployed","maintained","tested","debugged","mentored",
    "collaborated","owned","shipped","scaled","refactored","analyzed","researched"
}
IMPACT_PATTERNS = [
    r'\b\d+(\.\d+)?%',           # 35%
    r'\b\d{2,}\+?\s*(users|clients|customers|students|requests|ms|s|x)\b',
    r'\b₹\s?\d', r'\$\s?\d', r'\bRs\.?\s?\d',
    r'\b(increased|reduced|improved|cut|saved)\b',
]

SECTION_HINTS = {
    "experience": ["experience", "employment", "work history", "professional"],
    "education":  ["education", "academic", "degree", "university", "college"],
    "skills":     ["skills", "technical skills", "technologies", "competencies"],
    "projects":   ["projects", "portfolio"],
    "summary":    ["summary", "objective", "profile", "about"],
}

STOPWORDS = set("""
a an the and or of to in for on with by as at from is are was were be been being
this that these those you your we our they their it its will would can could should
have has had do does did not no yes into over under about more most other some such
""".split())

def _tokens(text):
    return [t for t in re.findall(r"[a-zA-Z][a-zA-Z0-9+#.\-]{1,}", (text or "").lower())
            if t not in STOPWORDS and len(t) > 1]

def _section_present(resume_lower, keys):
    return any(k in resume_lower for k in keys)

def compute_ats_score(resume_text, jd_text=""):
    """Return {ats_score, breakdown, missing_keywords, jd_match_pct}."""
    resume_text = resume_text or ""
    resume_lower = resume_text.lower()
    jd_text = (jd_text or "").strip()

    # 1) Keyword match
    resume_tokens = set(_tokens(resume_text))
    if jd_text:
        jd_tokens = set(_tokens(jd_text))
        jd_keywords = {t for t in jd_tokens if len(t) > 2}
        matched = jd_keywords & resume_tokens
        missing = sorted(jd_keywords - resume_tokens)
        jd_match_pct = round((len(matched) / len(jd_keywords)) * 100) if jd_keywords else 0
        keyword_score = min(100, round(jd_match_pct * 1.2))  # slight boost since missing keywords are separate
    else:
        missing = []
        jd_match_pct = None
        # No JD: reward a reasonable keyword diversity + presence of action verbs
        keyword_score = min(100, len(resume_tokens) // 2)

    # 2) Section completeness (5 sections × 20 = 100)
    section_hits = sum(1 for k, keys in SECTION_HINTS.items() if _section_present(resume_lower, keys))
    structure_score = round((section_hits / len(SECTION_HINTS)) * 100)

    # 3) Action verbs + impact statements
    verbs_found = len([t for t in resume_tokens if t in ACTION_VERBS])
    impact_hits = sum(len(re.findall(p, resume_text, flags=re.IGNORECASE)) for p in IMPACT_PATTERNS)
    impact_score = min(100, verbs_found * 8 + impact_hits * 6)

    # 4) Readability / formatting (bullet density, sentence length)
    lines = [l.strip() for l in resume_text.splitlines() if l.strip()]
    bullets = len([l for l in lines if l.startswith(("-", "•", "*", "·"))])
    words = len(resume_text.split())
    avg_line_len = (sum(len(l) for l in lines) / len(lines)) if lines else 0
    readability = 100
    if avg_line_len > 160: readability -= 25
    if words < 150: readability -= 30
    if bullets == 0: readability -= 20
    if words > 900: readability -= 15
    readability_score = max(0, min(100, readability))

    # 5) Contact / formatting check (SESSION 171c: broader detection)
    # Email: any @local.tld form
    has_email = bool(re.search(r"[\w.+-]+@[\w-]+(\.[\w-]+)+", resume_text))
    # Phone: accepts +91-9876543210, 9876543210, 98765 43210, 98765-43210, (080) 1234-5678, 9876543210 (anywhere)
    # Pattern: optional +country, then 10+ digit-ish chars with spaces/hyphens/dots/parens
    has_phone = bool(re.search(r"(?:\+?\d[\d\s().\-]{8,}\d)", resume_text))
    # Bonus: LinkedIn, GitHub, portfolio URL, or website — also counts as contact info
    has_url = bool(re.search(r"(linkedin\.com|github\.com|https?://[\w.-]+\.[a-z]{2,})", resume_text, flags=re.IGNORECASE))
    # Compute contact score: email + phone = 50 + 50 = 100; if email present but phone missing, url can partially compensate
    if has_email and has_phone:
        contact_score = 100
    elif has_email and has_url:
        contact_score = 75
    elif has_email:
        contact_score = 50
    elif has_phone:
        contact_score = 50
    else:
        contact_score = 0

    # Weighted ATS score
    ats_score = round(
        keyword_score  * 0.35 +
        structure_score * 0.20 +
        impact_score   * 0.20 +
        readability_score * 0.15 +
        contact_score  * 0.10
    )

    return {
        "ats_score": int(ats_score),
        "jd_match_pct": jd_match_pct,
        "missing_keywords": missing[:25],
        "breakdown": {
            "keyword_match": keyword_score,
            "structure": structure_score,
            "impact": impact_score,
            "readability": readability_score,
            "contact": contact_score,
        },
        "stats": {
            "words": words,
            "lines": len(lines),
            "bullets": bullets,
            "action_verbs": verbs_found,
            "impact_statements": impact_hits,
        },
    }

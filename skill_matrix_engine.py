"""Skill Matrix + SWOT aggregation engine (Session 172).

Reads the existing charvak_career_certifications, charvak_assessment_results,
and charvak_coding_submissions tables for a given student email.
Pure read-only — no writes, no schema changes.

Returns:
  {
    "matrix": [{"skill": str, "score": int, "band": "strong"|"developing"|"weak",
                "source": "cert"|"assessment"|"coding", "detail": str}, ...],
    "swot": {"strengths": [...], "weaknesses": [...], "opportunities": [...]},
    "stats": {"certs": n, "assessments": n, "coding_submissions": n,
              "assessments_by_type": {...}},
    "empty": bool,
  }
"""

from collections import defaultdict

# Common role → in-demand skills map (used for Opportunities)
ROLE_SKILLS = {
    "full stack developer": ["React", "Node.js", "Python", "SQL", "Docker", "AWS", "TypeScript", "REST APIs"],
    "data engineer": ["Python", "SQL", "Spark", "Airflow", "AWS", "PostgreSQL", "Docker", "ETL"],
    "data analyst": ["SQL", "Python", "Excel", "Power BI", "Tableau", "Statistics", "Pandas"],
    "data scientist": ["Python", "Machine Learning", "Statistics", "SQL", "Pandas", "NumPy", "Deep Learning"],
    "software engineer": ["Python", "Java", "Data Structures", "Algorithms", "SQL", "Git", "Testing"],
    "backend developer": ["Python", "Node.js", "SQL", "REST APIs", "Docker", "PostgreSQL", "Redis"],
    "frontend developer": ["React", "JavaScript", "TypeScript", "HTML", "CSS", "Next.js", "Testing"],
    "business analyst": ["SQL", "Excel", "Power BI", "Requirements", "Communication", "Jira"],
    "product manager": ["Roadmapping", "Analytics", "SQL", "Communication", "Agile", "A/B Testing"],
    "devops engineer": ["Docker", "Kubernetes", "AWS", "CI/CD", "Linux", "Terraform", "Monitoring"],
    "machine learning engineer": ["Python", "PyTorch", "TensorFlow", "ML Ops", "Docker", "Statistics"],
    "qa engineer": ["Testing", "Selenium", "Automation", "Python", "CI/CD", "Bug Tracking"],
}
GENERIC_ROLE_SKILLS = ["Communication", "Problem Solving", "Version Control", "Testing", "Cloud Basics"]


def _band(score):
    """Classify a 0-100 score into a band."""
    if score is None:
        return "unknown"
    if score >= 80:
        return "strong"
    if score >= 60:
        return "developing"
    return "weak"


def _norm_role(role):
    return (role or "").strip().lower()


def compute_skill_matrix(email):
    """Return the full matrix + SWOT + stats for a student email."""
    email = (email or "").strip().lower()
    result = {
        "matrix": [],
        "swot": {"strengths": [], "weaknesses": [], "opportunities": []},
        "stats": {"certs": 0, "assessments": 0, "coding_submissions": 0, "assessments_by_type": {}},
        "empty": True,
    }
    if not email:
        return result

    try:
        from database import db
        conn = db.get_connection()
        cur = conn.cursor()
    except Exception:
        return result

    try:
        # 1) Certifications → verified skills
        try:
            cur.execute("""
                SELECT role, score, badge_tier, issued_at
                FROM charvak_career_certifications
                WHERE LOWER(email) = %s AND revoked_at IS NULL
                ORDER BY score DESC
            """, (email,))
            certs = cur.fetchall()
        except Exception:
            certs = []

        result["stats"]["certs"] = len(certs)

        # Dedupe by role — keep highest score
        cert_by_role = {}
        for role, score, tier, issued in certs:
            if not role:
                continue
            r = role.strip()
            prev = cert_by_role.get(r)
            if prev is None or (score or 0) > prev["score"]:
                cert_by_role[r] = {
                    "skill": r,
                    "score": int(score or 0),
                    "band": _band(score),
                    "source": "cert",
                    "detail": f"Certified · {tier or 'verified'} · {issued.strftime('%b %Y') if issued else ''}".strip(" ·"),
                    "_role_lower": _norm_role(r),
                }

        # 2) Assessment results → group by assessment_name, avg percentage
        try:
            cur.execute("""
                SELECT assessment_name, percentage, details_json
                FROM charvak_assessment_results
                WHERE LOWER(email) = %s
                  AND percentage IS NOT NULL
                  AND assessment_name IS NOT NULL
            """, (email,))
            assessment_rows = cur.fetchall()
        except Exception:
            assessment_rows = []

        result["stats"]["assessments"] = len(assessment_rows)

        # Skip IELTS speaking (783 rows with 0.0 — placeholder, no meaningful score)
        # Aggregate other assessment_names by average percentage
        agg = defaultdict(list)
        for name, pct, details in assessment_rows:
            if not name:
                continue
            # Skip IELTS speaking — its percentage is a placeholder 0.0
            if "ielts speaking" in name.lower():
                continue
            agg[name].append(float(pct or 0))

        assessment_skills = []
        for name, pcts in agg.items():
            avg = round(sum(pcts) / len(pcts), 1)
            # Shorten the label for display (use the name; trim parentheticals for readability)
            short = name
            if "(" in name and len(name) > 40:
                short = name[:name.index("(")].strip()
            assessment_skills.append({
                "skill": short,
                "score": int(round(avg)),
                "band": _band(avg),
                "source": "assessment",
                "detail": f"{len(pcts)} attempt{'s' if len(pcts) > 1 else ''} · avg {avg}%",
            })

        # Track by type counts (from the earlier distribution insight)
        cur.execute("""
            SELECT assessment_type, COUNT(*) FROM charvak_assessment_results
            WHERE LOWER(email) = %s GROUP BY assessment_type
        """, (email,))
        result["stats"]["assessments_by_type"] = {row[0]: row[1] for row in cur.fetchall() if row[0]}

        # 3) Coding submissions → group by language, compute pass rate
        try:
            cur.execute("""
                SELECT language, status, tests_passed, tests_total
                FROM charvak_coding_submissions
                WHERE LOWER(student_id) IN (SELECT LOWER(student_id) FROM charvak_students WHERE LOWER(email) = %s)
            """, (email,))
            coding_rows = cur.fetchall()
        except Exception:
            # Fallback: maybe coding_submissions links by email directly in another column
            try:
                cur.execute("""
                    SELECT language, status FROM charvak_coding_submissions
                    WHERE LOWER(student_id) = %s
                """, (email,))
                coding_rows = cur.fetchall()
            except Exception:
                coding_rows = []

        result["stats"]["coding_submissions"] = len(coding_rows)

        coding_by_lang = defaultdict(list)
        for row in coding_rows:
            lang = (row[0] or "").strip().lower()
            status = (row[1] or "").strip().lower() if len(row) > 1 else ""
            if not lang:
                continue
            coding_by_lang[lang].append(status == "passed")

        coding_skills = []
        for lang, results in coding_by_lang.items():
            pass_rate = round(100 * sum(1 for r in results if r) / len(results), 1) if results else 0
            coding_skills.append({
                "skill": lang.capitalize(),
                "score": int(round(pass_rate)),
                "band": _band(pass_rate),
                "source": "coding",
                "detail": f"{len(results)} submissions · {pass_rate:.0f}% passed",
            })

        # Combine all skills
        combined = list(cert_by_role.values()) + assessment_skills + coding_skills

        # Dedupe: prefer cert > assessment > coding (highest source priority)
        source_priority = {"cert": 3, "assessment": 2, "coding": 1}
        by_skill = {}
        for item in combined:
            key = item["skill"].lower()
            prev = by_skill.get(key)
            if prev is None or source_priority.get(item["source"], 0) > source_priority.get(prev["source"], 0):
                by_skill[key] = item
            elif item["score"] > prev["score"]:
                # Same source, higher score — keep higher
                by_skill[key] = item

        matrix = list(by_skill.values())
        matrix.sort(key=lambda x: (-x["score"], x["skill"]))

        # Cap the matrix at 20 skills for readability
        matrix = matrix[:20]

        # 4) SWOT derivation
        strengths = sorted([m for m in matrix if m["score"] >= 80], key=lambda x: -x["score"])[:5]
        weaknesses = sorted([m for m in matrix if m["score"] < 60], key=lambda x: x["score"])[:5]

        # Opportunities: in-demand skills from the student's certified roles that they don't yet have
        have_lower = {m["skill"].lower() for m in matrix}
        opp = []
        seen_opp = set()
        for role, cert in cert_by_role.items():
            role_low = _norm_role(role)
            target_skills = ROLE_SKILLS.get(role_low, GENERIC_ROLE_SKILLS)
            for ts in target_skills:
                if ts.lower() not in have_lower and ts.lower() not in seen_opp:
                    opp.append({"skill": ts, "detail": f"Recommended for {role}"})
                    seen_opp.add(ts.lower())
            if len(opp) >= 8:
                break
        if not opp:
            # No certs yet → show generic in-demand skills
            for ts in GENERIC_ROLE_SKILLS:
                if ts.lower() not in have_lower:
                    opp.append({"skill": ts, "detail": "In-demand across roles"})

        opportunities = opp[:5]

        result["matrix"] = [
            {k: v for k, v in m.items() if k != "_role_lower"} for m in matrix
        ]
        result["swot"] = {
            "strengths": [{"skill": s["skill"], "score": s["score"], "detail": s["detail"]} for s in strengths],
            "weaknesses": [{"skill": w["skill"], "score": w["score"], "detail": w["detail"]} for w in weaknesses],
            "opportunities": opportunities,
        }
        result["empty"] = (len(matrix) == 0)

    finally:
        try:
            cur.close(); conn.close()
        except Exception:
            pass

    return result

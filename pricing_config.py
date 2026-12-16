"""
Charvak Pricing Configuration — Session 140

Single source of truth for all pricing across the platform.
Every page, template, and engine should import from here.

Any pricing change should be made ONLY in this file.
"""

# ============================================================
# COLLEGE PILOT
# ============================================================
COLLEGE_PRICE_PER_STUDENT_PER_SEMESTER_INR = 499
COLLEGE_PRICE_PER_STUDENT_PER_MONTH_INR = 150   # Session 145: Monthly pilot option
COLLEGE_MIN_SEATS_MONTHLY = 25                   # Minimum for monthly plan
COLLEGE_MONTHLY_PILOT_MIN_MONTHS = 1             # Try for 1 month, cancel anytime
COLLEGE_MIN_SEATS = 25
COLLEGE_PILOT_FREE_TRIAL_WEEKS = 4
COLLEGE_PILOT_FREE_TRIAL_STUDENT_CAP = 50
COLLEGE_PILOT_DURATION_SEMESTER_MONTHS = 6

# ============================================================
# STUDENT PRO
# ============================================================
STUDENT_PRO_MONTHLY_INR = 199
STUDENT_FREE_KIT_LIMIT = 3
STUDENT_FREE_JOBS_PER_MONTH = 5
STUDENT_FREE_TUTOR_MESSAGES_PER_DAY = 5
STUDENT_FREE_MOCK_DRIVES_PER_MONTH = 1

# ============================================================
# AI CREDIT PACKS
# ============================================================
CREDIT_PACKS = [
    {"id": "starter", "name": "Starter", "credits": 100, "price_inr": 199, "per_credit_paise": 199},
    {"id": "power",   "name": "Power",   "credits": 600, "price_inr": 499, "per_credit_paise": 83},
    {"id": "mega",    "name": "Mega",    "credits": 3000, "price_inr": 4999, "per_credit_paise": 166},
]

# ============================================================
# PREMIUM COURSES (upsell — available to all tiers)
# ============================================================
PREMIUM_COURSES = [
    {"id": "fullstack",      "name": "Full Stack Web Development", "price_inr": 1999, "duration_weeks": 12},
    {"id": "python",         "name": "Python Programming",         "price_inr": 499,  "duration_weeks": 6},
    {"id": "aws",            "name": "AWS Cloud Computing",        "price_inr": 1499, "duration_weeks": 10},
    {"id": "devops",         "name": "DevOps Engineering",         "price_inr": 1999, "duration_weeks": 12},
    {"id": "cybersecurity",  "name": "Cybersecurity",              "price_inr": 2499, "duration_weeks": 14},
    {"id": "react",          "name": "React & Frontend",           "price_inr": 999,  "duration_weeks": 8},
    {"id": "docker_k8s",     "name": "Docker & Kubernetes",        "price_inr": 999,  "duration_weeks": 6},
    {"id": "ielts_prep",     "name": "IELTS Preparation",          "price_inr": 1499, "duration_weeks": 8},
    {"id": "cbat_prep",      "name": "CBAT Preparation",           "price_inr": 999,  "duration_weeks": 6},
]

# ============================================================
# AI INTERNSHIP PROGRAMS (upsell)
# ============================================================
AI_INTERNSHIP_TIERS = [
    {"id": "standard",       "name": "Standard (4 weeks)",       "price_inr": 2499, "duration_weeks": 4},
    {"id": "extended",       "name": "Extended (6 weeks)",       "price_inr": 3499, "duration_weeks": 6},
    {"id": "immersive",      "name": "Immersive (8 weeks)",      "price_inr": 4499, "duration_weeks": 8},
    {"id": "semester_lite",  "name": "Semester Lite (10 weeks)", "price_inr": 5499, "duration_weeks": 10},
    {"id": "semester",       "name": "Semester (12 weeks)",      "price_inr": 6499, "duration_weeks": 12},
]

# ============================================================
# CERTIFICATIONS & KYC (upsell)
# ============================================================
ADVANCED_CERTIFICATION_INR = 499
KYC_IDENTITY_INR = 499
KYC_CRIMINAL_INR = 1499

# ============================================================
# FEATURE MATRIX — what each tier includes
# ============================================================
FEATURE_MATRIX = {
    "free": {
        "ai_kits_per_month": STUDENT_FREE_KIT_LIMIT,
        "ai_tutor_messages_per_day": STUDENT_FREE_TUTOR_MESSAGES_PER_DAY,
        "job_applications_per_month": STUDENT_FREE_JOBS_PER_MONTH,
        "coding_problems": "starter_only",
        "mock_drives_per_month": STUDENT_FREE_MOCK_DRIVES_PER_MONTH,
        "certificates": False,
        "resume_tailoring": False,
        "interview_prep": "limited",
        "tpo_dashboard": False,
        "placement_analytics": False,
        "bulk_onboarding": False,
        "white_label": False,
        "company_mock_drives": False,
        "naac_evidence_pack": False,
        "priority_support": False,
    },
    "pro": {
        "ai_kits_per_month": "unlimited",
        "ai_tutor_messages_per_day": "unlimited",
        "job_applications_per_month": "unlimited",
        "coding_problems": "full_238",
        "mock_drives_per_month": "unlimited",
        "certificates": "unlimited",
        "resume_tailoring": "unlimited",
        "interview_prep": "full",
        "tpo_dashboard": False,
        "placement_analytics": False,
        "bulk_onboarding": False,
        "white_label": False,
        "company_mock_drives": False,
        "naac_evidence_pack": False,
        "priority_support": True,
    },
    "pilot": {
        "ai_kits_per_month": "unlimited",
        "ai_tutor_messages_per_day": "unlimited",
        "job_applications_per_month": "unlimited",
        "coding_problems": "full_238",
        "mock_drives_per_month": "unlimited",
        "certificates": "unlimited",
        "resume_tailoring": "unlimited",
        "interview_prep": "full",
        "tpo_dashboard": True,
        "placement_analytics": True,
        "bulk_onboarding": True,
        "white_label": True,
        "company_mock_drives": True,
        "naac_evidence_pack": True,
        "priority_support": True,
    },
}

# ============================================================
# PLAN METADATA (for templates)
# ============================================================
PLANS = {
    "monthly": {
        "id": "monthly",
        "name": "Monthly Pilot",
        "price_inr": COLLEGE_PRICE_PER_STUDENT_PER_MONTH_INR,
        "price_display": "Rs " + str(COLLEGE_PRICE_PER_STUDENT_PER_MONTH_INR),
        "period": "per student / month",
        "audience": "colleges",
        "cta_text": "Start 1-Month Pilot",
        "cta_url": "/college/admin/upgrade?plan=monthly",
        "highlight": False,
        "min_seats": COLLEGE_MIN_SEATS_MONTHLY,
        "min_months": COLLEGE_MONTHLY_PILOT_MIN_MONTHS,
    },
    "free": {
        "id": "free",
        "name": "Free",
        "price_inr": 0,
        "price_display": "Free",
        "period": "forever",
        "audience": "everyone",
        "cta_text": "Start Free",
        "cta_url": "/register",
        "highlight": False,
    },
    "pro": {
        "id": "pro",
        "name": "Student Pro",
        "price_inr": STUDENT_PRO_MONTHLY_INR,
        "price_display": "Rs " + str(STUDENT_PRO_MONTHLY_INR),
        "period": "per month",
        "audience": "students",
        "cta_text": "Upgrade to Pro",
        "cta_url": "/student/upgrade",
        "highlight": False,
    },
    "pilot": {
        "id": "pilot",
        "name": "College Pilot",
        "price_inr": COLLEGE_PRICE_PER_STUDENT_PER_SEMESTER_INR,
        "price_display": "Rs " + str(COLLEGE_PRICE_PER_STUDENT_PER_SEMESTER_INR),
        "period": "per student / semester",
        "audience": "colleges",
        "cta_text": "Book Free Pilot",
        "cta_url": "/for-colleges",
        "highlight": True,
    },
}

# ============================================================
# HELPER FUNCTIONS
# ============================================================
def get_plan(plan_id):
    """Get plan metadata by ID."""
    return PLANS.get(plan_id.lower())


def get_feature_matrix(plan_id):
    """Get feature matrix for a plan."""
    return FEATURE_MATRIX.get(plan_id.lower(), FEATURE_MATRIX["free"])


def get_college_pilot_cost(student_count, semester_count=1):
    """Calculate college cost for N students over M semesters."""
    return COLLEGE_PRICE_PER_STUDENT_PER_SEMESTER_INR * student_count * semester_count


def get_credit_pack(pack_id):
    """Get a specific credit pack."""
    for pack in CREDIT_PACKS:
        if pack["id"] == pack_id:
            return pack
    return None


def get_plan_for_url_path(path):
    """Determine which plan the visitor is on based on URL."""
    if not path:
        return "free"
    if "pilot" in path or "college" in path:
        return "pilot"
    if "pro" in path or "upgrade" in path:
        return "pro"
    return "free"


# ============================================================
# PITCH MESSAGING (for marketing pages)
# ============================================================
PITCH = {
    "college_headline": "Give every student a shot at Rs 4-8 LPA jobs.",
    "college_subhead": "Prove placement outcomes to NAAC/NBA. For Rs 499 per student per semester.",
    "student_headline": "The cheapest career investment you will ever make.",
    "student_subhead": "Rs 199/month. Unlimited AI coaching, jobs, certificates. Cancel anytime.",
    "value_math": {
        "leetcode_savings": 2500,
        "chatgpt_savings": 1650,
        "credly_savings": 500,
        "mock_drive_savings": 5000,
        "total_value": 20000,
        "college_pays": 499,
        "savings_percent": 97,
    },
}



# ============================================================
# MULTI-CURRENCY HELPERS (uses existing currency-utils.js)
# ============================================================
def price_html(inr_amount, show_period=False, period=""):
    """
    Generate HTML snippet that auto-converts via currency-utils.js.
    Usage in templates: {{ price_html(499, True, "semester") | safe }}
    """
    html = f'<span data-inr="{inr_amount}" class="price-display">Rs {inr_amount:,}</span>'
    if show_period and period:
        html += f' <small class="text-muted">/{period}</small>'
    return html


def format_inr(amount):
    """Format as Rs X,XXX (INR display, used before currency conversion kicks in)."""
    return f"Rs {amount:,}"


# ============================================================
# TEMPLATE CONTEXT BUILDER
# ============================================================
def template_context():
    """
    Returns a dict that templates can receive to build pricing UI.
    All amounts are INR base; currency-utils.js handles display conversion.
    """
    return {
        "plans": PLANS,
        "credit_packs": CREDIT_PACKS,
        "premium_courses": PREMIUM_COURSES,
        "internship_tiers": AI_INTERNSHIP_TIERS,
        "feature_matrix": FEATURE_MATRIX,
        "pitch": PITCH,
        "college_price": COLLEGE_PRICE_PER_STUDENT_PER_SEMESTER_INR,
        "college_price_monthly": COLLEGE_PRICE_PER_STUDENT_PER_MONTH_INR,
        "college_min_seats_monthly": COLLEGE_MIN_SEATS_MONTHLY,
        "student_price": STUDENT_PRO_MONTHLY_INR,
        "college_min_seats": COLLEGE_MIN_SEATS,
        "pilot_weeks": COLLEGE_PILOT_FREE_TRIAL_WEEKS,
        "pilot_cap": COLLEGE_PILOT_FREE_TRIAL_STUDENT_CAP,
    }

if __name__ == "__main__":
    print("=== Charvak Pricing Config ===")
    print()
    print("College Pilot: Rs", COLLEGE_PRICE_PER_STUDENT_PER_SEMESTER_INR, "/ student / semester")
    print("Student Pro:   Rs", STUDENT_PRO_MONTHLY_INR, "/ month")
    print()
    print("Credit Packs:")
    for p in CREDIT_PACKS:
        print("  ", p["name"], "-", p["credits"], "credits for Rs", p["price_inr"])
    print()
    print("Premium Courses:", len(PREMIUM_COURSES))
    print("AI Internships:", len(AI_INTERNSHIP_TIERS))
    print()
    print("Feature matrix:")
    for plan_id, features in FEATURE_MATRIX.items():
        print("  ", plan_id.upper())
        for k, v in features.items():
            print("     ", k, "=", v)

# ============================================================
# SESSION 156: Coaching Center Plans (Admin + Students)
# ============================================================
COACHING_PLANS = {
    "trial": {
        "id": "trial",
        "name": "Free Trial",
        "price_inr": 0,
        "price_display": "Free",
        "period": "14-day trial",
        "student_limit": 10,
        "batch_limit": 1,
        "exam_limit": 1,
        "features": {
            "ielts": False,
            "advanced_assessments": False,
            "naac_reports": False,
            "white_label": False,
            "mock_drives": False,
        },
        "cta_text": "Current Plan",
    },
    "starter": {
        "id": "starter",
        "name": "Starter",
        "price_inr": 2999,
        "price_display": "Rs 2,999",
        "period": "per month",
        "student_limit": 50,
        "batch_limit": 3,
        "exam_limit": 3,
        "features": {
            "ielts": False,
            "advanced_assessments": False,
            "naac_reports": False,
            "white_label": False,
            "mock_drives": True,
        },
        "cta_text": "Upgrade to Starter",
    },
    "growth": {
        "id": "growth",
        "name": "Growth",
        "price_inr": 7999,
        "price_display": "Rs 7,999",
        "period": "per month",
        "student_limit": 200,
        "batch_limit": 10,
        "exam_limit": 999,
        "features": {
            "ielts": True,
            "advanced_assessments": True,
            "naac_reports": True,
            "white_label": False,
            "mock_drives": True,
        },
        "cta_text": "Upgrade to Growth",
    },
    "enterprise": {
        "id": "enterprise",
        "name": "Enterprise",
        "price_inr": 19999,
        "price_display": "Rs 19,999",
        "period": "per month",
        "student_limit": 99999,
        "batch_limit": 999,
        "exam_limit": 999,
        "features": {
            "ielts": True,
            "advanced_assessments": True,
            "naac_reports": True,
            "white_label": True,
            "mock_drives": True,
        },
        "cta_text": "Upgrade to Enterprise",
    },
}

COACHING_STUDENT_PLANS = {
    "free": {"name": "Free", "price_inr": 0, "exam_tracks": 1, "practice_daily": 10, "ai_daily": 5, "mock_monthly": 0, "certs_monthly": 0},
    "exam_prep": {"name": "Exam Prep", "price_inr": 99, "exam_tracks": 1, "practice_daily": -1, "ai_daily": 20, "mock_monthly": 5, "certs_monthly": 1},
    "all_access": {"name": "All-Access", "price_inr": 199, "exam_tracks": 999, "practice_daily": -1, "ai_daily": -1, "mock_monthly": 999, "certs_monthly": 999},
}

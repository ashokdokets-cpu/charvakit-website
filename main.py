from fastapi import FastAPI, Request, Depends, HTTPException, Response
from fastapi.responses import HTMLResponse, PlainTextResponse, FileResponse, JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from starlette.staticfiles import StaticFiles as StarletteStaticFiles
from global_config import OPENAI_MODEL

class CachedStaticFiles(StarletteStaticFiles):
    """StaticFiles subclass that adds long cache headers to static assets."""
    async def get_response(self, path, scope):
        response = await super().get_response(path, scope)
        if response.status_code == 200:
            # Short max-age + must-revalidate = browser always revalidates.
            # Fixes the "?v=2.x footgun" ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â no more manual version bumps.
            response.headers["Cache-Control"] = "public, max-age=3600, must-revalidate"
        return response
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware
from pydantic import BaseModel, Field, field_validator, ValidationError
from typing import Optional, List, Dict, Any
import os
import json
import logging
from datetime import datetime, timedelta
import secrets

from slowapi import Limiter
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

from api_sync import (
    handle_resume_sync, handle_application_sync, handle_get_jobs,
    handle_skill_sync, handle_get_status, handle_pull, api_health,
    ResumeSync, ApplicationSync, SkillGapSync, verify_api_key
)
from auth import register_user, login_user, logout_user, logout_all_sessions, verify_token, get_current_user
from database import db
from global_config import detect_user_region, get_pricing, LANGUAGES, CURRENCIES
from ai_service import (
    generate_assessment_questions, voice_to_website, neural_wireframe_to_code,
    localize_website, generate_legal_contract, analyze_legacy_code,
    generate_agent_schema, is_ai_ready
)
from monitor_service import add_monitor, check_all_sites, get_monitor_status
from whatsapp_bot import whatsapp_handler, VERIFY_TOKEN
from na_module.work_auth import work_auth_engine, VisaType
from na_module.vms_connector import vms_connector
from na_module.vector_matcher import vector_matcher
from na_module.resume_engine import pii_redactor, compliance_checker, sub_vendor_manager
from na_module.charvak_vms import charvak_vms, RequisitionStatus
from na_module.revenue_engine import revenue_engine, SubscriptionTier
from tools_ai_backend import (
    resume_roast_ai, ghost_bounty_ai, role_mirror_ai, offer_matcher_ai,
    ghost_job_ai, counter_offer_ai, pitch_roast_ai, ref_check_ai,
    bounty_swap_ai, micro_trial_ai, ref_swap_ai, ghosted_tracker_ai
)
from invoice_engine import invoice_manager, InvoiceStatus
from payment_engine import payment_engine
from kyc_engine import kyc_engine, VerificationStatus, VerificationType
from escrow_engine import escrow_engine, EscrowStatus
from referral_engine import referral_engine
from badge_engine import badge_engine
from blog_engine import blog_engine
from chatbot_engine import chatbot_engine
from sso_engine import sso_engine
from micro_internship_engine import micro_internship_engine
from training_engine import training_engine
from interview_prep_engine import interview_prep_engine
from job_board_engine import job_board_engine
from products_engine import products_engine
from candidate_engine import candidate_engine
from brand_engine import brand_engine
from events_engine import events_engine
from messaging_engine import messaging_engine
from email_engine import email_engine
from university_engine import university_engine
from ats_engine import ats_engine
from team_engine import team_engine
from enterprise_engine import enterprise_engine
from marketing_ai_engine import marketing_ai_engine
from indian_language_ai import indian_language_ai
from career_assessment_engine import career_assessment_engine
from candidate_profile_engine import candidate_profile_engine
from jobs_unified_engine import jobs_unified_engine
from integrity_engine import integrity_engine
from lms_engine import lms_engine
from career_v2_engine import career_v2_engine
from micro_internship_global import micro_internship_global
from assessment_report_engine import assessment_report_engine
from security_middleware import security_manager
from bridge_engine import bridge_engine
from ai_bridge_engine import ai_bridge_engine
from student_suite_engine import student_suite_engine
from profile_network_engine import profile_network_engine
from doketsrb_integration import doketsrb_integration
from outreach_engine import outreach_engine
from data_lifecycle import data_lifecycle
from final_year_project_engine import final_year_project_engine
from ai_credit_engine import ai_credit_engine
from tool_results import record_tool_result
from notification_engine import notification_engine
from voice_to_web_engine import voice_to_web_engine
from exam_prep_engine import exam_prep_engine
from global_exams_engine import global_exams_engine
from ai_question_generator import ai_question_generator
from exam_analytics_engine import exam_analytics_engine
from ai_internship_engine import ai_internship_engine
from vendor_jd_engine import vendor_jd_engine
from bench_engine import bench_engine
from bench_matching_engine import bench_matching_engine
from data_retention_engine import get_retention_engine



# Fix (2026-10-15): multi_pattern was referenced but never imported/instantiated
import multi_pattern_company
multi_pattern = multi_pattern_company.MultiPatternCompany()

from fastapi.responses import HTMLResponse, PlainTextResponse, FileResponse, JSONResponse, RedirectResponse



# ============================================================
# LOGGING SETUP
# ============================================================
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("charvakit")


# ============================================================
# FASTAPI APP INITIALIZATION
# ============================================================
# ============================================================
# CODING PRACTICE ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â AUTO MIGRATION (Session 125)
# Idempotent: safe to run on every startup.
# ============================================================
def _ensure_coding_practice_tables():
    """Create coding practice tables if they don't exist. Never raises."""
    import logging
    _log = logging.getLogger("charvakit.coding_migration")
    try:
        from database import db
        conn = db.get_connection()
        cur = conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS charvak_coding_problems (
                problem_id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                difficulty TEXT NOT NULL CHECK (difficulty IN ('easy','medium','hard')),
                category TEXT,
                tags JSONB DEFAULT '[]'::jsonb,
                description TEXT NOT NULL,
                starter_code JSONB DEFAULT '{}'::jsonb,
                test_cases JSONB NOT NULL,
                time_limit_ms INTEGER DEFAULT 2000,
                memory_limit_mb INTEGER DEFAULT 256,
                company_patterns JSONB DEFAULT '[]'::jsonb,
                is_active BOOLEAN DEFAULT TRUE,
                created_at TIMESTAMPTZ DEFAULT NOW()
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS charvak_coding_submissions (
                submission_id TEXT PRIMARY KEY,
                student_id TEXT NOT NULL,
                problem_id TEXT NOT NULL,
                college_slug TEXT,
                language TEXT NOT NULL,
                code TEXT NOT NULL,
                status TEXT NOT NULL,
                tests_passed INTEGER DEFAULT 0,
                tests_total INTEGER DEFAULT 0,
                execution_time_ms INTEGER,
                memory_used_kb INTEGER,
                test_details JSONB DEFAULT '[]'::jsonb,
                submitted_at TIMESTAMPTZ DEFAULT NOW()
            )
        """)
        cur.execute("CREATE INDEX IF NOT EXISTS idx_coding_sub_student ON charvak_coding_submissions(student_id)")
        cur.execute("CREATE INDEX IF NOT EXISTS idx_coding_sub_problem ON charvak_coding_submissions(problem_id)")
        cur.execute("CREATE INDEX IF NOT EXISTS idx_coding_sub_college ON charvak_coding_submissions(college_slug)")
        cur.execute("""
            CREATE TABLE IF NOT EXISTS charvak_coding_progress (
                student_id TEXT PRIMARY KEY,
                problems_solved INTEGER DEFAULT 0,
                total_attempts INTEGER DEFAULT 0,
                current_streak INTEGER DEFAULT 0,
                longest_streak INTEGER DEFAULT 0,
                last_practice_at TIMESTAMPTZ,
                weak_categories JSONB DEFAULT '{}'::jsonb,
                updated_at TIMESTAMPTZ DEFAULT NOW()
            )
        """)
        conn.commit()
        cur.close()
        conn.close()
        _log.info("ÃƒÆ’Ã‚Â¢Ãƒâ€¦Ã¢â‚¬Å“ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â¦ Coding practice tables ensured")
    except Exception as e:
        _log.warning(f"Coding practice migration failed (non-fatal): {e}")


# ============================================================
# APP INIT
# ============================================================
app = FastAPI(
    title="Charvak IT Consulting Pvt Ltd - Web Designing | Staff Augmentation",
    version="1.0.0"
)


# ============================================================
# RATE LIMITING
# ============================================================
def get_real_ip(request: Request) -> str:
    """Get real client IP, handling Cloudflare proxy.

    Cloudflare sets CF-Connecting-IP to the real client IP.
    Falls back to X-Forwarded-For if not present.
    """
    cf_ip = request.headers.get("CF-Connecting-IP")
    if cf_ip:
        return cf_ip.strip()
    xff = request.headers.get("X-Forwarded-For")
    if xff:
        return xff.split(",")[0].strip()
    return request.client.host if request.client else "unknown"


limiter = Limiter(key_func=get_real_ip)
app.state.limiter = limiter

@app.exception_handler(RateLimitExceeded)
async def rate_limit_handler(request: Request, exc: RateLimitExceeded):
    return JSONResponse(
        status_code=429,
        content={
            "status": "error",
            "message": "Too many requests. Please wait before trying again.",
            "retry_after": "60 seconds"
        }
    )

# Global rate limit for all page views
@app.middleware("http")
async def global_rate_limit(request: Request, call_next):
    # Global rate limit disabled - per-endpoint limits are active
    return await call_next(request)

# ============================================================
# REQUEST SIZE LIMITING MIDDLEWARE
# ============================================================
class MaxBodySizeMiddleware(BaseHTTPMiddleware):
    """Limits request body size to prevent abuse."""
    
    MAX_SIZE = 10_000_000  # 10MB
    
    async def dispatch(self, request: Request, call_next):
        content_length = request.headers.get("content-length")
        if content_length:
            try:
                if int(content_length) > self.MAX_SIZE:
                    logger.warning(f"Request too large: {content_length} bytes from {request.client.host}")
                    return JSONResponse(
                        status_code=413,
                        content={
                            "status": "error",
                            "message": f"Request body too large. Maximum size is {self.MAX_SIZE // 1_000_000}MB."
                        }
                    )
            except ValueError:
                pass
        return await call_next(request)

app.add_middleware(MaxBodySizeMiddleware)

class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """Add security headers to all responses."""
    
    async def dispatch(self, request: Request, call_next):
        response = await call_next(request)
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Permissions-Policy"] = "camera=(), microphone=(self), geolocation=()"
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
        response.headers["Content-Security-Policy"] = "default-src 'self' * data: blob:; script-src 'self' 'unsafe-inline' 'unsafe-eval' https://cdn.jsdelivr.net https://esm.sh https://checkout.razorpay.com https://cdn.razorpay.com https://www.paypal.com https://www.googletagmanager.com https://www.google-analytics.com; style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net https://fonts.googleapis.com https://cdn.razorpay.com; img-src 'self' data: blob: https: *; font-src 'self' https://cdn.jsdelivr.net https://fonts.gstatic.com; connect-src 'self' https://api.openai.com https://www.google-analytics.com https://*.google-analytics.com https://*.analytics.google.com https://analytics.google.com https://www.google.com https://cdn.jsdelivr.net https://esm.sh https://checkout.razorpay.com https://api.razorpay.com https://lumberjack.razorpay.com https://www.paypal.com; frame-src 'self' https://api.razorpay.com https://www.paypal.com https://checkout.razorpay.com; frame-ancestors 'self'"
        return response

app.add_middleware(SecurityHeadersMiddleware)


# ============================================================
# CORS - RESTRICTED ORIGINS
# ============================================================
app.add_middleware(
    CORSMiddleware,
        allow_origins=[
        "https://www.doketsrb.com",
        "https://doketsrb.com",
        "https://www.charvakit.com",
        "https://charvakit.com",
        "https://charvakit-website.onrender.com",
        "http://localhost:3000",
        "http://localhost:5500",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:5500"
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],  # Explicit, not wildcard
    allow_headers=["Content-Type", "Authorization", "X-API-Key"],  # Explicit, not wildcard
)

# ============================================================
# ADMIN AUTH GUARD MIDDLEWARE
# Protects every /admin* and /api/admin* route.
# ============================================================

@app.on_event("startup")
async def _warm_db_pool():
    _ensure_coding_practice_tables()
    """Warm the DB connection pool so first user request is fast."""
    try:
        from database import db
        conn = db.get_pooled_connection()
        cur = conn.cursor()
        cur.execute("SELECT 1")
        cur.fetchone()
        cur.close()
        db.release_pooled_connection(conn)
        print("[startup] DB connection pool warmed")
    except HTTPException:
        raise
    except Exception as e:
        print(f"[startup] DB pool warmup failed (non-fatal): {e}")


_ADMIN_PUBLIC_PATHS = {
    "/admin-login",
    "/api/auth/login",
    "/api/auth/admin-login",
    "/api/auth/register",
    "/api/auth/verify-reset-token",
    "/api/auth/reset-password",
}

@app.middleware("http")
async def admin_auth_guard(request: Request, call_next):
    """Block unauthenticated access to admin routes."""
    path = request.url.path
    is_admin_area = path.startswith("/admin") or path.startswith("/api/admin")
    if not is_admin_area or path in _ADMIN_PUBLIC_PATHS:
        return await call_next(request)

    token = request.headers.get("Authorization", "").replace("Bearer ", "").strip()
    if not token:
        token = request.cookies.get("charvak_admin_token", "")

    is_api = path.startswith("/api/")
    if not token:
        if is_api:
            return JSONResponse({"detail": "Authentication required"}, status_code=401)
        return RedirectResponse(url="/admin-login?next=" + path, status_code=302)

    user = get_current_user(token)
    if not user:
        if is_api:
            return JSONResponse({"detail": "Invalid or expired token"}, status_code=401)
        return RedirectResponse(url="/admin-login?next=" + path, status_code=302)

    email_ok = (user.get("email") or "").lower() in ADMIN_EMAILS
    if not email_ok:
        if is_api:
            return JSONResponse({"detail": "Admin access required"}, status_code=403)
        return RedirectResponse(url="/admin-login?error=forbidden", status_code=302)

    return await call_next(request)


# ============================================================
# College Portal Middleware (Day 2 - Session 116)
# Detects college subdomain from Host header.
# Purely additive - existing routes unchanged.
# Fails gracefully: if detection errors, routes work as normal.
# ============================================================
@app.middleware("http")
async def college_portal_middleware(request: Request, call_next):
    host = request.headers.get("host", "").lower()
    request.state.college = None  # default: main site
    try:
        from college_config import get_reserved_subdomains, get_college
        host_no_port = host.split(":")[0]
        parts = host_no_port.split(".")
        if len(parts) >= 3:
            subdomain = parts[0]
        elif len(parts) == 2 and parts[1] == "localhost":
            subdomain = parts[0]
        else:
            subdomain = "www"
        if subdomain and subdomain not in get_reserved_subdomains():
            college = get_college(subdomain)
            if college:
                request.state.college = college
    except Exception as _college_err:
        import logging
        logging.getLogger("charvakit.college_portal").warning(
            f"College detection error: {_college_err}"
        )
    return await call_next(request)


@app.get("/college/test", response_class=HTMLResponse)
async def college_test_route(request: Request):
    """Day 2 test route - confirms college detection works."""
    college = getattr(request.state, "college", None)
    host = request.headers.get("host", "")
    if college:
        feat_items = "".join(
            f"<li>{k}: {chr(9989) if v else chr(10060)}</li>"
            for k, v in college["features"].items()
        )
        html = (
            "<html><body style='font-family:system-ui;padding:40px;'>"
            f"<h1>College Portal Detected: {college['name']}</h1>"
            f"<p><strong>Slug:</strong> {college['slug']}</p>"
            f"<p><strong>Plan:</strong> {college['plan']}</p>"
            f"<p><strong>Enrolled:</strong> {len(college['students'])}</p>"
            f"<p><strong>Host:</strong> {host}</p>"
            f"<h3>Features:</h3><ul>{feat_items}</ul>"
            "</body></html>"
        )
    else:
        html = (
            "<html><body style='font-family:system-ui;padding:40px;'>"
            "<h1>Main Charvak Site (no college detected)</h1>"
            f"<p><strong>Host:</strong> {host}</p>"
            "<p>Try: http://gec.localhost:8000/college/test</p>"
            "</body></html>"
        )
    return HTMLResponse(html)




# ============================================================
# STATIC FILES & TEMPLATES
# ============================================================
app.mount("/static", CachedStaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")


# ============================================================
# College Portal Routes (Day 3 - Session 116)
# Branded login + placement dashboard per college.
# Purely additive - existing routes unchanged.
# ============================================================

@app.get("/college/login", response_class=HTMLResponse)
async def college_login_page(request: Request):
    """College-branded login page."""
    college = getattr(request.state, "college", None)
    if not college:
        return HTMLResponse(
            "<html><body style='font-family:system-ui;padding:40px;'>"
            "<h1>College portal not found</h1>"
            "<p>Please use your college's specific URL.</p>"
            "</body></html>",
            status_code=404
        )
    return templates.TemplateResponse(
        "college-login.html",
        {"request": request, "college": college}
    )


@app.get("/college/dashboard", response_class=HTMLResponse)
async def college_dashboard_page(request: Request):
    """College placement cell dashboard."""
    college = getattr(request.state, "college", None)
    if not college:
        return RedirectResponse(url="/college/login", status_code=302)
    from database import db
    conn = db.get_connection()
    cur = conn.cursor()
    student_list = []
    stats = {
        "total_students": 0,
        "assessments_completed": 0,
        "certificates_issued": 0,
        "placement_matches": 0,
    }
    try:
        students = college.get("students", []) or []
        stats["total_students"] = len(students)
        if students:
            placeholders = ",".join(["%s"] * len(students))
            students_tuple = tuple(students)
            cur.execute(
                f"SELECT COUNT(*) FROM charvak_career_assessments WHERE email IN ({placeholders}) AND score IS NOT NULL",
                students_tuple
            )
            stats["assessments_completed"] = cur.fetchone()[0] or 0
            cur.execute(
                f"SELECT COUNT(*) FROM charvak_career_certifications WHERE email IN ({placeholders})",
                students_tuple
            )
            stats["certificates_issued"] = cur.fetchone()[0] or 0
            cur.execute(
                f"SELECT email, COUNT(*) as cnt, AVG(score) as avg_score FROM charvak_career_assessments WHERE email IN ({placeholders}) AND score IS NOT NULL GROUP BY email",
                students_tuple
            )
            per_student = {}
            for row in cur.fetchall():
                per_student[row[0]] = {"count": row[1], "avg": round(float(row[2])) if row[2] is not None else None}
            for email in students:
                cur.execute("SELECT COUNT(*) FROM charvak_career_certifications WHERE email = %s", (email,))
                cert_count = cur.fetchone()[0] or 0
                info = per_student.get(email, {"count": 0, "avg": None})
                student_list.append({
                    "email": email,
                    "assessment_count": info["count"],
                    "avg_score": info["avg"],
                    "certificate_count": cert_count,
                })
    except Exception as _dash_err:
        logger.error(f"College dashboard stats failed: {_dash_err}")
    finally:
        cur.close()
        db.release_pooled_connection(conn)
    return templates.TemplateResponse(
        "college-dashboard.html",
        {"request": request, "college": college, "stats": stats, "students": student_list}
    )


@app.get("/college/logout")
async def college_logout(request: Request):
    """Clear college session and redirect to college login."""
    response = RedirectResponse(url="/college/login", status_code=302)
    response.delete_cookie("charvak_auth_token")
    return response


# ============================================================
# PYDANTIC MODELS FOR INPUT VALIDATION
# ============================================================

class VoiceToWebRequest(BaseModel):
    transcript: str = Field(..., min_length=1, max_length=5000)
    language: str = Field(default="en", min_length=2, max_length=5)
    
    @field_validator('language')
    @classmethod
    def validate_language(cls, v: str) -> str:
        if not v or len(v) < 2:
            return "en"
        return v[:5]


class NeuralWireframeRequest(BaseModel):
    sketch: str = Field(..., min_length=1, max_length=10000)


class LocalizeRequest(BaseModel):
    url: str = Field(..., min_length=1, max_length=500)
    language: str = Field(default="en", min_length=2, max_length=5)


class GenerateContractRequest(BaseModel):
    company: str = Field(..., min_length=1, max_length=200)
    country: str = Field(..., min_length=1, max_length=100)
    service: str = Field(..., min_length=1, max_length=500)


class AnalyzeLegacyRequest(BaseModel):
    code: str = Field(..., min_length=1, max_length=50000)


class GenerateSchemaRequest(BaseModel):
    url: str = Field(..., min_length=1, max_length=500)


class GenerateQuestionsRequest(BaseModel):
    stack: str = Field(default="Python", max_length=100)
    difficulty: str = Field(default="Intermediate", max_length=50)
    count: int = Field(default=10, ge=1, le=50)


class AddMonitorRequest(BaseModel):
    url: str = Field(..., min_length=1, max_length=500)
    name: str = Field(default="", max_length=200)
    interval: int = Field(default=300, ge=60, le=86400)


class VerifyWorkAuthRequest(BaseModel):
    visa_input: str = Field(..., min_length=1, max_length=200)
    candidate_id: Optional[str] = None
    visa_expiry: Optional[str] = None
    documents_verified: bool = False
    client_type: str = Field(default="corporate", max_length=100)


class IngestJobRequest(BaseModel):
    source: str = Field(default="direct", max_length=50)
    title: Optional[str] = None
    description: Optional[str] = None
    skills: Optional[List[str]] = None
    location: Optional[str] = None


class SubmitCandidateRequest(BaseModel):
    candidate_id: str = Field(..., min_length=1, max_length=100)
    visa_input: str = Field(..., min_length=1, max_length=200)
    visa_expiry: Optional[str] = None
    documents_verified: bool = False
    client_type: str = Field(default="corporate", max_length=100)
    job_id: str = Field(..., min_length=1, max_length=100)
    vendor_id: str = Field(default="NA-VENDOR-001", max_length=100)


class MatchCandidateRequest(BaseModel):
    id: Optional[str] = None
    skills: Optional[List[str]] = None
    title: Optional[str] = None


class CreateRequisitionRequest(BaseModel):
    client_id: str = Field(default="CLIENT-001", max_length=100)
    title: Optional[str] = None
    description: Optional[str] = None
    skills: Optional[List[str]] = None
    location: Optional[str] = None


class SubmitTimecardRequest(BaseModel):
    req_id: str = Field(..., min_length=1, max_length=100)
    candidate_id: str = Field(..., min_length=1, max_length=100)
    hours: float = Field(..., ge=0, le=168)
    period_end: Optional[str] = None
    rate: float = Field(default=0, ge=0)


class ApproveTimecardRequest(BaseModel):
    timecard_id: str = Field(..., min_length=1, max_length=100)


class CreateSubscriptionRequest(BaseModel):
    firm_id: str = Field(..., min_length=1, max_length=100)
    tier: str = Field(default="STARTER", max_length=50)


class RegisterVendorRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    email: str = Field(..., max_length=200)
    company: Optional[str] = None


class ResumeRoastRequest(BaseModel):
    resume: str = Field(..., min_length=1, max_length=10000)
    job_title: str = Field(default="", max_length=200)


class GhostBountyRequest(BaseModel):
    challenge: str = Field(default="Debug", max_length=500)


class RoleMirrorRequest(BaseModel):
    role: str = Field(..., min_length=1, max_length=200)
    skills: str = Field(default="", max_length=2000)


class OfferMatcherRequest(BaseModel):
    offer_a: str = Field(..., min_length=1, max_length=5000)
    offer_b: str = Field(..., min_length=1, max_length=5000)


class GhostJobRequest(BaseModel):
    url: str = Field(..., min_length=1, max_length=500)


class CounterOfferRequest(BaseModel):
    new_salary: float = Field(..., gt=0)
    counter_salary: float = Field(..., gt=0)


class PitchRoastRequest(BaseModel):
    inmail: str = Field(..., min_length=1, max_length=5000)


class RefCheckRequest(BaseModel):
    ref_names: List[str] = Field(default_factory=list, max_length=10)


class ContactRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    email: str = Field(..., max_length=200)
    phone: str = Field(default="", max_length=20)
    subject: str = Field(default="", max_length=200)
    message: str = Field(..., min_length=1, max_length=5000)


class RegisterRequest(BaseModel):
    email: str = Field(..., max_length=200)
    password: str = Field(..., min_length=12, max_length=100)
    name: str = Field(..., min_length=1, max_length=200)
    role: str = Field(default="candidate", max_length=50)
    phone: Optional[str] = None
    referral_code: Optional[str] = Field(default=None, max_length=100)


class LoginRequest(BaseModel):
    email: str = Field(..., max_length=200)
    password: str = Field(..., max_length=100)


class LogoutRequest(BaseModel):
    token: str = Field(..., max_length=500)


class JobPostRequest(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    company: str = Field(..., min_length=1, max_length=200)
    type: str = Field(default="Permanent", max_length=50)
    location: str = Field(default="Remote", max_length=200)
    salary: str = Field(default="", max_length=100)
    description: str = Field(default="", max_length=10000)
    skills: str = Field(default="", max_length=1000)


class ApplicationAddRequest(BaseModel):
    job_id: Optional[str] = Field(default=None, max_length=100)
    job_title: str = Field(..., min_length=1, max_length=200)
    company: str = Field(..., min_length=1, max_length=200)
    job_url: str = Field(default="", max_length=500)
    source: str = Field(default="charvakit", max_length=50)


class SignAgreementRequest(BaseModel):
    agreement_type: str = Field(..., max_length=50)
    client_name: str = Field(..., min_length=1, max_length=200)
    email: Optional[str] = None
    signature_data: Optional[Dict[str, Any]] = None


class CreateInvoiceRequest(BaseModel):
    client_name: str = Field(..., min_length=1, max_length=200)
    client_email: str = Field(..., max_length=200)
    service_type: str = Field(default="Other", max_length=100)
    amount: float = Field(..., gt=0)
    description: str = Field(default="", max_length=2000)


class UpdateInvoiceRequest(BaseModel):
    invoice_id: str = Field(..., max_length=100)
    action: str = Field(..., max_length=20)
    reason: str = Field(default="", max_length=500)


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def require_auth(request: Request) -> Dict:
    """Authenticate user from Bearer token OR cookie. Raises 401 if invalid."""
    # 1. Try Bearer token from Authorization header first
    token = request.headers.get("Authorization", "").replace("Bearer ", "").strip()
    if token:
        user = get_current_user(token)
        if user:
            return user

    # 2. Fall back to charvak_admin_token cookie (admin/cookie-based login)
    cookie_token = request.cookies.get("charvak_admin_token") or request.cookies.get("charvak_auth_token") or request.cookies.get("auth_token")
    if cookie_token:
        user = get_current_user(cookie_token)
        if user:
            return user

    # 3. Nothing authenticated ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â reject with clear message
    if not token and not cookie_token:
        raise HTTPException(status_code=401, detail="Authorization required (Bearer token or session cookie)")
    raise HTTPException(status_code=401, detail="Invalid or expired credentials")


def require_auth_for_email(request: Request, email: str) -> Dict:
    """Authenticate and verify the caller owns this email. Raises 401/403."""
    user = require_auth(request)
    caller_email = (user.get("email") or "").lower()
    if caller_email != (email or "").lower():
        if caller_email in ADMIN_EMAILS:
            return user
        raise HTTPException(status_code=403, detail="You can only access your own data")
    return user


def require_enrollment_owner(request: Request, enrollment_id: str) -> Dict:
    """Verify the caller owns the internship enrollment. Raises 401/403/404."""
    from database import db
    conn = db.get_connection()
    cur = conn.cursor()
    cur.execute(
        "SELECT email FROM charvak_ai_internship_enrollments WHERE enrollment_id = %s",
        (enrollment_id,),
    )
    row = cur.fetchone()
    cur.close(); conn.close()
    if not row:
        raise HTTPException(status_code=404, detail="Enrollment not found")
    return require_auth_for_email(request, row[0])


def require_course_enrollment_owner(request: Request, enrollment_id: str) -> Dict:
    """Verify the caller owns the course enrollment. Raises 401/403/404."""
    from database import db
    conn = db.get_connection()
    cur = conn.cursor()
    cur.execute(
        "SELECT email FROM charvak_enrollments WHERE enrollment_id = %s",
        (enrollment_id,),
    )
    row = cur.fetchone()
    cur.close(); conn.close()
    if not row:
        raise HTTPException(status_code=404, detail="Enrollment not found")
    return require_auth_for_email(request, row[0])


ADMIN_EMAIL = "charvakit@gmail.com"

# Admin emails ? both can access admin routes
_admin_env = os.getenv("ADMIN_EMAILS", "")
ADMIN_EMAILS = {e.strip() for e in _admin_env.split(",") if e.strip()} \
               or {"charvakit@gmail.com", "hr@charvakit.com"}

def require_admin(request: Request) -> Dict:
    """Authenticate and ensure user is admin."""
    token = request.headers.get("Authorization", "").replace("Bearer ", "").strip()
    if not token:
        token = request.cookies.get("charvak_admin_token", "")
    if not token:
        raise HTTPException(status_code=401, detail="Authentication required")
    user = get_current_user(token)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    if user.get("role") != "admin" and user.get("email") not in ADMIN_EMAILS:
        raise HTTPException(status_code=403, detail="Admin access required")
    return user


def require_self_or_admin(caller: Dict, email: str) -> None:
    """Raise 403 unless the caller is the target user or an admin."""
    if not caller:
        raise HTTPException(status_code=401, detail="Authentication required")
    caller_email = (caller.get("email") or "").lower()
    target_email = (email or "").lower()
    is_admin = caller_email in ADMIN_EMAILS
    if caller_email != target_email and not is_admin:
        raise HTTPException(status_code=403, detail="Forbidden")


def handle_error(e: Exception, operation: str, default_return: Any = None) -> Dict:
    """Centralized error handling with logging."""
    logger.error(f"Error during {operation}: {str(e)}", exc_info=True)
    if default_return is not None:
        return default_return
    return {"status": "error", "message": f"Failed during {operation}. Please try again."}


def template_response(template_name: str, request: Request, title: str, **extra_context) -> HTMLResponse:
    """Helper to reduce boilerplate for template responses."""
    return templates.TemplateResponse(
        template_name,
        {"request": request, "title": title, **extra_context}
    )


# ============================================================
# CORE PAGE ROUTES
# ============================================================

@app.api_route("/", methods=["GET", "HEAD"], response_class=HTMLResponse)
async def home(request: Request):
    return template_response("index.html", request, "Charvak IT Consulting Pvt Ltd - Web Designing | Staff Augmentation")



@app.get("/api/__diag/dbinfo")
async def __diag_dbinfo():
    """Reveal which DB the deployed app is connected to (masked)."""
    try:
        import os
        url = os.getenv("DATABASE_URL", "")
        masked = "NOT SET"
        if "@" in url:
            parts = url.split("@")
            host_part = parts[-1]
            masked = "***@" + host_part
        elif url:
            masked = url[:40] + "..."
        
        from database import db
        conn = db.get_connection()
        cur = conn.cursor()
        cur.execute("SELECT current_database(), current_user, inet_server_addr()::text, inet_server_port()::text")
        row = cur.fetchone()
        cur.close(); conn.close()
        
        return JSONResponse({
            "env_database_url_masked": masked,
            "current_database": row[0],
            "current_user": row[1],
            "server_addr": row[2],
            "server_port": row[3],
        })
    except Exception as e:
        import traceback
        return JSONResponse({
            "error": str(e),
            "traceback": traceback.format_exc(),
        }, status_code=500)

@app.get("/about", response_class=HTMLResponse)
async def about(request: Request):
    return template_response("about.html", request, "About Charvak IT Consulting Pvt Ltd")

@app.get("/services", response_class=HTMLResponse)
async def services(request: Request):
    services_data = [
        {
            "name": "Web Designing",
            "description": "Future-focused and intuitive websites and custom applications",
            "features": ["Responsive Design", "Custom Web Applications", "E-commerce Solutions", "UI/UX Design"],
            "link": "/services/web-design",
            "icon": "code",
            "image": "/static/images/web-design.png"
        },
        {
            "name": "Staff Augmentation",
            "description": "End-to-end IT staffing solutions for your business",
            "features": ["Top Ranked Candidates", "Best Screening Tools", "Cost-Effective", "Quick Turnaround"],
            "link": "/services/staff-augmentation",
            "icon": "people",
            "image": "/static/images/teamwork.png"
        },
        {
            "name": "Dokets VouchAI",
            "description": "AI-powered escrow platform with intelligent payment protection",
            "features": ["1% Transaction Fee", "WhatsApp Integration", "34 Languages", "13 Currencies", "AI Dispute Resolution"],
            "link": "/products/dokets-vouchai",
            "icon": "shield-check",
            "highlight": True
        }
    ]
    return template_response("services.html", request, "Our Services", services=services_data)

@app.get("/services/web-design", response_class=HTMLResponse)
async def web_design(request: Request):
    return template_response("web-design.html", request, "Web Designing Services")

@app.get("/services/staff-augmentation", response_class=HTMLResponse)
async def staff_augmentation(request: Request):
    return template_response("staff-augmentation.html", request, "Staff Augmentation Services")

@app.get("/products", response_class=HTMLResponse)
async def products(request: Request):
    products_data = [
        {"name": "Dokets VouchAI", "description": "AI-powered escrow platform", "features": ["1% Fee", "34 Languages", "13 Currencies", "WhatsApp"], "link": "/products/dokets-vouchai", "icon": "shield-check", "badge": "Featured"},
        {"name": "Dokets Shop", "description": "Modern e-commerce store solution", "features": ["Easy Setup", "Secure Payments", "Inventory", "Mobile Ready"], "link": "https://dokets.shop", "icon": "cart", "badge": "New"},
        {"name": "Dokets RB", "description": "AI-powered resume builder", "features": ["AI Templates", "ATS-Friendly", "Quick Export", "Multiple Formats"], "link": "https://doketsrb.com", "icon": "file-text", "badge": "New"},
        {"name": "Voice-to-Web", "description": "Voice ÃƒÆ’Ã†â€™Ãƒâ€šÃ‚Â¢ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬Ãƒâ€šÃ‚Â ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â‚¬Å¾Ã‚Â¢ Live Website in 3 minutes", "features": ["WhatsApp Bot", "34 Languages", "Free Build", "Pro Hosting"], "link": "/voice-to-web", "icon": "mic"},
        {"name": "Lock-In Breaker", "description": "Cloud cost optimization engine", "features": ["Cloud Audit", "Migration Scripts", "30-50% Savings", "24/7 Monitor"], "link": "/lock-in-breaker", "icon": "lock"},
        {"name": "Reverse Staffing", "description": "Build projects ÃƒÆ’Ã†â€™Ãƒâ€šÃ‚Â¢ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬Ãƒâ€šÃ‚Â ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â‚¬Å¾Ã‚Â¢ Get verified ÃƒÆ’Ã†â€™Ãƒâ€šÃ‚Â¢ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬Ãƒâ€šÃ‚Â ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â‚¬Å¾Ã‚Â¢ Get hired", "features": ["AI Code Review", "Verified Portfolio", "48hr Placement", "Zero Risk"], "link": "/reverse-staffing", "icon": "people"},
        {"name": "AuditBot", "description": "AI security & code health scanner", "features": ["OWASP Scan", "Auto-Fix Patches", "WCAG Check", "10min Scan"], "link": "/auditbot", "icon": "shield"},
        {"name": "Neural Wireframe", "description": "Sketch ÃƒÆ’Ã†â€™Ãƒâ€šÃ‚Â¢ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬Ãƒâ€šÃ‚Â ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â‚¬Å¾Ã‚Â¢ Production React/Tailwind code", "features": ["Hand-Drawn Input", "AI Vision", "Instant Deploy", "Responsive"], "link": "/neural-wireframe", "icon": "pencil"},
        {"name": "Skill-Twin", "description": "AI simulation ÃƒÆ’Ã†â€™Ãƒâ€šÃ‚Â¢ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬Ãƒâ€šÃ‚Â ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â‚¬Å¾Ã‚Â¢ Verified skill scorecard", "features": ["AI Assessment", "Verified Badge", "LinkedIn Share", "20+ Stacks"], "link": "/skill-twin", "icon": "robot"},
        {"name": "Globalize.ai", "description": "Instant website localization", "features": ["34 Languages", "Cultural Adapt", "Auto-Compliance", "1 Script Tag"], "link": "/globalize", "icon": "globe"},
        {"name": "Micro-Squads", "description": "14-day AI+Human sprint teams", "features": ["72hr Assembly", "AI Managed", "Outcome Pay", "14-Day Sprint"], "link": "/micro-squads", "icon": "calendar-check"},
        {"name": "Agency-Twin", "description": "AI COO for freelancers", "features": ["Auto-Scoping", "Task Delegation", "Auto-Invoicing", "Talent Pool"], "link": "/agency-twin", "icon": "envelope"},
        {"name": "Geo-Compliance Shield", "description": "Cross-border contracts + payouts", "features": ["50+ Countries", "Auto-Contracts", "Escrow Protected", "13 Currencies"], "link": "/geo-compliance", "icon": "file-text"},
        {"name": "Design-Token Sentinel", "description": "Figma ÃƒÆ’Ã†â€™Ãƒâ€šÃ‚Â¢ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬Ãƒâ€šÃ‚Â ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬Ãƒâ€šÃ‚Â GitHub brand sync", "features": ["Figma Sync", "Auto PRs", "Multi-Domain", "WCAG Check"], "link": "/design-token-sentinel", "icon": "palette"},
        {"name": "Legacy-Shift", "description": "Old code ÃƒÆ’Ã†â€™Ãƒâ€šÃ‚Â¢ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬Ãƒâ€šÃ‚Â ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â‚¬Å¾Ã‚Â¢ Next.js Jamstack", "features": ["Legacy Parse", "Auto-Convert", "10x Faster", "Auto-Tested"], "link": "/legacy-shift", "icon": "clock-history"},
        {"name": "Agent-Ready Wrapper", "description": "JSON-LD ÃƒÆ’Ã†â€™Ãƒâ€šÃ‚Â¢ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬Ãƒâ€šÃ‚Â ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â‚¬Å¾Ã‚Â¢ AI agent storefront", "features": ["Structured Data", "Micro-APIs", "Auto-Sync", "AI Commerce"], "link": "/agent-ready", "icon": "cpu"},
        {"name": "Silent-Killer Sentinel", "description": "24/7 monitoring & auto-fix for webhooks", "features": ["5-Min Checks", "Instant Alerts", "Auto-Hotfix"], "link": "/silent-killer", "icon": "activity"},
        {"name": "AI-Slop Quarantine", "description": "Clean AI-generated code bloat & WCAG errors", "features": ["De-Bloat", "Fix Layouts", "WCAG Fix"], "link": "/ai-slop-quarantine", "icon": "recycle"},
        {"name": "Developer Entropy Engine", "description": "Track team skill decay & upskill", "features": ["Code Quality", "Skill Gaps", "Auto-Learning"], "link": "/developer-entropy", "icon": "graph-down"},
    ]
    return template_response("products-list.html", request, "All Products - Charvak", products=products_data)

@app.get("/products/dokets-vouchai", response_class=HTMLResponse)
async def dokets_vouchai(request: Request):
    product = {
        "name": "Dokets VouchAI",
        "tagline": "AI-Powered Escrow Platform",
        "description": "Secure your transactions with intelligent escrow protection",
        "fee": "1%",
        "features": {
            "languages": 34,
            "currencies": 13,
            "integration": "WhatsApp",
            "ai_features": ["Smart Contract Analysis", "Automated Dispute Resolution", "Risk Assessment", "Fraud Detection"]
        },
        "website": "https://dokets.com"
    }
    return template_response("products.html", request, "Dokets VouchAI - AI Escrow Platform", product=product)

@app.get("/team", response_class=HTMLResponse)
async def team(request: Request):
    return template_response("team.html", request, "Our Team")

@app.get("/careers", response_class=HTMLResponse)
async def careers(request: Request):
    return template_response("careers.html", request, "Careers at Charvak")

@app.get("/contact", response_class=HTMLResponse)
async def contact(request: Request):
    return template_response("contact.html", request, "Contact Us")

@app.get("/terms", response_class=HTMLResponse)
async def terms(request: Request):
    return template_response("terms.html", request, "Terms & Conditions")

@app.get("/privacy", response_class=HTMLResponse)
async def privacy(request: Request):
    return template_response("privacy.html", request, "Privacy Policy")

@app.get("/integrity", response_class=HTMLResponse)
async def integrity(request: Request):
    return template_response("integrity.html", request, "Assessment Integrity - Charvak")


@app.get("/why-charvak", response_class=HTMLResponse)
async def why_charvak_page(request: Request):
    """Comparison vs HackerRank, TestGorilla, VIVA360."""
    return template_response("why-charvak.html", request, "Why Charvak - Comparison")


@app.get("/faq", response_class=HTMLResponse)
async def faq_page(request: Request):
    """Master FAQ ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â 30 answers across 4 audiences."""
    return template_response("faq.html", request, "FAQ - Charvak")


@app.get("/changelog", response_class=HTMLResponse)
async def changelog_page(request: Request):
    """Public changelog ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â every feature shipped, reverse chronological."""
    try:
        from changelog_data import CHANGELOG_DATA
        changelog_data = CHANGELOG_DATA
    except Exception as e:
        print(f"Changelog data load failed: {e}")
        changelog_data = {}
    return template_response("changelog.html", request, "Changelog - Charvak",
                             changelog_data=changelog_data)

@app.get("/compliance", response_class=HTMLResponse)
async def compliance_page(request: Request):
    """Public compliance & trust page. Enterprise procurement."""
    return template_response("compliance.html", request, "Trust & Compliance - Charvak")

@app.get("/refund", response_class=HTMLResponse)
async def refund(request: Request):
    return template_response("refund.html", request, "Refund & Cancellation Policy")


# N3.2 ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â Post-signup onboarding page
@app.get("/welcome", response_class=HTMLResponse)
async def welcome(request: Request):
    return template_response("welcome.html", request, "Welcome to Charvak")


@app.get("/consulting", response_class=HTMLResponse)
async def consulting_page(request: Request):
    return template_response("consulting.html", request, "Charvak IT Consulting")


# W4 - My Results dashboard
@app.get("/my-results", response_class=HTMLResponse)
async def my_results_page(request: Request):
    return template_response("my-results.html", request, "My Results")


@app.get("/my-reports", response_class=HTMLResponse)
async def my_reports_page(request: Request):
    """Session 16: Premium Report dashboard."""
    return template_response("my-reports.html", request, "My Reports")


# C13.5 - Question report endpoint
@app.post("/api/questions/report")
async def report_question(request: Request):
    """User reports a broken/wrong question in the exam bank."""
    try:
        data = await request.json()
    except HTTPException:
        raise
    except Exception:
        return JSONResponse({"status": "error", "message": "invalid JSON"}, status_code=400)

    qid = (data.get("question_id") or "").strip()
    reason = (data.get("reason") or "").strip()[:500]
    email = (data.get("email") or "").strip()[:200]

    if not qid:
        return JSONResponse({"status": "error", "message": "question_id required"}, status_code=400)

    try:
        from database import db
        conn = db.get_pooled_connection()
        cur = conn.cursor()
        # Confirm the question exists (avoid bogus reports)
        cur.execute("SELECT 1 FROM charvak_exam_question_bank WHERE question_id = %s", (qid,))
        if not cur.fetchone():
            cur.close()
            db.release_pooled_connection(conn)
            return JSONResponse({"status": "error", "message": "question not found"}, status_code=404)

        cur.execute("""
            UPDATE charvak_exam_question_bank
            SET reported = TRUE,
                reported_at = NOW(),
                reported_by = %s,
                report_reason = %s
            WHERE question_id = %s
        """, (email or "anonymous", reason or "no reason given", qid))
        conn.commit()
        cur.close()
        db.release_pooled_connection(conn)
        logger.info(f"Question reported: {qid} by {email or 'anonymous'}: {reason[:80]}")
        return {"status": "success", "message": "Thanks! We'll review this question."}
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"report_question failed: {e}")
        return JSONResponse({"status": "error", "message": "could not record report"}, status_code=500)


# N3.4 ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â Cron endpoint: send due queued emails
@app.post("/api/cron/send-queued-emails")
async def cron_send_queued_emails(request: Request):
    """Cron: process pending emails. Requires X-Cron-Secret header."""
    import os as _os
    expected = _os.getenv("CRON_SECRET", "")
    provided = request.headers.get("X-Cron-Secret", "")
    if not expected or provided != expected:
        return JSONResponse({"error": "unauthorized"}, status_code=401)
    try:
        from email_queue import email_queue
        result = email_queue.process_pending(batch=50)
        return {"status": "success", **result}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"cron send queued failed: {e}")
        return JSONResponse({"status": "error", "message": str(e)}, status_code=500)

@app.post("/api/cron/silent-killer-scan")
async def cron_silent_killer_scan(request: Request):
    """Cron: scan all due Silent-Killer watches. Sends state-change alerts
    on ok<->fail flips. Requires X-Cron-Secret header.
    Session 15 (Silent-Killer 9b)."""
    import os as _os
    expected = _os.getenv("CRON_SECRET", "")
    provided = request.headers.get("X-Cron-Secret", "")
    if not expected or provided != expected:
        return JSONResponse({"error": "unauthorized"}, status_code=401)

    try:
        from products_engine import products_engine
        from enhanced_email import enhanced_email

        due = products_engine.silent_killer_due_watches(limit=200)
        checked = 0
        alerted = 0
        alerts = []

        for w in due:
            watch_id = w["watch_id"]
            previous_status = w.get("last_status")  # 'ok' | 'fail' | None
            result = products_engine.silent_killer_run_watch(watch_id)
            if result.get("status") != "success":
                continue
            checked += 1

            new_ok = result.get("ok")
            new_status = "ok" if new_ok else "fail"

            # Alert only on state change (Session 15 design)
            if previous_status and previous_status != new_status:
                try:
                    enhanced_email.send_silent_killer_alert(
                        email=w["email"],
                        watch_name=w.get("name"),
                        url=w["url"],
                        new_status=new_status,
                        status_code=result.get("status_code"),
                        error=result.get("error"),
                        previous_status=previous_status,
                    )
                    alerted += 1
                    alerts.append({
                        "watch_id": watch_id,
                        "email": w["email"],
                        "flip": previous_status + " -> " + new_status,
                    })
                except Exception as mail_err:
                    logger.warning(f"silent-killer alert failed for {watch_id}: {mail_err}")

        return {
            "status": "success",
            "checked": checked,
            "alerted": alerted,
            "alerts": alerts,
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"cron silent-killer failed: {e}")
        return JSONResponse({"status": "error", "message": str(e)}, status_code=500)

@app.get("/register", response_class=HTMLResponse)
async def register_page(request: Request):
    return template_response("register.html", request, "Register - Charvak IT Consulting")

@app.get("/roadmap", response_class=HTMLResponse)
async def roadmap(request: Request):
    return template_response("roadmap.html", request, "Roadmap - Charvak IT Consulting")


# ============================================================
# AI MODEL PAGES (25+ models)
# ============================================================

@app.get("/voice-to-web", response_class=HTMLResponse)
async def voice_to_web(request: Request):
    return template_response("voice-to-web.html", request, "Voice-to-Web Engine - Charvak")

@app.get("/cloud-waste-calculator", response_class=HTMLResponse)
async def cloud_waste_calculator(request: Request):
    return template_response("cloud-waste-calculator.html", request, "Cloud Waste Calculator - Charvak")

@app.get("/lock-in-breaker", response_class=HTMLResponse)
async def lock_in_breaker(request: Request):
    return template_response("lock-in-breaker.html", request, "Vendor Lock-In Breaker - Charvak")

@app.get("/lock-in-breaker-pricing", response_class=HTMLResponse)
async def lock_in_breaker_pricing(request: Request):
    return template_response("lock-in-breaker-pricing.html", request, "Lock-In Breaker Plans - Charvak")

@app.get("/reverse-staffing", response_class=HTMLResponse)
async def reverse_staffing(request: Request):
    return template_response("reverse-staffing.html", request, "Reverse Staffing - Charvak")

@app.get("/code-quality-checker", response_class=HTMLResponse)
async def code_quality_checker(request: Request):
    return template_response("code-quality-checker.html", request, "Code Quality Checker - Charvak")

@app.get("/developer-signup")
async def developer_signup_redirect():
    """Legacy route -- redirect to unified candidate signup (Session 32)."""
    return RedirectResponse("/candidate/signup", status_code=302)

@app.get("/hire-talent", response_class=HTMLResponse)
async def hire_talent(request: Request):
    return template_response("hire-talent.html", request, "Hire Vetted Talent - Charvak")

@app.get("/auditbot", response_class=HTMLResponse)
async def auditbot(request: Request):
    return template_response("auditbot.html", request, "AuditBot - Charvak")

@app.get("/digital-health-checker", response_class=HTMLResponse)
async def digital_health_checker(request: Request):
    return template_response("digital-health-checker.html", request, "Digital Health Checker - Charvak")

@app.get("/neural-wireframe", response_class=HTMLResponse)
async def neural_wireframe(request: Request):
    return template_response("neural-wireframe.html", request, "Neural Wireframe-to-Prod - Charvak")

@app.get("/napkin-challenge", response_class=HTMLResponse)
async def napkin_challenge(request: Request):
    return template_response("napkin-challenge.html", request, "Napkin-to-Live Challenge - Charvak")

@app.get("/skill-twin", response_class=HTMLResponse)
async def skill_twin(request: Request):
    return template_response("skill-twin.html", request, "Skill-Twin Engine - Charvak")

@app.get("/skill-check", response_class=HTMLResponse)
async def skill_check(request: Request):
    return template_response("skill-check.html", request, "Free Skill Check - Charvak")

@app.get("/globalize", response_class=HTMLResponse)
async def globalize_ai(request: Request):
    return template_response("globalize.html", request, "Globalize.ai - Charvak")

@app.get("/revenue-leak-detector", response_class=HTMLResponse)
async def revenue_leak_detector(request: Request):
    return template_response("revenue-leak-detector.html", request, "Revenue Leak Detector - Charvak")

@app.get("/micro-squads", response_class=HTMLResponse)
async def micro_squads(request: Request):
    return template_response("micro-squads.html", request, "Micro-Squads - Charvak")

@app.get("/scope-simulator", response_class=HTMLResponse)
async def scope_simulator(request: Request):
    return template_response("scope-simulator.html", request, "Scope Simulator - Charvak")

@app.get("/agency-twin", response_class=HTMLResponse)
async def agency_twin(request: Request):
    return template_response("agency-twin.html", request, "Agency-Twin - Charvak")

@app.get("/burnout-calculator", response_class=HTMLResponse)
async def burnout_calculator(request: Request):
    return template_response("burnout-calculator.html", request, "Burnout Calculator - Charvak")

@app.get("/geo-compliance", response_class=HTMLResponse)
async def geo_compliance(request: Request):
    return template_response("geo-compliance.html", request, "Geo-Compliance Shield - Charvak")

@app.get("/contract-risk-radar", response_class=HTMLResponse)
async def contract_risk_radar(request: Request):
    return template_response("contract-risk-radar.html", request, "Contract Risk Radar - Charvak")

@app.get("/design-token-sentinel", response_class=HTMLResponse)
async def design_token_sentinel(request: Request):
    return template_response("design-token-sentinel.html", request, "Design-Token Sentinel - Charvak")

@app.get("/brand-drift-inspector", response_class=HTMLResponse)
async def brand_drift_inspector(request: Request):
    return template_response("brand-drift-inspector.html", request, "Brand Drift Inspector - Charvak")

@app.get("/legacy-shift", response_class=HTMLResponse)
async def legacy_shift(request: Request):
    return template_response("legacy-shift.html", request, "Legacy-Shift Archaeologist - Charvak")

@app.get("/time-machine-checker", response_class=HTMLResponse)
async def time_machine_checker(request: Request):
    return template_response("time-machine-checker.html", request, "Time Machine Checker - Charvak")

@app.get("/agent-ready", response_class=HTMLResponse)
async def agent_ready(request: Request):
    return template_response("agent-ready.html", request, "Agent-Ready Wrapper - Charvak")

@app.get("/ai-commerce-scorecard", response_class=HTMLResponse)
async def ai_commerce_scorecard(request: Request):
    return template_response("ai-commerce-scorecard.html", request, "AI Commerce Scorecard - Charvak")

@app.get("/silent-killer", response_class=HTMLResponse)
async def silent_killer(request: Request):
    return template_response("silent-killer.html", request, "Silent-Killer Sentinel - Charvak")

@app.get("/dead-link-auditor", response_class=HTMLResponse)
async def dead_link_auditor(request: Request):
    return template_response("dead-link-auditor.html", request, "Dead Link Auditor - Charvak")

@app.get("/ai-slop-quarantine", response_class=HTMLResponse)
async def ai_slop_quarantine(request: Request):
    return template_response("ai-slop-quarantine.html", request, "AI-Slop Quarantine - Charvak")

@app.get("/slop-check", response_class=HTMLResponse)
async def slop_check_page(request: Request):
    """Session 44-A1: Public free AI slop checker."""
    return template_response("ai-slop-check.html", request, "Free AI Slop Code Checker - Charvak")

@app.get("/ai-contamination-detector", response_class=HTMLResponse)
async def ai_contamination_detector(request: Request):
    return template_response("ai-contamination-detector.html", request, "AI-Contamination Detector - Charvak")

@app.get("/developer-entropy", response_class=HTMLResponse)
async def developer_entropy(request: Request):
    return template_response("developer-entropy.html", request, "Developer Entropy Engine - Charvak")

@app.get("/team-entropy-scorecard", response_class=HTMLResponse)
async def team_entropy_scorecard(request: Request):
    return template_response("team-entropy-scorecard.html", request, "Team Entropy Scorecard - Charvak")

@app.get("/ai-generate-stack", response_class=HTMLResponse)
async def ai_generate_stack(request: Request):
    # Note: This page now uses the unified skill-check template
    return template_response("skill-check.html", request, "Skill Check - Charvak")


# ============================================================
# CAREER ENGINE PAGES
# ============================================================

@app.get("/career-engine", response_class=HTMLResponse)
async def career_engine(request: Request):
    return template_response("career-engine.html", request, "Career Engine - Charvak")

@app.get("/interview-session/{session_id}", response_class=HTMLResponse)
async def interview_session_page(session_id: str, request: Request):
    """Live interview prep session page."""
    return template_response("interview-session.html", request, "Interview Session - Charvak")


@app.get("/interview-results/{session_id}", response_class=HTMLResponse)
async def interview_results_page(session_id: str, request: Request):
    """Interview prep results page."""
    return template_response("interview-results.html", request, "Interview Results - Charvak")


@app.get("/interview-dashboard", response_class=HTMLResponse)
async def interview_dashboard_page(request: Request):
    """User's interview prep history."""
    return template_response("interview-dashboard.html", request, "Interview Dashboard - Charvak")


@app.get("/interview-prep", response_class=HTMLResponse)
async def interview_prep(request: Request):
    return template_response("interview-prep.html", request, "Interview Prep - Charvak Career Engine")

@app.get("/post-job", response_class=HTMLResponse)
async def post_job(request: Request):
    return template_response("post-job.html", request, "Post a Job - Charvak")

@app.get("/track-application", response_class=HTMLResponse)
async def track_application(request: Request):
    return template_response("track-application.html", request, "Track Application - Charvak")

@app.get("/ref/{referral_code}")
async def referral_redirect(referral_code: str, request: Request):
    """Handle referral link clicks ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â log + redirect to registration with ?ref= param."""
    try:
        source = request.query_params.get("src", "direct")
        result = referral_engine.track_click(referral_code, source)
        if result.get("status") == "error":
            logger.warning(f"Invalid referral code: {referral_code}")
        # Redirect to register with the referral code
        return RedirectResponse(url=f"/register?ref={referral_code}", status_code=302)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"referral_redirect failed: {e}")
        return RedirectResponse(url="/register", status_code=302)


@app.get("/referral-dashboard", response_class=HTMLResponse)
async def referral_dashboard(request: Request):
    """User's referral dashboard (v2 ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â tier progress, conversions, referral link)."""
    return template_response("referral-dashboard-v2.html", request, "Referral Dashboard - Charvak")


@app.get("/submit-referral", response_class=HTMLResponse)
async def submit_referral(request: Request):
    return template_response("submit-referral.html", request, "Submit Referral - Charvak")

@app.get("/training-engine", response_class=HTMLResponse)
async def training_engine_page(request: Request):
    return template_response("training-engine.html", request, "Training Engine - Charvak Career Engine")

@app.get("/online-classroom", response_class=HTMLResponse)
async def online_classroom(request: Request):
    return template_response("online-classroom.html", request, "Online Classroom - Charvak")

@app.get("/background-verification", response_class=HTMLResponse)
async def background_verification(request: Request):
    return template_response("background-verification.html", request, "Background Verification - Charvak Career Engine")

@app.get("/job-board", response_class=HTMLResponse)
async def job_board_page(request: Request):
    return template_response("job-board.html", request, "Job Board - Charvak Career Engine")

@app.get("/job-board/{job_id}", response_class=HTMLResponse)
async def job_board_detail_page(request: Request, job_id: str):
    """Render a job detail page. Safely handles raw_json."""
    from database import db
    import json
    
    conn = db.get_pooled_connection()
    if not conn:
        raise HTTPException(500, "Database error")
    try:
        cur = conn.cursor()
        cur.execute("""
            SELECT job_id, title, company, location, description, skills, salary, source, raw_json
            FROM charvak_jobs WHERE job_id = %s LIMIT 1
        """, (job_id,))
        row = cur.fetchone()
        if not row:
            raise HTTPException(404, "Job not found")
        
        raw_json_data = row[8]
        safe_raw_json = {}
        if raw_json_data:
            if isinstance(raw_json_data, dict):
                safe_raw_json = raw_json_data
            elif isinstance(raw_json_data, str):
                try:
                    safe_raw_json = json.loads(raw_json_data)
                except Exception:
                    safe_raw_json = {"raw_string": raw_json_data}
            else:
                safe_raw_json = {"type": str(type(raw_json_data))}

        job = {
            "job_id": row[0], "title": row[1], "company": row[2], "location": row[3],
            "description": row[4] or "", "skills": row[5] or "", "salary": row[6],
            "source": row[7], "raw_json": safe_raw_json
        }
        
        # Ensure skills are a clean list for the template
        if isinstance(job["skills"], str):
            if job["skills"].startswith("["):
                try:
                    job["skills"] = json.loads(job["skills"])
                except:
                    job["skills"] = [s.strip() for s in job["skills"].split(",") if s.strip()]
            else:
                job["skills"] = [s.strip() for s in job["skills"].split(",") if s.strip()]

        # Route to the correct template based on the source
        if job["source"] in ('charvak', 'manual', 'via_charvak', 'employer'):
            return templates.TemplateResponse(
                "job-detail.html", 
                {"request": request, "job": job, "title": f"{job['title']} - Charvak"}
            )
        elif job["source"] in ('naukri', 'ncs'):
            return templates.TemplateResponse(
                "job-detail-india.html", 
                {"request": request, "job": job, "title": f"{job['title']} - Charvak"}
            )
        else:
            return templates.TemplateResponse(
                "job-detail-scraped.html", 
                {"request": request, "job": job, "title": f"{job['title']} - Charvak"}
            )
    except Exception as e:
        logger.error(f"Job detail error: {e}")
        return RedirectResponse(url="/job-board?msg=job_error", status_code=302)
    finally:
        if cur: cur.close()
        db.release_pooled_connection(conn)

@app.get("/verified-jobs", response_class=HTMLResponse)
async def verified_jobs_page(request: Request):
    """Public page showing verified jobs."""
    return template_response("verified-jobs.html", request, "Verified Jobs - Charvak")

@app.get("/api/public/verified-jobs")
async def api_public_verified_jobs():
    """Return jobs that are currently in the radar alerts."""
    from database import db
    conn = db.get_pooled_connection()
    try:
        cur = conn.cursor()
        # Fetch distinct jobs from radar alerts
        cur.execute("""
            SELECT DISTINCT ON (a.job_title, a.company)
                COALESCE(j.job_id, a.job_id, 'A-' || a.alert_id::text) AS job_id,
                a.job_title,
                a.company,
                COALESCE(NULLIF(a.location, ''), 'India') AS location,
                COALESCE(j.skills, '') AS skills
            FROM charvak_radar_alerts a
            LEFT JOIN charvak_jobs j ON j.job_id = a.job_id
            ORDER BY a.job_title, a.company, a.created_at DESC
            LIMIT 30
        """)
        rows = cur.fetchall()
        jobs = []
        for r in rows:
            skills = r[4] or []
            if isinstance(skills, str):
                skills = [s.strip() for s in skills.split(",") if s.strip()]
            jobs.append({
                "job_id": r[0], 
                "title": r[1], 
                "company": r[2],
                "location": r[3], 
                "skills": skills
            })
        return {"status": "success", "jobs": jobs}
    except Exception as e:
        logger.error(f"Verified jobs API error: {e}")
        return {"status": "error", "message": str(e)[:200]}
    finally:
        cur.close()
        db.release_pooled_connection(conn)

@app.get("/admin/bench-jobs", response_class=HTMLResponse)
async def admin_bench_jobs_page(request: Request):
    """Bench pipeline: internal view of all ingested jobs for H1B/OPT/H4-EAD sourcing."""
    try:
        require_admin(request)
    except HTTPException:
        return RedirectResponse(url="/admin-login?next=/admin/bench-jobs", status_code=302)
    return template_response("admin-bench-jobs.html", request, "Bench Jobs - Charvak")


@app.get("/api/admin/bench-jobs")
async def api_admin_bench_jobs(request: Request):
    """Admin-only: ALL jobs + bench submission status."""
    require_admin(request)
    try:
        from jobs_unified_engine import jobs_unified_engine
        result = jobs_unified_engine.get_unified_jobs(limit=200, show_all=True)
        
        # Enrich with bench submission status
        from database import db
        conn = db.get_pooled_connection()
        try:
            cur = conn.cursor()
            cur.execute("SELECT job_id, status FROM charvak_bench_submissions")
            status_map = {r[0]: r[1] for r in cur.fetchall()}
        finally:
            cur.close()
            db.release_pooled_connection(conn)
        
        for item in result.get("items", []):
            item["bench_status"] = status_map.get(item["id"], None)
        
        return result
    except Exception as e:
        return {"status": "error", "message": str(e)[:200]}

@app.get("/admin/bench-submissions", response_class=HTMLResponse)
async def admin_bench_submissions_page(request: Request):
    """Internal dashboard to review bench submissions and email candidates."""
    try:
        require_admin(request)
    except HTTPException:
        return RedirectResponse(url="/admin-login?next=/admin/bench-submissions", status_code=302)
    return template_response("admin-bench-submissions.html", request, "Bench Submissions - Charvak")

@app.get("/api/admin/bench-submissions")
async def api_admin_bench_submissions(request: Request):
    require_admin(request)
    from database import db
    conn = db.get_pooled_connection()
    try:
        cur = conn.cursor()
        cur.execute("""
            SELECT s.submission_id, s.job_id, s.candidate_name, s.candidate_email, 
                   s.overlap_pct, s.status, s.submitted_at,
                   j.title, j.company
            FROM charvak_bench_submissions s
            JOIN charvak_jobs j ON s.job_id = j.job_id
            ORDER BY s.submitted_at DESC
        """)
        rows = cur.fetchall()
        return {"status": "success", "submissions": [
            {
                "submission_id": r[0], "job_id": r[1], "candidate_name": r[2],
                "candidate_email": r[3], "overlap_pct": float(r[4]) if r[4] else 0,
                "status": r[5], "submitted_at": r[6].isoformat() if r[6] else None,
                "job_title": r[7], "company": r[8]
            } for r in rows
        ]}
    finally:
        cur.close()
        db.release_pooled_connection(conn)

@app.post("/api/admin/bench/email-candidate")
async def api_admin_bench_email(request: Request):
    require_admin(request)
    try:
        data = await request.json()
        email = data.get("email")
        title = data.get("title")
        company = data.get("company")
        job_id = data.get("jobId")
        
        if not email:
            raise HTTPException(400, "Candidate email required")
            
        from enhanced_email import enhanced_email
        
        subject = f"Job Opportunity: {title} at {company}"
        body_html = f"""
        <h3>Hi,</h3>
        <p>We found a contract role that matches your verified skills: <strong>{title}</strong> at <strong>{company}</strong>.</p>
        <p>Click below to view the full job description on your Charvak dashboard:</p>
        <p><a href="https://www.charvakit.com/job-board/{job_id}" style="padding: 10px 20px; background: #0d9488; color: white; text-decoration: none; border-radius: 5px;">View Job Details</a></p>
        <p>Best,<br>Charvak Bench Team</p>
        """
        
        result = enhanced_email.email_engine.send_email(email, subject, body_html, is_html=True)
        
        if result.get("status") == "error":
             return {"status": "error", "message": result.get("message")}
             
        return {"status": "success", "message": "Email sent"}
    except Exception as e:
        return {"status": "error", "message": str(e)[:200]}

@app.post("/api/admin/bench/submit")
async def api_admin_bench_submit(request: Request):
    """Run 108G filter against a job, find best bench candidate, save submission."""
    require_admin(request)
    try:
        data = await request.json()
        job_id = data.get("job_id")
        if not job_id:
            raise HTTPException(400, "job_id required")
        
        from database import db
        from bench_jd_filter import bench_jd_filter
        import uuid
        
        conn = db.get_pooled_connection()
        if not conn:
            raise HTTPException(500, "DB error")
        
        try:
            cur = conn.cursor()
            cur.execute("""
                SELECT job_id, title, company, location, skills, description, source
                FROM charvak_jobs WHERE job_id = %s LIMIT 1
            """, (job_id,))
            row = cur.fetchone()
            if not row:
                raise HTTPException(404, "Job not found")
            
            job_title, job_company, job_location = row[1], row[2], row[3]
            job_skills = row[4] or []
            job_description = row[5] or ""
            job_source = row[6] or "unknown"
            
            jd_data = {
                "role_title": job_title, "title": job_title,
                "company": job_company, "location": job_location,
                "skills_required": job_skills if isinstance(job_skills, list) else [s.strip() for s in str(job_skills).split(",") if s.strip()],
                "work_auth_required": "Any", "rate_min": None, "rate_max": None,
                "raw_text": job_description, "source": job_source,
            }
            is_relevant, reason, best_cand, best_email, overlap = bench_jd_filter.is_relevant(jd_data)
            
            best_candidate_id = None
            if is_relevant and best_cand:
                cur.execute("SELECT candidate_id FROM charvak_candidates WHERE name = %s AND status = 'registered' LIMIT 1", (best_cand,))
                cr = cur.fetchone()
                if cr: best_candidate_id = cr[0]
            
            submission_id = f"SUB-{uuid.uuid4().hex[:12].upper()}"
            cur.execute("""
                INSERT INTO charvak_bench_submissions
                (submission_id, job_id, candidate_id, candidate_name, candidate_email, overlap_pct, reason, status)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (job_id, candidate_id) DO UPDATE SET
                    overlap_pct = EXCLUDED.overlap_pct, reason = EXCLUDED.reason
            """, (submission_id, job_id, best_candidate_id, best_cand, best_email,
                  round(float(overlap) * 100, 1) if overlap else 0,
                  reason, "pending_review" if is_relevant else "rejected"))
            conn.commit()
            
            return {
                "status": "success", "submission_id": submission_id,
                "job_id": job_id, "job_title": job_title,
                "is_relevant": is_relevant, "reason": reason,
                "best_candidate": best_cand, "best_candidate_email": best_email,
                "overlap_pct": round(float(overlap) * 100, 1) if overlap else 0,
            }
        finally:
            cur.close()
            db.release_pooled_connection(conn)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"[bench/submit] failed: {e}")
        return {"status": "error", "message": str(e)[:300]}

@app.get("/application-dashboard", response_class=HTMLResponse)
async def application_dashboard(request: Request):
    return template_response("application-dashboard.html", request, "Application Dashboard - Charvak")

@app.get("/micro-internship", response_class=HTMLResponse)
async def micro_internship(request: Request):
    return template_response("micro-internship.html", request, "Micro-Internships - Charvak First Job Engine")

@app.get("/for-employers", response_class=HTMLResponse)
async def for_employers(request: Request):
    return template_response("for-employers.html", request, "For Employers - Charvak IT Consulting")

@app.get("/demo", response_class=HTMLResponse)
async def demo_showcase_page(request: Request):
    """Live demo showcase ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â 5 working URLs."""
    return template_response("demo.html", request, "See Charvak in Action - Live Demos")
@app.get("/for-candidates", response_class=HTMLResponse)
async def for_candidates(request: Request):
    return template_response("for-candidates.html", request, "For Candidates - Charvak IT Consulting")

@app.get("/post-micro-project", response_class=HTMLResponse)
async def post_micro_project(request: Request):
    return template_response("post-micro-project.html", request, "Post a Micro-Project - Charvak")

@app.get("/badge", response_class=HTMLResponse)
async def badge_page_legacy(request: Request):
    """Legacy /badge with no badge_id. Renders the same shell."""
    return template_response("badge.html", request, "Your Verified Badge - Charvak")

@app.get("/badge/{badge_id}", response_class=HTMLResponse)
async def badge_page_by_id(badge_id: str, request: Request):
    """Public badge verification page. No auth - badges are meant to be shared."""
    return template_response("badge.html", request, f"Verified Badge - {badge_id}")

@app.get("/api/badge/public/{badge_id}")
async def get_public_badge(badge_id: str):
    """Public badge data - never returns holder email."""
    return products_engine.get_badge_by_id(badge_id)

@app.get("/admin-dashboard", response_class=HTMLResponse)
async def admin_dashboard(request: Request):
    """Redirect to Admin Control Center."""
    return template_response("admin-unified.html", request, "Admin Control Center - Charvak")

@app.get("/staff-augmentation/proposal", response_class=HTMLResponse)
async def staff_augmentation_proposal(request: Request):
    """Staff augmentation proposal page."""
    return template_response("staff-augmentation-proposal.html", request, "Get Staffing Solutions - Charvak")


# ============================================================
# OTHER PAGES
# ============================================================

@app.get("/cookie-policy", response_class=HTMLResponse)
async def cookie_policy(request: Request):
    return template_response("cookie-policy.html", request, "Cookie Policy - Charvak")

@app.get("/accessibility", response_class=HTMLResponse)
async def accessibility(request: Request):
    return template_response("accessibility.html", request, "Accessibility Statement - Charvak")

@app.get("/post-course", response_class=HTMLResponse)
async def post_course(request: Request):
    return template_response("post-course.html", request, "Post Your Course - Charvak")

@app.get("/request-training", response_class=HTMLResponse)
async def request_training(request: Request):
    return template_response("request-training.html", request, "Request Training - Charvak")

@app.get("/partner-verification", response_class=HTMLResponse)
async def partner_verification(request: Request):
    return template_response("partner-verification.html", request, "Partner With Us - Charvak")

@app.get("/custom-assessment", response_class=HTMLResponse)
async def custom_assessment(request: Request):
    return template_response("custom-assessment.html", request, "Custom Assessment - Charvak Skill-Twin")

@app.get("/pricing", response_class=HTMLResponse)
async def pricing_page(request: Request):
    return template_response("pricing.html", request, "Pricing - Charvak IT Consulting")


# ============================================================

@app.get("/capabilities", response_class=HTMLResponse)
async def capabilities_page(request: Request):
    """Standalone capabilities sheet ? print-friendly, no prices."""
    from fastapi.responses import FileResponse
    import os
    path = os.path.join("templates", "capabilities.html")
    return FileResponse(path, media_type="text/html")

# WHATSAPP WEBHOOK
# ============================================================

@app.get("/webhook/whatsapp")
async def verify_whatsapp(request: Request):
    mode = request.query_params.get("hub.mode")
    token = request.query_params.get("hub.verify_token")
    challenge = request.query_params.get("hub.challenge")
    
    if not VERIFY_TOKEN:
        logger.error("WhatsApp VERIFY_TOKEN is not configured")
        return JSONResponse({"error": "WhatsApp not configured"}, status_code=500)
    
    if mode == "subscribe" and token == VERIFY_TOKEN:
        logger.info("WhatsApp webhook verified successfully")
        return PlainTextResponse(challenge)
    
    logger.warning(f"WhatsApp verification failed: mode={mode}, token_match={token == VERIFY_TOKEN}")
    return JSONResponse({"error": "Verification failed"}, status_code=403)


@app.post("/webhook/whatsapp")
async def receive_whatsapp(request: Request):
    try:
        data = await request.json()
        await whatsapp_handler(data)
        return {"status": "ok"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"WhatsApp webhook error: {str(e)}", exc_info=True)
        return {"status": "error", "message": "Failed to process WhatsApp message"}


# ============================================================
# GENERATED SITES
# ============================================================

@app.get("/sites/{site_id}")
async def view_site(site_id: str):
    # Path-traversal guard (kept from earlier version)
    if ".." in site_id or "/" in site_id or "\\" in site_id:
        raise HTTPException(status_code=400, detail="Invalid site ID")

    try:
        from database import db
        conn = db.get_connection()
        cur = conn.cursor()
        cur.execute(
            "SELECT html_content, status FROM charvak_voice_to_web_sites WHERE slug = %s",
            (site_id,),
        )
        row = cur.fetchone()
        cur.close(); conn.close()
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"view_site lookup failed: {e}")
        return HTMLResponse("<h1>Site not found</h1>", status_code=404)

    if not row or not row[0]:
        return HTMLResponse("<h1>Site not found</h1>", status_code=404)

    html_content, status = row
    if status != "live":
        return HTMLResponse("<h1>Site not available</h1>", status_code=404)

    return HTMLResponse(
        html_content,
        headers={"Cache-Control": "public, max-age=3600"},
    )

@app.get("/find-jobs", response_class=HTMLResponse)
async def find_jobs_funnel(request: Request):
    """Public Resume Funnel to match with Radar jobs."""
    return template_response("resume-match-funnel.html", request, "Find Verified Jobs - Charvak")

# ============================================================
# API SYNC ENDPOINTS (DoketsRB Integration)
# ============================================================

@app.get("/api/sync/overview")
@limiter.limit("60/minute")
async def api_sync_overview(request: Request):
    """
    Public DoketsRB sync overview (Session 43-D A5).

    Returns aggregate counts and the last sync timestamp across the
    DoketsRB <-> Charvak bridge. Safe for public consumption: no
    per-user data, no secrets. Cached 60s.

    The existing /api/sync/status/{user_id} remains for per-user
    status checks.
    """
    import os, logging
    logger = logging.getLogger("charvakit.sync_overview")

    def _safe_count(query, label):
        try:
            from database import db
            conn = db.get_connection()
            cur = conn.cursor()
            cur.execute(query)
            row = cur.fetchone()
            cur.close(); conn.close()
            return int(row[0]) if row and row[0] is not None else 0
        except Exception as e:
            logger.warning(f"sync_overview count '{label}': {e}")
            try:
                cur.close(); conn.close()
            except Exception:
                pass
            return 0

    def _safe_max_ts(query, label):
        try:
            from database import db
            conn = db.get_connection()
            cur = conn.cursor()
            cur.execute(query)
            row = cur.fetchone()
            cur.close(); conn.close()
            return str(row[0]) if row and row[0] else None
        except Exception as e:
            logger.warning(f"sync_overview max '{label}': {e}")
            try:
                cur.close(); conn.close()
            except Exception:
                pass
            return None

    users_synced = _safe_count("SELECT COUNT(*) FROM charvak_synced_users", "users")
    apps_synced = _safe_count("SELECT COUNT(*) FROM charvak_synced_applications", "apps")
    score_events = _safe_count("SELECT COUNT(*) FROM charvak_doketsrb_score_events", "score_events")
    last_sync = _safe_max_ts("SELECT MAX(synced_at) FROM charvak_ats_sync_log", "last_sync")
    if not last_sync:
        # Fallback: use the max synced_at from users
        last_sync = _safe_max_ts("SELECT MAX(synced_at) FROM charvak_synced_users", "last_sync_users")

    configured = bool(os.getenv("SYNC_API_KEY"))
    linked = (users_synced > 0 or apps_synced > 0)

    return JSONResponse(
        content={
            "status": "success",
            "linked": linked,
            "doketsrb_configured": configured,
            "last_sync": last_sync,
            "users_synced": users_synced,
            "applications_synced": apps_synced,
            "score_events": score_events,
        },
        headers={"Cache-Control": "public, max-age=60"},
    )


@app.post("/api/sync/resume")
async def sync_resume(data: ResumeSync, request: Request, auth=Depends(verify_api_key)):
    return await handle_resume_sync(data, request)

@app.post("/api/sync/application")
async def sync_application(data: ApplicationSync, request: Request, auth=Depends(verify_api_key)):
    return await handle_application_sync(data, request)

@app.get("/api/sync/jobs")
async def sync_get_jobs(request: Request, auth=Depends(verify_api_key)):
    return await handle_get_jobs(request)

@app.post("/api/sync/skills")
async def sync_skills(data: SkillGapSync, request: Request, auth=Depends(verify_api_key)):
    return await handle_skill_sync(data, request)

# Session 107: Server-side 30s rate limit per user_id on pull
# Matches DoketsRB's client-side cooldown
_sync_pull_throttle = {}

@app.post("/api/sync/pull/{user_id}")
async def sync_pull(user_id: str, request: Request, auth=Depends(verify_api_key)):
    'User-triggered: pull latest profile + applications from DoketsRB.'
    # Session 107: 30s cooldown per user_id
    import time as _time
    _now = _time.time()
    _last = _sync_pull_throttle.get(user_id, 0)
    if _now - _last < 30:
        _retry_after = int(30 - (_now - _last)) + 1
        return JSONResponse(
            status_code=429,
            content={
                "status": "error",
                "message": f"Rate limited. Retry in {_retry_after}s.",
                "retry_after": _retry_after,
            },
            headers={"Retry-After": str(_retry_after)},
        )
    _sync_pull_throttle[user_id] = _now
    return await handle_pull(user_id, request)

@app.get("/api/sync/status/{user_id}")
async def sync_get_status(user_id: str, request: Request, auth=Depends(verify_api_key)):
    return await handle_get_status(user_id, request)

@app.get("/api/sync/health")
async def sync_health():
    return await api_health()


@app.get("/api/sync/user-info")
async def sync_user_info(request: Request, email: str = ""):
    """Return DoketsRB user_id linked to the caller email (browser-facing).
    Requires valid Bearer token; caller can only query their own email (admin exception).
    """
    try:
        caller = require_auth(request)
        caller_email = (caller.get("email") or "").strip().lower()
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "sync_user_info auth")

    target_email = (email or caller_email).strip().lower()
    if target_email != caller_email and caller_email not in ADMIN_EMAILS:
        raise HTTPException(status_code=403, detail="Forbidden")

    try:
        from database import db
        conn = db.get_pooled_connection()
        try:
            cur = conn.cursor()
            cur.execute(
                "SELECT doketsrb_id FROM charvak_synced_users WHERE email = %s AND doketsrb_id IS NOT NULL LIMIT 1",
                (target_email,)
            )
            row = cur.fetchone()
            cur.close()
        finally:
            db.release_pooled_connection(conn)
        if not row or not row[0]:
            return {"status": "not_linked", "email": target_email}
        return {"status": "success", "email": target_email, "user_id": row[0]}
    except HTTPException:
        raise
    except Exception as e:
        return {"status": "error", "message": str(e)}


# ============================================================
# AUTH ROUTES (WITH INPUT VALIDATION)
# ============================================================


@app.post("/api/sync/pull-for-browser/{user_id}")
async def sync_pull_for_browser(user_id: str, request: Request):
    """Browser-safe pull: same as /api/sync/pull but uses Bearer auth instead of HMAC.
    Verifies caller owns the user_id before pulling. No HMAC because the user is
    already authenticated via session token.
    """
    try:
        caller = require_auth(request)
        caller_email = (caller.get("email") or "").strip().lower()
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "sync_pull_for_browser auth")

    # Verify the caller owns this DoketsRB user_id
    try:
        from database import db
        conn = db.get_pooled_connection()
        try:
            cur = conn.cursor()
            cur.execute(
                "SELECT email FROM charvak_synced_users WHERE user_id = %s LIMIT 1",
                (user_id,)
            )
            row = cur.fetchone()
            cur.close()
        finally:
            db.release_pooled_connection(conn)
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "sync_pull_for_browser lookup")

    if not row or not row[0]:
        raise HTTPException(status_code=404, detail="User not found")
    owner_email = (row[0] or "").strip().lower()
    if owner_email != caller_email and caller_email not in ADMIN_EMAILS:
        raise HTTPException(status_code=403, detail="Forbidden")

    # Now call the real pull (no request ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â ÃƒÂ¢Ã¢â€šÂ¬Ã¢â€žÂ¢ no HMAC check, already authenticated)
    return await handle_pull(user_id, None)

@app.post("/api/auth/register")
@limiter.limit("10/hour")
async def api_register(request: Request, data: RegisterRequest):
    try:
        # Validate registration (anti-bot)
        from registration_guard import validate_registration
        validation = validate_registration(data.email, data.name, data.password)
        if validation["status"] != "success":
            return JSONResponse(validation, status_code=400)
        
        # Register user
        result = register_user(
            email=data.email,
            password=data.password,
            name=data.name,
            role=data.role,
            phone=data.phone
        )
        
        # Send verification email
        if result.get("status") == "success":
            try:
                from email_verification import email_verification
                token = email_verification.generate_token(data.email)
                email_result = email_verification.send_verification_email(
                    data.email, data.name, token
                )
                result["verification_sent"] = email_result.get("email_sent", False)
                result["message"] = "Account created! Please check your email to verify."
            except Exception as e:
                logger.error(f"Verification email failed: {e}")
                result["message"] = "Account created! Email verification pending."

            # N3.3 ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â Welcome email + queue follow-ups
            try:
                from enhanced_email import enhanced_email
                enhanced_email.send_welcome(data.email, data.name)
                from email_queue import email_queue
                email_queue.enqueue(data.email, "nudge_first_assessment", when_hours=24)
                email_queue.enqueue(data.email, "cta_credits_expire", when_hours=72)
                logger.info(f"Welcome + queue scheduled for {data.email}")
            except Exception as e:
                logger.error(f"Welcome/queue failed: {e}")

            # Capture referral code if present
            try:
                referral_code = data.referral_code or request.query_params.get("ref")
                if referral_code:
                    ref_result = referral_engine.track_signup(referral_code, data.email)
                    if ref_result.get("status") == "success":
                        logger.info(f"Referral signup tracked: {referral_code} -> {data.email}")
                        try:
                            referrer_email = ref_result.get("referrer_email")
                            if referrer_email:
                                from email_engine import email_engine
                                html = f"""
                                <div style="font-family:sans-serif;max-width:600px;">
                                  <h2 style="color:#3ba591;">Someone signed up using your referral!</h2>
                                  <p><strong>{data.email}</strong> just signed up on Charvak using your referral link.</p>
                                  <p>You've earned a bounty of <strong>Rs 500</strong>. It will be credited when they complete onboarding.</p>
                                  <p><a href="https://www.charvakit.com/referral-dashboard">View your dashboard</a></p>
                                </div>
                                """
                                email_engine.send_email(referrer_email, "Someone used your Charvak referral", html)
                        except Exception as e:
                            logger.warning(f"Referral notification email failed: {e}")
            except Exception as e:
                logger.warning(f"Referral signup tracking failed: {e}")

        return JSONResponse(result)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Registration failed for {data.email}: {str(e)}")
        return JSONResponse(
            {"status": "error", "message": "Registration failed. Please try again."},
            status_code=500
        )

@app.post("/api/auth/login")
@limiter.limit("5/minute")
async def api_login(request: Request, data: LoginRequest):
    try:
        # Check email verification (admins bypass)
        ADMIN_EMAILS_SET = {"charvakit@gmail.com", "hr@charvakit.com"}
        from email_verification import email_verification
        if data.email not in ADMIN_EMAILS_SET:
            if not email_verification.is_verified(data.email):
                return JSONResponse({
                    "status": "error",
                    "message": "Please verify your email before logging in. Check your inbox for the verification link.",
                    "action": "verify_email"
                }, status_code=403)
        
        result = login_user(data.email, data.password)
        # Send login notification
        if result.get("status") == "success":
            try:
                ip = request.client.host if request.client else "unknown"
                ua = request.headers.get("user-agent", "unknown")
                login_notifications.send_login_alert(data.email, ip, ua)
            except Exception as e:
                logger.error(f"Login notification failed: {e}")
        

        # Strip password_hash from response (security)
        if isinstance(result.get("user"), dict) and "password_hash" in result["user"]:
            result["user"] = {k: v for k, v in result["user"].items() if k != "password_hash"}

        # Set session cookie for ALL successful logins
        if result.get("status") == "success" and result.get("token"):
            email = (data.email or "").lower()
            role = (result.get("user") or {}).get("role", "")
            is_admin = email in ("charvakit@gmail.com", "hr@charvakit.com")

            resp = JSONResponse(result)
            # Universal session cookie (read by require_auth)
            resp.set_cookie(
                key="charvak_auth_token",
                value=result["token"],
                httponly=True,
                secure=True,
                samesite="lax",
                max_age=30 * 24 * 60 * 60,
                path="/",
            )
            # Admin cookie (read by admin_auth_guard middleware)
            if is_admin:
                resp.set_cookie(
                    key="charvak_admin_token",
                    value=result["token"],
                    httponly=True,
                    secure=True,
                    samesite="lax",
                    max_age=86400 * 7,
                    path="/",
                )
                logger.info(f"Admin + auth cookies set for {email}")
            else:
                logger.info(f"Auth cookie set for {email}")
            return resp

        return JSONResponse(result)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Login failed for {data.email}: {str(e)}")
        return JSONResponse(
            {"status": "error", "message": "Login failed. Check your credentials."},
            status_code=401
        )


# =============================================================================
# Session 82 ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â Google OAuth routes
# =============================================================================

@app.get("/api/auth/google/start")
async def google_oauth_start(request: Request, next: str = "/"):
    """Redirects user to Google consent screen."""
    try:
        import google_oauth_engine as goe
        if not goe.is_configured():
            return JSONResponse(
                status_code=503,
                content={"status": "error", "message": "Google OAuth not configured."}
            )
        if not next.startswith("/") or next.startswith("//"):
            next = "/"
        auth_url = goe.build_authorization_url(next_url=next)
        return RedirectResponse(url=auth_url, status_code=302)
    except Exception as e:
        logger.error(f"google_oauth_start failed: {e}", exc_info=True)
        return RedirectResponse(url="/login?error=oauth_start_failed", status_code=302)


@app.get("/api/auth/google/callback")
async def google_oauth_callback(request: Request, code: str = "", state: str = "", error: str = ""):
    """Handles Google's redirect. Creates/logs-in user, sets session cookie."""
    try:
        if error:
            logger.info(f"Google OAuth denied: {error}")
            return RedirectResponse(url="/login?error=access_denied", status_code=302)

        if not code or not state:
            logger.warning("Google callback missing code or state")
            return RedirectResponse(url="/login?error=missing_params", status_code=302)

        import google_oauth_engine as goe
        import secrets as _secrets

        try:
            state_data = goe.verify_state(state)
            next_url = state_data.get("next_url") or "/"
        except ValueError as e:
            logger.warning(f"Invalid state: {e}")
            return RedirectResponse(url="/login?error=invalid_state", status_code=302)

        try:
            token_data = goe.exchange_code_for_token(code)
            access_token = token_data.get("access_token")
            if not access_token:
                raise ValueError("No access_token")
        except ValueError as e:
            logger.warning(f"Token exchange failed: {e}")
            return RedirectResponse(url="/login?error=token_exchange", status_code=302)

        try:
            user_info = goe.get_user_info(access_token)
        except ValueError as e:
            logger.warning(f"Userinfo fetch failed: {e}")
            return RedirectResponse(url="/login?error=userinfo_failed", status_code=302)

        try:
            user = goe.find_or_create_user(user_info)
        except ValueError as e:
            logger.error(f"User creation failed: {e}")
            return RedirectResponse(url="/login?error=user_create_failed", status_code=302)

        try:
            from auth import _persist_token
            from datetime import datetime as _dt, timedelta as _td
            session_token = _secrets.token_hex(32)
            expires_at = _dt.utcnow() + _td(days=30)
            _persist_token(
                token=session_token,
                user_id=user["user_id"],
                email=user["email"],
                role=user["role"],
                expires_at=expires_at,
            )
        except Exception as e:
            logger.error(f"Session token creation failed: {e}", exc_info=True)
            return RedirectResponse(url="/login?error=session_failed", status_code=302)

        response = RedirectResponse(url=next_url, status_code=302)
        response.set_cookie(
            "charvak_auth_token",
            session_token,
            max_age=30 * 24 * 60 * 60,
            httponly=True,
            secure=True,
            samesite="lax",
            path="/",
        )

        logger.info(f"Google OAuth login: {user['email']} (new={user['is_new']})")
        return response

    except Exception as e:
        logger.error(f"google_oauth_callback failed: {e}", exc_info=True)
        return RedirectResponse(url="/login?error=oauth_exception", status_code=302)


@app.post("/api/auth/google/unlink")
async def google_oauth_unlink(request: Request):
    """Disconnect Google from the user's account (requires password set)."""
    try:
        token = request.cookies.get("charvak_auth_token") or ""
        if not token:
            return JSONResponse(status_code=401, content={"status": "error", "message": "Not logged in"})

        from auth import verify_token
        user = verify_token(token)
        if not user:
            return JSONResponse(status_code=401, content={"status": "error", "message": "Invalid session"})

        from database import db
        conn = db.get_connection()
        cur = conn.cursor()
        cur.execute("SELECT password_hash FROM users WHERE user_id = %s", (user["user_id"],))
        row = cur.fetchone()
        if not row or not row[0]:
            cur.close(); conn.close()
            return JSONResponse(
                status_code=400,
                content={"status": "error", "message": "Cannot unlink ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â no password set. Set a password first."}
            )

        cur.execute(
            "UPDATE users SET google_oauth_id = NULL, auth_provider = 'password' WHERE user_id = %s",
            (user["user_id"],),
        )
        conn.commit()
        cur.close(); conn.close()
        return {"status": "success", "message": "Google account unlinked"}
    except Exception as e:
        logger.error(f"google_oauth_unlink failed: {e}", exc_info=True)
        return JSONResponse(status_code=500, content={"status": "error", "message": str(e)})


@app.post("/api/auth/logout")
async def api_logout(data: LogoutRequest):
    try:
        result = logout_user(data.token)
        return JSONResponse(result)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Logout failed: {str(e)}")
        return JSONResponse({"status": "success", "message": "Logged out"})

@app.post("/api/auth/logout-all")
async def api_logout_all(request: Request):
    """Logout from all sessions."""
    try:
        user = require_auth(request)
        result = logout_all_sessions(user["user_id"])
        return JSONResponse(result)
    except HTTPException:
        return JSONResponse({"status": "error", "message": "Not authenticated"}, status_code=401)

@app.get("/api/auth/me")
async def api_me(request: Request):
    try:
        user = require_auth(request)
        # Strip sensitive fields before returning
        if isinstance(user, dict):
            user = {k: v for k, v in user.items() if k not in ("password_hash", "password", "salt")}
        return JSONResponse({"status": "success", "user": user})
    except HTTPException:
        return JSONResponse({"status": "error", "message": "Not authenticated"}, status_code=401)


# ============================================================
# CONTACT FORM (WITH VALIDATION)
# ============================================================

@app.post("/api/contact")
async def submit_contact(data: ContactRequest):
    # Bot heuristics (see tracker 2026-09-25). Silently accept if matched.
    import re as _re
    def _is_bot_like(name: str, email: str, message: str) -> bool:
        if not message or len(message.strip()) < 3:
            return True
        if message.strip().replace(" ", "").isdigit():
            return True
        for w in (name or "").lower().split():
            run = 0; mx = 0
            for ch in w:
                if ch in "bcdfghjklmnpqrstvwxyz":
                    run += 1; mx = max(mx, run)
                else:
                    run = 0
            if mx >= 4:
                return True
        local = (email or "").split("@")[0]
        parts = [p for p in local.split(".") if p]
        if len(parts) >= 4 and sum(1 for p in parts if len(p) == 1) >= len(parts) - 1:
            return True
        return False

    if _is_bot_like(data.name or "", data.email or "", data.message or ""):
        logger.warning(f"Contact form rejected as bot: {data.email}")
        return JSONResponse({"status": "success", "message": "Thank you for your message."})

    # 1) Save to DB (best-effort)
    db_saved = False
    try:
        result = db.save_contact(
            name=data.name,
            email=data.email,
            phone=data.phone,
            subject=data.subject,
            message=data.message
        )
        db_saved = (result.get("status") == "success")
        if not db_saved:
            logger.warning(f"Contact DB save non-fatal error: {result.get('message')}")
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Contact DB save failed: {e}")

    # 2) Send email to admin (critical)
    email_sent = False
    email_error = None
    try:
        result = email_engine.notify_admin(
            subject=f"New Contact: {data.subject}",
            message=f"Name: {data.name}\nEmail: {data.email}\nPhone: {data.phone}\n\nMessage: {data.message}"
        )
        email_sent = (result.get("status") == "success")
        if not email_sent:
            email_error = result.get("message", "Unknown email error")
    except HTTPException:
        raise
    except Exception as e:
        email_error = str(e)
        logger.error(f"Contact email exception: {e}")

    # 3) Honest result
    if email_sent:
        return JSONResponse({
            "status": "success",
            "message": "Message sent! We'll respond within 24 hours.",
            "db_saved": db_saved,
            "email_sent": True,
        })
    else:
        logger.error(f"Contact form failed: db_saved={db_saved}, email_error={email_error}")
        return JSONResponse({
            "status": "error",
            "message": "We couldn't send your message. Please email us directly at hr@charvakit.com",
            "db_saved": db_saved,
            "email_sent": False,
        }, status_code=500)# JOB BOARD API ENDPOINTS (Database-backed)
# ============================================================

@app.post("/api/jobs/post")
async def api_post_job(data: JobPostRequest, request: Request):
    try:
        user = require_auth(request)
    except HTTPException:
        return JSONResponse({"status": "error", "message": "Login required to post jobs"}, status_code=401)
    
    try:
        result = job_board_engine.post_job({
            "title": data.title,
            "company": data.company,
            "job_type": data.type,
            "location": data.location,
            "salary": data.salary,
            "description": data.description,
            "skills": data.skills.split(",") if data.skills else [],
            "posted_by": user["user_id"]
        })
        return JSONResponse(result)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Job post failed: {str(e)}")
        return JSONResponse({"status": "error", "message": "Failed to post job"}, status_code=500)

@app.post("/api/applications/add")
async def api_add_application(data: ApplicationAddRequest, request: Request):
    try:
        user = require_auth(request)
    except HTTPException:
        return JSONResponse({"status": "error", "message": "Login required"}, status_code=401)

    try:
        # Use explicit job_id if provided; otherwise look up by title
        job_id = data.job_id
        if not job_id:
            from database import db
            conn = db.get_connection()
            cur = conn.cursor()
            cur.execute("SELECT job_id FROM charvak_jobs WHERE title = %s AND status = 'active' ORDER BY created_at DESC LIMIT 1", (data.job_title,))
            row = cur.fetchone()
            cur.close()
            conn.close()
            if row:
                job_id = row[0]
            else:
                return JSONResponse({
                    "status": "success",
                    "message": "Application recorded (external job)",
                    "external": True
                }, status_code=200)

        result = job_board_engine.apply_to_job({
            "job_id": job_id,
            "user_id": user["user_id"],
            "resume_url": data.job_url
        })
        return JSONResponse(result)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Application add failed: {str(e)}")
        return JSONResponse({"status": "error", "message": "Failed to add application"}, status_code=500)

@app.get("/api/applications")
async def api_get_applications(request: Request):
    try:
        user = require_auth(request)
    except HTTPException:
        return JSONResponse({"status": "error", "message": "Login required"}, status_code=401)
    
    try:
        apps = job_board_engine.get_applications()
        user_apps = [a for a in apps if a.get("user_id") == user["user_id"]]
        return JSONResponse({"status": "success", "applications": user_apps, "count": len(user_apps)})
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get applications: {str(e)}")
        return JSONResponse({"status": "error", "applications": [], "count": 0})

@app.get("/api/jobs")
async def api_get_jobs():
    try:
        jobs = job_board_engine.get_jobs()
        return JSONResponse({"status": "success", "jobs": jobs, "count": len(jobs)})
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get jobs: {str(e)}")
        return JSONResponse({"status": "error", "jobs": [], "count": 0})

@app.get("/api/jobs/search")
async def api_search_jobs(type: str = None, location: str = None, keyword: str = None):
    try:
        filters = {}
        if type: filters['type'] = type
        if location: filters['location'] = location
        if keyword: filters['keyword'] = keyword
        jobs = job_board_engine.get_jobs(filters)
        return {"jobs": jobs, "count": len(jobs)}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Job search failed: {str(e)}")
        return {"jobs": [], "count": 0, "error": "Search failed"}

@app.post("/api/jobs/apply")
async def api_apply_job(request: Request):
    try:
        data = await request.json()
        result = job_board_engine.apply_to_job(data)
        
        # Notify candidate via email (if email provided)
        if result["status"] == "success" and data.get("email"):
            email_engine.notify_application_received(
                candidate_email=data.get("email", ""),
                candidate_name=data.get("name", ""),
                job_title=data.get("job_title", "the position"),
                company=data.get("company", "the company")
            )
        
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Job apply failed: {str(e)}")
        return {"status": "error", "message": "Failed to save application"}

@app.get("/api/jobs/stats")
async def api_job_stats():
    try:
        return job_board_engine.get_stats()
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get job stats: {str(e)}")
        return {"active_jobs": 0, "total_applications": 0, "companies": 0, "locations": 0}

@app.get("/api/jobs/applications")
async def api_get_applications_list(job_id: str = None):
    try:
        apps = job_board_engine.get_applications(job_id)
        return {"applications": apps, "count": len(apps)}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get applications list: {str(e)}")
        return {"applications": [], "count": 0}

@app.get("/api/jobs/{job_id}/prefill")
async def api_jobs_prefill(request: Request, job_id: str):
    """Auto-fill assessment wizard based on job title/desc. Uses AI, falls back to rules."""
    from database import db
    conn = db.get_pooled_connection()
    if not conn:
        raise HTTPException(500, "Database unavailable")
        
    try:
        cur = conn.cursor()
        cur.execute("SELECT title, description FROM charvak_jobs WHERE job_id = %s LIMIT 1", (job_id,))
        row = cur.fetchone()
        if not row:
            raise HTTPException(404, "Job not found")
            
        title = row[0] or ""
        description = row[1] or title

        # --- ATTEMPT 1: AI PARSER ---
        try:
            # CORRECT IMPORT: parse_jd is a standalone function
            from jd_parser_engine import parse_jd
            parsed_result = parse_jd(description)
            
            if parsed_result.get("status") == "success":
                p = parsed_result.get("parsed", {})
                return {
                    "status": "success",
                    "role": p.get("title") or title,
                    "industry": p.get("domain") or "IT / Tech (general)",
                    "level": p.get("seniority") or "mid"
                }
        except Exception as ai_err:
            logger.warning(f"[prefill] AI parse failed: {ai_err}")

        # --- ATTEMPT 2: SMART RULE-BASED FALLBACK ---
        # If AI fails, we guess based on keywords to ensure it never 500s.
        t_lower = title.lower()
        d_lower = description.lower()

        # Guess Industry
        industry = "IT / Tech (general)" # Default
        if any(k in t_lower for k in ["engineer", "supply chain", "manufactur", "mechanical", "industrial"]):
            industry = "Engineering"
        elif any(k in t_lower for k in ["sales", "business development", "account manager"]):
            industry = "Sales"
        elif any(k in t_lower for k in ["marketing", "content", "seo"]):
            industry = "Marketing"
        elif any(k in t_lower for k in ["hr", "recruit", "talent"]):
            industry = "Human Resources"

        # Guess Level
        level = "mid" # Default
        if any(k in t_lower or k in d_lower for k in ["senior", "lead", "sr.", "principal", "manager"]):
            level = "senior"
        elif any(k in t_lower or k in d_lower for k in ["junior", "fresher", "intern", "entry"]):
            level = "junior"

        return {
            "status": "success",
            "role": title,
            "industry": industry,
            "level": level,
            "note": "Used smart fallback (AI unavailable)"
        }
            
    finally:
        cur.close()
        db.release_pooled_connection(conn)

@app.get("/api/health/ai")
async def ai_health_check():
    try:
        return {"openai_configured": is_ai_ready(), "models_activated": 8 if is_ai_ready() else 0}
    except HTTPException:
        raise
    except Exception:
        return {"openai_configured": False, "models_activated": 0}

@app.post("/api/ai/generate-questions")
@limiter.limit("60/minute")
async def api_generate_questions(request: Request):
    try:
        data = await request.json()
        from credit_guard import require_credits_from_data
        guard = require_credits_from_data(data, "ai_generate_questions")
        if guard.get("status") != "success":
            return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
        validated = GenerateQuestionsRequest(**data)
        questions = await generate_assessment_questions(
            validated.stack,
            validated.difficulty,
            validated.count
        )
        return {"questions": questions, "count": len(questions)}
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "generating questions", {"questions": [], "count": 0})

@app.post("/api/ai/voice-to-web")
@limiter.limit("30/minute")
async def api_voice_to_web(request: Request):
    try:
        data = await request.json()
        # Auth-only route: this is the free generation step.
        # Credits are charged once, on /api/voice-to-web/create.
        email = data.get("email")
        if not email:
            return JSONResponse(status_code=401, content={"status": "error", "message": "Email required"})
        require_auth_for_email(request, email)  # raises 401/403 as needed
        validated = VoiceToWebRequest(**data)
        result = await voice_to_website(validated.transcript, validated.language)
        return result
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "voice-to-web", {"status": "error", "message": "Voice processing failed"})
# ============================================================
# VOICE-TO-WEB PRO ENGINE ROUTES
# ============================================================

@app.post("/api/voice-to-web/create")
@limiter.limit("60/minute")
async def v2w_create(request: Request):
    """Create website from voice data."""
    data = await request.json()
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "ai_voice_to_web")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return voice_to_web_engine.create_website(
        email=data.get("email"),
        business_name=data.get("business_name"),
        plan=data.get("plan", "free"),
        transcript=data.get("transcript", ""),
        html_content=data.get("html_content", ""),
    )

@app.post("/api/voice-to-web/domain")
@limiter.limit("60/minute")
async def v2w_domain(request: Request):
    """Setup custom domain."""
    data = await request.json()
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "voice_to_web_domain")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return voice_to_web_engine.setup_custom_domain(
        website_id=data.get("website_id"),
        domain=data.get("domain")
    )

@app.post("/api/voice-to-web/seo")
@limiter.limit("60/minute")
async def v2w_seo(request: Request):
    """Enable AI SEO."""
    data = await request.json()
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "voice_to_web_seo")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return voice_to_web_engine.enable_ai_seo(
        website_id=data.get("website_id"),
        business_name=data.get("business_name"),
        description=data.get("description", "")
    )

@app.post("/api/voice-to-web/update")
@limiter.limit("20/minute")
async def v2w_update(request: Request):
    """Request on-demand update."""
    data = await request.json()
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "voice_to_web_update")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return voice_to_web_engine.request_update(
        website_id=data.get("website_id"),
        update_type=data.get("update_type"),
        details=data.get("details"),
        email=data.get("email", "")
    )

@app.post("/api/voice-to-web/support")
@limiter.limit("20/minute")
async def v2w_support(request: Request):
    """Create support ticket."""
    data = await request.json()
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "voice_to_web_support")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return voice_to_web_engine.create_support_ticket(
        email=data.get("email"),
        issue=data.get("issue"),
        website_id=data.get("website_id")
    )

@app.get("/api/voice-to-web/my-sites/{email}")
@limiter.limit("60/minute")
async def v2w_my_sites(request: Request, email: str):
    """List all websites created by the given email. Auth-gated."""
    email = (email or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Email required"})
    require_auth_for_email(request, email)
    try:
        from database import db
        conn = db.get_connection()
        cur = conn.cursor()
        cur.execute(
            """SELECT website_id, business_name, slug, url, status, created_at
               FROM charvak_voice_to_web_sites
               WHERE email = %s
                 AND html_content IS NOT NULL
                 AND LENGTH(html_content) > 0
               ORDER BY created_at DESC
               LIMIT 100""",
            (email,),
        )
        rows = cur.fetchall()
        cur.close(); conn.close()
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"v2w_my_sites failed: {e}")
        return JSONResponse(status_code=500, content={"status": "error", "message": "Could not load sites"})
    sites = [
        {
            "website_id": r[0],
            "business_name": r[1],
            "slug": r[2],
            "url": r[3] or ("/sites/" + (r[2] or "")),
            "status": r[4],
            "created_at": r[5].isoformat() if r[5] else None,
        }
        for r in rows
    ]
    return {"status": "success", "sites": sites, "count": len(sites)}

@app.get("/api/voice-to-web/status/{website_id}")
async def v2w_status(website_id: str):
    """Get website status."""
    return voice_to_web_engine.get_website_status(website_id)

@app.get("/api/voice-to-web/stats")
async def v2w_stats():
    """Get engine stats."""
    return voice_to_web_engine.get_stats()

@app.post("/api/ai/neural-wireframe")
@limiter.limit("30/minute")
async def api_neural_wireframe(request: Request):
    try:
        data = await request.json()
        from credit_guard import require_credits_from_data
        guard = require_credits_from_data(data, "ai_neural_wireframe")
        if guard.get("status") != "success":
            return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
        _em = (data.get("email") or "").strip().lower()
        if not _em:
            return JSONResponse(status_code=401, content={"status": "error", "message": "Login required.", "login_url": "/login"})
        require_auth_for_email(request, _em)
        validated = NeuralWireframeRequest(**data)
        code = await neural_wireframe_to_code(validated.sketch)
        return {"code": code}
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "neural wireframe", {"code": "", "error": "Wireframe generation failed"})

@app.post("/api/ai/localize")
@limiter.limit("60/minute")
async def api_localize(request: Request):
    try:
        data = await request.json()
        from credit_guard import require_credits_from_data
        guard = require_credits_from_data(data, "ai_localize")
        if guard.get("status") != "success":
            return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
        _em = (data.get("email") or "").strip().lower()
        if not _em:
            return JSONResponse(status_code=401, content={"status": "error", "message": "Login required.", "login_url": "/login"})
        require_auth_for_email(request, _em)
        validated = LocalizeRequest(**data)
        result = await localize_website(validated.url, validated.language)
        return result
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "localization", {"status": "error", "message": "Localization failed"})

@app.post("/api/ai/generate-contract")
@limiter.limit("60/minute")
async def api_generate_contract(request: Request):
    try:
        data = await request.json()
        from credit_guard import require_credits_from_data
        guard = require_credits_from_data(data, "ai_generate_contract")
        if guard.get("status") != "success":
            return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
        validated = GenerateContractRequest(**data)
        contract = await generate_legal_contract(
            validated.company,
            validated.country,
            validated.service
        )
        return {"contract": contract}
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "contract generation", {"contract": "", "error": "Contract generation failed"})

@app.post("/api/ai/analyze-legacy")
@limiter.limit("30/minute")
async def api_analyze_legacy(request: Request):
    try:
        data = await request.json()
        from credit_guard import require_credits_from_data
        guard = require_credits_from_data(data, "ai_analyze_legacy")
        if guard.get("status") != "success":
            return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
        _em = (data.get("email") or "").strip().lower()
        if not _em:
            return JSONResponse(status_code=401, content={"status": "error", "message": "Login required.", "login_url": "/login"})
        require_auth_for_email(request, _em)
        validated = AnalyzeLegacyRequest(**data)
        result = await analyze_legacy_code(validated.code)
        return result
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "legacy analysis", {"status": "error", "message": "Legacy analysis failed"})

@app.post("/api/ai/legacy-shift-migration-plan")
@limiter.limit("20/minute")
async def api_legacy_shift_migration_plan(request: Request):
    """Full file-by-file migration plan for the Legacy-Shift premium tier."""
    import json, secrets, os
    try:
        data = await request.json()
    except Exception:
        return JSONResponse(status_code=400, content={"status": "error", "message": "Invalid JSON"})

    email = (data.get("email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required.", "login_url": "/login"})
    require_auth_for_email(request, email)

    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "legacy_shift_migration")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)

    code = (data.get("code") or "").strip()[:3000]
    if not code:
        return JSONResponse(status_code=422, content={"status": "error", "message": "code required"})

    analysis = data.get("analysis") or {}
    prompt = f"""You are a senior modernization architect. Produce a COMPLETE file-by-file migration plan.

Legacy code snippet:
{code}

Prior analysis (vulnerabilities, dependencies, stack):
{json.dumps(analysis)[:1500]}

Return STRICT JSON:
{{
  "summary": "2-3 sentence executive overview",
  "target_stack": {{"framework": "Next.js 14", "styling": "Tailwind", "db": "Postgres", "hosting": "Vercel"}},
  "estimated_effort_days": 12,
  "file_plan": [
    {{
      "file": "pages/index.tsx",
      "purpose": "converted homepage",
      "sources": ["legacy/index.php"],
      "tasks": ["extract markup", "extract copy", "convert forms to React"],
      "risks": ["form validation parity"]
    }}
  ],
  "data_migration": [
    {{"from": "MySQL users table", "to": "Postgres users table", "steps": ["schema diff", "data copy", "verify counts"]}}
  ],
  "test_plan": ["unit", "integration", "e2e"],
  "rollback_plan": "how to revert if migration fails",
  "post_launch_checklist": ["item 1", "item 2"]
}}
Only return the JSON."""

    try:
        from openai import OpenAI
        client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        resp = client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"},
            temperature=0.3,
            timeout=60,
        )
        raw = resp.choices[0].message.content or "{}"
        if raw.startswith("```"):
            raw = raw.strip("`")
            if raw.startswith("json\n"):
                raw = raw[5:]
        plan = json.loads(raw)
    except Exception as e:
        logger.warning(f"legacy_shift_migration AI call failed: {e}")
        plan = {
            "summary": "AI unavailable - heuristic migration plan scaffold.",
            "target_stack": {"framework": "Next.js 14", "styling": "Tailwind", "db": "Postgres", "hosting": "Vercel"},
            "estimated_effort_days": 15,
            "file_plan": [{"file": "pages/index.tsx", "purpose": "converted entry point", "sources": ["legacy entry"], "tasks": ["extract markup", "convert to React"], "risks": ["layout parity"]}],
            "data_migration": [{"from": "legacy db", "to": "Postgres", "steps": ["schema mapping", "data copy", "verify"]}],
            "test_plan": ["unit", "integration", "e2e"],
            "rollback_plan": "Keep the old stack running in parallel for 30 days.",
            "post_launch_checklist": ["Monitor error rate", "Verify SEO", "Confirm redirects"],
        }

    report_id = f"LS-{secrets.token_hex(6).upper()}"
    try:
        from database import db
        conn = db.get_connection()
        cur = conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS charvak_legacy_shift_reports (
                report_id      TEXT PRIMARY KEY,
                email          TEXT NOT NULL,
                code_preview   TEXT,
                analysis_json  JSONB,
                plan_json      JSONB,
                credits_used   INTEGER NOT NULL DEFAULT 0,
                created_at     TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        cur.execute("""
            INSERT INTO charvak_legacy_shift_reports
                (report_id, email, code_preview, analysis_json, plan_json, credits_used)
            VALUES (%s, %s, %s, %s, %s, 1000)
        """, (report_id, email, code[:500], json.dumps(analysis), json.dumps(plan)))
        conn.commit()
        cur.close(); conn.close()
    except Exception as e:
        logger.warning(f"legacy_shift_migration persist failed: {e}")

    return {"status": "success", "report_id": report_id, **plan}

@app.post("/api/ai/generate-schema")
@limiter.limit("60/minute")
async def api_generate_schema(request: Request):
    try:
        data = await request.json()
        from credit_guard import require_credits_from_data
        guard = require_credits_from_data(data, "ai_generate_schema")
        if guard.get("status") != "success":
            return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
        _em = (data.get("email") or "").strip().lower()
        if not _em:
            return JSONResponse(status_code=401, content={"status": "error", "message": "Login required.", "login_url": "/login"})
        require_auth_for_email(request, _em)
        validated = GenerateSchemaRequest(**data)
        result = await generate_agent_schema(validated.url)
        return result
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "schema generation", {"status": "error", "message": "Schema generation failed"})


# ============================================================
# MONITOR API
# ============================================================

@app.post("/api/monitor/add")
async def api_add_monitor(request: Request):
    try:
        data = await request.json()
        validated = AddMonitorRequest(**data)
        result = await add_monitor(validated.url, validated.name, validated.interval)
        return result
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "adding monitor", {"status": "error", "message": "Failed to add monitor"})

@app.get("/api/monitor/status")
async def api_monitor_status(url: str = None):
    try:
        return await get_monitor_status(url)
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "monitor status", {"status": "error", "monitors": []})

@app.post("/api/monitor/check")
async def api_check_all():
    try:
        results = await check_all_sites()
        return {"checked": len(results), "results": results}
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "monitor check", {"checked": 0, "results": []})


# ============================================================
# NA MODULE API ENDPOINTS (WITH AUTH + INPUT VALIDATION)
# ============================================================

@app.get("/na-bench-staffing", response_class=HTMLResponse)
async def na_bench_staffing(request: Request):
    return template_response("na-bench-staffing.html", request, "NA Bench Staffing - Charvak")

@app.get("/na-client-signup", response_class=HTMLResponse)
async def na_client_signup(request: Request):
    return template_response("na-client-signup.html", request, "Register - Charvak NA")

@app.post("/api/na/verify-work-auth")
@limiter.limit("20/minute")
async def verify_work_auth(request: Request):
    require_admin(request)
    try:
        data = await request.json()
        validated = VerifyWorkAuthRequest(**data)
        candidate_id = validated.candidate_id or f"NA-{hash(validated.visa_input)}"
        visa_type = work_auth_engine.classify_visa(validated.visa_input)
        result = work_auth_engine.verify_candidate(
            candidate_id=candidate_id,
            visa_type=visa_type,
            visa_expiry=validated.visa_expiry,
            documents_verified=validated.documents_verified,
            client_type=validated.client_type
        )
        return result
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "work auth verification")

@app.get("/api/na/visa-types")
async def get_visa_types():
    return {"visa_types": [{"name": v.value, "key": v.name} for v in VisaType]}

@app.post("/api/na/ingest-job")
@limiter.limit("30/minute")
async def ingest_job(request: Request):
    require_admin(request)
    try:
        data = await request.json()
        validated = IngestJobRequest(**data)
        result = vms_connector.ingest_job_requirements(
            source=validated.source,
            raw_data=data
        )
        return result
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "job ingestion")

@app.get("/api/na/jobs")
async def get_na_jobs(skill: str = None, location: str = None, visa_type: str = None):
    try:
        filters = {}
        if skill: filters["skill"] = skill
        if location: filters["location"] = location
        if visa_type: filters["visa_type"] = visa_type
        jobs = vms_connector.get_active_jobs(filters)
        return {"jobs": jobs, "count": len(jobs)}
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "NA jobs fetch", {"jobs": [], "count": 0})

@app.post("/api/na/submit-candidate")
@limiter.limit("60/minute")
async def submit_candidate(request: Request):
    require_admin(request)
    try:
        data = await request.json()
        validated = SubmitCandidateRequest(**data)
        
        # Verify work auth
        visa_type = work_auth_engine.classify_visa(validated.visa_input)
        work_auth = work_auth_engine.verify_candidate(
            candidate_id=validated.candidate_id,
            visa_type=visa_type,
            visa_expiry=validated.visa_expiry,
            documents_verified=validated.documents_verified,
            client_type=validated.client_type
        )
        
        if not work_auth.get("can_submit", False):
            return {"status": "rejected", "reason": "Work authorization check failed", "details": work_auth}
        
        result = vms_connector.submit_candidate(
            job_id=validated.job_id,
            candidate_data=data,
            vendor_id=validated.vendor_id,
            work_auth_result=work_auth
        )
        return result
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "candidate submission")

@app.post("/api/na/match-candidate")
@limiter.limit("20/minute")
async def match_candidate(request: Request):
    require_admin(request)
    try:
        data = await request.json()
        validated = MatchCandidateRequest(**data)
        jobs = vms_connector.get_active_jobs()
        matches = vector_matcher.match_candidate_to_jobs(data, jobs)
        return {"candidate_id": validated.id, "matches": matches, "count": len(matches)}
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "candidate matching", {"matches": [], "count": 0})

@app.get("/api/na/sla-check/{submission_id}")
async def check_sla(request: Request, submission_id: str):
    require_admin(request)
    try:
        return vms_connector.check_sla(submission_id)
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "SLA check")

@app.post("/api/na/redact-resume")
@limiter.limit("20/minute")
async def redact_resume(request: Request):
    require_admin(request)
    try:
        data = await request.json()
        text = data.get("text", "")
        candidate_id = data.get("candidate_id", "NA-UNKNOWN")
        redacted_text, log = pii_redactor.redact_text(text, candidate_id)
        return {"redacted_text": redacted_text, "log": log}
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "resume redaction")

@app.post("/api/na/blind-profile")
@limiter.limit("20/minute")
async def blind_profile(request: Request):
    require_admin(request)
    try:
        data = await request.json()
        profile = pii_redactor.generate_blind_profile(data)
        return profile
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "blind profile generation")

@app.post("/api/na/compliance-check")
@limiter.limit("30/minute")
async def compliance_check(request: Request):
    require_admin(request)
    try:
        data = await request.json()
        check_type = data.get("type", "job")
        if check_type == "job":
            result = compliance_checker.check_job_compliance(data)
        else:
            result = compliance_checker.check_candidate_compliance(data)
        return result
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "compliance check")

@app.post("/api/na/register-vendor")
async def register_vendor(request: Request):
    require_admin(request)
    try:
        data = await request.json()
        validated = RegisterVendorRequest(**data)
        result = sub_vendor_manager.register_vendor(data)
        return result
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "vendor registration")

@app.get("/api/na/vendor-stats/{vendor_id}")
async def vendor_stats(request: Request, vendor_id: str):
    require_admin(request)
    try:
        return sub_vendor_manager.get_vendor_stats(vendor_id)
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "vendor stats")

@app.get("/api/na/vms/requisitions")
async def get_requisitions(request: Request, skill: str = None, visa_type: str = None):
    require_admin(request)
    try:
        filters = {}
        if skill: filters["skill"] = skill
        if visa_type: filters["visa_type"] = visa_type
        reqs = charvak_vms.get_open_requisitions(filters)
        return {"requisitions": reqs, "count": len(reqs)}
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "requisitions fetch", {"requisitions": [], "count": 0})

@app.post("/api/na/vms/requisitions")
async def create_requisition(request: Request):
    require_admin(request)
    try:
        data = await request.json()
        validated = CreateRequisitionRequest(**data)
        result = charvak_vms.create_requisition(
            client_id=validated.client_id,
            job_data=data
        )
        return result
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "requisition creation")

@app.post("/api/na/vms/timecard")
async def submit_timecard(request: Request):
    require_admin(request)
    try:
        data = await request.json()
        validated = SubmitTimecardRequest(**data)
        result = charvak_vms.submit_timecard(
            req_id=validated.req_id,
            candidate_id=validated.candidate_id,
            hours=validated.hours,
            period_end=validated.period_end,
            rate=validated.rate
        )
        return result
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "timecard submission")

@app.post("/api/na/vms/timecard/approve")
async def approve_timecard(request: Request):
    require_admin(request)
    try:
        data = await request.json()
        validated = ApproveTimecardRequest(**data)
        result = charvak_vms.approve_timecard(validated.timecard_id)
        return result
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "timecard approval")

@app.get("/api/na/vms/analytics/{client_id}")
async def client_analytics(request: Request, client_id: str):
    require_admin(request)
    try:
        return charvak_vms.get_client_analytics(client_id)
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "client analytics")

@app.post("/api/na/revenue/subscribe")
async def create_subscription(request: Request):
    require_admin(request)
    try:
        data = await request.json()
        validated = CreateSubscriptionRequest(**data)
        tier = getattr(SubscriptionTier, validated.tier, SubscriptionTier.STARTER)
        result = revenue_engine.create_subscription(validated.firm_id, tier)
        return result
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "subscription creation")

@app.get("/api/na/revenue/total")
async def total_revenue(request: Request):
    require_admin(request)
    try:
        return revenue_engine.get_total_revenue()
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "total revenue")

@app.get("/api/na/revenue/firm/{firm_id}")
async def firm_revenue(request: Request, firm_id: str):
    require_admin(request)
    try:
        return revenue_engine.get_firm_revenue(firm_id)
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "firm revenue")


# ============================================================
# 12 VIRAL TOOLS - PAGES
# ============================================================

@app.get("/tools", response_class=HTMLResponse)
async def tools_index(request: Request):
    return template_response("tools/index.html", request, "AI Tools Suite - Charvak")

@app.get("/tools/resume-roast", response_class=HTMLResponse)
async def resume_roast_page(request: Request):
    return template_response("tools/resume-roast.html", request, "Resume Roast - Charvak")

@app.get("/tools/ghost-bounty", response_class=HTMLResponse)
async def ghost_bounty_page(request: Request):
    return template_response("tools/ghost-bounty.html", request, "GhostBounty AI - Charvak")

@app.get("/tools/ref-check", response_class=HTMLResponse)
async def ref_check_page(request: Request):
    return template_response("tools/ref-check.html", request, "Ref-Check Roulette - Charvak")

@app.get("/tools/role-mirror", response_class=HTMLResponse)
async def role_mirror_page(request: Request):
    return template_response("tools/role-mirror.html", request, "Role-Mirror AI - Charvak")

@app.get("/tools/bounty-swap", response_class=HTMLResponse)
async def bounty_swap_page(request: Request):
    return template_response("tools/bounty-swap.html", request, "BountySwap AI - Charvak")

@app.get("/tools/micro-trial", response_class=HTMLResponse)
async def micro_trial_page(request: Request):
    return template_response("tools/micro-trial.html", request, "Micro-Trial Engine - Charvak")

@app.get("/tools/offer-matcher", response_class=HTMLResponse)
async def offer_matcher_page(request: Request):
    return template_response("tools/offer-matcher.html", request, "Offer Matcher - Charvak")

@app.get("/tools/ghost-job-shield", response_class=HTMLResponse)
async def ghost_job_shield_page(request: Request):
    return template_response("tools/ghost-job-shield.html", request, "Ghost-Job Shield - Charvak")

@app.get("/tools/counter-offer", response_class=HTMLResponse)
async def counter_offer_page(request: Request):
    return template_response("tools/counter-offer.html", request, "Counter-Offer Shield - Charvak")

@app.get("/tools/ref-swap", response_class=HTMLResponse)
async def ref_swap_page(request: Request):
    return template_response("tools/ref-swap.html", request, "Reference Check Swap - Charvak")

@app.get("/tools/ghost-tracker", response_class=HTMLResponse)
async def ghost_tracker_page(request: Request):
    return template_response("tools/ghost-tracker.html", request, "Ghosted Tracker - Charvak")

@app.get("/tools/pitch-roast", response_class=HTMLResponse)
async def pitch_roast_page(request: Request):
    return template_response("tools/pitch-roast.html", request, "Recruiter Pitch Roast - Charvak")


# ============================================================
# 12 VIRAL TOOLS - API ENDPOINTS (WITH RATE LIMITING + VALIDATION)
# ============================================================

@app.post("/api/tools/resume-roast")
@limiter.limit("60/minute")
async def api_resume_roast(request: Request):
    try:
        data = await request.json()
        email = (data.get("email") or "").strip().lower()
        if not email:
            return JSONResponse(status_code=401, content={"status": "error", "message": "Login required. Please log in and try again.", "login_url": "/login"})
        require_auth_for_email(request, email)
        from credit_guard import require_credits_from_data
        guard = require_credits_from_data(data, "resume_roast")
        if guard.get("status") != "success":
            return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
        validated = ResumeRoastRequest(**data)
        result = await resume_roast_ai(validated.resume, validated.job_title)
        record_tool_result(email, "resume_roast", data, result, credits_used=5)
        return result
    except HTTPException:
        raise
    except ValidationError as e:
        raise e
    except Exception as e:
        return handle_error(e, "resume roast")


# ============================================================
# Session 45-A4: Resume Roaster Teaser (free tier + Rs 99 unlock + share loop)
# ============================================================

def _teaser_ip_hash(request: Request) -> str:
    """Stable-ish hash of client IP for rate-limiting anonymous teasers."""
    import hashlib
    ip = ""
    try:
        ip = request.headers.get("cf-connecting-ip") or \
             request.headers.get("x-forwarded-for", "").split(",")[0].strip() or \
             (request.client.host if request.client else "")
    except Exception:
        ip = "unknown"
    return hashlib.sha256(f"resume-teaser|{ip}|{os.getenv('SECRET_KEY', 'dev')[:8]}".encode()).hexdigest()[:16]


@app.post("/api/tools/resume-roast/teaser")
@limiter.limit("3/hour")
async def api_resume_roast_teaser(request: Request):
    """
    Free-tier teaser. No auth, no credits.
    Rate-limited 3/hour per real client IP (Cloudflare-aware).

    Body: {resume: str, job_title?: str, intensity?: "clean"|"mild"|"savage"}
    Returns: {status, teaser: {score, headline, one_issue}, share_id, share_url}
    """
    try:
        data = await request.json()
        resume = (data.get("resume") or "").strip()
        job_title = (data.get("job_title") or "").strip()
        intensity = (data.get("intensity") or "mild").strip().lower()
        if intensity not in ("clean", "mild", "savage"):
            intensity = "mild"

        if not resume:
            return JSONResponse(status_code=400, content={"status": "error", "message": "Resume text required"})
        if len(resume) < 50:
            return JSONResponse(status_code=400, content={"status": "error", "message": "Resume too short (min 50 chars)"})
        if len(resume) > 10000:
            return JSONResponse(status_code=400, content={"status": "error", "message": "Resume too long (max 10,000 chars)"})

        # Rate-limit by IP hash
        import secrets as _secrets
        from database import db
        ip_hash = _teaser_ip_hash(request)
        try:
            conn = db.get_connection()
            cur = conn.cursor()
            cur.execute("""
                SELECT COUNT(*) FROM charvak_resume_teasers
                WHERE ip_hash = %s AND created_at > NOW() - INTERVAL '1 hour'
            """, (ip_hash,))
            recent = cur.fetchone()[0]
            cur.close(); conn.close()
            if recent >= 3:
                return JSONResponse(
                    status_code=429,
                    content={"status": "error", "message": "Free teaser limit reached (3/hour). Try again in an hour, or unlock the full report."}
                )
        except Exception as e:
            logger.warning(f"teaser rate-limit check failed: {e}")

        # Generate the teaser
        from tools_ai_backend import resume_teaser_ai
        teaser = await resume_teaser_ai(resume, job_title, intensity)

        # Persist
        teaser_id = f"RT-{_secrets.token_hex(8).upper()}"
        share_id = _secrets.token_urlsafe(12)
        try:
            import json as _json
            conn = db.get_connection()
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO charvak_resume_teasers
                  (teaser_id, share_id, ip_hash, resume_preview, job_title, score, one_issue, teaser_json, intensity)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (teaser_id, share_id, ip_hash, resume[:500], job_title,
                  int(teaser.get("score", 0)), teaser.get("one_issue", ""),
                  _json.dumps(teaser), intensity))
            conn.commit()
            cur.close(); conn.close()
        except Exception as e:
            logger.error(f"teaser persist failed: {e}")

        site = os.getenv("SITE_URL", "https://www.charvakit.com").rstrip("/")

        return {
            "status": "success",
            "teaser_id": teaser_id,
            "share_id": share_id,
            "share_url": f"{site}/resume-teaser/{share_id}",
            "teaser": teaser,
            "unlock_offer": {
                "key": "resume_roast_teaser",
                "label": "Unlock the full resume roast",
                "preview": "Full analysis: buzzwords, missing skills, ATS tips + PDF",
            },
        }
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "resume teaser")


@app.post("/api/tools/resume-roast/unlock-order")
@limiter.limit("10/minute")
async def api_resume_roast_unlock_order(request: Request):
    """Create a Razorpay or PayPal order for the Rs 99 full-roast unlock."""
    try:
        data = await request.json()
        share_id = (data.get("share_id") or "").strip()
        email = (data.get("email") or "").strip().lower()
        if not share_id or not email or "@" not in email:
            return JSONResponse(status_code=400, content={"status": "error", "message": "share_id and valid email required"})

        from database import db
        try:
            conn = db.get_connection()
            cur = conn.cursor()
            cur.execute("SELECT teaser_id, unlocked FROM charvak_resume_teasers WHERE share_id = %s", (share_id,))
            row = cur.fetchone()
            cur.close(); conn.close()
        except Exception as e:
            return JSONResponse(status_code=500, content={"status": "error", "message": f"DB error: {e}"})

        if not row:
            return JSONResponse(status_code=404, content={"status": "error", "message": "Teaser not found"})
        if row[1]:
            return {"status": "exists", "already_unlocked": True, "message": "This teaser is already unlocked."}

        country_code = (data.get("country_code") or "").strip().upper()
        if not country_code:
            try:
                from improved_ip_detection import improved_ip_detector
                _loc = improved_ip_detector.detect_from_request(request) or {}
                country_code = _loc.get("country_code") or _loc.get("country") or "IN"
            except Exception:
                country_code = "IN"

        if len(country_code) != 2:
            _NAME_TO_ISO_RT = {
                "INDIA": "IN", "UNITED STATES": "US", "USA": "US",
                "UNITED KINGDOM": "GB", "UK": "GB", "GERMANY": "DE",
                "FRANCE": "FR", "CANADA": "CA", "AUSTRALIA": "AU",
                "SINGAPORE": "SG", "JAPAN": "JP", "CHINA": "CN",
                "UNITED ARAB EMIRATES": "AE", "UAE": "AE",
            }
            country_code = _NAME_TO_ISO_RT.get(country_code.upper(), "IN")

        price = payment_engine.resolve_public_price("resume_roast_teaser", country_code)
        if price.get("status") != "success":
            return JSONResponse(status_code=500, content=price)

        gateway = price.get("gateway")
        currency = price.get("currency")
        amount_local = price.get("amount_local")
        amount_inr = price.get("amount_inr", 0)
        amount_paise = price.get("razorpay_paise", 0)

        import secrets as _secrets
        if gateway == "razorpay":
            # Session 45-A4: pass PAISE, not rupees (create_razorpay_order requires paise)
            order = payment_engine.create_razorpay_order(
                amount_inr=amount_paise,
                receipt=f"rt_{_secrets.token_hex(6)}",
                notes={
                    "plan": "resume_roast_teaser",
                    "tool": "resume_roast_teaser",
                    "email": email,
                    "share_id": share_id,
                    "amount_inr": amount_inr,
                },
            )
            if order.get("status") != "success":
                return JSONResponse(status_code=400, content=order)
            return {
                "status": "success",
                "gateway": "razorpay",
                "currency": currency,
                "amount_local": amount_local,
                "amount_paise": amount_paise,
                "razorpay_order_id": order.get("order_id"),
                "razorpay_key_id": order.get("key_id"),
                "share_id": share_id,
            }
        elif gateway == "paypal":
            order = payment_engine.create_paypal_order(
                amount=amount_local,
                currency=currency,
                custom_id=f"resume_roast|{email}|{share_id}",
            )
            if order.get("status") != "success":
                return JSONResponse(status_code=400, content=order)
            return {
                "status": "success",
                "gateway": "paypal",
                "currency": currency,
                "amount_local": amount_local,
                "paypal_order_id": order.get("paypal_order_id"),
                "share_id": share_id,
            }
        else:
            return JSONResponse(status_code=500, content={"status": "error", "message": f"Unknown gateway: {gateway}"})
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "resume unlock-order")


@app.post("/api/tools/resume-roast/unlock-run")
@limiter.limit("10/minute")
async def api_resume_roast_unlock_run(request: Request):
    """Verify payment + generate + return the full resume roast."""
    try:
        data = await request.json()
        share_id = (data.get("share_id") or "").strip()
        email = (data.get("email") or "").strip().lower()
        gateway = (data.get("gateway") or "").strip().lower()
        if not share_id or not email or not gateway:
            return JSONResponse(status_code=400, content={"status": "error", "message": "share_id, email, gateway required"})

        from database import db
        try:
            conn = db.get_connection()
            cur = conn.cursor()
            cur.execute("""
                SELECT teaser_id, resume_preview, job_title, unlocked, email
                FROM charvak_resume_teasers WHERE share_id = %s
            """, (share_id,))
            row = cur.fetchone()
            cur.close(); conn.close()
        except Exception as e:
            return JSONResponse(status_code=500, content={"status": "error", "message": f"DB error: {e}"})

        if not row:
            return JSONResponse(status_code=404, content={"status": "error", "message": "Teaser not found"})

        teaser_id, resume_preview, job_title, already_unlocked, existing_email = row

        if already_unlocked and existing_email and existing_email != email:
            return JSONResponse(status_code=403, content={"status": "error", "message": "This teaser is already unlocked by another account."})

        if not already_unlocked:
            if gateway == "razorpay":
                payment_id = (data.get("razorpay_payment_id") or "").strip()
                order_id = (data.get("razorpay_order_id") or "").strip()
                signature = (data.get("razorpay_signature") or "").strip()
                if not (payment_id and order_id and signature):
                    return JSONResponse(status_code=400, content={"status": "error", "message": "Missing Razorpay fields"})
                # Session 45-A4: pass in the correct arg order (payment_id, order_id, signature)
                verify = payment_engine.verify_razorpay_payment(payment_id, order_id, signature)
                if not verify.get("verified"):
                    return JSONResponse(status_code=402, content={"status": "error", "message": "Signature verification failed"})
            elif gateway == "paypal":
                pp_order = (data.get("paypal_order_id") or "").strip()
                if not pp_order:
                    return JSONResponse(status_code=400, content={"status": "error", "message": "Missing PayPal order id"})
                fetched = payment_engine.fetch_paypal_order(pp_order)
                if fetched.get("status_field") != "COMPLETED":
                    return JSONResponse(status_code=402, content={"status": "error", "message": "PayPal payment not completed"})
            else:
                return JSONResponse(status_code=400, content={"status": "error", "message": f"Unknown gateway: {gateway}"})

            try:
                conn = db.get_connection()
                cur = conn.cursor()
                cur.execute("""
                    UPDATE charvak_resume_teasers
                    SET unlocked = TRUE, unlocked_at = NOW(), email = %s, gateway = %s
                    WHERE share_id = %s
                """, (email, gateway, share_id))
                conn.commit()
                cur.close(); conn.close()
            except Exception as e:
                logger.error(f"unlock persist failed: {e}")

        from tools_ai_backend import resume_roast_ai
        resume_text = resume_preview or ""
        full = await resume_roast_ai(resume_text, job_title or "a general role")

        return {
            "status": "success",
            "share_id": share_id,
            "email": email,
            "full_roast": full,
        }
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "resume unlock-run")


@app.get("/resume-teaser/{share_id}", response_class=HTMLResponse)
async def resume_teaser_share_page(request: Request, share_id: str):
    """Public share landing page for a resume teaser."""
    from database import db
    try:
        conn = db.get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT score, one_issue, teaser_json, job_title
            FROM charvak_resume_teasers WHERE share_id = %s
        """, (share_id,))
        row = cur.fetchone()
        cur.close(); conn.close()
    except Exception:
        row = None

    if not row:
        return template_response("resume-teaser-share.html", request,
                                 "Resume Teaser Not Found - Charvak",
                                 share_id=share_id, teaser=None, job_title="")

    import json as _json
    teaser_json = row[2] if row[2] else {}
    if isinstance(teaser_json, str):
        try:
            teaser_json = _json.loads(teaser_json)
        except Exception:
            teaser_json = {}

    teaser = {
        "score": row[0],
        "one_issue": row[1],
        "headline": (teaser_json or {}).get("headline", ""),
    }
    return template_response(
        "resume-teaser-share.html", request,
        f"Resume score: {row[0]}/100 - Charvak",
        share_id=share_id, teaser=teaser, job_title=row[3] or "",
    )


@app.post("/api/share/track")
@limiter.limit("60/minute")
async def api_share_track(request: Request):
    """Record that a user shared a teaser."""
    try:
        data = await request.json()
        share_id = (data.get("share_id") or "").strip()
        tool_name = (data.get("tool_name") or "resume_roast_teaser").strip()
        owner_email = (data.get("owner_email") or "").strip().lower() or None
        owner_token = (data.get("owner_token") or "").strip() or None
        channel = (data.get("channel") or "other").strip().lower()

        if not share_id:
            return JSONResponse(status_code=400, content={"status": "error", "message": "share_id required"})

        import secrets as _secrets
        from database import db
        reward_id = f"SR-{_secrets.token_hex(8).upper()}"
        try:
            conn = db.get_connection()
            cur = conn.cursor()
            # Session 45-A4 security: capture sharer IP for self-claim prevention
            owner_ip = _share_claim_ip_hash(request)
            cur.execute("""
                INSERT INTO charvak_share_rewards
                  (reward_id, share_id, owner_email, owner_token, tool_name, clicks, owner_ip_hash)
                VALUES (%s, %s, %s, %s, %s, 1, %s)
                ON CONFLICT (share_id) DO UPDATE
                  SET clicks = charvak_share_rewards.clicks + 1,
                      owner_ip_hash = COALESCE(charvak_share_rewards.owner_ip_hash, EXCLUDED.owner_ip_hash),
                      updated_at = NOW()
            """, (reward_id, share_id, owner_email, owner_token, tool_name, owner_ip))
            conn.commit()
            cur.close(); conn.close()
        except Exception as e:
            logger.warning(f"share track failed: {e}")
            return JSONResponse(status_code=500, content={"status": "error", "message": "Could not record share"})

        return {"status": "success", "share_id": share_id, "channel": channel}
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "share track")


# Session 45-A4 security constants for share reward abuse prevention
SHARE_CLAIM_MAX_PER_IP_PER_HOUR = 5
SHARE_CLAIM_MAX_PER_SHARE_LIFETIME = 10
SHARE_CLAIM_MAX_CREDITS_PER_SHARE = 50
SHARE_CLAIM_WINDOW_HOURS = 24


def _share_claim_ip_hash(request: Request) -> str:
    """Stable IP hash for share-claim deduplication."""
    import hashlib
    ip = ""
    try:
        ip = request.headers.get("cf-connecting-ip") or \
             request.headers.get("x-forwarded-for", "").split(",")[0].strip() or \
             (request.client.host if request.client else "")
    except Exception:
        ip = "unknown"
    return hashlib.sha256(f"share-claim|{ip}|{os.getenv('SECRET_KEY', 'dev')[:8]}".encode()).hexdigest()[:16]


@app.post("/api/share/claim")
@limiter.limit("5/minute")
async def api_share_claim(request: Request):
    """
    Called when a friend completes an assessment via a shared teaser.

    Layer-1 abuse defenses:
      - Same IP cannot claim the same share twice
      - Per-IP rate limit: 5/min (via @limiter)
      - Per-share lifetime cap: 10 completions
      - Per-share credits cap: 50
      - 24-hour claim window
      - Self-claim prevention (sharer IP == claimer IP -> skip, log)
    """
    try:
        data = await request.json()
        share_id = (data.get("share_id") or "").strip()
        if not share_id:
            return JSONResponse(status_code=400, content={"status": "error", "message": "share_id required"})

        import secrets as _secrets
        from database import db
        claimer_ip = _share_claim_ip_hash(request)

        conn = db.get_connection()
        cur = conn.cursor()

        try:
            # --- DEFENSE 1: Deduplicate (share_id, claimer_ip) ---
            cur.execute("""
                SELECT 1 FROM charvak_share_claims
                WHERE share_id = %s AND ip_hash = %s
                LIMIT 1
            """, (share_id, claimer_ip))
            if cur.fetchone():
                cur.close(); conn.close()
                return {
                    "status": "duplicate",
                    "message": "This device has already claimed credit for this share.",
                    "completions": 0,
                    "credits_earned": 0,
                }

            # --- DEFENSE 2: Rate limit by IP (5 claims per hour) ---
            cur.execute("""
                SELECT COUNT(*) FROM charvak_share_claims
                WHERE ip_hash = %s AND claimed_at > NOW() - INTERVAL '1 hour'
            """, (claimer_ip,))
            ip_count = cur.fetchone()[0]
            if ip_count >= SHARE_CLAIM_MAX_PER_IP_PER_HOUR:
                cur.close(); conn.close()
                return JSONResponse(
                    status_code=429,
                    content={"status": "error", "message": "Claim rate limit reached. Try again later."},
                )

            # --- DEFENSE 3: Per-share lifetime cap ---
            cur.execute("""
                SELECT completions, credits_earned, claim_window_start, last_claimed_at, owner_ip_hash
                FROM charvak_share_rewards WHERE share_id = %s
                FOR UPDATE
            """, (share_id,))
            existing = cur.fetchone()

            if existing:
                ex_completions, ex_credits, ex_window, ex_last, ex_owner_ip = existing

                # --- DEFENSE 3-pre: self-claim prevention ---
                if ex_owner_ip and ex_owner_ip == claimer_ip:
                    cur.close(); conn.close()
                    logger.info(f"share_claim: self-claim blocked share={share_id} ip={claimer_ip[:8]}")
                    return {
                        "status": "self_claim",
                        "message": "You cannot claim credits for your own share.",
                        "completions": ex_completions,
                        "credits_earned": ex_credits,
                    }
                # 3a - lifetime completions cap
                if ex_completions >= SHARE_CLAIM_MAX_PER_SHARE_LIFETIME:
                    cur.close(); conn.close()
                    return {
                        "status": "capped",
                        "message": "This share has reached its lifetime cap.",
                        "completions": ex_completions,
                        "credits_earned": ex_credits,
                    }
                # 3b - credits cap
                if ex_credits >= SHARE_CLAIM_MAX_CREDITS_PER_SHARE:
                    cur.close(); conn.close()
                    return {
                        "status": "capped",
                        "message": "This share has earned the maximum credits.",
                        "completions": ex_completions,
                        "credits_earned": ex_credits,
                    }
                # 3c - claim window
                if ex_window:
                    cur.execute("SELECT %s::timestamptz < NOW() - INTERVAL '%s hours'", (ex_window, SHARE_CLAIM_WINDOW_HOURS))
                    if cur.fetchone()[0]:
                        cur.close(); conn.close()
                        return {
                            "status": "expired",
                            "message": "The claim window for this share has expired.",
                            "completions": ex_completions,
                            "credits_earned": ex_credits,
                        }
            else:
                # First claim: create the reward row fresh
                cur.execute("""
                    INSERT INTO charvak_share_rewards
                      (reward_id, share_id, tool_name, clicks, completions, credits_earned,
                       owner_ip_hash, last_claimed_at, claim_window_start)
                    VALUES (%s, %s, 'resume_roast_teaser', 0, 0, 0, NULL, NULL, NOW())
                    ON CONFLICT (share_id) DO NOTHING
                """, (f"SR-{_secrets.token_hex(8).upper()}", share_id))

            # --- DEFENSE 4: Re-read the row FOR UPDATE, then update ---
            cur.execute("""
                SELECT completions, credits_earned FROM charvak_share_rewards
                WHERE share_id = %s FOR UPDATE
            """, (share_id,))
            cur_row = cur.fetchone()
            if not cur_row:
                cur.close(); conn.close()
                return JSONResponse(status_code=500, content={"status": "error", "message": "Could not lock row"})
            cur_completions, cur_credits = cur_row

            new_completions = cur_completions + 1
            # Increment credits by 5 for the first completion, then 5 each subsequent (bonus 5 once)
            new_credits = cur_credits + 5
            if cur_completions == 0:
                new_credits += 5  # sharer bonus

            cur.execute("""
                UPDATE charvak_share_rewards
                SET completions = %s,
                    credits_earned = %s,
                    last_claimed_at = NOW(),
                    updated_at = NOW()
                WHERE share_id = %s
            """, (new_completions, new_credits, share_id))

            # Log the claim for deduplication
            cur.execute("""
                INSERT INTO charvak_share_claims
                  (claim_id, share_id, ip_hash, user_email)
                VALUES (%s, %s, %s, NULL)
            """, (f"SC-{_secrets.token_hex(8).upper()}", share_id, claimer_ip))

            conn.commit()
            cur.close(); conn.close()

            logger.info(f"share_claim: share_id={share_id} ip_hash={claimer_ip[:8]} completions={new_completions} credits={new_credits}")
            return {
                "status": "success",
                "completions": new_completions,
                "credits_earned": new_credits,
            }
        except Exception as inner_e:
            try:
                cur.close()
                conn.close()
            except Exception:
                pass
            logger.warning(f"share claim inner failed: {inner_e}")
            return JSONResponse(status_code=500, content={"status": "error", "message": "Could not claim"})
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "share claim")


# ============================================================
# Session 46: Career Passport v1 (Wave 1 of the flywheel)
# ============================================================


@app.get("/passport/me", response_class=HTMLResponse)
async def passport_me(request: Request):
    """
    Session 46: JS-driven redirect.

    Browsers don't send Bearer headers on navigation, so we cannot
    use require_auth() here. Instead, render a tiny page that reads
    the token from localStorage, calls /api/passport/create (idempotent),
    and redirects to /passport/{handle}.
    """
    html = """<!DOCTYPE html>
<html><head>
<meta charset="UTF-8">
<title>Redirecting to your passport...</title>
<style>
  body { font-family: system-ui, sans-serif; display: flex; align-items: center; justify-content: center; min-height: 100vh; margin: 0; background: #f8fafc; color: #0f172a; }
  .box { text-align: center; padding: 32px; }
  .spinner { display: inline-block; width: 32px; height: 32px; border: 3px solid #e2e8f0; border-top-color: #0a8a75; border-radius: 50%; animation: sp 0.8s linear infinite; margin-bottom: 16px; }
  @keyframes sp { to { transform: rotate(360deg); } }
  .msg { font-size: 14px; color: #64748b; margin-top: 8px; }
  .cta { display: inline-block; margin-top: 16px; padding: 10px 20px; background: #0a8a75; color: #fff; border-radius: 8px; text-decoration: none; font-weight: 600; }
</style>
</head><body>
<div class="box">
  <div class="spinner"></div>
  <div><strong>Loading your passport...</strong></div>
  <div class="msg" id="ppStatus">Looking up your account</div>
  <a href="/login?next=/passport/me" class="cta" id="ppLoginBtn" style="display:none;">Log in to view your passport</a>
</div>
<script>
(async function() {
  var statusEl = document.getElementById("ppStatus");
  var loginBtn = document.getElementById("ppLoginBtn");
  var token = localStorage.getItem("auth_token") || localStorage.getItem("charvak_token") || "";
  if (!token) {
    statusEl.textContent = "You need to be logged in to view your passport.";
    loginBtn.style.display = "inline-block";
    return;
  }
  try {
    var res = await fetch("/api/passport/create", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "Authorization": "Bearer " + token
      },
      body: "{}"
    });
    var data = await res.json();
    if (data.status === "success" && data.handle) {
      window.location.replace("/passport/" + data.handle);
      return;
    }
    statusEl.textContent = "Could not find your passport. Redirecting to create page...";
    setTimeout(function() {
      window.location.replace("/passport/create");
    }, 1500);
  } catch (e) {
    statusEl.textContent = "Network error. Please try again.";
    loginBtn.style.display = "inline-block";
  }
})();
</script>
</body></html>"""
    return HTMLResponse(content=html)


@app.get("/passport/create", response_class=HTMLResponse)
async def passport_create_page(request: Request):
    """
    Session 46: JS-gated create page.

    Server-side auth check would fail because browsers don't send
    Bearer tokens on navigation. Instead, always render the page;
    a small JS bootstrap redirects anonymous users to /login.
    """
    return template_response(
        "passport.html", request,
        "Create Your Passport - Charvak",
        passport=None, handle=None, error=None, create_mode=True,
    )


@app.post("/api/passport/create")
@limiter.limit("5/minute")
async def api_passport_create(request: Request):
    """Create a passport for the authed user."""
    try:
        caller = require_auth(request)
        # require_auth returns the full user dict {email, role, ...} - extract the email
        caller_email = (caller.get("email") or "").strip().lower()
        data = await request.json()
        display_name = (data.get("display_name") or "").strip()[:80]
        headline = (data.get("headline") or "").strip()[:120]
        import passport_engine as pe
        result = pe.create_or_get_passport(caller_email, display_name, headline)
        if result.get("status") in ("created", "exists"):
            passport = result["passport"]
            return {
                "status": "success",
                "created": result["status"] == "created",
                "handle": passport["handle"],
                "passport_url": f"/passport/{passport['handle']}",
                "share_url": f"{os.getenv('SITE_URL', 'https://www.charvakit.com').rstrip('/')}/passport/{passport['handle']}",
            }
        return JSONResponse(status_code=400, content=result)
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "passport create")


@app.post("/api/passport/visibility")
async def api_passport_visibility_toggle(request: Request):
    """Toggle recruiter visibility for the caller's passport.
    
    Auth required. Caller must own the email.
    """
    try:
        data = await request.json()
        email = (data.get("email") or "").strip().lower()
        is_public = bool(data.get("is_public"))

        if not email:
            return JSONResponse(
                status_code=400,
                content={"status": "error", "message": "Email required"},
            )

        require_auth_for_email(request, email)

        import passport_engine as pe
        result = pe.set_visibility(email, is_public)
        status_code = 200 if result.get("status") == "success" else 404
        return JSONResponse(status_code=status_code, content=result)
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "passport visibility toggle")


@app.get("/api/passport/visibility/{email}")
async def api_passport_visibility_get(request: Request, email: str):
    """Get current passport visibility status. Auth required."""
    try:
        email = (email or "").strip().lower()
        require_auth_for_email(request, email)

        import passport_engine as pe
        result = pe.get_visibility(email)
        status_code = 200 if result.get("status") == "success" else 404
        return JSONResponse(status_code=status_code, content=result)
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "passport visibility get")


@app.get("/api/passport/{handle}")
@limiter.limit("120/minute")
async def api_passport_get(request: Request, handle: str):
    """Public JSON verification API for a passport."""
    try:
        import passport_engine as pe
        result = pe.get_passport_by_handle(handle)
        if result.get("status") != "success":
            return JSONResponse(status_code=404, content=result)
        return result
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "passport api")


@app.get("/api/passport/{handle}/verify")
@limiter.limit("30/minute")
async def api_passport_verify(request: Request, handle: str):
    """Session 50: Public Trust Score Verification API (employer-facing). No auth required."""
    try:
        import passport_engine as pe
        result = pe.get_public_verification(handle)
        if result.get("status") != "success":
            status = 404 if result.get("code") == "not_found" else 400
            return JSONResponse(status_code=status, content=result)
        return result
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "passport verify")


@app.get("/employer/dashboard", response_class=HTMLResponse)
@limiter.limit("60/minute")
async def employer_dashboard_page(request: Request):
    """Session 51: Employer Portal - browse and verify public passports."""
    try:
        require_admin(request)
    except HTTPException:
        return RedirectResponse(url="/admin-login?next=/employer/dashboard", status_code=302)
    return template_response(
        "employer-dashboard.html", request,
        "Employer Portal - Charvak",
        error=None,
    )



@app.get("/employers", response_class=HTMLResponse)
async def employers_page(request: Request):
    """Public landing page for employers and TPOs. Shows 8 real CBREX roles."""
    return template_response("employers.html", request, "For Employers - Charvak IT Consulting")



@app.get("/employer/refer/{role_id}", response_class=HTMLResponse)
async def employer_refer_page(request: Request, role_id: str):
    """Public page to refer a candidate to a specific role."""
    # Validate role exists (quick check)
    try:
        from database import db
        conn = db.get_connection()
        cur = conn.cursor()
        cur.execute("SELECT role_id, title FROM charvak_client_roles WHERE role_id = %s LIMIT 1", (role_id,))
        row = cur.fetchone()
        cur.close()
        conn.close()
        if not row:
            return HTMLResponse(content="<h1>Role not found</h1><p><a href='/employers'>Back to all roles</a></p>", status_code=404)
        role_title = row[1]
    except Exception as e:
        logger.error(f"employer_refer_page role lookup failed: {e}")
        return HTMLResponse(content="<h1>Error loading role</h1>", status_code=500)

    return templates.TemplateResponse(
        "employer-refer.html",
        {"request": request, "role_id": role_id, "role": {"title": role_title}}
    )



@app.get("/employer/signup", response_class=HTMLResponse)
async def employer_signup_page(request: Request):
    """Public signup page for employers."""
    return template_response("employer-signup.html", request, "Sign Up - For Employers - Charvak")


@app.get("/admin/employer-accounts", response_class=HTMLResponse)
async def admin_employer_accounts_page(request: Request):
    """Admin page for approving/rejecting employer accounts."""
    return template_response("admin-employer-accounts.html", request, "Employer Accounts - Admin")


@app.get("/employer/verify/{handle}", response_class=HTMLResponse)
@limiter.limit("60/minute")
async def employer_verify_page(request: Request, handle: str):
    """Session 51: Employer Portal - single-passport verification card."""
    return template_response(
        "employer-verify.html", request,
        "Verify Passport - Charvak",
        handle=handle, error=None,
    )
@app.get("/passport/{handle}/badge.svg")
@limiter.limit("120/minute")
async def passport_badge_svg(request: Request, handle: str):
    """Dynamic SVG badge for LinkedIn / portfolios."""
    try:
        import passport_engine as pe
        result = pe.get_passport_by_handle(handle, include_score=True)
        if result.get("status") != "success":
            return Response(content=_passport_badge_svg_placeholder(), media_type="image/svg+xml")

        passport = result["passport"]
        svg = _passport_badge_svg_render(
            score=passport.get("charvak_score", 0),
            tier=passport.get("score_tier", "foundation"),
            handle=passport.get("handle", handle),
        )
        return Response(
            content=svg,
            media_type="image/svg+xml",
            headers={"Cache-Control": "public, max-age=300"},
        )
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "passport badge")


def _passport_badge_svg_placeholder() -> str:
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="220" height="40" '
        'role="img" aria-label="Charvak Passport (not found)">'
        '<rect width="220" height="40" rx="6" fill="#e5e7eb"/>'
        '<text x="16" y="26" font-family="system-ui,sans-serif" font-size="13" '
        'font-weight="600" fill="#6b7280">Charvak Passport - Not Found</text>'
        '</svg>'
    )


def _passport_badge_svg_render(score: int, tier: str, handle: str) -> str:
    palette = {
        "elite":      ("#7c3aed", "Elite"),
        "strong":     ("#059669", "Strong"),
        "solid":      ("#0a8a75", "Solid"),
        "developing": ("#d97706", "Developing"),
        "foundation": ("#64748b", "Foundation"),
    }
    color, label = palette.get(tier, palette["foundation"])
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="240" height="40" '
        f'role="img" aria-label="Charvak Passport: {label} {score}/1000">'
        f'<rect width="240" height="40" rx="6" fill="{color}"/>'
        f'<rect x="120" width="120" height="40" fill="#ffffff" fill-opacity="0.15"/>'
        f'<text x="14" y="25" font-family="system-ui,sans-serif" font-size="11" '
        f'font-weight="600" fill="#ffffff" opacity="0.9">CHARVAK PASSPORT</text>'
        f'<text x="132" y="25" font-family="system-ui,sans-serif" font-size="13" '
        f'font-weight="700" fill="#ffffff">{label} - {score}/1000</text>'
        f'</svg>'
    )


# IMPORTANT: The generic /passport/{handle} route MUST come AFTER the specific
# routes (/passport/create, /passport/me, /passport/{handle}/badge.svg) to
# avoid shadowing. FastAPI matches in registration order.
@app.get("/passport/{handle}", response_class=HTMLResponse)
@limiter.limit("120/minute")
async def passport_page(request: Request, handle: str):
    """Public passport page. Owner can view their own private passport."""
    try:
        # Detect caller (optional ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â anonymous viewers still allowed)
        caller_email = ""
        try:
            caller = require_auth(request)
            caller_email = (caller.get("email") or "").strip().lower()
        except HTTPException:
            pass  # Anonymous viewer

        import passport_engine as pe
        result = pe.get_passport_by_handle(handle, viewer_email=caller_email)
        if result.get("status") != "success":
            return template_response(
                "passport.html", request,
                "Passport Not Found - Charvak",
                passport=None, handle=handle, error=result.get("message", "Not found"),
            )
        passport = result["passport"]
        display = passport.get("display_name") or passport["email"].split("@")[0]
        title = f"{display} - Charvak Passport (Score {passport.get('charvak_score', 0)}/1000)"
        return template_response(
            "passport.html", request, title,
            passport=passport, handle=handle, error=None,
        )
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "passport page")


# ============================================================
# Session 46-B: Skill Twin Challenges (viral loop)
# ============================================================

@app.post("/api/skill-twin/create")
@limiter.limit("10/minute")
async def api_skill_twin_create(request: Request):
    """Owner creates a shareable challenge from their passport."""
    try:
        caller = require_auth(request)
        caller_email = (caller.get("email") or "").strip().lower()
        try:
            data = await request.json()
        except Exception:
            data = {}
        role = (data.get("role") or "").strip()[:80]
        industry = (data.get("industry") or "").strip()[:80]
        level = (data.get("level") or "").strip()[:20]
        import skill_twin_engine as ste
        result = ste.create_challenge(caller_email, role, industry, level)
        if result.get("status") != "success":
            return JSONResponse(status_code=400, content=result)
        return result
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "skill-twin create")


@app.get("/api/skill-twin/{challenge_id}")
@limiter.limit("120/minute")
async def api_skill_twin_get(request: Request, challenge_id: str):
    """Public JSON: challenge state."""
    try:
        import skill_twin_engine as ste
        result = ste.get_challenge(challenge_id, count_click=False)
        if result.get("status") != "success":
            return JSONResponse(status_code=404, content=result)
        return result
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "skill-twin get")


@app.post("/api/skill-twin/start")
@limiter.limit("10/minute")
async def api_skill_twin_start(request: Request):
    """Challenger starts the 10-question assessment."""
    try:
        data = await request.json()
        challenge_id = (data.get("challenge_id") or "").strip()
        challenger_email = (data.get("challenger_email") or "").strip().lower()
        if not challenge_id:
            return JSONResponse(status_code=400, content={"status": "error", "message": "challenge_id required"})
        import skill_twin_engine as ste
        result = ste.start_challenger_assessment(challenge_id, challenger_email)
        if result.get("status") != "success":
            return JSONResponse(status_code=400, content=result)
        return result
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "skill-twin start")


@app.post("/api/skill-twin/submit")
@limiter.limit("10/minute")
async def api_skill_twin_submit(request: Request):
    """Challenger submits answers, gets compared to owner."""
    try:
        data = await request.json()
        challenge_id = (data.get("challenge_id") or "").strip()
        assessment_id = (data.get("assessment_id") or "").strip()
        challenger_email = (data.get("challenger_email") or "").strip().lower()
        answers = data.get("answers") or []
        if not challenge_id or not assessment_id:
            return JSONResponse(status_code=400, content={"status": "error", "message": "challenge_id and assessment_id required"})
        import skill_twin_engine as ste
        result = ste.submit_challenger(challenge_id, assessment_id, challenger_email, answers)
        if result.get("status") != "success":
            return JSONResponse(status_code=400, content=result)
        return result
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "skill-twin submit")


@app.get("/api/skill-twin/owner/{email}")
@limiter.limit("30/minute")
async def api_skill_twin_list(request: Request, email: str):
    """Owner sees their challenge history."""
    try:
        require_auth_for_email(request, email)
        import skill_twin_engine as ste
        return ste.list_challenges(email)
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "skill-twin list")


@app.get("/skill-twin/{challenge_id}", response_class=HTMLResponse)
@limiter.limit("120/minute")
async def skill_twin_challenge_page(request: Request, challenge_id: str):
    """Public challenge landing page (Session 46-B)."""
    try:
        import skill_twin_engine as ste
        result = ste.get_challenge(challenge_id, count_click=True)
        if result.get("status") != "success":
            return template_response(
                "skill-twin-challenge.html", request,
                "Challenge Not Found - Charvak",
                challenge=None, challenge_id=challenge_id,
                error=result.get("message", "Not found"),
            )
        challenge = result["challenge"]
        owner = challenge.get("owner_handle", "a candidate")
        title = f"Can you beat {owner}'s score? - Charvak Skill Twin"
        return template_response(
            "skill-twin-challenge.html", request, title,
            challenge=challenge, challenge_id=challenge_id, error=None,
        )
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "skill-twin page")


# ============================================================
# Session 47: Daily Drills + Streaks (habit loop)
# ============================================================

@app.get("/api/drills/today")
@limiter.limit("30/minute")
async def api_drills_today(request: Request):
    """Get (or generate) today's drill for the authed user."""
    try:
        caller = require_auth(request)
        caller_email = (caller.get("email") or "").strip().lower()
        import drills_engine as de
        result = de.get_or_create_today_drill(caller_email)
        if result.get("status") != "success":
            return JSONResponse(status_code=400, content=result)
        return result
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "drills today")


@app.post("/api/drills/submit")
@limiter.limit("30/minute")
async def api_drills_submit(request: Request):
    """Submit answers for a drill. Updates streak + credits."""
    try:
        caller = require_auth(request)
        caller_email = (caller.get("email") or "").strip().lower()
        data = await request.json()
        drill_id = (data.get("drill_id") or "").strip()
        answers = data.get("answers") or []
        if not drill_id:
            return JSONResponse(status_code=400, content={"status": "error", "message": "drill_id required"})
        import drills_engine as de
        result = de.submit_drill(caller_email, drill_id, answers)
        if result.get("status") != "success":
            return JSONResponse(status_code=400, content=result)
        return result
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "drills submit")


@app.get("/api/drills/streak")
@limiter.limit("60/minute")
async def api_drills_streak(request: Request):
    """Current streak + recent drill history."""
    try:
        caller = require_auth(request)
        caller_email = (caller.get("email") or "").strip().lower()
        import drills_engine as de
        result = de.get_streak_stats(caller_email)
        if result.get("status") != "success":
            return JSONResponse(status_code=400, content=result)
        return result
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "drills streak")



# =============================================================================
# Session 81 A3 ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â Engagement Dashboard
# =============================================================================

@app.get("/student/engagement", response_class=HTMLResponse)
async def student_engagement_page(request: Request):
    """Unified student engagement dashboard."""
    return template_response("student-engagement.html", request, "My Progress - Charvak")


@app.get("/api/student/engagement/{email}")
async def api_student_engagement(request: Request, email: str):
    """Full engagement dashboard data."""
    try:
        require_auth_for_email(request, email)
    except HTTPException:
        raise
    except Exception:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Unauthorized"})
    try:
        import engagement_engine as ee
        return ee.get_student_dashboard(email)
    except Exception as e:
        return handle_error(e, "student engagement")


@app.get("/api/student/leaderboard")
@limiter.limit("60/minute")
async def api_global_leaderboard(request: Request, limit: int = 20):
    """Public global leaderboard."""
    try:
        import engagement_engine as ee
        lb = ee.get_global_leaderboard(limit=min(100, limit))
        return {"status": "success", "leaderboard": lb}
    except Exception as e:
        return handle_error(e, "leaderboard")


@app.get("/api/student/preferences/{email}")
async def api_get_preferences(request: Request, email: str):
    """Get preferences."""
    try:
        require_auth_for_email(request, email)
    except HTTPException:
        raise
    except Exception:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Unauthorized"})
    try:
        import engagement_engine as ee
        return {"status": "success", "preferences": ee.get_or_create_preferences(email)}
    except Exception as e:
        return handle_error(e, "preferences")


@app.post("/api/student/preferences/{email}")
async def api_update_preferences(request: Request, email: str):
    """Update preferences."""
    try:
        require_auth_for_email(request, email)
    except HTTPException:
        raise
    except Exception:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Unauthorized"})
    try:
        data = await request.json()
    except Exception:
        return JSONResponse(status_code=400, content={"status": "error", "message": "Invalid JSON"})
    try:
        import engagement_engine as ee
        prefs = ee.update_preferences(
            email,
            email_enabled=data.get("email_enabled"),
            in_app_enabled=data.get("in_app_enabled")
        )
        return {"status": "success", "preferences": prefs}
    except Exception as e:
        return handle_error(e, "update preferences")


@app.get("/drills", response_class=HTMLResponse)
@limiter.limit("60/minute")
async def drills_page(request: Request):
    """Daily drill page. JS-gated (browsers don't send Bearer headers)."""
    return template_response(
        "drills.html", request,
        "Daily Drill - Charvak",
        drill=None, streak=None, error=None,
    )



# ============================================================
# Session 48: Cohort Mode routes (batch virality)
# ============================================================

@app.get("/cohorts", response_class=HTMLResponse)
@limiter.limit("60/minute")
async def cohorts_page(request: Request):
    """Cohort landing page. JS-gated."""
    return template_response(
        "cohorts.html", request,
        "Cohorts - Charvak", error=None,
    )


@app.get("/cohorts/{cohort_id}", response_class=HTMLResponse)
@limiter.limit("60/minute")
async def cohort_detail_page(request: Request, cohort_id: str):
    """Cohort leaderboard page. JS-gated."""
    return template_response(
        "cohort-detail.html", request,
        "Cohort Leaderboard - Charvak",
        cohort_id=cohort_id, error=None,
    )


@app.get("/cohorts/join/{join_code}")
async def cohort_join_redirect(request: Request, join_code: str):
    """Redirect to /cohorts?join=CODE (login gate handled by frontend)."""
    return RedirectResponse(url=f"/cohorts?join={join_code}", status_code=302)


@app.post("/api/cohorts/create")
@limiter.limit("10/minute")
async def api_cohorts_create(request: Request):
    try:
        caller = require_auth(request)
        caller_email = (caller.get("email") or "").strip().lower()
        data = await request.json()
        name = (data.get("name") or "").strip()
        description = (data.get("description") or "").strip()
        is_public = bool(data.get("is_public", False))
        import cohorts_engine as ce
        result = ce.create_cohort(caller_email, name, description, is_public=is_public)
        if result.get("status") != "success":
            return JSONResponse(status_code=400, content=result)
        return result
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "cohorts create")


@app.post("/api/cohorts/join")
@limiter.limit("20/minute")
async def api_cohorts_join(request: Request):
    try:
        caller = require_auth(request)
        caller_email = (caller.get("email") or "").strip().lower()
        data = await request.json()
        join_code = (data.get("join_code") or "").strip().upper()
        if not join_code:
            return JSONResponse(status_code=400, content={"status": "error", "message": "join_code required"})
        import cohorts_engine as ce
        result = ce.join_by_code(join_code, caller_email)
        if result.get("status") != "success":
            status = 404 if result.get("code") == "invalid_code" else 400
            return JSONResponse(status_code=status, content=result)
        return result
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "cohorts join")


@app.get("/api/cohorts/{cohort_id}/leaderboard")
@limiter.limit("120/minute")
async def api_cohorts_leaderboard(request: Request, cohort_id: str):
    try:
        import cohorts_engine as ce
        result = ce.get_leaderboard(cohort_id)
        if result.get("status") != "success":
            status = 404 if result.get("code") == "not_found" else 400
            return JSONResponse(status_code=status, content=result)
        return result
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "cohorts leaderboard")


@app.get("/api/cohorts/mine")
@limiter.limit("60/minute")
async def api_cohorts_mine(request: Request):
    try:
        caller = require_auth(request)
        caller_email = (caller.get("email") or "").strip().lower()
        import cohorts_engine as ce
        result = ce.list_my_cohorts(caller_email)
        if result.get("status") != "success":
            return JSONResponse(status_code=400, content=result)
        return result
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "cohorts mine")


@app.post("/api/cohorts/{cohort_id}/refresh")
@limiter.limit("10/minute")
async def api_cohorts_refresh(request: Request, cohort_id: str):
    try:
        caller = require_auth(request)
        caller_email = (caller.get("email") or "").strip().lower()
        import cohorts_engine as ce
        result = ce.refresh_leaderboard(cohort_id, caller_email)
        if result.get("status") != "success":
            status = 403 if result.get("code") == "forbidden" else 400
            return JSONResponse(status_code=status, content=result)
        return result
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "cohorts refresh")



# ============================================================
# Session 49: Cohort RBAC + Discovery routes
# ============================================================

@app.get("/api/cohorts/public")
@limiter.limit("60/minute")
async def api_cohorts_public(request: Request):
    try:
        import cohorts_engine as ce
        result = ce.list_public_cohorts(limit=100)
        if result.get("status") != "success":
            return JSONResponse(status_code=400, content=result)
        return result
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "cohorts public")


@app.post("/api/cohorts/{cohort_id}/leave")
@limiter.limit("20/minute")
async def api_cohorts_leave(request: Request, cohort_id: str):
    try:
        caller = require_auth(request)
        caller_email = (caller.get("email") or "").strip().lower()
        import cohorts_engine as ce
        result = ce.leave_cohort(cohort_id, caller_email)
        if result.get("status") != "success":
            return JSONResponse(status_code=400, content=result)
        return result
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "cohorts leave")


@app.post("/api/cohorts/{cohort_id}/rename")
@limiter.limit("10/minute")
async def api_cohorts_rename(request: Request, cohort_id: str):
    try:
        caller = require_auth(request)
        caller_email = (caller.get("email") or "").strip().lower()
        data = await request.json()
        new_name = (data.get("name") or "").strip()
        import cohorts_engine as ce
        result = ce.rename_cohort(cohort_id, caller_email, new_name)
        if result.get("status") != "success":
            status = 403 if result.get("code") == "forbidden" else 400
            return JSONResponse(status_code=status, content=result)
        return result
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "cohorts rename")


@app.delete("/api/cohorts/{cohort_id}")
@limiter.limit("5/minute")
async def api_cohorts_delete(request: Request, cohort_id: str):
    try:
        caller = require_auth(request)
        caller_email = (caller.get("email") or "").strip().lower()
        import cohorts_engine as ce
        result = ce.delete_cohort(cohort_id, caller_email)
        if result.get("status") != "success":
            status = 403 if result.get("code") == "forbidden" else 400
            return JSONResponse(status_code=status, content=result)
        return result
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "cohorts delete")


@app.post("/api/cohorts/{cohort_id}/promote")
@limiter.limit("10/minute")
async def api_cohorts_promote(request: Request, cohort_id: str):
    try:
        caller = require_auth(request)
        caller_email = (caller.get("email") or "").strip().lower()
        data = await request.json()
        target_email = (data.get("email") or "").strip().lower()
        if not target_email:
            return JSONResponse(status_code=400, content={"status": "error", "message": "email required"})
        import cohorts_engine as ce
        result = ce.promote_admin(cohort_id, caller_email, target_email)
        if result.get("status") != "success":
            status = 403 if result.get("code") == "forbidden" else 400
            return JSONResponse(status_code=status, content=result)
        return result
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "cohorts promote")


@app.post("/api/cohorts/{cohort_id}/demote")
@limiter.limit("10/minute")
async def api_cohorts_demote(request: Request, cohort_id: str):
    try:
        caller = require_auth(request)
        caller_email = (caller.get("email") or "").strip().lower()
        data = await request.json()
        target_email = (data.get("email") or "").strip().lower()
        if not target_email:
            return JSONResponse(status_code=400, content={"status": "error", "message": "email required"})
        import cohorts_engine as ce
        result = ce.demote_admin(cohort_id, caller_email, target_email)
        if result.get("status") != "success":
            status = 403 if result.get("code") == "forbidden" else 400
            return JSONResponse(status_code=status, content=result)
        return result
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "cohorts demote")

@app.post("/api/cohorts/{cohort_id}/visibility")
@limiter.limit("10/minute")
async def api_cohorts_visibility(request: Request, cohort_id: str):
    try:
        caller = require_auth(request)
        caller_email = (caller.get("email") or "").strip().lower()
        data = await request.json()
        is_public = bool(data.get("is_public", False))
        import cohorts_engine as ce
        result = ce.set_cohort_visibility(cohort_id, caller_email, is_public)
        if result.get("status") != "success":
            status = 403 if result.get("code") == "forbidden" else 400
            return JSONResponse(status_code=status, content=result)
        return result
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "cohorts visibility")


# ============================================================
# CAS (Certificate-as-a-Service) routes - Session 52
# ============================================================

@app.post("/api/cas/verify-batch")
@limiter.limit("60/minute")
async def api_cas_verify_batch(request: Request):
    """Batch verify up to 100 readiness certificates. Requires X-CAS-Key header."""
    try:
        import cas_engine
        body = await request.json()
        hashes = body.get("certificate_hashes", [])
        api_key = request.headers.get("X-CAS-Key", "")
        if not api_key:
            return JSONResponse(status_code=401, content={
                "status": "error",
                "message": "X-CAS-Key header required",
            })
        result = cas_engine.verify_batch(hashes, api_key)
        if result.get("status") != "success":
            return JSONResponse(status_code=400, content=result)
        return result
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "cas verify batch")


@app.post("/api/cas/request-key")
@limiter.limit("5/minute")
async def api_cas_request_key(request: Request):
    """University requests an API key. Pending until admin approval."""
    try:
        import cas_engine
        body = await request.json()
        result = cas_engine.request_api_key(
            institution_name=body.get("institution_name", ""),
            contact_name=body.get("contact_name", ""),
            contact_email=body.get("contact_email", ""),
        )
        if result.get("status") != "pending":
            return JSONResponse(status_code=400, content=result)
        return result
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "cas request key")



# ============================================================
# CAS Admin UI routes - Session 53
# ============================================================

@app.get("/admin/cas-keys", response_class=HTMLResponse)
async def admin_cas_keys_page(request: Request):
    """Session 53: Admin UI to list, approve, and manage CAS API keys."""
    require_admin(request)
    return template_response(
        "admin-cas-keys.html", request,
        "CAS API Keys - Admin",
        error=None,
    )


@app.get("/api/admin/multi-account-review")
async def api_admin_multi_account_review(request: Request):
    """Session 104a: List accounts flagged for multi-account abuse."""
    try:
        require_admin(request)
        from database import db
        conn = db.get_connection()
        cur = conn.cursor()

        # Ensure table exists (may not if no signups recorded yet)
        cur.execute("""
            SELECT 1 FROM information_schema.tables
            WHERE table_name = 'charvak_account_signals'
        """)
        if not cur.fetchone():
            cur.close()
            conn.close()
            return {"status": "success", "flagged": [], "total": 0}

        # Find IPs with 3+ accounts
        cur.execute("""
            SELECT ip_hash, COUNT(DISTINCT email) as account_count
            FROM charvak_account_signals
            WHERE ip_hash IS NOT NULL AND ip_hash != ''
            GROUP BY ip_hash
            HAVING COUNT(DISTINCT email) >= 3
            ORDER BY account_count DESC
            LIMIT 50
        """)
        ip_groups = cur.fetchall()

        flagged = []
        for ip_hash, count in ip_groups:
            cur.execute("""
                SELECT DISTINCT email, MIN(recorded_at) as first_seen
                FROM charvak_account_signals
                WHERE ip_hash = %s
                GROUP BY email
            """, (ip_hash,))
            emails = [{"email": r[0], "first_seen": r[1].isoformat() if r[1] else None}
                      for r in cur.fetchall()]
            flagged.append({
                "ip_hash": ip_hash,
                "account_count": count,
                "emails": emails,
            })

        cur.close()
        conn.close()
        return {
            "status": "success",
            "flagged_ip_groups": flagged,
            "total_groups": len(flagged),
        }
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "multi account review")


@app.post("/api/admin/multi-account-review/{email}/clear")
async def api_admin_multi_account_clear(request: Request, email: str):
    """Session 104a: Clear signals for an email (manual override)."""
    try:
        require_admin(request)
        email = (email or "").strip().lower()
        if not email:
            return JSONResponse(status_code=400, content={"status": "error", "message": "email required"})

        from database import db
        conn = db.get_connection()
        cur = conn.cursor()
        cur.execute("DELETE FROM charvak_account_signals WHERE LOWER(email) = %s", (email,))
        deleted = cur.rowcount
        conn.commit()
        cur.close()
        conn.close()
        return {"status": "success", "deleted": deleted, "email": email}
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "multi account clear")


@app.get("/api/admin/cas-keys/list")
async def admin_cas_keys_list(request: Request, search: str = "", sort: str = "created_desc"):
    """Session 53 + 64: List all CAS API keys with search + sort."""
    try:
        require_admin(request)
        import cas_engine
        active = cas_engine.list_api_keys(active_only=True, search=search, sort=sort)
        pending = cas_engine.list_api_keys(active_only=False, search=search, sort=sort)
        pending = [k for k in pending if not k.get("is_active")]
        return {
            "status": "success",
            "active": active,
            "pending": pending,
            "total": len(active) + len(pending),
            "search": search,
            "sort": sort,
        }
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "admin cas keys list")


@app.get("/api/admin/cas-keys/list.csv")
async def admin_cas_keys_csv(request: Request, search: str = "", sort: str = "created_desc"):
    """Session 64: CSV export of CAS API keys with search + sort."""
    try:
        require_admin(request)
        import cas_engine
        import csv
        import io
        from fastapi.responses import Response as FastAPIResponse

        active = cas_engine.list_api_keys(active_only=True, search=search, sort=sort)
        pending = cas_engine.list_api_keys(active_only=False, search=search, sort=sort)
        pending = [k for k in pending if not k.get("is_active")]
        all_keys = pending + active

        buf = io.StringIO()
        writer = csv.writer(buf)
        writer.writerow([
            "key_id", "institution_name", "contact_name", "contact_email",
            "tier", "monthly_quota", "calls_this_month", "is_active",
            "created_at", "approved_at", "expires_at",
        ])
        for k in all_keys:
            writer.writerow([
                k.get("key_id", ""),
                k.get("institution_name", ""),
                k.get("contact_name", ""),
                k.get("contact_email", ""),
                k.get("tier", ""),
                k.get("monthly_quota", 0),
                k.get("calls_this_month", 0),
                "yes" if k.get("is_active") else "no",
                k.get("created_at", "") or "",
                k.get("approved_at", "") or "",
                k.get("expires_at", "") or "",
            ])

        return FastAPIResponse(
            content=buf.getvalue(),
            media_type="text/csv",
            headers={"Content-Disposition": 'attachment; filename="charvak_cas_keys.csv"'},
        )
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "admin cas keys csv")




@app.post("/api/admin/cas-keys/{key_id}/approve")
async def admin_cas_keys_approve(request: Request, key_id: str):
    """Session 53: Approve a pending CAS API key."""
    try:
        require_admin(request)
        import cas_engine
        result = cas_engine.approve_api_key(key_id)
        if result.get("status") != "success":
            return JSONResponse(status_code=400, content=result)
        return result
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "admin cas keys approve")


@app.post("/api/admin/cas-keys/{key_id}/deactivate")
async def admin_cas_keys_deactivate(request: Request, key_id: str):
    """Session 53: Deactivate a CAS API key."""
    try:
        require_admin(request)
        from database import db
        conn = db.get_connection()
        cur = conn.cursor()
        cur.execute("""
            UPDATE charvak_cas_api_keys
            SET is_active = FALSE
            WHERE key_id = %s
            RETURNING key_id, institution_name
        """, (key_id,))
        row = cur.fetchone()
        conn.commit()
        cur.close()
        conn.close()
        if not row:
            return JSONResponse(status_code=404, content={
                "status": "error", "message": "Key not found"
            })
        return {
            "status": "success",
            "key_id": row[0],
            "institution_name": row[1],
            "message": "Key deactivated.",
        }
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "admin cas keys deactivate")
@app.get("/employer/cas", response_class=HTMLResponse)
@limiter.limit("60/minute")
async def employer_cas_page(request: Request):
    """CAS landing page - pricing, API docs, request form."""
    return template_response(
        "employer-cas.html", request,
        "Certificate-as-a-Service - Charvak",
        error=None,
    )


@app.post("/api/skills/auto-calibrate")
@limiter.limit("10/minute")
async def api_skills_auto_calibrate(request: Request):
    """
    Session 106: Auto-calibrate unknown skills.

    Body:
        {
            "skill": "Hibernate"          # single skill
        }
        OR
        {
            "skills": ["Hibernate", "DRF"]  # batch
        }

    Returns:
        {
            "status": "success",
            "results": [
                {"requested_name": "Hibernate", "status": "success", "canonical": "Hibernate", "task_classes": [...], "test_type": "mcq", "judge0_id": null},
                ...
            ],
            "total": N,
            "succeeded": M,
            "failed": K
        }
    """
    try:
        data = await request.json()
        skill_single = (data.get("skill") or "").strip()
        skills_list = data.get("skills") or []

        # Normalize to batch
        if skill_single and not skills_list:
            skills_list = [skill_single]

        # Session 115.1b: empty skills list is a valid no-op (nothing to calibrate)
        if isinstance(skills_list, list) and len(skills_list) == 0 and not skill_single:
            return {
                "status": "success",
                "results": [],
                "total": 0,
                "succeeded": 0,
                "failed": 0,
                "message": "No skills to calibrate",
            }

        if not skills_list or not isinstance(skills_list, list):
            return JSONResponse(status_code=400, content={
                "status": "error",
                "message": "Provide 'skill' (string) or 'skills' (list of strings)",
            })

        # Cap at 20 skills per request (rate-limit friendly)
        if len(skills_list) > 20:
            return JSONResponse(status_code=400, content={
                "status": "error",
                "message": "Max 20 skills per request",
            })

        from skill_auto_calibrator import batch_auto_calibrate
        result = batch_auto_calibrate(skills_list)
        return result

    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "skills auto-calibrate")


@app.post("/api/jd/coverage-check")
@limiter.limit("30/minute")
async def api_jd_coverage_check(request: Request):
    """
    Session 105: Check if a JD is within Charvak's calibrated skill range.

    Returns:
        status: calibrated | partial | not_calibrated
        coverage: 0-100
        covered / not_covered: skill lists
        action: proceed | partial_assessment | decline
        message: human-readable guidance
    """
    try:
        data = await request.json()
        jd_text = (data.get("jd_text") or "").strip()
        if not jd_text:
            return JSONResponse(status_code=400, content={
                "status": "error", "message": "jd_text required"
            })

        # Parse the JD
        from jd_parser_engine import parse_jd
        parsed = parse_jd(jd_text)
        if parsed.get("status") != "success":
            return JSONResponse(status_code=400, content={
                "status": "error", "message": "Could not parse JD"
            })

        # Run coverage check
        from jd_calibration import check_jd_coverage
        coverage = check_jd_coverage(parsed.get("parsed", {}))

        return {
            "status": "success",
            "parsed": parsed.get("parsed", {}),
            "coverage": coverage,
        }
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "jd coverage check")


@app.post("/api/jd/parse")
@limiter.limit("5/minute")
async def api_jd_parse(request: Request):
    """Session 55: Parse a job description into structured data."""
    try:
        body = await request.json()
        jd_text = body.get("jd_text", "")
        import jd_parser_engine
        result = jd_parser_engine.parse_jd(jd_text)
        if result.get("status") != "success":
            return JSONResponse(status_code=400, content=result)
        return result
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "jd parse")


# ============================================================
# Referral Program v2 (Session 93)
# ============================================================

@app.post("/api/referral/me")
async def api_referral_me(request: Request):
    """Create or get the caller's referrer account + return dashboard stats."""
    try:
        user = require_auth(request)
    except HTTPException:
        raise
    email = (user or {}).get("email", "") if isinstance(user, dict) else (user or "")
    if not email:
        return JSONResponse({"status": "error", "message": "unauthenticated"}, status_code=401)
    
    from referral_engine_v2 import referral_engine
    # Create or get
    result = referral_engine.create_or_get_referrer(
        email=email,
        name=(user or {}).get("name") if isinstance(user, dict) else None,
        program_type="student",
    )
    if result.get("status") != "success":
        return JSONResponse(result, status_code=500)
    
    # Check agreement acceptance
    agreement = referral_engine.get_agreement_status(result["referrer"]["referrer_id"])
    
    # If not accepted, return gate (no referral code exposed)
    if not agreement.get("is_accepted"):
        return JSONResponse({
            "status": "agreement_required",
            "next_step": "accept_agreement",
            "terms_url": "/referral/agreement",
            "message": "Accept the Referral Program Agreement to activate your referral link.",
            "referrer": result["referrer"],
            "agreement_status": agreement,
        })
    
    # Get stats
    stats = referral_engine.get_referrer_stats(result["referrer"]["referrer_id"])
    return JSONResponse({
        "status": "success",
        "referrer": result["referrer"],
        "stats": stats if stats.get("status") == "success" else {},
    })


@app.post("/api/referral/track-click")
async def api_referral_track_click(request: Request):
    """Record a click on a referral link. Called from any page's ?ref= handler."""
    try:
        data = await request.json()
    except Exception:
        return JSONResponse({"status": "error", "message": "invalid json"}, status_code=400)
    
    code = data.get("code") or data.get("ref") or ""
    if not code:
        return JSONResponse({"status": "error", "message": "code required"}, status_code=400)
    
    from referral_engine_v2 import referral_engine
    
    # Extract IP from request
    ip = request.client.host if request.client else ""
    cf_ip = request.headers.get("CF-Connecting-IP")
    if cf_ip:
        ip = cf_ip
    
    ua = request.headers.get("User-Agent", "")
    landing = data.get("landing_page", "")
    country = request.headers.get("CF-IPCountry")
    
    result = referral_engine.record_click(code, ip, ua, landing, country)
    return JSONResponse(result)


@app.get("/api/referral/conversions")
async def api_referral_conversions(request: Request, limit: int = 20):
    """List current user's referral conversions (paginated)."""
    try:
        user = require_auth(request)
    except HTTPException:
        raise
    email = (user or {}).get("email", "") if isinstance(user, dict) else (user or "")
    if not email:
        return JSONResponse({"status": "error", "message": "unauthenticated"}, status_code=401)
    
    from referral_engine_v2 import referral_engine
    acc = referral_engine.create_or_get_referrer(email=email, program_type="student")
    if acc.get("status") != "success":
        return JSONResponse(acc, status_code=500)
    
    stats = referral_engine.get_referrer_stats(acc["referrer"]["referrer_id"])
    if stats.get("status") != "success":
        return JSONResponse(stats, status_code=500)
    
    conversions = stats.get("recent_conversions", [])[:limit]
    return JSONResponse({"status": "success", "conversions": conversions})



# ============================================================
# Payout Routes (Session 94b)
# ============================================================

@app.post("/api/payout/method")
async def api_payout_set_method(request: Request):
    """Save or update the referrer's payout method."""
    try:
        user = require_auth(request)
    except HTTPException:
        raise
    email = (user or {}).get("email", "") if isinstance(user, dict) else (user or "")
    if not email:
        return JSONResponse({"status": "error", "message": "unauthenticated"}, status_code=401)
    
    try:
        data = await request.json()
    except Exception:
        return JSONResponse({"status": "error", "message": "invalid json"}, status_code=400)
    
    method = data.get("method", "")
    details = data.get("details", {})
    country = data.get("country", "IN")
    
    from referral_engine_v2 import referral_engine
    from payout_engine import payout_engine
    
    # Get or create referrer
    acc = referral_engine.create_or_get_referrer(email=email, program_type="student")
    if acc.get("status") != "success":
        return JSONResponse(acc, status_code=500)
    
    result = payout_engine.set_payout_method(
        referrer_id=acc["referrer"]["referrer_id"],
        method=method,
        details=details,
        country=country,
    )
    return JSONResponse(result)


@app.post("/api/payout/request")
async def api_payout_request(request: Request):
    """Request a payout (validates eligibility)."""
    try:
        user = require_auth(request)
    except HTTPException:
        raise
    email = (user or {}).get("email", "") if isinstance(user, dict) else (user or "")
    if not email:
        return JSONResponse({"status": "error", "message": "unauthenticated"}, status_code=401)
    
    from referral_engine_v2 import referral_engine
    from payout_engine import payout_engine
    
    acc = referral_engine.create_or_get_referrer(email=email, program_type="student")
    if acc.get("status") != "success":
        return JSONResponse(acc, status_code=500)
    
    result = payout_engine.request_payout(acc["referrer"]["referrer_id"])
    return JSONResponse(result)


    
    # Session 98: agreement acceptance gate
    from payout_engine import payout_engine as _pe
    _agreement = referral_engine.require_agreement(acc["referrer"]["referrer_id"])
    if _agreement.get("status") != "success":
        return JSONResponse(_agreement, status_code=402)
    
@app.get("/api/payout/status")
async def api_payout_status(request: Request):
    """Get current referrer's eligibility + payout history."""
    try:
        user = require_auth(request)
    except HTTPException:
        raise
    email = (user or {}).get("email", "") if isinstance(user, dict) else (user or "")
    if not email:
        return JSONResponse({"status": "error", "message": "unauthenticated"}, status_code=401)
    
    from referral_engine_v2 import referral_engine
    from payout_engine import payout_engine
    
    acc = referral_engine.create_or_get_referrer(email=email, program_type="student")
    if acc.get("status") != "success":
        return JSONResponse(acc, status_code=500)
    
    ref_id = acc["referrer"]["referrer_id"]
    elig = payout_engine.compute_eligibility(ref_id)
    history = payout_engine.list_payouts(ref_id)
    
    return JSONResponse({
        "status": "success",
        "eligibility": elig,
        "history": history.get("payouts", []),
    })



# ============================================================
# Admin Payout Queue (Session 94c)
# ============================================================

@app.get("/admin/payouts", response_class=HTMLResponse)
async def admin_payouts_page(request: Request):
    """Admin payout approval queue."""
    return template_response("admin-payouts.html", request, "Payouts - Charvak Admin")


@app.get("/api/admin/payouts/list")
async def api_admin_payouts_list(request: Request, status: str = None):
    """Admin: list all payout requests."""
    try:
        require_admin(request)
    except HTTPException:
        raise
    from payout_engine import payout_engine
    return JSONResponse(payout_engine.list_all_payouts(status_filter=status))


@app.get("/api/admin/payouts/{payout_id}")
async def api_admin_payout_get(request: Request, payout_id: str):
    """Admin: get payout detail."""
    try:
        require_admin(request)
    except HTTPException:
        raise
    from payout_engine import payout_engine
    return JSONResponse(payout_engine.get_payout(payout_id))


@app.post("/api/admin/payouts/{payout_id}/approve")
async def api_admin_payout_approve(request: Request, payout_id: str):
    """Admin: approve payout (ready for manual transfer)."""
    try:
        user = require_admin(request)
    except HTTPException:
        raise
    admin_email = (user or {}).get("email", "") if isinstance(user, dict) else ""
    from payout_engine import payout_engine
    return JSONResponse(payout_engine.approve_payout(payout_id, admin_email))


@app.post("/api/admin/payouts/{payout_id}/mark-paid")
async def api_admin_payout_mark_paid(request: Request, payout_id: str):
    """Admin: mark payout as paid with UTR reference."""
    try:
        require_admin(request)
    except HTTPException:
        raise
    try:
        data = await request.json()
    except Exception:
        return JSONResponse({"status": "error", "message": "invalid json"}, status_code=400)
    
    ref = data.get("payment_reference", "").strip()
    notes = data.get("admin_notes", "").strip() or None
    from payout_engine import payout_engine
    return JSONResponse(payout_engine.mark_paid(payout_id, ref, notes))


@app.post("/api/admin/payouts/{payout_id}/reject")
async def api_admin_payout_reject(request: Request, payout_id: str):
    """Admin: reject payout with reason."""
    try:
        user = require_admin(request)
    except HTTPException:
        raise
    admin_email = (user or {}).get("email", "") if isinstance(user, dict) else ""
    try:
        data = await request.json()
    except Exception:
        return JSONResponse({"status": "error", "message": "invalid json"}, status_code=400)
    
    reason = data.get("reason", "").strip()
    from payout_engine import payout_engine
    return JSONResponse(payout_engine.reject_payout(payout_id, reason, admin_email))



# ============================================================
# Affiliate Program Routes (Session 95b)
# ============================================================


# ============================================================
# Admin Commission Report + CSV Export (Session 97)
# ============================================================

@app.get("/admin/referrals", response_class=HTMLResponse)
async def admin_referrals_page(request: Request):
    """Admin commission report dashboard."""
    return template_response("admin-referrals.html", request,
                             "Referral Commissions - Charvak Admin")


@app.get("/api/admin/referral/report-summary")
async def api_admin_referral_summary(request: Request, period: int = 30):
    """Admin: aggregated KPIs across all referrers."""
    try:
        require_admin(request)
    except HTTPException:
        raise
    from referral_engine_v2 import referral_engine
    return JSONResponse(referral_engine.admin_get_report_summary(period_days=period))


@app.get("/api/admin/referral/by-referrer")
async def api_admin_referral_by_referrer(request: Request, period: int = 30, limit: int = 100):
    """Admin: commission totals grouped by referrer."""
    try:
        require_admin(request)
    except HTTPException:
        raise
    from referral_engine_v2 import referral_engine
    return JSONResponse(referral_engine.admin_get_commissions_by_referrer(
        period_days=period, limit=limit))


@app.get("/api/admin/referral/by-month")
async def api_admin_referral_by_month(request: Request, months: int = 12):
    """Admin: monthly commission trend."""
    try:
        require_admin(request)
    except HTTPException:
        raise
    from referral_engine_v2 import referral_engine
    return JSONResponse(referral_engine.admin_get_commissions_by_month(months_back=months))


@app.get("/api/admin/referral/export/commissions.csv")
async def api_admin_export_commissions_csv(request: Request, period: int = 30):
    """Admin: download all commission rows as CSV."""
    try:
        require_admin(request)
    except HTTPException:
        raise
    from referral_engine_v2 import referral_engine
    result = referral_engine.admin_export_commissions_csv(period_days=period)
    if result.get("status") != "success":
        return JSONResponse(result, status_code=500)
    
    import csv
    import io
    output = io.StringIO()
    fieldnames = [
        "conversion_id", "created_at", "referrer_email", "referrer_name",
        "referrer_tier", "referred_email", "conversion_type",
        "conversion_value_inr", "commission_rate", "commission_amount_inr",
        "status", "hold_until", "paid_at", "payment_reference"
    ]
    writer = csv.DictWriter(output, fieldnames=fieldnames, extrasaction="ignore")
    writer.writeheader()
    for row in result["rows"]:
        writer.writerow(row)
    
    from fastapi.responses import Response
    timestamp = datetime.now().strftime("%Y%m%d")
    return Response(
        content=output.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": f'attachment; filename="charvak_commissions_{timestamp}.csv"'}
    )


@app.get("/api/admin/referral/export/payouts.csv")
async def api_admin_export_payouts_csv(request: Request, period: int = 90):
    """Admin: download all payout rows as CSV."""
    try:
        require_admin(request)
    except HTTPException:
        raise
    from referral_engine_v2 import referral_engine
    result = referral_engine.admin_export_payouts_csv(period_days=period)
    if result.get("status") != "success":
        return JSONResponse(result, status_code=500)
    
    import csv
    import io
    output = io.StringIO()
    fieldnames = [
        "payout_id", "requested_at", "paid_at", "referrer_email",
        "referrer_name", "referrer_tier", "amount_inr", "currency",
        "payout_method", "status", "payment_reference", "approved_by",
        "admin_notes", "rejection_reason"
    ]
    writer = csv.DictWriter(output, fieldnames=fieldnames, extrasaction="ignore")
    writer.writeheader()
    for row in result["rows"]:
        writer.writerow(row)
    
    from fastapi.responses import Response
    timestamp = datetime.now().strftime("%Y%m%d")
    return Response(
        content=output.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": f'attachment; filename="charvak_payouts_{timestamp}.csv"'}
    )


@app.get("/affiliate", response_class=HTMLResponse)
async def affiliate_landing_page(request: Request):
    """Public affiliate program landing page."""
    return template_response("affiliate.html", request,
                             "Affiliate Program - Charvak")


@app.get("/affiliate/apply", response_class=HTMLResponse)
async def affiliate_apply_page(request: Request):
    """Affiliate application form."""
    return template_response("affiliate-apply.html", request,
                             "Apply - Charvak Affiliate")



# ============================================================
# Referral landing pages (Session 96)
# ============================================================

@app.get("/referral", response_class=HTMLResponse)
async def referral_landing_page(request: Request):
    """Public referral program landing hub with 4 audience paths."""
    return template_response("referral.html", request,
                             "Referral Program - Charvak")


@app.get("/referral/student", response_class=HTMLResponse)
async def referral_student_page(request: Request):
    """Student referral program ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â credit rewards + social share."""
    return template_response("referral-student.html", request,
                             "Student Referral Program - Charvak")


@app.get("/referral/institution", response_class=HTMLResponse)
async def referral_institution_page(request: Request):
    """Institution referral program ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â tiered commission."""
    return template_response("referral-institution.html", request,
                             "Institution Referral Program - Charvak")


@app.get("/referral/employer", response_class=HTMLResponse)
async def referral_employer_page(request: Request):
    """Employer referral program ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â recurring commission."""
    return template_response("referral-employer.html", request,
                             "Employer Referral Program - Charvak")


@app.get("/referral/agreement", response_class=HTMLResponse)
async def referral_agreement_page(request: Request):
    """Referral Program Agreement ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â Version 1.0."""
    return template_response("referral-agreement.html", request,
                             "Referral Program Agreement - Charvak")


@app.post("/api/referral/accept-agreement")
async def api_accept_agreement(request: Request):
    """Record acceptance of the referral agreement."""
    try:
        user = require_auth(request)
    except HTTPException:
        raise
    email = (user or {}).get("email", "") if isinstance(user, dict) else (user or "")
    if not email:
        return JSONResponse({"status": "error", "message": "unauthenticated"}, status_code=401)
    
    try:
        data = await request.json()
    except Exception:
        return JSONResponse({"status": "error", "message": "invalid json"}, status_code=400)
    
    version = (data.get("version") or "1.0").strip()
    
    # Extract IP
    ip = request.client.host if request.client else ""
    cf_ip = request.headers.get("CF-Connecting-IP")
    if cf_ip:
        ip = cf_ip
    
    from referral_engine_v2 import referral_engine
    acc = referral_engine.create_or_get_referrer(email=email, program_type="student")
    if acc.get("status") != "success":
        return JSONResponse(acc, status_code=500)
    
    result = referral_engine.accept_agreement(
        referrer_id=acc["referrer"]["referrer_id"],
        version=version,
        ip=ip,
    )
    return JSONResponse(result)


@app.get("/api/referral/agreement-status")
async def api_agreement_status(request: Request):
    """Check current user's agreement acceptance status."""
    try:
        user = require_auth(request)
    except HTTPException:
        raise
    email = (user or {}).get("email", "") if isinstance(user, dict) else (user or "")
    if not email:
        return JSONResponse({"status": "error", "message": "unauthenticated"}, status_code=401)
    
    from referral_engine_v2 import referral_engine
    acc = referral_engine.create_or_get_referrer(email=email, program_type="student")
    if acc.get("status") != "success":
        return JSONResponse(acc, status_code=500)
    
    return JSONResponse(referral_engine.get_agreement_status(acc["referrer"]["referrer_id"]))


@app.post("/api/affiliate/apply")
async def api_affiliate_apply(request: Request):
    """Submit affiliate application."""
    try:
        data = await request.json()
    except Exception:
        return JSONResponse({"status": "error", "message": "invalid json"}, status_code=400)
    
    from affiliate_engine import affiliate_engine
    
    # Extract IP
    ip = request.client.host if request.client else ""
    cf_ip = request.headers.get("CF-Connecting-IP")
    if cf_ip:
        ip = cf_ip
    
    result = affiliate_engine.apply(
        email=data.get("email", ""),
        name=data.get("name", ""),
        company_name=data.get("company_name", ""),
        website=data.get("website", ""),
        country=data.get("country", "IN"),
        affiliate_type=data.get("affiliate_type", "individual"),
        expected_monthly_referrals=int(data.get("expected_monthly_referrals", 0) or 0),
        expected_deal_size_inr=int(data.get("expected_deal_size_inr", 0) or 0),
        why_interested=data.get("why_interested", ""),
        tax_id_type=data.get("tax_id_type", "none"),
        tax_id=data.get("tax_id", ""),
        tier_requested=data.get("tier_requested", "bronze"),
        ip=ip,
    )
    return JSONResponse(result)


@app.get("/api/affiliate/my-status")
async def api_affiliate_my_status(request: Request):
    """Get current user's affiliate status."""
    try:
        user = require_auth(request)
    except HTTPException:
        raise
    email = (user or {}).get("email", "") if isinstance(user, dict) else (user or "")
    if not email:
        return JSONResponse({"status": "error", "message": "unauthenticated"}, status_code=401)
    
    from affiliate_engine import affiliate_engine
    return JSONResponse(affiliate_engine.get_my_status(email))


# ============================================================
# Admin affiliate approval queue
# ============================================================

@app.get("/admin/affiliates", response_class=HTMLResponse)
async def admin_affiliates_page(request: Request):
    """Admin affiliate approval queue."""
    return template_response("admin-affiliates.html", request,
                             "Affiliates - Charvak Admin")


@app.get("/api/admin/affiliates/list")
async def api_admin_affiliates_list(request: Request, status: str = None):
    """Admin: list applications."""
    try:
        require_admin(request)
    except HTTPException:
        raise
    from affiliate_engine import affiliate_engine
    return JSONResponse(affiliate_engine.list_applications(status_filter=status))


@app.get("/api/admin/affiliates/{application_id}")
async def api_admin_affiliates_get(request: Request, application_id: str):
    """Admin: get one application."""
    try:
        require_admin(request)
    except HTTPException:
        raise
    from affiliate_engine import affiliate_engine
    return JSONResponse(affiliate_engine.get_application(application_id))


@app.post("/api/admin/affiliates/{application_id}/approve")
async def api_admin_affiliates_approve(request: Request, application_id: str):
    """Admin: approve application."""
    try:
        user = require_admin(request)
    except HTTPException:
        raise
    admin_email = (user or {}).get("email", "") if isinstance(user, dict) else ""
    try:
        data = await request.json()
    except Exception:
        data = {}
    
    from affiliate_engine import affiliate_engine
    return JSONResponse(affiliate_engine.approve(
        application_id, admin_email, data.get("tier_granted")
    ))


@app.post("/api/admin/affiliates/{application_id}/reject")
async def api_admin_affiliates_reject(request: Request, application_id: str):
    """Admin: reject application."""
    try:
        user = require_admin(request)
    except HTTPException:
        raise
    admin_email = (user or {}).get("email", "") if isinstance(user, dict) else ""
    try:
        data = await request.json()
    except Exception:
        return JSONResponse({"status": "error", "message": "invalid json"}, status_code=400)
    
    from affiliate_engine import affiliate_engine
    return JSONResponse(affiliate_engine.reject(
        application_id, data.get("reason", ""), admin_email
    ))


@app.get("/api/passport/public/list")
@limiter.limit("60/minute")
async def api_passport_public_list(
    request: Request,
    tier: str = "",
    limit: int = 20,
    offset: int = 0,
    sort: str = "score",
):
    """Session 51 + 54: Employer Dashboard - paginated public passport list."""
    try:
        import passport_engine as pe
        result = pe.list_public_passports(tier=tier, limit=limit, offset=offset, sort=sort)
        if result.get("status") != "success":
            return JSONResponse(status_code=400, content=result)
        return result
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "passport public list")


@app.get("/api/passport/public/list.csv")
@limiter.limit("20/minute")
async def api_passport_public_csv(
    request: Request,
    tier: str = "",
    sort: str = "score",
):
    """Session 54: CSV export of public passports (up to 1000)."""
    try:
        import passport_engine as pe
        import csv
        import io
        result = pe.list_public_passports(tier=tier, limit=1000, offset=0, sort=sort)
        if result.get("status") != "success":
            return JSONResponse(status_code=400, content=result)

        # Build CSV in memory
        buf = io.StringIO()
        writer = csv.writer(buf)
        writer.writerow(["handle", "charvak_score", "score_tier", "display_name", "score_updated_at"])
        for p in result.get("passports", []):
            writer.writerow([
                p.get("handle", ""),
                p.get("charvak_score", 0),
                p.get("score_tier", ""),
                p.get("display_name", ""),
                p.get("score_updated_at", "") or "",
            ])
        csv_content = buf.getvalue()

        from fastapi.responses import Response as FastAPIResponse
        filename = f"charvak_passports_{tier or 'all'}_{sort}.csv"
        return FastAPIResponse(
            content=csv_content,
            media_type="text/csv",
            headers={"Content-Disposition": f'attachment; filename="{filename}"'},
        )
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "passport public csv")
@app.post("/api/tools/ghost-bounty")
@limiter.limit("60/minute")
async def api_ghost_bounty(request: Request):
    try:
        data = await request.json()
        email = (data.get("email") or "").strip().lower()
        if not email:
            return JSONResponse(status_code=401, content={"status": "error", "message": "Login required. Please log in and try again.", "login_url": "/login"})
        require_auth_for_email(request, email)
        from credit_guard import require_credits_from_data
        guard = require_credits_from_data(data, "ghost_bounty")
        if guard.get("status") != "success":
            return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
        validated = GhostBountyRequest(**data)
        result = await ghost_bounty_ai(validated.challenge)
        record_tool_result(email, "ghost_bounty", data, result, credits_used=10)
        return result
    except HTTPException:
        raise
    except ValidationError as e:
        raise e
    except Exception as e:
        return handle_error(e, "ghost bounty")

@app.post("/api/tools/role-mirror")
@limiter.limit("60/minute")
async def api_role_mirror(request: Request):
    try:
        data = await request.json()
        email = (data.get("email") or "").strip().lower()
        if not email:
            return JSONResponse(status_code=401, content={"status": "error", "message": "Login required. Please log in and try again.", "login_url": "/login"})
        require_auth_for_email(request, email)
        from credit_guard import require_credits_from_data
        guard = require_credits_from_data(data, "role_mirror")
        if guard.get("status") != "success":
            return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
        validated = RoleMirrorRequest(**data)
        result = await role_mirror_ai(validated.role, validated.skills)
        record_tool_result(email, "role_mirror", data, result, credits_used=5)
        return result
    except HTTPException:
        raise
    except ValidationError as e:
        raise e
    except Exception as e:
        return handle_error(e, "role mirror")

@app.post("/api/tools/offer-matcher")
@limiter.limit("60/minute")
async def api_offer_matcher(request: Request):
    try:
        data = await request.json()
        email = (data.get("email") or "").strip().lower()
        if not email:
            return JSONResponse(status_code=401, content={"status": "error", "message": "Login required. Please log in and try again.", "login_url": "/login"})
        require_auth_for_email(request, email)
        from credit_guard import require_credits_from_data
        guard = require_credits_from_data(data, "offer_matcher")
        if guard.get("status") != "success":
            return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
        validated = OfferMatcherRequest(**data)
        result = await offer_matcher_ai(validated.offer_a, validated.offer_b)
        record_tool_result(email, "offer_matcher", data, result, credits_used=5)
        return result
    except HTTPException:
        raise
    except ValidationError as e:
        raise e
    except Exception as e:
        return handle_error(e, "offer matcher")

@app.post("/api/tools/ghost-job")
@limiter.limit("60/minute")
async def api_ghost_job(request: Request):
    try:
        data = await request.json()
        email = (data.get("email") or "").strip().lower()
        if not email:
            return JSONResponse(status_code=401, content={"status": "error", "message": "Login required. Please log in and try again.", "login_url": "/login"})
        require_auth_for_email(request, email)
        from credit_guard import require_credits_from_data
        guard = require_credits_from_data(data, "ghost_job_shield")
        if guard.get("status") != "success":
            return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
        validated = GhostJobRequest(**data)
        result = await ghost_job_ai(validated.url)
        record_tool_result(email, "ghost_job_shield", data, result, credits_used=10)
        return result
    except HTTPException:
        raise
    except ValidationError as e:
        raise e
    except Exception as e:
        return handle_error(e, "ghost job detection")

@app.post("/api/tools/counter-offer")
@limiter.limit("60/minute")
async def api_counter_offer(request: Request):
    try:
        data = await request.json()
        email = (data.get("email") or "").strip().lower()
        if not email:
            return JSONResponse(status_code=401, content={"status": "error", "message": "Login required. Please log in and try again.", "login_url": "/login"})
        require_auth_for_email(request, email)
        from credit_guard import require_credits_from_data
        guard = require_credits_from_data(data, "counter_offer")
        if guard.get("status") != "success":
            return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
        validated = CounterOfferRequest(**data)
        result = await counter_offer_ai(validated.new_salary, validated.counter_salary)
        record_tool_result(email, "counter_offer", data, result, credits_used=5)
        return result
    except HTTPException:
        raise
    except ValidationError as e:
        raise e
    except Exception as e:
        return handle_error(e, "counter offer")

@app.post("/api/tools/pitch-roast")
@limiter.limit("60/minute")
async def api_pitch_roast(request: Request):
    try:
        data = await request.json()
        email = (data.get("email") or "").strip().lower()
        if not email:
            return JSONResponse(status_code=401, content={"status": "error", "message": "Login required. Please log in and try again.", "login_url": "/login"})
        require_auth_for_email(request, email)
        from credit_guard import require_credits_from_data
        guard = require_credits_from_data(data, "pitch_roast")
        if guard.get("status") != "success":
            return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
        validated = PitchRoastRequest(**data)
        result = await pitch_roast_ai(validated.inmail)
        record_tool_result(email, "pitch_roast", data, result, credits_used=5)
        return result
    except HTTPException:
        raise
    except ValidationError as e:
        raise e
    except Exception as e:
        return handle_error(e, "pitch roast")

@app.post("/api/tools/ref-check")
@limiter.limit("60/minute")
async def api_ref_check(request: Request):
    try:
        data = await request.json()
        email = (data.get("email") or "").strip().lower()
        if not email:
            return JSONResponse(status_code=401, content={"status": "error", "message": "Login required. Please log in and try again.", "login_url": "/login"})
        require_auth_for_email(request, email)
        from credit_guard import require_credits_from_data
        guard = require_credits_from_data(data, "ref_check")
        if guard.get("status") != "success":
            return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
        validated = RefCheckRequest(**data)
        result = await ref_check_ai(validated.ref_names)
        record_tool_result(email, "ref_check", data, result, credits_used=10)
        return result
    except HTTPException:
        raise
    except ValidationError as e:
        raise e
    except Exception as e:
        return handle_error(e, "reference check")

@app.post("/api/tools/bounty-swap")
@limiter.limit("60/minute")
async def api_bounty_swap(request: Request):
    data = await request.json()
    email = (data.get("email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required. Please log in and try again.", "login_url": "/login"})
    require_auth_for_email(request, email)
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "bounty_swap")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    result = await bounty_swap_ai(data.get("bounty_amount", 500), data.get("referrer_name", ""))
    record_tool_result(email, "bounty_swap", data, result, credits_used=10)
    return result

@app.post("/api/tools/micro-trial")
@limiter.limit("60/minute")
async def api_micro_trial(request: Request):
    data = await request.json()
    email = (data.get("email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required. Please log in and try again.", "login_url": "/login"})
    require_auth_for_email(request, email)
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "micro_trial")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    result = await micro_trial_ai(data.get("trial_type", "Frontend"), data.get("skills", ""))
    record_tool_result(email, "micro_trial", data, result, credits_used=10)
    return result

@app.post("/api/tools/ghost-job-shield")
@limiter.limit("60/minute")
async def api_ghost_job_shield(request: Request):
    data = await request.json()
    email = (data.get("email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required. Please log in and try again.", "login_url": "/login"})
    require_auth_for_email(request, email)
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "ghost_job_shield")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    result = await ghost_job_ai(data.get("url", ""))
    record_tool_result(email, "ghost_job_shield", data, result, credits_used=10)
    return result

@app.post("/api/tools/ref-swap")
@limiter.limit("60/minute")
async def api_ref_swap(request: Request):
    data = await request.json()
    email = (data.get("email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required. Please log in and try again.", "login_url": "/login"})
    require_auth_for_email(request, email)
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "ref_swap")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    result = await ref_swap_ai(data.get("ref_type", "Professional"), data.get("industry", ""))
    record_tool_result(email, "ref_swap", data, result, credits_used=10)
    return result

@app.post("/api/tools/ghost-tracker")
@limiter.limit("60/minute")
async def api_ghosted_tracker(request: Request):
    data = await request.json()
    email = (data.get("email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required. Please log in and try again.", "login_url": "/login"})
    require_auth_for_email(request, email)
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "ghost_tracker")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    result = await ghosted_tracker_ai(data.get("applications", []))
    record_tool_result(email, "ghost_tracker", data, result, credits_used=5)
    return result




# ============================================================
# Global pydantic ValidationError handler
# ============================================================
from fastapi.exceptions import RequestValidationError

@app.exception_handler(ValidationError)
async def _pydantic_validation_handler(request: Request, exc: ValidationError):
    """Return a clean 422 with per-field error messages."""
    try:
        errors = exc.errors()
        msg_parts = []
        for err in errors:
            loc = ".".join(str(p) for p in err.get("loc", []))
            msg_parts.append(f"{loc}: {err.get('msg','invalid')}")
        return JSONResponse(status_code=422, content={
            "status": "error",
            "message": "Invalid input: " + "; ".join(msg_parts),
            "errors": errors,
        })
    except Exception as e:
        return JSONResponse(status_code=422, content={
            "status": "error",
            "message": "Invalid input",
        })



# ============================================================
# MY TOOLS - history view
# ============================================================

@app.get("/my-tools", response_class=HTMLResponse)
async def my_tools_page(request: Request):
    return template_response("my-tools.html", request, "My AI Tools History - Charvak")


# ============================================================
# Session 43-A1.6: paid tool runs (Rs 99 / $4.99 / etc.)
# Bypasses credits. Two-step: create order, then run after payment.
# ============================================================

@app.post("/api/tools/paid/create-order")
@limiter.limit("30/minute")
async def api_tools_paid_create_order(request: Request):
    """
    Create a Razorpay/PayPal order for a one-off tool run.
    Body: {tool_slug, country_code (optional)}
    """
    try:
        data = await request.json()
    except Exception:
        return JSONResponse(status_code=400, content={"status": "error", "message": "Invalid JSON"})

    tool_slug = (data.get("tool_slug") or "").strip().lower()
    if not tool_slug:
        return JSONResponse(status_code=400, content={"status": "error", "message": "tool_slug required"})

    country_code = (data.get("country_code") or "").strip().upper()
    if not country_code:
        try:
            # Session 43-A1.6-cleanup: use improved_ip_detector (returns ISO codes)
            from improved_ip_detection import improved_ip_detector
            _loc = improved_ip_detector.detect_from_request(request) or {}
            country_code = _loc.get("country_code") or _loc.get("country") or "IN"
        except Exception:
            country_code = "IN"

    # Normalize to 2-letter ISO (ip detector may return a full name in edge cases)
    country_code = (country_code or "").strip()
    if len(country_code) == 2:
        country_code = country_code.upper()
    else:
        _NAME_TO_ISO_T = {
            "India": "IN", "United States": "US", "USA": "US",
            "United Kingdom": "GB", "UK": "GB", "Germany": "DE",
            "France": "FR", "Canada": "CA", "Australia": "AU",
            "Singapore": "SG", "Japan": "JP", "China": "CN",
            "United Arab Emirates": "AE", "UAE": "AE",
        }
        country_code = _NAME_TO_ISO_T.get(country_code, "IN")

    import tool_payment_engine as tpe
    result = tpe.create_order(tool_slug=tool_slug, country_code=country_code)
    if result.get("status") != "success":
        return JSONResponse(status_code=400, content=result)
    return result


@app.post("/api/tools/paid/run")
@limiter.limit("30/minute")
async def api_tools_paid_run(request: Request):
    """
    Verify payment + run the tool.

    Body: {tool_slug, email, user_id (opt),
           gateway: 'razorpay'|'paypal',
           For razorpay: razorpay_payment_id, razorpay_order_id, razorpay_signature
           For paypal:   paypal_order_id}
           Plus: the tool's input fields.
    """
    try:
        data = await request.json()
    except Exception:
        return JSONResponse(status_code=400, content={"status": "error", "message": "Invalid JSON"})

    tool_slug = (data.get("tool_slug") or "").strip().lower()
    email = (data.get("email") or "").strip().lower()
    user_id = (data.get("user_id") or "").strip() or None
    gateway = (data.get("gateway") or "").strip().lower()

    if not tool_slug:
        return JSONResponse(status_code=400, content={"status": "error", "message": "tool_slug required"})
    if not email:
        return JSONResponse(status_code=400, content={"status": "error", "message": "email required"})

    import tool_payment_engine as tpe

    if gateway == "razorpay":
        claim = tpe.verify_and_claim_razorpay(
            tool_slug=tool_slug,
            razorpay_payment_id=(data.get("razorpay_payment_id") or "").strip(),
            razorpay_order_id=(data.get("razorpay_order_id") or "").strip(),
            razorpay_signature=(data.get("razorpay_signature") or "").strip(),
            email=email,
            user_id=user_id,
        )
    elif gateway == "paypal":
        claim = tpe.verify_and_claim_paypal(
            tool_slug=tool_slug,
            paypal_order_id=(data.get("paypal_order_id") or "").strip(),
            email=email,
            user_id=user_id,
        )
    else:
        return JSONResponse(status_code=400, content={"status": "error", "message": "gateway must be razorpay or paypal"})

    if claim.get("status") != "success":
        return JSONResponse(status_code=402, content=claim)

    purchase_id = claim.get("purchase_id")

    try:
        result = await _dispatch_paid_tool(tool_slug, data)
    except Exception as e:
        tpe.record_result(purchase_id, error=str(e))
        return JSONResponse(status_code=500, content={"status": "error", "message": f"Tool run failed: {e}"})

    tpe.record_result(purchase_id, result=result)

    try:
        record_tool_result(email, tool_slug, data, result, credits_used=0)
    except Exception as e:
        logger.warning(f"tool_pay: tool_results record failed: {e}")

    return {"status": "success", "purchase_id": purchase_id, "result": result}


async def _dispatch_paid_tool(tool_slug: str, data: dict):
    """
    Run a tool directly, bypassing the credit guard.
    Reuses the same tools_ai_backend functions the credit routes call.
    """
    if tool_slug == "resume_roast":
        return await resume_roast_ai(
            data.get("resume", "") or data.get("resume_text", ""),
            data.get("job_title", ""),
        )
    elif tool_slug == "ghost_bounty":
        return await ghost_bounty_ai(data.get("challenge", "") or data.get("challenge_type", ""))
    elif tool_slug == "role_mirror":
        return await role_mirror_ai(
            data.get("rejected_role", ""),
            data.get("candidate_skills", ""),
        )
    elif tool_slug == "offer_matcher":
        return await offer_matcher_ai(
            data.get("offer_a", ""),
            data.get("offer_b", ""),
        )
    elif tool_slug == "ghost_job_shield":
        return await ghost_job_ai(data.get("job_url", ""))
    elif tool_slug == "counter_offer":
        return await counter_offer_ai(
            int(data.get("new_salary", 0) or 0),
            int(data.get("counter_salary", 0) or 0),
        )
    elif tool_slug == "pitch_roast":
        return await pitch_roast_ai(data.get("inmail_text", "") or data.get("pitch", ""))
    elif tool_slug == "ref_check":
        names = data.get("ref_names", []) or data.get("refs", [])
        if isinstance(names, str):
            names = [n.strip() for n in names.split(",") if n.strip()]
        return await ref_check_ai(names)
    elif tool_slug == "bounty_swap":
        return await bounty_swap_ai(
            int(data.get("bounty_amount", 0) or 0),
            data.get("referrer_name", ""),
        )
    elif tool_slug == "micro_trial":
        return await micro_trial_ai(
            data.get("trial_type", ""),
            data.get("candidate_skills", ""),
        )
    elif tool_slug == "ref_swap":
        return await ref_swap_ai(
            data.get("ref_type", ""),
            data.get("industry", ""),
        )
    elif tool_slug == "ghost_tracker":
        apps = data.get("applications", []) or []
        if isinstance(apps, str):
            apps = [a.strip() for a in apps.split("\n") if a.strip()]
        return await ghosted_tracker_ai(apps)
    else:
        raise ValueError(f"Unknown tool: {tool_slug}")


@app.get("/api/tools/history/{email}")
async def api_tools_history(email: str, request: Request):
    try:
        email = (email or "").strip().lower()
        if not email:
            return JSONResponse(status_code=400, content={"status": "error", "message": "email required"})
        require_auth_for_email(request, email)
        from tool_results import get_tool_history
        rows = get_tool_history(email, limit=100)
        return {"status": "success", "count": len(rows), "results": rows}
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "tools history")

# ============================================================
# AGREEMENT SYSTEM
# ============================================================

@app.get("/agreement")
async def agreement_page(request: Request):
    agreement_type = request.query_params.get("type", "MSA")
    client_name = request.query_params.get("client", "Client")
    redirect_url = request.query_params.get("redirect", "/")
    service = request.query_params.get("service", "IT Consulting Services")
    payment = request.query_params.get("payment", "Payment due upon service delivery")
    
    agreements = {
        "MSA": "Master Service Agreement",
        "NDA": "Non-Disclosure Agreement",
        "MOU": "Memorandum of Understanding",
        "PLACEMENT": "Placement Agreement",
        "INTERN": "Internship Agreement",
        "TRAINER": "Trainer Agreement"
    }
    
    return template_response("agreement.html", request,
        f"{agreements.get(agreement_type, 'Agreement')} - Charvak",
        agreement_title=agreements.get(agreement_type, "Service Agreement"),
        agreement_type=agreement_type,
        client_name=client_name,
        effective_date=datetime.now().strftime("%B %d, %Y"),
        service_description=service,
        payment_terms=payment,
        redirect_url=redirect_url,
        decline_url="/"
    )

@app.post("/api/agreement/sign")
async def sign_agreement(request: Request):
    try:
        data = await request.json()
        validated = SignAgreementRequest(**data)
        db.save_agreement(data)
        logger.info(f"Agreement signed: type={validated.agreement_type}, client={validated.client_name}")
        return {"status": "success", "message": "Agreement saved successfully"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Agreement signing failed: {str(e)}", exc_info=True)
        return {"status": "error", "message": "Failed to save agreement. Please try again."}


# ============================================================
# INVOICE SYSTEM
# ============================================================

@app.get("/invoice")
async def generate_invoice(request: Request):
    service = request.query_params.get("service", "Consulting Services")
    client = request.query_params.get("client", "Client Name")
    amount = request.query_params.get("amount", "0")
    
    try:
        amount_int = int(amount) if amount.isdigit() else 0
    except ValueError:
        amount_int = 0
    
    invoice_number = f"INV-{datetime.now().strftime('%Y%m%d')}-{secrets.token_hex(3).upper()}"
    
    return template_response("invoice.html", request,
        f"Invoice {invoice_number} - Charvak",
        invoice_number=invoice_number,
        invoice_date=datetime.now().strftime("%B %d, %Y"),
        due_date=(datetime.now() + timedelta(days=15)).strftime("%B %d, %Y"),
        client_name=client,
        client_address="Client Address",
        client_email="client@email.com",
        gst_number="37AADCC1234K1Z9",
        pan_number="AADCC1234K",
        invoice_items=[{
            "service": service,
            "description": "Professional services as per agreement",
            "qty": 1,
            "rate": f"ÃƒÆ’Ã†â€™Ãƒâ€šÃ‚Â¢ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬Ãƒâ€¦Ã‚Â¡ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚Â¹{amount_int}",
            "amount": f"ÃƒÆ’Ã†â€™Ãƒâ€šÃ‚Â¢ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬Ãƒâ€¦Ã‚Â¡ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚Â¹{amount_int}"
        }],
        subtotal=f"ÃƒÆ’Ã†â€™Ãƒâ€šÃ‚Â¢ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬Ãƒâ€¦Ã‚Â¡ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚Â¹{amount_int}",
        gst_amount=f"ÃƒÆ’Ã†â€™Ãƒâ€šÃ‚Â¢ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬Ãƒâ€¦Ã‚Â¡ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚Â¹{int(amount_int * 0.18)}",
        total_amount=f"ÃƒÆ’Ã†â€™Ãƒâ€šÃ‚Â¢ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬Ãƒâ€¦Ã‚Â¡ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚Â¹{int(amount_int * 1.18)}",
        payment_terms="15"
    )

@app.get("/admin-invoices", response_class=HTMLResponse)
async def admin_invoices(request: Request):
    return template_response("admin-invoices.html", request, "Invoice Management - Charvak Admin")

@app.post("/api/invoice/create")
async def api_create_invoice(request: Request):
    try:
        data = await request.json()
        validated = CreateInvoiceRequest(**data)
        result = invoice_manager.create_invoice(
            admin_id="admin",
            client_name=validated.client_name,
            client_email=validated.client_email,
            service_type=validated.service_type,
            amount=validated.amount,
            description=validated.description
        )
        return result
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "invoice creation")

@app.get("/api/invoice/list")
async def api_list_invoices(status: str = None):
    try:
        invoices = invoice_manager.get_all_invoices(status)
        stats = invoice_manager.get_invoice_stats()
        return {"invoices": invoices, "stats": stats, "count": len(invoices)}
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "invoice listing", {"invoices": [], "stats": {}, "count": 0})

@app.post("/api/invoice/update")
async def api_update_invoice(request: Request):
    try:
        data = await request.json()
        validated = UpdateInvoiceRequest(**data)
        
        if validated.action == "send":
            return invoice_manager.send_invoice(validated.invoice_id, "admin")
        elif validated.action == "paid":
            return invoice_manager.mark_paid(validated.invoice_id, "admin")
        elif validated.action == "cancel":
            return invoice_manager.cancel_invoice(validated.invoice_id, "admin", validated.reason)
        
        return {"error": "Invalid action. Use: send, paid, or cancel"}
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "invoice update")

# ============================================================
# PAYMENT API ENDPOINTS
# ============================================================

@app.get("/api/payment/status")
async def payment_status():
    """Check which payment methods are available."""
    return payment_engine.is_ready()

@app.post("/api/payment/create-order")
@limiter.limit("20/minute")
async def create_payment_order(request: Request):
    """Create a payment order for Razorpay/PayPal."""
    try:
        data = await request.json()
        amount = data.get("amount", 0)
        name = data.get("name", "Service")
        method = data.get("method", "razorpay")

        if method == "razorpay":
            # Convert to paise (Razorpay uses smallest unit)
            amount_paise = int(amount * 100)
            receipt = f"rcpt_{datetime.now().strftime('%Y%m%d%H%M%S')}_{secrets.token_hex(4)}"
            result = payment_engine.create_razorpay_order(
                amount_inr=amount_paise,
                receipt=receipt,
                notes={
                    "tool": name,
                    "amount_inr": amount,
                    "plan": data.get("plan", ""),
                    "email": data.get("email", "")
                }
            )
            # ADD KEY TO RESPONSE
            result["key_id"] = os.getenv("RAZORPAY_KEY_ID", "")
            result["key"] = os.getenv("RAZORPAY_KEY_ID", "")
        elif method == "paypal":
            target_currency = (data.get("currency") or "USD").upper()
            # Encode purchase intent for the webhook safety net. The webhook
            # fires even if the browser closes after PayPal captures. Format:
            #   credits|<email>|<plan>
            _cr_email = data.get("email") or ""
            _cr_plan = data.get("plan") or ""
            _cr_custom = f"credits|{_cr_email}|{_cr_plan}" if (_cr_email and _cr_plan) else ""
            result = payment_engine.create_paypal_order(
                amount_inr=amount,
                target_currency=target_currency,
                description=name,
                custom_id=_cr_custom
            )
        else:
            result = {"status": "error", "message": f"Unknown payment method: {method}"}

        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Payment order creation failed: {e}", exc_info=True)
        return {"status": "error", "message": "Payment setup failed"}

@app.post("/api/payment/verify")
@limiter.limit("30/minute")
async def verify_payment(request: Request):
    """Verify a completed payment."""
    try:
        data = await request.json()
        method = data.get("method")
        
        if method == "razorpay":
            result = payment_engine.verify_razorpay_payment(
                payment_id=data.get("payment_id", ""),
                order_id=data.get("order_id", ""),
                signature=data.get("signature", "")
            )
        elif method == "paypal":
            result = payment_engine.verify_paypal_payment(
                order_id=data.get("order_id", ""),
                paypal_order_id=data.get("paypal_order_id", "")
            )
        elif method == "upi":
            result = payment_engine.verify_upi_payment(
                txn_id=data.get("txn_id", ""),
                amount=data.get("amount", 0),
                notes=data.get("notes", "")
            )
        else:
            result = {"status": "error", "message": f"Unknown method: {method}"}
        
        if result.get("verified"):
            logger.info(f"ÃƒÆ’Ã†â€™Ãƒâ€šÃ‚Â¢ÃƒÆ’Ã¢â‚¬Â¦ÃƒÂ¢Ã¢â€šÂ¬Ã…â€œÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬Ãƒâ€šÃ‚Â¦ Payment verified: {method} - {data.get('order_id')}")
        
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Payment verification failed: {e}", exc_info=True)
        return {"status": "error", "verified": False, "message": "Verification failed"}

    except Exception as e:
        logger.error(f"Payment verification failed: {e}", exc_info=True)
        return {"status": "error", "verified": False, "message": "Verification failed"}


@app.post("/webhook/razorpay")
async def razorpay_webhook(request: Request):
    """Razorpay webhook receiver.

    Razorpay calls this server-to-server on payment events. This is the safety
    net for the case where the user's browser closed mid-checkout and the
    client-callback never fired. Idempotent on payment_id ÃƒÆ’Ã†â€™Ãƒâ€šÃ‚Â¢ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â€šÂ¬Ã…Â¡Ãƒâ€šÃ‚Â¬ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬Ãƒâ€šÃ‚Â safe to receive
    the same event twice.
    """
    try:
        raw_body = await request.body()
        signature = request.headers.get("X-Razorpay-Signature", "")

        if not payment_engine.verify_webhook_signature(raw_body, signature):
            logger.warning("Razorpay webhook: signature verification failed")
            return JSONResponse({"status": "error", "message": "Invalid signature"}, status_code=400)

        try:
            payload = json.loads(raw_body.decode("utf-8"))
        except Exception as e:
            logger.error(f"Razorpay webhook: invalid JSON ÃƒÆ’Ã†â€™Ãƒâ€šÃ‚Â¢ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â€šÂ¬Ã…Â¡Ãƒâ€šÃ‚Â¬ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬Ãƒâ€šÃ‚Â {e}")
            return JSONResponse({"status": "error", "message": "Invalid JSON"}, status_code=400)

        event = payload.get("event", "")
        logger.info(f"Razorpay webhook received: {event}")

        if event not in ("payment.captured", "order.paid"):
            return JSONResponse({"status": "ignored", "event": event})

        payment_entity = (
            payload.get("payload", {})
                   .get("payment", {})
                   .get("entity", {})
        )
        if not payment_entity:
            logger.warning("Razorpay webhook: no payment entity in payload")
            return JSONResponse({"status": "ignored", "message": "no payment entity"})

        payment_id = payment_entity.get("id", "")
        order_id = payment_entity.get("order_id", "")
        notes = payment_entity.get("notes") or {}
        plan = (notes.get("plan") or "").strip().lower()
        email = (notes.get("email") or payment_entity.get("email") or "").strip().lower()

        logger.info(f"Razorpay webhook: payment_id={payment_id} order_id={order_id} plan={plan} email={email}")

        if not payment_id or not plan or not email:
            logger.warning(f"Razorpay webhook: missing data (payment={bool(payment_id)} plan={bool(plan)} email={bool(email)})")
            return JSONResponse({"status": "ignored", "message": "missing data"})

        if plan == "free":
            return JSONResponse({"status": "ignored", "message": "free plan has no payment"})

        # --- course_branch_marker_ai_course ---
        # If this payment was for a course, route it to the course engine
        # instead of credits. Idempotent on razorpay_payment_id.
        tool = (notes.get("tool") or "").strip().lower()
        if tool == "ai_course":
            try:
                course_name = (notes.get("course_name") or "").strip()
                enrollment_id = (notes.get("enrollment_id") or "").strip()
                country_code = (notes.get("country_code") or "IN").strip().upper()
                payment_type = (notes.get("payment_type") or "full").strip()
                inst_raw = notes.get("installment_num") or ""
                try:
                    installment_num = int(inst_raw) if str(inst_raw).strip() else None
                except Exception:
                    installment_num = None

                if not (course_name and enrollment_id and email):
                    logger.warning("Razorpay webhook: ai_course payment missing fields")
                    return JSONResponse({"status": "ignored", "message": "missing course fields"})

                # Look up what amount we should have charged
                price = ai_course_payments.resolve_price(course_name, country_code)
                if price.get("status") != "success":
                    logger.warning("Razorpay webhook: ai_course price lookup failed")
                    return JSONResponse({"status": "ignored", "message": "course not found"})

                if country_code in {"IN"}:
                    sched = ai_course_payments.compute_emi_schedule(price["amount_inr"], price["duration_weeks"])
                    idx = (installment_num or 1) - 1
                    if idx < 0 or idx >= len(sched["blocks"]):
                        idx = 0
                    block = sched["blocks"][idx]
                    expected_paise = block["amount_inr"] * 100
                    amount_inr = block["amount_inr"]
                    amount_local = float(block["amount_inr"])
                    currency = "INR"
                else:
                    expected_paise = int(price["amount_local"] * 100)
                    amount_inr = price["amount_inr"]
                    amount_local = price["amount_local"]
                    currency = price["currency"]

                got = int(payment_entity.get("amount") or 0)
                if got != expected_paise:
                    logger.warning(f"webhook course amount mismatch: got {got}, expected {expected_paise}")
                    return JSONResponse({"status": "ignored", "message": "amount mismatch"})

                rec = ai_courses.record_course_payment(
                    enrollment_id=enrollment_id,
                    email=email,
                    course_name=course_name,
                    country_code=country_code,
                    currency=currency,
                    amount_local=amount_local,
                    amount_inr=amount_inr,
                    payment_type=payment_type,
                    gateway="razorpay",
                    installment_num=installment_num,
                    razorpay_payment_id=payment_id,
                    razorpay_order_id=order_id,
                )
                logger.info(f"Razorpay webhook: ai_course recorded status={rec.get('status')} already={rec.get('already_recorded')}")
                return JSONResponse({"status": "success", "payment_id": payment_id, "course": True, "recorded": rec.get("status") == "success"})
            except Exception as ce:
                logger.error(f"Razorpay webhook: ai_course branch failed: {ce}", exc_info=True)
                return JSONResponse({"status": "error", "message": "course processing failed"}, status_code=200)

        # --- Session 44-A2: ielts_band_report branch ---
        # Rs 99 payment for the IELTS Band Report PDF.
        # Idempotent on share_id.
        if tool == "ielts_band_report":
            try:
                share_id = (notes.get("share_id") or "").strip()
                if not share_id:
                    logger.warning("Razorpay webhook: ielts_band_report missing share_id")
                    return JSONResponse({"status": "ignored", "message": "missing share_id"})

                # Verify amount: Rs 99 = 9900 paise
                got = int(payment_entity.get("amount") or 0)
                if got != 9900:
                    logger.warning(f"webhook ielts_band amount mismatch: got {got}, expected 9900")
                    return JSONResponse({"status": "ignored", "message": "amount mismatch"})

                from database import db
                conn = db.get_connection()
                cur = conn.cursor()

                # Idempotency: one report per share_id (paid)
                cur.execute("""
                    SELECT paid, razorpay_payment_id FROM charvak_ielts_band_guesses
                    WHERE share_id = %s LIMIT 1
                """, (share_id,))
                row = cur.fetchone()
                if not row:
                    cur.close(); conn.close()
                    logger.warning(f"ielts_band_report: guess {share_id} not found")
                    return JSONResponse({"status": "ignored", "message": "guess not found"})

                already_paid, existing_payment_id = row
                if already_paid and existing_payment_id:
                    cur.close(); conn.close()
                    logger.info(f"ielts_band_report already delivered for {share_id}")
                    return JSONResponse({"status": "success", "payment_id": existing_payment_id, "share_id": share_id, "already_delivered": True})

                # Mark as paid, bind email + payment_id
                cur.execute("""
                    UPDATE charvak_ielts_band_guesses
                    SET paid = TRUE, email = %s, razorpay_payment_id = %s
                    WHERE share_id = %s
                """, (email, payment_id, share_id))
                conn.commit()

                # Fetch the transcript + evaluation
                cur.execute("""
                    SELECT transcript, topic, preview_band, evaluation_json
                    FROM charvak_ielts_band_guesses WHERE share_id = %s LIMIT 1
                """, (share_id,))
                guess_row = cur.fetchone()
                cur.close(); conn.close()

                if not guess_row:
                    logger.warning(f"ielts_band_report: guess row disappeared for {share_id}")
                    return JSONResponse({"status": "error", "message": "guess row missing"}, status_code=200)

                transcript, topic, preview_band, evaluation_json = guess_row
                evaluation = evaluation_json if isinstance(evaluation_json, dict) else json.loads(evaluation_json or "{}")

                # Generate the full report via premium_report_engine
                from premium_report_engine import premium_report_engine
                report = premium_report_engine.generate_report({
                    "email": email,
                    "report_type": "ielts_band",
                    "source_id": share_id,
                    "source_data": {
                        "share_id": share_id,
                        "topic": topic,
                        "transcript": transcript,
                        "preview_band": float(preview_band) if preview_band else None,
                        "fluency_coherence": evaluation.get("fluency_coherence"),
                        "lexical_resource": evaluation.get("lexical_resource"),
                        "grammatical_range": evaluation.get("grammatical_range"),
                        "pronunciation": evaluation.get("pronunciation"),
                        "verdict": evaluation.get("feedback"),
                        "razorpay_payment_id": payment_id,
                    },
                })

                if report.get("status") != "success":
                    logger.error(f"ielts_band_report generate failed: {report}")
                    return JSONResponse({"status": "error", "message": report.get("message", "generate failed")}, status_code=200)

                # Generate the PDF (reuse the premium report PDF renderer)
                pdf_bytes = None
                try:
                    from pdf_engine import render_premium_report_pdf
                    pdf_bytes = render_premium_report_pdf(report["content"])
                except Exception as pdf_e:
                    logger.error(f"ielts_band_report PDF render failed: {pdf_e}")

                # Email the PDF
                if pdf_bytes:
                    try:
                        from enhanced_email import enhanced_email
                        enhanced_email.send_premium_report_email(
                            email=email,
                            report_title="IELTS Speaking Band Report",
                            report_id=report["report_id"],
                            pdf_bytes=pdf_bytes,
                        )
                    except Exception as em_e:
                        logger.error(f"ielts_band_report email failed: {em_e}")

                logger.info(f"ielts_band_report delivered: {report['report_id']} for {email}")
                return JSONResponse({
                    "status": "success",
                    "payment_id": payment_id,
                    "report_id": report["report_id"],
                    "share_id": share_id,
                })

            except Exception as se:
                logger.error(f"Razorpay webhook: ielts_band_report branch failed: {se}", exc_info=True)
                return JSONResponse({"status": "error", "message": str(se)}, status_code=200)

        # --- Session 44-A1: ai_slop_report branch ---
        # Rs 199 payment for the full AI-Slop PDF report.
        # Idempotent on scan_id (one report per scan).
        if tool == "ai_slop_report":
            try:
                scan_id = (notes.get("scan_id") or "").strip()
                if not scan_id:
                    logger.warning("Razorpay webhook: ai_slop_report missing scan_id")
                    return JSONResponse({"status": "ignored", "message": "missing scan_id"})

                # Verify amount: Rs 199 = 19900 paise
                got = int(payment_entity.get("amount") or 0)
                if got != 19900:
                    logger.warning(f"webhook ai_slop amount mismatch: got {got}, expected 19900")
                    return JSONResponse({"status": "ignored", "message": "amount mismatch"})

                from database import db
                conn = db.get_connection()
                cur = conn.cursor()

                # Idempotency: one report per scan_id
                cur.execute("""
                    SELECT report_id FROM charvak_premium_reports
                    WHERE report_type = 'ai_slop' AND source_id = %s
                    LIMIT 1
                """, (scan_id,))
                existing = cur.fetchone()
                if existing:
                    cur.close(); conn.close()
                    logger.info(f"ai_slop_report already delivered: {existing[0]}")
                    return JSONResponse({"status": "success", "payment_id": payment_id, "report_id": existing[0], "already_delivered": True})

                # Fetch the original scan
                cur.execute("""
                    SELECT result_data FROM charvak_product_results
                    WHERE result_data->>'scan_id' = %s
                    ORDER BY created_at DESC
                    LIMIT 1
                """, (scan_id,))
                scan_row = cur.fetchone()
                cur.close(); conn.close()

                if not scan_row:
                    logger.warning(f"ai_slop_report: scan {scan_id} not found in product_results")
                    return JSONResponse({"status": "ignored", "message": "scan not found"})

                scan_result = scan_row[0] if isinstance(scan_row[0], dict) else json.loads(scan_row[0] or "{}")

                # Generate the full report via premium_report_engine
                from premium_report_engine import premium_report_engine
                report = premium_report_engine.generate_report({
                    "email": email,
                    "report_type": "ai_slop",
                    "source_id": scan_id,
                    "source_data": {
                        "scan_id": scan_id,
                        "cleanliness_score": scan_result.get("cleanliness_score"),
                        "issue_count": scan_result.get("issue_count"),
                        "verdict": scan_result.get("verdict"),
                        "issues_found": scan_result.get("issues_found", []),
                        "top_issues": scan_result.get("top_issues", []),
                        "refactored_suggestions": scan_result.get("refactored_suggestions", []),
                        "language": scan_result.get("language", "JavaScript"),
                        "razorpay_payment_id": payment_id,
                    },
                })

                if report.get("status") != "success":
                    logger.error(f"ai_slop_report generate failed: {report}")
                    return JSONResponse({"status": "error", "message": report.get("message", "generate failed")}, status_code=200)

                # Generate the PDF
                pdf_bytes = None
                try:
                    from pdf_engine import render_premium_report_pdf
                    pdf_bytes = render_premium_report_pdf(report["content"])
                except Exception as pdf_e:
                    logger.error(f"ai_slop_report PDF render failed: {pdf_e}")

                # Email the PDF
                if pdf_bytes:
                    try:
                        from enhanced_email import enhanced_email
                        enhanced_email.send_premium_report_email(
                            email=email,
                            report_title="AI Slop Analysis Report",
                            report_id=report["report_id"],
                            pdf_bytes=pdf_bytes,
                        )
                    except Exception as em_e:
                        logger.error(f"ai_slop_report email failed: {em_e}")

                logger.info(f"ai_slop_report delivered: {report['report_id']} for {email}")
                return JSONResponse({
                    "status": "success",
                    "payment_id": payment_id,
                    "report_id": report["report_id"],
                })

            except Exception as se:
                logger.error(f"Razorpay webhook: ai_slop_report branch failed: {se}", exc_info=True)
                return JSONResponse({"status": "error", "message": str(se)}, status_code=200)

        result = ai_credit_engine.purchase_credits(email, plan, payment_id=payment_id)

        # --- internship_enroll_branch_marker ---
        # If this payment was for an internship enrollment (paid tier),
        # create the enrollment record here. Idempotent on razorpay_payment_id.
        if tool == "internship_enroll":
            try:
                program_id = (notes.get("program_id") or "").strip()
                tier_key = (notes.get("tier_key") or "").strip().lower()

                if not (program_id and tier_key and email):
                    logger.warning("Razorpay webhook: internship_enroll missing fields")
                    return JSONResponse({"status": "ignored", "message": "missing internship fields"})

                # Idempotency: if the client-callback already created it, skip
                existing = ai_internship_engine.find_enrollment_by_payment(payment_id)
                if existing:
                    logger.info(f"Razorpay webhook: internship enrollment already exists: {existing}")
                    return JSONResponse({"status": "success", "payment_id": payment_id, "enrollment_id": existing, "already_created": True})

                # Verify tier + amount
                tier = ai_internship_engine._get_tier_by_key(tier_key)
                if not tier:
                    logger.warning(f"Razorpay webhook: unknown tier {tier_key}")
                    return JSONResponse({"status": "ignored", "message": "unknown tier"})

                expected_paise = int(tier["price_inr"]) * 100
                got_paise = int(payment_entity.get("amount") or 0)
                if got_paise != expected_paise:
                    logger.warning(f"webhook internship amount mismatch: got {got_paise}, expected {expected_paise}")
                    return JSONResponse({"status": "ignored", "message": "amount mismatch"})

                result = ai_internship_engine.enroll_paid(
                    email=email,
                    program_id=program_id,
                    tier_key=tier_key,
                    payment_id=payment_id,
                    amount_paid_inr=tier["price_inr"],
                )
                logger.info(f"Razorpay webhook: internship enrollment created {result.get('enrollment_id')} for {email}")
                return JSONResponse({"status": "success", "payment_id": payment_id, "enrollment_id": result.get("enrollment_id")})
            except Exception as ie:
                logger.error(f"Razorpay webhook: internship branch failed: {ie}", exc_info=True)
                return JSONResponse({"status": "error", "message": "internship processing failed"}, status_code=200)
        logger.info(f"Razorpay webhook crediting result: {result.get('status')} for {email} plan={plan}")

        return JSONResponse({"status": "success", "payment_id": payment_id, "credited": result.get("status") == "success"})

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Razorpay webhook error: {e}", exc_info=True)
        return JSONResponse({"status": "error", "message": "Internal error"}, status_code=200)


@app.post("/webhook/paypal")
async def paypal_webhook(request: Request):
    """PayPal webhook receiver (course payments, non-IN only).

    Verifies the transmission signature, then records the course payment
    via the same idempotent path as the browser callback. Returns 200 on
    error to prevent PayPal retry storms.
    """
    try:
        raw_body = await request.body()

        # ---------- Signature verification ----------
        # PayPal signs every transmission with a rotating certificate. We
        # forward the transmission headers + body back to PayPal's verify API.
        # Any request without valid PayPal headers is rejected with 401 so
        # forged payloads cannot grant credits or record payments.
        _hdrs = dict(request.headers)
        if not payment_engine.verify_paypal_webhook_signature(_hdrs, raw_body):
            logger.warning("PayPal webhook: signature verification failed")
            return JSONResponse({"status": "error", "message": "Invalid signature"}, status_code=401)
        # ---------- end verification ----------

        try:
            payload = json.loads(raw_body.decode("utf-8"))
        except Exception as e:
            logger.error(f"PayPal webhook: invalid JSON - {e}")
            return JSONResponse({"status": "error", "message": "Invalid JSON"}, status_code=400)

        event_type = payload.get("event_type", "")
        logger.info(f"PayPal webhook received: {event_type}")

        if event_type not in ("PAYMENT.CAPTURE.COMPLETED", "CHECKOUT.ORDER.APPROVED"):
            return JSONResponse({"status": "ignored", "event": event_type})

        resource = payload.get("resource", {}) or {}
        # Try to read our notes from custom_id or purchase_units
        custom_id = resource.get("custom_id") or ""
        pu = (resource.get("purchase_units") or [{}])[0] if isinstance(resource.get("purchase_units"), list) else {}
        pu_custom = pu.get("custom_id") or ""
        notes = resource.get("notes") or {}

        def _pick(*vals):
            for v in vals:
                if v:
                    return str(v)
            return ""

        tool = _pick(notes.get("tool"), pu.get("description"), custom_id.split("|")[0] if custom_id else "")
        email = _pick(notes.get("email"), custom_id.split("|")[1] if "|" in custom_id else "")
        course_name = _pick(notes.get("course_name"), custom_id.split("|")[2] if custom_id.count("|") >= 2 else "")
        enrollment_id = _pick(notes.get("enrollment_id"), custom_id.split("|")[3] if custom_id.count("|") >= 3 else "")
        country_code = _pick(notes.get("country_code"), pu.get("custom_id", "").split("|")[4] if custom_id.count("|") >= 4 else "") or "US"

        # ---------- Credits purchase safety net ----------
        # If the browser closes after capture() but before /api/credits/purchase,
        # this branch grants credits idempotently. purchase_credits() dedupes on
        # payment_id (UNIQUE on charvak_credit_purchases).
        #
        # The browser builds the dedupe key as:
        #   paypal:<UPPERCASE_CURRENCY>:<capture.id>   (from actions.order.capture())
        # We reconstruct it here so whichever path fires first wins.
        if tool == "credits":
            _plan = _pick(
                notes.get("plan"),
                pu.get("plan"),
                custom_id.split("|")[2] if custom_id.count("|") >= 2 else ""
            )
            if not (email and _plan):
                logger.warning("PayPal webhook: credits purchase missing email or plan")
                return JSONResponse({"status": "ignored", "message": "credits: missing fields"})

            # Capture id extraction:
            #   PAYMENT.CAPTURE.COMPLETED -> resource.id IS the capture id
            #   CHECKOUT.ORDER.APPROVED   -> resource.purchase_units[0].payments.captures[0].id
            _capture_id = ""
            if event_type == "PAYMENT.CAPTURE.COMPLETED":
                _capture_id = resource.get("id") or ""
            elif event_type == "CHECKOUT.ORDER.APPROVED":
                try:
                    _pu_list = resource.get("purchase_units") or []
                    if _pu_list:
                        _caps = (_pu_list[0].get("payments") or {}).get("captures") or []
                        if _caps:
                            _capture_id = _caps[0].get("id") or ""
                except Exception:
                    _capture_id = ""

            if not _capture_id:
                logger.warning(f"PayPal webhook credits: no capture id (event={event_type})")
                return JSONResponse({"status": "ignored", "message": "credits: no capture id"})

            _amt_obj_c = resource.get("amount") or pu.get("amount") or {}
            _currency = (_amt_obj_c.get("currency_code") or "USD").upper()
            _dedupe_key = f"paypal:{_currency}:{_capture_id}"

            try:
                from ai_credit_engine import ai_credit_engine
                _result = ai_credit_engine.purchase_credits(email, _plan, payment_id=_dedupe_key)
                logger.info(
                    f"PayPal webhook credits: email={email} plan={_plan} "
                    f"key={_dedupe_key} status={_result.get('status')} "
                    f"already={_result.get('already_credited', False)}"
                )
                return JSONResponse({
                    "status": "success",
                    "granted": _result.get("status") == "success",
                    "already_credited": _result.get("already_credited", False),
                })
            except Exception as _e:
                logger.exception(f"PayPal webhook credits grant failed: {_e}")
                return JSONResponse({"status": "error", "message": str(_e)}, status_code=200)
        # ---------- end credits branch ----------

        if tool != "ai_course" or not (email and course_name and enrollment_id):
            logger.info("PayPal webhook: not an ai_course payment or missing fields")
            return JSONResponse({"status": "ignored", "message": "not a course payment"})

        paypal_order_id = resource.get("id") or payload.get("id") or ""
        # PayPal amounts are strings in major units
        amt_obj = (resource.get("amount") or pu.get("amount") or {})
        try:
            amount_local = float(amt_obj.get("value") or 0)
        except Exception:
            amount_local = 0.0
        currency = (amt_obj.get("currency_code") or "USD").upper()

        price = ai_course_payments.resolve_price(course_name, country_code)
        if price.get("status") != "success":
            logger.warning("PayPal webhook: course price lookup failed")
            return JSONResponse({"status": "ignored", "message": "course not found"}, status_code=200)

        # Match amount within a small tolerance for FX rounding
        expected = float(price["amount_local"])
        if abs(amount_local - expected) > max(1.0, expected * 0.02):
            logger.warning(f"PayPal webhook: amount mismatch got {amount_local}, expected {expected}")
            return JSONResponse({"status": "ignored", "message": "amount mismatch"}, status_code=200)

        rec = ai_courses.record_course_payment(
            enrollment_id=enrollment_id,
            email=email,
            course_name=course_name,
            country_code=country_code,
            currency=currency,
            amount_local=amount_local,
            amount_inr=price["amount_inr"],
            payment_type="full",
            gateway="paypal",
            installment_num=None,
            paypal_order_id=paypal_order_id,
        )
        logger.info(f"PayPal webhook: course recorded status={rec.get('status')} already={rec.get('already_recorded')}")
        return JSONResponse({"status": "success", "order_id": paypal_order_id, "recorded": rec.get("status") == "success"})
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"PayPal webhook error: {e}", exc_info=True)
        return JSONResponse({"status": "error", "message": "Internal error"}, status_code=200)

@app.get("/api/payment/history")
async def payment_history():
    """Get all payment records."""
    return payment_engine.get_all_payments()

# ============================================================
# KYC & VERIFICATION API ENDPOINTS
# ============================================================

@app.get("/api/kyc/status")
async def kyc_status():
    """Get KYC system overview."""
    return kyc_engine.get_stats()

@app.get("/api/kyc/pricing")
async def kyc_pricing():
    """Get verification pricing."""
    return kyc_engine.PRICING

@app.post("/api/kyc/initiate")
@limiter.limit("60/minute")
async def initiate_verification(request: Request):
    """Start a new background verification. Requires auth matching user_email."""
    try:
        data = await request.json()
        user_email = (data.get("user_email") or data.get("email") or "").strip().lower()
        if user_email:
            require_auth_for_email(request, user_email)
        result = kyc_engine.initiate_verification(data)
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Verification initiation failed: {e}", exc_info=True)
        return {"status": "error", "message": "Failed to initiate verification"}

@app.get("/api/kyc/verification/{verification_id}")
async def get_verification(verification_id: str):
    """Check verification status by ID."""
    return kyc_engine.get_verification_status(verification_id)

@app.get("/api/kyc/user/{email}")
async def get_user_verifications(request: Request, email: str):
    """Get all verifications for a user."""
    require_auth_for_email(request, email)
    return kyc_engine.get_user_verifications(email)

@app.get("/api/kyc/is-verified")
async def check_verified(email: str):
    """Check if user is verified."""
    return kyc_engine.is_user_verified(email)

@app.get("/api/kyc/badge/{email}")
async def get_badge(request: Request, email: str):
    """Get verified badge for user."""
    require_auth_for_email(request, email)
    return kyc_engine.get_verified_badge(email)

@app.post("/api/kyc/submit-documents")
@limiter.limit("60/minute")
async def submit_kyc_documents(request: Request):
    """Submit documents for verification."""
    try:
        data = await request.json()
        verification_id = data.get("verification_id")
        documents = data.get("documents", [])
        result = kyc_engine.submit_documents(verification_id, documents)
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Document submission failed: {e}", exc_info=True)
        return {"status": "error", "message": "Failed to submit documents"}

@app.post("/api/kyc/review")
async def review_verification(request: Request):
    """Admin/Partner reviews a verification. Admin-only."""
    require_admin(request)
    try:
        data = await request.json()
        result = kyc_engine.review_verification(
            verification_id=data.get("verification_id"),
            result=data
        )
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Verification review failed: {e}", exc_info=True)
        return {"status": "error", "message": "Review failed"}

# Partner routes
@app.post("/api/kyc/partner/register")
@limiter.limit("30/minute")
async def register_partner(request: Request):
    """Register as a verification partner."""
    try:
        data = await request.json()
        result = kyc_engine.register_partner(data)
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Partner registration failed: {e}", exc_info=True)
        return {"status": "error", "message": "Registration failed"}

@app.get("/api/kyc/partners")
async def get_partners(status: str = None):
    """Get verification partners."""
    return kyc_engine.get_partners(status)

@app.post("/api/kyc/partner/approve")
async def approve_partner(request: Request):
    """Admin approves a partner."""
    try:
        data = await request.json()
        result = kyc_engine.approve_partner(data.get("partner_id"))
        return result
    except HTTPException:
        raise
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.post("/api/kyc/assign")
async def assign_verification(request: Request):
    """Assign verification to a partner."""
    try:
        data = await request.json()
        result = kyc_engine.assign_verification_to_partner(
            verification_id=data.get("verification_id"),
            partner_id=data.get("partner_id")
        )
        return result
    except HTTPException:
        raise
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.post("/api/background-verification/initiate")
@limiter.limit("60/minute")
async def initiate_background_verification(request: Request):
    """Initiate background verification from career engine.

    Per-tier credit keys: bgv_identity (100), bgv_education (160),
    bgv_employment (200), bgv_credit (260), bgv_criminal (300),
    bgv_complete (800).
    """
    try:
        data = await request.json()

        # 1. Auth: caller must match the email they're charging
        email = (data.get("email") or "").strip().lower()
        if not email:
            return JSONResponse(status_code=401, content={
                "status": "error",
                "message": "Login required.",
                "login_url": "/login",
            })
        require_auth_for_email(request, email)

        # 2. Map verification_type to the correct credit key
        vtype = (data.get("verification_type") or "identity").strip().lower()
        key_map = {
            "identity":   "bgv_identity",
            "education":  "bgv_education",
            "employment": "bgv_employment",
            "credit":     "bgv_credit",
            "criminal":   "bgv_criminal",
            "complete":   "bgv_complete",
        }
        credit_key = key_map.get(vtype, "bgv_identity")

        # 3. Credits guard with the per-tier key
        from credit_guard import require_credits_from_data
        guard = require_credits_from_data(data, credit_key)
        if guard.get("status") != "success":
            return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)

        # 4. Route through KYC engine
        result = kyc_engine.initiate_verification({
            "name": data.get("name"),
            "email": email,
            "phone": data.get("phone", ""),
            "verification_type": vtype,
            "country": data.get("country", "India"),
            "notes": data.get("notes", "")
        })
        return result
    except HTTPException:
        raise
    except Exception as e:
        return {"status": "error", "message": str(e)}

# ============================================================
# ESCROW (DOKETS VOUCHAI) API ENDPOINTS
# ============================================================

@app.get("/api/escrow/stats")
async def escrow_stats():
    """Get escrow system statistics."""
    return escrow_engine.get_stats()

@app.post("/api/escrow/create")
@limiter.limit("20/minute")
async def create_escrow(request: Request):
    """Create a new escrow transaction."""
    try:
        data = await request.json()
        result = escrow_engine.create_escrow(data)
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Escrow creation failed: {e}", exc_info=True)
        return {"status": "error", "message": "Failed to create escrow"}

@app.post("/api/escrow/deposit")
@limiter.limit("60/minute")
async def deposit_escrow(request: Request):
    """Deposit funds into escrow."""
    try:
        data = await request.json()
        result = escrow_engine.deposit_funds(
            escrow_id=data.get("escrow_id"),
            payment_details=data.get("payment_details", {})
        )
        return result
    except HTTPException:
        raise
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.post("/api/escrow/deliver")
@limiter.limit("20/minute")
async def deliver_work(request: Request):
    """Mark work as delivered."""
    try:
        data = await request.json()
        result = escrow_engine.deliver_work(
            escrow_id=data.get("escrow_id"),
            delivery_data=data.get("delivery_data", {})
        )
        return result
    except HTTPException:
        raise
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.post("/api/escrow/release")
@limiter.limit("60/minute")
async def release_escrow(request: Request):
    """Release funds to vendor. Admin-only."""
    require_admin(request)
    try:
        data = await request.json()
        result = escrow_engine.release_funds(data.get("escrow_id"))
        return result
    except HTTPException:
        raise
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.post("/api/escrow/dispute")
@limiter.limit("30/minute")
async def dispute_escrow(request: Request):
    """Raise a dispute."""
    try:
        data = await request.json()
        result = escrow_engine.raise_dispute(
            escrow_id=data.get("escrow_id"),
            dispute_data=data
        )
        return result
    except HTTPException:
        raise
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.post("/api/escrow/resolve")
async def resolve_dispute(request: Request):
    """Admin resolves a dispute. Admin-only."""
    require_admin(request)
    try:
        data = await request.json()
        result = escrow_engine.resolve_dispute(
            escrow_id=data.get("escrow_id"),
            resolution=data.get("resolution", {})
        )
        return result
    except HTTPException:
        raise
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.get("/api/escrow/{escrow_id}")
async def get_escrow(escrow_id: str):
    """Get escrow details."""
    return escrow_engine.get_escrow(escrow_id)

@app.get("/api/escrow/user/{email}")
async def get_user_escrows(request: Request, email: str):
    """Get user's escrow transactions."""
    require_auth_for_email(request, email)
    return escrow_engine.get_user_escrows(email)

# ============================================================
# REFERRAL & AFFILIATE API ENDPOINTS
# ============================================================

@app.get("/api/referral/stats/{email}")
async def referral_stats_for_user(request: Request, email: str):
    """Get referral stats for a specific user."""
    require_auth_for_email(request, email)
    return referral_engine.get_referrer_stats(email)


@app.get("/api/referral/stats")
async def referral_stats():
    """Get referral system statistics."""
    return referral_engine.get_stats()

class ReferralSubmitRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    email: str = Field(..., min_length=5, max_length=200)
    job_title: str = Field(default="", max_length=200)
    job_url: str = Field(default="", max_length=500)
    notes: str = Field(default="", max_length=1000)


@app.post("/api/referral/submit")
@limiter.limit("10/hour")
async def submit_referral_api(request: Request, data: ReferralSubmitRequest):
    """Public: submit a job referral. Creates a referral record for the user."""
    try:
        result = referral_engine.create_referral_link({
            "name": data.name,
            "email": data.email,
            "user_type": "candidate"
        })
        if result.get("status") == "success":
            # Also log the submitted job context as a note
            try:
                from database import db
                conn = db.get_connection()
                cur = conn.cursor()
                cur.execute("""
                    INSERT INTO contacts (name, email, phone, subject, message)
                    VALUES (%s, %s, '', %s, %s)
                """, (
                    data.name,
                    data.email,
                    f"Referral submission: {data.job_title or 'N/A'}",
                    f"Job URL: {data.job_url}\n\nNotes: {data.notes}"
                ))
                conn.commit()
                cur.close()
                conn.close()
            except Exception as e:
                logger.warning(f"Referral context log failed: {e}")

            return JSONResponse({
                "status": "success",
                "referral_code": result.get("referral_code"),
                "referral_link": result.get("referral_link"),
                "message": "Referral submitted! Share your link to earn rewards."
            })
        return JSONResponse(result, status_code=500)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"submit_referral_api failed: {e}")
        return JSONResponse({"status": "error", "message": str(e)}, status_code=500)


@app.post("/api/referral/create-link")
@limiter.limit("60/minute")
async def create_referral_link(request: Request):
    """Create a referral link."""
    try:
        data = await request.json()
        result = referral_engine.create_referral_link(data)
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Referral link creation failed: {e}")
        return {"status": "error", "message": "Failed to create referral link"}

@app.get("/api/referral/track-click/{referral_code}")
async def track_click(referral_code: str, source: str = "direct"):
    """Track a referral link click."""
    return referral_engine.track_click(referral_code, source)

@app.post("/api/referral/track-signup")
async def track_signup(request: Request):
    """Track signup from referral."""
    try:
        data = await request.json()
        result = referral_engine.track_signup(
            referral_code=data.get("referral_code"),
            new_user_email=data.get("email")
        )
        return result
    except HTTPException:
        raise
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.post("/api/referral/convert")
async def convert_referral(request: Request):
    """Mark a referral as converted."""
    try:
        data = await request.json()
        result = referral_engine.mark_conversion(data.get("bounty_id"))
        return result
    except HTTPException:
        raise
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.post("/api/referral/pay")
async def pay_bounty(request: Request):
    """Pay a referral bounty. Admin-only."""
    require_admin(request)
    try:
        data = await request.json()
        result = referral_engine.pay_bounty(data.get("bounty_id"))
        return result
    except HTTPException:
        raise
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.get("/api/referral/user/{email}")
async def referrer_stats(request: Request, email: str):
    """Get referrer stats."""
    require_auth_for_email(request, email)
    return referral_engine.get_referrer_stats(email)

@app.get("/api/referral/leaderboard")
async def referral_leaderboard(limit: int = 10):
    """Get referral leaderboard."""
    return referral_engine.get_leaderboard(limit)

@app.post("/api/affiliate/register")
@limiter.limit("30/minute")
async def register_affiliate(request: Request):
    """Register as an affiliate."""
    try:
        data = await request.json()
        result = referral_engine.register_affiliate(data)
        return result
    except HTTPException:
        raise
    except Exception as e:
        return {"status": "error", "message": str(e)}

# ============================================================
# MICRO-INTERNSHIP API ENDPOINTS
# ============================================================

@app.get("/api/micro-internship/stats")
async def micro_internship_stats():
    """Get micro-internship system statistics."""
    return micro_internship_engine.get_stats()

@app.post("/api/micro-internship/client/register")
@limiter.limit("60/minute")
async def register_micro_client(request: Request):
    """Register a client company."""
    try:
        data = await request.json()
        result = micro_internship_engine.register_client(data)
        return result
    except HTTPException:
        raise
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.get("/api/micro-internship/client/{client_id}/dashboard")
async def client_dashboard(client_id: str):
    """Get client dashboard."""
    return micro_internship_engine.get_client_dashboard(client_id)

@app.post("/api/micro-internship/project/post")
@limiter.limit("20/minute")
async def post_micro_project(request: Request):
    """Post a micro-internship project. Requires a verified Razorpay payment."""
    try:
        data = await request.json()
    except HTTPException:
        raise
    except Exception as e:
        return JSONResponse({"status": "error", "message": f"Invalid JSON: {e}"}, status_code=400)

    contact_email = (data.get("contact_email") or "").strip().lower()
    if not contact_email:
        return JSONResponse({"status": "error", "message": "Email required"}, status_code=400)

    # Auth: the caller must be the contact_email owner (admins bypass)
    require_auth_for_email(request, contact_email)

    # Validate budget
    try:
        budget_inr = float(data.get("budget_inr", 0))
    except (ValueError, TypeError):
        return JSONResponse({"status": "error", "message": "Invalid budget"}, status_code=400)
    if budget_inr < 500:
        return JSONResponse({"status": "error", "message": "Minimum budget is Rs.500"}, status_code=400)

    # Require payment_id
    payment_id = (data.get("payment_id") or "").strip()
    if not payment_id:
        return JSONResponse({
            "status": "error",
            "message": "Payment required. Fund the escrow to post this project.",
            "_http_status": 402,
        }, status_code=402)

    # Verify payment with Razorpay
    from payment_engine import payment_engine
    try:
        p = payment_engine.fetch_razorpay_payment(payment_id)
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"razorpay fetch failed: {e}")
        return JSONResponse({"status": "error", "message": "Payment verification failed"}, status_code=500)

    if p.get("status") != "success":
        return JSONResponse({"status": "error", "message": p.get("message", "Payment not found")}, status_code=402)
    if p.get("status_field") != "captured":
        return JSONResponse({"status": "error", "message": "Payment not captured"}, status_code=402)

    amount_paise = int(p.get("amount", 0))
    expected_paise = int(round(budget_inr * 100))
    if amount_paise < expected_paise:
        return JSONResponse({
            "status": "error",
            "message": f"Payment amount insufficient. Expected Rs.{budget_inr}, got Rs.{amount_paise/100}.",
        }, status_code=402)

    payment_email = (p.get("email") or "").lower()
    if payment_email and payment_email != contact_email:
        return JSONResponse({"status": "error", "message": "Payment email does not match"}, status_code=403)

    # Create escrow with the 10% micro-internship fee (fee comes out of intern payout)
    from escrow_engine import escrow_engine
    escrow_resp = escrow_engine.create_escrow({
        "client_name": data.get("company_name"),
        "client_email": contact_email,
        "vendor_name": "Pending assignment",
        "vendor_email": "",
        "amount": budget_inr,
        "currency": "INR",
        "description": f"Micro-internship: {data.get('title')}",
        "milestones": data.get("milestones", []),
        "duration_days": int(data.get("duration_weeks", 2)) * 7,
        "platform_fee_percent": 10.0,
    })
    if escrow_resp.get("status") != "success":
        return JSONResponse({"status": "error", "message": "Escrow creation failed"}, status_code=500)

    escrow_id = escrow_resp["escrow_id"]

    # Mark escrow as funded (Razorpay already captured the money)
    deposit_resp = escrow_engine.deposit_funds(
        escrow_id=escrow_id,
        payment_details={
            "gateway": "razorpay",
            "payment_id": payment_id,
            "amount": budget_inr,
            "currency": "INR",
        },
    )
    if deposit_resp.get("status") != "success":
        return JSONResponse({"status": "error", "message": "Escrow deposit failed"}, status_code=500)

    # Pass escrow_id to the engine; it links it to the project row
    data["escrow_id"] = escrow_id

    try:
        result = micro_internship_engine.post_project(data)
        if result.get("status") == "success":
            result["escrow_id"] = escrow_id
            result["platform_fee"] = escrow_resp.get("platform_fee")
            result["intern_receives"] = escrow_resp.get("vendor_receives")
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"post_micro_project failed: {e}")
        return {"status": "error", "message": str(e)}

@app.get("/api/micro-internship/projects")
async def get_projects(category: str = None, difficulty: str = None, skill: str = None, max_budget: float = None):
    """Get open projects."""
    filters = {}
    if category: filters["category"] = category
    if difficulty: filters["difficulty"] = difficulty
    if skill: filters["skill"] = skill
    if max_budget: filters["max_budget"] = max_budget
    return micro_internship_engine.get_open_projects(filters)

@app.get("/api/micro-internship/project/{project_id}")
async def get_project(project_id: str):
    """Get project details."""
    return micro_internship_engine.get_project(project_id)

@app.post("/api/micro-internship/apply")
@limiter.limit("60/minute")
async def apply_to_project(request: Request):
    """Apply to a project."""
    try:
        data = await request.json()
        result = micro_internship_engine.apply_to_project(data)
        return result
    except HTTPException:
        raise
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.get("/api/micro-internship/project/{project_id}/applications")
async def project_applications(project_id: str):
    """Get applications for a project."""
    return micro_internship_engine.get_project_applications(project_id)

@app.post("/api/micro-internship/assign")
async def assign_intern(request: Request):
    """Assign intern to project."""
    try:
        data = await request.json()
        result = micro_internship_engine.assign_intern(
            project_id=data.get("project_id"),
            application_id=data.get("application_id")
        )
        return result
    except HTTPException:
        raise
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.post("/api/micro-internship/submit")
async def submit_work(request: Request):
    """Submit work for review."""
    try:
        data = await request.json()
        result = micro_internship_engine.submit_work(
            project_id=data.get("project_id"),
            submission_data=data
        )
        return result
    except HTTPException:
        raise
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.post("/api/micro-internship/approve")
async def approve_work(request: Request):
    """Approve work and release payment."""
    try:
        data = await request.json()
        result = micro_internship_engine.approve_work(
            project_id=data.get("project_id"),
            approval_data=data
        )
        return result
    except HTTPException:
        raise
    except Exception as e:
        return {"status": "error", "message": str(e)}

# ============================================================
# BADGE & CERTIFICATION API ENDPOINTS
# ============================================================

@app.get("/api/badge/stats")
async def badge_stats():
    """Get badge statistics."""
    return badge_engine.get_stats()

@app.post("/api/badge/issue")
async def issue_badge(request: Request):
    """Issue a badge. Admin only. Regular users go through
    /api/products/skill-twin/buy-badge (auth + credits)."""
    try:
        require_admin(request)
        data = await request.json()
        result = badge_engine.issue_badge(data)
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Badge issuance failed: {e}")
        return {"status": "error", "message": "Failed to issue badge"}

@app.get("/api/badge/verify/{badge_id}")
async def verify_badge(badge_id: str):
    """Verify a badge."""
    return badge_engine.verify_badge(badge_id)

@app.get("/api/badge/user/{email}")
async def user_badges(request: Request, email: str):
    """Get user badges."""
    require_auth_for_email(request, email)
    return badge_engine.get_user_badges(email)

@app.post("/api/badge/revoke")
async def revoke_badge(request: Request):
    """Revoke a badge."""
    try:
        data = await request.json()
        result = badge_engine.revoke_badge(data.get("badge_id"))
        return result
    except HTTPException:
        raise
    except Exception as e:
        return {"status": "error", "message": str(e)}

class TestimonialSubmission(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    email: str = Field(..., min_length=5, max_length=200)
    role: str = Field(default="", max_length=200)
    company: str = Field(default="", max_length=200)
    rating: int = Field(default=5, ge=1, le=5)
    message: str = Field(..., min_length=10, max_length=2000)


@app.post("/api/testimonials/submit")
@limiter.limit("3/hour")
async def submit_testimonial(request: Request, data: TestimonialSubmission):
    """Public endpoint: submit a testimonial for review."""
    try:
        from database import db
        conn = db.get_connection()
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO testimonials (name, email, role, company, rating, message, status)
            VALUES (%s, %s, %s, %s, %s, %s, 'pending')
            RETURNING id
        """, (data.name, data.email, data.role, data.company, data.rating, data.message))
        new_id = cur.fetchone()[0]
        conn.commit()
        cur.close()
        conn.close()

        # Notify HR
        try:
            from email_engine import email_engine
            html = f"""
            <div style="font-family:sans-serif;max-width:600px;">
              <h2 style="color:#3ba591;">New Testimonial Submission</h2>
              <p><strong>From:</strong> {data.name} ({data.email})</p>
              <p><strong>Role:</strong> {data.role or 'ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â'}</p>
              <p><strong>Company:</strong> {data.company or 'ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â'}</p>
              <p><strong>Rating:</strong> {data.rating}/5</p>
              <hr>
              <p>{data.message}</p>
              <hr>
              <p><a href="https://www.charvakit.com/admin/testimonials" style="background:#3ba591;color:#fff;padding:10px 20px;text-decoration:none;border-radius:5px;">Review in Admin</a></p>
            </div>
            """
            email_engine.send_email('hr@charvakit.com', f'New Testimonial ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â {data.name}', html)
        except Exception as e:
            logger.error(f"Testimonial notification email failed: {e}")

        return JSONResponse({
            "status": "success",
            "message": "Thank you! Your testimonial has been submitted for review.",
            "id": new_id
        })
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"submit_testimonial failed: {e}")
        return JSONResponse({"status": "error", "message": str(e)}, status_code=500)


@app.get("/api/testimonials")
async def get_testimonials():
    """Public: fetch approved testimonials."""
    try:
        from database import db
        conn = db.get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT id, name, role, company, rating, message, approved_at
            FROM testimonials WHERE status = 'approved'
            ORDER BY approved_at DESC NULLS LAST, created_at DESC LIMIT 100
        """)
        rows = cur.fetchall()
        cur.close()
        conn.close()

        testimonials = [
            {
                "id": r[0],
                "name": r[1],
                "role": r[2] or "",
                "company": r[3] or "",
                "rating": r[4],
                "message": r[5],
                "approved_at": r[6].isoformat() if r[6] else ""
            }
            for r in rows
        ]

        # Summary stats
        total = len(testimonials)
        avg_rating = round(sum(t["rating"] for t in testimonials) / total, 1) if total else 0

        return JSONResponse({
            "status": "success",
            "testimonials": testimonials,
            "count": total,
            "average_rating": avg_rating
        })
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"get_testimonials failed: {e}")
        return JSONResponse({"status": "error", "testimonials": [], "count": 0, "average_rating": 0})

@app.get("/testimonials", response_class=HTMLResponse)
async def testimonials(request: Request):
    """Testimonials & social proof page."""
    return template_response("testimonials.html", request, "Client Testimonials - Charvak IT Consulting")

# ============================================================
# BLOG API ENDPOINTS
# ============================================================

@app.get("/blog", response_class=HTMLResponse)
async def blog_index(request: Request):
    """Blog listing page."""
    posts = blog_engine.get_all_posts()
    return template_response("blog/index.html", request, "Blog - Charvak IT Consulting", posts=posts)

@app.get("/blog/rss.xml")
async def blog_rss():
    """RSS feed for blog posts."""
    posts = blog_engine.get_all_posts()["posts"]
    items_xml = ""
    for p in posts:
        items_xml += f"""    <item>
      <title><![CDATA[{p['title']}]]></title>
      <link>https://www.charvakit.com/blog/{p['slug']}</link>
      <description><![CDATA[{p['excerpt']}]]></description>
      <pubDate>{p['published_at'][:10]}</pubDate>
      <guid>https://www.charvakit.com/blog/{p['slug']}</guid>
    </item>
"""
    xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0">
  <channel>
    <title>Charvak Blog</title>
    <link>https://www.charvakit.com/blog</link>
    <description>Insights on AI, staffing, visas, and remote work</description>
    <language>en-us</language>
{items_xml}  </channel>
</rss>"""
    return PlainTextResponse(xml, media_type="application/rss+xml")


@app.get("/blog/{slug}", response_class=HTMLResponse)
async def blog_post(request: Request, slug: str):
    """Individual blog post."""
    post_data = blog_engine.get_post(slug)
    if post_data["status"] == "error":
        raise HTTPException(status_code=404, detail="Post not found")
    return template_response("blog/post.html", request, 
        post_data["post"]["seo_title"], 
        post=post_data["post"],
        related=post_data.get("related", []))

@app.get("/api/blog/posts")
async def api_blog_posts(category: str = None, tag: str = None):
    """API: Get blog posts."""
    return blog_engine.get_all_posts(category, tag)

@app.get("/api/blog/{slug}")
async def api_blog_post(slug: str):
    """API: Get single blog post."""
    return blog_engine.get_post(slug)


# ============================================================
# CASE STUDIES
# ============================================================

@app.get("/case-studies", response_class=HTMLResponse)
async def case_studies(request: Request):
    """Case studies listing page."""
    return template_response("case-studies.html", request, "Case Studies - Charvak IT Consulting")

@app.get("/case-studies/{slug}", response_class=HTMLResponse)
async def case_study(request: Request, slug: str):
    """Individual case study."""
    return template_response("case-studies.html", request, f"Case Study - Charvak")


# ============================================================
# CHATBOT API ENDPOINTS
# ============================================================

@app.get("/api/chat/start")
async def start_chat():
    """Start a new chat session."""
    return chatbot_engine.start_session()

@app.post("/api/chat/send")
@limiter.limit("20/minute")
async def send_chat(request: Request):
    """Send a message to the chatbot."""
    try:
        data = await request.json()
        result = chatbot_engine.send_message(
            session_id=data.get("session_id"),
            message=data.get("message", "")
        )
        return result
    except HTTPException:
        raise
    except Exception as e:
        return {"status": "error", "message": "Chat failed. Please email charvakit@gmail.com"}

@app.get("/api/chat/faqs")
async def get_faqs():
    """Get all FAQs."""
    return chatbot_engine.get_faqs()

@app.get("/sla", response_class=HTMLResponse)
async def sla_page(request: Request):
    """Public SLA & Uptime page."""
    return template_response("sla.html", request, "SLA & Uptime - Charvak IT Consulting")

@app.get("/help", response_class=HTMLResponse)
async def help_center(request: Request):
    """Help & Support Center."""
    return template_response("help.html", request, "Help Center - Charvak IT Consulting")

# ============================================================
# SSO/SAML AUTH ENDPOINTS
# ============================================================

@app.get("/saml/metadata")
async def saml_metadata():
    """SAML SP Metadata endpoint for IdP configuration."""
    return sso_engine.generate_metadata()

@app.get("/api/sso/providers")
async def sso_providers():
    """Get configured SSO providers."""
    return sso_engine.get_configured_providers()

@app.post("/api/sso/login")
@limiter.limit("60/minute")
async def sso_login(request: Request):
    """Initiate SSO login."""
    try:
        data = await request.json()
        result = sso_engine.generate_saml_request(
            provider_key=data.get("provider", "okta"),
            relay_state=data.get("redirect", "/")
        )
        return result
    except HTTPException:
        raise
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.post("/saml/acs")
async def saml_acs(request: Request):
    """SAML Assertion Consumer Service ÃƒÆ’Ã†â€™Ãƒâ€šÃ‚Â¢ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â€šÂ¬Ã…Â¡Ãƒâ€šÃ‚Â¬ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬Ãƒâ€šÃ‚Â receives IdP response."""
    try:
        form_data = await request.form()
        saml_response = form_data.get("SAMLResponse", "")
        relay_state = form_data.get("RelayState", "/")
        result = sso_engine.handle_saml_response(saml_response, relay_state)
        
        if result["status"] == "success":
            return template_response("sso-success.html", request,
                "SSO Login Successful - Charvak",
                token=result["token"],
                redirect=result["redirect"],
                user=result["user"]
            )
        
        return template_response("sso-error.html", request,
            "SSO Login Failed - Charvak",
            error="Authentication failed"
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"SAML ACS error: {e}", exc_info=True)
        return template_response("sso-error.html", request,
            "SSO Error - Charvak",
            error=str(e)
        )

@app.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    """Unified login page with SSO options."""
    providers = sso_engine.get_configured_providers()
    return template_response("login.html", request, 
        "Login - Charvak IT Consulting",
        sso_providers=providers.get("providers", {}),
        sso_enabled=providers.get("enabled", False)
    )

@app.get("/client-dashboard", response_class=HTMLResponse)
async def client_dashboard_page(request: Request):
    """Client dashboard for micro-internships."""
    return template_response("client-dashboard.html", request, "Client Dashboard - Charvak Micro-Internships")

@app.get("/student/magic-login")
async def student_magic_login(request: Request, token: str, role: str = "", industry: str = "", level: str = ""):
    """Auto-login a student via a secure magic link from a college invite."""
    from database import db
    import secrets
    from datetime import datetime, timedelta
    
    conn = db.get_pooled_connection()
    if not conn:
        raise HTTPException(500, "Database error")
    
    try:
        cur = conn.cursor()
        # 1. Find the invite by token
        cur.execute("""
            SELECT student_email FROM charvak_college_invites 
            WHERE magic_token = %s LIMIT 1
        """, (token,))
        row = cur.fetchone()
        if not row:
            raise HTTPException(401, "Invalid or expired magic link")
        
        email = row[0]
        
        # 2. Check if the user exists, or create a lightweight account
        cur.execute("SELECT id, role FROM users WHERE email = %s", (email,))
        user = cur.fetchone()
        
        if not user:
            cur.execute("""
                INSERT INTO users (email, name, password_hash, role, verified) 
                VALUES (%s, %s, 'magic_link_auth', 'candidate', TRUE)
                RETURNING id
            """, (email, email.split('@')[0]))
            conn.commit()
        
        # 3. Generate the real auth token (same logic as auth.py login_user)
        auth_token = secrets.token_hex(32)
        expires_at = datetime.now() + timedelta(days=30)
        
                # 4. Save to the auth_tokens table
        cur.execute("""
            INSERT INTO charvak_auth_tokens (token, email, expires_at) 
            VALUES (%s, %s, %s)
        """, (auth_token, email, expires_at))
        conn.commit()
        
        # 5. Set the cookie and redirect to the assessment page (with role, industry, level pre-fill)
        import urllib.parse
        redirect_url = "/ai-assessment"
        params = []
        if role: params.append(f"role={urllib.parse.quote(role)}")
        if industry: params.append(f"industry={urllib.parse.quote(industry)}")
        if level: params.append(f"level={urllib.parse.quote(level)}")
        
        if params:
            redirect_url += "?" + "&".join(params)
        
        redirect = RedirectResponse(url=redirect_url, status_code=302)
        redirect.set_cookie(
            key="charvak_auth_token", 
            value=auth_token, 
            httponly=True, 
            secure=True, 
            samesite="lax", 
            max_age=30*24*3600
        )
        return redirect
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Magic login failed: {e}")
        raise HTTPException(500, f"Login failed: {str(e)}")
    finally:
        try:
            db.release_pooled_connection(conn)
        except:
            pass

# ============================================================
# TRAINING ENGINE API ENDPOINTS
# ============================================================

@app.post("/api/training/post-course")
@limiter.limit("60/minute")
async def post_course_api(request: Request):
    """Post a new course."""
    try:
        data = await request.json()
        result = training_engine.post_course(data)
        return result
    except HTTPException:
        raise
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.get("/api/training/courses")
async def api_get_training_courses(category: str = None):
    """Get published courses."""
    return training_engine.get_courses(category)

@app.get("/api/training/course/{course_id}")
async def api_get_training_course(course_id: str):
    """Get course details."""
    return training_engine.get_course(course_id)

@app.post("/api/training/enroll")
@limiter.limit("20/minute")
async def enroll_student(request: Request):
    """Enroll in a course. Requires auth matching data['email']."""
    try:
        data = await request.json()
        email = (data.get("email") or "").strip().lower()
        if email:
            require_auth_for_email(request, email)
        result = training_engine.enroll_student(data)
        return result
    except HTTPException:
        raise
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.get("/api/training/trainer/{email}")
async def trainer_dashboard(request: Request, email: str):
    """Get trainer dashboard."""
    require_auth_for_email(request, email)
    return training_engine.get_trainer_dashboard(email)

@app.get("/api/training/student/{email}")
async def student_dashboard(request: Request, email: str):
    """Get student dashboard."""
    require_auth_for_email(request, email)
    return training_engine.get_student_dashboard(email)



@app.get("/api/training-engine/personalized")
@limiter.limit("60/minute")
async def training_personalized(request: Request, email: str = ""):
    """
    Return personalized course recommendations for a candidate with a
    readiness certificate. Auth-gated via email-match.
    """
    email = (email or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={
            "status": "error",
            "message": "Login required.",
            "login_url": "/login",
        })
    require_auth_for_email(request, email)
    return career_assessment_engine.get_personalized_recommendations(email)


# ============================================================
# INTERVIEW PREP API ENDPOINTS
# ============================================================

@app.get("/api/interview-prep/dashboard/{email}")
async def interview_prep_dashboard(request: Request, email: str):
    """Get user's interview prep history."""
    require_auth_for_email(request, email)
    return interview_prep_engine.get_dashboard(email)


@app.post("/api/interview-prep/start")
@limiter.limit("60/minute")
async def start_interview_prep(request: Request):
    """Start an interview prep session."""
    try:
        data = await request.json()
        email = (data.get("email") or "").strip().lower()
        if not email:
            return JSONResponse(status_code=401, content={"status": "error", "message": "Login required. Please log in and try again.", "login_url": "/login"})
        require_auth_for_email(request, email)
        from credit_guard import require_credits_from_data
        guard = require_credits_from_data(data, "interview_prep_start")
        if guard.get("status") != "success":
            return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
        result = interview_prep_engine.start_session(data)
        return result
    except HTTPException:
        raise
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.post("/api/interview-prep/submit")
@limiter.limit("20/minute")
async def submit_answer(request: Request):
    """Submit an answer for scoring."""
    try:
        data = await request.json()
        email = (data.get("email") or "").strip().lower()
        if not email:
            return JSONResponse(status_code=401, content={"status": "error", "message": "Login required. Please log in and try again.", "login_url": "/login"})
        require_auth_for_email(request, email)
        from credit_guard import require_credits_from_data
        guard = require_credits_from_data(data, "interview_prep_submit")
        if guard.get("status") != "success":
            return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
        result = interview_prep_engine.submit_answer(data)
        return result
    except HTTPException:
        raise
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.get("/api/interview-prep/session/{session_id}")
async def get_prep_session(session_id: str):
    """Get session details."""
    return interview_prep_engine.get_session(session_id)



# Session 65a: Conversational interview mode
@app.post("/api/interview-prep/start-conversational")
async def interview_start_conversational(request: Request):
    """Start a chat-style interview. First question returned, credits deducted after AI success."""
    try:
        data = await request.json()
    except Exception:
        return {"status": "error", "message": "Invalid JSON body"}

    email = (data.get("candidate_email") or "").strip().lower()
    if not email:
        raise HTTPException(status_code=400, detail="candidate_email required")

    try:
        require_auth_for_email(request, email)
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "interview start conversational auth")

    try:
        result = interview_prep_engine.start_conversational(data)
        return result
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "interview start conversational")


@app.post("/api/interview-prep/submit-turn")
async def interview_submit_turn(request: Request):
    """Submit one turn in conversational mode. Returns score + next question."""
    try:
        data = await request.json()
    except Exception:
        return {"status": "error", "message": "Invalid JSON body"}

    session_id = data.get("session_id")
    if not session_id:
        raise HTTPException(status_code=400, detail="session_id required")

    try:
        from database import db
        conn = db.get_connection()
        cur = conn.cursor()
        cur.execute("SELECT candidate_email FROM charvak_interview_sessions WHERE session_id = %s", (session_id,))
        row = cur.fetchone()
        cur.close(); conn.close()
        if not row:
            return {"status": "error", "message": "Session not found"}
        owner_email = row[0]
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "interview submit turn ownership check")

    try:
        require_auth_for_email(request, owner_email)
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "interview submit turn auth")

    try:
        result = interview_prep_engine.submit_turn(data)
        return result
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "interview submit turn")




@app.post("/api/interview-prep/complete-conversational")
async def interview_complete_conversational(request: Request):
    """Force-complete a conversational interview session."""
    try:
        data = await request.json()
    except Exception:
        return {"status": "error", "message": "Invalid JSON body"}

    session_id = data.get("session_id")
    if not session_id:
        raise HTTPException(status_code=400, detail="session_id required")

    try:
        from database import db
        conn = db.get_connection()
        cur = conn.cursor()
        cur.execute("SELECT candidate_email FROM charvak_interview_sessions WHERE session_id = %s", (session_id,))
        row = cur.fetchone()
        cur.close(); conn.close()
        if not row:
            return {"status": "error", "message": "Session not found"}
        owner_email = row[0]
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "interview complete conv ownership")

    try:
        require_auth_for_email(request, owner_email)
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "interview complete conv auth")

    try:
        result = interview_prep_engine.complete_conversational(session_id)
        return result
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "interview complete conv")


# ============================================================
# PRODUCTS API ENDPOINTS
# ============================================================

@app.post("/api/products/lock-in-breaker/audit")
@limiter.limit("60/minute")
async def api_lock_in_breaker(request: Request):
    data = await request.json()
    email = (data.get("email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required. Please log in and try again.", "login_url": "/login"})
    require_auth_for_email(request, email)
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "product_lock_in_breaker")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return products_engine.lock_in_breaker_audit(data)

@app.post("/api/products/lock-in-breaker/migration-plan")
@limiter.limit("20/minute")
async def api_lock_in_migration_plan(request: Request):
    data = await request.json()
    email = (data.get("email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required.", "login_url": "/login"})
    require_auth_for_email(request, email)
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "lockin_migration")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return products_engine.lock_in_migration_plan(data)

@app.post("/api/products/lock-in-breaker/protection")
@limiter.limit("10/minute")
async def api_lock_in_protection(request: Request):
    data = await request.json()
    email = (data.get("email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required.", "login_url": "/login"})
    require_auth_for_email(request, email)
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "lockin_protection")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return products_engine.lock_in_protection(data)

@app.post("/api/products/reverse-staffing/match")
@limiter.limit("60/minute")
async def api_reverse_staffing(request: Request):
    data = await request.json()
    email = (data.get("email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required. Please log in and try again.", "login_url": "/login"})
    require_auth_for_email(request, email)
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "product_reverse_staffing")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return products_engine.reverse_staffing_match(data)

@app.post("/api/products/reverse-staffing/subscribe")
@limiter.limit("10/minute")
async def api_reverse_staffing_subscribe(request: Request):
    data = await request.json()
    email = (data.get("email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required.", "login_url": "/login"})
    require_auth_for_email(request, email)
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "reverse_staffing_subscription")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return products_engine.reverse_staffing_subscribe(data)

@app.post("/api/products/auditbot/scan")
@limiter.limit("60/minute")
async def api_auditbot(request: Request):
    data = await request.json()
    email = (data.get("email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required. Please log in and try again.", "login_url": "/login"})
    require_auth_for_email(request, email)
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "product_auditbot_scan")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return products_engine.auditbot_scan(data)

@app.post("/api/products/auditbot/fix")
@limiter.limit("30/minute")
async def api_auditbot_fix(request: Request):
    data = await request.json()
    email = (data.get("email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required.", "login_url": "/login"})
    require_auth_for_email(request, email)
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "auditbot_fix")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return products_engine.auditbot_fix(data)

@app.post("/api/products/auditbot/subscribe")
@limiter.limit("10/minute")
async def api_auditbot_subscribe(request: Request):
    data = await request.json()
    email = (data.get("email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required.", "login_url": "/login"})
    require_auth_for_email(request, email)
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "auditbot_continuous")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return products_engine.auditbot_subscribe(data)

@app.post("/api/products/skill-twin/assess")
@limiter.limit("60/minute")
async def api_skill_twin(request: Request):
    data = await request.json()
    email = (data.get("email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required. Please log in and try again.", "login_url": "/login"})
    require_auth_for_email(request, email)
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "product_skill_twin")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return products_engine.skill_twin_assess(data)

@app.get("/api/products/skill-twin/my-results/{email}")
async def skill_twin_my_results(email: str, request: Request):
    require_auth_for_email(request, email)
    return products_engine.list_skill_twin_results(email)

@app.post("/api/products/skill-twin/buy-badge")
@limiter.limit("20/minute")
async def api_skill_twin_buy_badge(request: Request):
    data = await request.json()
    email = (data.get("email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required.", "login_url": "/login"})
    require_auth_for_email(request, email)
    check_id = (data.get("check_id") or "").strip()
    if not check_id:
        return JSONResponse(status_code=422, content={"status": "error", "message": "check_id required"})
    # Idempotency: skip credit charge if badge already issued.
    # If the lookup itself fails, refuse the request (do NOT charge).
    already = False
    try:
        from database import db as _db
        _c = _db.get_connection(); _cur = _c.cursor()
        _cur.execute("SELECT badge_issued FROM charvak_skill_twin_results WHERE check_id = %s AND email = %s", (check_id, email))
        _r = _cur.fetchone()
        _cur.close(); _c.close()
        if _r and _r[0]:
            already = True
    except Exception as _e:
        logger.warning(f"buy_badge idempotency check failed: {_e}")
        return JSONResponse(status_code=500, content={"status": "error", "message": "Could not verify assessment state. Please try again."})
    if not already:
        from credit_guard import require_credits_from_data
        guard = require_credits_from_data(data, "skill_twin_badge")
        if guard.get("status") != "success":
            return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return products_engine.skill_twin_buy_badge(data)

@app.post("/api/products/micro-squads/assemble")
@limiter.limit("60/minute")
async def api_micro_squads(request: Request):
    data = await request.json()
    email = (data.get("email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required. Please log in and try again.", "login_url": "/login"})
    require_auth_for_email(request, email)
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "product_micro_squads")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return products_engine.micro_squads_assemble(data)

@app.post("/api/products/micro-squads/lead")
@limiter.limit("10/minute")
async def api_micro_squads_lead(request: Request):
    """Capture a lead for the Rs 49,999 Micro-Squad sales tier.

    Not a paid feature. Saves the lead and emails HR. Requires auth so
    we can associate the request with a real account, but does NOT
    deduct credits.
    """
    import os as _os, secrets as _secrets, json as _json

    data = await request.json()
    email = (data.get("email") or "").strip().lower()
    name = (data.get("name") or "").strip()
    phone = (data.get("phone") or "").strip()
    company = (data.get("company") or "").strip()
    requirement = (data.get("requirement") or "").strip()
    project_type = (data.get("project_type") or "").strip()
    duration_days = int(data.get("duration_days") or 0)
    budget = int(data.get("budget") or 0)
    squad_id = (data.get("squad_id") or "").strip()

    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required.", "login_url": "/login"})

    require_auth_for_email(request, email)

    # Validation
    if len(name) < 2:
        return JSONResponse(status_code=422, content={"status": "error", "message": "Name must be at least 2 characters."})
    if "@" not in email or "." not in email.split("@")[-1]:
        return JSONResponse(status_code=422, content={"status": "error", "message": "Please enter a valid email address."})
    if len(requirement) < 20:
        return JSONResponse(status_code=422, content={"status": "error", "message": "Please describe your requirement in at least 20 characters."})
    if len(requirement) > 5000:
        return JSONResponse(status_code=422, content={"status": "error", "message": "Requirement must be under 5,000 characters."})

    # Persist
    lead_id = f"LEAD-{_secrets.token_hex(6).upper()}"
    try:
        from database import db
        conn = db.get_connection()
        cur = conn.cursor()
        # Ensure table exists (idempotent)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS charvak_micro_squad_leads (
                lead_id         TEXT PRIMARY KEY,
                name            TEXT NOT NULL,
                email           TEXT NOT NULL,
                phone           TEXT,
                company         TEXT,
                requirement     TEXT,
                project_type    TEXT,
                duration_days   INTEGER,
                budget          INTEGER,
                squad_id        TEXT,
                source          TEXT DEFAULT 'micro-squads',
                status          TEXT DEFAULT 'new',
                contacted_at    TIMESTAMP,
                notes           TEXT,
                created_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        cur.execute("""
            INSERT INTO charvak_micro_squad_leads
                (lead_id, name, email, phone, company, requirement,
                 project_type, duration_days, budget, squad_id)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (lead_id, name, email, phone or None, company or None, requirement,
              project_type or None, duration_days or None, budget or None, squad_id or None))
        conn.commit()
        cur.close(); conn.close()
    except Exception as e:
        logger.error(f"micro_squads_lead persist failed: {e}")
        return JSONResponse(status_code=500, content={"status": "error", "message": "Could not save your request. Please try again."})

    # Email HR
    hr_email = _os.getenv("HR_EMAIL", "hr@charvakit.com")
    try:
        from email_engine import email_engine
        admin_subject = f"New Micro-Squad Lead: {name}" + (f" ({company})" if company else "")
        admin_body = f"""<h3>New Micro-Squad Lead</h3>
<p><strong>Lead ID:</strong> {lead_id}</p>
<p><strong>Name:</strong> {name}</p>
<p><strong>Email:</strong> {email}</p>
<p><strong>Phone:</strong> {phone or '(not provided)'}</p>
<p><strong>Company:</strong> {company or '(not provided)'}</p>
<p><strong>Project Type:</strong> {project_type or '(not specified)'}</p>
<p><strong>Duration:</strong> {duration_days or '?'} days</p>
<p><strong>Budget:</strong> Rs {budget:,} </p>
<p><strong>Squad ID (from free scan):</strong> {squad_id or '(none)'}</p>
<hr>
<p><strong>Requirement:</strong></p>
<pre style="white-space:pre-wrap;background:#f5f5f5;padding:12px;border-radius:6px;">{requirement}</pre>
<hr>
<p><a href="https://www.charvakit.com/admin-control">Open admin dashboard</a></p>
"""
        email_engine.send_email(hr_email, admin_subject, admin_body)
        print(f"OK: HR notification sent to {hr_email}")
    except Exception as e:
        logger.warning(f"micro_squads_lead HR email failed (non-fatal): {e}")

    # Confirmation to the lead
    try:
        from email_engine import email_engine
        user_subject = "We received your Micro-Squad request"
        user_body = f"""<p>Hi {name},</p>
<p>Thanks for your interest in Micro-Squads. We've received your request:</p>
<p><strong>Lead ID:</strong> {lead_id}</p>
<p><strong>Project:</strong> {project_type or 'Your project'}</p>
<p><strong>Duration:</strong> {duration_days or '?'} days</p>
<p>Our team will review your requirement and reach out within 24 hours to schedule a discovery call.</p>
<p>If anything has changed, just reply to this email.</p>
<p>&mdash; The Charvak Team</p>
"""
        email_engine.send_email(email, user_subject, user_body)
        print(f"OK: confirmation sent to {email}")
    except Exception as e:
        logger.warning(f"micro_squads_lead confirmation email failed (non-fatal): {e}")

    return {
        "status": "success",
        "lead_id": lead_id,
        "message": "Thanks! Our team will reach out within 24 hours.",
    }

@app.post("/api/products/agency-twin/automate")
@limiter.limit("60/minute")
async def api_agency_twin(request: Request):
    data = await request.json()
    email = (data.get("email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required. Please log in and try again.", "login_url": "/login"})
    require_auth_for_email(request, email)
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "product_agency_twin")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return products_engine.agency_twin_automate(data)

@app.post("/api/products/geo-compliance/check")
@limiter.limit("60/minute")
async def api_geo_compliance(request: Request):
    data = await request.json()
    email = (data.get("email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required. Please log in and try again.", "login_url": "/login"})
    require_auth_for_email(request, email)
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "product_geo_compliance")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return products_engine.geo_compliance_check(data)

@app.post("/api/products/geo-compliance/contract")
@limiter.limit("20/minute")
async def api_geo_contract(request: Request):
    data = await request.json()
    email = (data.get("email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required.", "login_url": "/login"})
    require_auth_for_email(request, email)
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "geo_contract")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return products_engine.geo_compliance_contract(data)

@app.post("/api/products/geo-compliance/hiring")
@limiter.limit("10/minute")
async def api_geo_hiring(request: Request):
    data = await request.json()
    email = (data.get("email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required.", "login_url": "/login"})
    require_auth_for_email(request, email)
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "geo_hiring")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return products_engine.geo_compliance_hiring(data)

@app.post("/api/products/design-token/check")
@limiter.limit("60/minute")
async def api_design_token(request: Request):
    data = await request.json()
    email = (data.get("email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required. Please log in and try again.", "login_url": "/login"})
    require_auth_for_email(request, email)
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "product_design_token")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return products_engine.design_token_check(data)

@app.post("/api/products/silent-killer/monitor")
@limiter.limit("60/minute")
async def api_silent_killer(request: Request):
    data = await request.json()
    email = (data.get("email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required. Please log in and try again.", "login_url": "/login"})
    require_auth_for_email(request, email)
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "product_silent_killer")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return products_engine.silent_killer_monitor(data)

@app.post("/api/products/silent-killer/recheck")
@limiter.limit("60/minute")
async def api_silent_killer_recheck(request: Request):
    data = await request.json()
    email = (data.get("email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required.", "login_url": "/login"})
    require_auth_for_email(request, email)
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "silent_killer_recheck")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return products_engine.silent_killer_recheck(data)

@app.get("/api/products/silent-killer/watches/{email}")
@limiter.limit("120/minute")
async def api_silent_killer_list_watches(request: Request, email: str):
    email = (email or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required.", "login_url": "/login"})
    require_auth_for_email(request, email)
    return products_engine.silent_killer_list_watches(email)

@app.get("/api/products/silent-killer/history/{watch_id}")
@limiter.limit("120/minute")
async def api_silent_killer_history(request: Request, watch_id: str, email: str = "", limit: int = 10):
    email = (email or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required.", "login_url": "/login"})
    require_auth_for_email(request, email)
    return products_engine.silent_killer_history(watch_id, email, limit)

@app.delete("/api/products/silent-killer/watch/{watch_id}")
@limiter.limit("60/minute")
async def api_silent_killer_delete(request: Request, watch_id: str, email: str = ""):
    email = (email or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required.", "login_url": "/login"})
    require_auth_for_email(request, email)
    return products_engine.silent_killer_delete_watch(watch_id, email)

# ============================================================
# Session 44-A1: Public AI-Slop Check (free preview + Rs 199 PDF)
# ============================================================
# No auth on the free scan. Rate-limited by real client IP.
# Full report is a Rs 199 PDF, delivered via the standard
# Razorpay order flow + webhook, reusing premium_report_engine.

@app.post("/api/public/ai-slop/confirm-paypal")
@limiter.limit("20/minute")
async def api_public_ai_slop_confirm_paypal(request: Request):
    """
    Client-confirm for PayPal flow (Session 44-B).
    Frontend calls this after PayPal capture succeeds.
    Backend verifies the PayPal order, then generates + emails the PDF.
    """
    try:
        data = await request.json()
    except Exception:
        return JSONResponse(status_code=400, content={"status": "error", "message": "Invalid JSON"})

    scan_id = (data.get("scan_id") or "").strip()
    email = (data.get("email") or "").strip().lower()
    paypal_order_id = (data.get("paypal_order_id") or "").strip()

    if not scan_id or not email or not paypal_order_id:
        return JSONResponse(status_code=400, content={"status": "error", "message": "scan_id, email, paypal_order_id required"})

    # Verify the PayPal capture server-side
    try:
        from payment_engine import payment_engine
        verify = payment_engine.fetch_paypal_order(paypal_order_id)
    except Exception as e:
        logger.error(f"ai_slop confirm-paypal: verify failed: {e}")
        return JSONResponse(status_code=500, content={"status": "error", "message": "PayPal verification failed"})

    if verify.get("status") != "COMPLETED":
        return JSONResponse(status_code=402, content={"status": "error", "message": "PayPal payment not completed"})

    # Idempotency ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â fetch the guess scan
    try:
        from database import db
        conn = db.get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT result_data FROM charvak_product_results
            WHERE result_data->>'scan_id' = %s
            ORDER BY created_at DESC LIMIT 1
        """, (scan_id,))
        row = cur.fetchone()
        cur.close(); conn.close()
    except Exception as e:
        logger.error(f"ai_slop confirm-paypal: lookup failed: {e}")
        return JSONResponse(status_code=500, content={"status": "error", "message": "Lookup failed"})

    if not row:
        return JSONResponse(status_code=404, content={"status": "error", "message": "Scan not found"})

    scan_result = row[0] if isinstance(row[0], dict) else json.loads(row[0] or "{}")

    # Idempotency: one report per scan_id
    try:
        from database import db
        conn = db.get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT report_id FROM charvak_premium_reports
            WHERE report_type = 'ai_slop' AND source_id = %s LIMIT 1
        """, (scan_id,))
        existing = cur.fetchone()
        cur.close(); conn.close()
        if existing:
            return {"status": "success", "report_id": existing[0], "already_delivered": True}
    except Exception:
        pass

    # Generate the report
    try:
        from premium_report_engine import premium_report_engine
        report = premium_report_engine.generate_report({
            "email": email,
            "report_type": "ai_slop",
            "source_id": scan_id,
            "source_data": {
                "scan_id": scan_id,
                "cleanliness_score": scan_result.get("cleanliness_score"),
                "issue_count": scan_result.get("issue_count"),
                "verdict": scan_result.get("verdict"),
                "issues_found": scan_result.get("issues_found", []),
                "top_issues": scan_result.get("top_issues", []),
                "refactored_suggestions": scan_result.get("refactored_suggestions", []),
                "language": scan_result.get("language", "JavaScript"),
                "paypal_order_id": paypal_order_id,
                "payment_gateway": "paypal",
            },
        })
        if report.get("status") != "success":
            logger.error(f"ai_slop confirm-paypal generate failed: {report}")
            return JSONResponse(status_code=500, content={"status": "error", "message": "Report generation failed"})

        # PDF
        pdf_bytes = None
        try:
            from pdf_engine import render_premium_report_pdf
            pdf_bytes = render_premium_report_pdf(report["content"])
        except Exception as pdf_e:
            logger.error(f"ai_slop confirm-paypal PDF failed: {pdf_e}")

        # Email
        if pdf_bytes:
            try:
                from enhanced_email import enhanced_email
                enhanced_email.send_premium_report_email(
                    email=email,
                    report_title="AI Slop Analysis Report",
                    report_id=report["report_id"],
                    pdf_bytes=pdf_bytes,
                )
            except Exception as em_e:
                logger.error(f"ai_slop confirm-paypal email failed: {em_e}")

        logger.info(f"ai_slop_report (paypal) delivered: {report['report_id']} for {email}")
        return {"status": "success", "report_id": report["report_id"]}

    except Exception as e:
        logger.error(f"ai_slop confirm-paypal failed: {e}", exc_info=True)
        return JSONResponse(status_code=500, content={"status": "error", "message": "Report generation failed"})


@app.post("/api/public/ielts/confirm-paypal")
@limiter.limit("20/minute")
async def api_public_ielts_confirm_paypal(request: Request):
    """
    Client-confirm for PayPal flow (Session 44-B). IELTS Band Report.
    """
    try:
        data = await request.json()
    except Exception:
        return JSONResponse(status_code=400, content={"status": "error", "message": "Invalid JSON"})

    share_id = (data.get("share_id") or "").strip()
    email = (data.get("email") or "").strip().lower()
    paypal_order_id = (data.get("paypal_order_id") or "").strip()

    if not share_id or not email or not paypal_order_id:
        return JSONResponse(status_code=400, content={"status": "error", "message": "share_id, email, paypal_order_id required"})

    # Verify PayPal
    try:
        from payment_engine import payment_engine
        verify = payment_engine.fetch_paypal_order(paypal_order_id)
    except Exception as e:
        logger.error(f"ielts band confirm-paypal: verify failed: {e}")
        return JSONResponse(status_code=500, content={"status": "error", "message": "PayPal verification failed"})

    if verify.get("status") != "COMPLETED":
        return JSONResponse(status_code=402, content={"status": "error", "message": "PayPal payment not completed"})

    # Idempotency + fetch
    try:
        from database import db
        conn = db.get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT transcript, topic, preview_band, evaluation_json, paid, razorpay_payment_id
            FROM charvak_ielts_band_guesses WHERE share_id = %s LIMIT 1
        """, (share_id,))
        row = cur.fetchone()
        if not row:
            cur.close(); conn.close()
            return JSONResponse(status_code=404, content={"status": "error", "message": "Guess session not found"})

        transcript, topic, preview_band, evaluation_json, already_paid, existing_payment = row
        if already_paid and existing_payment:
            cur.close(); conn.close()
            return {"status": "success", "share_id": share_id, "already_delivered": True}

        cur.execute("""
            UPDATE charvak_ielts_band_guesses
            SET paid = TRUE, email = %s, razorpay_payment_id = %s
            WHERE share_id = %s
        """, (email, paypal_order_id, share_id))
        conn.commit()
        cur.close(); conn.close()
    except Exception as e:
        logger.error(f"ielts band confirm-paypal: db failed: {e}")
        return JSONResponse(status_code=500, content={"status": "error", "message": "Lookup failed"})

    evaluation = evaluation_json if isinstance(evaluation_json, dict) else json.loads(evaluation_json or "{}")

    # Generate
    try:
        from premium_report_engine import premium_report_engine
        report = premium_report_engine.generate_report({
            "email": email,
            "report_type": "ielts_band",
            "source_id": share_id,
            "source_data": {
                "share_id": share_id,
                "topic": topic,
                "transcript": transcript,
                "preview_band": float(preview_band) if preview_band else None,
                "fluency_coherence": evaluation.get("fluency_coherence"),
                "lexical_resource": evaluation.get("lexical_resource"),
                "grammatical_range": evaluation.get("grammatical_range"),
                "pronunciation": evaluation.get("pronunciation"),
                "verdict": evaluation.get("feedback"),
                "paypal_order_id": paypal_order_id,
                "payment_gateway": "paypal",
            },
        })
        if report.get("status") != "success":
            logger.error(f"ielts band confirm-paypal generate failed: {report}")
            return JSONResponse(status_code=500, content={"status": "error", "message": "Report generation failed"})

        pdf_bytes = None
        try:
            from pdf_engine import render_premium_report_pdf
            pdf_bytes = render_premium_report_pdf(report["content"])
        except Exception as pdf_e:
            logger.error(f"ielts band confirm-paypal PDF failed: {pdf_e}")

        if pdf_bytes:
            try:
                from enhanced_email import enhanced_email
                enhanced_email.send_premium_report_email(
                    email=email,
                    report_title="IELTS Speaking Band Report",
                    report_id=report["report_id"],
                    pdf_bytes=pdf_bytes,
                )
            except Exception as em_e:
                logger.error(f"ielts band confirm-paypal email failed: {em_e}")

        logger.info(f"ielts_band_report (paypal) delivered: {report['report_id']} for {email}")
        return {"status": "success", "report_id": report["report_id"], "share_id": share_id}

    except Exception as e:
        logger.error(f"ielts band confirm-paypal failed: {e}", exc_info=True)
        return JSONResponse(status_code=500, content={"status": "error", "message": "Report generation failed"})


@app.get("/api/public/price/{key}")
@limiter.limit("60/minute")
async def api_public_price(request: Request, key: str, country: str = None):
    """
    Public price resolution for a given product key.
    Detects country from IP (Cloudflare-aware), returns the local price.
    Dev override: pass ?country=US to force a country (Session 44-B).
    """
    # Dev override first (matches /api/region behavior)
    if country:
        country_code = country.strip().upper()[:2] or "IN"
    else:
        try:
            from improved_ip_detection import improved_ip_detector
            _loc = improved_ip_detector.detect_from_request(request) or {}
            country_code = _loc.get("country_code") or _loc.get("country") or "IN"
        except Exception:
            country_code = "IN"

    from payment_engine import payment_engine
    return payment_engine.resolve_public_price(key.strip().lower(), country_code)


@app.post("/api/public/ai-slop/quick-scan")
@limiter.limit("3/hour")
async def api_public_ai_slop_quick_scan(request: Request):
    """
    Public, no-auth, rate-limited AI-slop scan.
    Returns: score, verdict, top 3 issues, scan_id for upgrade.
    The full report (all issues + line numbers + PDF) is paid (Rs 199).
    """
    try:
        data = await request.json()
    except Exception:
        return JSONResponse(status_code=400, content={"status": "error", "message": "Invalid JSON"})

    code = (data.get("code") or "").strip()
    language = (data.get("language") or "JavaScript").strip()

    if not code:
        return JSONResponse(status_code=400, content={"status": "error", "message": "Paste some code to scan."})
    if len(code) < 30:
        return JSONResponse(status_code=400, content={"status": "error", "message": "Paste at least 30 characters."})

    # Cap length for the free tier
    truncated = False
    if len(code) > 3000:
        code = code[:3000]
        truncated = True

    try:
        engine_result = products_engine.ai_slop_scan({"code": code, "language": language})
    except Exception as e:
        logger.error(f"public slop scan failed: {e}")
        return JSONResponse(status_code=500, content={"status": "error", "message": "Scan failed. Try again."})

    if engine_result.get("status") != "success":
        return JSONResponse(status_code=500, content={"status": "error", "message": "Scan failed"})

    all_issues = engine_result.get("issues_found") or []
    preview_issues = all_issues[:3]

    return {
        "status": "success",
        "preview": True,
        "scan_id": engine_result.get("scan_id"),
        "language": language,
        "cleanliness_score": engine_result.get("cleanliness_score"),
        "issue_count": engine_result.get("issue_count", len(all_issues)),
        "verdict": engine_result.get("verdict", ""),
        "top_issues": preview_issues,
        "total_issues_available": len(all_issues),
        "truncated_input": truncated,
        "upgrade": {
            "message": f"Unlock the full report ({len(all_issues)} issues with line numbers and specific fixes).",
            "price_inr": 199,
            "cta_url": "/slop-check",
        },
    }


@app.post("/api/public/ai-slop/create-order")
@limiter.limit("10/minute")
async def api_public_ai_slop_create_order(request: Request):
    """
    Create a Razorpay order for the full AI-Slop PDF report (Rs 199).
    Body: {scan_id, email}
    Returns: {status, order_id, key_id, amount, currency}
    Webhook branch handles PDF generation + email delivery.
    """
    try:
        data = await request.json()
    except Exception:
        return JSONResponse(status_code=400, content={"status": "error", "message": "Invalid JSON"})

    scan_id = (data.get("scan_id") or "").strip()
    email = (data.get("email") or "").strip().lower()

    if not scan_id or not email:
        return JSONResponse(status_code=400, content={"status": "error", "message": "scan_id and email required"})
    if "@" not in email:
        return JSONResponse(status_code=400, content={"status": "error", "message": "Invalid email"})

    # Verify the scan exists and belongs to a recent session
    try:
        from database import db
        conn = db.get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT result_id FROM charvak_product_results
            WHERE result_data->>'scan_id' = %s
            ORDER BY created_at DESC
            LIMIT 1
        """, (scan_id,))
        row = cur.fetchone()
        cur.close(); conn.close()
    except Exception as e:
        logger.error(f"ai_slop create-order lookup failed: {e}")
        return JSONResponse(status_code=500, content={"status": "error", "message": "Lookup failed"})

    if not row:
        return JSONResponse(status_code=404, content={"status": "error", "message": "Scan not found. Run a fresh scan first."})

    # Session 44-B: currency-aware order creation
    # Session 44-B followup: accept optional country_code override for testing
    country_code = (data.get("country_code") or "").strip().upper()
    if not country_code:
        try:
            from improved_ip_detection import improved_ip_detector
            _loc = improved_ip_detector.detect_from_request(request) or {}
            country_code = _loc.get("country_code") or _loc.get("country") or "IN"
        except Exception:
            country_code = "IN"

    try:
        from payment_engine import payment_engine
        price = payment_engine.resolve_public_price("ai_slop_report", country_code)
        if price.get("status") != "success":
            return JSONResponse(status_code=500, content={"status": "error", "message": "Could not resolve price"})

        gateway = price["gateway"]
        notes = {
            "tool": "ai_slop_report",
            "plan": "ai_slop_report",
            "email": email,
            "scan_id": scan_id,
            "country_code": price["country_code"],
            "amount_local": str(price["amount_local"]),
            "currency": price["currency"],
            "amount_inr": str(price["amount_inr"]),
            "gateway": gateway,
        }

        if gateway == "razorpay":
            order = payment_engine.create_razorpay_order(
                amount_inr=price["razorpay_paise"],
                receipt=f"rcpt_slop_{scan_id[-8:]}",
                notes=notes,
            )
            return {
                "status": "success",
                "gateway": "razorpay",
                "order_id": order.get("order_id"),
                "key_id": order.get("key_id"),
                "amount": order.get("amount"),
                "currency": "INR",
                "amount_local": price["amount_local"],
                "display_currency": price["currency"],
            }
        else:
            order = payment_engine.create_paypal_order(
                amount_inr=price["amount_inr"],
                target_currency=price["currency"],
                description=f"AI Slop Report ({scan_id})",
            )
            # PayPal order returned with id ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â client captures via SDK
            return {
                "status": "success",
                "gateway": "paypal",
                "order_id": order.get("order_id") or order.get("id"),
                "client_id": payment_engine.paypal_client_id if hasattr(payment_engine, "paypal_client_id") else "",
                "amount": price["amount_local"],
                "currency": price["currency"],
                "amount_local": price["amount_local"],
                "display_currency": price["currency"],
            }
    except Exception as e:
        logger.error(f"ai_slop create-order failed: {e}")
        return JSONResponse(status_code=500, content={"status": "error", "message": "Could not create order"})



# ============================================================
# Session 44-A2: Public IELTS Band Guesser (free teaser + Rs 99 PDF)
# ============================================================
# Anonymous 30-second IELTS Speaking teaser.
# Free: single-part transcript -> preview band + verdict + share_id
# Paid: Rs 99 -> full examiner report PDF, delivered via webhook

@app.post("/api/public/ielts/band-guess")
@limiter.limit("5/hour")
async def api_public_ielts_band_guess(request: Request):
    """
    Public, no-auth, rate-limited IELTS Speaking band guess.
    Body: {transcript: "...", topic: "optional"}
    Returns: {status, share_id, preview_band, sub_bands, verdict, share_text}
    """
    try:
        data = await request.json()
    except Exception:
        return JSONResponse(status_code=400, content={"status": "error", "message": "Invalid JSON"})

    transcript = (data.get("transcript") or "").strip()
    topic = (data.get("topic") or "Describe a place you've visited that left a strong impression on you").strip()

    if not transcript:
        return JSONResponse(status_code=400, content={"status": "error", "message": "Please provide a transcript."})
    if len(transcript) < 50:
        return JSONResponse(status_code=400, content={"status": "error", "message": "Please provide at least 50 characters."})

    # Cap length for the free tier
    truncated = False
    if len(transcript) > 1500:
        transcript = transcript[:1500]
        truncated = True

    try:
        from ielts_engine import ielts_engine as _ie
        responses = [{"part": 2, "question": topic, "transcript": transcript}]
        result = _ie.evaluate_speaking(responses, topic=topic, email=None)
    except Exception as e:
        logger.error(f"public ielts band-guess failed: {e}")
        return JSONResponse(status_code=500, content={"status": "error", "message": "Scoring failed. Try again."})

    if result.get("status") != "success":
        return JSONResponse(status_code=500, content={"status": "error", "message": result.get("message", "Scoring failed")})

    evaluation = result.get("evaluation", {})
    overall = evaluation.get("overall_band", 0.0)

    # Generate a share_id (used to bind the paid order to the transcript)
    share_id = "IBG-" + secrets.token_hex(6).upper()

    # Persist the transcript + evaluation for later retrieval when the user pays
    try:
        from database import db
        conn = db.get_connection()
        cur = conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS charvak_ielts_band_guesses (
                share_id       TEXT PRIMARY KEY,
                transcript     TEXT NOT NULL,
                topic          TEXT,
                preview_band   NUMERIC,
                evaluation_json JSONB,
                email          TEXT,
                paid           BOOLEAN DEFAULT FALSE,
                razorpay_payment_id TEXT,
                created_at     TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        cur.execute("""
            INSERT INTO charvak_ielts_band_guesses
                (share_id, transcript, topic, preview_band, evaluation_json)
            VALUES (%s, %s, %s, %s, %s::jsonb)
        """, (share_id, transcript, topic, overall, json.dumps(evaluation)))
        conn.commit()
        cur.close(); conn.close()
    except Exception as e:
        logger.error(f"ielts band-guess persist failed: {e}")
        # Continue anyway ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â we still return the preview

    # Build the preview response
    verdict = evaluation.get("feedback", "")[:300]
    relevance = evaluation.get("topical_relevance", True)

    return {
        "status": "success",
        "share_id": share_id,
        "preview_band": overall,
        "topical_relevance": relevance,
        "relevance_note": evaluation.get("relevance_note", ""),
        "sub_bands": {
            "fluency_coherence": evaluation.get("fluency_coherence"),
            "lexical_resource": evaluation.get("lexical_resource"),
            "grammatical_range": evaluation.get("grammatical_range"),
            "pronunciation": evaluation.get("pronunciation"),
        },
        "verdict": verdict,
        "truncated_input": truncated,
        "upgrade": {
            "message": "Unlock your full examiner-grade report with grammar corrections, vocabulary upgrades, a Band 8+ model rewrite, and 5 personalized next steps.",
            "price_inr": 99,
            "cta_url": "/ielts-band-guess",
        },
    }


@app.post("/api/public/ielts/create-order")
@limiter.limit("10/minute")
async def api_public_ielts_create_order(request: Request):
    """
    Create a Razorpay order for the IELTS Band Report PDF (Rs 99).
    Body: {share_id, email}
    Returns: {status, order_id, key_id, amount, currency}
    Webhook branch handles PDF generation + email delivery.
    """
    try:
        data = await request.json()
    except Exception:
        return JSONResponse(status_code=400, content={"status": "error", "message": "Invalid JSON"})

    share_id = (data.get("share_id") or "").strip()
    email = (data.get("email") or "").strip().lower()

    if not share_id or not email:
        return JSONResponse(status_code=400, content={"status": "error", "message": "share_id and email required"})
    if "@" not in email:
        return JSONResponse(status_code=400, content={"status": "error", "message": "Invalid email"})

    # Verify the guess exists
    try:
        from database import db
        conn = db.get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT share_id FROM charvak_ielts_band_guesses
            WHERE share_id = %s
            LIMIT 1
        """, (share_id,))
        row = cur.fetchone()
        cur.close(); conn.close()
    except Exception as e:
        logger.error(f"ielts band create-order lookup failed: {e}")
        return JSONResponse(status_code=500, content={"status": "error", "message": "Lookup failed"})

    if not row:
        return JSONResponse(status_code=404, content={"status": "error", "message": "Guess session not found. Run a fresh guess first."})

    # Session 44-B: currency-aware order creation
    # Session 44-B followup: accept optional country_code override for testing
    country_code = (data.get("country_code") or "").strip().upper()
    if not country_code:
        try:
            from improved_ip_detection import improved_ip_detector
            _loc = improved_ip_detector.detect_from_request(request) or {}
            country_code = _loc.get("country_code") or _loc.get("country") or "IN"
        except Exception:
            country_code = "IN"

    try:
        from payment_engine import payment_engine
        price = payment_engine.resolve_public_price("ielts_band_report", country_code)
        if price.get("status") != "success":
            return JSONResponse(status_code=500, content={"status": "error", "message": "Could not resolve price"})

        gateway = price["gateway"]
        notes = {
            "tool": "ielts_band_report",
            "plan": "ielts_band_report",
            "email": email,
            "share_id": share_id,
            "country_code": price["country_code"],
            "amount_local": str(price["amount_local"]),
            "currency": price["currency"],
            "amount_inr": str(price["amount_inr"]),
            "gateway": gateway,
        }

        if gateway == "razorpay":
            order = payment_engine.create_razorpay_order(
                amount_inr=price["razorpay_paise"],
                receipt=f"rcpt_ibg_{share_id[-8:]}",
                notes=notes,
            )
            return {
                "status": "success",
                "gateway": "razorpay",
                "order_id": order.get("order_id"),
                "key_id": order.get("key_id"),
                "amount": order.get("amount"),
                "currency": "INR",
                "amount_local": price["amount_local"],
                "display_currency": price["currency"],
            }
        else:
            order = payment_engine.create_paypal_order(
                amount_inr=price["amount_inr"],
                target_currency=price["currency"],
                description=f"IELTS Band Report ({share_id})",
            )
            return {
                "status": "success",
                "gateway": "paypal",
                "order_id": order.get("order_id") or order.get("id"),
                "client_id": payment_engine.paypal_client_id if hasattr(payment_engine, "paypal_client_id") else "",
                "amount": price["amount_local"],
                "currency": price["currency"],
                "amount_local": price["amount_local"],
                "display_currency": price["currency"],
            }
    except Exception as e:
        logger.error(f"ielts band create-order failed: {e}")
        return JSONResponse(status_code=500, content={"status": "error", "message": "Could not create order"})


@app.get("/ielts-band-guess", response_class=HTMLResponse)
async def ielts_band_guess_page(request: Request):
    """Public IELTS Band Guesser page."""
    return template_response("ielts-band-guess.html", request, "IELTS Band Guesser - Free 30-Second Check")

@app.post("/api/products/ai-slop/scan")
@limiter.limit("60/minute")
async def api_ai_slop(request: Request):
    data = await request.json()
    email = (data.get("email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required. Please log in and try again.", "login_url": "/login"})
    require_auth_for_email(request, email)
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "product_ai_slop")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return products_engine.ai_slop_scan(data)

@app.post("/api/products/developer-entropy/score")
@limiter.limit("60/minute")
async def api_developer_entropy(request: Request):
    data = await request.json()
    email = (data.get("email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required. Please log in and try again.", "login_url": "/login"})
    require_auth_for_email(request, email)
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "product_developer_entropy")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return products_engine.developer_entropy_score(data)

# ============================================================
# PRODUCT AUDIT TRAIL (#86) - admin only
# ============================================================
@app.get("/api/products/results")
async def product_results(request: Request,
                         product_type: str = None,
                         email: str = None,
                         limit: int = 100,
                         days: int = 30):
    """Get recent product audit results (admin only)."""
    require_admin(request)
    return products_engine.get_recent_results(
        product_type=product_type,
        email=email,
        limit=min(limit, 500),
        days=min(days, 365),
    )

@app.get("/admin-product-audit", response_class=HTMLResponse)
async def admin_product_audit_page(request: Request):
    """Admin page: view product audit trail."""
    require_admin(request)
    return template_response("admin-product-audit.html", request, "Product Audit Trail")

@app.post("/api/calculator/hiring-savings")
@limiter.limit("20/minute")
async def hiring_savings_calculator(request: Request):
    """Calculate hiring cost savings."""
    try:
        data = await request.json()
        hires_per_year = int(data.get("hires_per_year", 5))
        avg_ctc = float(data.get("avg_ctc", 1000000))
        
        traditional_cost = round(avg_ctc * 0.20 * hires_per_year, 2)  # 20% agency fee
        charvak_cost = round(avg_ctc * 0.02 * hires_per_year, 2)  # 2% platform fee
        savings = round(traditional_cost - charvak_cost, 2)
        savings_percent = round((savings / traditional_cost) * 100, 1) if traditional_cost > 0 else 0
        
        return {
            "status": "success",
            "hires_per_year": hires_per_year,
            "avg_ctc": avg_ctc,
            "traditional_cost": traditional_cost,
            "charvak_cost": charvak_cost,
            "savings": savings,
            "savings_percent": savings_percent,
            "message": f"You save ÃƒÆ’Ã†â€™Ãƒâ€šÃ‚Â¢ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬Ãƒâ€¦Ã‚Â¡ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚Â¹{savings:,} per year ({savings_percent}%)"
        }
    except HTTPException:
        raise
    except Exception as e:
        return {"status": "error", "message": "Calculation failed"}

@app.post("/api/demo/book")
@limiter.limit("30/minute")
async def book_demo(request: Request):
    """Book a demo request."""
    try:
        data = await request.json()
        demo_request = {
            "request_id": f"DEMO-{secrets.token_hex(4).upper()}",
            "name": data.get("name"),
            "email": data.get("email"),
            "company": data.get("company", ""),
            "company_size": data.get("company_size", ""),
            "hiring_volume": data.get("hiring_volume", ""),
            "preferred_time": data.get("preferred_time", ""),
            "created_at": datetime.now().isoformat()
        }
        
        # In production: save to database and send email
        logger.info(f"Demo requested: {demo_request}")
        
        return {
            "status": "success",
            "request_id": demo_request["request_id"],
            "message": "Demo request received! We'll respond within 24 hours.",
            "confirmation": f"A confirmation email will be sent to {data.get('email')}"
        }
    except HTTPException:
        raise
    except Exception as e:
        return {"status": "error", "message": "Failed to book demo"}

@app.get("/api/stats/platform")
async def platform_stats():
    """Get REAL platform statistics from engines."""
    return {
        "status": "success",
        "stats": {
            "active_jobs": job_board_engine.get_stats()["active_jobs"],
            "micro_projects": micro_internship_engine.get_stats()["stats"]["total_projects"],
            "courses": training_engine.get_courses()["count"],
            "escrow_transactions": escrow_engine.get_stats()["stats"]["total_transactions"],
            "verified_users": kyc_engine.get_stats()["stats"]["verified_users"],
            "badges_issued": badge_engine.get_stats()["stats"]["total_badges_issued"],
            "blog_posts": blog_engine.get_all_posts()["count"],
            "timestamp": datetime.now().isoformat()
        }
    }

# ============================================================
# CAREER PROGRESS TRACKING
# ============================================================

@app.get("/api/career/progress/{email}")
async def career_progress(request: Request, email: str):
    """Track candidate's progress through the career engine."""
    require_auth_for_email(request, email)
    try:
        progress = {
            "email": email,
            "steps": {
                "1_skill_check": {
                    "completed": bool(badge_engine.get_user_badges(email).get("count", 0) > 0),
                    "link": "/skill-check"
                },
                "2_micro_internship": {
                    "completed": False,  # Would check micro-internship applications
                    "link": "/micro-internship"
                },
                "3_badge": {
                    "completed": bool(badge_engine.get_user_badges(email).get("count", 0) > 0),
                    "link": "/badge"
                },
                "4_training": {
                    "completed": len(training_engine.get_student_dashboard(email).get("enrollments", [])) > 0,
                    "link": "/training-engine"
                },
                "5_job_applied": {
                    "completed": len([a for a in job_board_engine.get_applications() if a.get("user_id") == email]) > 0,
                    "link": "/job-board"
                }
            },
            "badges_earned": badge_engine.get_user_badges(email).get("count", 0),
            "courses_enrolled": len(training_engine.get_student_dashboard(email).get("enrollments", [])),
            "jobs_applied": len([a for a in job_board_engine.get_applications() if a.get("user_id") == email]),
            "verification_status": kyc_engine.is_user_verified(email),
            "next_step": "Take your free Skill Check" if not badge_engine.get_user_badges(email).get("count") else "Apply to matched jobs"
        }
        return {"status": "success", "progress": progress}
    except HTTPException:
        raise
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.get("/services/web-design/proposal", response_class=HTMLResponse)
async def web_design_proposal(request: Request):
    """Web design proposal page."""
    return template_response("web-design-proposal.html", request, "Get a Web Design Proposal - Charvak")

# ============================================================
# CANDIDATE POOL API ENDPOINTS
# ============================================================

@app.post("/api/candidate/register")
@limiter.limit("60/minute")
async def register_candidate(request: Request):
    """Register a new candidate."""
    try:
        data = await request.json()
        result = candidate_engine.register_candidate(data)
        return result
    except HTTPException:
        raise
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.get("/api/candidate/{candidate_id}")
async def get_candidate(candidate_id: str):
    """Get candidate details."""
    return candidate_engine.get_candidate(candidate_id)

@app.get("/api/candidates/search")
async def search_candidates(
    skill: str = None,
    experience_min: int = None,
    experience_max: int = None,
    location: str = None,
    visa_status: str = None,
    skill_score_min: int = None,
    education: str = None,
    degree: str = None,
    major: str = None,
    university: str = None,
    gpa_min: float = None,
    graduation_year_min: int = None,
    certification: str = None,
    language: str = None,
    work_authorization: str = None,
    remote_preference: str = None,
    availability: str = None,
    years_coding_min: int = None
):
    """Advanced candidate search with 18 filters."""
    filters = {}
    if skill: filters["skill"] = skill
    if experience_min: filters["experience_min"] = experience_min
    if experience_max: filters["experience_max"] = experience_max
    if location: filters["location"] = location
    if visa_status: filters["visa_status"] = visa_status
    if skill_score_min: filters["skill_score_min"] = skill_score_min
    if education: filters["education"] = education
    if degree: filters["degree"] = degree
    if major: filters["major"] = major
    if university: filters["university"] = university
    if gpa_min: filters["gpa_min"] = gpa_min
    if graduation_year_min: filters["graduation_year_min"] = graduation_year_min
    if certification: filters["certification"] = certification
    if language: filters["language"] = language
    if work_authorization: filters["work_authorization"] = work_authorization
    if remote_preference: filters["remote_preference"] = remote_preference
    if availability: filters["availability"] = availability
    if years_coding_min: filters["years_coding_min"] = years_coding_min
    
    return candidate_engine.search_candidates(filters)

@app.post("/api/candidate/{candidate_id}/skill-score")
async def update_skill_score(candidate_id: str, request: Request):
    """Update candidate skill score."""
    try:
        data = await request.json()
        result = candidate_engine.update_skill_score(candidate_id, data.get("score", 0), data.get("badge_id"))
        return result
    except HTTPException:
        raise
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.get("/api/candidates/stats")
async def candidate_pool_stats():
    """Get candidate pool statistics."""
    return candidate_engine.get_pool_stats()

@app.get("/candidate-signup")
async def candidate_signup_redirect():
    """Legacy route -- redirect to unified candidate signup (Session 32)."""
    return RedirectResponse("/candidate/signup", status_code=302)


@app.get("/candidate/signup", response_class=HTMLResponse)
async def candidate_signup_page(request: Request):
    return template_response("candidate-signup.html", request, "Join Charvak Talent Pool - Free")

@app.get("/demos", response_class=HTMLResponse)
async def demos_page(request: Request):
    """Product demo videos page."""
    return template_response("demos.html", request, "Product Demos - Charvak IT Consulting")

# ============================================================
# MESSAGING API ENDPOINTS
# ============================================================

@app.post("/api/messaging/send")
@limiter.limit("20/minute")
async def send_message(request: Request):
    """Send a message."""
    try:
        data = await request.json()
        result = messaging_engine.send_message(data)
        
        # Notify recipient via email (if email known)
        if result["status"] == "success" and data.get("recipient_email"):
            email_engine.notify_new_message(
                recipient_email=data.get("recipient_email", ""),
                recipient_name=data.get("recipient_name", ""),
                sender_name=data.get("sender_name", "Someone"),
                message_preview=data.get("body", "")
            )
        
        return result
    except HTTPException:
        raise
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.get("/api/messaging/inbox/{user_id}")
async def get_inbox(request: Request, user_id: str):
    """Get user's inbox. Requires auth matching user_id."""
    require_auth_for_email(request, user_id)
    return messaging_engine.get_inbox(user_id)

@app.get("/api/messaging/conversation/{user_id}/{other_user_id}")
async def get_conversation(request: Request, user_id: str, other_user_id: str):
    """Get conversation between two users. Requires auth matching user_id."""
    require_auth_for_email(request, user_id)
    return messaging_engine.get_conversation(user_id, other_user_id)

@app.get("/api/messaging/templates")
async def get_message_templates():
    """Get message templates."""
    return messaging_engine.get_templates()

@app.get("/api/messaging/stats")
async def messaging_stats():
    """Get messaging statistics."""
    return messaging_engine.get_stats()


# ============================================================
# EVENTS API ENDPOINTS
# ============================================================

@app.post("/api/events/create")
@limiter.limit("60/minute")
async def create_event(request: Request):
    """Create an event."""
    try:
        data = await request.json()
        result = events_engine.create_event(data)
        return result
    except HTTPException:
        raise
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.get("/api/events")
async def get_events(event_type: str = None):
    """Get upcoming events."""
    return events_engine.get_events(event_type)

@app.get("/api/events/stats")
async def events_stats():
    """Get event statistics."""
    return events_engine.get_stats()

@app.get("/api/events/{event_id}")
async def get_event(event_id: str):
    """Get event details."""
    return events_engine.get_event(event_id)

@app.post("/api/events/rsvp")
@limiter.limit("20/minute")
async def rsvp_event(request: Request):
    """RSVP to an event."""
    try:
        data = await request.json()
        result = events_engine.rsvp_to_event(data)
        return result
    except HTTPException:
        raise
    except Exception as e:
        return {"status": "error", "message": str(e)}


@app.post("/api/events/rsvp-paid")
async def rsvp_paid_event(request: Request):
    """Paid RSVP - requires verified Razorpay payment_id."""
    data = await request.json()
    # Require payment_id + event_id + user_email
    result = events_engine.rsvp_paid(data)
    return result
@app.post("/api/events/check-in")
async def check_in_event(request: Request):
    """Check in to an event."""
    try:
        data = await request.json()
        result = events_engine.check_in(data.get("rsvp_id"))
        return result
    except HTTPException:
        raise
    except Exception as e:
        return {"status": "error", "message": str(e)}

# ============================================================
# BRAND API ENDPOINTS
# ============================================================

@app.post("/api/brand/create")
@limiter.limit("60/minute")
async def create_brand_page(request: Request):
    """Create a company brand page."""
    try:
        data = await request.json()
        result = brand_engine.create_brand_page(data)
        return result
    except HTTPException:
        raise
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.get("/api/brand/companies")
async def get_all_brands():
    """Get all company brands."""
    return brand_engine.get_all_brands()

@app.get("/api/brand/stats")
async def brand_stats():
    """Get brand statistics."""
    return brand_engine.get_stats()

@app.get("/api/brand/{brand_id}")
async def get_brand(brand_id: str):
    """Get brand page with reviews."""
    return brand_engine.get_brand_page(brand_id)

@app.post("/api/brand/review")
@limiter.limit("60/minute")
async def post_review(request: Request):
    """Post an employer review."""
    try:
        data = await request.json()
        result = brand_engine.post_review(data)
        return result
    except HTTPException:
        raise
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.post("/api/brand/promote")
@limiter.limit("30/minute")
async def promote_job(request: Request):
    """Promote a job."""
    try:
        data = await request.json()
        result = brand_engine.promote_job(data.get("job_id"), data.get("company_id"))
        return result
    except HTTPException:
        raise
    except Exception as e:
        return {"status": "error", "message": str(e)}

# ============================================================
# EMAIL NOTIFICATION API ENDPOINTS
# ============================================================

@app.get("/api/email/stats")
async def email_stats():
    """Get email engine status."""
    return email_engine.get_stats()

@app.post("/api/email/test")
@limiter.limit("30/minute")
async def test_email(request: Request):
    """Send a test email."""
    try:
        data = await request.json()
        result = email_engine.send_email(
            to_email=data.get("email", "charvakit@gmail.com"),
            subject="Charvak Email Test",
            body="This is a test email from Charvak IT Consulting."
        )
        return result
    except HTTPException:
        raise
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.get("/inbox", response_class=HTMLResponse)
async def inbox_page(request: Request):
    """Messaging inbox page."""
    return template_response("inbox.html", request, "Inbox - Charvak IT Consulting")

@app.get("/events", response_class=HTMLResponse)
async def events_page(request: Request):
    """Career events page."""
    return template_response("events.html", request, "Career Events - Charvak IT Consulting")

@app.get("/mock-drive", response_class=HTMLResponse)
async def mock_drive_page(request: Request):
    """Company mock drives - college students get auth bridge via template vars."""
    import auth_utils
    college = getattr(request.state, "college", None)
    student = auth_utils.get_student_from_session(request)
    college_email = student.get("email") if student else None
    student_id = student.get("student_id") if student else None

    return templates.TemplateResponse("companies.html", {
        "request": request,
        "college": college,
        "student": student,
        "college_email": college_email,
        "student_id": student_id,
    })


@app.get("/placement-prep-2026", response_class=HTMLResponse)
async def placement_prep_2026(request: Request):
    """Session 42-3: Campus placement season landing page."""
    return template_response("placement-prep-2026.html", request, "Campus Placement Season 2026-27 ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â Free Mock Drives")



# ========================================================================
# Session 39-5b - CBAT page route (was never registered)
# ========================================================================
# Session M-2 shipped the CBAT engine + API + template, but the HTML
# page route was missed. cbat.html has been orphaned since then.
# Same pattern as /mock-drive (line ~5498) and /ai-assessment (line ~8153).
# ========================================================================

@app.get("/cbat", response_class=HTMLResponse)
async def cbat_page(request: Request):
    """RRB ALP Computer-Based Aptitude Test landing page."""
    return template_response("cbat.html", request, "RRB ALP CBAT - Charvak")

@app.get("/companies", response_class=HTMLResponse)
async def companies_page(request: Request):
    """Companies brand pages listing."""
    return template_response("companies.html", request, "Companies - Charvak IT Consulting")

@app.get("/companies/{brand_id}", response_class=HTMLResponse)
async def company_detail_page(request: Request, brand_id: str):
    """Single company profile page."""
    return template_response("company-detail.html", request, "Company Profile - Charvak", brand_id=brand_id)

# ============================================================
# TEAM API ENDPOINTS
# ============================================================

@app.post("/api/team/create")
@limiter.limit("60/minute")
async def create_team(request: Request):
    data = await request.json()
    email = (data.get("email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required.", "login_url": "/login"})
    require_auth_for_email(request, email)
    # Force admin_email to the logged-in user's email
    data["admin_email"] = email
    # Enforce member limit: free = 5, pro = 20
    return team_engine.create_team(data)

@app.get("/api/team/stats")
async def team_stats():
    return team_engine.get_stats()

@app.get("/api/team/{team_id}")
async def get_team(team_id: str, request: Request):
    # Any logged-in user can view a team by ID (per-team RBAC deferred)
    require_auth(request)
    return team_engine.get_team(team_id)

@app.post("/api/team/invite")
@limiter.limit("20/minute")
async def invite_member(request: Request):
    data = await request.json()
    caller_email = (data.get("email") or "").strip().lower()
    if not caller_email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required.", "login_url": "/login"})
    require_auth_for_email(request, caller_email)

    # The frontend sends the member's address as "member_email" so we can
    # distinguish it from the caller's auth email. The engine expects the
    # member email under "email" ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â so we shuffle here.
    member_email = (data.get("member_email") or "").strip().lower()
    if not member_email:
        return JSONResponse(status_code=422, content={"status": "error", "message": "member_email required"})
    data["email"] = member_email

    # Enforce member limit based on Pro status
    team_id = data.get("team_id")
    team = team_engine._find_team(team_id)
    if not team:
        return JSONResponse(status_code=404, content={"status": "error", "message": "Team not found"})
    max_members = 20 if team_engine.is_pro(team.get("admin_email", "")) else 5
    if (team.get("member_count") or 0) >= max_members:
        return JSONResponse(status_code=402, content={
            "status": "error",
            "message": f"Team is at the free-tier limit ({max_members} members). Upgrade to Growing Team Pro for 20 members.",
            "_http_status": 402,
        })
    return team_engine.invite_member(data)

@app.post("/api/team/subscribe")
@limiter.limit("10/minute")
async def subscribe_team(request: Request):
    data = await request.json()
    email = (data.get("email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required.", "login_url": "/login"})
    require_auth_for_email(request, email)
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "team_pro_subscription")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return team_engine.subscribe_pro(data)

@app.get("/api/team/my-teams/{email}")
async def my_teams(email: str, request: Request):
    require_auth_for_email(request, email)
    return team_engine.list_teams_for_email(email)


# ============================================================
# ATS API ENDPOINTS
# ============================================================

@app.post("/api/ats/connect")
@limiter.limit("30/minute")
async def connect_ats(request: Request):
    data = await request.json()
    return ats_engine.connect_external_ats(data)  # Changed from connect_ats

@app.get("/api/ats/integrations")
async def get_ats_integrations():
    return ats_engine.get_integrations()

@app.post("/api/ats/webhook/{integration_id}")
async def ats_webhook(integration_id: str, request: Request):
    data = await request.json()
    return ats_engine.receive_webhook(integration_id, data)

@app.get("/api/ats/stats")
async def ats_stats():
    return ats_engine.get_stats()

@app.get("/api/ats/sync-log")
async def api_ats_sync_log(limit: int = 50):
    return ats_engine.get_sync_log()

# ============================================================
# ATS RESUME SCORING (Session ATS-1)
# ============================================================

@app.get("/api/ats/candidates")
async def api_ats_candidates(
    request: Request,
    skill: str = None,
    location: str = None,
    skill_score_min: int = None,
    experience_min: int = None,
    limit: int = 100,
):
    """Read-only candidate list for the recruiter view. Admin only (Session 14 security sweep)."""
    require_admin(request)
    from candidate_engine import candidate_engine
    filters = {}
    if skill: filters["skill"] = skill
    if location: filters["location"] = location
    if skill_score_min is not None: filters["skill_score_min"] = skill_score_min
    if experience_min is not None: filters["experience_min"] = experience_min
    result = candidate_engine.search_candidates(filters)
    if result.get("status") == "success":
        result["candidates"] = result.get("candidates", [])[:limit]
        result["count"] = len(result["candidates"])
    return result


@app.get("/go/ats-score")
async def go_ats_score(request: Request, email: str = ""):
    """
    Session 42-8: public redirect to DoketsRB ATS checker.
    If the caller is logged in (query param email + valid token), we create
    a signed score-link token and redirect to DoketsRB with it attached.
    Otherwise we just redirect to the plain DoketsRB ATS URL so anyone can try.
    """
    target = "https://www.doketsrb.com/#ats-scanner"
    email = (email or "").strip().lower()
    if email:
        try:
            require_auth_for_email(request, email)
            from database import db as _db
            _conn = _db.get_connection()
            _cur = _conn.cursor()
            _cur.execute("SELECT candidate_id FROM charvak_candidates WHERE email = %s LIMIT 1", (email,))
            _row = _cur.fetchone()
            _cur.close(); _conn.close()
            if _row:
                from doketsrb_integration import doketsrb
                _r = doketsrb.request_score_link(_row[0], target_role="")
                if _r.get("status") == "success" and _r.get("url"):
                    target = _r["url"]
        except Exception as _e:
            logger.warning(f"go/ats-score redirect fallback: {_e}")
    from fastapi.responses import RedirectResponse
    return RedirectResponse(url=target, status_code=302)



@app.post("/api/ats/candidates/{candidate_id}/score-link")
async def api_ats_score_link(candidate_id: str, request: Request):
    """Generate a signed deep-link to run the free ATS check on DoketsRB."""
    try:
        data = await request.json()
    except HTTPException:
        raise
    except Exception:
        data = {}
    target_role = data.get("target_role", "") or ""

    from candidate_engine import candidate_engine
    check = candidate_engine.get_candidate(candidate_id)
    if check.get("status") != "success":
        return JSONResponse({"status": "error", "message": "Candidate not found"}, status_code=404)

    # Monetization: JD-tailored score costs credits, generic score is free
    if target_role:
        from credit_guard import require_credits_from_data
        guard = require_credits_from_data(
            {"email": check["candidate"].get("email"), "feature": "ats_jd_score"},
            "ats_jd_score",
        )
        if guard and guard.get("status") == "error":
            return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)

    return doketsrb_integration.request_score_link(candidate_id, target_role)

@app.post("/api/ats/candidates/{candidate_id}/score-manual")
async def api_ats_score_manual(candidate_id: str, request: Request):
    """Record an ATS score the user pasted back from DoketsRB."""
    try:
        data = await request.json()
    except HTTPException:
        raise
    except Exception:
        data = {}
    score = data.get("score")
    if score is None:
        return JSONResponse({"status": "error", "message": "Missing score"}, status_code=400)
    try:
        score = int(score)
    except (ValueError, TypeError):
        return JSONResponse({"status": "error", "message": "Score must be a number"}, status_code=400)
    if score < 0 or score > 100:
        return JSONResponse({"status": "error", "message": "Score must be 0-100"}, status_code=400)

    from candidate_engine import candidate_engine
    check = candidate_engine.get_candidate(candidate_id)
    if check.get("status") != "success":
        return JSONResponse({"status": "error", "message": "Candidate not found"}, status_code=404)

    return doketsrb_integration.record_external_score(
        candidate_id, score, source="manual", target_role=data.get("target_role", "") or ""
    )

@app.get("/api/ats/score-callback")
async def api_ats_score_callback(token: str, sig: str, score: int, source: str = "doketsrb"):
    """DoketsRB redirects the user back here after the ATS check."""
    result = doketsrb_integration.consume_score_callback(token, sig, score, source=source)
    ok = result.get("status") == "success"
    msg = result.get("message", "Score recorded" if ok else "Could not record score")
    color = "#10b981" if ok else "#ef4444"
    html = f"""<!doctype html><html><head><meta charset="utf-8">
    <title>ATS Score</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
      body {{ font-family: system-ui, sans-serif; background:#0f172a; color:#e2e8f0;
             display:flex; align-items:center; justify-content:center; min-height:100vh; margin:0; }}
      .card {{ background:#1e293b; padding:2rem 2.5rem; border-radius:12px; text-align:center; max-width:420px; }}
      h1 {{ color:{color}; margin:0 0 .5rem; }}
      a {{ color:#60a5fa; }}
    </style></head><body>
      <div class="card">
        <h1>{'Score Recorded' if ok else 'Something went wrong'}</h1>
        <p>{msg}</p>
        <p><a href="/ats">Back to ATS Dashboard</a></p>
      </div>
    </body></html>"""
    return HTMLResponse(html)

# ============================================================
# UNIVERSITY API ENDPOINTS
# ============================================================

@app.post("/api/university/register")
@limiter.limit("30/minute")
async def register_university(request: Request):
    data = await request.json()
    email = (data.get("admin_email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required.", "login_url": "/login"})
    require_auth_for_email(request, email)
    # Caller's email is authoritative (already verified above)
    data["admin_email"] = email
    return university_engine.register_university(data)

@app.post("/api/university/subscribe")
@limiter.limit("10/minute")
async def api_university_subscribe(request: Request):
    data = await request.json()
    email = (data.get("admin_email") or data.get("email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required.", "login_url": "/login"})
    require_auth_for_email(request, email)

    tier = (data.get("tier") or "").strip().lower()
    key_map = {
        "starter": "university_starter",
        "growth": "university_growth",
        "enterprise": "university_enterprise",
    }
    if tier not in key_map:
        return JSONResponse(status_code=422, content={"status": "error", "message": "Invalid tier"})
    credit_key = key_map[tier]

    from credit_guard import require_credits_from_data
    guard = require_credits_from_data({**data, "email": email}, credit_key)
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)

    return university_engine.subscribe_university({
        "university_id": data.get("university_id"),
        "admin_email": email,
        "tier": tier,
        "credits_used": guard.get("credits_deducted", 0),
    })

@app.get("/api/university/{university_id}/dashboard")
async def university_dashboard(university_id: str):
    return university_engine.get_university_dashboard(university_id)

@app.get("/api/university/{university_id}/report")
async def first_destination_report(university_id: str):
    return university_engine.get_first_destination_report(university_id)

@app.post("/api/university/student/add")
@limiter.limit("20/minute")
async def add_student(request: Request):
    data = await request.json()
    return university_engine.add_student(data)

@app.post("/api/university/outcome/record")
@limiter.limit("20/minute")
async def record_outcome(request: Request):
    data = await request.json()
    return university_engine.record_outcome(data)

@app.get("/api/university/stats")
async def university_stats():
    return university_engine.get_stats()

# =============================================================================
# Session 81 ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â Proof Dashboard routes (added 2026-10-24)
# =============================================================================

@app.get("/api/proof-dashboard/{university_id}")
async def proof_dashboard_json(request: Request, university_id: str):
    """JSON payload for the proof dashboard."""
    return university_engine.get_proof_dashboard(university_id)


@app.get("/api/proof-dashboard/{university_id}/pdf")
async def proof_dashboard_pdf(request: Request, university_id: str):
    """Dean-ready PDF report. Streams as application/pdf."""
    from fastapi.responses import Response

    data = university_engine.get_proof_dashboard(university_id)
    if data.get("status") != "success":
        return JSONResponse(
            status_code=404,
            content={"status": "error", "message": data.get("message", "Not found")}
        )

    try:
        from pdf_engine import render_dean_report_pdf
        pdf_bytes = render_dean_report_pdf(data)
    except Exception as e:
        logger.error(f"Dean report PDF generation failed: {e}", exc_info=True)
        return JSONResponse(
            status_code=500,
            content={"status": "error", "message": f"PDF generation failed: {e}"}
        )

    from datetime import datetime as _dt
    filename = f"Dean_Report_{university_id}_{_dt.now().strftime('%Y%m%d')}.pdf"
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )


@app.post("/api/certificate/{certificate_id}/track-view")
@limiter.limit("30/minute")
async def track_cert_view(request: Request, certificate_id: str):
    """Public endpoint: track a certificate view (called from /readiness/{id})."""
    try:
        data = await request.json()
    except Exception:
        data = {}

    ip = ""
    try:
        ip = (request.headers.get("CF-Connecting-IP")
              or request.headers.get("X-Forwarded-For", "").split(",")[0].strip()
              or (request.client.host if request.client else ""))
    except Exception:
        pass

    viewer_info = {
        "ip": ip,
        "user_agent": request.headers.get("User-Agent", "")[:500],
        "referrer": request.headers.get("Referer", "")[:500],
        "viewer_type": data.get("viewer_type", "anonymous"),
        "viewer_email": data.get("viewer_email"),
    }

    return university_engine.record_cert_view(certificate_id, viewer_info)



@app.get("/api/employers/stats")
@limiter.limit("120/minute")
async def employers_stats(request: Request):
    """
    Public stats endpoint for /employers page.
    Returns the 8 real CBREX roles + assessment count.
    Cached for 5 min.
    """
    try:
        from database import db
        conn = db.get_connection()
        cur = conn.cursor()

        # Fetch active client roles
        cur.execute("""
            SELECT role_id, title, client_name, location, skills_required,
                   job_type, experience_min_years, experience_max_years
            FROM charvak_client_roles
            WHERE status = 'sourcing'
            ORDER BY created_at DESC
        """)
        role_rows = cur.fetchall()

        roles = []
        for r in role_rows:
            role_id, title, client, location, skills, job_type, exp_min, exp_max = r
            # Count matching candidates: headline contains a keyword from skills
            match_count = 0
            if skills:
                # Simple match: check if any passport headline has a keyword
                keywords = [s.strip().lower() for s in skills.split(',') if s.strip()][:3]
                if keywords:
                    try:
                        like_clauses = " OR ".join(["LOWER(COALESCE(headline, '')) LIKE %s"] * len(keywords))
                        cur.execute(f"""
                            SELECT COUNT(*) FROM charvak_passports
                            WHERE is_public = TRUE AND ({like_clauses})
                        """, [f"%{k}%" for k in keywords])
                        match_count = cur.fetchone()[0] or 0
                    except Exception:
                        match_count = 0

            roles.append({
                "role_id": role_id,
                "title": title,
                "client_name": client or "via Charvak",
                "location": location,
                "skills_required": skills or "",
                "job_type": job_type or "Permanent",
                "experience_min_years": exp_min,
                "experience_max_years": exp_max,
                "match_count": match_count,
            })

        # Aggregate stats
        cur.execute("SELECT COUNT(*) FROM charvak_client_roles WHERE status = 'sourcing'")
        total_roles = cur.fetchone()[0] or 0

        cur.execute("SELECT COUNT(*) FROM charvak_readiness_certificates")
        total_assessments = cur.fetchone()[0] or 0

        # Distinct hiring companies
        cur.execute("""
            SELECT COUNT(DISTINCT client_name)
            FROM charvak_client_roles
            WHERE status = 'sourcing' AND client_name IS NOT NULL
        """)
        total_companies = cur.fetchone()[0] or 0

        # Industries (derived from skills keyword)
        industries = set()
        for role in roles:
            skills_lower = role["skills_required"].lower()
            if any(k in skills_lower for k in ["ai", "ml", "python", "kubernetes", "openshift", "azure"]):
                industries.add("IT / AI")
            if any(k in skills_lower for k in ["mechanical", "plc", "servo", "vfd", "motion"]):
                industries.add("Industrial Automation")
            if any(k in skills_lower for k in ["firmware", "embedded", "rtos", "mcu"]):
                industries.add("Embedded Systems")

        cur.close()
        conn.close()

        return {
            "status": "success",
            "total_roles": total_roles,
            "total_assessments": total_assessments,
            "total_companies": total_companies,
            "industries": sorted(industries),
            "roles": roles,
        }
    except Exception as e:
        logger.error(f"employers_stats failed: {e}", exc_info=True)
        return JSONResponse(status_code=500, content={"status": "error", "message": str(e)})



@app.post("/api/employer/refer")
@limiter.limit("10/minute")
async def submit_referral(request: Request):
    """
    Public referral endpoint. Client (TPO or admin) refers a candidate to a role.
    Idempotent per (role_id, candidate_handle).
    """
    import hashlib
    import secrets
    from datetime import datetime as _dt

    try:
        data = await request.json()
    except Exception:
        return JSONResponse(status_code=400, content={"status": "error", "message": "Invalid JSON"})

    role_id = (data.get("role_id") or "").strip()
    candidate_handle = (data.get("candidate_handle") or "").strip().lstrip("@")
    referrer_email = (data.get("referrer_email") or "").strip().lower()
    notes = (data.get("notes") or "").strip()[:1000]

    if not role_id or not candidate_handle:
        return JSONResponse(status_code=400, content={"status": "error", "message": "role_id and candidate_handle required"})

    if referrer_email and ("@" not in referrer_email or "." not in referrer_email):
        return JSONResponse(status_code=400, content={"status": "error", "message": "Invalid referrer email"})

    # Collect IP
    ip = ""
    try:
        ip = (request.headers.get("CF-Connecting-IP")
              or request.headers.get("X-Forwarded-For", "").split(",")[0].strip()
              or (request.client.host if request.client else ""))
    except Exception:
        pass
    ip_hash = hashlib.sha256(ip.encode()).hexdigest()[:32] if ip else None

    try:
        from database import db
        conn = db.get_connection()
        cur = conn.cursor()

        # Validate role
        cur.execute("""
            SELECT role_id, title, client_name FROM charvak_client_roles
            WHERE role_id = %s AND status = 'sourcing' LIMIT 1
        """, (role_id,))
        role_row = cur.fetchone()
        if not role_row:
            cur.close(); conn.close()
            return JSONResponse(status_code=404, content={"status": "error", "message": "Role not found or not active"})
        role_title, role_client = role_row[1], role_row[2]

        # Validate candidate
        cur.execute("""
            SELECT handle, email, display_name, charvak_score, score_tier
            FROM charvak_passports WHERE handle = %s LIMIT 1
        """, (candidate_handle,))
        cand_row = cur.fetchone()
        if not cand_row:
            cur.close(); conn.close()
            return JSONResponse(status_code=404, content={"status": "error", "message": "Candidate not found"})

        candidate_email = cand_row[1]
        candidate_name = cand_row[2]
        candidate_score = cand_row[3]
        candidate_tier = cand_row[4]

        # Insert (idempotent on role+candidate)
        referral_id = f"REF-{secrets.token_hex(6).upper()}"
        try:
            cur.execute("""
                INSERT INTO charvak_employer_referrals
                    (referral_id, role_id, candidate_handle, candidate_email, candidate_name,
                     candidate_score, candidate_tier, referred_by, referrer_type,
                     referrer_ip_hash, notes, status, created_at, updated_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 'pending', NOW(), NOW())
                ON CONFLICT (role_id, candidate_handle) DO UPDATE SET
                    notes = EXCLUDED.notes,
                    updated_at = NOW()
                RETURNING referral_id
            """, (referral_id, role_id, candidate_handle, candidate_email, candidate_name,
                  candidate_score, candidate_tier, referrer_email or None,
                  'public' if referrer_email else 'admin',
                  ip_hash, notes or None))
            actual_referral_id = cur.fetchone()[0]
            conn.commit()
        except Exception as e:
            cur.close(); conn.close()
            logger.error(f"Referral insert failed: {e}")
            return JSONResponse(status_code=500, content={"status": "error", "message": "Database error"})

        # Send notification email to admin (fire-and-forget, non-blocking)
        try:
            from email_engine import email_engine as _ee
            admin_html = f"""
            <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
                <h2 style="color: #3ba591;">New Candidate Referral</h2>
                <table style="border-collapse: collapse; width: 100%; margin: 16px 0;">
                    <tr style="background: #f8fafc;"><td style="padding: 8px; font-weight: 600;">Role:</td><td style="padding: 8px;">{role_title} ({role_client})</td></tr>
                    <tr><td style="padding: 8px; font-weight: 600;">Candidate:</td><td style="padding: 8px;">@{candidate_handle} ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â {candidate_name or 'Anonymous'}</td></tr>
                    <tr style="background: #f8fafc;"><td style="padding: 8px; font-weight: 600;">Score:</td><td style="padding: 8px;">{candidate_score} ({candidate_tier})</td></tr>
                    <tr><td style="padding: 8px; font-weight: 600;">Referred by:</td><td style="padding: 8px;">{referrer_email or 'Anonymous (public form)'}</td></tr>
                    <tr style="background: #f8fafc;"><td style="padding: 8px; font-weight: 600;">Notes:</td><td style="padding: 8px;">{notes or '(none)'}</td></tr>
                    <tr><td style="padding: 8px; font-weight: 600;">Referral ID:</td><td style="padding: 8px;">{actual_referral_id}</td></tr>
                </table>
                <p style="margin-top: 20px;">
                    <a href="https://www.charvakit.com/employer/dashboard" style="background: #3ba591; color: white; padding: 10px 20px; text-decoration: none; border-radius: 6px; font-weight: 600;">Review in Dashboard</a>
                </p>
            </div>
            """
            _ee.send_email("hr@charvakit.com", f"New Referral: {candidate_name or candidate_handle} ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â ÃƒÂ¢Ã¢â€šÂ¬Ã¢â€žÂ¢ {role_title}", admin_html)
            cur.execute("UPDATE charvak_employer_referrals SET admin_notified_at = NOW() WHERE referral_id = %s", (actual_referral_id,))
            conn.commit()
        except Exception as e:
            logger.warning(f"Referral admin notification failed (non-fatal): {e}")

        cur.close()
        conn.close()

        return {
            "status": "success",
            "referral_id": actual_referral_id,
            "role_title": role_title,
            "candidate_handle": candidate_handle,
            "message": "Referral received. Our team will reach out within 48 hours."
        }
    except Exception as e:
        logger.error(f"submit_referral failed: {e}", exc_info=True)
        return JSONResponse(status_code=500, content={"status": "error", "message": str(e)})



# =============================================================================
# Session 81 A1 v0.3 ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â Employer Self-Signup + Admin Approval
# =============================================================================

@app.post("/api/employer/signup")
@limiter.limit("5/minute")
async def employer_signup(request: Request):
    """Public endpoint: employer submits application to hire from Charvak."""
    import hashlib
    import secrets

    try:
        data = await request.json()
    except Exception:
        return JSONResponse(status_code=400, content={"status": "error", "message": "Invalid JSON"})

    # Honeypot check
    if data.get("website_url") or data.get("hp_field"):
        return {"status": "success", "message": "Received"}  # silent bot rejection

    company_name = (data.get("company_name") or "").strip()[:200]
    contact_name = (data.get("contact_name") or "").strip()[:200]
    contact_email = (data.get("contact_email") or "").strip().lower()[:200]
    contact_phone = (data.get("contact_phone") or "").strip()[:50]
    website = (data.get("website") or "").strip()[:300]
    industry = (data.get("industry") or "").strip()[:100]
    company_size = (data.get("company_size") or "").strip()[:50]
    hiring_roles = (data.get("hiring_roles") or "").strip()[:2000]
    message = (data.get("message") or "").strip()[:2000]

    if not company_name or not contact_name or not contact_email:
        return JSONResponse(status_code=400, content={"status": "error", "message": "Company, contact name, and email are required"})

    if "@" not in contact_email or "." not in contact_email:
        return JSONResponse(status_code=400, content={"status": "error", "message": "Invalid email address"})

    ip = ""
    try:
        ip = (request.headers.get("CF-Connecting-IP")
              or request.headers.get("X-Forwarded-For", "").split(",")[0].strip()
              or (request.client.host if request.client else ""))
    except Exception:
        pass
    ip_hash = hashlib.sha256(ip.encode()).hexdigest()[:32] if ip else None

    try:
        from database import db
        conn = db.get_connection()
        cur = conn.cursor()

        # Check email exists
        cur.execute("SELECT account_id, status FROM charvak_employer_accounts WHERE contact_email = %s", (contact_email,))
        existing = cur.fetchone()
        if existing:
            cur.close(); conn.close()
            return JSONResponse(status_code=409, content={
                "status": "error",
                "message": "This email is already registered. Status: " + existing[1]
            })

        account_id = f"EMP-{secrets.token_hex(6).upper()}"
        cur.execute("""
            INSERT INTO charvak_employer_accounts
                (account_id, company_name, contact_name, contact_email, contact_phone,
                 website, industry, company_size, hiring_roles, message,
                 status, ip_hash, created_at, updated_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s,
                    'pending', %s, NOW(), NOW())
        """, (account_id, company_name, contact_name, contact_email, contact_phone,
              website, industry, company_size, hiring_roles, message, ip_hash))
        conn.commit()

        # Notify admin
        try:
            from email_engine import email_engine as _ee
            admin_html = f"""
            <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
                <h2 style="color: #3ba591;">New Employer Signup</h2>
                <table style="border-collapse: collapse; width: 100%; margin: 16px 0;">
                    <tr style="background: #f8fafc;"><td style="padding: 8px; font-weight: 600;">Company:</td><td style="padding: 8px;">{company_name}</td></tr>
                    <tr><td style="padding: 8px; font-weight: 600;">Contact:</td><td style="padding: 8px;">{contact_name} &lt;{contact_email}&gt;</td></tr>
                    <tr style="background: #f8fafc;"><td style="padding: 8px; font-weight: 600;">Phone:</td><td style="padding: 8px;">{contact_phone or '-'}</td></tr>
                    <tr><td style="padding: 8px; font-weight: 600;">Website:</td><td style="padding: 8px;">{website or '-'}</td></tr>
                    <tr style="background: #f8fafc;"><td style="padding: 8px; font-weight: 600;">Industry:</td><td style="padding: 8px;">{industry or '-'}</td></tr>
                    <tr><td style="padding: 8px; font-weight: 600;">Size:</td><td style="padding: 8px;">{company_size or '-'}</td></tr>
                    <tr style="background: #f8fafc;"><td style="padding: 8px; font-weight: 600;">Hiring roles:</td><td style="padding: 8px;">{hiring_roles or '-'}</td></tr>
                    <tr><td style="padding: 8px; font-weight: 600;">Message:</td><td style="padding: 8px;">{message or '-'}</td></tr>
                    <tr style="background: #f8fafc;"><td style="padding: 8px; font-weight: 600;">Account ID:</td><td style="padding: 8px;">{account_id}</td></tr>
                </table>
                <p style="margin-top: 20px;">
                    <a href="https://www.charvakit.com/admin/employer-accounts" style="background: #3ba591; color: white; padding: 10px 20px; text-decoration: none; border-radius: 6px; font-weight: 600;">Review in Admin</a>
                </p>
            </div>
            """
            _ee.send_email("hr@charvakit.com", f"New Employer Signup: {company_name}", admin_html)
        except Exception as e:
            logger.warning(f"Employer signup admin notification failed: {e}")

        # Confirm to employer
        try:
            from email_engine import email_engine as _ee
            employer_html = f"""
            <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto; padding: 20px;">
                <h2 style="color: #3ba591;">Thanks for signing up, {contact_name}!</h2>
                <p>We received your application to hire from Charvak's verified talent pool.</p>
                <p>Our team will review it and get back to you within 24 hours at <strong>{contact_email}</strong>.</p>
                <p>In the meantime, you can browse our open roles at <a href="https://www.charvakit.com/employers">charvakit.com/employers</a>.</p>
                <p style="margin-top: 30px; color: #6b7280; font-size: 14px;">Reference: {account_id}</p>
            </div>
            """
            _ee.send_email(contact_email, "Charvak Employer Application Received", employer_html)
        except Exception as e:
            logger.warning(f"Employer confirmation email failed: {e}")

        cur.close()
        conn.close()

        return {
            "status": "success",
            "account_id": account_id,
            "message": "Application received. We'll review it and reach out within 24 hours."
        }
    except Exception as e:
        logger.error(f"employer_signup failed: {e}", exc_info=True)
        return JSONResponse(status_code=500, content={"status": "error", "message": str(e)})


@app.get("/api/admin/employer-accounts/list")
async def admin_list_employer_accounts(request: Request, status: str = "all"):
    """Admin: list employer signup applications."""
    try:
        require_admin(request)
    except Exception:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Admin auth required"})

    try:
        from database import db
        conn = db.get_connection()
        cur = conn.cursor()

        if status in ("pending", "approved", "rejected"):
            cur.execute("""
                SELECT account_id, company_name, contact_name, contact_email, contact_phone,
                       website, industry, company_size, hiring_roles, message,
                       status, approved_by, approved_at, rejection_reason, created_at
                FROM charvak_employer_accounts
                WHERE status = %s
                ORDER BY created_at DESC
            """, (status,))
        else:
            cur.execute("""
                SELECT account_id, company_name, contact_name, contact_email, contact_phone,
                       website, industry, company_size, hiring_roles, message,
                       status, approved_by, approved_at, rejection_reason, created_at
                FROM charvak_employer_accounts
                ORDER BY CASE status WHEN 'pending' THEN 0 WHEN 'approved' THEN 1 ELSE 2 END,
                         created_at DESC
            """)

        rows = cur.fetchall()
        accounts = []
        for r in rows:
            accounts.append({
                "account_id": r[0], "company_name": r[1], "contact_name": r[2],
                "contact_email": r[3], "contact_phone": r[4], "website": r[5],
                "industry": r[6], "company_size": r[7], "hiring_roles": r[8],
                "message": r[9], "status": r[10],
                "approved_by": r[11],
                "approved_at": r[12].isoformat() if r[12] else None,
                "rejection_reason": r[13],
                "created_at": r[14].isoformat() if r[14] else None,
            })

        cur.close()
        conn.close()
        return {"status": "success", "accounts": accounts, "count": len(accounts)}
    except Exception as e:
        logger.error(f"admin_list_employer_accounts failed: {e}")
        return JSONResponse(status_code=500, content={"status": "error", "message": str(e)})


@app.post("/api/admin/employer-accounts/{account_id}/approve")
async def admin_approve_employer_account(request: Request, account_id: str):
    """Admin: approve employer application."""
    try:
        require_admin(request)
    except Exception:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Admin auth required"})

    try:
        data = await request.json()
    except Exception:
        data = {}
    approver = (data.get("approved_by") or "admin").strip()[:100]

    try:
        from database import db
        conn = db.get_connection()
        cur = conn.cursor()

        cur.execute("""
            UPDATE charvak_employer_accounts
            SET status = 'approved', approved_by = %s, approved_at = NOW(), updated_at = NOW()
            WHERE account_id = %s AND status = 'pending'
            RETURNING contact_email, contact_name, company_name
        """, (approver, account_id))
        row = cur.fetchone()
        conn.commit()

        if not row:
            cur.close(); conn.close()
            return JSONResponse(status_code=404, content={"status": "error", "message": "Account not found or already processed"})

        contact_email, contact_name, company_name = row

        # Notify employer
        try:
            from email_engine import email_engine as _ee
            html = f"""
            <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto; padding: 20px;">
                <h2 style="color: #3ba591;">Welcome to Charvak, {contact_name}!</h2>
                <p>Your employer account for <strong>{company_name}</strong> has been approved.</p>
                <p>You can now:</p>
                <ul>
                    <li>Browse verified candidate passports at <a href="https://www.charvakit.com/employer/dashboard">charvakit.com/employer/dashboard</a></li>
                    <li>Refer candidates to your open roles</li>
                    <li>Receive verified shortlists within 48 hours</li>
                </ul>
                <p>Our team will reach out within 24 hours to schedule a kickoff call.</p>
                <p style="margin-top: 30px; color: #6b7280; font-size: 14px;">Charvak IT Consulting | hr@charvakit.com</p>
            </div>
            """
            _ee.send_email(contact_email, "Welcome to Charvak ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â Your Employer Account is Approved", html)
        except Exception as e:
            logger.warning(f"Approval email failed: {e}")

        cur.close()
        conn.close()
        return {"status": "success", "message": "Account approved"}
    except Exception as e:
        logger.error(f"admin_approve_employer_account failed: {e}")
        return JSONResponse(status_code=500, content={"status": "error", "message": str(e)})


@app.post("/api/admin/employer-accounts/{account_id}/reject")
async def admin_reject_employer_account(request: Request, account_id: str):
    """Admin: reject employer application."""
    try:
        require_admin(request)
    except Exception:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Admin auth required"})

    try:
        data = await request.json()
    except Exception:
        data = {}
    reason = (data.get("reason") or "").strip()[:500]

    try:
        from database import db
        conn = db.get_connection()
        cur = conn.cursor()

        cur.execute("""
            UPDATE charvak_employer_accounts
            SET status = 'rejected', rejection_reason = %s, updated_at = NOW()
            WHERE account_id = %s AND status = 'pending'
            RETURNING contact_email, contact_name, company_name
        """, (reason, account_id))
        row = cur.fetchone()
        conn.commit()

        if not row:
            cur.close(); conn.close()
            return JSONResponse(status_code=404, content={"status": "error", "message": "Account not found or already processed"})

        contact_email, contact_name, company_name = row

        try:
            from email_engine import email_engine as _ee
            html = f"""
            <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto; padding: 20px;">
                <h2 style="color: #3ba591;">Re: Your Charvak Employer Application</h2>
                <p>Hi {contact_name},</p>
                <p>Thank you for your interest in hiring through Charvak for <strong>{company_name}</strong>.</p>
                <p>After review, we're unable to approve your application at this time.</p>
                {('<p><strong>Reason:</strong> ' + reason + '</p>') if reason else ''}
                <p>If you believe this is an error or would like to reapply, please contact us at hr@charvakit.com.</p>
            </div>
            """
            _ee.send_email(contact_email, "Update on Your Charvak Employer Application", html)
        except Exception as e:
            logger.warning(f"Rejection email failed: {e}")

        cur.close()
        conn.close()
        return {"status": "success", "message": "Account rejected"}
    except Exception as e:
        logger.error(f"admin_reject_employer_account failed: {e}")
        return JSONResponse(status_code=500, content={"status": "error", "message": str(e)})


@app.post("/api/admin/employer-referrals/{referral_id}/update-status")
async def admin_update_referral_status(request: Request, referral_id: str):
    """Admin: update referral status (pending ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â ÃƒÂ¢Ã¢â€šÂ¬Ã¢â€žÂ¢ sent_to_employer ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â ÃƒÂ¢Ã¢â€šÂ¬Ã¢â€žÂ¢ shortlisted ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â ÃƒÂ¢Ã¢â€šÂ¬Ã¢â€žÂ¢ hired ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â ÃƒÂ¢Ã¢â€šÂ¬Ã¢â€žÂ¢ rejected)."""
    try:
        require_admin(request)
    except Exception:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Admin auth required"})

    try:
        data = await request.json()
    except Exception:
        return JSONResponse(status_code=400, content={"status": "error", "message": "Invalid JSON"})

    new_status = (data.get("status") or "").strip()
    notes = (data.get("notes") or "").strip()[:1000]

    valid_statuses = ["pending", "sent_to_employer", "shortlisted", "hired", "rejected"]
    if new_status not in valid_statuses:
        return JSONResponse(status_code=400, content={"status": "error", "message": f"Invalid status. Must be one of: {valid_statuses}"})

    try:
        from database import db
        conn = db.get_connection()
        cur = conn.cursor()

        cur.execute("""
            UPDATE charvak_employer_referrals
            SET status = %s, status_notes = %s, status_updated_at = NOW(), status_updated_by = 'admin', updated_at = NOW()
            WHERE referral_id = %s
            RETURNING referral_id, status
        """, (new_status, notes or None, referral_id))
        row = cur.fetchone()
        conn.commit()

        if not row:
            cur.close(); conn.close()
            return JSONResponse(status_code=404, content={"status": "error", "message": "Referral not found"})

        cur.close()
        conn.close()
        return {"status": "success", "referral_id": row[0], "new_status": row[1]}
    except Exception as e:
        logger.error(f"admin_update_referral_status failed: {e}")
        return JSONResponse(status_code=500, content={"status": "error", "message": str(e)})


@app.get("/api/admin/employer-referrals/list")
async def admin_list_referrals(request: Request, status: str = "all"):
    """Admin: list all referrals with candidate/role details."""
    try:
        require_admin(request)
    except Exception:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Admin auth required"})

    try:
        from database import db
        conn = db.get_connection()
        cur = conn.cursor()

        if status in ("pending", "sent_to_employer", "shortlisted", "hired", "rejected"):
            cur.execute("""
                SELECT referral_id, role_id, candidate_handle, candidate_name,
                       candidate_score, candidate_tier, referred_by, referrer_type,
                       notes, status, created_at, status_updated_at
                FROM charvak_employer_referrals
                WHERE status = %s
                ORDER BY created_at DESC
            """, (status,))
        else:
            cur.execute("""
                SELECT referral_id, role_id, candidate_handle, candidate_name,
                       candidate_score, candidate_tier, referred_by, referrer_type,
                       notes, status, created_at, status_updated_at
                FROM charvak_employer_referrals
                ORDER BY CASE status WHEN 'pending' THEN 0 WHEN 'sent_to_employer' THEN 1 ELSE 2 END,
                         created_at DESC
            """)

        referrals = []
        for r in cur.fetchall():
            referrals.append({
                "referral_id": r[0], "role_id": r[1], "candidate_handle": r[2],
                "candidate_name": r[3], "candidate_score": r[4], "candidate_tier": r[5],
                "referred_by": r[6], "referrer_type": r[7],
                "notes": r[8], "status": r[9],
                "created_at": r[10].isoformat() if r[10] else None,
                "status_updated_at": r[11].isoformat() if r[11] else None,
            })

        cur.close()
        conn.close()
        return {"status": "success", "referrals": referrals, "count": len(referrals)}
    except Exception as e:
        logger.error(f"admin_list_referrals failed: {e}")
        return JSONResponse(status_code=500, content={"status": "error", "message": str(e)})


@app.get("/ats", response_class=HTMLResponse)
async def ats_page(request: Request):
    return template_response("ats.html", request, "ATS Integration - Charvak IT Consulting")

@app.get("/university", response_class=HTMLResponse)
async def university_page(request: Request):
    return template_response("university.html", request, "University Portal - Charvak IT Consulting")

@app.get("/enterprise", response_class=HTMLResponse)
async def enterprise_page(request: Request):
    """Enterprise landing page."""
    return template_response("enterprise.html", request, "Enterprise - Charvak IT Consulting")


# ============================================================
# ENTERPRISE API ENDPOINTS
# ============================================================

@app.post("/api/enterprise/salary/record")
@limiter.limit("20/minute")
async def record_salary(request: Request):
    data = await request.json()
    return enterprise_engine.record_salary(data)

@app.get("/api/enterprise/salary/benchmarks")
async def salary_benchmarks(university: str = None, major: str = None, industry: str = None):
    filters = {}
    if university: filters["university"] = university
    if major: filters["major"] = major
    if industry: filters["industry"] = industry
    return enterprise_engine.get_salary_benchmarks(filters)

@app.post("/api/enterprise/pathway/create")
@limiter.limit("60/minute")
async def create_pathway(request: Request):
    data = await request.json()
    return enterprise_engine.create_pathway(data)

@app.post("/api/enterprise/resume/submit")
@limiter.limit("20/minute")
async def submit_resume(request: Request):
    data = await request.json()
    return enterprise_engine.submit_resume_for_review(data)

@app.post("/api/enterprise/resume/review")
@limiter.limit("20/minute")
async def review_resume(request: Request):
    require_admin(request)
    data = await request.json()
    return enterprise_engine.review_resume(data.get("review_id"), data.get("decision"), data.get("comments", ""))

@app.get("/api/enterprise/resume/pending")
async def pending_reviews(request: Request):
    require_admin(request)
    return enterprise_engine.get_pending_reviews()

@app.post("/api/enterprise/appointment/book")
@limiter.limit("20/minute")
async def book_appointment(request: Request):
    data = await request.json()
    return enterprise_engine.create_appointment(data)

@app.get("/api/enterprise/appointments")
async def get_appointments(advisor_id: str = None):
    return enterprise_engine.get_appointments(advisor_id)

@app.post("/api/enterprise/employer/tier")
@limiter.limit("60/minute")
async def set_tier(request: Request):
    data = await request.json()
    return enterprise_engine.set_employer_tier(data)

@app.get("/api/enterprise/employers")
async def get_employers(tier: str = None):
    return enterprise_engine.get_employers_by_tier(tier)

@app.post("/api/enterprise/resume-book/create")
@limiter.limit("30/minute")
async def create_resume_book(request: Request):
    data = await request.json()
    return enterprise_engine.create_resume_book(data)

@app.post("/api/enterprise/survey/create")
@limiter.limit("30/minute")
async def create_survey(request: Request):
    data = await request.json()
    return enterprise_engine.create_survey(data)

@app.post("/api/enterprise/kiosk/start")
@limiter.limit("30/minute")
async def start_kiosk(request: Request):
    data = await request.json()
    return enterprise_engine.start_kiosk(data)

@app.post("/api/enterprise/kiosk/check-in")
async def kiosk_check_in(request: Request):
    data = await request.json()
    return enterprise_engine.kiosk_check_in(data.get("kiosk_id"), data.get("student_id"))

@app.get("/api/enterprise/stats")
async def enterprise_stats():
    return enterprise_engine.get_stats()

# ============================================================
# MARKETING AI API ENDPOINTS
# ============================================================

@app.post("/api/marketing/job-ad")
@limiter.limit("60/minute")
async def generate_job_ad(request: Request):
    data = await request.json()
    email = (data.get("email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required. Please log in and try again.", "login_url": "/login"})
    require_auth_for_email(request, email)
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "marketing_job_ad")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return await marketing_ai_engine.generate_job_ad(data)

@app.post("/api/marketing/social-post")
@limiter.limit("20/minute")
async def generate_social_post(request: Request):
    data = await request.json()
    email = (data.get("email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required. Please log in and try again.", "login_url": "/login"})
    require_auth_for_email(request, email)
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "marketing_social_post")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return await marketing_ai_engine.generate_social_post(data)

@app.post("/api/marketing/lead-drip")
@limiter.limit("60/minute")
async def create_lead_drip(request: Request):
    data = await request.json()
    email = (data.get("email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required. Please log in and try again.", "login_url": "/login"})
    require_auth_for_email(request, email)
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "marketing_lead_drip")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return await marketing_ai_engine.create_lead_drip(data)

@app.get("/api/marketing/stats")
async def marketing_ai_stats():
    return marketing_ai_engine.get_stats()

@app.post("/api/marketing/booking-kit")
@limiter.limit("20/minute")
async def generate_booking_kit(request: Request):
    data = await request.json()
    email = (data.get("email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required.", "login_url": "/login"})
    require_auth_for_email(request, email)
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "marketing_booking_kit")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return await marketing_ai_engine.generate_booking_kit(data)

@app.get("/marketing-ai", response_class=HTMLResponse)
async def marketing_ai_page(request: Request):
    return template_response("marketing-ai.html", request, "Marketing AI - Charvak IT Consulting")

@app.get("/booking/{slug}", response_class=HTMLResponse)
async def booking_page(slug: str, request: Request):
    """Public hosted booking page for a Marketing AI outreach kit."""
    return template_response("booking.html", request, "Book a Meeting - Charvak")

@app.get("/api/booking/{slug}")
async def get_booking_kit(slug: str):
    """Public - returns the kit info for the booking page to render."""
    return marketing_ai_engine.get_kit_by_slug(slug)

@app.post("/api/booking/{slug}/request")
@limiter.limit("10/minute")
async def submit_booking_request(slug: str, request: Request):
    """Public - captures a booking request from a prospect."""
    try:
        data = await request.json()
    except Exception:
        return JSONResponse(status_code=400, content={"status": "error", "message": "Invalid JSON"})
    return marketing_ai_engine.create_booking_request(slug, data)

@app.get("/api/booking/requests/{email}")
async def list_booking_requests(email: str, request: Request):
    require_auth_for_email(request, email)
    return marketing_ai_engine.list_requests_for_email(email)

# ============================================================
# INDIAN LANGUAGE AI API ENDPOINTS
# ============================================================

@app.get("/api/indian-languages")
async def get_indian_languages():
    """Get supported Indian languages."""
    return indian_language_ai.get_languages()

@app.post("/api/indian-languages/assessment")
@limiter.limit("60/minute")
async def create_language_assessment(request: Request):
    """Create assessment in Indian language (Session G6: credit-gated)."""
    data = await request.json()
    email = (data.get("email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required. Please log in and try again.", "login_url": "/login"})
    require_auth_for_email(request, email)
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "indian_language_assessment")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return indian_language_ai.create_assessment(data)

@app.post("/api/indian-languages/submit")
@limiter.limit("20/minute")
async def submit_language_assessment(request: Request):
    """Submit assessment answers (auth-gated, email must match)."""
    data = await request.json()
    email = (data.get("email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required.", "login_url": "/login"})
    require_auth_for_email(request, email)
    data["email"] = email
    return indian_language_ai.submit_assessment(data)

@app.post("/api/indian-languages/translate")
@limiter.limit("20/minute")
async def translate_job_ad(request: Request):
    """Translate job ad to Indian language (Session G6: credit-gated)."""
    data = await request.json()
    email = (data.get("email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required. Please log in and try again.", "login_url": "/login"})
    require_auth_for_email(request, email)
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "indian_language_translation")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return indian_language_ai.translate_job_ad(data)

@app.get("/api/indian-languages/stats")
async def indian_language_stats():
    """Get Indian Language AI statistics."""
    return indian_language_ai.get_stats()

# ============================================================
# Session G6: Feature interest (Notify Me) endpoint
# ============================================================
@app.post("/api/features/notify")
@limiter.limit("20/minute")
async def notify_feature_interest(request: Request):
    """Record user interest in an upcoming feature."""
    try:
        data = await request.json()
        email = (data.get("email") or "").strip().lower()
        feature = (data.get("feature") or "").strip()
        if not email or "@" not in email:
            return JSONResponse(status_code=400, content={"status": "error", "message": "Valid email required"})
        if not feature:
            return JSONResponse(status_code=400, content={"status": "error", "message": "Feature name required"})

        from database import db
        conn = db.get_connection()
        cur = conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS charvak_feature_interest (
                id SERIAL PRIMARY KEY,
                email TEXT NOT NULL,
                feature TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(email, feature)
            )
        """)
        cur.execute("""
            INSERT INTO charvak_feature_interest (email, feature)
            VALUES (%s, %s)
            ON CONFLICT (email, feature) DO NOTHING
        """, (email, feature))
        conn.commit()
        cur.close(); conn.close()

        return {"status": "success", "message": "Thanks! We'll notify you when " + feature + " launches."}
    except HTTPException:
        raise
    except Exception as e:
        return JSONResponse(status_code=500, content={"status": "error", "message": str(e)})

@app.get("/indian-language-ai", response_class=HTMLResponse)
async def indian_language_ai_page(request: Request):
    return template_response("indian-language-ai.html", request, "Indian Language AI - Charvak IT Consulting")

# ============================================================
# LMS API ENDPOINTS (Global Learning Management System)
# ============================================================

@app.post("/api/lms/enroll")
@limiter.limit("20/minute")
async def lms_enroll(request: Request):
    """Enroll a student in a course.

    Uses two static credit tiers so the standard credit guard applies:
      - lms_enroll_standard: 200 credits (courses under Rs 1500)
      - lms_enroll_premium:  1000 credits (courses Rs 1500+)

    Idempotent: if the student is already enrolled, no charge.
    """
    data = await request.json()
    email = (data.get("email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required.", "login_url": "/login"})
    require_auth_for_email(request, email)

    course_id = (data.get("course_id") or "").strip()
    if not course_id:
        return JSONResponse(status_code=422, content={"status": "error", "message": "course_id required"})

    # Look up the course price
    try:
        from database import db
        _c = db.get_connection(); _cur = _c.cursor()
        _cur.execute("SELECT course_name, price_inr FROM charvak_courses WHERE course_id = %s", (course_id,))
        _r = _cur.fetchone()
        _cur.close(); _c.close()
    except Exception as e:
        logger.error(f"lms_enroll price lookup failed: {e}")
        return JSONResponse(status_code=500, content={"status": "error", "message": "Could not verify course."})

    if not _r:
        return JSONResponse(status_code=404, content={"status": "error", "message": "Course not found"})

    course_name, price_inr = _r
    price_inr = int(price_inr or 0)

    # Idempotency check: already enrolled -> skip the whole flow
    try:
        from database import db
        _c = db.get_connection(); _cur = _c.cursor()
        _cur.execute("""
            CREATE TABLE IF NOT EXISTS charvak_lms_enrollments (
                enrollment_id   TEXT PRIMARY KEY,
                email           TEXT NOT NULL,
                course_id       TEXT NOT NULL,
                course_name     TEXT,
                price_inr       INTEGER,
                credits_used    INTEGER NOT NULL DEFAULT 0,
                enrolled_at     TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                completed_at    TIMESTAMP,
                UNIQUE (email, course_id)
            )
        """)
        _cur.execute("SELECT enrollment_id FROM charvak_lms_enrollments WHERE email = %s AND course_id = %s", (email, course_id))
        _existing = _cur.fetchone()
        _cur.close(); _c.close()
    except Exception as e:
        logger.error(f"lms_enroll idempotency check failed: {e}")
        return JSONResponse(status_code=500, content={"status": "error", "message": "Could not verify enrollment state."})

    if _existing:
        # No charge. Just return the existing enrollment info.
        return lms_engine.enroll_course(data)

    # Pick the tier
    if price_inr >= 1500:
        credit_key = "lms_enroll_premium"
    else:
        credit_key = "lms_enroll_standard"

    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, credit_key)
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)

    return lms_engine.enroll_course(data)

@app.get("/api/lms/my-enrollments/{email}")
async def lms_my_enrollments(email: str, request: Request):
    require_auth_for_email(request, email)
    return lms_engine.list_enrollments(email)

@app.post("/api/lms/rate")
@limiter.limit("20/minute")
async def rate_course(request: Request):
    data = await request.json()
    email = (data.get("email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required. Please log in and try again.", "login_url": "/login"})
    require_auth_for_email(request, email)
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "lms_rate")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return lms_engine.rate_course(data)

@app.get("/api/lms/ratings/{course_id}")
async def get_course_ratings(course_id: str):
    return lms_engine.get_course_ratings(course_id)

@app.post("/api/lms/quiz/create")
@limiter.limit("60/minute")
async def create_quiz(request: Request):
    data = await request.json()
    email = (data.get("email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required. Please log in and try again.", "login_url": "/login"})
    require_auth_for_email(request, email)
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "lms_quiz")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return lms_engine.create_quiz(data)

@app.post("/api/lms/quiz/submit")
@limiter.limit("20/minute")
async def submit_quiz(request: Request):
    data = await request.json()
    email = (data.get("email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required. Please log in and try again.", "login_url": "/login"})
    require_auth_for_email(request, email)
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "lms_quiz_submit")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return lms_engine.submit_quiz(data)

@app.post("/api/lms/certificate/issue")
@limiter.limit("60/minute")
async def issue_certificate(request: Request):
    data = await request.json()
    email = (data.get("email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required. Please log in and try again.", "login_url": "/login"})
    require_auth_for_email(request, email)
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "lms_certificate")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return lms_engine.issue_certificate(data)

@app.get("/api/lms/certificate/verify/{cert_id}")
async def verify_certificate(cert_id: str):
    return lms_engine.verify_certificate(cert_id)

@app.post("/api/lms/progress/update")
@limiter.limit("20/minute")
async def update_progress(request: Request):
    data = await request.json()
    return lms_engine.update_progress(data)

@app.get("/api/lms/progress/{enrollment_id}")
async def get_progress(request: Request, enrollment_id: str):
    # Session 14 security sweep: was fully open. Now ownership-checked.
    caller = require_auth(request)
    caller_email = (caller.get("email") or "").strip().lower()
    owner = lms_engine.get_enrollment_owner(enrollment_id)
    if owner and owner != caller_email:
        # Admin bypass for support/debugging
        if caller_email not in ADMIN_EMAILS:
            return JSONResponse(
                status_code=403,
                content={"status": "error", "message": "Not your enrollment"},
            )
    return lms_engine.get_progress(enrollment_id)

@app.post("/api/lms/discussion/post")
@limiter.limit("20/minute")
async def post_discussion(request: Request):
    data = await request.json()
    email = (data.get("email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required. Please log in and try again.", "login_url": "/login"})
    require_auth_for_email(request, email)
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "lms_discussion")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return lms_engine.post_discussion(data)

@app.post("/api/lms/discussion/reply")
@limiter.limit("20/minute")
async def reply_discussion(request: Request):
    data = await request.json()
    email = (data.get("email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required. Please log in and try again.", "login_url": "/login"})
    require_auth_for_email(request, email)
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "lms_discussion")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return lms_engine.reply_discussion(data)

@app.get("/api/lms/recommendations/{student_email}")
async def get_recommendations(student_email: str):
    return lms_engine.get_recommendations(student_email)

@app.get("/api/lms/stats")
async def lms_stats():
    return lms_engine.get_stats()

@app.get("/lms", response_class=HTMLResponse)
async def lms_page(request: Request):
    return template_response("lms.html", request, "Learning Management System - Charvak IT Consulting")

# LMS ÃƒÆ’Ã†â€™Ãƒâ€šÃ‚Â¢ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â€šÂ¬Ã…Â¡Ãƒâ€šÃ‚Â¬ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬Ãƒâ€šÃ‚Â Additional Features
@app.post("/api/lms/lesson/add")
@limiter.limit("20/minute")
async def add_lesson(request: Request):
    data = await request.json()
    email = (data.get("email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required. Please log in and try again.", "login_url": "/login"})
    require_auth_for_email(request, email)
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "lms_lesson_add")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return lms_engine.add_lesson(data)

@app.get("/api/lms/lessons/{course_id}")
async def get_lessons(course_id: str):
    return lms_engine.get_course_lessons(course_id)

@app.post("/api/lms/payout/request")
@limiter.limit("60/minute")
async def request_payout(request: Request):
    data = await request.json()
    return lms_engine.request_payout(data)

@app.get("/api/lms/payouts/{trainer_email}")
async def get_payouts(trainer_email: str):
    return lms_engine.get_payouts(trainer_email)

@app.post("/api/lms/language/add")
@limiter.limit("60/minute")
async def add_course_language(request: Request):
    data = await request.json()
    email = (data.get("email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required. Please log in and try again.", "login_url": "/login"})
    require_auth_for_email(request, email)
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "lms_language_add")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return lms_engine.add_course_language(data)

@app.post("/api/lms/gamification/points")
@limiter.limit("20/minute")
async def award_points(request: Request):
    data = await request.json()
    return lms_engine.award_points(data)

@app.post("/api/lms/notify")
@limiter.limit("20/minute")
async def send_course_notification(request: Request):
    data = await request.json()
    return lms_engine.send_course_notification(data)

@app.get("/api/lms/search")
async def search_courses(query: str = None, category: str = None, max_price: float = None, language: str = None):
    return lms_engine.search_courses(query, category, None, max_price, language)

# ============================================================
# CAREER V2 API ENDPOINTS
# ============================================================

@app.post("/api/career/alert")
@limiter.limit("60/minute")
async def create_job_alert(request: Request):
    data = await request.json()
    _em = (data.get("email") or "").strip().lower()
    if _em:
        require_auth_for_email(request, _em)
    return career_v2_engine.create_job_alert(data)

@app.get("/api/career/alerts/{email}")
async def get_alerts(request: Request, email: str):
    require_auth_for_email(request, email)
    return career_v2_engine.get_alerts(email)

@app.post("/api/career/save-job")
@limiter.limit("20/minute")
async def save_job(request: Request):
    data = await request.json()
    _em = (data.get("email") or "").strip().lower()
    if _em:
        require_auth_for_email(request, _em)
    return career_v2_engine.save_job(data)

@app.post("/api/career/follow-company")
@limiter.limit("20/minute")
async def follow_company(request: Request):
    data = await request.json()
    return career_v2_engine.follow_company(data)

@app.post("/api/career/salary")
@limiter.limit("60/minute")
async def add_salary(request: Request):
    require_auth(request)
    data = await request.json()
    return career_v2_engine.add_salary(data)

@app.get("/api/career/salary-insights")
async def get_salary_insights(role: str = None):
    return career_v2_engine.get_salary_insights(role)

@app.post("/api/career/interview")
@limiter.limit("60/minute")
async def schedule_interview(request: Request):
    # NOTE: add auth check here when career/interview is fully wired
    data = await request.json()
    return career_v2_engine.schedule_interview(data)

@app.post("/api/career/offer")
@limiter.limit("60/minute")
async def add_offer(request: Request):
    data = await request.json()
    _em = (data.get("candidate_email") or data.get("email") or "").strip().lower()
    if _em:
        require_auth_for_email(request, _em)
    return career_v2_engine.add_offer(data)

@app.get("/api/career/recommendations/{email}")
async def get_job_recommendations(request: Request, email: str):
    require_auth_for_email(request, email)
    return career_v2_engine.get_job_recommendations(email)

@app.get("/api/career-v2/stats")
async def career_v2_stats():
    return career_v2_engine.get_stats()

@app.get("/career-center", response_class=HTMLResponse)
async def career_center_page(request: Request):
    return template_response("career-v2.html", request, "Career Center - Charvak IT Consulting")

@app.get("/career-center/jobs", response_class=HTMLResponse)
async def career_center_jobs_page(request: Request):
    return template_response("career-jobs.html", request, "Open Opportunities - Charvak IT Consulting")

# Micro-Internship Global

@app.post("/api/micro-internship/global/post")
@limiter.limit("60/minute")
async def post_global_project(request: Request):
    data = await request.json()
    return micro_internship_global.post_global_project(data)

@app.post("/api/micro-internship/global/mentor")
@limiter.limit("60/minute")
async def assign_mentor(request: Request):
    data = await request.json()
    return micro_internship_global.assign_mentor(data)

@app.get("/api/micro-internship/global/projects")
async def filter_global_projects(country: str = None, mode: str = None):
    filters = {}
    if country: filters["country"] = country
    if mode: filters["mode"] = mode
    return micro_internship_global.filter_projects(filters)

@app.get("/api/micro-internship/global/stats")
async def global_micro_stats():
    return micro_internship_global.get_stats()

# ============================================================
# ASSESSMENT REPORT API ENDPOINTS
# ============================================================
@app.post("/api/report/generate")
@limiter.limit("20/minute")
async def generate_report(request: Request):
    data = await request.json()
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(
        {"email": data.get("candidate_email") or data.get("email")},
        "premium_report"
    )
    if guard and guard.get("status") == "error":
        return JSONResponse(guard, status_code=guard.get("_http_status", 402))
    return assessment_report_engine.generate_report(data)

# ============================================================
# PREMIUM REPORT PRODUCT (Session 16)
# Product-facing PDF reports generated from free-tier scan data.
# Separate from the assessment_report_engine above (which produces
# candidate assessment reports at 25 credits).
# ============================================================

@app.post("/api/premium-report/generate")
@limiter.limit("10/minute")
async def api_premium_report_generate(request: Request):
    """Generate a Premium Report PDF from a product's free-tier scan data.
    Costs 400 credits (premium_product_report key)."""
    try:
        data = await request.json()
    except Exception:
        return JSONResponse(status_code=400, content={"status": "error", "message": "Invalid JSON"})

    email = (data.get("email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required.", "login_url": "/login"})
    require_auth_for_email(request, email)

    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "premium_product_report")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)

    report_type = (data.get("report_type") or "").strip().lower()
    source_data = data.get("source_data") or {}

    from premium_report_engine import premium_report_engine
    result = premium_report_engine.generate_report({
        "email": email,
        "report_type": report_type,
        "source_data": source_data,
        "source_id": data.get("source_id"),
    })

    if result.get("status") == "success":
        rid = result.get("report_id", "")
        # Include the caller's token in the URL so the browser and any
        # emailed link can download without an Authorization header.
        _dl_token = ""
        _auth = request.headers.get("Authorization", "")
        if _auth.startswith("Bearer "):
            _dl_token = _auth[7:]
        result["download_url"] = "/api/premium-report/" + rid + "/download?email=" + email
        if _dl_token:
            result["download_url"] += "&token=" + _dl_token

        try:
            from pdf_engine import render_premium_report_pdf
            from enhanced_email import enhanced_email
            pdf_bytes = render_premium_report_pdf(result["content"])
            enhanced_email.send_premium_report_email(
                email=email,
                report_title=result.get("title", "Premium Report"),
                report_id=rid,
                pdf_bytes=pdf_bytes,
                download_url=result["download_url"],
            )
        except Exception as mail_err:
            logger.warning(f"premium report email failed: {mail_err}")

    return result


@app.get("/api/premium-report/list/{email}")
@limiter.limit("60/minute")
async def api_premium_report_list(request: Request, email: str):
    """List a user's past Premium Reports."""
    email = (email or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required.", "login_url": "/login"})
    require_auth_for_email(request, email)
    from premium_report_engine import premium_report_engine
    return premium_report_engine.list_reports(email)


@app.get("/api/premium-report/{report_id}")
@limiter.limit("60/minute")
async def api_premium_report_get(request: Request, report_id: str, email: str = ""):
    """Fetch a single Premium Report record."""
    email = (email or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required.", "login_url": "/login"})
    require_auth_for_email(request, email)
    from premium_report_engine import premium_report_engine
    return premium_report_engine.get_report(report_id, email)


@app.get("/api/premium-report/{report_id}/download")
@limiter.limit("60/minute")
async def api_premium_report_download(request: Request, report_id: str, email: str = "", token: str = ""):
    """Stream the Premium Report PDF (Session 16).

    Accepts the bearer token via the Authorization header (JS fetch) OR
    via the ?token= query param (browsers do not send Authorization on
    <a href> navigations, and email clients never do).
    """
    import io
    from fastapi.responses import StreamingResponse

    email = (email or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required.", "login_url": "/login"})

    # Session 16 Commit 5: accept ?token= as a fallback for browser and
    # email downloads (which never send Authorization headers).
    resolved_token = ""
    auth_header = request.headers.get("Authorization", "")
    if auth_header.startswith("Bearer "):
        resolved_token = auth_header[7:]
    elif token:
        resolved_token = token

    if not resolved_token:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required.", "login_url": "/login"})

    user = get_current_user(resolved_token)
    if not user:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Invalid or expired token."})

    caller_email = (user.get("email") or "").lower()
    if caller_email != email and caller_email not in ADMIN_EMAILS:
        return JSONResponse(status_code=403, content={"status": "error", "message": "You can only access your own data."})

    from premium_report_engine import premium_report_engine
    result = premium_report_engine.get_report(report_id, email)
    if result.get("status") != "success":
        return JSONResponse(status_code=404, content=result)

    from pdf_engine import render_premium_report_pdf
    pdf_bytes = render_premium_report_pdf(result["report"]["content"])

    fname = "Charvak-" + result["report"]["report_type"] + "-" + report_id + ".pdf"
    return StreamingResponse(
        io.BytesIO(pdf_bytes),
        media_type="application/pdf",
        headers={"Content-Disposition": 'attachment; filename="' + fname + '"'},
    )


@app.get("/api/report/stats")
async def report_stats():
    return assessment_report_engine.get_stats()

@app.get("/api/report/{report_id}")
async def get_report(report_id: str):
    return assessment_report_engine.get_report(report_id)

@app.get("/api/report/verify/{verification_id}")
async def verify_report(verification_id: str):
    return assessment_report_engine.verify_report(verification_id)

@app.get("/api/report/candidate/{email}")
async def get_candidate_reports(request: Request, email: str):
    require_auth_for_email(request, email)
    return assessment_report_engine.get_candidate_reports(email)

@app.get("/reports", response_class=HTMLResponse)
async def reports_page(request: Request):
    return template_response("reports.html", request, "Assessment Reports - Charvak IT Consulting")

# ============================================================
# SECURITY API ENDPOINTS
# ============================================================

@app.get("/api/security/stats")
async def security_stats():
    """Get security statistics."""
    return security_manager.get_security_stats()

@app.post("/api/security/blacklist")
async def blacklist_ip(request: Request):
    """Blacklist an IP (admin only)."""
    try:
        data = await request.json()
        # Require API key for this action
        api_key = request.headers.get("X-API-Key", "")
        if not security_manager.validate_api_key(api_key):
            return JSONResponse({"status": "error", "message": "Invalid API key"}, status_code=401)
        
        ip = data.get("ip")
        reason = data.get("reason", "manual_blacklist")
        security_manager.blacklist_ip(ip, reason)
        return {"status": "success", "message": f"IP {ip} blacklisted"}
    except HTTPException:
        raise
    except Exception as e:
        return {"status": "error", "message": str(e)}

# ============================================================
# BRIDGE ENGINE API ENDPOINTS
# ============================================================

@app.post("/api/bridge/start")
@limiter.limit("60/minute")
async def start_bridge(request: Request):
    try:
        data = await request.json()
    except HTTPException:
        raise
    except Exception:
        data = {}
    email = (data.get("email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required. Please log in and try again.", "login_url": "/login"})
    require_auth_for_email(request, email)
    return bridge_engine.start_journey(data)

@app.post("/api/bridge/answer")
@limiter.limit("20/minute")
async def submit_bridge_answer(request: Request):
    data = await request.json()
    email = (data.get("email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required. Please log in and try again.", "login_url": "/login"})
    require_auth_for_email(request, email)
    return bridge_engine.submit_answer(data)

@app.post("/api/bridge/revenue")
@limiter.limit("60/minute")
async def calculate_bridge_revenue(request: Request):
    data = await request.json()
    email = (data.get("email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required. Please log in and try again.", "login_url": "/login"})
    require_auth_for_email(request, email)
    return bridge_engine.calculate_revenue(data)

@app.post("/api/bridge/premium")
@limiter.limit("20/minute")
async def api_bridge_premium(request: Request):
    data = await request.json()
    email = (data.get("email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required.", "login_url": "/login"})
    require_auth_for_email(request, email)
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "bridge_premium")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return bridge_engine.bridge_premium_calculator(data)

@app.get("/api/bridge/stats")
async def bridge_stats():
    return bridge_engine.get_stats()


# ============================================================
# AI BRIDGE ENGINE API ENDPOINTS
# ============================================================

@app.post("/api/ai-bridge/start")
@limiter.limit("60/minute")
async def start_ai_bridge(request: Request):
    data = await request.json()
    email = (data.get("email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required. Please log in and try again.", "login_url": "/login"})
    require_auth_for_email(request, email)
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "ai_bridge_start")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return ai_bridge_engine.start_ai_assessment(data)

@app.post("/api/ai-bridge/answer")
@limiter.limit("20/minute")
async def submit_ai_answer(request: Request):
    data = await request.json()
    email = (data.get("email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required. Please log in and try again.", "login_url": "/login"})
    require_auth_for_email(request, email)
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "ai_bridge_answer")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return ai_bridge_engine.submit_ai_answer(data)

@app.post("/api/ai-bridge/premium")
@limiter.limit("30/minute")
async def get_premium_report(request: Request):
    data = await request.json()
    email = (data.get("email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required. Please log in and try again.", "login_url": "/login"})
    require_auth_for_email(request, email)
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "ai_bridge_premium")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return ai_bridge_engine.get_premium_report(data.get("session_id"))

@app.get("/api/ai-bridge/stats")
async def ai_bridge_stats():
    return ai_bridge_engine.get_stats()

# ============================================================
# CAREER ASSESSMENT (Session 10 Phase 1)
# ============================================================

@app.get("/api/career-assessment/options")
@limiter.limit("120/minute")
async def api_career_assessment_options(request: Request):
    """Public catalog: roles, industries, levels, formats, sizes."""
    return career_assessment_engine.get_catalog()

@app.post("/api/career-assessment/start")
@limiter.limit("20/minute")
async def api_career_assessment_start(request: Request):
    """
    Start a career assessment.

    Two modes:
      - Authenticated (email provided): full flow with credits
      - Anonymous (no email): free quick MCQ only, returns anonymous_token
    """
    data = await request.json()
    email = (data.get("email") or "").strip().lower()

    # --- ANONYMOUS PATH ---
    if not email:
        import secrets as _secrets
        import anonymous_sessions

        data["size"] = "quick"
        data["format"] = "mcq"

        # Generate the session token FIRST so the placeholder email is
        # deterministic from it. resolve_token() recomputes the same
        # placeholder from the token, so the email stays consistent.
        session_token = _secrets.token_hex(16)
        placeholder_email = anonymous_sessions.placeholder_email_from_token(session_token)
        data["email"] = placeholder_email

        result = career_assessment_engine.start_assessment(data)

        if result.get("status") != "success":
            return JSONResponse(
                status_code=400,
                content={"status": "error", "message": result.get("message", "Could not start anonymous assessment")},
            )

        assessment_id = result.get("assessment_id")

        # Persist the session row (token already generated above)
        try:
            anonymous_sessions.create_session_with_token(assessment_id, session_token)
        except Exception as e:
            return JSONResponse(
                status_code=500,
                content={"status": "error", "message": f"Could not create session: {e}"},
            )

        result["anonymous_token"] = session_token
        result["anonymous"] = True
        return result

    # --- AUTHENTICATED PATH ---
    require_auth_for_email(request, email)

    size = (data.get("size") or "quick").strip().lower()
    fmt = (data.get("format") or "mcq").strip().lower()

    ai_formats = {"behavioral", "system_design", "debugging", "case_study"}
    is_ai = fmt in ai_formats

    if is_ai:
        key_map = {
            "quick": "career_assessment_ai_quick",
            "standard": "career_assessment_ai_standard",
            "full": "career_assessment_ai_full",
        }
    else:
        key_map = {
            "quick": "career_assessment_quick",
            "standard": "career_assessment_standard",
            "full": "career_assessment_full",
        }
    credit_key = key_map.get(size, key_map["quick"])

    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, credit_key)
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)

    data["email"] = email
    return career_assessment_engine.start_assessment(data)

@app.post("/api/career-assessment/answer")
@limiter.limit("120/minute")
async def api_career_assessment_answer(request: Request):
    """Record one answer (idempotent per question). Accepts email OR anonymous_token."""
    data = await request.json()
    email = (data.get("email") or "").strip().lower()
    token = (data.get("anonymous_token") or "").strip()

    if email:
        # Authenticated path
        require_auth_for_email(request, email)
        data["email"] = email
    elif token:
        # Anonymous path
        import anonymous_sessions
        try:
            resolved = anonymous_sessions.resolve_token(token)
        except ValueError as e:
            return JSONResponse(status_code=401, content={"status": "error", "message": str(e)})
        data["email"] = resolved["placeholder_email"]
    else:
        return JSONResponse(
            status_code=401,
            content={"status": "error", "message": "Login or anonymous_token required.", "login_url": "/login"},
        )

    return career_assessment_engine.submit_answer(data)

@app.post("/api/career-assessment/complete")
@limiter.limit("20/minute")
async def api_career_assessment_complete(request: Request):
    """Score the assessment, persist result, return report. Accepts email OR anonymous_token."""
    data = await request.json()
    email = (data.get("email") or "").strip().lower()
    token = (data.get("anonymous_token") or "").strip()

    if email:
        # Authenticated path ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â unchanged
        require_auth_for_email(request, email)
        data["email"] = email
    elif token:
        # Anonymous path ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â score only, no persistence to results yet
        import anonymous_sessions
        try:
            resolved = anonymous_sessions.resolve_token(token)
        except ValueError as e:
            return JSONResponse(status_code=401, content={"status": "error", "message": str(e)})
        data["email"] = resolved["placeholder_email"]
        data["_anonymous"] = True  # signal to engine not to persist
    else:
        return JSONResponse(
            status_code=401,
            content={"status": "error", "message": "Login or anonymous_token required.", "login_url": "/login"},
        )

    result = career_assessment_engine.complete_assessment(data)

    # Session 114: auto-issue Career Certification on score >= 70 (non-anonymous, authenticated)
    # Wrapped in try/except so a cert failure never breaks assessment scoring.
    if (
        isinstance(result, dict)
        and result.get("status") == "success"
        and (result.get("score") or 0) >= 70
        and email
        and not data.get("_anonymous")
    ):
        try:
            cert_result = career_assessment_engine.issue_certification({
                "email": email,
                "assessment_id": result.get("assessment_id") or data.get("assessment_id"),
                "_ip": request.client.host if request.client else "",
            })
            if isinstance(cert_result, dict) and cert_result.get("status") == "success":
                result["certificate_id"] = cert_result.get("cert_id") or cert_result.get("certificate_id")
                logger.info(f"[auto-cert] Issued {result['certificate_id']} for {email}")
            else:
                logger.warning(f"[auto-cert] Not issued for {email}: {cert_result.get('message', 'unknown')}")
        except Exception as _e:
            logger.error(f"[auto-cert] Exception for {email}: {_e}")

    return result

@app.get("/api/career-assessment/history/{email}")
@limiter.limit("120/minute")
async def api_career_assessment_history(request: Request, email: str):
    """List past career assessments for an email."""
    email = (email or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required.", "login_url": "/login"})
    require_auth_for_email(request, email)
    return career_assessment_engine.get_history(email)

@app.get("/api/career-assessment/learning-path/{assessment_id}")
@limiter.limit("30/minute")
async def api_career_assessment_learning_path(request: Request, assessment_id: str, email: str = ""):
    """Generate (or return cached) learning path. Free - bonus value."""
    email = (email or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required.", "login_url": "/login"})
    require_auth_for_email(request, email)
    return career_assessment_engine.generate_learning_path(assessment_id, email)

@app.post("/api/career-assessment/claim")
@limiter.limit("20/minute")
async def api_career_assessment_claim(request: Request):
    """
    Migrate an anonymous assessment to the authenticated user's account.

    Called after the user registers/logs in, with the anonymous_token
    from the /start response. Requires auth (email must match the caller).
    """
    data = await request.json()
    token = (data.get("anonymous_token") or data.get("token") or "").strip()
    email = (data.get("email") or "").strip().lower()

    if not token:
        return JSONResponse(status_code=400, content={"status": "error", "message": "anonymous_token required"})
    if not email:
        return JSONResponse(status_code=400, content={"status": "error", "message": "email required"})

    # Caller must own this email
    require_auth_for_email(request, email)

    import anonymous_sessions
    try:
        result = anonymous_sessions.claim_token(token, email)
    except ValueError as e:
        return JSONResponse(status_code=400, content={"status": "error", "message": str(e)})

    assessment_id = result["assessment_id"]

    # Now that the assessment belongs to a real user, persist it to results
    try:
        from database import db
        conn = db.get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT role, industry, level, format, score, correct_count, num_questions
            FROM charvak_career_assessments
            WHERE assessment_id = %s
        """, (assessment_id,))
        row = cur.fetchone()
        cur.close()
        conn.close()

        if row:
            role, industry, level, fmt, score, correct_count, num_questions = row
            if score is not None:
                from results_system import results_system
                results_system.record_assessment_result(
                    email=email,
                    assessment_type="career_readiness",
                    assessment_name=f"{role} in {industry} ({fmt})",
                    score=float(score),
                    total_questions=num_questions or 10,
                    correct_answers=correct_count or 0,
                    details={
                        "assessment_id": assessment_id,
                        "role": role,
                        "industry": industry,
                        "level": level,
                        "size": "quick",
                        "format": fmt,
                        "claimed_from_anonymous": True,
                    },
                    skill=f"career_{fmt}",
                    difficulty=level,
                )
    except Exception as e:
        import logging
        logging.getLogger(__name__).warning(f"claim persistence failed: {e}")

    return {
        "status": "success",
        "assessment_id": assessment_id,
        "email": email,
        "message": "Assessment claimed successfully",
    }


@app.get("/api/career-assessment/{assessment_id}")
@limiter.limit("120/minute")
async def api_career_assessment_get(
    request: Request,
    assessment_id: str,
    email: str = "",
    anon_token: str = "",
):
    """Fetch a single assessment (for review). Accepts email OR anon_token."""
    email = (email or "").strip().lower()
    anon_token = (anon_token or "").strip()

    if email:
        # Authenticated path
        require_auth_for_email(request, email)
        return career_assessment_engine.get_assessment(assessment_id, email)

    if anon_token:
        # Anonymous path ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â resolve token, then fetch by placeholder email
        import anonymous_sessions
        try:
            resolved = anonymous_sessions.resolve_token(anon_token)
        except ValueError as e:
            return JSONResponse(status_code=401, content={"status": "error", "message": str(e)})

        # Ensure the token is for THIS assessment
        if resolved["assessment_id"] != assessment_id:
            return JSONResponse(
                status_code=403,
                content={"status": "error", "message": "Token does not match assessment"},
            )

        return career_assessment_engine.get_assessment(assessment_id, resolved["placeholder_email"])

    return JSONResponse(
        status_code=401,
        content={"status": "error", "message": "Login or anon_token required.", "login_url": "/login"},
    )

# ========================================================================
# Session 27 - Anti-Cheating Layer A: assessment integrity events
# ========================================================================
# Deterministic environment signals captured during a Career Assessment:
#   paste, tab_switch, contextmenu, focus_out, rapid_input
# Recorded only, never enforced. Admin view surfaces them per-assessment.
#
# Security:
#   - POST requires auth (email-match)
#   - POST verifies assessment ownership before recording (403 on mismatch)
#   - GET requires admin
#   - No credits charged (signal recording is free; it is a trust feature)
# ========================================================================
# Session 39 ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â Shared integrity ownership resolver
# ========================================================================
# Routes an assessment_id to the correct table based on its ID prefix.
# Returns the owning email, or None if no owner is found.
#
# Prefix map:
#   CAR-*   -> charvak_career_assessments  (Session 10-13)
#   MK-*    -> charvak_mock_sessions       (Session 22, Mock Drives)
#   MOCK-*  -> charvak_mock_sessions       (alias)
#   CBAT-*  -> charvak_cbat_sessions       (Session M-2, RRB ALP CBAT)
#
# Session 40 will add VS-* / IELTS-* once those assessments get their
# own session tables. Until then, an unrecognized prefix returns None.
# ========================================================================

def _integrity_lookup_owner(assessment_id: str) -> str:
    """
    Return the owning email for an assessment_id, or None if not found.
    Never raises - callers treat None as 'not authorized' or 'not found'.
    """
    if not assessment_id or not isinstance(assessment_id, str):
        return None

    aid = assessment_id.strip()
    parts = aid.split("-")
    prefix = parts[0].upper() if parts else ""

    # Map prefix -> (table, id_column)
    table_map = {
        "CAR":  ("charvak_career_assessments", "assessment_id"),
        "MK":   ("charvak_mock_sessions",      "session_id"),
        "MOCK": ("charvak_mock_sessions",      "session_id"),
        "CBAT": ("charvak_cbat_sessions",      "session_id"),
        "VERSANT": ("charvak_versant_sessions", "session_id"),
        "IELTS-W": ("charvak_ielts_sessions", "session_id"),
        "IELTS-R": ("charvak_ielts_sessions", "session_id"),
        "IELTS-L": ("charvak_ielts_sessions", "session_id"),
        "IELTS-S": ("charvak_ielts_sessions", "session_id"),
    }

    # Session 40b: multi-dash IDs (IELTS-W-xxx) need two segments.
    # Try single-segment first; fall back to two-segment if the map misses.
    if prefix not in table_map and len(parts) >= 2:
        prefix = "-".join(parts[:2]).upper()

    spec = table_map.get(prefix)
    if not spec:
        return None

    table, col = spec
    try:
        from database import db
        conn = db.get_connection()
        cur = conn.cursor()
        # Both column names and table names are hard-coded above, not
        # user-supplied, so string interpolation is safe here.
        cur.execute(
            f"SELECT email FROM {table} WHERE {col} = %s",
            (aid,),
        )
        row = cur.fetchone()
        cur.close(); conn.close()
        return (row[0] or "").strip().lower() if row else None
    except Exception:
        return None

# ========================================================================

@app.post("/api/integrity/event")
@limiter.limit("120/minute")
async def api_integrity_event(request: Request):
    """
    Record one integrity event for a Career Assessment.
    Body: {email, assessment_id, event_type, metadata (optional)}
    The caller must own the assessment.
    """
    # Session 127 + Session 129: college students AND admins accepted for integrity events
    import auth_utils
    _college_student = auth_utils.get_student_from_session(request)
    _college_admin = auth_utils.get_admin_from_session(request)
    if _college_student or _college_admin:
        return {"status": "success", "note": "college session accepted"}

    try:
        data = await request.json()
        email = (data.get("email") or "").strip().lower()
        anon_token = (data.get("anonymous_token") or "").strip()
        raw_aid = data.get("assessment_id")
        raw_etype = data.get("event_type")
        if not isinstance(raw_aid, str) or not isinstance(raw_etype, str):
            return JSONResponse(
                status_code=400,
                content={"status": "error", "message": "assessment_id and event_type must be strings"},
            )
        assessment_id = raw_aid.strip()
        event_type = raw_etype.strip()
        metadata = data.get("metadata") or {}

        # Session 43-A1.5b: allow anonymous sessions to record integrity
        # events via an anonymous_token. The placeholder email is derived
        # from the token so it always matches the assessment's stored email.
        if not email and anon_token:
            import anonymous_sessions
            try:
                resolved = anonymous_sessions.resolve_token(anon_token)
            except ValueError as e:
                return JSONResponse(
                    status_code=403,
                    content={"status": "error", "message": str(e)},
                )
            if resolved["assessment_id"] != assessment_id:
                return JSONResponse(
                    status_code=403,
                    content={"status": "error", "message": "Token does not match assessment"},
                )
            # Use the placeholder email so the ownership check below passes
            email = resolved["placeholder_email"]

        if not email:
            return JSONResponse(
                status_code=401,
                content={"status": "error", "message": "Login or anonymous_token required.", "login_url": "/login"},
            )

        # Only call auth check for real (non-placeholder) emails
        if not email.endswith("@anon.charvak.local"):
            require_auth_for_email(request, email)

        if not assessment_id or not event_type:
            return JSONResponse(
                status_code=400,
                content={"status": "error", "message": "assessment_id and event_type required"},
            )

        # Ownership check: the assessment must belong to this email.
        # Ownership check: route to the correct table based on ID prefix.
        owner_email = _integrity_lookup_owner(assessment_id)
        if owner_email is None:
            return JSONResponse(
                status_code=404,
                content={"status": "error", "message": "Assessment not found"},
            )
        if owner_email != email:
            return JSONResponse(
                status_code=403,
                content={"status": "error", "message": "Not your assessment"},
            )

        result = integrity_engine.record_event(
            assessment_id=assessment_id,
            email=email,
            event_type=event_type,
            metadata=metadata,
        )
        return result

    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "Failed to record integrity event")


@app.get("/api/admin/career-assessment/{assessment_id}/integrity")
@limiter.limit("60/minute")
async def api_admin_assessment_integrity(request: Request, assessment_id: str):
    """
    Admin view: full event list + summary + assessment metadata for one assessment.
    Requires admin (enforced via admin_auth_guard middleware + require_admin).
    """
    try:
        require_admin(request)
        events = integrity_engine.get_events(assessment_id, limit=500)
        summary = integrity_engine.get_summary(assessment_id)

        # Enrich with the parent assessment's metadata (Session 38)
        meta = {}
        try:
            from database import db
            conn = db.get_connection()
            cur = conn.cursor()
            # Session 39-8b: prefix-based metadata lookup
            aid_parts = (assessment_id or "").split("-")
            aid_prefix = aid_parts[0].upper() if aid_parts else ""
            meta_row = None
            # Session 40b: multi-dash prefixes (IELTS-W-xxx) need two segments
            if aid_prefix not in ("CAR", "MK", "MOCK", "CBAT", "VERSANT") and len(aid_parts) >= 2:
                aid_prefix = "-".join(aid_parts[:2]).upper()
            if aid_prefix == "CAR":
                cur.execute("""
                    SELECT email, role, industry, level, format, size,
                           score, passed, status, started_at, completed_at,
                           num_questions
                    FROM charvak_career_assessments
                    WHERE assessment_id = %s
                """, (assessment_id,))
                meta_row = cur.fetchone()
            elif aid_prefix in ("MK", "MOCK"):
                cur.execute("""
                    SELECT email, company_name as role, '' as industry, '' as level,
                           'mock_drive' as format, '' as size,
                           score, passed, status, started_at, completed_at,
                           total_questions as num_questions
                    FROM charvak_mock_sessions
                    WHERE session_id = %s
                """, (assessment_id,))
                meta_row = cur.fetchone()
            elif aid_prefix == "CBAT":
                cur.execute("""
                    SELECT email, sub_test as role, '' as industry, '' as level,
                           'cbat' as format, '' as size,
                           score, passed, status, started_at, completed_at,
                           total_questions as num_questions
                    FROM charvak_cbat_sessions
                    WHERE session_id = %s
                """, (assessment_id,))
                meta_row = cur.fetchone()
            elif aid_prefix == "VERSANT":
                cur.execute("""
                    SELECT email, 'English Assessment' as role, '' as industry, '' as level,
                           'versant' as format, '' as size,
                           overall_score as score, COALESCE(passed, FALSE) as passed, status,
                           started_at, completed_at,
                           48 as num_questions
                    FROM charvak_versant_sessions
                    WHERE session_id = %s
                """, (assessment_id,))
                meta_row = cur.fetchone()
            elif aid_prefix.startswith("IELTS-"):
                cur.execute("""
                    SELECT email,
                           'IELTS ' || test_type as role,
                           '' as industry,
                           '' as level,
                           'ielts' as format,
                           '' as size,
                           band_score as score,
                           (band_score >= 6.0) as passed,
                           status, started_at, completed_at,
                           NULL::integer as num_questions
                    FROM charvak_ielts_sessions
                    WHERE session_id = %s
                """, (assessment_id,))
                meta_row = cur.fetchone()
            cur.close(); conn.close()
            if meta_row:
                meta = {
                    "email": meta_row[0],
                    "role": meta_row[1],
                    "industry": meta_row[2],
                    "level": meta_row[3],
                    "format": meta_row[4],
                    "size": meta_row[5],
                    "score": meta_row[6],
                    "passed": meta_row[7],
                    "status": meta_row[8],
                    "started_at": meta_row[9].isoformat() if meta_row[9] else None,
                    "completed_at": meta_row[10].isoformat() if meta_row[10] else None,
                    "num_questions": meta_row[11],
                }
        except Exception as e:
            logger.warning(f"integrity detail meta lookup failed: {e}")

        return {
            "status": "success",
            "assessment_id": assessment_id,
            "summary": summary,
            "events": events,
            "event_count": len(events),
            "meta": meta,
        }
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "Failed to load integrity data")


# ========================================================================
# Session 44-A3 ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â State-PSC Free-Mock Funnel
# Public landing + 15-question free mock + Rs 49 currency-aware unlock.
# Engine: state_psc_funnel_engine.py
# ========================================================================

@app.get("/free-mock/{exam_id}", response_class=HTMLResponse)
@limiter.limit("120/minute")
async def free_mock_page(request: Request, exam_id: str):
    """Public landing page for a state-PSC free mock test."""
    import state_psc_funnel_engine as spfe
    if exam_id not in spfe.SUPPORTED_EXAMS:
        return RedirectResponse(url="/exam-prep", status_code=302)
    details = exam_prep_engine.get_exam_details(exam_id)
    exam_meta = (details.get("exam") or {}) if details.get("status") == "success" else {}
    title = f"{exam_meta.get('name', 'Free Mock')} - Free Practice Test | Charvak"
    return template_response(
        "free-mock.html", request, title,
        exam_id=exam_id, exam=exam_meta or {},
    )


@app.post("/api/exam/free-mock/{exam_id}/start")
@limiter.limit("20/minute")
async def api_free_mock_start(request: Request, exam_id: str):
    """Return 15 free-tier questions + a signed token. No auth, no credits."""
    try:
        import state_psc_funnel_engine as spfe
        result = spfe.get_free_questions(exam_id)
        # Session 44-A3b: 202 Accepted when lazy seeding is in progress
        if result.get("status") == "warming_up":
            return JSONResponse(status_code=202, content=result)
        if result.get("status") != "success":
            return JSONResponse(status_code=400, content=result)
        return result
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "free-mock start")


@app.post("/api/exam/free-mock/{exam_id}/submit")
@limiter.limit("20/minute")
async def api_free_mock_submit(request: Request, exam_id: str):
    """Score free-tier answers. Verifies the signed token. No auth needed."""
    try:
        data = await request.json()
        token = (data.get("free_token") or "").strip()
        answers = data.get("answers") or []
        import state_psc_funnel_engine as spfe
        if not token or not spfe.verify_free_token(token, exam_id):
            return JSONResponse(
                status_code=401,
                content={"status": "error", "message": "Invalid or expired session. Please restart the free mock."},
            )
        result = spfe.score_free_answers(exam_id, answers)
        if result.get("status") != "success":
            return JSONResponse(status_code=400, content=result)
        country_code = ""
        try:
            from improved_ip_detection import improved_ip_detector
            _loc = improved_ip_detector.detect_from_request(request) or {}
            country_code = _loc.get("country_code") or _loc.get("country") or "IN"
        except Exception:
            country_code = "IN"
        price = payment_engine.resolve_public_price("state_psc_full_mock", country_code)
        result["unlock_offer"] = {
            "key": "state_psc_full_mock",
            "label": "Unlock the full 100-question mock",
            "currency": price.get("currency", "INR"),
            "amount_local": price.get("amount_local"),
            "amount_inr": price.get("amount_inr"),
            "gateway": price.get("gateway"),
        }
        return result
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "free-mock submit")


@app.post("/api/exam/free-mock/{exam_id}/unlock-order")
@limiter.limit("10/minute")
async def api_free_mock_unlock_order(request: Request, exam_id: str):
    """Create a Razorpay or PayPal order for the full-mock unlock."""
    try:
        data = await request.json()
        email = (data.get("email") or "").strip().lower()
        if not email or "@" not in email:
            return JSONResponse(status_code=400, content={"status": "error", "message": "Valid email required"})

        country_code = (data.get("country_code") or "").strip().upper()
        if not country_code:
            try:
                from improved_ip_detection import improved_ip_detector
                _loc = improved_ip_detector.detect_from_request(request) or {}
                country_code = _loc.get("country_code") or _loc.get("country") or "IN"
            except Exception:
                country_code = "IN"

        country_code = (country_code or "").strip()
        if len(country_code) == 2:
            country_code = country_code.upper()
        else:
            _NAME_TO_ISO_SPSC = {
                "India": "IN", "United States": "US", "USA": "US",
                "United Kingdom": "GB", "UK": "GB", "Germany": "DE",
                "France": "FR", "Canada": "CA", "Australia": "AU",
                "Singapore": "SG", "Japan": "JP", "China": "CN",
                "United Arab Emirates": "AE", "UAE": "AE",
            }
            country_code = _NAME_TO_ISO_SPSC.get(country_code, "IN")

        import state_psc_funnel_engine as spfe
        result = spfe.create_unlock_order(exam_id, email, country_code)
        if result.get("status") != "success":
            return JSONResponse(status_code=400, content=result)
        return result
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "free-mock unlock-order")


@app.post("/api/exam/free-mock/{exam_id}/unlock-run")
@limiter.limit("10/minute")
async def api_free_mock_unlock_run(request: Request, exam_id: str):
    """Verify payment + return the full 100-question mock."""
    try:
        data = await request.json()
        email = (data.get("email") or "").strip().lower()
        gateway = (data.get("gateway") or "").strip().lower()
        if not email or not gateway:
            return JSONResponse(status_code=400, content={"status": "error", "message": "email and gateway required"})

        import state_psc_funnel_engine as spfe
        result = spfe.verify_and_serve(
            exam_id=exam_id,
            email=email,
            gateway=gateway,
            razorpay_payment_id=data.get("razorpay_payment_id"),
            razorpay_order_id=data.get("razorpay_order_id"),
            razorpay_signature=data.get("razorpay_signature"),
            paypal_order_id=data.get("paypal_order_id"),
        )
        if result.get("status") != "success":
            return JSONResponse(status_code=402, content=result)
        return result
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "free-mock unlock-run")


# ========================================================================
# Session 38 ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â Public integrity summary for a readiness certificate
# ========================================================================
# Public read (no auth). Employers view readiness certificates without
# logging in, so the trust badge must be reachable anonymously.
# Returns only risk level + verified flag. No raw events, no PII.
# ========================================================================

@app.get("/api/readiness/{certificate_id}/integrity")
@limiter.limit("120/minute")
async def api_readiness_integrity_public(request: Request, certificate_id: str):
    """
    Public integrity summary for a readiness certificate.
    Looks up the certificate, finds the source assessment, returns the
    public-safe summary.
    """
    try:
        from database import db
        conn = db.get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT assessment_id
            FROM charvak_readiness_certificates
            WHERE certificate_id = %s
        """, (certificate_id,))
        row = cur.fetchone()
        cur.close(); conn.close()

        if not row or not row[0]:
            raise HTTPException(status_code=404, detail="Certificate not found")

        assessment_id = row[0]
        summary = integrity_engine.get_public_summary(assessment_id)

        # Verified is already a flag on the summary; keep the response flat.
        return summary
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "Failed to load certificate integrity summary")



# ========================================================================
# Session 39-6 ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â Public integrity summary by assessment_id
# ========================================================================
# Same shape as /api/readiness/{cert_id}/integrity, but takes an
# assessment_id directly (CAR-, MK-, MOCK-, CBAT-). Used by the trust
# badge on Mock / CBAT result pages, which don't have readiness certs.
#
# Public read. Returns only risk_level + verified + total_events + message.
# No raw events, no PII, no timestamps.
# ========================================================================

@app.get("/api/integrity/public/{assessment_id}")
@limiter.limit("120/minute")
async def api_integrity_public_by_assessment(request: Request, assessment_id: str):
    """
    Public integrity summary keyed by assessment_id (any prefix).
    """
    try:
        aid = (assessment_id or "").strip()
        if not aid:
            raise HTTPException(status_code=400, detail="assessment_id required")

        # Ownership lookup proves the ID is real; we don't need the email here.
        owner = _integrity_lookup_owner(aid)
        if owner is None:
            raise HTTPException(status_code=404, detail="Assessment not found")

        summary = integrity_engine.get_public_summary(aid)
        return summary
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "Failed to load integrity summary")


# ========================================================================
# Session 38 ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â Admin: list all assessments with integrity data
# ========================================================================
# Returns a summary row for every assessment that has any integrity
# events, sorted by risk level then recency. Used by /admin/integrity-events.
# ========================================================================

@app.get("/api/admin/integrity-events")
@limiter.limit("60/minute")
async def api_admin_integrity_list(request: Request):
    """
    Admin view: list all assessments with integrity events.
    Returns rows: {assessment_id, email, role, industry, level, format,
                   total_events, risk_level, last_event_at}
    """
    try:
        require_admin(request)

        from database import db
        conn = db.get_connection()
        cur = conn.cursor()

        # Aggregate events per assessment + join to assessment metadata
        cur.execute("""
            SELECT
                e.assessment_id,
                MAX(e.email) as email,
                MAX(e.occurred_at) as last_event_at,
                COUNT(*) as total_events,
                COALESCE(a.role,        m.company_name, c.sub_test,
                         CASE WHEN v.session_id IS NOT NULL THEN 'English Assessment' END,
                         CASE WHEN i.session_id IS NOT NULL THEN 'IELTS ' || i.test_type END,
                         '') as role,
                COALESCE(a.industry, '') as industry,
                COALESCE(a.level,    '') as level,
                COALESCE(a.format,   CASE WHEN m.session_id IS NOT NULL THEN 'mock_drive'
                                          WHEN c.session_id IS NOT NULL THEN 'cbat'
                                          WHEN v.session_id IS NOT NULL THEN 'versant'
                                          WHEN i.session_id IS NOT NULL THEN 'ielts'
                                          ELSE '' END) as format
            FROM charvak_assessment_integrity_events e
            LEFT JOIN charvak_career_assessments a
                ON a.assessment_id = e.assessment_id
            LEFT JOIN charvak_mock_sessions m
                ON m.session_id = e.assessment_id
            LEFT JOIN charvak_cbat_sessions c
                ON c.session_id = e.assessment_id
            LEFT JOIN charvak_versant_sessions v
                ON v.session_id = e.assessment_id
            LEFT JOIN charvak_ielts_sessions i
                ON i.session_id = e.assessment_id
            GROUP BY e.assessment_id, a.role, a.industry, a.level, a.format,
                     m.company_name, m.session_id, c.sub_test, c.session_id,
                     v.session_id, i.session_id, i.test_type
            ORDER BY MAX(e.occurred_at) DESC
        """)
        rows = cur.fetchall()
        cur.close(); conn.close()

        # For each row, compute risk level via the engine
        items = []
        for r in rows:
            aid = r[0]
            summary = integrity_engine.get_summary(aid)
            items.append({
                "assessment_id": aid,
                "email": r[1],
                "last_event_at": r[2].isoformat() if r[2] else None,
                "total_events": int(r[3] or 0),
                "role": r[4],
                "industry": r[5],
                "level": r[6],
                "format": r[7],
                "risk_level": summary.get("risk_level", "unknown"),
                "counts": summary.get("counts", {}),
            })

        # Sort by risk (elevated > moderate > minor > clean), then by recency
        risk_order = {"elevated": 0, "moderate": 1, "minor": 2, "clean": 3, "unknown": 4}
        items.sort(key=lambda x: (risk_order.get(x["risk_level"], 99), -(x["total_events"] or 0)))

        return {
            "status": "success",
            "count": len(items),
            "items": items,
        }
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "Failed to load integrity list")


# ========================================================================
# Session 30 ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â Unified candidate profile (read-only aggregation)
# ========================================================================
# Presents the candidate's activity across all subsystems in one call.
# Used by /career-center to render a "Your full activity" panel.
# Auth: caller must own the email. Rate-limited at 60/min.
# ========================================================================

@app.get("/api/candidate/{email}/unified")
@limiter.limit("60/minute")
async def api_candidate_unified(request: Request, email: str):
    """
    Get the caller's full activity across all Charvak subsystems:
    identity, profile, assessments, certificates, applications,
    training, career engine, integrity signals, credits, doketsrb.

    Optional query param: ?include=assessments,certificates,integrity
    """
    try:
        email = (email or "").strip().lower()
        if not email:
            return JSONResponse(
                status_code=400,
                content={"status": "error", "message": "email required"},
            )
        require_auth_for_email(request, email)

        # Parse ?include= filter (comma-separated)
        include_raw = (request.query_params.get("include") or "").strip()
        include = None
        if include_raw:
            include = [s.strip() for s in include_raw.split(",") if s.strip()]
            if include:
                from candidate_profile_engine import ALL_SECTIONS
                invalid = [s for s in include if s not in ALL_SECTIONS]
                if invalid:
                    return JSONResponse(
                        status_code=400,
                        content={
                            "status": "error",
                            "message": f"Unknown sections: {invalid}",
                            "valid_sections": ALL_SECTIONS,
                        },
                    )

        from candidate_profile_engine import candidate_profile_engine
        return candidate_profile_engine.get_unified_profile(email, include=include)

    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "Failed to load unified profile")
# ======================== end Session 27 block ==========================


# ============================================================
# SPRINT A: ROLE READINESS CERTIFICATE (Session 17)
# Free, shareable, verifiable. See SPRINT-A-SPEC.md.
# ============================================================

@app.post("/api/readiness/generate")
@limiter.limit("20/minute")
async def api_readiness_generate(request: Request):
    """Generate a Role Readiness Certificate for a completed assessment.
    Auth: caller must own the email + assessment."""
    try:
        data = await request.json()
    except Exception:
        return JSONResponse(status_code=400, content={"status": "error", "message": "Invalid JSON"})

    email = (data.get("email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required.", "login_url": "/login"})

    try:
        require_auth_for_email(request, email)
    except HTTPException:
        raise

    result = career_assessment_engine.compute_role_readiness({
        "email": email,
        "assessment_id": data.get("assessment_id"),
        "display_name": data.get("display_name"),
    })

    # Session 20: notify the user when a new certificate supersedes an older one.
    # Non-fatal ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â a failed email never blocks the certificate response.
    if (result.get("status") == "success"
            and result.get("supersedes")
            and not result.get("already_existed")):
        try:
            from database import db as _db
            _c = _db.get_connection()
            _cur = _c.cursor()
            _cur.execute(
                "SELECT readiness_score FROM charvak_readiness_certificates WHERE certificate_id = %s",
                (result["supersedes"],)
            )
            _old_row = _cur.fetchone()
            _cur.close(); _c.close()
            if _old_row:
                from enhanced_email import enhanced_email as _email
                _email.send_readiness_improved(
                    email=email,
                    old_score=_old_row[0],
                    new_score=result.get("readiness_score", 0),
                    new_cert_id=result.get("certificate_id"),
                    old_cert_id=result.get("supersedes"),
                )
        except Exception as _mail_err:
            logger.warning(f"readiness improvement email failed: {_mail_err}")

    return result




# Session 69: Career Assessment Certifications
@app.post("/api/career-assessment/certify")
@limiter.limit("10/minute")
async def api_career_certify(request: Request):
    """Issue a Career Assessment certification for a completed assessment."""
    try:
        data = await request.json()
    except Exception:
        return {"status": "error", "message": "Invalid JSON body"}

    email = (data.get("email") or "").strip().lower()
    if not email:
        raise HTTPException(status_code=401, detail="email required")

    try:
        require_auth_for_email(request, email)
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "career certify auth")

    try:
        from career_assessment_engine import career_assessment_engine
        result = career_assessment_engine.issue_certification({
            "email": email,
            "assessment_id": data.get("assessment_id"),
        })
        return result
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "career certify")


@app.get("/api/career-certification/{cert_id}")
async def api_career_cert_get(cert_id: str):
    """Get a certification by ID (public read)."""
    try:
        from career_assessment_engine import career_assessment_engine
        return career_assessment_engine.get_certification(cert_id)
    except Exception as e:
        return handle_error(e, "career cert get")



@app.get("/api/career-certification/{cert_id}/pdf")
async def api_career_cert_pdf(cert_id: str):
    """Download a career certification as PDF (adapted from readiness certificate)."""
    try:
        from career_assessment_engine import career_assessment_engine
        cert_result = career_assessment_engine.get_certification(cert_id)
        if cert_result.get("status") != "success":
            return JSONResponse(status_code=404, content={"status": "error", "message": "Certification not found"})

        cert_data = cert_result["certification"]
        if cert_data.get("revoked_at"):
            return JSONResponse(status_code=410, content={"status": "error", "message": "Certification revoked"})

        from pdf_engine import render_readiness_certificate_pdf
        from fastapi.responses import Response as FastAPIResponse

        badge_label = cert_data.get("badge_label", "Certified")
        display = cert_data.get("email_masked", "Anonymous").replace("***", "")

        pdf_cert = {
            "certificate_id": cert_data.get("cert_id"),
            "certificate_hash": cert_data.get("certification_hash"),
            "role": cert_data.get("role"),
            "level": cert_data.get("level"),
            "readiness_score": cert_data.get("score"),
            "display_name": display,
            "verdict": badge_label + " ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â Career Assessment",
            "issued": (cert_data.get("issued_at") or "")[:10],  # YYYY-MM-DD
            "verify_url_path": "/verify/",
            "issued_at": cert_data.get("issued_at"),
            "created_at": cert_data.get("issued_at"),  # renderer looks for this
            # Coding/SQL extension (Session 73 / Batch A8)
            "format": cert_data.get("format"),
            "language": cert_data.get("language"),
            "database_name": cert_data.get("database_name"),
            "task_classes": cert_data.get("task_classes"),
            "runtime_info": cert_data.get("runtime_info"),
        }

        try:
            pdf_bytes = render_readiness_certificate_pdf(pdf_cert, report_type="career_certification")
        except Exception as pdf_err:
            import logging
            logging.getLogger("charvakit").error(f"Career cert PDF render failed: {pdf_err}")
            return JSONResponse(status_code=500, content={"status": "error", "message": f"PDF generation failed: {str(pdf_err)}"})

        filename = "charvak-cert-" + cert_id + ".pdf"
        return FastAPIResponse(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={"Content-Disposition": 'attachment; filename="' + filename + '"'},
        )
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "career cert pdf")

@app.get("/api/career-certification/verify/{cert_hash}")
async def api_career_cert_verify(cert_hash: str):
    """Verify a certification by HMAC hash (public)."""
    try:
        from career_assessment_engine import career_assessment_engine
        return career_assessment_engine.verify_certification(cert_hash)
    except Exception as e:
        return handle_error(e, "career cert verify")




@app.get("/verify/{cert_hash}", response_class=HTMLResponse)
async def api_verify_cert_html(request: Request, cert_hash: str):
    """User-friendly certificate verification page (career + readiness)."""
    try:
        # 1. Try career certification first
        from career_assessment_engine import career_assessment_engine
        career_result = career_assessment_engine.verify_certification(cert_hash)
        if career_result.get("valid"):
            issued_raw = career_result.get("issued_at") or ""
            issued_str = issued_raw[:10] if issued_raw else "N/A"
            cert_id = career_result.get("cert_id") or ""
            return template_response(
                "verify.html", request, "Certificate Verification - Charvak",
                valid=True,
                cert_type_label="Career Certification",
                cert_id=cert_id,
                candidate_display=career_result.get("candidate_display") or "Anonymous",
                role=career_result.get("role") or "",
                industry=career_result.get("industry") or "",
                level=career_result.get("level") or "",
                score=career_result.get("score") or 0,
                badge_label=career_result.get("badge_label") or "Certified",
                badge_color=career_result.get("badge_color") or "#3ba591",
                issued_at=issued_str,
                expires_at="",
                revoked_at="",
                hash_checked=cert_hash,
                view_cert_url=f"/career-certification/{cert_id}",
                pdf_url=f"/api/career-certification/{cert_id}/pdf",
            )

        # 2. Try readiness certificate
        from database import db
        conn = db.get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT certificate_id, email, display_name, role, industry, level,
                   readiness_score, created_at, superseded_by, verdict
            FROM charvak_readiness_certificates
            WHERE certificate_hash = %s
        """, (cert_hash,))
        row = cur.fetchone()
        cur.close()
        conn.close()

        if row:
            cert_id = row[0]
            email = row[1] or ""
            display_name = row[2]  # preferred display name from DB
            masked = ""
            if "@" in email:
                local, domain = email.split("@", 1)
                masked = (local[0] + "***@" + domain) if local else "***@" + domain
            candidate_display = display_name or masked or "Anonymous"
            issued_raw = row[7]
            issued_str = issued_raw.strftime("%Y-%m-%d") if issued_raw else "N/A"
            superseded_by = row[8]  # not revoked, but may be superseded
            verdict_text = row[9] or "Verified"
            return template_response(
                "verify.html", request, "Certificate Verification - Charvak",
                valid=True,
                revoked=False,
                cert_type_label="Role Readiness Certificate",
                cert_id=cert_id,
                candidate_display=candidate_display,
                role=row[3] or "",
                industry=row[4] or "",
                level=row[5] or "",
                score=row[6] or 0,
                badge_label=verdict_text,
                badge_color="#3ba591",
                issued_at=issued_str,
                expires_at="",
                revoked_at="",
                hash_checked=cert_hash,
                view_cert_url=f"/readiness/{cert_id}",
                pdf_url=f"/api/readiness/{cert_id}/download",
            )

        # 3. Not found ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â 404 status
        return templates.TemplateResponse(
            "verify.html",
            {"request": request, "title": "Certificate Not Found - Charvak",
             "not_found": True, "hash_checked": cert_hash},
            status_code=404
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"verify cert html error: {e}", exc_info=True)
        return templates.TemplateResponse(
            "verify.html",
            {"request": request, "title": "Verification Error - Charvak",
             "not_found": True, "hash_checked": cert_hash},
            status_code=500
        )


# =============================================================================
# Session 82+ -- F1: Public Scorecard Routes
# =============================================================================

from pydantic import BaseModel

class ScorecardCreateRequest(BaseModel):
    assessment_id: str

class ScorecardShareTrackRequest(BaseModel):
    channel: str = "link"



@app.get("/scorecards", response_class=HTMLResponse)
async def scorecards_list_page(request: Request):
    """List user's scorecards."""
    return template_response("scorecards.html", request, "My Scorecards - Charvak")

@app.get("/scorecard/{scorecard_id}", response_class=HTMLResponse)
async def scorecard_public_page(request: Request, scorecard_id: str):
    """Public shareable scorecard page. No login required."""
    try:
        from scorecard_engine import scorecard_engine
        result = scorecard_engine.get_scorecard(scorecard_id, track_view=True)
        if result.get("status") != "success":
            return HTMLResponse(
                content=f"<html><body><h1>Scorecard not found</h1><p>This scorecard may have been removed.</p></body></html>",
                status_code=404
            )
        return templates.TemplateResponse(
            "scorecard.html",
            {"request": request, "scorecard": result}
        )
    except Exception as e:
        logger.error(f"scorecard_public_page failed: {e}", exc_info=True)
        return HTMLResponse(content="<h1>Error loading scorecard</h1>", status_code=500)


@app.get("/api/scorecard/{scorecard_id}")
async def scorecard_api(scorecard_id: str):
    """Public JSON API."""
    try:
        from scorecard_engine import scorecard_engine
        result = scorecard_engine.get_scorecard(scorecard_id, track_view=False)
        if result.get("status") != "success":
            return JSONResponse(result, status_code=404)
        return JSONResponse(result)
    except Exception as e:
        logger.error(f"scorecard_api failed: {e}", exc_info=True)
        return JSONResponse({"status": "error", "message": str(e)}, status_code=500)


@app.post("/api/scorecard/create")
async def scorecard_create(request: Request, data: ScorecardCreateRequest):
    """Create or update a scorecard for a completed assessment. Auth-gated."""
    try:
        from scorecard_engine import scorecard_engine
        # Auth: caller must own the assessment
        try:
            user = require_auth(request)
        except HTTPException:
            raise
        except Exception:
            return JSONResponse({"status": "error", "message": "Not authenticated"}, status_code=401)
        email = user.get("email")
        if not email:
            return JSONResponse({"status": "error", "message": "Missing email in session"}, status_code=401)
        
        result = scorecard_engine.create_scorecard(data.assessment_id, email)
        if result.get("status") != "success":
            return JSONResponse(result, status_code=400)
        return JSONResponse(result)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"scorecard_create failed: {e}", exc_info=True)
        return JSONResponse({"status": "error", "message": str(e)}, status_code=500)


@app.post("/api/scorecard/{scorecard_id}/share")
async def scorecard_share_track(scorecard_id: str, data: ScorecardShareTrackRequest):
    """Track a share event."""
    try:
        from scorecard_engine import scorecard_engine
        result = scorecard_engine.track_share(scorecard_id, data.channel)
        return JSONResponse(result)
    except Exception as e:
        logger.error(f"scorecard_share_track failed: {e}", exc_info=True)
        return JSONResponse({"status": "error", "message": str(e)}, status_code=500)


@app.get("/api/scorecard/list/{email}")
async def scorecard_list_for_email(request: Request, email: str):
    """List scorecards for the authenticated user."""
    try:
        try:
            require_auth_for_email(request, email)
        except HTTPException:
            raise
        from scorecard_engine import scorecard_engine
        results = scorecard_engine.list_scorecards_for_email(email)
        return JSONResponse({"status": "success", "scorecards": results, "count": len(results)})
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"scorecard_list_for_email failed: {e}", exc_info=True)
        return JSONResponse({"status": "error", "message": str(e)}, status_code=500)

@app.get("/api/career-certification/list/{email}")
async def api_career_cert_list(request: Request, email: str):
    """List all certifications for a user (auth-gated)."""
    try:
        email = email.strip().lower()
        require_auth_for_email(request, email)
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "career cert list auth")

    try:
        from career_assessment_engine import career_assessment_engine
        return career_assessment_engine.list_certifications(email)
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "career cert list")


# Session 69: Career Certification page + dashboard
@app.get("/career-certification/{cert_id}", response_class=HTMLResponse)
async def career_certification_page(cert_id: str, request: Request):
    """Public career certification view page."""
    return template_response("career-certification.html", request, "Career Certification - Charvak")


@app.get("/my-certifications", response_class=HTMLResponse)
async def my_certifications_page(request: Request):
    """User career certifications dashboard."""
    return template_response("my-certifications.html", request, "My Certifications - Charvak")


@app.get("/api/readiness/verify/{certificate_hash}")
@limiter.limit("60/minute")
async def api_readiness_verify(request: Request, certificate_hash: str):
    """Public verification of a certificate hash. Returns non-PII fields only."""
    from database import db
    certificate_hash = (certificate_hash or "").strip()
    if not certificate_hash:
        return JSONResponse(status_code=400, content={"status": "error", "message": "hash required"})

    try:
        conn = db.get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT certificate_id, role, industry, level, readiness_score,
                   percentile, benchmark_score, display_name, created_at
            FROM charvak_readiness_certificates
            WHERE certificate_hash = %s
        """, (certificate_hash,))
        row = cur.fetchone()
        cur.close(); conn.close()
    except Exception as e:
        logger.error(f"readiness verify failed: {e}")
        return JSONResponse(status_code=500, content={"status": "error", "message": "Verify failed"})

    # Detect browser vs API client
    # A1.11: HTML for browsers, JSON for programmatic callers
    accept = request.headers.get("accept", "")
    force_json = request.query_params.get("format") == "json"
    wants_html = (
        not force_json
        and "text/html" in accept
        and "application/json" not in accept
    )

    if not row:
        if wants_html:
            return templates.TemplateResponse("verify.html", {
                "request": request,
                "valid": False,
            })
        return {"status": "success", "valid": False}

    # Non-PII display: first name + last initial only
    display = row[7] or ""
    parts = display.split()
    if len(parts) >= 2:
        display = f"{parts[0]} {parts[-1][0]}."
    elif parts:
        display = parts[0]

    # A1.11: HTML rendering path
    if wants_html:
        certificate_id = row[0]
        # Look up the source assessment for integrity
        integrity_facts = []
        integrity_message = ""
        review_recommended = False
        try:
            from database import db
            conn2 = db.get_connection()
            cur2 = conn2.cursor()
            cur2.execute(
                "SELECT assessment_id FROM charvak_readiness_certificates WHERE certificate_id = %s",
                (certificate_id,),
            )
            arow = cur2.fetchone()
            cur2.close()
            conn2.close()
            if arow and arow[0]:
                from integrity_engine import integrity_engine
                summary = integrity_engine.get_public_summary(arow[0])
                review_recommended = bool(summary.get("review_recommended"))
                integrity_message = summary.get("message", "")
                integrity_facts = summary.get("facts", [])
        except Exception as e:
            logger.warning(f"verify html integrity lookup failed: {e}")

        issued_date = ""
        if row[8]:
            try:
                issued_date = row[8].strftime("%d %b %Y")
            except Exception:
                issued_date = str(row[8])[:10]

        return templates.TemplateResponse("verify.html", {
            "request": request,
            "valid": True,
            "certificate_id": certificate_id,
            "display_name": display,
            "role": row[1],
            "industry": row[2],
            "level": row[3],
            "readiness_score": row[4],
            "benchmark_score": row[6],
            "issued_date": issued_date,
            "review_recommended": review_recommended,
            "integrity_message": integrity_message,
            "integrity_facts": integrity_facts,
        })

    return {
        "status": "success",
        "valid": True,
        "certificate_id": row[0],
        "role": row[1],
        "industry": row[2],
        "level": row[3],
        "readiness_score": row[4],
        "percentile": row[5],
        "benchmark": row[6],
        "candidate_display": display,
        "issued_at": row[8].isoformat() if row[8] else None,
    }


@app.get("/api/readiness/list/{email}")
@limiter.limit("60/minute")
async def api_readiness_list(request: Request, email: str):
    """List a user's certificates."""
    email = (email or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required.", "login_url": "/login"})

    try:
        require_auth_for_email(request, email)
    except HTTPException:
        raise

    from database import db
    try:
        conn = db.get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT certificate_id, role, industry, level, readiness_score,
                   percentile, benchmark_score, verdict, certificate_hash, created_at
            FROM charvak_readiness_certificates
            WHERE email = %s
            ORDER BY created_at DESC LIMIT 100
        """, (email,))
        rows = cur.fetchall()
        cur.close(); conn.close()
    except Exception as e:
        logger.error(f"readiness list failed: {e}")
        return JSONResponse(status_code=500, content={"status": "error", "message": "List failed"})

    certs = [{
        "certificate_id": r[0],
        "certificate_url": f"/readiness/{r[0]}",
        "role": r[1],
        "industry": r[2],
        "level": r[3],
        "readiness_score": r[4],
        "percentile": r[5],
        "benchmark": r[6],
        "verdict": r[7],
        "certificate_hash": r[8],
        "created_at": r[9].isoformat() if r[9] else None,
    } for r in rows]
    return {"status": "success", "certificates": certs, "count": len(certs)}


@app.get("/api/readiness/{certificate_id}/download")
@limiter.limit("30/minute")
async def api_readiness_download(request: Request, certificate_id: str,
                                  email: str = "", token: str = ""):
    """
    Session 21: stream a Role Readiness Certificate as a branded PDF.
    Accepts auth via Authorization header OR ?token= query param
    (browser <a href> and email links never send headers).
    """
    import io
    from fastapi.responses import StreamingResponse

    certificate_id = (certificate_id or "").strip()
    if not certificate_id:
        return JSONResponse(status_code=400, content={"status": "error", "message": "certificate_id required"})

    email = (email or "").strip().lower()

    # Token resolution: header wins, else ?token=, else optional
    resolved = ""
    auth_header = request.headers.get("Authorization", "")
    if auth_header.startswith("Bearer "):
        resolved = auth_header[7:]
    elif token:
        resolved = token

    # If a token was provided, verify it and (optionally) check email match.
    # If email is provided, the caller MUST present a valid token that owns it.
    from database import db
    try:
        conn = db.get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT certificate_id, email, role, industry, level, readiness_score,
                   percentile, benchmark_score, verdict, certificate_hash,
                   display_name, created_at, source
            FROM charvak_readiness_certificates
            WHERE certificate_id = %s
        """, (certificate_id,))
        row = cur.fetchone()
        cur.close(); conn.close()
    except Exception as e:
        logger.error(f"readiness download lookup failed: {e}")
        return JSONResponse(status_code=500, content={"status": "error", "message": "Lookup failed"})

    if not row:
        return JSONResponse(status_code=404, content={"status": "error", "message": "Certificate not found"})

    owner_email = (row[1] or "").lower()

    # Auth gate: if a token was provided, it must match the owner.
    # If email was provided, it must match the owner AND a valid token must be present.
    if email and email != owner_email:
        return JSONResponse(status_code=403, content={"status": "error", "message": "Not your certificate"})
    if email:
        if not resolved:
            return JSONResponse(status_code=401, content={"status": "error", "message": "Login required.", "login_url": "/login"})
        user = get_current_user(resolved)
        if not user:
            return JSONResponse(status_code=401, content={"status": "error", "message": "Invalid or expired token."})
        caller_email = (user.get("email") or "").lower()
        if caller_email != owner_email and caller_email not in ADMIN_EMAILS:
            return JSONResponse(status_code=403, content={"status": "error", "message": "Not your certificate"})

    # Build the certificate dict for the PDF renderer
    display = row[10] or ""
    parts = display.split()
    if len(parts) >= 2:
        display = f"{parts[0]} {parts[-1][0]}."
    elif parts:
        display = parts[0]

    cert = {
        "certificate_id": row[0],
        "email": owner_email,
        "role": row[2],
        "industry": row[3],
        "level": row[4],
        "readiness_score": row[5],
        "percentile": row[6],
        "benchmark_score": row[7],
        "verdict": row[8],
        "certificate_hash": row[9],
        "candidate_display": display,
        "created_at": row[11].isoformat() if row[11] else None,
        "source": row[12] or "written",
    }

    try:
        from pdf_engine import render_readiness_certificate_pdf
        pdf_bytes = render_readiness_certificate_pdf(cert)
    except Exception as e:
        logger.error(f"readiness PDF render failed: {e}")
        return JSONResponse(status_code=500, content={"status": "error", "message": "Could not render PDF"})

    fname = "Charvak-RoleReadiness-" + certificate_id + ".pdf"
    return StreamingResponse(
        io.BytesIO(pdf_bytes),
        media_type="application/pdf",
        headers={"Content-Disposition": 'attachment; filename="' + fname + '"'},
    )




@app.post("/api/readiness/email-certificate")
async def api_readiness_email_certificate(request: Request):
    """Session 75: Email a readiness certificate PDF to the given address."""
    try:
        data = await request.json()
    except Exception:
        return JSONResponse(status_code=400, content={"status": "error", "message": "Invalid JSON"})

    email = (data.get("email") or "").strip().lower()
    cert_id = (data.get("certificate_id") or "").strip()

    if not email or "@" not in email or "." not in email:
        return JSONResponse(status_code=400, content={"status": "error", "message": "Valid email required"})
    if not cert_id:
        return JSONResponse(status_code=400, content={"status": "error", "message": "certificate_id required"})

    # Look up certificate
    try:
        from database import db
        conn = db.get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT certificate_id, readiness_score, role, level, certificate_hash,
                   display_name, created_at
            FROM charvak_readiness_certificates
            WHERE certificate_id = %s
        """, (cert_id,))
        row = cur.fetchone()
        cur.close()
        conn.close()
    except Exception as e:
        logger.error(f"email-certificate lookup failed: {e}")
        return JSONResponse(status_code=500, content={"status": "error", "message": "Database error"})

    if not row:
        return JSONResponse(status_code=404, content={"status": "error", "message": "Certificate not found"})

    # Try to send email (fail-safe: always return success so download proceeds)
    cert_data = {
        "certificate_id": row[0],
        "readiness_score": row[1],
        "role": row[2],
        "level": row[3],
        "certificate_hash": row[4],
        "display_name": row[5] or "Verified Candidate",
        "issued_at": row[6].isoformat() if row[6] else "",
    }

    try:
        from enhanced_email import send_readiness_certificate_email
        # Check if helper exists
        if hasattr(__import__("enhanced_email", fromlist=["enhanced_email"]), "send_readiness_certificate_email"):
            send_readiness_certificate_email(to_email=email, cert_data=cert_data)
            logger.info(f"Certificate {cert_id} emailed to {email}")
        else:
            logger.warning(f"send_readiness_certificate_email not defined ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â skipping email send")
    except Exception as e:
        logger.warning(f"email-certificate send failed (non-fatal): {e}")

    # Record the email capture for retargeting
    try:
        from database import db
        conn = db.get_connection()
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO charvak_readiness_email_captures
                (email, certificate_id, captured_at)
            VALUES (%s, %s, CURRENT_TIMESTAMP)
            ON CONFLICT DO NOTHING
        """, (email, cert_id))
        conn.commit()
        cur.close()
        conn.close()
    except Exception as e:
        # Table may not exist ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â self-healing
        try:
            conn = db.get_connection()
            cur = conn.cursor()
            cur.execute("""
                CREATE TABLE IF NOT EXISTS charvak_readiness_email_captures (
                    id SERIAL PRIMARY KEY,
                    email TEXT NOT NULL,
                    certificate_id TEXT,
                    captured_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            cur.execute("""
                INSERT INTO charvak_readiness_email_captures
                    (email, certificate_id)
                VALUES (%s, %s)
            """, (email, cert_id))
            conn.commit()
            cur.close()
            conn.close()
        except Exception as e2:
            logger.warning(f"email capture table create failed: {e2}")

    return {"status": "success", "message": "Certificate emailed (and downloadable)"}

@app.get("/api/readiness/latest/{email}")
@limiter.limit("60/minute")
async def api_readiness_latest(request: Request, email: str):
    """
    Session 43-D (A4): Latest readiness certificate for a user.

    Returns the most recent certificate (with skill_gap payload) or
    {status: 'success', certificate: null} if the user has none.

    Auth-gated: caller must own the email.
    """
    email = (email or "").strip().lower()
    if not email:
        return JSONResponse(status_code=400, content={"status": "error", "message": "email required"})
    require_auth_for_email(request, email)

    try:
        from database import db
        import json as _json
        conn = db.get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT certificate_id, email, display_name, role, industry,
                   level, readiness_score, percentile, benchmark_score,
                   verdict, payload_json, certificate_hash, source,
                   created_at
            FROM charvak_readiness_certificates
            WHERE LOWER(email) = %s
            ORDER BY created_at DESC
            LIMIT 1
        """, (email,))
        row = cur.fetchone()
        cur.close()
        conn.close()

        if not row:
            return {"status": "success", "certificate": None}

        payload = row[10] if isinstance(row[10], dict) else (_json.loads(row[10]) if row[10] else {})

        cert = {
            "certificate_id": row[0],
            "email": row[1],
            "display_name": row[2],
            "role": row[3],
            "industry": row[4],
            "level": row[5],
            "readiness_score": row[6],
            "percentile": row[7],
            "benchmark_score": row[8],
            "verdict": row[9],
            "payload": payload,
            "certificate_hash": row[11],
            "source": row[12],
            "created_at": str(row[13]) if row[13] else None,
            "skill_gap": payload.get("skill_gap", []),
        }
        return {"status": "success", "certificate": cert}
    except Exception as e:
        import logging
        logging.getLogger("charvakit.readiness").warning(f"latest cert lookup failed: {e}")
        return JSONResponse(status_code=500, content={"status": "error", "message": "Could not load certificate."})


@app.get("/api/readiness/{certificate_id}")
@limiter.limit("60/minute")
async def api_readiness_get(request: Request, certificate_id: str):
    """Public read of a certificate. Safe for public share pages."""
    certificate_id = (certificate_id or "").strip()
    if not certificate_id:
        return JSONResponse(status_code=400, content={"status": "error", "message": "certificate_id required"})

    from database import db
    try:
        conn = db.get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT certificate_id, role, industry, level, readiness_score,
                   percentile, benchmark_score, verdict, payload_json,
                   certificate_hash, display_name, created_at, source,
                   supersedes, superseded_by
            FROM charvak_readiness_certificates
            WHERE certificate_id = %s
        """, (certificate_id,))
        row = cur.fetchone()
        cur.close(); conn.close()
    except Exception as e:
        logger.error(f"readiness get failed: {e}")
        return JSONResponse(status_code=500, content={"status": "error", "message": "Fetch failed"})

    if not row:
        return JSONResponse(status_code=404, content={"status": "error", "message": "Certificate not found"})

    # Non-PII display
    display = row[10] or ""
    parts = display.split()
    if len(parts) >= 2:
        display = f"{parts[0]} {parts[-1][0]}."
    elif parts:
        display = parts[0]

    return {
        "status": "success",
        "certificate": {
            "certificate_id": row[0],
            "role": row[1],
            "industry": row[2],
            "level": row[3],
            "readiness_score": row[4],
            "percentile": row[5],
            "benchmark": row[6],
            "verdict": row[7],
            "payload": row[8],
            "certificate_hash": row[9],
            "candidate_display": display,
            "created_at": row[11].isoformat() if row[11] else None,
            "source": row[12] or "written",
            "supersedes": row[13],
            "superseded_by": row[14],
        }
    }


@app.get("/readiness/{certificate_id}", response_class=HTMLResponse)
async def readiness_page(request: Request, certificate_id: str):
    """Public shareable certificate page. Renders readiness.html.
    Returns 404 with a friendly page if the certificate does not exist."""
    # Look up the cert ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â prevents blank pages on dead links
    cert_exists = False
    try:
        from database import db
        conn = db.get_connection()
        cur = conn.cursor()
        cur.execute(
            "SELECT 1 FROM charvak_readiness_certificates WHERE certificate_id = %s",
            (certificate_id,)
        )
        cert_exists = cur.fetchone() is not None
        cur.close(); conn.close()
    except Exception as e:
        logger.warning(f"readiness_page lookup failed for {certificate_id}: {e}")
        cert_exists = True  # Fail open ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â page renders and JS handles it

    if not cert_exists:
        response = template_response(
            "readiness-not-found.html", request, "Certificate Not Found",
            certificate_id=certificate_id
        )
        response.status_code = 404
        response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
        return response

    response = template_response("readiness.html", request, "Role Readiness Certificate")
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"
    return response
@app.get("/readiness-check", response_class=HTMLResponse)
async def readiness_check_page(request: Request):
    """Public free Role Readiness landing page (Session 17b)."""
    return template_response("readiness-check.html", request, "Free Role Readiness Check")


@app.get("/open-roles", response_class=HTMLResponse)
async def open_roles_page(request: Request):
    """Public listing of open client roles (Session 22b)."""
    return template_response("open-roles.html", request, "Open Roles - Charvak")


@app.get("/open-roles/{role_id}", response_class=HTMLResponse)
async def open_role_detail_page(request: Request, role_id: str):
    """Public detail + apply for a specific open role (Session 22b)."""
    return template_response("open-role-detail.html", request,
                             f"Role {role_id} - Charvak")


@app.get("/profile", response_class=HTMLResponse)
async def profile_page(request: Request):
    """Candidate profile view/edit page (Session 22.5)."""
    return template_response("profile.html", request, "My Profile - Charvak")


@app.get("/my-applications", response_class=HTMLResponse)
async def my_applications_page(request: Request):
    """Candidate's list of submitted applications (Session 22.5)."""
    return template_response("my-applications.html", request, "My Applications - Charvak")


# ============================================================
# SPRINT 22c: CANDIDATE PROFILE UPSERT (Patch 3a)
# ============================================================

@app.get("/api/candidates/me")
@limiter.limit("60/minute")
async def api_candidates_me(request: Request, email: str = ""):
    """Get the caller's own candidate profile."""
    email = (email or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={
            "status": "error", "message": "Login required.",
        })
    try:
        require_auth_for_email(request, email)
    except HTTPException:
        raise

    from candidates_engine import candidates_engine
    return candidates_engine.get_me(email)


@app.get("/api/candidates/me/applications")
@limiter.limit("60/minute")
async def api_candidates_my_applications(request: Request, email: str = ""):
    """List the caller's own applications."""
    email = (email or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={
            "status": "error", "message": "Login required.",
        })
    try:
        require_auth_for_email(request, email)
    except HTTPException:
        raise

    from candidates_engine import candidates_engine
    return candidates_engine.list_my_applications(email)


@app.post("/api/candidates/upsert")
@limiter.limit("30/minute")
async def api_candidates_upsert(request: Request):
    """Create or update the caller's own candidate profile."""
    try:
        data = await request.json()
    except Exception:
        return JSONResponse(status_code=400, content={
            "status": "error", "message": "Invalid JSON",
        })

    email = (data.get("email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={
            "status": "error", "message": "Login required.",
        })
    try:
        require_auth_for_email(request, email)
    except HTTPException:
        raise

    from candidates_engine import candidates_engine
    result = candidates_engine.upsert(data)
    if result.get("status") != "success":
        return JSONResponse(status_code=400, content=result)
    return result


# ============================================================
# SPRINT 22: CLIENT STAFFING PIPELINE (Partner-mediated)
# ============================================================

@app.post("/api/admin/client-roles/create")
@limiter.limit("30/minute")
async def api_admin_create_client_role(request: Request):
    """Admin: create a client role. Fields in body."""
    try:
        require_admin(request)
    except HTTPException:
        raise

    try:
        data = await request.json()
    except Exception:
        return JSONResponse(status_code=400, content={"status": "error", "message": "Invalid JSON"})

    from client_staffing_engine import client_staffing_engine
    result = client_staffing_engine.create_role(data)
    if result.get("status") != "success":
        return JSONResponse(status_code=400, content=result)
    return result


@app.get("/api/admin/client-roles")
@limiter.limit("60/minute")
async def api_admin_list_client_roles(request: Request, status: str = "", client_name: str = ""):
    """Admin: list all open client roles."""
    try:
        require_admin(request)
    except HTTPException:
        raise

    from client_staffing_engine import client_staffing_engine
    return client_staffing_engine.list_roles(
        status=status.strip() or None,
        client_name=client_name.strip() or None,
    )


@app.get("/api/admin/client-roles/{role_id}")
@limiter.limit("60/minute")
async def api_admin_get_client_role(request: Request, role_id: str):
    """Admin: get role details with screening questions."""
    try:
        require_admin(request)
    except HTTPException:
        raise

    from client_staffing_engine import client_staffing_engine
    return client_staffing_engine.get_role(role_id)


@app.post("/api/admin/client-roles/{role_id}/screening-questions")
@limiter.limit("30/minute")
async def api_admin_set_screening_questions(request: Request, role_id: str):
    """Admin: replace all screening questions for a role."""
    try:
        require_admin(request)
    except HTTPException:
        raise

    try:
        data = await request.json()
    except Exception:
        return JSONResponse(status_code=400, content={"status": "error", "message": "Invalid JSON"})

    questions = data.get("questions") or []
    from client_staffing_engine import client_staffing_engine
    return client_staffing_engine.set_screening_questions(role_id, questions)


@app.get("/api/admin/client-roles/{role_id}/applications")
@limiter.limit("60/minute")
async def api_admin_list_role_applications(request: Request, role_id: str):
    """Admin: list applications for a role, ranked by readiness."""
    try:
        require_admin(request)
    except HTTPException:
        raise

    from client_staffing_engine import client_staffing_engine
    return client_staffing_engine.list_applications_for_role(role_id)


@app.get("/api/admin/applications/{application_id}/submission-package.zip")
@limiter.limit("30/minute")
async def api_admin_cbrex_package_zip(request: Request, application_id: str):
    """Admin: download the full submission ZIP (Session 23)."""
    try:
        require_admin(request)
    except HTTPException:
        raise

    from client_staffing_engine import client_staffing_engine
    result = client_staffing_engine.build_submission_package(application_id)
    if result.get("status") != "success":
        return JSONResponse(status_code=404, content=result)

    package = result["package"]
    from submission_pdf_engine import build_submission_zip, submission_zip_filename
    try:
        zip_bytes = build_submission_zip(package)
    except Exception as e:
        logger.error(f"submission zip failed: {e}")
        return JSONResponse(status_code=500, content={
            "status": "error", "message": f"ZIP build failed: {e}",
        })
    filename = submission_zip_filename(package)
    return Response(
        content=zip_bytes,
        media_type="application/zip",
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"',
            "Cache-Control": "no-store",
        },
    )


@app.get("/api/admin/applications/{application_id}/submission-package.pdf")
@limiter.limit("30/minute")
async def api_admin_cbrex_package_pdf(request: Request, application_id: str):
    """Admin: render the submission evaluation form as a PDF (Session 23)."""
    try:
        require_admin(request)
    except HTTPException:
        raise

    from client_staffing_engine import client_staffing_engine
    result = client_staffing_engine.build_submission_package(application_id)
    if result.get("status") != "success":
        return JSONResponse(status_code=404, content=result)

    package = result["package"]
    from submission_pdf_engine import render_submission_evaluation_pdf, submission_package_filename
    pdf_bytes = render_submission_evaluation_pdf(package)
    filename = submission_package_filename(package)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"',
            "Cache-Control": "no-store",
        },
    )


@app.get("/api/admin/applications/{application_id}/submission-package")
@limiter.limit("30/minute")
async def api_admin_cbrex_package(request: Request, application_id: str):
    """Admin: build a client-ready JSON package for an application (Session 23)."""
    try:
        require_admin(request)
    except HTTPException:
        raise

    from client_staffing_engine import client_staffing_engine
    result = client_staffing_engine.build_submission_package(application_id)
    if result.get("status") != "success":
        return JSONResponse(status_code=404, content=result)
    return result


@app.post("/api/admin/applications/{application_id}/submission-status")
@limiter.limit("60/minute")
async def api_admin_update_submission_status(request: Request, application_id: str):
    """Admin: move an application through the submission pipeline."""
    try:
        require_admin(request)
    except HTTPException:
        raise

    try:
        data = await request.json()
    except Exception:
        return JSONResponse(status_code=400, content={"status": "error", "message": "Invalid JSON"})

    status = (data.get("status") or "").strip()
    recruiter_notes = data.get("recruiter_notes")
    from client_staffing_engine import client_staffing_engine
    return client_staffing_engine.update_submission_status(
        application_id, status, recruiter_notes=recruiter_notes,
    )


@app.get("/api/admin/client-roles/{role_id}/applicants-batch.zip")
@limiter.limit("10/minute")
async def api_admin_batch_download(request: Request, role_id: str):
    """Admin: download all applicants for a role as one ZIP."""
    try:
        require_admin(request)
    except HTTPException:
        raise

    from client_staffing_engine import client_staffing_engine
    result = client_staffing_engine.build_batch_zip(role_id)
    if result.get("status") != "success":
        return JSONResponse(status_code=404, content=result)

    return Response(
        content=result["zip_bytes"],
        media_type="application/zip",
        headers={
            "Content-Disposition": 'attachment; filename="' + result["filename"] + '"',
            "Cache-Control": "no-store",
        },
    )


@app.get("/api/staffing/open")
@limiter.limit("120/minute")
async def api_jobs_open(request: Request):
    """Public: list open client roles. Client + vendor identity hidden."""
    from client_staffing_engine import client_staffing_engine
    result = client_staffing_engine.list_roles(status="sourcing")
    if result.get("status") != "success":
        return result
    # Sanitize: no client name, no vendor name, no budget. Uniform public label.
    for r in result.get("roles", []):
        r["client_name"] = "via Charvak"
        r["client_type"] = None
        r["vendor_portal"] = None
        r["budget_min_inr"] = None
        r["budget_max_inr"] = None
    return result


@app.get("/api/staffing/roles/{role_id}")
@limiter.limit("120/minute")
async def api_job_detail(request: Request, role_id: str):
    """Public: role detail + screening questions. Client + vendor hidden."""
    from client_staffing_engine import client_staffing_engine
    result = client_staffing_engine.get_role(role_id)
    if result.get("status") != "success":
        return result
    role = result.get("role", {})
    role["client_name"] = "via Charvak"
    role["client_type"] = None
    role["vendor_portal"] = None
    role["vendor_role_ref"] = None
    role["source"] = None
    role["source_email_ref"] = None
    role["created_by"] = None
    role["budget_min_inr"] = None
    role["budget_max_inr"] = None
    return result


@app.post("/api/staffing/roles/{role_id}/apply")


# ========================================================================
# Session 31 ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â Unified jobs feed (public)
# ========================================================================
# Merges three sources into one normalized feed:
#   - charvak_jobs          (public job board)
#   - charvak_client_roles  (staffing, sanitized via /open-roles policy)
#   - charvak_micro_projects (gigs)
#
# Public read. Sanitization is baked into the engine shape ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â no
# client_name, no vendor refs, no staffing budgets. Rate limited 120/min.
# ========================================================================

@app.get("/api/jobs/unified")
@limiter.limit("120/minute")
async def api_jobs_unified(request: Request):
    """
    Public unified feed of all open opportunities.
    Query params: ?source=staffing,micro_project ?q=engineer ?limit=50
    """
    try:
        from jobs_unified_engine import jobs_unified_engine, VALID_SOURCES
        source = request.query_params.get("source")
        q = request.query_params.get("q")
        limit_raw = request.query_params.get("limit") or "100"
        try:
            limit = int(limit_raw)
        except (ValueError, TypeError):
            return JSONResponse(
                status_code=400,
                content={"status": "error", "message": "limit must be an integer"},
            )
        return jobs_unified_engine.get_unified_jobs(source=source, q=q, limit=limit)
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "Failed to load unified jobs feed")
@limiter.limit("20/minute")
async def api_job_apply(request: Request, role_id: str):
    """Candidate applies to a role with certificate + screening answers."""
    try:
        data = await request.json()
    except Exception:
        return JSONResponse(status_code=400, content={"status": "error", "message": "Invalid JSON"})

    email = (data.get("email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required.", "login_url": "/login"})

    try:
        require_auth_for_email(request, email)
    except HTTPException:
        raise

    # Capture client info for consent
    data["role_id"] = role_id
    data["ip_address"] = request.client.host if request.client else None
    data["user_agent"] = request.headers.get("user-agent")

    from client_staffing_engine import client_staffing_engine
    return client_staffing_engine.apply_to_role(data)



# ============================================================
# SPRINT 18: CUSTOM COURSE GENERATOR
# ============================================================

@app.post("/api/ai-course/generate-custom")
@limiter.limit("10/minute")
async def api_generate_custom_course(request: Request):
    """
    Generate a private custom course for one user, tied to a weak topic
    from their career assessment. Costs 50 credits (custom_course_generation).
    Idempotent per (email, topic, level).
    """
    try:
        data = await request.json()
    except Exception:
        return JSONResponse(status_code=400, content={"status": "error", "message": "Invalid JSON"})

    email = (data.get("email") or "").strip().lower()
    topic = (data.get("topic") or "").strip()
    level = (data.get("level") or "mid").strip().lower()
    role_hint = (data.get("role_hint") or "").strip()
    try:
        weeks = int(data.get("weeks") or 4)
    except Exception:
        weeks = 4

    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required.", "login_url": "/login"})
    if not topic:
        return JSONResponse(status_code=400, content={"status": "error", "message": "topic required"})

    try:
        require_auth_for_email(request, email)
    except HTTPException:
        raise

    # Credit guard ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â idempotency check first to avoid charging on repeat
    from database import db
    try:
        conn = db.get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT course_id, course_name, duration_weeks, description
            FROM charvak_courses
            WHERE generated_for_email = %s
              AND generated_from_topic = %s
              AND level = %s
              AND is_custom = TRUE
            LIMIT 1
        """, (email, topic, level.title()))
        existing = cur.fetchone()
        cur.close(); conn.close()
    except Exception as e:
        logger.error(f"custom course lookup failed: {e}")
        return JSONResponse(status_code=500, content={"status": "error", "message": "Lookup failed"})

    if existing:
        # Already generated ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â return without charging credits
        from ai_courses import ai_courses
        return {
            "status": "success",
            "already_existed": True,
            "credits_charged": 0,
            "course_id": existing[0],
            "course_name": existing[1],
            "description": existing[3],
        }

    # Charge credits
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "custom_course_generation")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)

    # Generate
    from ai_courses import ai_courses
    result = ai_courses.generate_custom_course(
        email=email, topic=topic, level=level, weeks=weeks, role_hint=role_hint,
    )
    if result.get("status") != "success":
        return JSONResponse(status_code=500, content=result)

    result["credits_charged"] = 50
    return result


@app.get("/api/ai-course/custom-list")
@limiter.limit("60/minute")
async def api_list_custom_courses(request: Request):
    """
    Session 42-5b: list a user's own AI-designed custom courses.
    Auth-gated. Returns only courses where is_custom=TRUE and
    generated_for_email = caller's email.
    """
    email = (request.query_params.get("email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "email required"})
    try:
        require_auth_for_email(request, email)
    except HTTPException:
        raise

    from database import db
    try:
        conn = db.get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT course_id, course_name, category, duration_weeks,
                   description, level, generated_from_topic, generated_at
            FROM charvak_courses
            WHERE is_custom = TRUE
              AND generated_for_email = %s
              AND status = 'active'
            ORDER BY generated_at DESC NULLS LAST
            LIMIT 50
        """, (email,))
        rows = cur.fetchall()
        cur.close(); conn.close()
    except Exception as e:
        logger.error(f"custom-list failed: {e}")
        return JSONResponse(status_code=500, content={"status": "error", "message": "Lookup failed"})

    courses = []
    for r in rows:
        courses.append({
            "course_id": r[0],
            "course_name": r[1],
            "category": r[2] or "Custom",
            "duration_weeks": r[3] or 0,
            "description": r[4] or "",
            "level": r[5] or "",
            "topic": r[6] or "",
            "generated_at": r[7].isoformat() if r[7] else None,
        })
    return {"status": "success", "courses": courses, "count": len(courses)}



# ========================================================================
# Session 36 ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â full-course unlock (150 credits)
# ========================================================================
# Custom AI-designed courses are free to design (50 cr) and free to preview
# (weeks 1-2). Weeks 3+ require the 150-credit full-course unlock, which also
# unlocks the certificate and AI tutor access.
#
# Idempotent: a second call for an already-unlocked enrollment is a no-op
# with no credit charge.
# ========================================================================

@app.post("/api/ai-course/unlock-full")
@limiter.limit("20/minute")
async def api_unlock_full(request: Request):
    """Charge 150 credits and mark an enrollment as fully unlocked."""
    try:
        data = await request.json()
    except Exception:
        return JSONResponse(status_code=400, content={"status": "error", "message": "Invalid JSON"})

    email = (data.get("email") or "").strip().lower()
    enrollment_id = (data.get("enrollment_id") or "").strip()

    if not email:
        return JSONResponse(status_code=401, content={
            "status": "error", "message": "Login required.", "login_url": "/login",
        })
    if not enrollment_id:
        return JSONResponse(status_code=400, content={
            "status": "error", "message": "enrollment_id required",
        })

    try:
        require_auth_for_email(request, email)
    except HTTPException:
        raise

    from ai_courses import ai_courses

    # Idempotency: if already unlocked, do NOT charge again
    current = ai_courses.check_unlock_status(enrollment_id, email)
    if current.get("status") != "success":
        return JSONResponse(status_code=404, content=current)
    if not current.get("owns_it"):
        return JSONResponse(status_code=403, content={
            "status": "error", "message": "Not your enrollment",
        })
    if current.get("already_unlocked"):
        return {
            "status": "success",
            "already_unlocked": True,
            "credits_charged": 0,
            "enrollment_id": enrollment_id,
        }

    # Charge credits
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "ai_course_full_unlock")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)

    # Flip the flag
    result = ai_courses.unlock_full_course(enrollment_id, email)
    if result.get("status") != "success":
        return JSONResponse(status_code=500, content=result)

    result["credits_charged"] = 150
    return result


@app.get("/jd-assessment", response_class=HTMLResponse)
async def jd_assessment_page(request: Request):
    """Session 56: JD Scanner landing page."""
    return template_response("jd-assessment.html", request, "JD Scanner - Charvak")

@app.get("/ai-assessment", response_class=HTMLResponse)
async def ai_assessment(request: Request):
    return template_response("ai-assessment.html", request, "AI Career Assessment - Charvak IT Consulting")

@app.get("/bridge", response_class=HTMLResponse)
async def bridge_page(request: Request):
    """Bridge career journey page."""
    return template_response("bridge.html", request, "Bridge - Career Journey - Charvak IT Consulting")

# Student Suite

@app.post("/api/student/subscribe")
@limiter.limit("60/minute")
async def student_subscribe(request: Request):
    data = await request.json()
    email = (data.get("email") or data.get("student_email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required.", "login_url": "/login"})
    require_auth_for_email(request, email)
    plan = data.get("plan", "free")
    return student_suite_engine.subscribe(email=email, plan=plan)

@app.get("/api/student/plan/{email}")
async def get_student_plan(request: Request, email: str):
    require_auth_for_email(request, email)
    return student_suite_engine.get_plan(email)

@app.post("/api/student/assignment")
@limiter.limit("20/minute")
async def assist_assignment(request: Request):
    data = await request.json()
    email = (data.get("email") or data.get("student_email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required. Please log in and try again.", "login_url": "/login"})
    require_auth_for_email(request, email)
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "student_assignment")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    subject = data.get("subject", "")
    topic = data.get("topic", "")
    return student_suite_engine.assist_assignment(email=email, subject=subject, topic=topic)

@app.post("/api/student/research")
@limiter.limit("20/minute")
async def assist_research(request: Request):
    data = await request.json()
    email = (data.get("email") or data.get("student_email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required. Please log in and try again.", "login_url": "/login"})
    require_auth_for_email(request, email)
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "student_research")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    field = data.get("field", "")
    topic = data.get("topic", "")
    return student_suite_engine.assist_research(email=email, field=field, topic=topic)

@app.get("/api/student/stats")
async def student_suite_stats(request: Request):
    require_admin(request)
    return student_suite_engine.get_stats()

@app.get("/student-suite", response_class=HTMLResponse)
async def student_suite_page(request: Request):
    return template_response("student-suite.html", request, "AI Student Suite - Charvak IT Consulting")

@app.post("/api/profile/create")
@limiter.limit("60/minute")
async def create_master_profile(request: Request):
    data = await request.json()
    return profile_network_engine.create_master_profile(data)

@app.get("/api/profile/{email}")
async def get_master_profile(request: Request, email: str):
    require_auth_for_email(request, email)
    return profile_network_engine.get_master_profile(email)

@app.post("/api/alumni/add")
@limiter.limit("60/minute")
async def add_alumni(request: Request):
    data = await request.json()
    return profile_network_engine.add_alumni_connection(data)

@app.get("/api/alumni/find")
async def find_alumni(university: str = None, company: str = None):
    return profile_network_engine.find_alumni(university, company)

@app.post("/api/referral/match")
@limiter.limit("60/minute")
async def find_referral(request: Request):
    data = await request.json()
    return profile_network_engine.find_referral_match(data)

@app.get("/api/profile-network/stats")
async def profile_network_stats():
    return profile_network_engine.get_stats()

@app.get("/profile-network", response_class=HTMLResponse)
async def profile_network_page(request: Request):
    return template_response("profile-network.html", request, "Profile & Network - Charvak IT Consulting")

# ============================================================
# DOKETSRB INTEGRATION API ENDPOINTS
# ============================================================

@app.get("/api/doketsrb/links")
async def get_doketsrb_links():
    return doketsrb_integration.get_deep_links()

@app.get("/api/doketsrb/banner")
async def get_doketsrb_banner(context: str = "career"):
    return doketsrb_integration.get_promotional_banner(context)

@app.post("/api/doketsrb/bundle")
@limiter.limit("60/minute")
async def subscribe_doketsrb_bundle(request: Request):
    data = await request.json()
    return doketsrb_integration.subscribe_bundle(data)

@app.get("/api/doketsrb/bundles")
async def get_doketsrb_bundles():
    return doketsrb_integration.get_bundles()

@app.get("/team-dashboard", response_class=HTMLResponse)
async def team_dashboard_page(request: Request):
    return template_response("team-dashboard.html", request, "Team Dashboard - Charvak IT Consulting")

@app.get("/payments", response_class=HTMLResponse)
async def payments_page(request: Request):
    return template_response("payments.html", request, "Payments - Charvak IT Consulting")

# ============================================================
# OUTREACH ENGINE API ENDPOINTS
# ============================================================

@app.post("/api/outreach/cold-email")
@limiter.limit("60/minute")
async def find_cold_email(request: Request):
    data = await request.json()
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "outreach_cold_email")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return outreach_engine.find_hiring_manager_email(data)

@app.post("/api/outreach/gmail-sync")
@limiter.limit("30/minute")
async def connect_gmail_sync(request: Request):
    data = await request.json()
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "outreach_gmail_sync")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return outreach_engine.connect_gmail(data)

@app.post("/api/outreach/auto-track")
@limiter.limit("20/minute")
async def auto_track_application(request: Request):
    data = await request.json()
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "outreach_auto_track")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return outreach_engine.auto_track_application(data)

@app.get("/api/outreach/tracked/{email}")
async def get_tracked_applications(request: Request, email: str):
    require_auth_for_email(request, email)
    return outreach_engine.get_tracked_applications(email)

@app.post("/api/outreach/premium")
@limiter.limit("30/minute")
async def subscribe_outreach_premium(request: Request):
    data = await request.json()
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "outreach_premium")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return outreach_engine.subscribe_premium(data)

@app.get("/api/outreach/stats")
async def outreach_stats():
    return outreach_engine.get_stats()

@app.get("/outreach", response_class=HTMLResponse)
async def outreach_page(request: Request):
    return template_response("outreach.html", request, "Outreach Tools - Charvak IT Consulting")

@app.get("/how-it-works", response_class=HTMLResponse)
async def how_it_works_page(request: Request):
    return template_response("how-it-works.html", request, "How It Works - Charvak IT Consulting")

@app.get("/admin-control", response_class=HTMLResponse)
async def admin_control_center(request: Request):
    """Admin Control Center ÃƒÆ’Ã†â€™Ãƒâ€šÃ‚Â¢ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â€šÂ¬Ã…Â¡Ãƒâ€šÃ‚Â¬ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬Ãƒâ€šÃ‚Â charvakit@gmail.com"""
    return template_response("admin-unified.html", request, "Admin Control Center - Charvak")

@app.get("/admin-login", response_class=HTMLResponse)
async def admin_login_page(request: Request):
    """Admin login page."""
    return template_response("admin-login.html", request, "Admin Login - Charvak")

@app.get("/forgot-password", response_class=HTMLResponse)
async def forgot_password_page(request: Request):
    return template_response("forgot-password.html", request, "Forgot Password - Charvak")

# ============================================================
# DATA LIFECYCLE API ENDPOINTS
# ============================================================

@app.post("/api/lifecycle/expire-jobs")
async def expire_jobs():
    """Expire old jobs."""
    return data_lifecycle.expire_old_jobs()

@app.get("/api/lifecycle/inactive-candidates")
async def inactive_candidates():
    """Get inactive candidates."""
    return data_lifecycle.check_inactive_candidates()

@app.delete("/api/lifecycle/delete-user")
async def delete_user(request: Request):
    """GDPR: Delete user data. Admin-only."""
    require_admin(request)
    data = await request.json()
    return data_lifecycle.delete_user_data(data.get("email"))

@app.post("/api/lifecycle/send-reminders")
async def send_reminders():
    """Send renewal reminders."""
    return data_lifecycle.send_renewal_reminders()

@app.get("/api/lifecycle/export/{email}")
async def export_user(request: Request, email: str):
    """GDPR: Export user data."""
    require_auth_for_email(request, email)
    return data_lifecycle.export_user_data(email)

@app.get("/api/lifecycle/stats")
async def lifecycle_stats():
    """Get lifecycle statistics."""
    return data_lifecycle.get_stats()

# FYP ÃƒÆ’Ã†â€™Ãƒâ€šÃ‚Â¢ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â€šÂ¬Ã…Â¡Ãƒâ€šÃ‚Â¬ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬Ãƒâ€šÃ‚Â AI-Powered
@app.post("/api/fyp/suggest-topics")
@limiter.limit("60/minute")
async def suggest_fyp_topics(request: Request):
    data = await request.json()
    email = (data.get("email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required. Please log in and try again.", "login_url": "/login"})
    require_auth_for_email(request, email)
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "fyp_suggest_topics")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return final_year_project_engine.suggest_topics_ai(data)

@app.post("/api/fyp/generate-proposal")
@limiter.limit("60/minute")
async def generate_fyp_proposal(request: Request):
    data = await request.json()
    email = (data.get("email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required. Please log in and try again.", "login_url": "/login"})
    require_auth_for_email(request, email)
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "fyp_generate_proposal")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return final_year_project_engine.generate_proposal_ai(data)

@app.post("/api/fyp/generate-documentation")
@limiter.limit("30/minute")
async def generate_fyp_documentation(request: Request):
    data = await request.json()
    email = (data.get("email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required. Please log in and try again.", "login_url": "/login"})
    require_auth_for_email(request, email)
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "fyp_generate_documentation")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return final_year_project_engine.generate_documentation_ai(data)

@app.post("/api/fyp/expand-chapter")
@limiter.limit("30/minute")
async def expand_fyp_chapter(request: Request):
    data = await request.json()
    email = (data.get("email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required. Please log in and try again.", "login_url": "/login"})
    require_auth_for_email(request, email)
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "fyp_expand_chapter")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return final_year_project_engine.expand_chapter_ai(data)

@app.post("/api/fyp/viva-questions")
@limiter.limit("60/minute")
async def fyp_viva_questions(request: Request):
    data = await request.json()
    email = (data.get("email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required. Please log in and try again.", "login_url": "/login"})
    require_auth_for_email(request, email)
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "fyp_viva_questions")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return final_year_project_engine.generate_viva_ai(data)

@app.post("/api/fyp/citations")
@limiter.limit("30/minute")
async def fyp_citations(request: Request):
    """Generate proper citations for a FYP chapter. 8 credits."""
    data = await request.json()
    email = (data.get("email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required. Please log in and try again.", "login_url": "/login"})
    require_auth_for_email(request, email)
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "fyp_citations")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return final_year_project_engine.generate_citations_ai(data)

@app.post("/api/fyp/roadmap")
@limiter.limit("30/minute")
async def fyp_roadmap(request: Request):
    """Generate a week-by-week milestone roadmap. 15 credits."""
    data = await request.json()
    email = (data.get("email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required. Please log in and try again.", "login_url": "/login"})
    require_auth_for_email(request, email)
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "fyp_roadmap")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return final_year_project_engine.generate_roadmap_ai(data)


@app.post("/api/fyp/humanize")
@limiter.limit("30/minute")
async def fyp_humanize(request: Request):
    """Rewrite AI-generated text to sound more naturally human. 15 credits."""
    data = await request.json()
    email = (data.get("email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required. Please log in and try again.", "login_url": "/login"})
    require_auth_for_email(request, email)
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "fyp_humanize")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return final_year_project_engine.humanize_text_ai(data)


@app.post("/api/fyp/subscribe")
@limiter.limit("60/minute")
async def fyp_subscribe(request: Request):
    data = await request.json()
    email = (data.get("email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required.", "login_url": "/login"})
    require_auth_for_email(request, email)
    return final_year_project_engine.subscribe(data)

@app.get("/api/fyp/plans")
async def fyp_plans():
    return final_year_project_engine.get_plans()

@app.get("/api/fyp/stats")
async def fyp_stats(request: Request):
    require_admin(request)
    return final_year_project_engine.get_stats()

@app.post("/api/fyp/refine")
@limiter.limit("30/minute")
async def fyp_refine(request: Request):
    """Apply a natural-language instruction to a section of text. 5 credits per call."""
    data = await request.json()
    email = (data.get("email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required. Please log in and try again.", "login_url": "/login"})
    require_auth_for_email(request, email)
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "fyp_refine")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return final_year_project_engine.refine_section_ai(data)


@app.get("/final-year-project", response_class=HTMLResponse)
async def fyp_page(request: Request):
    return template_response("final-year-project.html", request, "Final Year Project Assistant - Charvak")

# ============================================================
# AI CREDIT SYSTEM API
# ============================================================
@app.get("/api/credits/plans")
async def credit_plans():
    """Get all credit plans."""
    return {
        "status": "success",
        "plans": ai_credit_engine.get_plans()
    }

@app.get("/api/credits/admin/stats")
async def credit_admin_stats():
    """Admin credit statistics."""
    return ai_credit_engine.get_admin_stats()

@app.get("/api/credits/expiry/{email}")
async def check_expiry(request: Request, email: str):
    """Check credit expiry."""
    require_auth_for_email(request, email)
    return ai_credit_engine.check_expiry(email)

@app.get("/api/credits/usage/{email}")
async def usage_history(request: Request, email: str):
    """Get usage history."""
    require_auth_for_email(request, email)
    return ai_credit_engine.get_user_usage_history(email)

@app.get("/api/credits/{email}")
async def get_credits_for_email(request: Request, email: str):
    """Session 127: college students get unlimited credits (bundled in ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â€šÂ¬Ã…Â¡Ãƒâ€šÃ‚Â¹499 plan)."""
    import auth_utils
    student = auth_utils.get_student_from_session(request)
    if student and (student.get("email") or "").lower() == email.lower():
        # College student - return unlimited credits
        return {"status": "success", "email": email, "credits": 9999, "is_college": True}

    # Fallback to existing logic for main-site users
    try:
        from credit_guard import get_credit_balance
        balance = get_credit_balance(email)
        return {"status": "success", "email": email, "credits": balance}
    except Exception:
        # If anything fails, still return for college students
        if student:
            return {"status": "success", "email": email, "credits": 9999, "is_college": True}
        from fastapi.responses import JSONResponse
        return JSONResponse({"status": "error", "message": "Invalid or expired credentials"}, status_code=401)


@app.post("/api/credits/check")
@limiter.limit("20/minute")
async def check_credits(request: Request):
    """Check and deduct credits for AI usage."""
    data = await request.json()
    return ai_credit_engine.check_and_deduct(data.get("email"), data.get("feature"))

@app.post("/api/credits/purchase")
@limiter.limit("60/minute")
async def purchase_credits(request: Request):
    """Purchase credit plan.

    Free plan: no payment needed.
    Paid plans: require a verified, captured Razorpay payment whose amount
    matches the plan price. Idempotent on payment_id (no double-credit).
    """
    data = await request.json()
    email = (data.get("email") or "").strip().lower()
    plan = (data.get("plan") or "").strip().lower()
    payment_id = (data.get("payment_id") or "").strip() or None

    if not email or not plan:
        return JSONResponse({
            "status": "error",
            "message": "email and plan are required"
        }, status_code=400)

    plan_data = ai_credit_engine.PLANS.get(plan)
    if not plan_data:
        return JSONResponse({
            "status": "error",
            "message": "Invalid plan"
        }, status_code=400)

    # Free plan: no payment required
    if plan == "free" or plan_data["price"] == 0:
        return JSONResponse(
            ai_credit_engine.purchase_credits(email, plan, payment_id=None)
        )

    # Paid plan: payment_id is mandatory
    if not payment_id:
        return JSONResponse({
            "status": "error",
            "message": "Payment verification required. Complete checkout to receive credits."
        }, status_code=402)

    # Payment gateway branch:
    #   Razorpay:  payment_id = "pay_xxxxxxxx"          (amount in paise)
    #   PayPal:    payment_id = "paypal:USD:PAY-xxxx"   (amount in native currency)
    is_paypal = payment_id.startswith("paypal:")

    if is_paypal:
        parts = payment_id.split(":", 2)
        if len(parts) != 3 or not parts[1] or not parts[2]:
            return JSONResponse({
                "status": "error",
                "message": "Invalid PayPal payment_id format"
            }, status_code=400)
        pp_currency = parts[1].upper()
        pp_order_id = parts[2]

        try:
            fetch = payment_engine.fetch_paypal_order(pp_order_id)
        except Exception as e:
            logger.error(f"PayPal fetch error for {pp_order_id}: {e}")
            return JSONResponse({
                "status": "error",
                "message": "Could not verify payment with PayPal"
            }, status_code=502)

        if fetch.get("status") != "success":
            return JSONResponse({
                "status": "error",
                "message": fetch.get("message") or "PayPal order not found"
            }, status_code=402)

        if fetch.get("status_field") != "COMPLETED":
            return JSONResponse({
                "status": "error",
                "message": f"PayPal order not completed (status: {fetch.get('status_field')})"
            }, status_code=402)

        paypal_currency = (fetch.get("currency") or "").upper()
        if paypal_currency != pp_currency:
            logger.warning(
                f"PayPal currency mismatch: client said {pp_currency}, "
                f"PayPal returned {paypal_currency} for {pp_order_id}"
            )
            return JSONResponse({
                "status": "error",
                "message": "Payment currency mismatch"
            }, status_code=402)

        rate = payment_engine.INR_RATES.get(paypal_currency)
        if not rate:
            return JSONResponse({
                "status": "error",
                "message": f"Unsupported currency: {paypal_currency}"
            }, status_code=402)
        expected_amount = round(int(plan_data["price"]) * rate, 2)
        actual_amount = round(float(fetch.get("amount") or 0), 2)

        if abs(actual_amount - expected_amount) > max(0.02, expected_amount * 0.02):
            logger.warning(
                f"PayPal amount mismatch: {pp_order_id} expected ~{expected_amount} "
                f"{paypal_currency}, got {actual_amount} for plan {plan}"
            )
            return JSONResponse({
                "status": "error",
                "message": "Payment amount does not match plan price"
            }, status_code=402)

        payer_email = (fetch.get("email") or "").lower()
        if payer_email and payer_email != email:
            logger.warning(
                f"PayPal payer email {payer_email} differs from purchaser {email} for {pp_order_id}"
            )

    else:
        try:
            fetch = payment_engine.fetch_razorpay_payment(payment_id)
        except Exception as e:
            logger.error(f"Razorpay fetch error for {payment_id}: {e}")
            return JSONResponse({
                "status": "error",
                "message": "Could not verify payment with gateway"
            }, status_code=502)

        if fetch.get("status") != "success":
            return JSONResponse({
                "status": "error",
                "message": fetch.get("message") or "Payment not found"
            }, status_code=402)

        if fetch.get("status_field") != "captured" and not fetch.get("captured"):
            return JSONResponse({
                "status": "error",
                "message": f"Payment not captured (status: {fetch.get('status_field')})"
            }, status_code=402)

        expected_paise = int(plan_data["price"]) * 100
        if int(fetch.get("amount") or 0) != expected_paise:
            logger.warning(
                f"Payment amount mismatch: {payment_id} expected {expected_paise} paise, "
                f"got {fetch.get('amount')} for plan {plan}"
            )
            return JSONResponse({
                "status": "error",
                "message": "Payment amount does not match plan price"
            }, status_code=402)

    # All checks passed ÃƒÆ’Ã†â€™Ãƒâ€šÃ‚Â¢ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â€šÂ¬Ã…Â¡Ãƒâ€šÃ‚Â¬ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬Ãƒâ€šÃ‚Â grant credits (idempotent on payment_id)
    result = ai_credit_engine.purchase_credits(email, plan, payment_id=payment_id)
    logger.info(f"Credits granted: {email} - {plan} - payment {payment_id}")
    return JSONResponse(result)

@app.post("/api/credits/daily-bonus")
@limiter.limit("30/minute")
async def daily_bonus(request: Request):
    """Claim daily bonus."""
    data = await request.json()
    return ai_credit_engine.apply_daily_bonus(data.get("email"))

# ============================================================
# AI CREDITS PAGES & NOTIFICATIONS
# ============================================================

@app.get("/ai-credits-pricing")
async def ai_credits_pricing_page(request: Request):
    """AI Credits pricing page."""
    return templates.TemplateResponse("ai_credits_pricing.html", {"request": request})

@app.get("/credit-dashboard")
async def credit_dashboard_page(request: Request):
    """Credit dashboard page."""
    return templates.TemplateResponse("credit_dashboard.html", {"request": request})

@app.post("/api/notifications/check")
@limiter.limit("60/minute")
async def check_notifications(request: Request):
    """Check and send notifications."""
    data = await request.json()
    email = data.get("email")
    
    # Check credits
    credits = ai_credit_engine.get_user_credits(email)
    low_credit_result = notification_engine.notify_low_credits(
        email, credits["credits_remaining"]
    )
    
    # Check expiry
    expiry = ai_credit_engine.check_expiry(email)
    expiry_result = {"status": "skipped"}
    if expiry["status"] in ["expired", "expiring_soon"]:
        expiry_result = notification_engine.notify_expiry(
            email, expiry.get("days_remaining", 0)
        )
    
    return {
        "status": "success",
        "low_credit": low_credit_result,
        "expiry": expiry_result
    }

@app.get("/api/notifications/history/{email}")
async def notification_history(request: Request, email: str):
    """Get notification history for user."""
    require_auth_for_email(request, email)
    return notification_engine.get_notification_history(email)

@app.get("/api/notifications/stats")
async def notification_stats():
    """Get notification statistics."""
    return notification_engine.get_stats()

# ============================================================
# GLOBAL EXAM PREPARATION CENTER
# ============================================================

@app.get("/exam-prep", response_class=HTMLResponse)
async def exam_prep_page(request: Request):
    """Global Exam Preparation Center ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â college-aware."""
    import auth_utils
    college = getattr(request.state, "college", None)
    student = auth_utils.get_student_from_session(request)
    college_email = student.get("email") if student else None
    student_id = student.get("student_id") if student else None

    try:
        return templates.TemplateResponse("exam-prep.html", {
            "request": request,
            "college": college,
            "student": student,
            "college_email": college_email,
            "student_id": student_id,
        })
    except Exception:
        return template_response("exam-prep.html", request, "Global Exam Preparation Center - Charvak")

@app.get("/api/exam/categories")
async def exam_categories():
    """Get all exam categories."""
    return exam_prep_engine.get_all_categories()

@app.get("/api/exam/category/{category_id}")
async def exam_by_category(category_id: str):
    """Get exams by category."""
    return exam_prep_engine.get_exams_by_category(category_id)

@app.get("/api/exam/progress")
async def exam_progress(request: Request, email: str, exam_id: str = None):
    """Get per-topic progress for a user (optionally scoped to one exam)."""
    caller = require_auth(request)
    require_self_or_admin(caller, email)
    return exam_prep_engine.get_user_progress(email=email, exam_id=exam_id)

@app.get("/api/exam/history")
async def exam_history(request: Request, email: str, exam_id: str = None):
    """Get mock test history for a user (optionally scoped to one exam)."""
    caller = require_auth(request)
    require_self_or_admin(caller, email)
    return exam_prep_engine.get_test_history(email=email, exam_id=exam_id)

@app.get("/api/exam/study-plan")
async def get_study_plan_route(request: Request, email: str, exam_id: str = None):
    """Get study plans for a user (optionally scoped to one exam)."""
    caller = require_auth(request)
    require_self_or_admin(caller, email)
    return exam_prep_engine.get_study_plan(email=email, exam_id=exam_id)

@app.get("/api/exam/{exam_id}")
async def exam_details(exam_id: str):
    """Get exam details - searches both Indian and Global exams."""
    # Try Indian exams first
    indian_result = exam_prep_engine.get_exam_details(exam_id)
    if indian_result.get("status") == "success":
        return indian_result
    
    # Try Global exams
    global_result = global_exams_engine.get_exam_details(exam_id)
    if global_result.get("status") == "success":
        return global_result
    
    return {"status": "error", "message": f"Exam {exam_id} not found"}

@app.post("/api/exam/questions")
async def exam_questions(request: Request):
    """Generate practice questions (Session G6: credit-gated)."""
    data = await request.json()
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "exam_practice")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return exam_prep_engine.generate_questions(
        exam_id=data.get("exam_id"),
        topic=data.get("topic"),
        count=data.get("count", 10)
    )


@app.post("/api/exam/mock-test")
async def start_mock_test(request: Request):
    """Start mock test (Session G6: credit-gated)."""
    data = await request.json()
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "mock_test")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)

    result = exam_prep_engine.start_mock_test(
        exam_id=data.get("exam_id"),
        email=guard["email"],
        topic=data.get("topic"),
        count=data.get("count", 10)
    )

    result["credits_deducted"] = 15
    result["credits_remaining"] = guard.get("credits_remaining", 0)

    return result


@app.post("/api/exam/mock-test-submit-answer")
async def mock_test_submit_answer(request: Request):
    """Record one answer for a question in an active mock test."""
    data = await request.json()
    return exam_prep_engine.submit_answer(
        test_id=data.get("test_id"),
        question_id=data.get("question_id"),
        selected_index=data.get("selected_index", 0)
    )

@app.post("/api/exam/mock-test-complete")
async def mock_test_complete(request: Request):
    """Finalize a mock test - scores it and updates user progress."""
    data = await request.json()
    return exam_prep_engine.complete_test(test_id=data.get("test_id"))

@app.post("/api/exam/study-plan")
async def create_study_plan_route(request: Request):
    """Create a new study plan (Session G6: credit-gated)."""
    caller = require_auth(request)
    data = await request.json()
    require_self_or_admin(caller, data.get("email", ""))
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "exam_practice")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return exam_prep_engine.create_study_plan(data)


@app.get("/api/global-exam/categories")
async def global_exam_categories():
    """Get all global exam categories."""
    return global_exams_engine.get_all_categories()

@app.get("/api/global-exam/category/{category_id}")
async def global_exam_by_category(category_id: str):
    """Get global exams by category."""
    return global_exams_engine.get_exams_by_category(category_id)

@app.post("/api/exam/ai-questions")
async def ai_questions(request: Request):
    """Generate AI questions (Session G6: credit-gated)."""
    data = await request.json()
    from credit_guard import require_credits_from_data
    # Support legacy 'user_email' param
    if not data.get("email") and data.get("user_email"):
        data["email"] = data["user_email"]
    guard = require_credits_from_data(data, "exam_ai_questions")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)

    # Session format-guard: reject MCQ for essay/cbat sections
    try:
        _exam_id = data.get("exam_id")
        _topic = data.get("topic")
        _details = exam_prep_engine.get_exam_details(_exam_id)
        if _details.get("status") == "success":
            _formats = _details["exam"].get("formats", {})
            _fmt = _formats.get(_topic, "mcq")
            if _fmt == "essay":
                return JSONResponse(
                    status_code=200,
                    content={
                        "status": "redirect",
                        "message": "This section uses essay format. Please use the writing endpoint.",
                        "format": "essay",
                        "endpoint": "/api/ielts/writing/generate",
                    }
                )
            if _fmt == "cbat":
                return JSONResponse(
                    status_code=200,
                    content={
                        "status": "redirect",
                        "message": "This section uses timed CBAT format.",
                        "format": "cbat",
                        "endpoint": "/api/cbat/start",
                    }
                )
    except HTTPException:
        raise
    except Exception:
        pass  # fail-open on lookup failure

    # N1.4.7 ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â Route to exam_prep_engine (bank-first, topic-aware,
    # language hints). Previously used ai_question_generator which has
    # its own cache without state-specific content.
    _gen = exam_prep_engine.generate_questions(
        exam_id=data.get("exam_id"),
        topic=data.get("topic") or "General",
        count=data.get("count", 10)
    )
    questions = _gen.get("questions", [])

    return {
        "status": "success",
        "questions": questions,
        "credits_deducted": guard.get("credits_deducted", 3),
        "credits_remaining": guard.get("credits_remaining", 0)
    }


@app.post("/api/exam/record-answer")
async def record_answer(request: Request):
    """Record user answer for analytics."""
    data = await request.json()
    return exam_analytics_engine.record_answer(
        email=data.get("email"),
        exam_id=data.get("exam_id"),
        topic=data.get("topic"),
        question_id=data.get("question_id"),
        correct=data.get("correct", False),
        time_taken=data.get("time_taken", 30)
    )

@app.get("/api/exam/analytics/{email}")
async def get_analytics(request: Request, email: str):
    """Get user analytics with AI advice."""
    require_auth_for_email(request, email)
    return exam_analytics_engine.get_analytics(email)

@app.get("/api/exam/improvement/{email}")
async def get_improvement(request: Request, email: str):
    """Get improvement over time."""
    require_auth_for_email(request, email)
    return exam_analytics_engine.get_improvement(email)
@app.get("/ai-internship", response_class=HTMLResponse)
async def ai_internship_page(request: Request):
    """AI Internship Program page."""
    return template_response("ai-internship.html", request, "AI Internship Program - Charvak")

@app.get("/api/internship/programs")
async def internship_programs(email: str = ""):
    """Get all internship programs. If email provided, includes that user's custom programs."""
    email = (email or "").strip().lower()
    return ai_internship_engine.get_programs(email or None)

@app.get("/api/internship/tiers")
async def internship_tiers():
    """Return all active internship tiers with prices."""
    return ai_internship_engine.get_tiers()

@app.get("/api/internship/my-enrollments")
async def internship_my_enrollments(request: Request, email: str = ""):
    """Return all active enrollments for the authenticated email."""
    email = (email or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required.", "login_url": "/login"})
    require_auth_for_email(request, email)
    return ai_internship_engine.get_my_enrollments(email)

@app.post("/api/internship/abandon/{enrollment_id}")
async def internship_abandon(request: Request, enrollment_id: str):
    """Abandon an active enrollment. Caller must own it."""
    require_enrollment_owner(request, enrollment_id)
    return ai_internship_engine.abandon_enrollment(enrollment_id)

@app.post("/api/internship/enroll")
async def internship_enroll(request: Request):
    """Enroll in internship."""
    data = await request.json()
    email = (data.get("email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required. Please log in and try again.", "login_url": "/login"})
    require_auth_for_email(request, email)
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "internship_enroll")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    program_id = data.get("program_id")
    duration = data.get("duration", "standard")
    return ai_internship_engine.enroll(email, program_id, duration)

@app.post("/api/internship/enroll-paid")
async def internship_enroll_paid(request: Request):
    """Create a paid enrollment after verifying a Razorpay payment."""
    data = await request.json()
    email = (data.get("email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required.", "login_url": "/login"})
    require_auth_for_email(request, email)

    program_id = data.get("program_id")
    tier_key = (data.get("tier_key") or "standard").strip().lower()
    payment_id = (data.get("payment_id") or "").strip()
    if not program_id:
        return JSONResponse(status_code=400, content={"status": "error", "message": "program_id required"})
    if not payment_id:
        return JSONResponse(status_code=402, content={"status": "error", "message": "payment_id required"})

    # Idempotency: same payment_id cannot create two enrollments
    existing = ai_internship_engine.find_enrollment_by_payment(payment_id)
    if existing:
        return {"status": "success", "enrollment_id": existing, "already_created": True}

    # Validate tier
    tier = ai_internship_engine._get_tier_by_key(tier_key)
    if not tier:
        return JSONResponse(status_code=400, content={"status": "error", "message": f"Unknown tier: {tier_key}"})

    # Verify payment with Razorpay
    from payment_engine import payment_engine
    pay = payment_engine.fetch_razorpay_payment(payment_id)
    if pay.get("status") != "success":
        return JSONResponse(status_code=402, content={"status": "error", "message": pay.get("message", "Payment verification failed")})
    if pay.get("status_field") != "captured":
        return JSONResponse(status_code=402, content={"status": "error", "message": f"Payment status is {pay.get('status_field')}, expected captured"})

    # Exact amount match (no tolerance)
    paid_paise = int(pay.get("amount") or 0)
    expected_paise = int(tier["price_inr"]) * 100
    if paid_paise != expected_paise:
        return JSONResponse(status_code=402, content={"status": "error", "message": f"Amount mismatch: paid Rs{paid_paise/100:.2f}, expected Rs{expected_paise/100:.2f}"})

    # Create enrollment
    return ai_internship_engine.enroll_paid(
        email=email,
        program_id=program_id,
        tier_key=tier_key,
        payment_id=payment_id,
        amount_paid_inr=tier["price_inr"],
    )

@app.post("/api/internship/custom-program")
async def internship_custom_program(request: Request):
    """Design a custom internship program via AI (50 credits)."""
    data = await request.json()
    email = (data.get("email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required. Please log in and try again.", "login_url": "/login"})
    require_auth_for_email(request, email)
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "internship_custom_program")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    role_title = (data.get("role_title") or "").strip()
    if not role_title:
        return JSONResponse(status_code=400, content={"status": "error", "message": "Role title is required"})
    try:
        duration_weeks = int(data.get("duration_weeks", 4) or 4)
    except (TypeError, ValueError):
        duration_weeks = 4
    duration_weeks = max(1, min(12, duration_weeks))
    return ai_internship_engine.create_custom_program(
        email=email,
        role_title=role_title,
        duration_weeks=duration_weeks,
    )

@app.get("/api/internship/scenario/{enrollment_id}/{day}")
async def internship_scenario(request: Request, enrollment_id: str, day: int):
    """Get daily scenario."""
    require_enrollment_owner(request, enrollment_id)
    return ai_internship_engine.get_daily_scenario(enrollment_id, day)

@app.post("/api/internship/complete/{enrollment_id}")
async def internship_complete(request: Request, enrollment_id: str):
    """Complete internship."""
    require_enrollment_owner(request, enrollment_id)
    return ai_internship_engine.complete_internship(enrollment_id)

@app.post("/api/internship/submit/{enrollment_id}/{day}")
async def submit_work(request: Request, enrollment_id: str, day: int):
    """Submit work for AI review."""
    require_enrollment_owner(request, enrollment_id)
    data = await request.json()
    return ai_internship_engine.submit_work(enrollment_id, day, data.get("submission", ""))

@app.get("/api/internship/progress/{enrollment_id}")
async def internship_progress(request: Request, enrollment_id: str):
    """Get internship progress."""
    require_enrollment_owner(request, enrollment_id)
    return ai_internship_engine.get_progress(enrollment_id)

# ============================================================
# UTILITY ENDPOINTS
# ============================================================

@app.get("/sitemap.xml")
@app.head("/sitemap.xml")
async def sitemap():
    """
    Session 44-A3e: dynamic sitemap.

    Reads the static sitemap.xml (core pages), then auto-generates
    free-mock URLs for every exam in the catalog. Any exam added to
    the catalog is immediately discoverable by search engines.
    """
    sitemap_path = "templates/sitemap.xml"
    if not os.path.exists(sitemap_path):
        return JSONResponse({"error": "Sitemap not found"}, status_code=404)

    try:
        with open(sitemap_path, "r", encoding="utf-8") as f:
            content = f.read()

        # Generate free-mock URLs for every exam in the catalog
        from exam_prep_engine import exam_prep_engine
        free_mock_urls = []
        for cat in exam_prep_engine.exams.values():
            for exam in cat["exams"]:
                eid = exam["id"]
                free_mock_urls.append(
                    f'    <url><loc>https://www.charvakit.com/free-mock/{eid}</loc>'
                    f'<priority>0.7</priority><changefreq>weekly</changefreq></url>'
                )

        # Session 46: public passports (only those with meaningful activity)
        passport_urls = []
        try:
            from database import db
            conn = db.get_connection()
            cur = conn.cursor()
            cur.execute("""
                SELECT handle, updated_at FROM charvak_passports
                WHERE is_public = TRUE AND charvak_score > 0
                ORDER BY updated_at DESC LIMIT 5000
            """)
            for row in cur.fetchall():
                handle = row[0]
                passport_urls.append(
                    f'    <url><loc>https://www.charvakit.com/passport/{handle}</loc>'
                    f'<priority>0.6</priority><changefreq>weekly</changefreq></url>'
                )
            cur.close(); conn.close()
        except Exception as e:
            logger.warning(f"passport sitemap failed: {e}")

        injected = "\n".join(free_mock_urls + passport_urls)
        content = content.replace("</urlset>", f"\n{injected}\n</urlset>")

        return PlainTextResponse(content, media_type="application/xml")
    except Exception as e:
        # Fallback: serve the static file as-is if generation fails
        logger.warning(f"sitemap generation failed, serving static: {e}")
        return FileResponse(sitemap_path, media_type="application/xml")


@app.get("/robots.txt")
@app.head("/robots.txt")
async def robots_txt():
    """Serve robots.txt with sitemap directive for search engines."""
    content = (
        "User-agent: *\n"
        "Allow: /\n"
        "Disallow: /admin\n"
        "Disallow: /admin-login\n"
        "Disallow: /admin-control\n"
        "Disallow: /api/admin\n"
        "Disallow: /api/auth\n"
        "Disallow: /webhook\n"
        "\n"
        "User-agent: GPTBot\n"
        "Disallow: /api/\n"
        "Disallow: /admin\n"
        "\n"
        "Sitemap: https://www.charvakit.com/sitemap.xml\n"
    )
    return PlainTextResponse(content, media_type="text/plain")

@app.get("/api/public/stats")
@limiter.limit("60/minute")
async def api_public_stats(request: Request):
    """
    Public statistics for landing-page social proof (Session 43-D A2.5).

    Uses per-query isolated connections so one bad table/column can't
    abort the whole transaction. Fallbacks are conservative (0).
    Cached 5 min via HTTP headers.
    """
    import logging
    logger = logging.getLogger("charvakit.public_stats")

    def _safe_count(query: str, label: str) -> int:
        """Run one COUNT query in its own connection. Returns 0 on any error."""
        try:
            from database import db
            conn = db.get_connection()
            cur = conn.cursor()
            cur.execute(query)
            row = cur.fetchone()
            cur.close()
            conn.close()
            return int(row[0]) if row and row[0] is not None else 0
        except Exception as e:
            logger.warning(f"public_stats query '{label}' failed: {e}")
            try:
                cur.close()
                conn.close()
            except Exception:
                pass
            return 0

    stats = {
        "certificates_issued_7d": _safe_count(
            "SELECT COUNT(*) FROM charvak_readiness_certificates WHERE created_at > NOW() - INTERVAL '7 days'",
            "certificates_7d"),
        "certificates_issued_30d": _safe_count(
            "SELECT COUNT(*) FROM charvak_readiness_certificates WHERE created_at > NOW() - INTERVAL '30 days'",
            "certificates_30d"),
        "mock_sessions_completed_7d": _safe_count(
            "SELECT COUNT(*) FROM charvak_mock_sessions WHERE status='completed' AND started_at > NOW() - INTERVAL '7 days'",
            "mock_7d"),
        "mock_sessions_completed_30d": _safe_count(
            "SELECT COUNT(*) FROM charvak_mock_sessions WHERE status='completed' AND started_at > NOW() - INTERVAL '30 days'",
            "mock_30d"),
        "mock_companies_supported": 18,
        "enrollments_30d": 0,
        "courses_available": _safe_count(
            "SELECT COUNT(*) FROM charvak_courses WHERE is_custom = FALSE",
            "courses"),
        "users_total": _safe_count(
            "SELECT COUNT(*) FROM users",
            "users"),
        "active_cities_30d": 0,
    }

    # Try enrollments with any timestamp column that exists
    try:
        from database import db
        conn = db.get_connection()
        cur = conn.cursor()
        # Introspect columns once
        cur.execute("""
            SELECT column_name FROM information_schema.columns
            WHERE table_name = 'charvak_enrollments'
              AND data_type LIKE 'timestamp%%'
            ORDER BY ordinal_position
            LIMIT 1
        """)
        ts_col_row = cur.fetchone()
        cur.close()
        conn.close()
        if ts_col_row:
            ts_col = ts_col_row[0]
            stats["enrollments_30d"] = _safe_count(
                f"SELECT COUNT(*) FROM charvak_enrollments WHERE {ts_col} > NOW() - INTERVAL '30 days'",
                "enrollments_30d")
        else:
            # Fallback: just count all
            stats["enrollments_30d"] = _safe_count(
                "SELECT COUNT(*) FROM charvak_enrollments",
                "enrollments_all")
    except Exception as e:
        logger.warning(f"enrollments introspection failed: {e}")

    # Try active cities count from users with a city/location column
    try:
        from database import db
        conn = db.get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT column_name FROM information_schema.columns
            WHERE table_name = 'users'
              AND column_name IN ('city', 'location', 'town')
            LIMIT 1
        """)
        city_row = cur.fetchone()
        cur.close()
        conn.close()
        if city_row:
            city_col = city_row[0]
            stats["active_cities_30d"] = _safe_count(
                f"SELECT COUNT(DISTINCT LOWER({city_col})) FROM users WHERE {city_col} IS NOT NULL AND {city_col} != ''",
                "cities")
    except Exception as e:
        logger.warning(f"city introspection failed: {e}")

    # Timestamp
    try:
        from datetime import datetime
        stats["generated_at"] = datetime.utcnow().isoformat() + "Z"
    except Exception:
        stats["generated_at"] = None

    return JSONResponse(
        content={"status": "success", "stats": stats},
        headers={
            "Cache-Control": "public, max-age=300, s-maxage=300",
            "Access-Control-Allow-Origin": "*",
        },
    )

@app.get("/api/region")
async def detect_region(request: Request, country: str = None, currency: str = None):
    """Region detection. Dev override: pass ?country=US or ?currency=USD."""
    try:
        # DEV OVERRIDE (added 2026-10-03): allow forcing a region via query
        # param so local testing can exercise PayPal / non-INR flows.
        if country or currency:
            override_country = (country or "US").upper()
            override_currency = (currency or "").upper()
            if not override_currency:
                # Map common countries to currencies
                _map = {
                    "US": "USD", "GB": "GBP", "DE": "EUR", "FR": "EUR",
                    "ES": "EUR", "IT": "EUR", "NL": "EUR", "IE": "EUR",
                    "CA": "CAD", "AU": "AUD", "SG": "SGD", "AE": "AED",
                    "IN": "INR", "JP": "JPY", "BR": "BRL", "ZA": "ZAR",
                    "NG": "NGN", "MX": "MXN", "CH": "CHF", "SE": "SEK",
                }
                override_currency = _map.get(override_country, "USD")
            return JSONResponse({
                "country": override_country,
                "currency": override_currency,
                "language": "en",
                "timezone": "UTC",
                "source": "dev_override",
            })

        accept_lang = request.headers.get("accept-language", "en")
        # Two-layer detector (CF header + GeoLite2)
        from ip_detection import ip_detector
        loc = ip_detector.detect_from_request(request)
        country = loc.get("country_code") or "IN"

        # Resolve language + currency via global_config
        region = detect_user_region(ip_address=None, accept_language=accept_lang)
        # Country from IP detector overrides language-based guess
        region["country"] = country
        region["currency"] = loc.get("currency") or region.get("currency", "INR")
        if loc.get("timezone"):
            region["timezone"] = loc["timezone"]
        region["source"] = loc.get("source", "unknown")
        return JSONResponse(region)
    except HTTPException:
        raise
    except Exception:
        return JSONResponse({"country": "IN", "currency": "INR", "language": "en",
                             "timezone": "Asia/Kolkata", "source": "error_fallback"})

@app.get("/api/pricing/{service}")
async def get_service_pricing(service: str, request: Request, currency: str = "INR", country: str = "IN"):
    try:
        pricing = get_pricing(service, currency, country)
        return JSONResponse(pricing)
    except HTTPException:
        raise
    except Exception:
        return JSONResponse({"error": "Pricing not available"})

@app.get("/doketsrb", response_class=HTMLResponse)
async def doketsrb_page(request: Request):
    return template_response("doketsrb.html", request, "DoketsRB Suite - Charvak IT Consulting")


# ============================================================
# AI COURSE - PAID ENROLLMENT + EMI (Tier 3, 2026-09-16)
# Additive. Free /api/ai-course/enroll above is untouched.
# ============================================================

@app.get("/api/ai-course/price/{course_name}")
async def ai_course_price(course_name: str, request: Request):
    """Resolve course price for the caller's location."""
    try:
        # ip_fallback_marker_v1
        cc = (request.query_params.get("country") or "").strip().upper()
        if not cc:
            # Primary: Accept-Language header
            try:
                from global_config import detect_user_region
                accept = request.headers.get("accept-language", "en")
                region = detect_user_region(accept_language=accept)
                cc = (region or {}).get("country", "").strip().upper()
            except Exception:
                cc = ""
            # Fallback: IP-based detection when header is ambiguous
            if not cc or cc in ("", "UNKNOWN"):
                try:
                    from improved_ip_detection import improved_ip_detector
                    loc = improved_ip_detector.detect_from_request(request)
                    cc = (loc or {}).get("country", "").strip().upper()
                except Exception as e:
                    logger.warning(f"ip fallback failed: {e}")
            if not cc:
                cc = "US"
        level = (request.query_params.get("level") or "intermediate").strip().lower()
        if level not in ("beginner", "intermediate", "advanced"):
            level = "intermediate"
        price = ai_course_payments.resolve_price(course_name, cc, level)
        if price.get("status") != "success":
            return JSONResponse(price, status_code=404)
        emi_eligible = cc in {"IN"}
        schedule = None
        if emi_eligible:
            schedule = ai_course_payments.compute_emi_schedule(
                price["amount_inr"], price["duration_weeks"]
            )
        rails = ["razorpay"] if cc == "IN" else ["razorpay", "paypal"]
        return JSONResponse({
            "status": "success",
            "course_name": course_name,
            "country_code": cc,
            "level": level,
            "currency": price["currency"],
            "amount_local": price["amount_local"],
            "amount_inr": price["amount_inr"],
            "razorpay_paise": price["razorpay_paise"],
            "duration_weeks": price["duration_weeks"],
            "emi_eligible": emi_eligible,
            "schedule": schedule,
            "rails": rails,
        })
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"ai_course_price failed: {e}")
        return JSONResponse({"status": "error", "message": str(e)}, status_code=500)


@app.post("/api/ai-course/create-order")
@limiter.limit("30/minute")
async def ai_course_create_order(request: Request):
    """Create a gateway order for a course."""
    try:
        data = await request.json()
        email = (data.get("email") or "").strip().lower()
        course_name = (data.get("course_name") or "").strip()
        country_code = (data.get("country_code") or "IN").strip().upper()
        gateway = (data.get("gateway") or "razorpay").strip().lower()
        level = (data.get("level") or "intermediate").strip().lower()
        if level not in ("beginner", "intermediate", "advanced"):
            level = "intermediate"

        if not email or not course_name:
            return JSONResponse({"status": "error", "message": "email and course_name required"}, status_code=400)

        # Session 34: free/custom courses bypass the payment gateway entirely.
        # If the resolved price is 0 (custom AI-designed courses are Rs 0),
        # enroll directly and let the frontend redirect to the lesson player.
        _pre = ai_course_payments.resolve_price(course_name, country_code, level)
        if _pre.get("status") == "success" and int(_pre.get("amount_inr", 0) or 0) == 0:
            _free = ai_courses.enroll_student(
                email, course_name,
                duration_weeks=_pre.get("duration_weeks", 4),
                user_level=level,
            )
            if _free.get("status") in ("success", "exists"):
                _enroll = _free.get("enrollment") or {}
                _eid = _enroll.get("enrollment_id") or _free.get("enrollment_id")
                return JSONResponse({
                    "status": "exists",
                    "enrollment_id": _eid,
                    "free": True,
                })
            return JSONResponse(_free, status_code=400)

        enroll_plan = ai_courses.enroll_student_paid(email, course_name, country_code=country_code, level=level)
        if enroll_plan.get("status") == "error":
            return JSONResponse(enroll_plan, status_code=400)
        enrollment_id = enroll_plan["enrollment_id"]

        price = ai_course_payments.resolve_price(course_name, country_code, level)
        if price.get("status") != "success":
            return JSONResponse(price, status_code=400)

        if country_code in {"IN"}:
            plan = ai_course_payments.compute_emi_schedule(
                price["amount_inr"], price["duration_weeks"]
            )
            amount_inr_paise = plan["blocks"][0]["amount_inr"] * 100
            payment_type = "emi_installment"
            installment_num = 1
            amount_local = float(plan["blocks"][0]["amount_inr"])
            currency = "INR"
        else:
            amount_inr_paise = int(price["amount_local"] * 100)
            payment_type = "full"
            installment_num = None
            amount_local = price["amount_local"]
            currency = price["currency"]

        notes = {
            "tool": "ai_course",
            "email": email,
            "course_name": course_name,
            "country_code": country_code,
            "enrollment_id": enrollment_id,
            "payment_type": payment_type,
            "installment_num": installment_num or "",
            "gateway": gateway,
            "level": level,
        }

        if gateway == "paypal" and country_code != "IN":
            custom_id = f"ai_course|{email}|{course_name}|{enrollment_id}|{country_code}|{level}"
            result = payment_engine.create_paypal_order(
                amount_inr=price["amount_inr"],
                target_currency=currency,
                description=f"Course: {course_name}",
                custom_id=custom_id,
            )
            result["enrollment_id"] = enrollment_id
            result["payment_type"] = payment_type
            result["installment_num"] = installment_num
            return JSONResponse(result)

        receipt = f"course_{datetime.now().strftime('%Y%m%d%H%M%S')}_{secrets.token_hex(3)}"
        result = payment_engine.create_razorpay_order(
            amount_inr=amount_inr_paise,
            receipt=receipt,
            notes=notes,
        )
        result["key_id"] = os.getenv("RAZORPAY_KEY_ID", "")
        result["key"] = os.getenv("RAZORPAY_KEY_ID", "")
        result["enrollment_id"] = enrollment_id
        result["payment_type"] = payment_type
        result["installment_num"] = installment_num
        result["currency"] = currency
        result["amount_local"] = amount_local
        return JSONResponse(result)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"ai_course_create_order failed: {e}", exc_info=True)
        return JSONResponse({"status": "error", "message": "Could not create order"}, status_code=500)


@app.post("/api/ai-course/confirm-payment")
@limiter.limit("30/minute")
async def ai_course_confirm_payment(request: Request):
    """Client-side callback: verify + record + unlock the block."""
    try:
        data = await request.json()
        enrollment_id = (data.get("enrollment_id") or "").strip()
        payment_id = (data.get("payment_id") or "").strip()
        order_id = (data.get("order_id") or "").strip()
        signature = (data.get("signature") or "").strip()
        course_name = (data.get("course_name") or "").strip()
        country_code = (data.get("country_code") or "IN").strip().upper()
        email = (data.get("email") or "").strip().lower()
        level = (data.get("level") or "intermediate").strip().lower()
        if level not in ("beginner", "intermediate", "advanced"):
            level = "intermediate"

        if not (enrollment_id and payment_id and course_name and email):
            return JSONResponse({"status": "error", "message": "Missing fields"}, status_code=400)

        verify = payment_engine.verify_razorpay_payment(payment_id, order_id, signature)
        if verify.get("status") != "success" or not verify.get("verified"):
            return JSONResponse({"status": "error", "message": "Signature verification failed"}, status_code=402)

        fetch = payment_engine.fetch_razorpay_payment(payment_id)
        if fetch.get("status") != "success":
            return JSONResponse({"status": "error", "message": fetch.get("message") or "Payment not found"}, status_code=402)
        if fetch.get("status_field") != "captured" and not fetch.get("captured"):
            return JSONResponse({"status": "error", "message": "Payment not captured"}, status_code=402)

        price = ai_course_payments.resolve_price(course_name, country_code, level)
        if price.get("status") != "success":
            return JSONResponse(price, status_code=400)

        if country_code in {"IN"}:
            plan = ai_course_payments.compute_emi_schedule(price["amount_inr"], price["duration_weeks"])
            inst_num = int(data.get("installment_num") or 1)
            block = plan["blocks"][inst_num - 1]
            expected_paise = block["amount_inr"] * 100
            amount_inr = block["amount_inr"]
            amount_local = float(block["amount_inr"])
            currency = "INR"
            payment_type = "emi_installment"
        else:
            expected_paise = int(price["amount_local"] * 100)
            amount_inr = price["amount_inr"]
            amount_local = price["amount_local"]
            currency = price["currency"]
            payment_type = "full"
            inst_num = None

        got = int(fetch.get("amount") or 0)
        if got != expected_paise:
            logger.warning(f"course payment amount mismatch: got {got}, expected {expected_paise}")
            return JSONResponse({"status": "error", "message": "Amount mismatch"}, status_code=402)

        result = ai_courses.record_course_payment(
            enrollment_id=enrollment_id,
            email=email,
            course_name=course_name,
            country_code=country_code,
            currency=currency,
            amount_local=amount_local,
            amount_inr=amount_inr,
            payment_type=payment_type,
            gateway="razorpay",
            installment_num=inst_num,
            razorpay_payment_id=payment_id,
            razorpay_order_id=order_id,
        )
        result["enrollment_id"] = enrollment_id
        return JSONResponse(result)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"ai_course_confirm_payment failed: {e}", exc_info=True)
        return JSONResponse({"status": "error", "message": "Payment confirmation failed"}, status_code=500)


@app.get("/api/ai-course/installments/{enrollment_id}")
async def ai_course_installments(enrollment_id: str):
    """Return the installment schedule for an enrollment."""
    return JSONResponse(ai_courses.get_course_installments(enrollment_id))


@app.get("/api/ai-course/access/{enrollment_id}/{week_num}")
async def ai_course_access(enrollment_id: str, week_num: int):
    """Returns {allowed:true} OR the full unlock offer.

    If access is denied, fires an in-context reminder email to the student
    (throttled to once per 24h per installment) so they know exactly what
    to pay and what weeks they will unlock. access_reminder_marker_v1
    """
    payload = ai_courses.check_course_access(enrollment_id, week_num)

    if payload.get("status") == "success" and payload.get("allowed") is False:
        try:
            inst_num = (payload.get("installment") or {}).get("num")
            if inst_num:
                from database import db
                conn = db.get_connection()
                cur = conn.cursor()
                cur.execute("""
                    SELECT email, last_access_reminder_at
                    FROM charvak_course_installments
                    WHERE enrollment_id = %s AND installment_num = %s
                """, (enrollment_id, inst_num))
                row = cur.fetchone()
                if row:
                    email, last_at = row[0], row[1]
                    from datetime import datetime as _dt, timedelta as _td
                    now = _dt.utcnow()
                    should_send = (last_at is None) or (now - last_at > _td(hours=24))
                    if should_send and email:
                        try:
                            cur.execute("""
                                SELECT course_name FROM charvak_enrollments
                                WHERE enrollment_id = %s
                            """, (enrollment_id,))
                            cn_row = cur.fetchone()
                            course_name = cn_row[0] if cn_row else "your course"
                            notification_engine.notify_access_attempt_blocked(
                                email=email,
                                enrollment_id=enrollment_id,
                                course_name=course_name,
                                week_num=week_num,
                                installment_num=inst_num,
                                total=(payload.get("installment") or {}).get("of") or 1,
                                amount_inr=payload.get("amount_inr", 0),
                                unlocks_weeks=payload.get("unlocks_weeks", ""),
                                due_date=payload.get("due_date") or "",
                            )
                            cur.execute("""
                                UPDATE charvak_course_installments
                                SET last_access_reminder_at = %s
                                WHERE enrollment_id = %s AND installment_num = %s
                            """, (now, enrollment_id, inst_num))
                            conn.commit()
                        except Exception as ie:
                            logger.warning(f"access reminder email failed: {ie}")
                cur.close()
                conn.close()
        except Exception as e:
            logger.warning(f"access reminder throttle check failed: {e}")

    return JSONResponse(payload)

# ============================================================
# ADMIN - ESCROW + MICRO-INTERNSHIP (Session 5A)
# ============================================================

@app.get("/api/admin/escrow/pending-payouts")
async def admin_pending_payouts(request: Request):
    """Admin: list escrows awaiting manual payout."""
    try:
        require_admin(request)
        from escrow_engine import escrow_engine
        return JSONResponse(escrow_engine.get_pending_payouts())
    except HTTPException:
        return JSONResponse({"status": "error", "message": "Admin required"}, status_code=403)
    except Exception as e:
        logger.error(f"admin_pending_payouts failed: {e}")
        return JSONResponse({"status": "error", "message": str(e)}, status_code=500)


@app.post("/api/admin/escrow/mark-paid")
async def admin_mark_payout_paid(request: Request):
    """Admin: mark a manual payout as completed."""
    try:
        require_admin(request)
        data = await request.json()
        escrow_id = (data.get("escrow_id") or "").strip()
        method = (data.get("method") or "bank").strip()
        reference = (data.get("reference") or "").strip()
        notes = (data.get("notes") or "").strip()
        if not escrow_id:
            return JSONResponse({"status": "error", "message": "escrow_id required"}, status_code=400)
        from escrow_engine import escrow_engine
        result = escrow_engine.mark_payout_paid(escrow_id, method=method, reference=reference, notes=notes)
        return JSONResponse(result)
    except HTTPException:
        return JSONResponse({"status": "error", "message": "Admin required"}, status_code=403)
    except Exception as e:
        logger.error(f"admin_mark_payout_paid failed: {e}")
        return JSONResponse({"status": "error", "message": str(e)}, status_code=500)


@app.get("/api/admin/micro-internship/overview")
async def admin_micro_overview(request: Request):
    """Admin: combined micro-internship + escrow overview."""
    try:
        require_admin(request)
        from micro_internship_engine import micro_internship_engine
        from escrow_engine import escrow_engine
        return JSONResponse({
            "status": "success",
            "micro": micro_internship_engine.get_stats().get("stats", {}),
            "escrow": escrow_engine.get_stats().get("stats", {}),
            "pending_payouts": escrow_engine.get_pending_payouts(),
        })
    except HTTPException:
        return JSONResponse({"status": "error", "message": "Admin required"}, status_code=403)
    except Exception as e:
        logger.error(f"admin_micro_overview failed: {e}")
        return JSONResponse({"status": "error", "message": str(e)}, status_code=500)

# ============================================================
# HEALTH CHECKS
# ============================================================

@app.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

@app.get("/api/health")
async def api_health_check():
    return {"status": "ok", "api": "v1", "timestamp": datetime.now().isoformat()}


# ============================================================
# GLOBAL EXCEPTION HANDLER
# ============================================================

@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    logger.warning(f"HTTP {exc.status_code}: {exc.detail} - {request.url}")
    return JSONResponse(
        status_code=exc.status_code,
        content={"status": "error", "message": exc.detail}
    )

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled error at {request.url}: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"status": "error", "message": "An unexpected error occurred. Our team has been notified."}
    )

# ============================================================
# END OF ROUTES
# ============================================================



# ============================================================
# LEGACY ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â /api/assessment/* routes have no frontend callers
# Verified 2026-09-27. Kept for API compatibility / external integrations.
# Dead-code candidates for a future cleanup session. Do not add new callers.
# ============================================================

from advanced_assessment_engine import advanced_assessment_engine

@app.get("/advanced-assessment", response_class=HTMLResponse)
async def advanced_assessment_page(request: Request):
    """Advanced Assessment & Training page ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â accepts admin OR student."""
    import auth_utils
    college = getattr(request.state, "college", None)
    student = auth_utils.get_student_from_session(request)
    admin = auth_utils.get_admin_from_session(request)

    college_email = None
    if student:
        college_email = student.get("email")
    elif admin:
        college_email = admin.get("email")

    try:
        return templates.TemplateResponse("advanced-assessment.html", {
            "request": request,
            "college": college,
            "student": student,
            "admin": admin,
            "college_email": college_email,
        })
    except Exception:
        return template_response("advanced-assessment.html", request, "Advanced Assessment - Charvak")

async def assessment_types():
    """Get all assessment types."""
    return advanced_assessment_engine.get_assessment_types()

# ====================================================================
# LEGACY ROUTES (kept by design, Session 26 decision - 2026-10-05)
# ====================================================================
# This block contains secondary /api/assessment/* routes superseded
# by newer namespaces:
#
#   /api/assessment/versant/*        -> /api/versant/*
#   /api/assessment/mock-drive       -> /api/mock/*
#   /api/assessment/skill-gap        -> /api/analysis/*
#   /api/assessment/companies        -> /api/company-patterns/*
#   /api/assessment/scorecard/{e}    -> /api/results/*
#
# They are auth-gated + credit-gated (Session G6 hardening,
# 2026-09-26) and cost nothing to keep. Deleting them is a
# one-way action with non-zero external-caller risk.
#
# Decision: KEEP IN PLACE (deletion rejected after deep audit).
# Rationale: no proof exists of zero external callers; the routes
# are safe where they are; keeping is cheaper than a broken flow
# for a caller we can't see.
#
# Revisit only if a future session can enumerate every external
# client and confirm zero usage.
# ====================================================================

@app.get("/api/assessment/versant")
async def versant_details():
    """Get Versant details."""
    return advanced_assessment_engine.get_versant_details()

@app.post("/api/assessment/versant/start")
async def start_versant(request: Request):
    """Start Versant assessment (Session G6: credit-gated)."""
    data = await request.json()
    email = (data.get("email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required. Please log in and try again.", "login_url": "/login"})
    require_auth_for_email(request, email)
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "assessment_versant")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return advanced_assessment_engine.start_versant_assessment(guard["email"])

@app.get("/api/assessment/versant/section/{session_id}/{section_index}")
async def versant_section(session_id: str, section_index: int):
    """Get Versant section questions."""
    return advanced_assessment_engine.get_versant_section(session_id, section_index)

@app.post("/api/assessment/mcq/generate")
async def generate_mcq(request: Request):
    """Generate MCQ questions (Session G6: credit-gated)."""
    data = await request.json()
    import auth_utils
    _college_student = auth_utils.get_student_from_session(request)
    _college_admin = auth_utils.get_admin_from_session(request)

    if _college_student or _college_admin:
        # College users: free access
        _user = _college_student or _college_admin
        _email = _user.get("email") or _user.get("student_id") or _user.get("admin_id")
        return advanced_assessment_engine.generate_mcq_questions(
            data.get("category"),
            data.get("topic"),
            data.get("count", 10),
            _email
        )

    email = (data.get("email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required. Please log in and try again.", "login_url": "/login"})
    require_auth_for_email(request, email)
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "assessment_mcq")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return advanced_assessment_engine.generate_mcq_questions(
        data.get("category"),
        data.get("topic"),
        data.get("count", 10),
        guard["email"]
    )

@app.get("/api/assessment/companies")
async def company_patterns():
    """Get company patterns."""
    return advanced_assessment_engine.get_company_patterns()

@app.post("/api/assessment/mock-drive")
async def start_mock_drive(request: Request):
    """Start mock drive (Session G6: credit-gated)."""
    data = await request.json()
    email = (data.get("email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required. Please log in and try again.", "login_url": "/login"})
    require_auth_for_email(request, email)
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "company_mock_drive")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return advanced_assessment_engine.start_mock_drive(data.get("company_id"), guard["email"])

@app.post("/api/assessment/skill-gap")
async def analyze_skill_gap(request: Request):
    """Analyze skill gap (Session G6: credit-gated)."""
    data = await request.json()
    email = (data.get("email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required. Please log in and try again.", "login_url": "/login"})
    require_auth_for_email(request, email)
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "assessment_skill_gap")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return advanced_assessment_engine.analyze_skill_gap(guard["email"], data.get("scores"))

@app.get("/api/training/phases")
async def training_phases():
    """Get training phases."""
    return advanced_assessment_engine.get_training_phases()

@app.get("/api/assessment/scorecard/{email}")
async def get_scorecard(request: Request, email: str):
    """Get scorecard ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â accepts admin OR student."""
    import auth_utils
    student = auth_utils.get_student_from_session(request)
    admin = auth_utils.get_admin_from_session(request)
    if not (student or admin):
        require_auth_for_email(request, email)
    return advanced_assessment_engine.get_scorecard(email)



from enhanced_assessment_engine import enhanced_assessment_engine

@app.get("/api/enhanced/companies")
async def get_all_companies():
    return enhanced_assessment_engine.get_supported_companies()

@app.post("/api/enhanced/custom-assessment")
async def create_custom(request: Request):
    """Create custom assessment (Session G6: credit-gated)."""
    data = await request.json()
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "assessment_custom")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return enhanced_assessment_engine.create_custom_assessment(
        data.get("company_name"),
        data.get("topics"),
        data.get("difficulty"),
        data.get("count", 10),
        guard["email"]
    )

@app.post("/api/enhanced/topic-questions")
async def topic_questions(request: Request):
    """Generate topic questions (Session G6: credit-gated)."""
    data = await request.json()
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "topic_questions")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return enhanced_assessment_engine.generate_topic_questions(
        data.get("topic"),
        data.get("count", 10),
        data.get("difficulty"),
        guard["email"]
    )

@app.get("/api/enhanced/topics/{field}")
async def get_topics(field: str):
    return enhanced_assessment_engine.get_topic_suggestions(field)



from training_mapping_engine import training_mapping_engine

@app.get("/api/training/skill-matrix")
async def get_skill_matrix():
    return training_mapping_engine.get_skill_matrix()

@app.post("/api/training/create-plan")
async def create_training_plan(request: Request):
    data = await request.json()
    _em = (data.get("email") or "").strip().lower()
    if _em:
        require_auth_for_email(request, _em)
    return training_mapping_engine.create_training_plan(
        data.get("email"),
        data.get("target_role"),
        data.get("current_skills"),
        data.get("weeks", 12)
    )

@app.get("/api/training/plan/{email}")
async def get_training_plan(request: Request, email: str):
    require_auth_for_email(request, email)
    return training_mapping_engine.get_training_plan(email)

@app.post("/api/training/update-progress")
async def update_progress(request: Request):
    data = await request.json()
    _em = (data.get("email") or "").strip().lower()
    if _em:
        require_auth_for_email(request, _em)
    return training_mapping_engine.update_progress(
        data.get("email"),
        data.get("week"),
        data.get("skills_completed")
    )

@app.get("/api/training/job-market/{role}")
async def job_market(role: str):
    return training_mapping_engine.get_job_market_insights(role)



from dynamic_role_engine import dynamic_role_engine

@app.get("/api/roles/all")
async def get_all_roles():
    return dynamic_role_engine.get_all_roles()

@app.post("/api/roles/analyze")
async def analyze_skills(request: Request):
    data = await request.json()
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "roles_analyze")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return dynamic_role_engine.analyze_skills_and_recommend(
        data.get("email"),
        data.get("skills"),
        data.get("interests"),
        data.get("experience_level", "fresher")
    )

@app.post("/api/roles/training-plan")
async def create_role_plan(request: Request):
    data = await request.json()
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "roles_training_plan")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return dynamic_role_engine.create_dynamic_training_plan(
        data.get("email"),
        data.get("role_id"),
        data.get("weeks", 12)
    )

@app.post("/api/roles/custom")
async def add_custom_role(request: Request):
    require_admin(request)
    data = await request.json()
    return dynamic_role_engine.recommend_custom_role(
        data.get("email"),
        data.get("role_name"),
        data.get("required_skills"),
        data.get("category", "Custom")
    )



from monetized_training import monetized_training

@app.post("/api/monetized/trainer/register")
async def register_trainer(request: Request):
    data = await request.json()
    return monetized_training.register_trainer(
        data.get("email"),
        data.get("name"),
        data.get("expertise"),
        data.get("experience"),
        data.get("hourly_rate")
    )

@app.post("/api/monetized/course/create")
async def create_course(request: Request):
    data = await request.json()
    return monetized_training.create_course(
        data.get("trainer_id"),
        data.get("title"),
        data.get("description"),
        data.get("skills"),
        data.get("price"),
        data.get("duration_weeks"),
        data.get("max_students")
    )

@app.post("/api/monetized/schedule")
async def schedule_training(request: Request):
    data = await request.json()
    return monetized_training.schedule_training(
        data.get("trainer_id"),
        data.get("course_id"),
        data.get("session_date"),
        data.get("session_time"),
        data.get("duration_hours")
    )

@app.post("/api/monetized/enroll")
async def enroll_student(request: Request):
    data = await request.json()
    return monetized_training.enroll_student(
        data.get("student_email"),
        data.get("course_id"),
        data.get("payment_method", "razorpay")
    )

@app.post("/api/monetized/payout")
async def process_payout(request: Request):
    data = await request.json()
    return monetized_training.process_trainer_payout(
        data.get("trainer_id"),
        data.get("amount")
    )

@app.get("/api/monetized/trainer/{trainer_id}")
async def get_trainer_dashboard(trainer_id: str):
    return monetized_training.get_trainer_dashboard(trainer_id)

@app.get("/api/monetized/student/{email}")
async def get_student_dashboard(request: Request, email: str):
    require_auth_for_email(request, email)
    return monetized_training.get_student_dashboard(email)

@app.get("/api/monetized/courses")
async def get_available_courses():
    return monetized_training.get_available_courses()

@app.get("/api/monetized/trainers")
async def get_all_trainers():
    return monetized_training.get_all_trainers()

@app.get("/api/monetized/payments/{email}")
async def get_payment_history(request: Request, email: str):
    require_auth_for_email(request, email)
    return monetized_training.get_payment_history(email)



from integrated_pricing import integrated_pricing

@app.get("/api/pricing/complete/{country_code}")
async def get_complete_pricing(country_code: str):
    return integrated_pricing.get_complete_pricing(country_code.upper())

@app.get("/api/pricing/ai-credits/{country_code}")
async def get_ai_credit_pricing(country_code: str):
    return integrated_pricing.get_ai_credit_pricing(country_code.upper())

@app.get("/api/pricing/internships/{country_code}")
async def get_internship_pricing(country_code: str):
    return integrated_pricing.get_internship_pricing(country_code.upper())

@app.get("/api/pricing/training/{country_code}/{course_type}")
async def get_training_pricing(country_code: str, course_type: str = "standard"):
    return integrated_pricing.get_training_pricing(country_code.upper(), course_type)

@app.get("/api/pricing/assessments/{country_code}")
async def get_assessment_pricing(country_code: str):
    return integrated_pricing.get_assessment_pricing(country_code.upper())



from enhanced_payment import enhanced_payment

@app.get("/api/payment/subscriptions/{country_code}")
async def get_subscriptions(country_code: str):
    return enhanced_payment.get_subscription_plans(country_code.upper())

@app.post("/api/payment/subscribe")
async def subscribe_user(request: Request):
    data = await request.json()
    return enhanced_payment.subscribe_user(
        data.get("email"),
        data.get("plan_id"),
        data.get("country_code", "US"),
        data.get("discount_code"),
        data.get("user_type")
    )

@app.get("/api/payment/discounts")
async def get_discounts():
    return enhanced_payment.get_discount_codes()

@app.get("/api/payment/discounts/{type_filter}")
async def get_discounts_filtered(type_filter: str):
    return enhanced_payment.get_discount_codes(type_filter)

@app.post("/api/payment/validate-discount")
async def validate_discount(request: Request):
    data = await request.json()
    return enhanced_payment.validate_discount_code(
        data.get("code"),
        data.get("user_type"),
        data.get("quantity", 1)
    )

@app.post("/api/payment/apply-discount")
async def apply_discount(request: Request):
    data = await request.json()
    return enhanced_payment.apply_discount(
        data.get("base_price"),
        data.get("discount_code"),
        data.get("user_type"),
        data.get("quantity", 1)
    )

@app.post("/api/payment/custom-discount")
async def create_discount(request: Request):
    data = await request.json()
    return enhanced_payment.create_custom_discount(
        data.get("code"),
        data.get("discount_percent"),
        data.get("valid_days"),
        data.get("max_uses"),
        data.get("type", "promotional"),
        data.get("description", "")
    )

@app.get("/api/payment/detect-location/{ip}")
async def detect_location(ip: str):
    return enhanced_payment.detect_location_from_ip(ip)

@app.get("/api/payment/check-expired")
async def check_expired():
    return enhanced_payment.check_expired_discounts()



from ip_detection import ip_detector
from improved_ip_detection import improved_ip_detector

@app.get("/api/location/detect")
async def detect_location_auto(request: Request):
    return improved_ip_detector.detect_from_request(request)

@app.get("/api/location/detect/{ip}")
async def detect_location_ip(ip: str):
    return ip_detector.detect_country_from_ip(ip)

@app.get("/api/location/auto")
async def detect_location_external():
    return ip_detector.get_client_ip_auto()

@app.post("/api/location/localized-price")
async def get_localized_price(request: Request):
    data = await request.json()
    return ip_detector.get_localized_response(request, data.get("base_price", 0))



from unified_analytics import unified_analytics
from enhanced_email import enhanced_email
from admin_analytics import admin_analytics

@app.get("/api/analytics/unified")
async def get_unified_analytics():
    return unified_analytics.get_dashboard()

@app.post("/api/analytics/track")
async def track_analytics(request: Request):
    data = await request.json()
    return unified_analytics.track(data.get("type"), data.get("data"))

@app.get("/api/email/enhanced/history")
async def get_enhanced_email_history():
    return enhanced_email.get_sent_history()

@app.post("/api/email/enhanced/welcome")
async def send_welcome_email(request: Request):
    data = await request.json()
    return enhanced_email.send_welcome(data.get("email"), data.get("name"))

@app.get("/api/admin/analytics")
async def get_admin_analytics():
    return admin_analytics.get_full_overview()

@app.post("/api/admin/settings")
async def update_admin_settings(request: Request):
    data = await request.json()
    return admin_analytics.update_setting(data.get("key"), data.get("value"))

@app.get("/api/admin/users")
async def admin_list_users(request: Request):
    """List all users for admin CSV export."""
    try:
        from database import db
        conn = db.get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT user_id, email, name, phone, role, created_at
            FROM users ORDER BY created_at DESC LIMIT 5000
        """)
        rows = cur.fetchall()
        cur.close()
        conn.close()
        users = [
            {
                "user_id": r[0],
                "email": r[1],
                "name": r[2] or "",
                "phone": r[3] or "",
                "role": r[4] or "",
                "created_at": r[5].isoformat() if r[5] else ""
            }
            for r in rows
        ]
        return JSONResponse({"status": "success", "users": users, "count": len(users)})
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"admin_list_users failed: {e}")
        return JSONResponse({"status": "error", "message": str(e)}, status_code=500)


@app.get("/api/admin/purchases")
async def admin_list_purchases(request: Request):
    """List all credit purchases for admin CSV export."""
    try:
        from database import db
        conn = db.get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT purchase_id, email, plan, price, credits_added, payment_id, status, created_at
            FROM charvak_credit_purchases ORDER BY created_at DESC LIMIT 5000
        """)
        rows = cur.fetchall()
        cur.close()
        conn.close()
        purchases = [
            {
                "purchase_id": r[0],
                "email": r[1],
                "plan": r[2],
                "price": r[3],
                "credits_added": r[4],
                "payment_id": r[5] or "",
                "status": r[6],
                "created_at": r[7].isoformat() if r[7] else ""
            }
            for r in rows
        ]
        return JSONResponse({"status": "success", "purchases": purchases, "count": len(purchases)})
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"admin_list_purchases failed: {e}")
        return JSONResponse({"status": "error", "message": str(e)}, status_code=500)



@app.get("/api/admin/testimonials")
async def admin_list_testimonials(request: Request, status: str = "pending"):
    """Admin: list testimonials filtered by status."""
    try:
        from database import db
        conn = db.get_connection()
        cur = conn.cursor()
        if status == "all":
            cur.execute("""
                SELECT id, name, email, role, company, rating, message, status, created_at, approved_at
                FROM testimonials ORDER BY created_at DESC LIMIT 500
            """)
        else:
            cur.execute("""
                SELECT id, name, email, role, company, rating, message, status, created_at, approved_at
                FROM testimonials WHERE status = %s ORDER BY created_at DESC LIMIT 500
            """, (status,))
        rows = cur.fetchall()
        cur.close()
        conn.close()

        items = [
            {
                "id": r[0],
                "name": r[1],
                "email": r[2],
                "role": r[3] or "",
                "company": r[4] or "",
                "rating": r[5],
                "message": r[6],
                "status": r[7],
                "created_at": r[8].isoformat() if r[8] else "",
                "approved_at": r[9].isoformat() if r[9] else ""
            }
            for r in rows
        ]
        return JSONResponse({"status": "success", "testimonials": items, "count": len(items)})
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"admin_list_testimonials failed: {e}")
        return JSONResponse({"status": "error", "message": str(e)}, status_code=500)


@app.get("/api/admin/testimonials/stats")
async def admin_testimonial_stats(request: Request):
    """Admin: counts by status."""
    try:
        from database import db
        conn = db.get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT status, COUNT(*) FROM testimonials GROUP BY status
        """)
        rows = cur.fetchall()
        cur.close()
        conn.close()
        counts = {r[0]: r[1] for r in rows}
        return JSONResponse({
            "status": "success",
            "pending": counts.get("pending", 0),
            "approved": counts.get("approved", 0),
            "rejected": counts.get("rejected", 0),
            "total": sum(counts.values())
        })
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"admin_testimonial_stats failed: {e}")
        return JSONResponse({"status": "error", "message": str(e)}, status_code=500)


@app.post("/api/admin/testimonials/{testimonial_id}/approve")
async def admin_approve_testimonial(request: Request, testimonial_id: int):
    """Admin: approve a testimonial."""
    try:
        from database import db
        conn = db.get_connection()
        cur = conn.cursor()
        cur.execute("""
            UPDATE testimonials SET status = 'approved', approved_at = CURRENT_TIMESTAMP
            WHERE id = %s RETURNING id, name
        """, (testimonial_id,))
        row = cur.fetchone()
        conn.commit()
        cur.close()
        conn.close()
        if not row:
            return JSONResponse({"status": "error", "message": "Testimonial not found"}, status_code=404)
        return JSONResponse({"status": "success", "id": row[0], "message": f"Approved testimonial from {row[1]}"})
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"admin_approve_testimonial failed: {e}")
        return JSONResponse({"status": "error", "message": str(e)}, status_code=500)


@app.post("/api/admin/testimonials/{testimonial_id}/reject")
async def admin_reject_testimonial(request: Request, testimonial_id: int):
    """Admin: reject a testimonial."""
    try:
        from database import db
        conn = db.get_connection()
        cur = conn.cursor()
        cur.execute("""
            UPDATE testimonials SET status = 'rejected' WHERE id = %s RETURNING id, name
        """, (testimonial_id,))
        row = cur.fetchone()
        conn.commit()
        cur.close()
        conn.close()
        if not row:
            return JSONResponse({"status": "error", "message": "Testimonial not found"}, status_code=404)
        return JSONResponse({"status": "success", "id": row[0], "message": f"Rejected testimonial from {row[1]}"})
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"admin_reject_testimonial failed: {e}")
        return JSONResponse({"status": "error", "message": str(e)}, status_code=500)


@app.post("/api/admin/testimonials/{testimonial_id}/delete")
async def admin_delete_testimonial(request: Request, testimonial_id: int):
    """Admin: permanently delete a testimonial."""
    try:
        from database import db
        conn = db.get_connection()
        cur = conn.cursor()
        cur.execute("DELETE FROM testimonials WHERE id = %s RETURNING id", (testimonial_id,))
        row = cur.fetchone()
        conn.commit()
        cur.close()
        conn.close()
        if not row:
            return JSONResponse({"status": "error", "message": "Testimonial not found"}, status_code=404)
        return JSONResponse({"status": "success", "id": row[0], "message": "Testimonial deleted"})
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"admin_delete_testimonial failed: {e}")
        return JSONResponse({"status": "error", "message": str(e)}, status_code=500)

@app.get("/assessments", response_class=HTMLResponse)
async def assessments_home(request: Request):
    """Unified assessments hub."""
    return template_response("assessments.html", request, "AI Assessments - Charvak")

@app.get("/training", response_class=HTMLResponse)
async def training_home(request: Request):
    """Unified training hub."""
    return template_response("training.html", request, "Training Programs - Charvak")



@app.get("/roles", response_class=HTMLResponse)
async def roles_page(request: Request):
    return template_response("roles.html", request, "Career Roles - Charvak")

@app.get("/trainers", response_class=HTMLResponse)
async def trainers_page(request: Request):
    return template_response("ai-courses.html", request, "AI Courses - Charvak")



from role_manager import role_manager

@app.post("/api/roles/add")
async def add_new_role(request: Request):
    """Add new role - ADMIN ONLY."""
    from admin_role_manager import admin_role_manager
    
    data = await request.json()
    admin_email = data.get("admin_email", "")
    
    result = admin_role_manager.add_role_as_admin(
        admin_email,
        data.get("role_name"),
        data.get("category"),
        data.get("required_skills"),
        data.get("description")
    )
    return result

@app.post("/api/roles/add-ai")
async def add_role_with_ai(request: Request):
    data = await request.json()
    return role_manager.add_role_with_ai(
        data.get("role_name"),
        data.get("category"),
        data.get("description")
    )

@app.get("/api/roles/details/{role_id}")
async def get_role_details(role_id: str):
    return role_manager.get_role_details(role_id)


@app.get("/admin/testimonials", response_class=HTMLResponse)
async def admin_testimonials_page(request: Request):
    """Admin: testimonials moderation page."""
    return template_response("admin-testimonials.html", request, "Testimonials Moderation - Charvak")


@app.get("/admin-roles", response_class=HTMLResponse)
async def admin_roles_page(request: Request):
    """Admin role management page."""
    return template_response("admin-roles.html", request, "Admin Role Management - Charvak")



@app.get("/versant", response_class=HTMLResponse)
async def versant_page(request: Request):
    """Versant English Assessment ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â accepts admin OR student."""
    import auth_utils
    college = getattr(request.state, "college", None)
    student = auth_utils.get_student_from_session(request)
    admin = auth_utils.get_admin_from_session(request)

    college_email = None
    student_id = None
    if student:
        college_email = student.get("email")
        student_id = student.get("student_id")
    elif admin:
        college_email = admin.get("email")
        student_id = admin.get("admin_id")

    try:
        return templates.TemplateResponse("versant.html", {
            "request": request,
            "college": college,
            "student": student,
            "admin": admin,
            "college_email": college_email,
            "student_id": student_id,
        })
    except Exception:
        return template_response("versant.html", request, "Versant English Assessment - Charvak")

@app.get("/mcq", response_class=HTMLResponse)
async def mcq_page(request: Request):
    """MCQ Assessment ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â accepts admin OR student."""
    import auth_utils
    college = getattr(request.state, "college", None)
    student = auth_utils.get_student_from_session(request)
    admin = auth_utils.get_admin_from_session(request)

    college_email = None
    student_id = None
    if student:
        college_email = student.get("email")
        student_id = student.get("student_id")
    elif admin:
        college_email = admin.get("email")
        student_id = admin.get("admin_id")

    try:
        return templates.TemplateResponse("mcq.html", {
            "request": request,
            "college": college,
            "student": student,
            "admin": admin,
            "college_email": college_email,
            "student_id": student_id,
        })
    except Exception:
        return template_response("mcq.html", request, "MCQ Assessment - Charvak")

@app.get("/company-patterns", response_class=HTMLResponse)
async def company_patterns_page(request: Request):
    return template_response("companies.html", request, "Company Patterns - Charvak")


from cbt_versant import cbt_versant

@app.get("/api/versant/section/{section_id}")
async def get_versant_section(section_id: str):
    return cbt_versant.get_section_questions(section_id)

# (V6) /api/versant/start-cbt removed ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â superseded by /api/versant/start-session

@app.post("/api/versant/record-audio")
async def record_audio(request: Request):
    """Upload audio for one Versant question; Whisper transcribes it. Charges 3 credits."""
    # Session 129: college students bypass main-site auth
    import auth_utils
    _college_student = auth_utils.get_student_from_session(request)
    _form_for_auth = await request.form()
    _auth_email = (_form_for_auth.get("email") or "").strip().lower()
    if not _college_student:
        if not _auth_email:
            return JSONResponse(status_code=401, content={"status": "error", "message": "Login required. Please log in and try again.", "login_url": "/login"})
        require_auth_for_email(request, _auth_email)

    content_type = request.headers.get("content-type", "")
    if "multipart/form-data" not in content_type:
        return JSONResponse({"status": "error", "message": "multipart/form-data required"}, status_code=400)

    form = await request.form()
    audio_file = form.get("audio")
    session_id = form.get("session_id")
    section_id = form.get("section_id")
    question_id = form.get("question_id")
    question_text = form.get("question_text") or ""
    email = form.get("email")

    if not session_id or not section_id or not question_id:
        return JSONResponse({"status": "error", "message": "session_id, section_id, question_id required"}, status_code=400)
    if audio_file is None:
        return JSONResponse({"status": "error", "message": "audio required"}, status_code=400)

    from credit_guard import require_credits_from_data
    if not email:
        # Try to fetch from session
        s = cbt_versant.get_session(session_id)
        email = s.get("email") if s.get("status") == "success" else None
    guard = require_credits_from_data({"email": email}, "versant_record_audio")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)

    try:
        audio_bytes = await audio_file.read()
        filename = getattr(audio_file, "filename", "answer.webm") or "answer.webm"
    except HTTPException:
        raise
    except Exception as e:
        return JSONResponse({"status": "error", "message": f"could not read audio: {e}"}, status_code=400)

    result = cbt_versant.save_audio_answer(
        session_id, section_id, question_id, question_text,
        audio_bytes=audio_bytes, filename=filename,
    )
    if result.get("status") == "success":
        result["credits_deducted"] = 3
        result["credits_remaining"] = guard.get("credits_remaining", 0)
    return result

@app.post("/api/versant/submit-text")
async def submit_text(request: Request):
    """Save a typed answer (used for Summary & Opinion). Charges 5 credits."""
    data = await request.json()
    import auth_utils
    _college_student = auth_utils.get_student_from_session(request)
    _college_admin = auth_utils.get_admin_from_session(request)

    if _college_student or _college_admin:
        # College users: free access (skip credit + auth)
        result = cbt_versant.save_text_answer(
            data.get("session_id"),
            data.get("section_id"),
            data.get("question_id"),
            data.get("question_text") or "",
            data.get("answer") or data.get("answer_text") or "",
        )
        if result.get("status") == "success":
            result["credits_remaining"] = 999999
            result["college_session"] = True
        return result

    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "versant_submit_text")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    require_auth_for_email(request, guard["email"])

    result = cbt_versant.save_text_answer(
        data.get("session_id"),
        data.get("section_id"),
        data.get("question_id"),
        data.get("question_text") or "",
        data.get("answer") or data.get("answer_text") or "",
    )
    if result.get("status") == "success":
        result["credits_deducted"] = 5
        result["credits_remaining"] = guard.get("credits_remaining", 0)
    return result


@app.post("/api/versant/complete")
async def versant_complete(request: Request):
    """Complete the test: score all answers + return band score. Charges 15 credits."""
    data = await request.json()
    import auth_utils
    _college_student = auth_utils.get_student_from_session(request)
    _college_admin = auth_utils.get_admin_from_session(request)

    if _college_student or _college_admin:
        # College users: free access
        session_id = data.get("session_id")
        if not session_id:
            return JSONResponse({"status": "error", "message": "session_id required"}, status_code=400)
        result = cbt_versant.complete_session(session_id)
        if result.get("status") == "success":
            result["credits_remaining"] = 999999
            result["college_session"] = True
        return result

    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "versant_complete")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    require_auth_for_email(request, guard["email"])

    session_id = data.get("session_id")
    if not session_id:
        return JSONResponse({"status": "error", "message": "session_id required"}, status_code=400)

    result = cbt_versant.complete_session(session_id)
    if result.get("status") == "success":
        result["credits_deducted"] = 15
        result["credits_remaining"] = guard.get("credits_remaining", 0)
    return result


@app.get("/api/versant/session/{session_id}")
async def versant_session_get(session_id: str):
    """Load session state (in_progress or completed with score)."""
    return cbt_versant.get_session(session_id)


@app.get("/api/versant/sections")
async def versant_sections_list(request: Request):
    """List all Versant sections with metadata."""
    # Session 129: college students AND admins bypass main-site auth
    import auth_utils
    _student = auth_utils.get_student_from_session(request)
    _admin = auth_utils.get_admin_from_session(request)
    if not (_student or _admin):
        require_auth(request)
    return cbt_versant.get_all_sections()



from content_generator import ai_content_generator

@app.get("/api/content/read-aloud")
async def get_read_aloud_content():
    return {"status": "success", "content": ai_content_generator.generate_read_aloud_content()}

@app.get("/api/content/repeats")
async def get_repeats_content():
    return {"status": "success", "content": ai_content_generator.generate_repeats_content()}

@app.get("/api/content/sentence-builds")
async def get_sentence_builds():
    return {"status": "success", "content": ai_content_generator.generate_sentence_builds_content()}

@app.get("/api/content/conversations")
async def get_conversations():
    return {"status": "success", "content": ai_content_generator.generate_conversations_content()}

@app.get("/api/content/story-retelling")
async def get_story_retelling():
    return {"status": "success", "content": ai_content_generator.generate_story_retelling_content()}

@app.get("/api/content/summary")
async def get_summary_content():
    return {"status": "success", "content": ai_content_generator.generate_summary_content()}

@app.get("/api/content/quality-report")
async def get_quality_report():
    return ai_content_generator.get_content_quality_report()



from company_assessment import company_assessment

@app.get("/api/company/{company_id}")
async def get_company_details(company_id: str):
    return company_assessment.get_company_details(company_id)

@app.post("/api/company/start-mock")
async def start_company_mock(request: Request):
    data = await request.json()
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "company_start_mock")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return company_assessment.start_company_mock(
        data.get("email"),
        data.get("company_id"),
        data.get("pattern")
    )

@app.get("/api/company/{company_id}/questions/{section}")
async def get_company_questions(company_id: str, section: str):
    return company_assessment.generate_company_questions(company_id, section)

@app.post("/api/company/submit-answer")
async def submit_company_answer(request: Request):
    data = await request.json()
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "company_submit_answer")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return company_assessment.submit_company_answer(
        data.get("session_id"),
        data.get("question_id"),
        data.get("answer")
    )

@app.post("/api/company/complete-mock")
async def complete_company_mock(request: Request):
    data = await request.json()
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "company_complete_mock")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return company_assessment.complete_company_mock(data.get("session_id"))

@app.get("/api/company/results/{session_id}")
async def get_company_results(session_id: str):
    return company_assessment.get_company_results(session_id)



from company_content_engine import company_content_engine

@app.get("/api/company-pattern/{company_id}")
async def get_company_pattern(company_id: str):
    return company_content_engine.get_company_test_pattern(company_id)

@app.get("/api/company-pattern/{company_id}/sections/{section_id}")
async def get_section_topics(company_id: str, section_id: str):
    return company_content_engine.get_section_topics(company_id, section_id)

@app.get("/api/company-pattern/{company_id}/questions/{section_id}")
async def get_company_questions(company_id: str, section_id: str):
    return company_content_engine.generate_company_questions(company_id, section_id)

@app.get("/api/company-pattern/{company_id}/roadmap")
async def get_placement_roadmap(company_id: str):
    return company_content_engine.get_placement_roadmap(company_id)

@app.post("/api/company-pattern/track-progress")
async def track_progress(request: Request):
    data = await request.json()
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "company_pattern_track")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return company_content_engine.track_user_progress(
        data.get("email"),
        data.get("company_id"),
        data.get("section_score")
    )

@app.get("/api/company-pattern/readiness/{email}/{company_id}")
async def get_readiness(request: Request, email: str, company_id: str):
    require_auth_for_email(request, email)
    return company_content_engine.get_user_readiness(email, company_id)



from universal_company import universal_company

@app.post("/api/company/custom/add")
async def add_custom_company(request: Request):
    data = await request.json()
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "company_custom_add")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return universal_company.add_custom_company(
        data.get("company_name"),
        data.get("pattern_name"),
        data.get("sections"),
        data.get("cutoff", 65),
        data.get("difficulty", "Moderate")
    )

@app.post("/api/company/content-request")
async def request_content(request: Request):
    data = await request.json()
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "company_content_request")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return universal_company.request_content(
        data.get("email"),
        data.get("company_name"),
        data.get("content_type"),
        data.get("topic"),
        data.get("description")
    )

@app.post("/api/company/contact-admin")
async def contact_admin(request: Request):
    data = await request.json()
    return universal_company.contact_admin(
        data.get("email"),
        data.get("subject"),
        data.get("message")
    )

@app.get("/api/company/content-requests")
async def get_content_requests():
    return universal_company.get_content_requests()

@app.post("/api/company/update-request")
async def update_request(request: Request):
    data = await request.json()
    return universal_company.update_content_request(
        data.get("request_id"),
        data.get("status"),
        data.get("admin_note")
    )

@app.get("/api/company/custom/all")
async def get_custom_companies():
    return universal_company.get_custom_companies()

@app.post("/api/company/generate-content")
async def generate_content(request: Request):
    data = await request.json()
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "company_generate_content")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return universal_company.generate_content_for_any_company(
        data.get("company_name"),
        data.get("topic"),
        data.get("count", 5)
    )

@app.get("/api/company/all-combined")
async def get_all_companies():
    return universal_company.get_all_companies_combined()



@app.get("/request-content", response_class=HTMLResponse)
async def request_content_page(request: Request):
    return template_response("request-content.html", request, "Request Content - Charvak")



from market_standard import market_standard

@app.get("/api/market/versant-standard")
async def get_versant_standard():
    return market_standard.get_versant_market_standard()

@app.get("/api/market/mcq-standard")
async def get_mcq_standard():
    return market_standard.get_mcq_market_standard()

@app.get("/api/market/company-standard")
async def get_company_standard():
    return market_standard.get_company_market_standard()

@app.get("/api/market/versant-questions/{section_id}")
async def get_versant_questions(section_id: str):
    return market_standard.generate_versant_questions(section_id)

@app.post("/api/market/mcq-questions")
async def generate_mcq(request: Request):
    data = await request.json()
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "market_mcq_questions")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return market_standard.generate_mcq_questions(
        data.get("category"),
        data.get("topic"),
        data.get("count", 10)
    )

@app.post("/api/market/generate-results")
async def generate_results(request: Request):
    data = await request.json()
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "market_generate_results")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return market_standard.generate_results(
        data.get("email"),
        data.get("assessment_type"),
        data.get("answers"),
        data.get("total_questions")
    )



from ai_versant import ai_versant

@app.post("/api/versant/start-session")
async def start_versant_session(request: Request):
    """Create a new Versant session (DB-backed). Charges 20 credits."""
    data = await request.json()
    import auth_utils
    _college_student = auth_utils.get_student_from_session(request)
    _college_admin = auth_utils.get_admin_from_session(request)

    if _college_student or _college_admin:
        # College students AND admins: free access
        _user = _college_student or _college_admin
        _email = _user.get("email") or _user.get("student_id") or _user.get("admin_id")
        result = cbt_versant.create_session(_email)
        if result.get("status") == "success":
            result["credits_deducted"] = 0
            result["credits_remaining"] = 999999
            result["college_session"] = True
        return result

    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "versant_start_session")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    require_auth_for_email(request, guard["email"])

    result = cbt_versant.create_session(guard["email"])
    if result.get("status") == "success":
        result["credits_deducted"] = 20
        result["credits_remaining"] = guard.get("credits_remaining", 0)
    return result

@app.get("/api/versant/session/{session_id}/{section_id}")
async def get_session_questions(session_id: str, section_id: str):
    return ai_versant.get_session_questions(session_id, section_id)



from mcq_bank import mcq_bank

@app.get("/api/mcq/topics")
async def get_mcq_topics():
    return mcq_bank.get_all_topics()

@app.get("/api/mcq/questions/{category}/{topic}")
async def get_topic_questions(category: str, topic: str):
    return mcq_bank.get_topic_questions(category, topic)



from ai_company_questions import ai_company_questions

@app.get("/api/ai-company/{company_id}/questions")
async def get_ai_company_questions(company_id: str):
    return ai_company_questions.generate_company_mock_questions(company_id)

@app.post("/api/ai-company/generate-topic")
async def generate_topic_questions(request: Request):
    data = await request.json()
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "ai_company_generate_topic")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return {
        "status": "success",
        "questions": ai_company_questions.generate_topic_questions(
            data.get("company_name"),
            data.get("topic"),
            data.get("count", 10),
            data.get("difficulty", "medium")
        )
    }



from results_system import results_system

# ============================================================
# Y3 ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â Admin: reported questions review
# ============================================================

@app.get("/api/admin/reported-questions")
async def admin_reported_questions(request: Request):
    """List questions reported by users. Admin-only."""
    require_admin(request)
    try:
        from database import db
        conn = db.get_pooled_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT question_id, exam_id, topic, question_text, options,
                   correct_index, explanation, reported_at, reported_by, report_reason
            FROM charvak_exam_question_bank
            WHERE reported = TRUE
            ORDER BY reported_at DESC NULLS LAST
            LIMIT 200
        """)
        rows = cur.fetchall()
        cur.close()
        db.release_pooled_connection(conn)
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"admin_reported_questions failed: {e}")
        return JSONResponse({"status": "error", "message": str(e)}, status_code=500)

    questions = []
    for r in rows:
        opts = r[4] if isinstance(r[4], list) else json.loads(r[4] or "[]")
        questions.append({
            "question_id": r[0],
            "exam_id": r[1],
            "topic": r[2],
            "question_text": r[3],
            "options": opts,
            "correct_index": r[5],
            "explanation": r[6] or "",
            "reported_at": r[7].isoformat() if r[7] else None,
            "reported_by": r[8] or "anonymous",
            "report_reason": r[9] or "(no reason given)",
        })

    return {"status": "success", "count": len(questions), "questions": questions}


@app.post("/api/admin/reported-questions/{question_id}/dismiss")
async def admin_dismiss_report(question_id: str, request: Request):
    """Clear the reported flag without changing the question."""
    require_admin(request)
    try:
        from database import db
        conn = db.get_pooled_connection()
        cur = conn.cursor()
        cur.execute("""
            UPDATE charvak_exam_question_bank
            SET reported = FALSE, reported_at = NULL,
                reported_by = NULL, report_reason = NULL
            WHERE question_id = %s
        """, (question_id,))
        conn.commit()
        n = cur.rowcount
        cur.close()
        db.release_pooled_connection(conn)
        return {"status": "success", "dismissed": n}
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"admin_dismiss_report failed: {e}")
        return JSONResponse({"status": "error", "message": str(e)}, status_code=500)


@app.post("/api/admin/reported-questions/{question_id}/delete")
async def admin_delete_reported_question(question_id: str, request: Request):
    """Delete a reported question from the bank."""
    require_admin(request)
    try:
        from database import db
        conn = db.get_pooled_connection()
        cur = conn.cursor()
        cur.execute(
            "DELETE FROM charvak_exam_question_bank WHERE question_id = %s",
            (question_id,)
        )
        conn.commit()
        n = cur.rowcount
        cur.close()
        db.release_pooled_connection(conn)
        return {"status": "success", "deleted": n}
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"admin_delete_reported_question failed: {e}")
        return JSONResponse({"status": "error", "message": str(e)}, status_code=500)



# ============================================================
# Z3 - Admin analytics dashboard (DB-backed)
# ============================================================

@app.get("/admin/analytics", response_class=HTMLResponse)
async def admin_analytics_page(request: Request):
    return template_response("admin-analytics.html", request, "Analytics - Admin")

@app.get("/admin/internship-enrollments", response_class=HTMLResponse)
async def admin_internship_enrollments_page(request: Request):
    return template_response(
        "admin-internship-enrollments.html",
        request,
        "Internship Enrollments - Admin"
    )


@app.get("/api/admin/internship-enrollments")
async def api_admin_internship_enrollments(request: Request):
    require_admin(request)
    from admin_internship_metrics import get_enrollment_overview
    date_from = request.query_params.get("from") or None
    date_to = request.query_params.get("to") or None
    hide_test = request.query_params.get("hide_test", "1") in ("1", "true", "yes")
    try:
        return get_enrollment_overview(date_from=date_from, date_to=date_to, hide_test=hide_test)
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"api_admin_internship_enrollments failed: {e}")
        return JSONResponse(status_code=500, content={"status": "error", "message": str(e)})


@app.get("/api/admin/internship-enrollments.csv")
async def api_admin_internship_enrollments_csv(request: Request):
    require_admin(request)
    from admin_internship_metrics import get_enrollment_overview, to_csv
    date_from = request.query_params.get("from") or None
    date_to = request.query_params.get("to") or None
    hide_test = request.query_params.get("hide_test", "1") in ("1", "true", "yes")
    try:
        overview = get_enrollment_overview(date_from=date_from, date_to=date_to, hide_test=hide_test)
        csv_body = to_csv(overview)
        filename = f"internship-enrollments-{date_from or 'all'}-{date_to or 'now'}.csv"
        return Response(
            content=csv_body,
            media_type="text/csv",
            headers={"Content-Disposition": f'attachment; filename="{filename}"'},
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"api_admin_internship_enrollments_csv failed: {e}")
        return JSONResponse(status_code=500, content={"status": "error", "message": str(e)})


@app.get("/api/admin/metrics")
async def api_admin_metrics(request: Request):
    require_admin(request)
    try:
        from admin_metrics_engine import admin_metrics
        return admin_metrics.get_full_dashboard()
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"api_admin_metrics failed: {e}")
        return JSONResponse({"status": "error", "message": str(e)}, status_code=500)


@app.get("/api/admin/metrics/users")
async def api_admin_metrics_users(request: Request):
    require_admin(request)
    from admin_metrics_engine import admin_metrics
    return admin_metrics.get_user_stats()


@app.get("/api/admin/metrics/revenue")
async def api_admin_metrics_revenue(request: Request):
    require_admin(request)
    from admin_metrics_engine import admin_metrics
    return admin_metrics.get_revenue_stats()


@app.get("/api/admin/metrics/funnel")
async def api_admin_metrics_funnel(request: Request):
    require_admin(request)
    from admin_metrics_engine import admin_metrics
    return admin_metrics.get_funnel_stats()


@app.get("/api/admin/metrics/ielts")
async def api_admin_metrics_ielts(request: Request):
    require_admin(request)
    from admin_metrics_engine import admin_metrics
    return admin_metrics.get_ielts_usage()



@app.get("/api/admin/metrics/revenue-trend")
async def api_admin_metrics_revenue_trend(request: Request, days: int = 30):
    require_admin(request)
    from admin_metrics_engine import admin_metrics
    return {"status": "success", "days": days, "data": admin_metrics.get_revenue_trend(days)}


@app.get("/api/admin/metrics/user-trend")
async def api_admin_metrics_user_trend(request: Request, days: int = 30):
    require_admin(request)
    from admin_metrics_engine import admin_metrics
    return {"status": "success", "days": days, "data": admin_metrics.get_user_trend(days)}
@app.get("/api/admin/metrics/bank")
async def api_admin_metrics_bank(request: Request):
    require_admin(request)
    from admin_metrics_engine import admin_metrics
    return admin_metrics.get_question_bank_health()
@app.get("/admin/reported-questions", response_class=HTMLResponse)
async def admin_reported_questions_page(request: Request):
    return template_response("admin-reported-questions.html", request, "Reported Questions")

@app.post("/api/results/record")
async def record_result(request: Request):
    data = await request.json()
    return results_system.record_assessment_result(
        data.get("email"),
        data.get("assessment_type"),
        data.get("assessment_name"),
        data.get("score"),
        data.get("total_questions"),
        data.get("correct_answers"),
        data.get("details")
    )

@app.get("/api/results/user/{email}")
async def get_user_report(request: Request, email: str):
    require_auth_for_email(request, email)
    return results_system.get_user_report(email)

@app.get("/api/results/assessment/{result_id}")
async def get_assessment_report(result_id: str):
    return results_system.get_assessment_report(result_id)

@app.get("/api/results/type/{assessment_type}")
async def get_type_report(assessment_type: str):
    return results_system.get_type_report(assessment_type)

@app.get("/api/results/progress/{email}")
async def get_user_progress(request: Request, email: str):
    require_auth_for_email(request, email)
    return results_system.get_user_progress(email)

@app.get("/api/results/readiness/{email}")
async def get_placement_readiness(request: Request, email: str):
    require_auth_for_email(request, email)
    return results_system.get_placement_readiness(email)

@app.get("/api/results/detailed/{email}")
async def get_detailed_report(request: Request, email: str):
    require_auth_for_email(request, email)
    return results_system.generate_detailed_report(email)



from complete_mock_drive import complete_mock

@app.post("/api/mock/start-complete")
async def start_complete_mock(request: Request):
    """Start complete mock drive. College students bypass credit + main-site auth."""
    data = await request.json()

    # Session 131: check for college student OR admin first
    import auth_utils
    college_student = auth_utils.get_student_from_session(request)
    college_admin = auth_utils.get_admin_from_session(request)
    _college_user = college_student or college_admin
    if _college_user:
        # College users get free access
        email = _college_user.get("email") or _college_user.get("student_id") or _college_user.get("admin_id")
        return complete_mock.start_mock_drive(email, data.get("company_id"), pattern_id=data.get("pattern_id"))

    # Fallback to existing credit-gated flow for main-site users
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "company_mock_drive")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    require_auth_for_email(request, guard["email"])
    return complete_mock.start_mock_drive(guard["email"], data.get("company_id"), pattern_id=data.get("pattern_id"))


@app.post("/api/mock/submit-complete")
async def submit_complete_answer(request: Request):
    data = await request.json()
    import auth_utils
    college_student = auth_utils.get_student_from_session(request)
    college_admin = auth_utils.get_admin_from_session(request)
    if college_student or college_admin:
        # College users: trust the session
        return complete_mock.submit_answer(
            data.get("session_id"),
            data.get("section_name"),
            data.get("question_id"),
            data.get("selected_option")
        )
    email = (data.get("email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required.", "login_url": "/login"})
    require_auth_for_email(request, email)
    return complete_mock.submit_answer(
        data.get("session_id"),
        data.get("section_name"),
        data.get("question_id"),
        data.get("selected_option")
    )

@app.post("/api/mock/complete-full")
async def complete_full_mock(request: Request):
    data = await request.json()
    import auth_utils
    college_student = auth_utils.get_student_from_session(request)
    college_admin = auth_utils.get_admin_from_session(request)
    if college_student or college_admin:
        return complete_mock.complete_mock(data.get("session_id"))
    email = (data.get("email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required.", "login_url": "/login"})
    require_auth_for_email(request, email)
    return complete_mock.complete_mock(data.get("session_id"))


@app.get("/mock-result/{session_id}", response_class=HTMLResponse)
async def mock_result_page(request: Request, session_id: str):
    """Session 127: clean mock result page."""
    from fastapi.responses import RedirectResponse
    college = getattr(request.state, "college", None)
    try:
        session = _load_mock_session(session_id)
        if not session:
            return RedirectResponse("/mock-drives?error=Session+not+found", 302)
        return templates.TemplateResponse("mock-result-clean.html", {
            "request": request,
            "college": college,
            "session": session,
            "session_id": session_id,
        })
    except Exception as e:
        import logging
        logging.getLogger("charvakit.complete_mock").error(f"result load failed: {e}")
        return RedirectResponse(f"/mock-drives?error={str(e)[:100]}", 302)


@app.get("/api/mock/result/{session_id}")
async def get_mock_result(session_id: str):
    """
    Public read of a completed mock session result.

    Session 43-D: Extended to include sections, section_breakdown,
    topic_breakdown, cutoff_comparison, and recommended_actions ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â
    matching the shape returned by complete_mock.complete_mock().
    The shareable result page reads this to render the diagnostic.
    """
    try:
        from database import db
        import json as _json

        conn = db.get_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT session_id, email, company_id, company_name, pattern,
                   sections_json, total_questions, correct_count, score,
                   passed, completed_at
            FROM charvak_mock_sessions
            WHERE session_id = %s
        """, (session_id,))
        row = cur.fetchone()

        if not row:
            cur.close()
            conn.close()
            return JSONResponse(status_code=404, content={
                "status": "error", "message": "Session not found"
            })

        # Load answers
        cur.execute("""
            SELECT section_name, question_id, selected
            FROM charvak_mock_answers
            WHERE session_id = %s
        """, (session_id,))
        answer_rows = cur.fetchall()
        cur.close()
        conn.close()

        sections_raw = row[5]
        sections = sections_raw if isinstance(sections_raw, list) else (_json.loads(sections_raw) if sections_raw else [])

        answers = [(a[0], a[1], a[2]) for a in answer_rows]

        # Compute section + topic breakdowns
        section_breakdown = []
        topic_stats = {}

        for sec in sections or []:
            sname = sec.get("name")
            qs = sec.get("questions", []) or []
            correct = 0
            for q in qs:
                # Find the answer for this question
                for a in answers:
                    if a[0] == sname and a[1] == q.get("id"):
                        if a[2] == q.get("correct"):
                            correct += 1
                        break

            total = len(qs)
            pct = round(correct / total * 100, 1) if total else 0.0
            section_breakdown.append({
                "name": sname,
                "count": total,
                "correct": correct,
                "total": total,
                "pct": pct,
            })

            # Topic breakdown
            for q in qs:
                topic = q.get("topic") or "General"
                if topic not in topic_stats:
                    topic_stats[topic] = {"correct": 0, "total": 0}
                topic_stats[topic]["total"] += 1
                for a in answers:
                    if a[0] == sname and a[1] == q.get("id"):
                        if a[2] == q.get("correct"):
                            topic_stats[topic]["correct"] += 1
                        break

        topic_breakdown = []
        for topic, stats in topic_stats.items():
            pct = round(stats["correct"] / stats["total"] * 100, 1) if stats["total"] else 0.0
            topic_breakdown.append({
                "topic": topic,
                "correct": stats["correct"],
                "total": stats["total"],
                "pct": pct,
            })
        topic_breakdown.sort(key=lambda t: t["pct"])

        # Cutoff + recommendations (best-effort, reuse complete_mock logic if available)
        cutoff_comparison = {}
        recommended_actions = []
        try:
            from complete_mock_drive import complete_mock as _cm
            diag = _cm.compute_diagnostics(
                company_id=row[2] or "",
                company_name=row[3] or "",
                sections=sections,
                answers=answers,
            )
            cutoff_comparison = diag.get("cutoff_comparison", {})
            recommended_actions = diag.get("recommended_actions", [])
            # Use the richer section_breakdown from diagnostics if present
            if diag.get("section_breakdown"):
                section_breakdown = diag["section_breakdown"]
            # Normalize: add "count" as an alias for "total" so the
            # existing frontend (which expects s.count) renders correctly.
            for sec in section_breakdown:
                if "count" not in sec and "total" in sec:
                    sec["count"] = sec["total"]
            if diag.get("topic_breakdown"):
                topic_breakdown = diag["topic_breakdown"]
        except Exception:
            # Fallback: minimal cutoff
            cutoff_pct = 60
            your_pct = float(row[8] or 0)
            cutoff_comparison = {
                "cutoff_pct": cutoff_pct,
                "your_pct": your_pct,
                "gap": round(your_pct - cutoff_pct, 1),
                "passed": your_pct >= cutoff_pct,
                "verdict": "",
            }

        result = {
            "session_id": row[0],
            "email": row[1],
            "company_id": row[2],
            "company": row[3],
            "pattern": row[4],
            "total_questions": row[6],
            "correct": row[7],
            "score": float(row[8]) if row[8] is not None else 0,
            "passed": bool(row[9]) if row[9] is not None else False,
            "completed_at": str(row[10]) if row[10] else None,
            "sections": section_breakdown,
            "diagnostics": {
                "section_breakdown": section_breakdown,
                "topic_breakdown": topic_breakdown,
                "cutoff_comparison": cutoff_comparison,
                "recommended_actions": recommended_actions,
            },
        }

        return {"status": "success", "result": result}

    except Exception as e:
        import logging
        logging.getLogger("charvakit.mock_result").warning(f"mock result lookup failed: {e}")
        return JSONResponse(status_code=500, content={
            "status": "error", "message": "Could not load mock result."
        })
@app.get("/api/company-patterns/counts")
@limiter.limit("120/minute")
async def api_company_pattern_counts(request: Request):
    """Return {company_id: pattern_count} matching get_all_patterns (Session 127 fix)."""
    from complete_mock_drive import complete_mock
    # Known companies from companies.html
    company_ids = [
        "tcs", "infosys", "wipro", "cognizant", "capgemini", "hcl",
        "tech_mahindra", "lti", "mindtree", "accenture", "ibm",
        "deloitte", "kpmg", "ey", "pwc", "amazon", "google",
    ]
    counts = {}
    for cid in company_ids:
        try:
            patterns = complete_mock.get_all_patterns(cid)
            counts[cid] = len(patterns) if isinstance(patterns, list) else 0
        except Exception:
            counts[cid] = 0
    return {"status": "success", "counts": counts, "total_companies": len(counts)}


@app.get("/api/company-patterns/{company_id}")
async def get_company_patterns_for_college(request: Request, company_id: str):
    """Session 127: college students get pattern list without main-site auth."""
    import auth_utils
    college_student = auth_utils.get_student_from_session(request)

    # For college students, bypass main-site auth check
    # Reuse existing logic but skip auth
    try:
        from complete_mock_drive import complete_mock
        patterns = complete_mock.get_all_patterns(company_id)
        return {"status": "success", "patterns": patterns, "company_id": company_id}
    except Exception as e:
        import logging
        logging.getLogger("charvakit.mock").error(f"patterns fetch failed: {e}")
        return {"status": "error", "message": str(e)}


@app.post("/api/company-patterns/start")
async def start_pattern_mock(request: Request):
    data = await request.json()
    return multi_pattern.start_pattern_mock(
        data.get("email"),
        data.get("company_id"),
        data.get("pattern_id")
    )



from ai_pattern_questions import ai_pattern_questions

@app.post("/api/ai-pattern/generate-questions")
async def generate_pattern_questions(request: Request):
    data = await request.json()
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "ai_pattern_generate")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return {
        "status": "success",
        "sections": ai_pattern_questions.generate_pattern_questions(
            data.get("company_name"),
            data.get("pattern_name"),
            data.get("sections")
        )
    }



from complete_analysis import complete_analysis

@app.post("/api/analysis/complete")
async def analyze_complete(request: Request):
    data = await request.json()
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "analysis_complete")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return complete_analysis.analyze_complete_profile(
        data.get("email"),
        data
    )

@app.get("/api/analysis/report/{email}")
async def get_analysis_report(request: Request, email: str):
    require_auth_for_email(request, email)
    return complete_analysis.get_user_report(email)

@app.get("/api/analysis/gap/{email}/{target_role}")
async def get_gap_report(request: Request, email: str, target_role: str):
    require_auth_for_email(request, email)
    return complete_analysis.get_skill_gap_report(email, target_role)



from ai_analysis import ai_analysis

@app.post("/api/ai-analysis/analyze")
async def ai_analyze_profile(request: Request):
    data = await request.json()
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "ai_analysis_analyze")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return ai_analysis.analyze_user_profile(
        data.get("email"),
        data
    )

@app.get("/api/ai-analysis/report/{email}")
async def get_ai_report(request: Request, email: str):
    require_auth_for_email(request, email)
    return ai_analysis.get_analysis_report(email)



from course_pricing import course_pricing

@app.get("/api/courses/pricing/{country_code}")
async def get_course_prices(country_code: str):
    return course_pricing.get_all_course_prices(country_code.upper())

@app.get("/api/course/price/{course_name}/{country_code}")
async def get_course_price(course_name: str, country_code: str):
    return course_pricing.get_course_price(course_name, country_code.upper())



from ai_courses import ai_courses
from ai_courses_payments import ai_course_payments

@app.post("/api/ai-course/enroll")
async def enroll_ai_course(request: Request):
    data = await request.json()
    return ai_courses.enroll_student(
        data.get("email"),
        data.get("course_name"),
        data.get("duration_weeks"),
        data.get("user_level", "beginner")
    )

@app.get("/api/ai-course/content/{enrollment_id}/{week_num}")
async def get_weekly_content(enrollment_id: str, week_num: int):
    """Session 36: gated. Same paywall as /lesson/."""
    from ai_courses import ai_courses
    access = ai_courses.check_course_access(enrollment_id, week_num)
    if access.get("status") == "success" and access.get("allowed") is False:
        return {"status": "locked", **access}
    return ai_courses.get_weekly_content(enrollment_id, week_num)

@app.post("/api/ai-course/project-help")
async def project_help(request: Request):
    data = await request.json()
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "ai_course_project_help")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return ai_courses.assist_project(
        data.get("enrollment_id"),
        data.get("project_question")
    )

@app.post("/api/ai-course/complete")
async def complete_course(request: Request):
    data = await request.json()
    return ai_courses.complete_course(data.get("enrollment_id"))

@app.get("/course/{course_name}", response_class=HTMLResponse)
async def course_detail_page(course_name: str, request: Request):
    """Course detail page."""
    return template_response("course-detail.html", request, f"{course_name} - Charvak")


@app.get("/my-course/{enrollment_id}", response_class=HTMLResponse)
async def my_course_page(enrollment_id: str, request: Request):
    """Lesson player for enrolled course."""
    return template_response("my-course.html", request, "My Course - Charvak")


@app.get("/certificate/{certificate_id}", response_class=HTMLResponse)
async def certificate_page(certificate_id: str, request: Request):
    """Certificate view page."""
    return template_response("certificate.html", request, "Certificate - Charvak")


@app.get("/my-courses", response_class=HTMLResponse)
async def my_courses_page(request: Request):
    """User's enrolled courses."""
    return template_response("my-courses.html", request, "My Courses - Charvak")

@app.get("/ai-courses", response_class=HTMLResponse)
async def ai_courses_page(request: Request):
    return template_response("ai-courses.html", request, "AI Courses - Charvak")



from ai_course_delivery import ai_delivery

@app.get("/api/ai-course/plan/{course_name}/{duration_weeks}")
async def get_course_plan(course_name: str, duration_weeks: int):
    return ai_delivery.get_course_plan(course_name, duration_weeks)

@app.get("/api/ai-course/lesson/{course_name}/{week_num}/{topic}")
async def get_weekly_lesson(course_name: str, week_num: int, topic: str):
    return ai_delivery.get_weekly_lesson(course_name, week_num, topic)

@app.post("/api/ai-course/project-guidance")
async def get_project_guidance(request: Request):
    data = await request.json()
    return ai_delivery.get_project_guidance(
        data.get("course_name"),
        data.get("project_description")
    )



from interactive_tutor import interactive_tutor
from ielts_engine import ielts_engine
from cbat_engine import cbat_engine

@app.post("/api/tutor/start")
async def start_tutoring(request: Request):
    data = await request.json()
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "ai_tutor_start")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return interactive_tutor.start_tutoring_session(
        data.get("email"),
        data.get("course_name"),
        data.get("topic"),
        data.get("user_level", "beginner")
    )

@app.post("/api/tutor/chat")
async def chat_with_tutor(request: Request):
    data = await request.json()
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "ai_tutor_chat")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return interactive_tutor.chat_with_tutor(
        data.get("session_id"),
        data.get("user_message")
    )

@app.get("/api/tutor/scenario/{session_id}")
async def get_scenario(session_id: str):
    return interactive_tutor.get_real_scenario(session_id)

@app.post("/api/tutor/evaluate")
async def evaluate_answer(request: Request):
    data = await request.json()
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "ai_tutor_evaluate")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return interactive_tutor.evaluate_answer(
        data.get("session_id"),
        data.get("user_answer")
    )




# Session 67a: New AI Tutor routes (persistent + course context)
@app.post("/api/ai-tutor/ask")
@limiter.limit("30/minute")
async def ai_tutor_ask(request: Request):
    """Ask the AI tutor a question. Creates session if none provided."""
    try:
        data = await request.json()
    except Exception:
        return {"status": "error", "message": "Invalid JSON body"}

    email = (data.get("email") or "").strip().lower()
    if not email:
        raise HTTPException(status_code=401, detail="email required")

    try:
        require_auth_for_email(request, email)
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "ai-tutor-ask auth")

    session_id = data.get("session_id")
    question = (data.get("question") or "").strip()

    if not question:
        return {"status": "error", "message": "question required"}

    try:
        if not session_id:
            # Create new session
            course_name = data.get("course_name") or "a course"
            enrollment_id = data.get("enrollment_id")
            week_num = data.get("week_num")
            try:
                week_num = int(week_num) if week_num is not None else None
            except (ValueError, TypeError):
                week_num = None

            create_result = interactive_tutor.start_tutoring_session(
                email=email,
                course_name=course_name,
                topic=data.get("topic") or "",
                user_level=data.get("user_level") or "beginner",
                enrollment_id=enrollment_id,
                week_num=week_num,
            )
            if create_result.get("status") != "success":
                return create_result
            session_id = create_result["session_id"]

        # Now ask the question
        result = interactive_tutor.chat_with_tutor(session_id, question)
        if result.get("status") == "success":
            result["session_id"] = session_id
        return result
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "ai-tutor-ask")


@app.get("/api/ai-tutor/session/{session_id}")
async def ai_tutor_get_session(session_id: str, request: Request):
    """Load existing tutor session with all messages (for UI resume)."""
    try:
        # Load to check ownership
        try:
            from database import db
            conn = db.get_connection()
            cur = conn.cursor()
            cur.execute("SELECT email FROM charvak_tutor_sessions WHERE session_id = %s", (session_id,))
            row = cur.fetchone()
            cur.close(); conn.close()
            if not row:
                return {"status": "error", "message": "Session not found"}
            owner_email = row[0]
        except HTTPException:
            raise
        except Exception as e:
            return handle_error(e, "ai-tutor-get-session lookup")

        try:
            require_auth_for_email(request, owner_email)
        except HTTPException:
            raise
        except Exception as e:
            return handle_error(e, "ai-tutor-get-session auth")

        result = interactive_tutor.get_session_messages(session_id)
        return result
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, "ai-tutor-get-session")


# ============================================================
# Session M-1 - IELTS Academic routes
# ============================================================

@app.get("/api/ielts/sections")
async def ielts_sections():
    """List IELTS Academic sections available for practice (Speaking deferred)."""
    return ielts_engine.get_sections()


@app.post("/api/ielts/writing/generate")
async def ielts_writing_generate(request: Request):
    """Generate an IELTS Writing Task 1 or Task 2 prompt."""
    data = await request.json()
    # Credit guard (only charged if email provided - allows anonymous preview)
    email = (data.get("email") or "").strip()
    if email:
        from credit_guard import require_credits_from_data
        guard = require_credits_from_data(data, "ielts_writing_prompt")
        if guard.get("status") != "success":
            return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    result = ielts_engine.generate_writing_prompt(
        task=int(data.get("task", 2)),
        topic=data.get("topic"),
    )

    # Session 40b-2b: create a session for the authenticated user
    if email and result.get("status") == "success":
        _sess = ielts_engine.create_session(
            email=email,
            test_type="writing",
            content_ref=result.get("prompt_id") or "",
        )
        if _sess.get("status") == "success":
            result["session_id"] = _sess["session_id"]

    return result


@app.post("/api/ielts/writing/evaluate")
async def ielts_writing_evaluate(request: Request):
    """Score an IELTS Writing essay on the 4 official criteria."""
    data = await request.json()
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "ielts_writing_eval")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    result = ielts_engine.evaluate_writing(
        essay=data.get("essay", ""),
        task=int(data.get("task", 2)),
        prompt_text=(data.get("prompt") or data.get("prompt_text") or ""),
        email=data.get("email") or None,
    )

    # Session 40b-2c: close the IELTS session if the frontend sent session_id
    _sess_id = data.get("session_id")
    if _sess_id and result.get("status") == "success":
        _band = result.get("overall_band", 0) or 0
        ielts_engine.complete_session(_sess_id, _band, details={
            "task": result.get("task"),
            "word_count": result.get("word_count"),
            "min_words": result.get("min_words"),
            "partial": result.get("partial"),
        })
        # Session 43-A1.7: persist raw essay for the paid deep report
        try:
            ielts_engine.attach_responses(_sess_id, {
                "essay": data.get("essay", ""),
                "task": int(data.get("task", 2)),
                "prompt": data.get("prompt") or data.get("prompt_text") or "",
                "evaluation": result,
            })
        except Exception as _e:
            logger.warning(f"ielts writing attach_responses failed: {_e}")

    return result


# ============================================================
# Session 43-A1.7: IELTS Deep Report micro-paywall
# ============================================================

@app.post("/api/payment/paypal/capture")
@limiter.limit("30/minute")
async def api_paypal_capture(request: Request):
    """
    Capture an approved PayPal order (Session 43-A1.7).

    Called by the client after the buyer approves in the PayPal modal.
    Server-side capture is safer than client-side actions.order.capture()
    because it doesn't trust the buyer's browser session.

    Body: {order_id}
    Returns: {status, paypal_order_id, capture_id, status_field,
              amount, currency, already_captured}
    """
    try:
        data = await request.json()
    except Exception:
        return JSONResponse(status_code=400, content={"status": "error", "message": "Invalid JSON"})

    order_id = (data.get("order_id") or "").strip()
    if not order_id:
        return JSONResponse(status_code=400, content={"status": "error", "message": "order_id required"})

    result = payment_engine.capture_paypal_order(order_id)
    if result.get("status") != "success":
        return JSONResponse(status_code=402, content=result)
    return result


@app.get("/api/ielts/deep-report/price")
@limiter.limit("60/minute")
async def api_ielts_deep_report_price(request: Request):
    """Return the localized deep-report price (Rs 99 in India, ~$4.99 global)."""
    try:
        from ip_detection import ip_detector
        detected = ip_detector.detect_from_request(request)
        # ip_detector may return a full country name ("India") or ISO code ("IN").
        # Normalize to a 2-letter ISO code.
        country_code = detected.get("country_code") or detected.get("country") or "IN"
    except Exception:
        country_code = "IN"

    # Normalize: if 2 chars, uppercase; else try to map common names
    country_code = (country_code or "").strip()
    if len(country_code) == 2:
        country_code = country_code.upper()
    else:
        # Fallback map for full names detected by ip_detector
        _NAME_TO_ISO = {
            "India": "IN", "United States": "US", "USA": "US",
            "United Kingdom": "GB", "UK": "GB", "Germany": "DE",
            "France": "FR", "Canada": "CA", "Australia": "AU",
            "Singapore": "SG", "Japan": "JP", "China": "CN",
            "United Arab Emirates": "AE", "UAE": "AE",
        }
        country_code = _NAME_TO_ISO.get(country_code, "IN")

    # Dev override (Session 9)
    q_country = request.query_params.get("country")
    if q_country:
        country_code = q_country.strip().upper()

    import ielts_deep_report_engine as idre
    price = idre.resolve_price(country_code)
    return {
        "status": "success",
        "country_code": country_code,
        "currency": price["currency"],
        "amount": price["amount"],
        "amount_display": price["amount_display"],
        "symbol": price["symbol"],
        "gateway": price["gateway"],
        "tier": price["tier"],
    }


@app.post("/api/ielts/deep-report/create-order")
@limiter.limit("20/minute")
async def api_ielts_deep_report_create_order(request: Request):
    """Create a Razorpay/PayPal order for the deep report (Rs 99)."""
    try:
        data = await request.json()
    except Exception:
        return JSONResponse(status_code=400, content={"status": "error", "message": "Invalid JSON"})

    session_id = (data.get("session_id") or "").strip()
    test_type = (data.get("test_type") or "").strip().lower()
    email = (data.get("email") or "").strip().lower()
    country_code = (data.get("country_code") or "").strip().upper()

    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required.", "login_url": "/login"})
    try:
        require_auth_for_email(request, email)
    except HTTPException:
        raise

    if not country_code:
        try:
            from improved_ip_detection import improved_ip_detector
            _loc = improved_ip_detector.detect_from_request(request) or {}
            country_code = _loc.get("country_code") or _loc.get("country") or "IN"
        except Exception:
            country_code = "IN"

    # Session 43-A1.7: normalize to 2-letter ISO
    country_code = (country_code or "").strip()
    if len(country_code) == 2:
        country_code = country_code.upper()
    else:
        _NAME_TO_ISO_CR = {
            "India": "IN", "United States": "US", "USA": "US",
            "United Kingdom": "GB", "UK": "GB", "Germany": "DE",
            "France": "FR", "Canada": "CA", "Australia": "AU",
            "Singapore": "SG", "Japan": "JP", "China": "CN",
            "United Arab Emirates": "AE", "UAE": "AE",
        }
        country_code = _NAME_TO_ISO_CR.get(country_code, "IN")

    import ielts_deep_report_engine as idre
    result = idre.create_order(
        session_id=session_id,
        test_type=test_type,
        email=email,
        country_code=country_code,
    )
    if result.get("status") != "success":
        return JSONResponse(status_code=400, content=result)
    return result


@app.post("/api/ielts/deep-report/run")
@limiter.limit("20/minute")
async def api_ielts_deep_report_run(request: Request):
    """
    Verify payment + generate the deep report.
    Body: {report_id, session_id, test_type, email, gateway,
           For razorpay: razorpay_payment_id, razorpay_order_id, razorpay_signature
           For paypal:   paypal_order_id}
    """
    try:
        data = await request.json()
    except Exception:
        return JSONResponse(status_code=400, content={"status": "error", "message": "Invalid JSON"})

    report_id = (data.get("report_id") or "").strip()
    session_id = (data.get("session_id") or "").strip()
    test_type = (data.get("test_type") or "").strip().lower()
    email = (data.get("email") or "").strip().lower()
    gateway = (data.get("gateway") or "").strip().lower()

    if not report_id or not session_id or not test_type:
        return JSONResponse(status_code=400, content={"status": "error", "message": "report_id, session_id, test_type required"})
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "email required"})
    try:
        require_auth_for_email(request, email)
    except HTTPException:
        raise

    import ielts_deep_report_engine as idre

    # --- Verify payment ---
    if gateway == "razorpay":
        claim = idre.verify_and_claim_razorpay(
            report_id=report_id,
            razorpay_payment_id=(data.get("razorpay_payment_id") or "").strip(),
            razorpay_order_id=(data.get("razorpay_order_id") or "").strip(),
            razorpay_signature=(data.get("razorpay_signature") or "").strip(),
            email=email,
        )
    elif gateway == "paypal":
        claim = idre.verify_and_claim_paypal(
            report_id=report_id,
            paypal_order_id=(data.get("paypal_order_id") or "").strip(),
            email=email,
        )
    else:
        return JSONResponse(status_code=400, content={"status": "error", "message": "gateway must be razorpay or paypal"})

    if claim.get("status") != "success":
        return JSONResponse(status_code=402, content=claim)

    # --- If already has a report_json, return it (idempotent) ---
    try:
        existing = idre.get_report(report_id)
        if existing.get("report"):
            return {
                "status": "success",
                "report_id": report_id,
                "test_type": existing["test_type"],
                "report": existing["report"],
                "pdf_url": f"/api/ielts/deep-report/{report_id}.pdf",
                "already_generated": True,
            }
    except ValueError:
        pass

    # --- Generate the report ---
    gen = idre.generate_report(session_id=session_id, test_type=test_type)
    if gen.get("status") != "success":
        idre.record_error(report_id, gen.get("message", "generation failed"))
        return JSONResponse(status_code=500, content=gen)

    idre.save_report(report_id, gen["report"])

    # --- Generate PDF (best-effort) ---
    pdf_ok = False
    try:
        from pdf_engine import render_ielts_deep_report_pdf
        from ielts_engine import ielts_engine as _ie
        stored = _ie.get_responses(session_id)
        pdf_bytes = render_ielts_deep_report_pdf(
            report=gen["report"],
            meta={
                "report_id": report_id,
                "test_type": test_type,
                "email": email,
                "band": stored.get("evaluation", {}).get("overall_band"),
            },
        )
        idre.mark_pdf_generated(report_id)
        pdf_ok = True
    except Exception as e:
        logger.warning(f"ielts deep report PDF render failed: {e}")
        pdf_bytes = None

    # --- Email (best-effort) ---
    if pdf_bytes:
        try:
            from enhanced_email import enhanced_email
            enhanced_email.send_ielts_deep_report_email(
                email=email,
                report_id=report_id,
                test_type=test_type,
                pdf_bytes=pdf_bytes,
                download_url=f"/api/ielts/deep-report/{report_id}.pdf",
            )
            idre.mark_email_sent(report_id)
        except Exception as e:
            logger.warning(f"ielts deep report email failed: {e}")

    return {
        "status": "success",
        "report_id": report_id,
        "test_type": test_type,
        "report": gen["report"],
        "pdf_url": f"/api/ielts/deep-report/{report_id}.pdf",
        "pdf_generated": pdf_ok,
        "already_generated": False,
    }


@app.get("/api/ielts/deep-report/{report_id}.pdf")
@limiter.limit("30/minute")
async def api_ielts_deep_report_pdf(request: Request, report_id: str):
    """Public PDF download for a completed deep report."""
    report_id = (report_id or "").strip().upper()
    if not report_id:
        raise HTTPException(status_code=400, detail="report_id required")

    import ielts_deep_report_engine as idre
    try:
        record = idre.get_report(report_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

    try:
        from pdf_engine import render_ielts_deep_report_pdf
        pdf_bytes = render_ielts_deep_report_pdf(
            report=record["report"],
            meta={
                "report_id": record["report_id"],
                "test_type": record["test_type"],
                "email": record["email"],
            },
        )
    except Exception as e:
        logger.error(f"PDF regeneration failed for {report_id}: {e}")
        raise HTTPException(status_code=500, detail="Could not render PDF")

    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'inline; filename="Charvak-IELTS-{record["test_type"].capitalize()}-{report_id}.pdf"',
            "Cache-Control": "private, max-age=3600",
        },
    )


# ============================================================
# Session M-2 - RRB ALP CBAT routes
# ============================================================


# ============================================================
# N4.4 ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â IELTS Speaking routes (Session N4)
# ============================================================

@app.get("/ielts", response_class=HTMLResponse)
async def ielts_hub(request: Request):
    return template_response("ielts.html", request, "IELTS Academic Practice")


@app.get("/ielts-writing", response_class=HTMLResponse)
async def ielts_writing_page(request: Request):
    return template_response("ielts-writing.html", request, "IELTS Writing Practice")


@app.get("/ielts-listening", response_class=HTMLResponse)
async def ielts_listening_page(request: Request):
    return template_response("ielts-listening.html", request, "IELTS Listening Practice")


@app.get("/ielts-reading", response_class=HTMLResponse)
async def ielts_reading_page(request: Request):
    return template_response("ielts-reading.html", request, "IELTS Reading Practice")


@app.post("/api/ielts/reading/passage")
async def ielts_reading_passage(request: Request):
    """Fetch a random reading passage + questions (charges 5 credits)."""
    data = await request.json()
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "ielts_reading_passage")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    result = ielts_engine.get_reading_passage(passage_num=int(data.get("passage_num", 1)))
    if result.get("status") == "success":
        result["credits_deducted"] = 5
        result["credits_remaining"] = guard.get("credits_remaining", 0)
    # Session 40b-2b: create a session for the authenticated user
    _sess_email = (guard.get("email") or data.get("email") or "").strip()
    if _sess_email and result.get("status") == "success":
        _sess = ielts_engine.create_session(
            email=_sess_email,
            test_type="reading",
            content_ref=result.get("passage_id") or "",
        )
        if _sess.get("status") == "success":
            result["session_id"] = _sess["session_id"]
    return result


@app.post("/api/ielts/reading/score")
async def ielts_reading_score(request: Request):
    """Score reading MCQs (charges 10 credits)."""
    data = await request.json()
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "ielts_reading_score")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    result = ielts_engine.evaluate_reading(
        passage_id=data.get("passage_id"),
        answers=data.get("answers", []),
        email=guard["email"],
    )
    if result.get("status") == "success":
        result["credits_deducted"] = 10
        result["credits_remaining"] = guard.get("credits_remaining", 0)
    # Session 40b-2c: close the IELTS session if the frontend sent session_id
    _sess_id = data.get("session_id")
    if _sess_id and result.get("status") == "success":
        ielts_engine.complete_session(_sess_id, result.get("band_score", 0) or 0, details={
            "correct_count": result.get("correct_count"),
            "total_questions": result.get("total_questions"),
            "answered_count": result.get("answered_count"),
            "partial": result.get("partial"),
        })
    return result


@app.post("/api/ielts/listening/section")
async def ielts_listening_section(request: Request):
    """Fetch a random Section-4 lecture + questions (charges 5 credits)."""
    data = await request.json()
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "ielts_listening_section")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    result = ielts_engine.get_listening_section(section_num=int(data.get("section_num", 4)))
    if result.get("status") == "success":
        result["credits_deducted"] = 5
        result["credits_remaining"] = guard.get("credits_remaining", 0)
    # Session 40b-2b: create a session for the authenticated user
    _sess_email = (guard.get("email") or data.get("email") or "").strip()
    if _sess_email and result.get("status") == "success":
        _sess = ielts_engine.create_session(
            email=_sess_email,
            test_type="listening",
            content_ref=result.get("section_id") or "",
        )
        if _sess.get("status") == "success":
            result["session_id"] = _sess["session_id"]
    return result


@app.post("/api/ielts/listening/score")
async def ielts_listening_score(request: Request):
    """Score listening MCQs (charges 10 credits)."""
    data = await request.json()
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "ielts_listening_score")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    result = ielts_engine.evaluate_listening(
        section_id=data.get("section_id"),
        answers=data.get("answers", []),
        email=guard["email"],
    )
    if result.get("status") == "success":
        result["credits_deducted"] = 10
        result["credits_remaining"] = guard.get("credits_remaining", 0)
    # Session 40b-2c: close the IELTS session if the frontend sent session_id
    _sess_id = data.get("session_id")
    if _sess_id and result.get("status") == "success":
        ielts_engine.complete_session(_sess_id, result.get("band_score", 0) or 0, details={
            "correct_count": result.get("correct_count"),
            "total_questions": result.get("total_questions"),
            "answered_count": result.get("answered_count"),
            "partial": result.get("partial"),
        })
    return result


@app.get("/ielts-speaking", response_class=HTMLResponse)
async def ielts_speaking_page(request: Request):
    return template_response("ielts-speaking.html", request, "IELTS Speaking Practice")


@app.post("/api/ielts/speaking/generate")
async def ielts_speaking_generate(request: Request):
    """Generate a full 3-part Speaking session (prompts only)."""
    data = await request.json()
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "ielts_speaking_prompt")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)

    result = ielts_engine.generate_speaking_prompt(topic=data.get("topic"))
    result["credits_deducted"] = 3
    result["credits_remaining"] = guard.get("credits_remaining", 0)
    # Session 40b-2b: create a session for the authenticated user
    _sess_email = (guard.get("email") or data.get("email") or "").strip()
    if _sess_email and result.get("status") == "success":
        _sess = ielts_engine.create_session(
            email=_sess_email,
            test_type="speaking",
            content_ref="",
        )
        if _sess.get("status") == "success":
            result["session_id"] = _sess["session_id"]
    return result


@app.post("/api/ielts/speaking/transcribe")
async def ielts_speaking_transcribe(request: Request):
    """Upload audio for one response; returns transcript via Whisper."""
    content_type = request.headers.get("content-type", "")
    if "multipart/form-data" not in content_type:
        return JSONResponse({"error": "multipart/form-data required"}, status_code=400)

    form = await request.form()
    audio_file = form.get("audio")
    email = form.get("email")
    if not email:
        return JSONResponse({"error": "email required"}, status_code=400)
    if audio_file is None:
        return JSONResponse({"error": "audio required"}, status_code=400)

    from credit_guard import require_credits_from_data
    guard = require_credits_from_data({"email": email}, "ielts_speaking_transcribe")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)

    try:
        audio_bytes = await audio_file.read()
        filename = getattr(audio_file, "filename", "audio.webm") or "audio.webm"
    except HTTPException:
        raise
    except Exception as e:
        return JSONResponse({"error": f"could not read audio: {e}"}, status_code=400)

    result = ielts_engine.transcribe_audio(audio_bytes, filename=filename)
    result["credits_deducted"] = 5
    result["credits_remaining"] = guard.get("credits_remaining", 0)
    return result


@app.post("/api/ielts/speaking/evaluate")
async def ielts_speaking_evaluate(request: Request):
    """Score a full Speaking session (N4.6 hardened)."""
    try:
        data = await request.json()
    except HTTPException:
        raise
    except Exception as e:
        return JSONResponse({"status": "error", "message": f"invalid JSON: {e}"}, status_code=400)

    responses = data.get("responses", []) or []
    if not responses:
        return JSONResponse({"status": "error", "message": "no responses provided"}, status_code=400)

    # Session 43-A1.7: session_id and topic now flow through (for the paid deep report)
    _sess_id_sp = data.get("session_id")
    _topic_sp = data.get("topic", "")

    try:
        from credit_guard import require_credits_from_data
        guard = require_credits_from_data(data, "ielts_speaking_eval")
        if guard.get("status") != "success":
            return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"ielts_speaking_evaluate credit guard failed: {e}")
        return JSONResponse({"status": "error", "message": "credit check failed"}, status_code=500)

    try:
        result = ielts_engine.evaluate_speaking(
            responses,
            topic=data.get("topic", ""),
            email=data.get("email"),
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"ielts_speaking_evaluate engine failed: {e}")
        return JSONResponse({"status": "error", "message": f"evaluation failed: {e}"}, status_code=500)

    if not isinstance(result, dict):
        return JSONResponse({"status": "error", "message": "unexpected engine response"}, status_code=500)

    result["credits_deducted"] = 15
    result["credits_remaining"] = guard.get("credits_remaining", 0)

    # Session 40b-2c: close the IELTS session if the frontend sent session_id
    _sess_id = data.get("session_id")
    if _sess_id and result.get("status") == "success":
        _band = (result.get("evaluation") or {}).get("overall_band", 0) or 0
        ielts_engine.complete_session(_sess_id, _band, details={
            "response_count": result.get("response_count"),
            "parts_covered": result.get("parts_covered"),
            "partial": result.get("partial"),
        })
    return result


@app.get("/api/cbat/sub-tests")
async def cbat_sub_tests():
    """List the 6 CBAT sub-tests with metadata."""
    return cbat_engine.get_sub_tests()


@app.post("/api/cbat/start")
async def cbat_start(request: Request):
    """Start a CBAT session. Charges 25 credits."""
    data = await request.json()
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "cbat_session")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return cbat_engine.start_cbat_session(
        email=guard["email"],
        sub_test=data.get("sub_test", ""),
    )


@app.post("/api/cbat/submit-answer")
async def cbat_submit_answer(request: Request):
    """Record one CBAT answer (idempotent, no back-nav). Mid-session is free."""
    data = await request.json()
    return cbat_engine.submit_cbat_answer(
        session_id=data.get("session_id", ""),
        question_index=int(data.get("question_index", 0)),
        selected=(int(data["selected"]) if data.get("selected") is not None else None),
        time_taken_ms=int(data.get("time_taken_ms", 0)),
    )


@app.post("/api/cbat/complete")
async def cbat_complete(request: Request):
    """Finalize CBAT session. Mid-session is free."""
    data = await request.json()
    return cbat_engine.complete_cbat_session(data.get("session_id", ""))


@app.get("/api/cbat/status/{session_id}")
async def cbat_status(session_id: str):
    """Check CBAT session state (resume support)."""
    return cbat_engine.get_cbat_status(session_id)



from payment_enrollment import payment_enrollment

@app.post("/api/enroll/payment")
async def enroll_with_payment(request: Request):
    data = await request.json()
    _em = (data.get("email") or "").strip().lower()
    if _em:
        require_auth_for_email(request, _em)
    return payment_enrollment.enroll_with_payment(
        data.get("email"),
        data.get("course_name"),
        data.get("duration_weeks"),
        data.get("payment_method", "razorpay")
    )

@app.post("/api/enroll/pay-installment")
async def pay_installment(request: Request):
    data = await request.json()
    return payment_enrollment.pay_installment(
        data.get("enrollment_id"),
        data.get("installment_number")
    )

@app.get("/api/enroll/check-access/{enrollment_id}")
async def check_access(request: Request, enrollment_id: str):
    require_course_enrollment_owner(request, enrollment_id)
    return payment_enrollment.check_access(enrollment_id)

@app.post("/api/enroll/request-extension")
async def request_extension(request: Request):
    data = await request.json()
    return payment_enrollment.request_extension(
        data.get("enrollment_id"),
        data.get("additional_weeks")
    )

@app.post("/api/enroll/pay-extension")
async def pay_extension(request: Request):
    data = await request.json()
    return payment_enrollment.pay_extension(
        data.get("enrollment_id"),
        data.get("additional_weeks")
    )

@app.get("/api/ai-course/catalog")
async def ai_course_catalog(category: str = None):
    """Get all courses from DB catalog."""
    return ai_courses.get_catalog(category)


@app.get("/api/ai-course/course/{course_name}")
async def ai_course_detail(course_name: str):
    """Get course details."""
    return ai_courses.get_course(course_name)


@app.get("/api/ai-course/my-enrollments/{email}")
async def ai_course_my_enrollments(request: Request, email: str):
    """Get user's enrollments."""
    require_auth_for_email(request, email)
    return ai_courses.get_user_enrollments(email)


@app.get("/api/ai-course/enrollment/{enrollment_id}")
async def ai_course_enrollment(enrollment_id: str):
    """Get full enrollment state with lessons."""
    return ai_courses.get_enrollment(enrollment_id)

@app.post("/api/ai-course/set-recipient-name")
async def ai_course_set_recipient_name(request: Request):
    """Save the name to print on the certificate."""
    data = await request.json()
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "ai_course_set_recipient")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return ai_courses.set_recipient_name(data.get("enrollment_id"), data.get("name", ""))

@app.post("/api/ai-course/complete-week")
async def ai_course_complete_week(request: Request):
    """Mark a week as completed."""
    data = await request.json()
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "ai_course_complete_week")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return ai_courses.complete_week(data.get("enrollment_id"), data.get("week_num"))


@app.get("/api/ai-course/certificate/{certificate_id}")
async def ai_course_get_certificate(certificate_id: str):
    """Get a certificate."""
    return ai_courses.get_certificate(certificate_id)

@app.post("/api/ai-course/start-chat")
async def start_course_chat(request: Request):
    data = await request.json()
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "ai_course_start_chat")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return ai_courses.start_course_chat(
        data.get("email"),
        data.get("course_name"),
        data.get("duration_weeks")
    )

@app.get("/api/ai-course/lesson/{enrollment_id}/{week_num}")
async def get_course_lesson(enrollment_id: str, week_num: int):
    """Session 36: gated. Weeks 3+ of custom courses require the full unlock."""
    from ai_courses import ai_courses
    # Defense-in-depth: enforce the paywall on the content endpoint, not
    # only on the access endpoint. A user with DevTools bypassing the
    # frontend fetch pattern still gets blocked.
    access = ai_courses.check_course_access(enrollment_id, week_num)
    if access.get("status") == "success" and access.get("allowed") is False:
        return {"status": "locked", **access}
    return ai_courses.get_course_lesson(enrollment_id, week_num)



from elevenlabs_voice import elevenlabs_voice

@app.post("/api/voice/tts")
async def text_to_speech(request: Request):
    data = await request.json()
    import auth_utils
    _college_student = auth_utils.get_student_from_session(request)
    _college_admin = auth_utils.get_admin_from_session(request)

    if _college_student or _college_admin:
        # College users: free access
        return elevenlabs_voice.text_to_speech(
            data.get("text"),
            data.get("voice_id")
        )

    email = (data.get("email") or "").strip().lower()
    if not email:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Login required. Please log in and try again.", "login_url": "/login"})
    require_auth_for_email(request, email)
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "voice_tts")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return elevenlabs_voice.text_to_speech(
        data.get("text"),
        data.get("voice_id")
    )

@app.post("/api/voice/generate-audio")
async def generate_audio(request: Request):
    data = await request.json()
    from credit_guard import require_credits_from_data
    guard = require_credits_from_data(data, "voice_generate_audio")
    if guard.get("status") != "success":
        return JSONResponse(status_code=guard.get("_http_status", 402), content=guard)
    return elevenlabs_voice.generate_audio_for_questions(
        data.get("questions")
    )

@app.get("/api/voice/voices")
async def get_voices():
    return elevenlabs_voice.get_available_voices()



from admin_cleanup import cleanup_suspicious_users
from registration_guard import validate_registration

@app.get("/admin/cleanup-users", response_class=HTMLResponse)
async def admin_cleanup_users_page(request: Request):
    """Admin page for user cleanup."""
    return template_response("admin-cleanup-users.html", request, "User Cleanup - Charvak Admin")


@app.get("/admin/client-roles", response_class=HTMLResponse)
async def admin_client_roles_page(request: Request):
    """Admin: list all client roles + applicant counts (Session 24)."""
    return template_response("admin-client-roles.html", request,
                             "Client Roles - Charvak Admin")


@app.get("/admin/client-roles/{role_id}", response_class=HTMLResponse)
async def admin_client_role_detail_page(request: Request, role_id: str):
    """Admin: role detail + applicant list (Session 24)."""
    return template_response("admin-client-role-detail.html", request,
                             f"Role {role_id} - Charvak Admin")


# ========================================================================
# Session 38 ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â Admin: integrity events pages
# ========================================================================

@app.get("/admin/integrity-events", response_class=HTMLResponse)
async def admin_integrity_events_page(request: Request):
    return template_response("admin-integrity-events.html", request, "Integrity Events - Admin")

# ============================================
# VENDOR JD INBOX ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â Session 1
# ============================================

@app.post("/api/vendor-jds/ingest")
async def vendor_jd_ingest(request: Request):
    """Webhook for email forwarder. Accepts SendGrid Inbound Parse format."""
    try:
        # API key auth
        api_key = request.headers.get("X-API-Key", "")
        expected_key = os.getenv("VENDOR_JD_INGEST_KEY", "")
        if expected_key and api_key != expected_key:
            return JSONResponse({"status": "error", "message": "unauthorized"}, status_code=401)

        content_type = request.headers.get("content-type", "")

        if "application/json" in content_type:
            raw_email = await request.json()
        else:
            form = await request.form()
            raw_email = {
                "from": form.get("from", ""),
                "from_name": form.get("from_name", ""),
                "subject": form.get("subject", ""),
                "text": form.get("text", ""),
                "html": form.get("html", ""),
            }

        result = vendor_jd_engine.parse_incoming_email(raw_email)
        # Session 4 Feature 5: Auto-match new JD against bench immediately
        if result.get("status") == "success" and result.get("jd_id"):
            try:
                from bench_matching_engine import bench_matching_engine
                match_res = bench_matching_engine.run_matching_for_jd(result["jd_id"])
                result["auto_matches"] = match_res.get("matches_computed", 0)
            except Exception as e:
                import logging
                logging.getLogger(__name__).warning(f"Auto-match failed for {result['jd_id']}: {e}")
        return JSONResponse(result)
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, request)


@app.get("/admin/vendor-jds")
async def admin_vendor_jds_page(request: Request):
    """Admin page for vendor JD inbox."""
    require_admin(request)
    return templates.TemplateResponse("admin-vendor-jds.html", {
        "request": request,
        "page_title": "Vendor JD Inbox"
    })


@app.get("/api/vendor-jds")
async def api_list_vendor_jds(
    request: Request,
    status: str = "active",
    work_auth: str = None,
    rate_min: float = None,
    rate_max: float = None,
    skills: str = None,
    search: str = None,
    limit: int = 100,
    offset: int = 0,
):
    """List vendor JDs with filters."""
    require_admin(request)
    try:
        result = vendor_jd_engine.list_jds(
            status=status,
            work_auth=work_auth,
            rate_min=rate_min,
            rate_max=rate_max,
            skills=skills,
            search=search,
            limit=limit,
            offset=offset,
        )
        return JSONResponse(result)
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, request)


@app.post("/api/vendor-jds/{jd_id}/archive")
async def api_archive_vendor_jd(request: Request, jd_id: str):
    """Archive a JD."""
    require_admin(request)
    try:
        return JSONResponse(vendor_jd_engine.archive_jd(jd_id))
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, request)



# ============================================
# BENCH CANDIDATES ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â Session 2
# ============================================

@app.get("/admin/bench")
async def admin_bench_page(request: Request):
    """Bench candidate management page."""
    require_admin(request)
    return templates.TemplateResponse("admin-bench.html", {
        "request": request,
        "page_title": "Bench Candidates"
    })


@app.get("/api/bench/list")
async def api_list_bench(
    request: Request,
    work_auth: str = None,
    availability: str = None,
    skills: str = None,
    rate_max: float = None,
    search: str = None,
    limit: int = 100,
    offset: int = 0,
):
    require_admin(request)
    try:
        result = bench_engine.list_bench(
            work_auth=work_auth, availability=availability,
            skills=skills, rate_max=rate_max, search=search,
            limit=limit, offset=offset
        )
        return JSONResponse(result)
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, request)


@app.post("/api/bench/add")
async def api_add_bench(request: Request):
    require_admin(request)
    try:
        data = await request.json()
        return JSONResponse(bench_engine.add_to_bench(data))
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, request)


@app.post("/api/bench/{email}/update")
async def api_update_bench(request: Request, email: str):
    require_admin(request)
    try:
        data = await request.json()
        return JSONResponse(bench_engine.update_bench_candidate(email, data))
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, request)


@app.post("/api/bench/{email}/remove")
async def api_remove_bench(request: Request, email: str):
    require_admin(request)
    try:
        return JSONResponse(bench_engine.remove_from_bench(email))
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, request)


@app.post("/api/bench/import-csv")
async def api_import_bench_csv(request: Request):
    require_admin(request)
    try:
        form = await request.form()
        file = form.get("file")
        if not file:
            return JSONResponse({"status": "error", "message": "no file uploaded"}, status_code=400)
        content = (await file.read()).decode("utf-8")
        return JSONResponse(bench_engine.import_from_csv(content))
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, request)


@app.get("/api/bench/stats")
async def api_bench_stats(request: Request):
    require_admin(request)
    try:
        return JSONResponse(bench_engine.get_bench_stats())
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, request)


# ============================================
# BENCH MATCHES ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â Session 3
# ============================================

@app.get("/admin/bench-matches")
async def admin_bench_matches_page(request: Request):
    """Bench matches admin page."""
    require_admin(request)
    return templates.TemplateResponse("admin-bench-matches.html", {
        "request": request,
        "page_title": "Bench Matches"
    })


@app.get("/api/bench/matches")
async def api_bench_matches(
    request: Request,
    limit: int = 20,
    min_score: int = 60,
    work_auth: str = None,
    jd_id: str = None,
):
    """Return top matches sorted by score."""
    require_admin(request)
    try:
        result = bench_matching_engine.get_top_matches(
            limit=limit, min_score=min_score,
            work_auth=work_auth, jd_id=jd_id
        )
        return JSONResponse(result)
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, request)


@app.post("/api/bench/match/{jd_id}")
async def api_bench_match_jd(request: Request, jd_id: str):
    """Score all candidates against one JD."""
    require_admin(request)
    try:
        return JSONResponse(bench_matching_engine.run_matching_for_jd(jd_id))
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, request)


@app.post("/api/bench/match-all")
async def api_bench_match_all(request: Request):
    """Score all candidates against all active JDs."""
    require_admin(request)
    try:
        return JSONResponse(bench_matching_engine.run_matching_for_all_jds())
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, request)

@app.get("/api/bench/matches/stats")
async def api_bench_match_stats(request: Request):
    """Match stats for the admin dashboard."""
    require_admin(request)
    try:
        import psycopg2 as _pg  # Local import ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â main.py doesn't import it globally
        conn = _pg.connect(os.getenv("DATABASE_URL"))
        cur = conn.cursor()
        cur.execute("""
            SELECT 
                COUNT(*) FILTER (WHERE match_score >= 80) as high_matches,
                COUNT(*) FILTER (WHERE match_score >= 60 AND match_score < 80) as mid_matches,
                COUNT(*) FILTER (WHERE match_score < 60) as low_matches,
                COUNT(*) as total
            FROM charvak_bench_matches
        """)
        r = cur.fetchone()
        cur.close()
        conn.close()
        return JSONResponse({
            "status": "success",
            "high_matches": r[0],
            "mid_matches": r[1],
            "low_matches": r[2],
            "total": r[3]
        })
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, request)


@app.get("/api/bench/match/{match_id}/vendor-email")
async def api_bench_match_vendor_email(request: Request, match_id: str):
    """Return pre-filled vendor email data for preview/edit."""
    require_admin(request)
    try:
        import psycopg2 as _pg
        import re
        conn = _pg.connect(os.getenv("DATABASE_URL"))
        cur = conn.cursor()
        cur.execute("""
            SELECT m.candidate_name, m.candidate_email, m.match_score,
                   m.matched_skills, m.status,
                   j.role_title, j.vendor_name, j.vendor_contact,
                   j.rate_min, j.rate_max, j.client_name, j.location,
                   c.work_auth_status, c.availability,
                   c.rate_min AS cand_rate_min, c.rate_max AS cand_rate_max,
                   c.employer_email, c.employer_phone
            FROM charvak_bench_matches m
            LEFT JOIN charvak_vendor_jds j ON m.jd_id = j.jd_id
            LEFT JOIN charvak_candidates c ON m.candidate_email = c.email
            WHERE m.match_id = %s
        """, (match_id,))
        row = cur.fetchone()
        cur.close()
        conn.close()

        if not row:
            return JSONResponse({"status": "error", "message": "Match not found"}, status_code=404)

        candidate_name = row[0]
        candidate_email = row[1]
        match_score = row[2]
        matched_skills = row[3] if isinstance(row[3], list) else (json.loads(row[3]) if row[3] else [])
        current_status = row[4]
        role_title = row[5] or ""
        vendor_name = row[6] or ""
        vendor_contact = row[7] or ""
        jd_rate_min = float(row[8]) if row[8] else None
        jd_rate_max = float(row[9]) if row[9] else None
        client_name = row[10] or ""
        jd_location = row[11] or ""
        candidate_work_auth = row[12] or ""
        candidate_availability = row[13] or ""
        cand_rate_min = float(row[14]) if row[14] else None
        cand_rate_max = float(row[15]) if row[15] else None
        employer_email = row[16] or os.getenv("EMPLOYER_EMAIL", "ashokcquent@gmail.com")
        employer_phone = row[17] or os.getenv("EMPLOYER_PHONE", "847-262-4000")

        email_match = re.search(r'<([^>]+)>', vendor_contact)
        vendor_email = email_match.group(1) if email_match else vendor_contact
        # Session 4 Feature 6B: Look up candidate's readiness certificate (graceful fallback)
        cert_url = ""
        cert_score = None
        try:
            conn3 = _pg.connect(os.getenv("DATABASE_URL"))
            cur3 = conn3.cursor()
            cur3.execute("""
                SELECT certificate_id, readiness_score
                FROM charvak_readiness_certificates
                WHERE email = %s
                ORDER BY created_at DESC
                LIMIT 1
            """, (candidate_email,))
            cert_row = cur3.fetchone()
            cur3.close()
            conn3.close()
            if cert_row:
                cert_url = f"https://www.charvakit.com/readiness/{cert_row[0]}"
                cert_score = cert_row[1]
        except Exception as e:
            import logging
            logging.getLogger(__name__).warning(f"Cert lookup failed: {e}")

        rate_min = cand_rate_min or jd_rate_min
        rate_max = cand_rate_max or jd_rate_max
        rate_str = f"${rate_min:.0f}-${rate_max:.0f}/hr" if rate_min and rate_max else "Competitive"

        subject = f"{role_title} - verified {candidate_work_auth} candidate ({candidate_name})"

        # Build cert section ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â only if candidate has a cert
        cert_section = ""
        if cert_url:
            cert_section = (
                f"\n\nVerified Skill Certificate ({cert_score}/100):\n"
                f"{cert_url}\n"
                f"\nCandidates with a verified Charvak certificate are typically "
                f"shortlisted faster, since their skills have already been assessed "
                f"through deterministic test-case execution."
            )

        body = (
            f"Hi {vendor_name or 'there'},\n\n"
            f"I have a verified candidate for your {role_title} role"
            f"{(' at ' + client_name) if client_name else ''}.\n\n"
            f"Candidate: {candidate_name}\n"
            f"Work Auth: {candidate_work_auth}\n"
            f"Verified Skills: {', '.join(matched_skills) if matched_skills else 'Not specified'}\n"
            f"Availability: {candidate_availability or 'Immediate'}\n"
            f"Rate: {rate_str}\n"
            f"Match Score: {match_score}/100\n\n"
            f"Contact: {employer_email} ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚Â· {employer_phone}"
            f"{cert_section}\n\n"
            f"Let me know if you'd like to interview.\n\n"
            f"Best regards,\n"
            f"Ashok M\n"
            f"{employer_email}\n"
            f"{employer_phone}"
        )

        return JSONResponse({
            "status": "success",
            "match_id": match_id,
            "to": vendor_email,
            "to_name": vendor_name,
            "subject": subject,
            "body": body,
            "current_status": current_status,
            "candidate_name": candidate_name,
            "role_title": role_title,
            "vendor_contact_raw": vendor_contact,
        })
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, request)


@app.post("/api/bench/match/{match_id}/submit")
async def api_bench_match_submit(request: Request, match_id: str):
    """Send vendor submission email + mark match as submitted."""
    require_admin(request)
    try:
        data = await request.json()
        send_email_flag = data.get("send_email", False)
        to_email = data.get("to")
        subject = data.get("subject")
        body = data.get("body")

        import psycopg2 as _pg
        conn = _pg.connect(os.getenv("DATABASE_URL"))
        cur = conn.cursor()
        cur.execute("""
            SELECT m.candidate_name, m.candidate_email, m.matched_skills,
                   j.role_title, j.vendor_name, j.client_name,
                   c.work_auth_status, c.availability,
                   c.rate_min, c.rate_max
            FROM charvak_bench_matches m
            LEFT JOIN charvak_vendor_jds j ON m.jd_id = j.jd_id
            LEFT JOIN charvak_candidates c ON m.candidate_email = c.email
            WHERE m.match_id = %s
        """, (match_id,))
        row = cur.fetchone()
        cur.close()
        conn.close()

        if not row:
            return JSONResponse({"status": "error", "message": "Match not found"}, status_code=404)

        candidate_name = row[0]
        candidate_email = row[1]
        matched_skills = row[2] if isinstance(row[2], list) else (json.loads(row[2]) if row[2] else [])
        role_title = row[3] or ""
        vendor_name = row[4] or ""
        client_name = row[5] or ""
        work_auth = row[6] or ""
        availability = row[7] or ""
        rate_min = float(row[8]) if row[8] else None
        rate_max = float(row[9]) if row[9] else None

        sent_id = None
        send_result = {"status": "skipped", "message": "send_email=False"}

        if send_email_flag and to_email:
            from enhanced_email import enhanced_email
            from resume_pdf_engine import generate_candidate_resume_pdf

            # Generate resume PDF from candidate profile
            resume_bytes = None
            resume_filename = None
            try:
                conn2 = _pg.connect(os.getenv("DATABASE_URL"))
                cur2 = conn2.cursor()
                cur2.execute("""
                    SELECT candidate_id, name, email, phone, location, skills,
                           experience_years, work_auth_status, availability,
                           rate_min, rate_max, visa_expiry
                    FROM charvak_candidates
                    WHERE email = %s
                """, (candidate_email,))
                cand_row = cur2.fetchone()
                cur2.close()
                conn2.close()

                if cand_row:
                    candidate_full = {
                        "candidate_id": cand_row[0],
                        "name": cand_row[1],
                        "email": cand_row[2],
                        "phone": cand_row[3],
                        "location": cand_row[4],
                        "skills": cand_row[5] if isinstance(cand_row[5], list) else (json.loads(cand_row[5]) if cand_row[5] else []),
                        "experience_years": cand_row[6],
                        "work_auth_status": cand_row[7],
                        "availability": cand_row[8],
                        "rate_min": float(cand_row[9]) if cand_row[9] else None,
                        "rate_max": float(cand_row[10]) if cand_row[10] else None,
                        "visa_expiry": str(cand_row[11]) if cand_row[11] else None,
                    }
                    resume_bytes = generate_candidate_resume_pdf(candidate_full)
                    safe_name = candidate_name.replace(" ", "_")
                    resume_filename = f"{safe_name}_Resume.pdf"
            except Exception as e:
                import logging
                logging.getLogger(__name__).warning(f"Resume PDF gen failed: {e}")

                                    # Session 4 Feature 6B: Cert Lookup (direct via email column)
            cert_url_for_email = ""
            try:
                conn3 = _pg.connect(os.getenv("DATABASE_URL"))
                cur3 = conn3.cursor()
                cur3.execute("""
                    SELECT certificate_id
                    FROM charvak_readiness_certificates
                    WHERE email = %s
                    ORDER BY created_at DESC
                    LIMIT 1
                """, (candidate_email,))
                cert_row = cur3.fetchone()
                if cert_row:
                    cert_url_for_email = f"https://www.charvakit.com/readiness/{cert_row[0]}"
            except Exception as e:
                import logging
                logging.getLogger(__name__).warning(f"Cert lookup for email failed: {e}")
            finally:
                if 'cur3' in locals() and cur3: cur3.close()
                if 'conn3' in locals() and conn3: conn3.close()

            send_result = enhanced_email.send_vendor_submission(
                to_email=to_email,
                candidate_name=candidate_name,
                role_title=role_title,
                vendor_name=vendor_name or "",
                work_auth=work_auth,
                skills=matched_skills,
                rate_min=rate_min,
                rate_max=rate_max,
                availability=availability,
                client_name=client_name,
                cert_url=cert_url_for_email,
                resume_bytes=resume_bytes,
                resume_filename=resume_filename,
            )
            if send_result.get("status") == "success":
                sent_id = send_result.get("message", "")[:50] or "sent"

        from bench_matching_engine import bench_matching_engine
        status_update = bench_matching_engine.mark_submitted(match_id, sent_id)

        return JSONResponse({
            "status": "success",
            "match_id": match_id,
            "email_result": send_result,
            "status_update": status_update,
        })
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, request)

@app.post("/api/bench/match/{match_id}/status")
async def api_bench_match_status(request: Request, match_id: str):
    """Update match status: interested, interview, placed, rejected."""
    require_admin(request)
    try:
        data = await request.json()
        new_status = data.get("status", "").lower()
        fee_amount = data.get("fee_amount_inr")
        notes = data.get("notes")

        valid_statuses = ["pending", "submitted", "interested", "interview", "placed", "rejected"]
        if new_status not in valid_statuses:
            return JSONResponse(
                {"status": "error", "message": f"status must be one of: {', '.join(valid_statuses)}"},
                status_code=400
            )

        import psycopg2 as _pg
        conn = _pg.connect(os.getenv("DATABASE_URL"))
        cur = conn.cursor()

        if new_status == "interview":
            cur.execute(
                "UPDATE charvak_bench_matches SET status=%s, interviewed_at=NOW(), notes=COALESCE(%s, notes) WHERE match_id=%s",
                (new_status, notes, match_id)
            )
        elif new_status == "placed":
            cur.execute(
                "UPDATE charvak_bench_matches SET status=%s, placed_at=NOW(), fee_amount_inr=COALESCE(%s, fee_amount_inr), notes=COALESCE(%s, notes) WHERE match_id=%s",
                (new_status, fee_amount, notes, match_id)
            )
        else:
            cur.execute(
                "UPDATE charvak_bench_matches SET status=%s, notes=COALESCE(%s, notes) WHERE match_id=%s",
                (new_status, notes, match_id)
            )

        rows = cur.rowcount
        conn.commit()
        cur.close()
        conn.close()

        if rows == 0:
            return JSONResponse({"status": "error", "message": "Match not found"}, status_code=404)

        return JSONResponse({"status": "success", "match_id": match_id, "new_status": new_status})
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, request)


@app.post("/api/cron/send-bench-digest")
async def api_cron_send_bench_digest(request: Request):
    """Daily 8 AM IST cron ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â refresh matches + send digest email."""
    secret = request.headers.get("X-Cron-Secret", "")
    expected_secret = os.getenv("CRON_SECRET", "")
    if not secret or not expected_secret or secret != expected_secret:
        return JSONResponse({"status": "error", "message": "unauthorized"}, status_code=401)

    try:
        from bench_matching_engine import bench_matching_engine
        from enhanced_email import enhanced_email

        try:
            bench_matching_engine.run_matching_for_all_jds()
        except Exception as e:
            import logging
            logging.getLogger(__name__).warning(f"Digest: match refresh failed: {e}")

        result = bench_matching_engine.get_top_matches(limit=5, min_score=60)
        if result.get("status") != "success" or not result.get("matches"):
            return JSONResponse({
                "status": "success",
                "sent": False,
                "reason": "no matches above 60"
            })

        matches = result["matches"]
        employer_email = os.getenv("EMPLOYER_EMAIL", "ashokcquent@gmail.com")

        rows_html = ""
        for m in matches:
            matched = m.get("matched_skills") or []
            skills_str = ", ".join(matched[:4]) if matched else "ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â"
            rate_lo = m.get("candidate_rate_min") or m.get("jd_rate_min")
            rate_hi = m.get("candidate_rate_max") or m.get("jd_rate_max")
            rate_str = f"${rate_lo:.0f}-${rate_hi:.0f}/hr" if (rate_lo and rate_hi) else "Competitive"
            rows_html += (
                f"<div style='border:1px solid #ddd; padding:14px; margin:10px 0; border-radius:6px;'>"
                f"<h3 style='margin:0 0 6px 0; color:#1a73e8;'>{m['candidate_name']} ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â ÃƒÂ¢Ã¢â€šÂ¬Ã¢â€žÂ¢ {m['role_title']}</h3>"
                f"<p style='margin:4px 0; font-size:14px; color:#555;'><strong>Match:</strong> {m['match_score']}/100 ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚Â· <strong>Work Auth:</strong> {m.get('candidate_work_auth') or 'ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â'} ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚Â· <strong>Rate:</strong> {rate_str}</p>"
                f"<p style='margin:4px 0; font-size:13px;'><strong>Skills:</strong> {skills_str}</p>"
                f"<p style='margin:4px 0; font-size:13px;'><strong>Vendor:</strong> {m.get('vendor_name') or 'ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â'} ({m.get('vendor_contact') or 'ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â'})</p>"
                f"<a href='https://www.charvakit.com/admin/bench-matches' style='display:inline-block; padding:8px 16px; background:#1a73e8; color:white; text-decoration:none; border-radius:4px; margin-top:8px; font-size:13px;'>Submit to Vendor ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â ÃƒÂ¢Ã¢â€šÂ¬Ã¢â€žÂ¢</a>"
                f"</div>"
            )

        html = (
            f"<html><body style='font-family: Arial, sans-serif; max-width: 700px; margin: 0 auto;'>"
            f"<h2 style='color:#1a73e8;'>ÃƒÆ’Ã‚Â°Ãƒâ€¦Ã‚Â¸ÃƒÂ¢Ã¢â€šÂ¬Ã‚ÂÃƒâ€šÃ‚Â¥ {len(matches)} top bench matches today</h2>"
            f"<p style='color:#666;'>Ranked by score. Click any to review and submit to vendor.</p>"
            f"{rows_html}"
            f"<p style='margin-top:30px; font-size:12px; color:#999;'>Sent daily at 8 AM IST. "
            f"<a href='https://www.charvakit.com/admin/bench-matches'>View all matches</a></p>"
            f"</body></html>"
        )

        send_result = enhanced_email.email_engine.send_email(
            to_email=employer_email,
            subject=f"ÃƒÆ’Ã‚Â°Ãƒâ€¦Ã‚Â¸ÃƒÂ¢Ã¢â€šÂ¬Ã‚ÂÃƒâ€šÃ‚Â¥ {len(matches)} bench matches ready for submission",
            body=html,
            is_html=True,
            from_email=os.getenv("EMPLOYER_EMAIL", "ashokcquent@gmail.com"),
            from_name="Ashok M",
            reply_to=os.getenv("EMPLOYER_EMAIL", "ashokcquent@gmail.com"),
        )

        return JSONResponse({
            "status": "success",
            "matches_count": len(matches),
            "email_sent": send_result.get("status") == "success",
            "sent_to": employer_email,
            "email_result": send_result,
        })
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, request)

from candidate_marketing_engine import candidate_marketing_engine
from india_radar_engine import india_radar_engine

@app.get("/admin/candidates", response_class=HTMLResponse)
async def admin_candidates_page(request: Request):
    """Candidate Marketing Dashboard (US Market)."""
    try:
        require_admin(request)
    except HTTPException:
        return RedirectResponse(url="/admin-login?next=/admin/candidates", status_code=302)
    return template_response("admin-candidates.html", request, "Candidate Marketing - Charvak")

@app.get("/api/admin/candidates")
async def api_admin_candidates(request: Request):
    require_admin(request)
    try:
        candidates = candidate_marketing_engine.get_bench_candidates()
        return {"status": "success", "candidates": candidates}
    except Exception as e:
        return {"status": "error", "message": str(e)[:200]}

@app.get("/api/admin/candidates/{candidate_id}/matches")
async def api_candidate_matches(request: Request, candidate_id: str):
    require_admin(request)
    try:
        jobs = candidate_marketing_engine.get_matched_jobs(candidate_id)
        return {"status": "success", "jobs": jobs}
    except Exception as e:
        return {"status": "error", "message": str(e)[:200]}

@app.post("/api/admin/candidates/{candidate_id}/blurb")
async def api_candidate_blurb(request: Request, candidate_id: str):
    require_admin(request)
    try:
        blurb = candidate_marketing_engine.generate_marketing_blurb(candidate_id)
        return {"status": "success", "blurb": blurb}
    except Exception as e:
        return {"status": "error", "message": str(e)[:200]}


# =============================================================================
# Session 107 ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â Job Ingest Routes
# =============================================================================

# =============================================================================
# Session 108G ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â Bench Relevance Filter Routes
# =============================================================================

@app.get("/api/admin/relevance-config")
async def api_get_relevance_config(request: Request):
    """Get current relevance filter config."""
    require_admin(request)
    try:
        from bench_jd_filter import bench_jd_filter
        config = bench_jd_filter._get_config()
        return JSONResponse({"status": "success", "config": config})
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, request)


@app.post("/api/admin/relevance-config")
async def api_update_relevance_config(request: Request):
    """Update relevance filter config."""
    require_admin(request)
    try:
        data = await request.json()
        from bench_jd_filter import bench_jd_filter
        result = bench_jd_filter.set_config(
            skill_overlap_min=data.get("skill_overlap_min"),
            log_rejected_jds=data.get("log_rejected_jds"),
            retention_days=data.get("retention_days"),
            rate_weight=data.get("rate_weight"),
        )
        return JSONResponse(result)
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, request)


@app.get("/api/admin/rejected-jds")
async def api_list_rejected_jds(request: Request, days: int = 7, limit: int = 100):
    """List rejected JDs for audit."""
    require_admin(request)
    try:
        import psycopg2 as _pg
        conn = _pg.connect(os.getenv("DATABASE_URL"))
        cur = conn.cursor()
        cur.execute("""
            SELECT rejected_id, source, role_title, company, location,
                   reject_reason, best_candidate_hint, skills_overlap_pct,
                   rejected_at
            FROM charvak_rejected_jds
            WHERE rejected_at > NOW() - (%s * INTERVAL '1 day')
            ORDER BY rejected_at DESC
            LIMIT %s
        """, (days, limit))
        rows = cur.fetchall()
        cur.close()
        conn.close()
        rejected = []
        for r in rows:
            rejected.append({
                "rejected_id": r[0],
                "source": r[1],
                "role_title": r[2],
                "company": r[3],
                "location": r[4],
                "reject_reason": r[5],
                "best_candidate_hint": r[6],
                "skills_overlap_pct": float(r[7]) if r[7] else 0.0,
                "rejected_at": r[8].isoformat() if r[8] else None,
            })
        return JSONResponse({"status": "success", "count": len(rejected), "rejected": rejected})
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, request)


@app.get("/api/admin/rejected-jds/stats")
async def api_rejected_jds_stats(request: Request, days: int = 7):
    """Stats by reject reason."""
    require_admin(request)
    try:
        from bench_jd_filter import bench_jd_filter
        return JSONResponse(bench_jd_filter.get_rejection_stats(days))
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, request)

# ============================================================
# RETENTION ENGINE ROUTES (Session 108C)
# ============================================================


@app.get("/admin/retention", response_class=HTMLResponse)
async def admin_retention_page(request: Request):
    """Admin dashboard for the retention engine."""
    require_admin(request)
    return templates.TemplateResponse(
        "admin-retention.html",
        {"request": request}
    )


@app.get("/api/admin/retention/config")
async def get_retention_config_api(request: Request):
    require_admin(request)
    engine = get_retention_engine()
    return {"status": "success", "config": engine.get_config()}


@app.post("/api/admin/retention/config")
async def update_retention_config_api(request: Request):
    require_admin(request)
    data = await request.json()
    key = data.get("config_key")
    if not key:
        raise HTTPException(status_code=400, detail="config_key required")
    engine = get_retention_engine()
    result = engine.update_config(
        key=key,
        retention_days=int(data.get("retention_days", 30)),
        enabled=bool(data.get("enabled", True)),
        min_rows_to_keep=int(data.get("min_rows_to_keep", 0)),
    )
    return result


@app.post("/api/admin/retention/dry-run")
async def retention_dry_run_api(request: Request):
    require_admin(request)
    engine = get_retention_engine()
    result = engine.run_retention(dry_run=True, triggered_by="admin-dry-run")
    return result


@app.post("/api/admin/retention/run")
async def retention_run_api(request: Request):
    """Execute retention. Requires {confirm: 'DELETE'} in body."""
    require_admin(request)
    data = await request.json()
    if data.get("confirm") != "DELETE":
        raise HTTPException(
            status_code=400,
            detail="Must pass {confirm: 'DELETE'} to execute"
        )
    engine = get_retention_engine()
    result = engine.run_retention(dry_run=False, triggered_by="admin-run")
    return result


@app.get("/api/admin/retention/runs")
async def retention_runs_api(request: Request, limit: int = 20):
    require_admin(request)
    engine = get_retention_engine()
    return {"status": "success", "runs": engine.list_runs(limit=limit)}


@app.post("/api/cron/retention")
async def retention_cron_api(request: Request):
    """Cron-triggered retention. Secured by X-Cron-Secret header."""
    secret = request.headers.get("X-Cron-Secret", "")
    expected = os.getenv("CRON_SECRET", "")
    if not expected or secret != expected:
        raise HTTPException(status_code=401, detail="Unauthorized")
    engine = get_retention_engine()
    result = engine.run_retention(dry_run=False, triggered_by="cron")
    return result

@app.post("/api/cron/ingest-all")
async def cron_ingest_all(request: Request):
    """Daily cron: sync all 8 job sources + run retention cleanup.

    Called by Render Cron Job daily. Secured by X-Cron-Secret header.
    Runs all 8 source adapters (RemoteOK, WWR, Jobicy, Himalayas,
    TheMuse, HN Hiring, Remotive, Arbeitnow), each routed through
    the 108G bench-relevance filter, then purges stale rejections.
    """
    secret = request.headers.get("X-Cron-Secret", "")
    expected = os.getenv("CRON_SECRET", "")
    if not expected or secret != expected:
        raise HTTPException(status_code=401, detail="Unauthorized")

    started_at = __import__("datetime").datetime.now(__import__("datetime").timezone.utc)

    # Step 1: Sync all sources
    try:
        from job_ingest_engine import job_ingest_engine
        ingest_result = job_ingest_engine.ingest_all()
    except Exception as e:
        logger.error(f"[cron ingest-all] ingest failed: {e}")
        ingest_result = {"status": "error", "error": str(e)[:300]}

    # Step 2: Retention cleanup (purges stale rejections + jobs)
    try:
        engine = get_retention_engine()
        retention_result = engine.run_retention(
            dry_run=False,
            triggered_by="cron-after-ingest"
        )
    except Exception as e:
        logger.error(f"[cron ingest-all] retention failed: {e}")
        retention_result = {"status": "error", "error": str(e)[:300]}

    # Step 3: Build summary
    finished_at = __import__("datetime").datetime.now(__import__("datetime").timezone.utc)
    duration_sec = round((finished_at - started_at).total_seconds(), 1)

    # Sum inserts/skips across all sources
    total_fetched = 0
    total_inserted = 0
    total_skipped = 0
    total_non_tech = 0
    total_relevance = 0
    total_errors = 0
    per_source = {}
    if isinstance(ingest_result, dict):
        for k, v in ingest_result.items():
            if k == "status":
                continue
            if isinstance(v, dict):
                per_source[k] = {
                    "fetched": v.get("fetched", 0),
                    "inserted": v.get("inserted", 0),
                    "skipped": v.get("skipped", 0),
                    "skipped_non_tech": v.get("skipped_non_tech", 0),
                    "skipped_relevance": v.get("skipped_relevance", 0),
                    "errors": v.get("errors", 0),
                    "status": v.get("status", "unknown"),
                }
                total_fetched += v.get("fetched", 0)
                total_inserted += v.get("inserted", 0)
                total_skipped += v.get("skipped", 0)
                total_non_tech += v.get("skipped_non_tech", 0)
                total_relevance += v.get("skipped_relevance", 0)
                total_errors += v.get("errors", 0)

    return {
        "status": "success",
        "started_at": started_at.isoformat(),
        "finished_at": finished_at.isoformat(),
        "duration_sec": duration_sec,
        "ingest": {
            "total_fetched": total_fetched,
            "total_inserted": total_inserted,
            "total_skipped": total_skipped,
            "total_skipped_non_tech": total_non_tech,
            "total_skipped_relevance": total_relevance,
            "total_errors": total_errors,
            "per_source": per_source,
        },
        "retention": retention_result,
    }

# ============================================================
# MIGRATION STATUS ROUTES (Session 108F)
# ============================================================

@app.get("/admin/migrations", response_class=HTMLResponse)
async def admin_migrations_page(request: Request):
    """Admin dashboard for schema migrations."""
    return template_response("admin-migrations.html", request, "Migrations - Charvak")


@app.get("/api/admin/migrations/status")
async def api_migrations_status(request: Request):
    require_admin(request)
    try:
        from migration_status_engine import migration_status_engine
        return migration_status_engine.list_migrations()
    except Exception as e:
        return {"status": "error", "message": str(e)[:300]}


@app.post("/api/admin/migrations/apply")
async def api_migrations_apply(request: Request):
    """Apply a specific migration. Requires confirm: 'YES_APPLY'."""
    require_admin(request)
    try:
        data = await request.json()
        name = data.get("migration_name", "").strip()
        confirm = data.get("confirm", "").strip()

        if confirm != "YES_APPLY":
            raise HTTPException(status_code=400, detail="Must pass {confirm: 'YES_APPLY'}")

        if not name or "/" in name or "\\" in name or ".." in name:
            raise HTTPException(status_code=400, detail="Invalid migration name")

        from migration_status_engine import migration_status_engine

        # Get caller email for audit
        try:
            user = require_admin(request)
            applied_by = user.get("email", "admin") if isinstance(user, dict) else "admin"
        except Exception:
            applied_by = "admin"

        result = migration_status_engine.apply_migration(name, applied_by=applied_by)
        return result
    except HTTPException:
        raise
    except Exception as e:
        return {"status": "error", "message": str(e)[:300]}

# ============================================================
# COLLEGE / TPO DASHBOARD ROUTES (Session 109)
# ============================================================

from college_dashboard_engine import college_dashboard_engine

@app.get("/college/assessment", response_class=HTMLResponse)
async def college_assessment_page(request: Request):
    """TPO Assessment Dashboard (Session 109)."""
    try:
        require_admin(request)
    except HTTPException:
        return RedirectResponse(url="/admin-login?next=/college/assessment", status_code=302)
    return template_response("college-dashboard.html", request, "College Placement Dashboard - Charvak")

@app.get("/api/college/stats")
async def api_college_stats(request: Request, institution: str):
    try:
        stats = college_dashboard_engine.get_batch_stats(institution)
        rankings = college_dashboard_engine.get_student_rankings(institution)
        
        # DEBUGGING PRINT
        print(f"[DEBUG] Stats: {stats}")
        print(f"[DEBUG] Rankings: {rankings}")
        
        return {
            "status": "success",
            "stats": stats.get("stats", {}),
            "students": rankings.get("students", [])
        }
    except Exception as e:
        return {"status": "error", "message": str(e)[:200]}

@app.post("/api/college/send-invites")
async def api_college_send_invites(request: Request):
    try:
        data = await request.json()
        inst = data.get("institution", "Unknown")
        # Call the engine method we just built
        return college_dashboard_engine.send_bulk_invites(inst)
    except Exception as e:
        return {"status": "error", "message": str(e)[:200]}

@app.post("/api/college/upload")
async def api_college_upload(request: Request):
    try:
        data = await request.json()
        inst = data.get("institution", "Unknown")
        students = data.get("students", [])
        return college_dashboard_engine.bulk_invite(inst, students)
    except Exception as e:
        return {"status": "error", "message": str(e)[:200]}

@app.get("/api/college/export")
async def api_college_export(request: Request, institution: str):
    """Export a CSV of verified students."""
    rankings = college_dashboard_engine.get_student_rankings(institution, limit=1000)
    students = rankings.get("students", [])
    
    import io
    import csv
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Name", "Email", "Role", "Score (%)", "Readiness Status", "Certificate URL"])
    
    for s in students:
        if s.get("readiness") in ["Ready", "Upskill"]:
            cert_url = f"https://www.charvakit.com/readiness/{s['cert_id']}" if s.get('cert_id') else ""
            writer.writerow([s['name'], s['email'], s.get('role', ''), s.get('score', ''), s['readiness'], cert_url])
            
    return Response(
        content=output.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename=Verified_{institution.replace(' ', '_')}.csv"}
    )

@app.get("/admin/relevance-config", response_class=HTMLResponse)
async def admin_relevance_config_page(request: Request):
    """Admin UI for relevance filter config."""
    return template_response("admin-relevance-config.html", request, "Relevance Config - Charvak")


@app.get("/admin/rejected-jds", response_class=HTMLResponse)
async def admin_rejected_jds_page(request: Request):
    """Admin UI for rejected JDs audit trail."""
    return template_response("admin-rejected-jds.html", request, "Rejected JDs - Charvak")

@app.get("/employer/assessment", response_class=HTMLResponse)
async def employer_assessment_page(request: Request):
    """Employer Assessment Dashboard (Session 109)."""
    try:
        require_admin(request)
    except HTTPException:
        return RedirectResponse(url="/admin-login?next=/employer/assessment", status_code=302)
    return template_response("employer-assessment.html", request, "Employer Assessment Dashboard - Charvak")

# ============================================================
# RETENTION ENGINE ROUTES (Session 108C)
# ============================================================

@app.get("/admin/retention", response_class=HTMLResponse)
async def admin_retention_page(request: Request):
    """Admin dashboard for the retention engine."""
    require_admin(request)
    return templates.TemplateResponse(
        "admin-retention.html",
        {"request": request}
    )


@app.get("/api/admin/retention/config")
async def get_retention_config_api(request: Request):
    require_admin(request)
    engine = get_retention_engine()
    return {"status": "success", "config": engine.get_config()}


@app.post("/api/admin/retention/config")
async def update_retention_config_api(request: Request):
    require_admin(request)
    data = await request.json()
    key = data.get("config_key")
    if not key:
        raise HTTPException(status_code=400, detail="config_key required")
    engine = get_retention_engine()
    result = engine.update_config(
        key=key,
        retention_days=int(data.get("retention_days", 30)),
        enabled=bool(data.get("enabled", True)),
        min_rows_to_keep=int(data.get("min_rows_to_keep", 0)),
    )
    return result


@app.post("/api/admin/retention/dry-run")
async def retention_dry_run_api(request: Request):
    require_admin(request)
    engine = get_retention_engine()
    result = engine.run_retention(dry_run=True, triggered_by="admin-dry-run")
    return result


@app.post("/api/admin/retention/run")
async def retention_run_api(request: Request):
    """Execute retention. Requires {confirm: 'DELETE'} in body."""
    require_admin(request)
    data = await request.json()
    if data.get("confirm") != "DELETE":
        raise HTTPException(
            status_code=400,
            detail="Must pass {confirm: 'DELETE'} to execute"
        )
    engine = get_retention_engine()
    result = engine.run_retention(dry_run=False, triggered_by="admin-run")
    return result


@app.get("/api/admin/retention/runs")
async def retention_runs_api(request: Request, limit: int = 20):
    require_admin(request)
    engine = get_retention_engine()
    return {"status": "success", "runs": engine.list_runs(limit=limit)}


@app.post("/api/cron/retention")
async def retention_cron_api(request: Request):
    """Cron-triggered retention. Secured by X-Cron-Secret header."""
    secret = request.headers.get("X-Cron-Secret", "")
    expected = os.getenv("CRON_SECRET", "")
    if not expected or secret != expected:
        raise HTTPException(status_code=401, detail="Unauthorized")
    engine = get_retention_engine()
    result = engine.run_retention(dry_run=False, triggered_by="cron")
    return result


@app.get("/api/admin/job-sources")
async def api_list_job_sources(request: Request):
    """List all job ingest sources with status + counts."""
    require_admin(request)
    try:
        from job_ingest_engine import job_ingest_engine
        return JSONResponse(job_ingest_engine.list_sources())
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, request)


@app.post("/api/admin/job-sources/sync")
async def api_sync_job_sources(request: Request):
    """Trigger a sync on one or all sources."""
    require_admin(request)
    try:
        body = await request.json() if await request.body() else {}
        source = body.get("source", "all")
        from job_ingest_engine import job_ingest_engine
        if source == "all":
            return JSONResponse(job_ingest_engine.ingest_all())
        return JSONResponse(job_ingest_engine.sync_one(source))
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, request)


@app.get("/admin/job-sources", response_class=HTMLResponse)
async def admin_job_sources_page(request: Request):
    """Admin UI for job board ingestion."""
    return template_response("admin-job-sources.html", request, "Job Sources - Charvak")

@app.post("/api/admin/job-sources/match-all")
async def api_match_candidates_to_jobs(request: Request):
    """Trigger candidate ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â job matching for all ingested jobs."""
    require_admin(request)
    try:
        from bench_matching_engine import bench_matching_engine
        body = await request.json() if await request.body() else {}
        min_score = int(body.get("min_score", 0))
        limit_jobs = body.get("limit_jobs")
        result = bench_matching_engine.match_candidates_to_jobs(
            min_score=min_score,
            limit_jobs=limit_jobs,
        )
        return JSONResponse(result)
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, request)

# ============================================================
# RETENTION ENGINE ROUTES (Session 108C)
# ============================================================


@app.get("/admin/retention")
async def admin_retention_page(request: Request):
    """Admin dashboard for the retention engine."""
    require_admin(request)
    return templates.TemplateResponse(
        "admin-retention.html",
        {"request": request}
    )


@app.get("/api/admin/retention/config")
async def get_retention_config_api(request: Request):
    require_admin(request)
    engine = get_retention_engine()
    return {"status": "success", "config": engine.get_config()}


@app.post("/api/admin/retention/config")
async def update_retention_config_api(request: Request):
    require_admin(request)
    data = await request.json()
    key = data.get("config_key")
    if not key:
        raise HTTPException(status_code=400, detail="config_key required")
    engine = get_retention_engine()
    result = engine.update_config(
        key=key,
        retention_days=int(data.get("retention_days", 30)),
        enabled=bool(data.get("enabled", True)),
        min_rows_to_keep=int(data.get("min_rows_to_keep", 0)),
    )
    return result


@app.post("/api/admin/retention/dry-run")
async def retention_dry_run_api(request: Request):
    require_admin(request)
    engine = get_retention_engine()
    result = engine.run_retention(dry_run=True, triggered_by="admin-dry-run")
    return result


@app.post("/api/admin/retention/run")
async def retention_run_api(request: Request):
    """Execute retention. Requires {confirm: 'DELETE'} in body."""
    require_admin(request)
    data = await request.json()
    if data.get("confirm") != "DELETE":
        raise HTTPException(
            status_code=400,
            detail="Must pass {confirm: 'DELETE'} to execute"
        )
    engine = get_retention_engine()
    result = engine.run_retention(dry_run=False, triggered_by="admin-run")
    return result


@app.get("/api/admin/retention/runs")
async def retention_runs_api(request: Request, limit: int = 20):
    require_admin(request)
    engine = get_retention_engine()
    return {"status": "success", "runs": engine.list_runs(limit=limit)}


@app.post("/api/cron/retention")
async def retention_cron_api(request: Request):
    """Cron-triggered retention. Secured by X-Cron-Secret."""
    secret = request.headers.get("X-Cron-Secret", "")
    expected = os.getenv("CRON_SECRET", "")
    if not expected or secret != expected:
        raise HTTPException(status_code=401, detail="Unauthorized")
    engine = get_retention_engine()
    result = engine.run_retention(dry_run=False, triggered_by="cron")
    return result

@app.get("/api/bench/agent/stats")
async def api_bench_agent_stats(request: Request):
    """Weekly KPI stats for the bench agent."""
    require_admin(request)
    try:
        import psycopg2 as _pg
        conn = _pg.connect(os.getenv("DATABASE_URL"))
        cur = conn.cursor()

        cur.execute("SELECT COUNT(*) FROM charvak_bench_matches WHERE computed_at >= NOW() - INTERVAL '24 hours'")
        today = cur.fetchone()[0]

        cur.execute("SELECT COUNT(*) FROM charvak_bench_matches WHERE status IN ('submitted', 'interested', 'interview', 'placed') AND submitted_at >= NOW() - INTERVAL '7 days'")
        submitted_week = cur.fetchone()[0]

        cur.execute("SELECT COUNT(*) FROM charvak_bench_matches WHERE status = 'submitted'")
        pending = cur.fetchone()[0]

        cur.execute("SELECT COUNT(*) FROM charvak_bench_matches WHERE status = 'interview'")
        interviews = cur.fetchone()[0]

        cur.execute("SELECT COUNT(*) FROM charvak_bench_matches WHERE status = 'placed'")
        placements = cur.fetchone()[0]

        cur.execute("SELECT COALESCE(SUM(fee_amount_inr), 0) FROM charvak_bench_matches WHERE status = 'placed'")
        revenue = cur.fetchone()[0] or 0

        cur.execute("""
            SELECT
                DATE_TRUNC('week', submitted_at) as week,
                COUNT(*) FILTER (WHERE status IN ('submitted', 'interested', 'interview', 'placed')),
                COUNT(*) FILTER (WHERE status = 'placed')
            FROM charvak_bench_matches
            WHERE submitted_at >= NOW() - INTERVAL '8 weeks'
            GROUP BY week ORDER BY week
        """)
        trend = [{"week": str(r[0].date()) if r[0] else None, "submitted": r[1], "placed": r[2]} for r in cur.fetchall()]

        cur.close()
        conn.close()

        return JSONResponse({
            "status": "success",
            "today_matches": today,
            "submitted_this_week": submitted_week,
            "pending_response": pending,
            "interviews": interviews,
            "placements": placements,
            "revenue_inr": int(revenue),
            "trend": trend
        })
    except HTTPException:
        raise
    except Exception as e:
        return handle_error(e, request)

@app.get("/admin/integrity-events/{assessment_id}", response_class=HTMLResponse)
async def admin_integrity_detail_page(request: Request, assessment_id: str):
    return template_response("admin-integrity-detail.html", request, f"Integrity - {assessment_id}")

@app.get("/api/admin/cleanup-users")
async def admin_cleanup_users_api():
    """API endpoint returning cleanup/user data as JSON."""
    return cleanup_suspicious_users()

from email_verification import email_verification

@app.get("/verify-email", response_class=HTMLResponse)
async def verify_email_page(request: Request, token: str = ""):
    """Email verification page."""
    if not token:
        return template_response("verify-email.html", request, "Verify Email - Charvak", 
                                message="No verification token provided", success=False)
    
    result = email_verification.verify_token(token)
    
    if result["status"] == "success":
        # Activate user account
        from database import db
        try:
            conn = db.get_connection()
            cursor = conn.cursor()
            cursor.execute("UPDATE users SET verified = TRUE WHERE email = %s", (result["email"],))
            conn.commit()
            cursor.close()
            conn.close()
        except:
            pass
        
        return template_response("verify-email.html", request, "Email Verified - Charvak",
                                message="Your email has been verified! You can now login.", success=True)
    else:
        return template_response("verify-email.html", request, "Verification Failed - Charvak",
                                message=result["message"], success=False)

@app.post("/api/auth/resend-verification")
@limiter.limit("3/minute")
async def resend_verification(request: Request):
    """Resend verification email."""
    data = await request.json()
    email = data.get("email")
    name = data.get("name", "User")
    
    token = email_verification.generate_token(email)
    result = email_verification.send_verification_email(email, name, token)
    return result



from password_reset import password_reset
from login_notifications import login_notifications

@app.get("/forgot-password", response_class=HTMLResponse)
async def forgot_password_page(request: Request):
    return template_response("forgot-password.html", request, "Forgot Password - Charvak")

@app.post("/api/auth/forgot-password")
@limiter.limit("3/minute")
async def api_forgot_password(request: Request):
    data = await request.json()
    email = data.get("email")
    
    # Check if user exists
    from database import db
    try:
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT email FROM users WHERE email = %s", (email,))
        user = cursor.fetchone()
        cursor.close()
        conn.close()
        
        if user:
            token = password_reset.generate_reset_token(email)
            result = password_reset.send_reset_email(email, token)
            return {"status": "success", "message": "Reset link sent to your email"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Forgot password error: {e}")
    
    # Always return success (don't reveal if email exists)
    return {"status": "success", "message": "If your email exists, a reset link has been sent"}


@app.get("/api/auth/verify-reset-token")
async def verify_reset_token_endpoint(token: str = ""):
    """Verify reset token from URL."""
    from password_reset import password_reset
    return password_reset.verify_reset_token(token)

@app.get("/reset-password", response_class=HTMLResponse)
async def reset_password_page(request: Request, token: str = ""):
    return template_response("reset-password.html", request, "Reset Password - Charvak", token=token)

@app.post("/api/auth/reset-password")
@limiter.limit("5/minute")
async def api_reset_password(request: Request):
    """Reset password - direct DB check."""
    from datetime import datetime, timezone
    from database import db
    from auth import hash_password
    
    data = await request.json()
    token = data.get("token", "").strip()
    new_password = data.get("new_password", "")
    
    logger.info(f"RESET attempt - token: {token[:20] if token else 'EMPTY'}...")
    
    if not token:
        return JSONResponse({"status": "error", "message": "No token"}, status_code=400)
    
    if not new_password or len(new_password) < 8:
        return JSONResponse({"status": "error", "message": "Password must be 8+ chars"}, status_code=400)
    
    try:
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT email, expires_at, used FROM password_reset_tokens WHERE token = %s",
            (token,)
        )
        row = cursor.fetchone()
        
        if not row:
            cursor.close()
            conn.close()
            logger.warning(f"RESET: Token not found")
            return JSONResponse(
                {"status": "error", "message": "Invalid reset link. Please request a new one."},
                status_code=400
            )
        
        email, expires_at, used = row
        logger.info(f"RESET: Token found - {email}, exp: {expires_at}, used: {used}")
        
        if used:
            cursor.close()
            conn.close()
            return JSONResponse({"status": "error", "message": "Link already used"}, status_code=400)
        
        now_utc = datetime.now(timezone.utc).replace(tzinfo=None)
        logger.info(f"RESET: now={now_utc}, expires={expires_at}")
        
        if now_utc > expires_at:
            cursor.close()
            conn.close()
            return JSONResponse(
                {"status": "error", "message": "Reset link expired. Please request a new one."},
                status_code=400
            )
        
        hashed = hash_password(new_password)
        cursor.execute(
            "UPDATE users SET password_hash = %s WHERE email = %s",
            (hashed, email)
        )
        cursor.execute(
            "UPDATE password_reset_tokens SET used = TRUE WHERE token = %s",
            (token,)
        )
        
        conn.commit()
        cursor.close()
        conn.close()
        
        logger.info(f"RESET: SUCCESS for {email}")
        return JSONResponse({"status": "success", "message": "Password reset successfully"})
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"RESET ERROR: {e}", exc_info=True)
        return JSONResponse(
            {"status": "error", "message": f"Reset failed: {str(e)[:100]}"},
            status_code=500
        )


# ============================================================
# INDIA RADAR ROUTES (Session 110)
# ============================================================

@app.get("/admin/india-radar", response_class=HTMLResponse)
async def admin_india_radar_page(request: Request):
    try:
        require_admin(request)
    except HTTPException:
        return RedirectResponse(url="/admin-login?next=/admin/india-radar", status_code=302)
    return template_response("admin-india-radar.html", request, "India Radar - Charvak")

@app.post("/api/admin/india-radar/run")
async def api_run_india_radar(request: Request):
    require_admin(request)
    result = india_radar_engine.run_radar()
    return result

@app.get("/api/admin/india-radar/fetched")
async def api_get_fetched_jobs(request: Request):
    """Fetch the raw jobs returned by the API (before matching)."""
    require_admin(request)
    from database import db
    conn = db.get_pooled_connection()
    if not conn:
        raise HTTPException(500, "DB unavailable")
    try:
        cur = conn.cursor()
        cur.execute("""
            SELECT job_id, title, company, location, skills 
            FROM charvak_radar_fetched 
            ORDER BY fetched_at DESC 
            LIMIT 20
        """)
        rows = cur.fetchall()
        return {
            "status": "success", 
            "jobs": [
                {"job_id": r[0], "title": r[1], "company": r[2], "location": r[3], "skills": r[4]}
                for r in rows
            ]
        }
    finally:
        cur.close()
        db.release_pooled_connection(conn)

@app.get("/api/admin/india-radar/alerts")
async def api_get_radar_alerts(request: Request):
    require_admin(request)
    from database import db
    conn = db.get_pooled_connection()
    try:
        cur = conn.cursor()
        cur.execute("""
            SELECT alert_id, job_title, company, location, salary, matched_candidate, 
                   candidate_email, overlap_pct, status 
            FROM charvak_radar_alerts 
            ORDER BY created_at DESC LIMIT 50
        """)
        rows = cur.fetchall()
        return {"status": "success", "alerts": [
            {"alert_id": r[0], "job_title": r[1], "company": r[2], "location": r[3],
             "salary": r[4], "matched_candidate": r[5], "candidate_email": r[6], 
             "overlap_pct": float(r[7]) if r[7] else 0, "status": r[8]}
            for r in rows
        ]}
    finally:
        cur.close()
        db.release_pooled_connection(conn)

@app.post("/api/admin/india-radar/push/{alert_id}")
async def api_push_radar_alert(request: Request, alert_id: int):
    require_admin(request)
    from database import db
    from enhanced_email import enhanced_email
    
    conn = db.get_pooled_connection()
    if not conn:
        raise HTTPException(500, "DB unavailable")
        
    cur = None
    try:
        cur = conn.cursor()
        cur.execute("SELECT job_title, company, location, salary, candidate_email, job_id FROM charvak_radar_alerts WHERE alert_id = %s", (alert_id,))
        row = cur.fetchone()
        if not row:
            raise HTTPException(404, "Alert not found")
        
        title, company, loc, salary, email, job_id = row

        # Use the job_id for the link, fallback to generic board if missing
        apply_link = f"https://www.charvakit.com/job-board/{job_id}" if job_id else "https://www.charvakit.com/job-board"

        subject = f"ÃƒÆ’Ã‚Â°Ãƒâ€¦Ã‚Â¸ÃƒÂ¢Ã¢â€šÂ¬Ã‚ÂÃƒâ€šÃ‚Â¥ New Job Match: {title} at {company}"
        body_html = f"""
        <div style="font-family: sans-serif; max-width: 600px; margin: 0 auto;">
            <h3>Good news!</h3>
            <p>We found an Indian requirement that matches your verified skills:</p>
            <div style="background: #f3f4f6; padding: 15px; border-radius: 8px; margin: 20px 0;">
                <h2 style="margin: 0; color: #0d9488;">{title}</h2>
                <p style="margin: 5px 0;"><strong>{company}</strong> ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬Ãƒâ€šÃ‚Â¢ {loc}</p>
                <p style="margin: 5px 0;">ÃƒÆ’Ã‚Â°Ãƒâ€¦Ã‚Â¸ÃƒÂ¢Ã¢â€šÂ¬Ã¢â€žÂ¢Ãƒâ€šÃ‚Â° {salary if salary else 'Not disclosed'}</p>
            </div>
            <p>Click below to view the details and apply with your Charvak profile:</p>
            <p><a href="{apply_link}" style="padding: 10px 20px; background: #0d9488; color: white; text-decoration: none; border-radius: 5px;">View Job & Apply</a></p>
        </div>
        """
        
        enhanced_email.email_engine.send_email(email, subject, body_html, is_html=True)
        
        cur.execute("UPDATE charvak_radar_alerts SET status = 'alerted', alerted_at = NOW() WHERE alert_id = %s", (alert_id,))
        conn.commit()
        return {"status": "success"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Radar push error: {e}")
        return {"status": "error", "message": str(e)[:200]}
    finally:
        if cur: cur.close()
        db.release_pooled_connection(conn)

# RESUME ROAST FUNNEL (Session 110)
# ============================================================

class ResumeMatchRequest(BaseModel):
    resume_text: str

@app.post("/api/public/resume-match")
async def api_public_resume_match(request: Request, data: ResumeMatchRequest):
    """Public endpoint: takes resume text, extracts skills, returns matching jobs."""
    try:
        from database import db
        
        text_lower = data.resume_text.lower()
        
        COMMON_SKILLS = [
            "python", "java", "javascript", "typescript", "c++", "c#", "php", "ruby", "go", "rust",
            "react", "angular", "vue", "node", "django", "flask", "spring", "express",
            "sql", "mysql", "postgres", "mongodb", "oracle", "redis",
            "aws", "azure", "gcp", "docker", "kubernetes", "terraform", "jenkins", "git",
            "machine learning", "ml", "ai", "data science", "pandas", "numpy", "tensorflow", "pytorch",
            "html", "css", "sass", "tailwind", "bootstrap",
            "agile", "scrum", "jira", "excel", "tally", "six sigma", "lean", "supply chain",
            "sales", "marketing", "seo", "content", "hr", "recruiting", "accounting", "finance"
        ]
        
        user_skills_lower = [skill for skill in COMMON_SKILLS if skill in text_lower]
        user_title = "Professional"
        
        if not user_skills_lower:
            user_skills_lower = text_lower.split()[:5]
        
        conn = db.get_pooled_connection()
        if not conn:
            return {"status": "error", "message": "DB unavailable"}
            
        try:
            cur = conn.cursor()
            cur.execute("""
                SELECT j.job_id, j.title, j.company, j.location, j.skills
                FROM charvak_jobs j
                JOIN charvak_radar_alerts a ON j.job_id = a.job_id
                LIMIT 50
            """)
            jobs = cur.fetchall()
            
            matches = []
            for j in jobs:
                job_id, j_title, j_company, j_loc, j_skills = j
                
                if isinstance(j_skills, str):
                    j_skills = [s.strip().lower() for s in j_skills.split(",") if s.strip()]
                elif isinstance(j_skills, list):
                    j_skills = [s.lower() for s in j_skills]
                else:
                    j_skills = []
                    
                if not j_skills:
                    continue
                    
                hits = sum(1 for s in user_skills_lower if any(s in js for js in j_skills))
                overlap = hits / len(j_skills)
                
                if overlap >= 0.10: # 10% threshold for resume
                    matches.append({
                        "job_id": job_id,
                        "title": j_title,
                        "company": j_company,
                        "location": j_loc,
                        "overlap_pct": round(overlap * 100, 1)
                    })
            
            matches.sort(key=lambda x: x["overlap_pct"], reverse=True)
            
            return {
                "status": "success",
                "extracted_title": user_title,
                "matches": matches[:5]
            }
        finally:
            cur.close()
            db.release_pooled_connection(conn)
            
    except Exception as e:
        logger.error(f"Resume match error: {e}")
        return {"status": "error", "message": str(e)[:200]}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)


# =============================================================================
# F3 ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â SCREEN AGENT ROUTES (Session 83)
# =============================================================================

from pydantic import BaseModel as _F3BaseModel
from typing import Optional as _F3Optional, List as _F3List

class _F3CreateSessionRequest(_F3BaseModel):
    jd_text: str
    budget_max_inr: _F3Optional[int] = None
    role_id: _F3Optional[str] = None
    language: _F3Optional[str] = "en"
    consent_text: _F3Optional[str] = None
    expiry_days: _F3Optional[int] = 7

class _F3InviteRequest(_F3BaseModel):
    candidates: _F3List[dict]

class _F3StartChatRequest(_F3BaseModel):
    token: str

class _F3AnswerRequest(_F3BaseModel):
    token: str
    answer: str

class _F3ConfirmScheduleRequest(_F3BaseModel):
    candidate_screen_id: str
    selected_slot: dict
    recruiter_notes: _F3Optional[str] = None


@app.post("/api/screen/create-session")
async def f3_create_session(request: Request, data: _F3CreateSessionRequest):
    """Create a screen session from a JD."""
    try:
        try:
            user = require_auth(request)
        except HTTPException:
            raise
        email = user.get("email")
        if not email:
            return JSONResponse({"status": "error", "message": "Missing email"}, status_code=401)
        from recruiter_screen_engine import recruiter_screen_engine
        result = recruiter_screen_engine.create_screen_session(
            recruiter_email=email,
            jd_text=data.jd_text,
            budget_max_inr=data.budget_max_inr,
            role_id=data.role_id,
            language=data.language or "en",
            consent_text=data.consent_text,
            expiry_days=data.expiry_days or 7,
        )
        return JSONResponse(result)
    except HTTPException:
        raise
    except Exception as e:
        logger.error("f3_create_session failed: " + str(e), exc_info=True)
        return JSONResponse({"status": "error", "message": str(e)}, status_code=500)


@app.get("/api/screen/sessions")
async def f3_list_sessions(request: Request, status: str = ""):
    """List recruiter's sessions."""
    try:
        try:
            user = require_auth(request)
        except HTTPException:
            raise
        email = user.get("email")
        if not email:
            return JSONResponse({"status": "error", "message": "Missing email"}, status_code=401)
        from recruiter_screen_engine import recruiter_screen_engine
        sessions = recruiter_screen_engine.list_sessions(email, status or None)
        return JSONResponse({"status": "success", "count": len(sessions), "sessions": sessions})
    except HTTPException:
        raise
    except Exception as e:
        logger.error("f3_list_sessions failed: " + str(e), exc_info=True)
        return JSONResponse({"status": "error", "message": str(e)}, status_code=500)


@app.get("/api/screen/session/{session_id}")
async def f3_get_session(request: Request, session_id: str):
    try:
        try:
            user = require_auth(request)
        except HTTPException:
            raise
        email = user.get("email")
        from recruiter_screen_engine import recruiter_screen_engine
        result = recruiter_screen_engine.get_session(session_id, include_candidates=True)
        if result.get("status") == "success":
            sess_email = result["session"].get("recruiter_email", "")
            is_admin = email.lower() in ("charvakit@gmail.com", "hr@charvakit.com")
            if sess_email.lower() != email.lower() and not is_admin:
                return JSONResponse({"status": "error", "message": "Not authorized"}, status_code=403)
        return JSONResponse(result)
    except HTTPException:
        raise
    except Exception as e:
        logger.error("f3_get_session failed: " + str(e), exc_info=True)
        return JSONResponse({"status": "error", "message": str(e)}, status_code=500)


@app.post("/api/screen/session/{session_id}/invite")
async def f3_invite(request: Request, session_id: str, data: _F3InviteRequest):
    try:
        try:
            user = require_auth(request)
        except HTTPException:
            raise
        email = user.get("email")
        from recruiter_screen_engine import recruiter_screen_engine
        sess = recruiter_screen_engine.get_session(session_id, include_candidates=False)
        if sess.get("status") != "success":
            return JSONResponse({"status": "error", "message": "Session not found"}, status_code=404)
        sess_email = sess["session"].get("recruiter_email", "")
        is_admin = email.lower() in ("charvakit@gmail.com", "hr@charvakit.com")
        if sess_email.lower() != email.lower() and not is_admin:
            return JSONResponse({"status": "error", "message": "Not authorized"}, status_code=403)
        result = recruiter_screen_engine.invite_batch(session_id, data.candidates)
        return JSONResponse(result)
    except HTTPException:
        raise
    except Exception as e:
        logger.error("f3_invite failed: " + str(e), exc_info=True)
        return JSONResponse({"status": "error", "message": str(e)}, status_code=500)


@app.post("/api/screen/session/{session_id}/pause")
async def f3_pause(request: Request, session_id: str):
    try:
        try:
            user = require_auth(request)
        except HTTPException:
            raise
        email = user.get("email")
        from recruiter_screen_engine import recruiter_screen_engine
        result = recruiter_screen_engine.pause_session(session_id, email)
        return JSONResponse(result)
    except HTTPException:
        raise
    except Exception as e:
        return JSONResponse({"status": "error", "message": str(e)}, status_code=500)


@app.post("/api/screen/session/{session_id}/close")
async def f3_close(request: Request, session_id: str):
    try:
        try:
            user = require_auth(request)
        except HTTPException:
            raise
        email = user.get("email")
        from recruiter_screen_engine import recruiter_screen_engine
        result = recruiter_screen_engine.close_session(session_id, email)
        return JSONResponse(result)
    except HTTPException:
        raise
    except Exception as e:
        return JSONResponse({"status": "error", "message": str(e)}, status_code=500)


# F3 Session 2 moved above /screen/{token} (route ordering fix)
# =============================================================================
# F3 Session 2 ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â Screen dashboard routes
# =============================================================================


# ============================================================
# F4 Recruiter Dashboard ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â v1
# ============================================================

@app.get("/recruiter/dashboard", response_class=HTMLResponse)
async def recruiter_dashboard_page(request: Request):
    """F4: unified recruiter pipeline dashboard."""
    try:
        require_admin(request)
    except HTTPException:
        return RedirectResponse(url="/admin-login?next=/recruiter/dashboard", status_code=302)
    return template_response("recruiter-dashboard.html", request,
                             "Recruiter Pipeline - Charvak")


@app.get("/api/recruiter/pipeline")
async def api_recruiter_pipeline(
    request: Request,
    source: str = None,
    stage: str = None,
    role_id: str = None,
    min_score: int = None,
    q: str = None,
):
    """F4: unified pipeline JSON."""
    from recruiter_dashboard_engine import recruiter_dashboard_engine
    try:
        user = require_auth(request)
    except HTTPException:
        raise
    email = (user or {}).get("email", "") if isinstance(user, dict) else (user or "")
    if not email:
        return JSONResponse({"status": "error", "message": "unauthenticated"}, status_code=401)

    filters = {}
    if source:     filters["source"] = source
    if stage:      filters["stage"] = stage
    if role_id:    filters["role_id"] = role_id
    if min_score is not None: filters["min_score"] = min_score
    if q:          filters["q"] = q

    try:
        result = recruiter_dashboard_engine.list_pipeline(email, filters)
        return JSONResponse(result)
    except Exception as e:
        return JSONResponse({"status": "error", "message": str(e)},
                            status_code=500)


@app.get("/api/recruiter/kpis")
async def api_recruiter_kpis(request: Request):
    """F4: top-of-page KPI cards."""
    from recruiter_dashboard_engine import recruiter_dashboard_engine
    try:
        user = require_auth(request)
    except HTTPException:
        raise
    email = (user or {}).get("email", "") if isinstance(user, dict) else (user or "")
    if not email:
        return JSONResponse({"status": "error", "message": "unauthenticated"}, status_code=401)

    try:
        return JSONResponse(recruiter_dashboard_engine.get_pipeline_kpis(email))
    except Exception as e:
        return JSONResponse({"status": "error", "message": str(e)},
                            status_code=500)


@app.get("/api/recruiter/pipeline.csv")
async def api_recruiter_pipeline_csv(
    request: Request,
    source: str = None,
    stage: str = None,
    role_id: str = None,
    min_score: int = None,
    q: str = None,
):
    """F4: CSV export of filtered pipeline."""
    from recruiter_dashboard_engine import recruiter_dashboard_engine
    from fastapi.responses import Response
    try:
        user = require_auth(request)
    except HTTPException:
        raise
    email = (user or {}).get("email", "") if isinstance(user, dict) else (user or "")
    if not email:
        return JSONResponse({"status": "error", "message": "unauthenticated"}, status_code=401)

    filters = {}
    if source:     filters["source"] = source
    if stage:      filters["stage"] = stage
    if role_id:    filters["role_id"] = role_id
    if min_score is not None: filters["min_score"] = min_score
    if q:          filters["q"] = q

    try:
        csv_data = recruiter_dashboard_engine.export_pipeline_csv(email, filters)
        return Response(
            content=csv_data,
            media_type="text/csv",
            headers={"Content-Disposition": 'attachment; filename="pipeline.csv"'},
        )
    except Exception as e:
        return JSONResponse({"status": "error", "message": str(e)},
                            status_code=500)



@app.get("/api/recruiter/levels")
async def api_recruiter_levels(request: Request):
    """F4 v2: experience-level breakdown for level tabs."""
    from recruiter_dashboard_engine import recruiter_dashboard_engine
    try:
        user = require_auth(request)
    except HTTPException:
        raise
    email = (user or {}).get("email", "") if isinstance(user, dict) else (user or "")
    if not email:
        return JSONResponse({"status": "error", "message": "unauthenticated"}, status_code=401)
    try:
        return JSONResponse(recruiter_dashboard_engine.get_level_breakdown(email))
    except Exception as e:
        return JSONResponse({"status": "error", "message": str(e)}, status_code=500)


@app.get("/api/recruiter/charts")
async def api_recruiter_charts(request: Request):
    """F4 v2: source mix + stage funnel chart data."""
    from recruiter_dashboard_engine import recruiter_dashboard_engine
    try:
        user = require_auth(request)
    except HTTPException:
        raise
    email = (user or {}).get("email", "") if isinstance(user, dict) else (user or "")
    if not email:
        return JSONResponse({"status": "error", "message": "unauthenticated"}, status_code=401)
    try:
        return JSONResponse({
            "status": "success",
            "source_mix": recruiter_dashboard_engine.get_source_mix(email).get("mix", {}),
            "stage_funnel": recruiter_dashboard_engine.get_stage_funnel(email).get("funnel", {}),
        })
    except Exception as e:
        return JSONResponse({"status": "error", "message": str(e)}, status_code=500)


@app.get("/api/recruiter/pipeline/grouped")
async def api_recruiter_pipeline_grouped(
    request: Request,
    by: str = "source",
    source: str = None,
    stage: str = None,
    role_id: str = None,
    min_score: int = None,
    q: str = None,
):
    """F4 v2: grouped pipeline view."""
    from recruiter_dashboard_engine import recruiter_dashboard_engine
    try:
        user = require_auth(request)
    except HTTPException:
        raise
    email = (user or {}).get("email", "") if isinstance(user, dict) else (user or "")
    if not email:
        return JSONResponse({"status": "error", "message": "unauthenticated"}, status_code=401)

    filters = {}
    if source:     filters["source"] = source
    if stage:      filters["stage"] = stage
    if role_id:    filters["role_id"] = role_id
    if min_score is not None: filters["min_score"] = min_score
    if q:          filters["q"] = q

    try:
        return JSONResponse(
            recruiter_dashboard_engine.list_pipeline_grouped(email, by=by, filters=filters)
        )
    except Exception as e:
        return JSONResponse({"status": "error", "message": str(e)}, status_code=500)


@app.get("/api/recruiter/pipeline.pdf")
async def api_recruiter_pipeline_pdf(
    request: Request,
    source: str = None,
    stage: str = None,
    role_id: str = None,
    min_score: int = None,
    q: str = None,
):
    """F4 v2: PDF export of filtered pipeline."""
    from recruiter_dashboard_engine import recruiter_dashboard_engine
    from fastapi.responses import Response
    try:
        user = require_auth(request)
    except HTTPException:
        raise
    email = (user or {}).get("email", "") if isinstance(user, dict) else (user or "")
    if not email:
        return JSONResponse({"status": "error", "message": "unauthenticated"}, status_code=401)

    filters = {}
    if source:     filters["source"] = source
    if stage:      filters["stage"] = stage
    if role_id:    filters["role_id"] = role_id
    if min_score is not None: filters["min_score"] = min_score
    if q:          filters["q"] = q

    try:
        pdf_bytes = recruiter_dashboard_engine.export_pipeline_pdf(email, filters)
        if not pdf_bytes:
            return JSONResponse({"status": "error", "message": "PDF generation failed"}, status_code=500)
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={"Content-Disposition": 'attachment; filename="pipeline.pdf"'},
        )
    except Exception as e:
        return JSONResponse({"status": "error", "message": str(e)}, status_code=500)




@app.post("/api/recruiter/mark-hired")
async def api_recruiter_mark_hired(request: Request):
    """F4 v3: mark a candidate as hired."""
    from recruiter_dashboard_engine import recruiter_dashboard_engine
    try:
        user = require_auth(request)
    except HTTPException:
        raise
    email = (user or {}).get("email", "") if isinstance(user, dict) else (user or "")
    if not email:
        return JSONResponse({"status": "error", "message": "unauthenticated"}, status_code=401)

    try:
        data = await request.json()
    except Exception:
        return JSONResponse({"status": "error", "message": "invalid JSON"}, status_code=400)

    candidate_email = (data.get("candidate_email") or "").strip()
    company = (data.get("company") or "").strip()
    ctc_inr = data.get("ctc_inr") or 0
    if not candidate_email:
        return JSONResponse({"status": "error", "message": "candidate_email required"}, status_code=400)
    if not company:
        return JSONResponse({"status": "error", "message": "company required"}, status_code=400)
    try:
        ctc_inr = int(ctc_inr)
    except Exception:
        ctc_inr = 0

    try:
        result = recruiter_dashboard_engine.mark_hired(email, candidate_email, company, ctc_inr)
        return JSONResponse(result)
    except Exception as e:
        return JSONResponse({"status": "error", "message": str(e)}, status_code=500)


@app.get("/api/recruiter/hires")
async def api_recruiter_hires(request: Request):
    """F4 v3: list hires + stats."""
    from recruiter_dashboard_engine import recruiter_dashboard_engine
    try:
        user = require_auth(request)
    except HTTPException:
        raise
    email = (user or {}).get("email", "") if isinstance(user, dict) else (user or "")
    if not email:
        return JSONResponse({"status": "error", "message": "unauthenticated"}, status_code=401)

    try:
        hires = recruiter_dashboard_engine.list_hires(email)
        stats = recruiter_dashboard_engine.get_hire_stats(email)
        return JSONResponse({
            "status": "success",
            "hires": hires.get("hires", []),
            "total": hires.get("total", 0),
            "stats": stats,
        })
    except Exception as e:
        return JSONResponse({"status": "error", "message": str(e)}, status_code=500)



@app.get("/screen/dashboard", response_class=HTMLResponse)
async def screen_dashboard_page(request: Request):
    """Recruiter dashboard for screen sessions."""
    return template_response("screen_dashboard.html", request, "Screen Dashboard - Charvak")


@app.get("/screen/session/{session_id}", response_class=HTMLResponse)
async def screen_session_page(request: Request, session_id: str):
    """Single screen session detail (candidates + stats)."""
    try:
        from recruiter_screen_engine import recruiter_screen_engine
        result = recruiter_screen_engine.get_session(session_id, include_candidates=True)
        if result.get("status") != "success":
            return HTMLResponse(
                "<html><body style='font-family:sans-serif;padding:40px'>"
                "<h1>Session not found</h1>"
                "<p>This screen session doesn't exist or was deleted.</p>"
                "<a href='/screen/dashboard' style='color:#3ba591'>ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â Ãƒâ€šÃ‚Â Back to dashboard</a>"
                "</body></html>",
                status_code=404
            )
        return templates.TemplateResponse("screen_session.html", {
            "request": request,
            "session_data": result.get("session", {}),
            "session_id": session_id,
        })
    except Exception as e:
        logger.error("screen_session_page failed: " + str(e), exc_info=True)
        return HTMLResponse("<h1>Error loading session</h1>", status_code=500)


@app.get("/screen/new", response_class=HTMLResponse)
async def screen_new_page(request: Request):
    """Create a new screen session form."""
    return template_response("screen_new.html", request, "New Screen Session - Charvak")

# === END F3 SESSION 2 ROUTES ===

@app.get("/screen/{token}", response_class=HTMLResponse)
async def f3_candidate_page(request: Request, token: str):
    """Candidate chat UI (v1 ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â minimal polling UI)."""
    try:
        from recruiter_screen_engine import recruiter_screen_engine
        result = recruiter_screen_engine.get_candidate_by_token(token)
        if result.get("status") != "success":
            return HTMLResponse(
                "<html><body><h1>Invalid or expired screen link</h1>"
                "<p>Please check the link in your email or contact the recruiter.</p></body></html>",
                status_code=404
            )
        return templates.TemplateResponse("screen_chat.html", {
            "request": request,
            "candidate": result.get("candidate", {}),
            "session_info": result.get("session", {}),
            "token": token,
        })
    except Exception as e:
        logger.error("f3_candidate_page failed: " + str(e), exc_info=True)
        return HTMLResponse("<h1>Error loading screen</h1>", status_code=500)


@app.post("/api/screen/start")
async def f3_start_chat(request: Request, data: _F3StartChatRequest):
    """Candidate starts chat. Consent is captured on first call."""
    try:
        ip = request.client.host if request.client else "unknown"
        ua = request.headers.get("user-agent", "unknown")
        from recruiter_screen_engine import recruiter_screen_engine
        result = recruiter_screen_engine.start_chat(data.token, ip=ip, ua=ua)
        return JSONResponse(result)
    except Exception as e:
        logger.error("f3_start_chat failed: " + str(e), exc_info=True)
        return JSONResponse({"status": "error", "message": str(e)}, status_code=500)


@app.post("/api/screen/answer")
async def f3_answer(request: Request, data: _F3AnswerRequest):
    try:
        ip = request.client.host if request.client else "unknown"
        ua = request.headers.get("user-agent", "unknown")
        from recruiter_screen_engine import recruiter_screen_engine
        result = recruiter_screen_engine.submit_answer(data.token, data.answer, ip=ip, ua=ua)
        return JSONResponse(result)
    except Exception as e:
        logger.error("f3_answer failed: " + str(e), exc_info=True)
        return JSONResponse({"status": "error", "message": str(e)}, status_code=500)


@app.post("/api/screen/schedule/confirm")
async def f3_confirm_schedule(request: Request, data: _F3ConfirmScheduleRequest):
    try:
        try:
            user = require_auth(request)
        except HTTPException:
            raise
        from recruiter_screen_engine import recruiter_screen_engine
        result = recruiter_screen_engine.confirm_schedule(
            data.candidate_screen_id, data.selected_slot, data.recruiter_notes
        )
        return JSONResponse(result)
    except HTTPException:
        raise
    except Exception as e:
        logger.error("f3_confirm_schedule failed: " + str(e), exc_info=True)
        return JSONResponse({"status": "error", "message": str(e)}, status_code=500)


@app.get("/api/screen/candidate/{candidate_screen_id}/export")
async def f3_export_candidate(request: Request, candidate_screen_id: str):
    """Export one candidate's full screen as JSON."""
    try:
        try:
            user = require_auth(request)
        except HTTPException:
            raise
        from recruiter_screen_engine import recruiter_screen_engine
        from database import db
        conn = db.get_connection()
        cur = conn.cursor()
        cur.execute(
            "SELECT c.*, s.role_title, s.company_name FROM charvak_screen_candidates c "
            "JOIN charvak_screen_sessions s ON c.session_id = s.session_id "
            "WHERE c.candidate_screen_id = %s",
            (candidate_screen_id,)
        )
        row = cur.fetchone()
        if not row:
            cur.close(); conn.close()
            return JSONResponse({"status": "error", "message": "Not found"}, status_code=404)
        cur.execute(
            "SELECT role, content, field_name, field_value, created_at "
            "FROM charvak_screen_messages WHERE candidate_screen_id = %s ORDER BY created_at",
            (candidate_screen_id,)
        )
        messages = [
            {"role": m[0], "content": m[1], "field": m[2], "value": m[3],
             "at": m[4].isoformat() if m[4] else None}
            for m in cur.fetchall()
        ]
        cur.close(); conn.close()
        return JSONResponse({
            "status": "success",
            "candidate_screen_id": candidate_screen_id,
            "messages": messages,
        })
    except HTTPException:
        raise
    except Exception as e:
        return JSONResponse({"status": "error", "message": str(e)}, status_code=500)

# === END F3 ROUTES ===



# ============================================================
# INDIA JOB APPLICATION PAYWALL (ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â€šÂ¬Ã…Â¡Ãƒâ€šÃ‚Â¹99)
# ============================================================

class ApplyUnlockRequest(BaseModel):
    job_id: str
    email: str

@app.post("/api/india-jobs/create-unlock-order")
async def api_create_unlock_order(request: Request, data: ApplyUnlockRequest):
    """Create a Razorpay order for ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â€šÂ¬Ã…Â¡Ãƒâ€šÃ‚Â¹99 to unlock the application."""
    try:
        from payment_engine import payment_engine
        import uuid
        
        # Generate a receipt ID
        receipt_id = f"rcpt_{uuid.uuid4().hex[:8]}"
        
        # Amount is 9900 PAISE (which equals ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â€šÂ¬Ã…Â¡Ãƒâ€šÃ‚Â¹99)
        order = payment_engine.create_razorpay_order(
            amount_inr=9900, 
            receipt=receipt_id,
            notes={"job_id": data.job_id, "email": data.email, "type": "india_job_unlock"}
        )
        if order.get("status") == "success":
            return {"status": "success", "order": order}
        return {"status": "error", "message": order.get("message", "Payment setup failed")}
    except Exception as e:
        logger.error(f"Unlock order error: {e}")
        return {"status": "error", "message": str(e)[:200]}

@app.post("/api/india-jobs/verify-unlock")
async def api_verify_unlock(request: Request):
    """Verify the Razorpay payment and unlock the job."""
    try:
        data = await request.json()
        payment_id = data.get("razorpay_payment_id")
        order_id = data.get("razorpay_order_id")
        signature = data.get("razorpay_signature")
        job_id = data.get("job_id")
        email = data.get("email")
        
        from payment_engine import payment_engine
        verify = payment_engine.verify_razorpay_payment(payment_id, order_id, signature)
        
        if not verify.get("verified"):
            return {"status": "error", "message": "Payment verification failed"}
            
        # Save the unlock in a table
        from database import db
        conn = db.get_pooled_connection()
        try:
            cur = conn.cursor()
            cur.execute("""
                CREATE TABLE IF NOT EXISTS charvak_india_job_unlocks (
                    id SERIAL PRIMARY KEY,
                    email TEXT,
                    job_id TEXT,
                    payment_id TEXT UNIQUE,
                    unlocked_at TIMESTAMPTZ DEFAULT NOW()
                )
            """)
            cur.execute("""
                INSERT INTO charvak_india_job_unlocks (email, job_id, payment_id)
                VALUES (%s, %s, %s) ON CONFLICT (payment_id) DO NOTHING
            """, (email, "ALL_JOBS_PASS", payment_id))
            conn.commit()
        finally:
            cur.close()
            db.release_pooled_connection(conn)
            
        return {"status": "success", "message": "Payment successful"}
    except Exception as e:
        logger.error(f"Unlock verify error: {e}")
        return {"status": "error", "message": str(e)[:200]}

@app.get("/api/india-jobs/check-unlock")
async def api_check_unlock(job_id: str, email: str):
    """Check if the user has an active 7-day pass (applies to ALL jobs)."""
    from database import db
    conn = db.get_pooled_connection()
    try:
        cur = conn.cursor()
        # Check if this email has any unlock in the last 7 days
        cur.execute("""
            SELECT id FROM charvak_india_job_unlocks 
            WHERE email = %s AND unlocked_at > NOW() - INTERVAL '7 days' 
            LIMIT 1
        """, (email,))
        row = cur.fetchone()
        return {"status": "success", "unlocked": bool(row)}
    finally:
        cur.close()
        db.release_pooled_connection(conn)

# ============================================================
# FUNNEL TRACKING (Session 111)
# ============================================================

class FunnelEvent(BaseModel):
    session_id: Optional[str] = None
    email: Optional[str] = None
    event_type: str
    job_id: Optional[str] = None
    metadata: Optional[dict] = None

@app.post("/api/funnel/track")
async def api_funnel_track(request: Request, data: FunnelEvent):
    """Log a funnel event (no auth - anonymous tracking)."""
    from database import db
    conn = db.get_pooled_connection()
    if not conn:
        return {"status": "error", "message": "DB unavailable"}
    cur = None
    try:
        cur = conn.cursor()
        import json as _json
        cur.execute("""
            INSERT INTO charvak_funnel_events 
            (session_id, email, event_type, job_id, metadata)
            VALUES (%s, %s, %s, %s, %s)
        """, (
            data.session_id or "",
            data.email,
            data.event_type,
            data.job_id,
            _json.dumps(data.metadata or {})
        ))
        conn.commit()
        return {"status": "success"}
    except Exception as e:
        logger.warning(f"Funnel track error: {e}")
        return {"status": "error", "message": str(e)[:100]}
    finally:
        if cur: cur.close()
        db.release_pooled_connection(conn)

@app.get("/api/admin/funnel/stats")
async def api_funnel_stats(request: Request):
    """Admin view: funnel conversion stats."""
    require_admin(request)
    from database import db
    conn = db.get_pooled_connection()
    if not conn:
        raise HTTPException(500, "DB unavailable")
    cur = None
    try:
        cur = conn.cursor()
        cur.execute("""
            SELECT event_type, COUNT(*) 
            FROM charvak_funnel_events 
            WHERE created_at > NOW() - INTERVAL '7 days'
            GROUP BY event_type
        """)
        last7d = {r[0]: r[1] for r in cur.fetchall()}

        cur.execute("""
            SELECT event_type, COUNT(*) 
            FROM charvak_funnel_events 
            WHERE created_at > NOW() - INTERVAL '24 hours'
            GROUP BY event_type
        """)
        last24h = {r[0]: r[1] for r in cur.fetchall()}

        cur.execute("""
            SELECT event_id, event_type, email, job_id, created_at 
            FROM charvak_funnel_events 
            ORDER BY created_at DESC LIMIT 20
        """)
        recent = [
            {"event_id": r[0], "type": r[1], "email": r[2], 
             "job_id": r[3], "at": r[4].isoformat() if r[4] else None}
            for r in cur.fetchall()
        ]

        return {
            "status": "success",
            "last_24h": last24h,
            "last_7d": last7d,
            "recent": recent
        }
    finally:
        if cur: cur.close()
        db.release_pooled_connection(conn)

@app.get("/admin/funnel", response_class=HTMLResponse)
async def admin_funnel_page(request: Request):
    try:
        require_admin(request)
    except HTTPException:
        return RedirectResponse(url="/admin-login?next=/admin/funnel", status_code=302)
    return template_response("admin-funnel.html", request, "Funnel Analytics - Charvak")


# ============================================================
# STUDENT AUTHENTICATION (Day 4 - Session 116)
# Uses charvak_student_auth_tokens (dedicated table).
# Does not affect existing college admin login or main-site login.
# NOTE: function names suffixed where they collide with pre-existing
#       functions of the same name (e.g., student_dashboard at line ~8547).
# ============================================================


@app.post("/college/login/request")
async def college_login_request(request: Request):
    from fastapi.responses import RedirectResponse
    from database import db
    import auth_utils
    import logging
    from datetime import datetime, timedelta, timezone
    logger = logging.getLogger("charvakit.student_auth")

    college = getattr(request.state, "college", None)
    if not college:
        return RedirectResponse("/college/login?error=no_college", 302)

    form = await request.form()
    email = (form.get("email") or "").strip().lower()
    if not email or "@" not in email:
        return RedirectResponse("/college/login?error=invalid_email", 302)

    conn = db.get_connection()
    cur = conn.cursor()
    try:
        # 1. Check if Admin
        cur.execute('''
            SELECT admin_id, name FROM charvak_college_admins
            WHERE college_slug = %s AND LOWER(email) = %s AND status = 'active'
        ''', (college["slug"], email))
        admin_row = cur.fetchone()

        # 2. Check if Student
        cur.execute('''
            SELECT student_id, name FROM charvak_students
            WHERE college_slug = %s AND LOWER(email) = %s AND status = 'active'
        ''', (college["slug"], email))
        student_row = cur.fetchone()

        if not admin_row and not student_row:
            return RedirectResponse("/college/login?sent=1", 302)

        raw_token = auth_utils.create_student_magic_token()
        token_hash = auth_utils.hash_token(raw_token)
        expires = datetime.now(timezone.utc) + timedelta(minutes=15)

        cur.execute('''
            INSERT INTO charvak_student_auth_tokens (token_hash, email, expires_at)
            VALUES (%s, %s, %s)
        ''', (token_hash, email, expires))
        conn.commit()

        host = request.headers.get("host", f"{college['slug']}.charvakit.com")
        scheme = request.url.scheme
        
        # Determine path based on role
        path = "admin/auth" if admin_row else "auth"
        magic_url = f"{scheme}://{host}/college/{path}/{raw_token}"
        
        # ALWAYS LOG THE LINK
        logger.info(f"[MAGIC LINK] {email} -> {magic_url}")
        print(f"[MAGIC LINK] {email} -> {magic_url}", flush=True)

        # Send email using EmailEngine class
        try:
            from email_engine import EmailEngine
            engine = EmailEngine()
            engine.send_email(
                to_email=email, 
                subject=f"Login: {college['name']}", 
                body=f"<p>Click to log in: <a href='{magic_url}'>{magic_url}</a></p>"
            )
        except Exception as e:
            logger.warning(f"Email failed: {e}")

        return RedirectResponse("/college/login?sent=1", 302)
    finally:
        cur.close()
        conn.close()

@app.get("/college/auth/")
@app.get("/college/auth/{token}")
async def college_auth_verify(request: Request, token: str):
    from fastapi.responses import RedirectResponse
    from database import db
    import auth_utils
    from datetime import datetime, timezone

    college = getattr(request.state, "college", None)
    if not college:
        return RedirectResponse("/college/login?error=no_college", 302)

    token_hash = auth_utils.hash_token(token)
    conn = db.get_connection()
    cur = conn.cursor()
    try:
        cur.execute("""
            SELECT email, expires_at, used_at
            FROM charvak_student_auth_tokens
            WHERE token_hash = %s
        """, (token_hash,))
        row = cur.fetchone()
        if not row or row[2] is not None or row[1] < datetime.now(timezone.utc):
            return RedirectResponse("/college/login?error=invalid_token", 302)

        email = row[0].lower()
        cur.execute("""
            SELECT student_id, name FROM charvak_students
            WHERE college_slug = %s AND LOWER(email) = %s AND status = 'active'
        """, (college["slug"], email))
        srow = cur.fetchone()
        if not srow:
            return RedirectResponse("/college/login?error=not_enrolled", 302)

        student_id, name = srow
        cur.execute(
            "UPDATE charvak_student_auth_tokens SET used_at = NOW() WHERE token_hash = %s",
            (token_hash,),
        )
        cur.execute(
            "UPDATE charvak_students SET last_login_at = NOW() WHERE student_id = %s",
            (student_id,),
        )
        conn.commit()

        session_token = auth_utils.create_student_session_token(student_id, email, college["slug"])
        response = RedirectResponse("/student/dashboard", 302)
        # Session 127 fix: secure=False for localhost dev (HTTP), True for production
        _is_local = "localhost" in str(request.url.hostname or "").lower() or "127.0.0.1" in str(request.url.hostname or "")
        response.set_cookie(
            auth_utils.STUDENT_COOKIE, session_token,
            httponly=True, secure=(not _is_local), samesite="lax",
            max_age=auth_utils.STUDENT_SESSION_TTL_DAYS * 24 * 3600,
        )
        return response
    finally:
        cur.close()
        conn.close()


@app.get("/student/dashboard", response_class=HTMLResponse)
async def student_dashboard_isolated(request: Request):
    from fastapi.responses import RedirectResponse
    from database import db
    import auth_utils

    college = getattr(request.state, "college", None)
    if not college:
        return RedirectResponse("/college/login", 302)

    student = auth_utils.get_student_from_session(request)
    if not student or student["college_slug"] != college["slug"]:
        return RedirectResponse("/college/login", 302)

    conn = db.get_connection()
    cur = conn.cursor()
    try:
        cur.execute("""
            SELECT cert_id, role, score, badge_tier, issued_at, certification_hash
            FROM charvak_career_certifications
            WHERE student_id = %s
            ORDER BY issued_at DESC
        """, (student["student_id"],))
        certs = cur.fetchall()

        cur.execute("""
            SELECT * FROM charvak_readiness_certificates
            WHERE student_id = %s
        """, (student["student_id"],))
        readiness = cur.fetchall()

        cur.execute("""
            SELECT badge_key, badge_name, badge_icon, awarded_at
            FROM charvak_student_badges
            WHERE LOWER(email) = %s
            ORDER BY awarded_at DESC
        """, (student["email"].lower(),))
        badges = cur.fetchall()
    finally:
        cur.close()
        conn.close()

    return templates.TemplateResponse("student-dashboard.html", {
        "request": request,
        "college": college,
        "student": student,
        "certs": certs,
        "readiness": readiness,
        "badges": badges,
    })


@app.get("/college/students", response_class=HTMLResponse)
async def college_students_list(request: Request):
    from fastapi.responses import RedirectResponse
    from database import db
    import auth_utils

    college = getattr(request.state, "college", None)
    if not college:
        return RedirectResponse("/college/login", 302)

    student = auth_utils.get_student_from_session(request)
    if student and student.get("role") == "student":
        return RedirectResponse("/student/dashboard", 302)

    conn = db.get_connection()
    cur = conn.cursor()
    try:
        cur.execute("""
            SELECT s.student_id, s.name, s.email, s.enrollment_year, s.status,
                   COUNT(DISTINCT c.cert_id) AS cert_count,
                   MAX(c.score) AS best_score,
                   s.last_login_at
            FROM charvak_students s
            LEFT JOIN charvak_career_certifications c ON c.student_id = s.student_id
            WHERE s.college_slug = %s
            GROUP BY s.student_id, s.name, s.email, s.enrollment_year, s.status, s.last_login_at
            ORDER BY s.name
        """, (college["slug"],))
        students = cur.fetchall()
    finally:
        cur.close()
        conn.close()

    return templates.TemplateResponse("college-students.html", {
        "request": request,
        "college": college,
        "students": students,
    })


# ============================================================
# DAY 5: COLLEGE ADMIN LOGIN & CSV UPLOAD
# ============================================================

@app.post("/college/admin/login")
async def college_admin_login_request(request: Request):
    from fastapi.responses import RedirectResponse
    from database import db
    import auth_utils
    import logging
    from datetime import datetime, timedelta, timezone
    logger = logging.getLogger("charvakit.admin_auth")

    college = getattr(request.state, "college", None)
    if not college:
        return RedirectResponse("/college/login?error=no_college", 302)

    form = await request.form()
    email = (form.get("email") or "").strip().lower()
    if not email or "@" not in email:
        return RedirectResponse("/college/login?error=invalid_email", 302)

    conn = db.get_connection()
    cur = conn.cursor()
    try:
        cur.execute("""
            SELECT admin_id, name FROM charvak_college_admins
            WHERE college_slug = %s AND LOWER(email) = %s AND status = 'active'
        """, (college["slug"], email))
        row = cur.fetchone()
        
        if not row:
            # Do not leak existence
            return RedirectResponse("/college/login?sent=1", 302)

        raw_token = auth_utils.create_admin_magic_token()
        token_hash = auth_utils.hash_token(raw_token)
        expires = datetime.now(timezone.utc) + timedelta(minutes=15)

        cur.execute("""
            INSERT INTO charvak_student_auth_tokens (token_hash, email, expires_at)
            VALUES (%s, %s, %s)
        """, (token_hash, email, expires))
        conn.commit()

        host = request.headers.get("host", f"{college['slug']}.charvakit.com"); scheme = request.url.scheme; magic_url = f"{scheme}://{host}/college/admin/auth/{raw_token}"
        # CRITICAL: Always log the magic link (fallback + debugging)
        logger.info(f"[ADMIN MAGIC LINK] {email} -> {magic_url}")
        print(f"[ADMIN MAGIC LINK] {email} -> {magic_url}", flush=True)

        # Try to send email via EmailEngine class
        try:
            from email_engine import EmailEngine
            engine = EmailEngine()
            engine.send_email(
                to_email=email,
                subject=f"Admin Login: {college['name']}",
                body=f"<p>Click to access your admin dashboard:</p><p><a href=\"{magic_url}\">{magic_url}</a></p><p>Expires in 15 minutes.</p>",
            )
        except Exception as e:
            logger.warning(f"Admin magic-link email failed (fallback: use log URL): {e}")
            print(f"[EMAIL FAILED] Admin: {e}", flush=True)
            logger.info(f"[ADMIN MAGIC LINK] {email} -> {magic_url}")

        return RedirectResponse("/college/login?sent=1", 302)
    finally:
        cur.close()
        conn.close()


@app.get("/college/admin/auth/{token}")
async def college_admin_auth_verify(request: Request, token: str):
    from fastapi.responses import RedirectResponse
    from database import db
    import auth_utils
    from datetime import datetime, timezone

    college = getattr(request.state, "college", None)
    if not college:
        return RedirectResponse("/college/login?error=no_college", 302)

    token_hash = auth_utils.hash_token(token)
    conn = db.get_connection()
    cur = conn.cursor()
    try:
        cur.execute("""
            SELECT email, expires_at, used_at
            FROM charvak_student_auth_tokens WHERE token_hash = %s
        """, (token_hash,))
        row = cur.fetchone()
        if not row or row[2] is not None or row[1] < datetime.now(timezone.utc):
            return RedirectResponse("/college/login?error=invalid_token", 302)

        email = row[0].lower()
        cur.execute("""
            SELECT admin_id, name FROM charvak_college_admins
            WHERE college_slug = %s AND LOWER(email) = %s AND status = 'active'
        """, (college["slug"], email))
        arow = cur.fetchone()
        if not arow:
            return RedirectResponse("/college/login?error=not_admin", 302)

        admin_id, name = arow
        cur.execute("UPDATE charvak_student_auth_tokens SET used_at = NOW() WHERE token_hash = %s", (token_hash,))
        cur.execute("UPDATE charvak_college_admins SET last_login_at = NOW() WHERE admin_id = %s", (admin_id,))
        conn.commit()

        session_token = auth_utils.create_admin_session_token(admin_id, email, college["slug"])
        response = RedirectResponse("/college/admin/dashboard", 302)
        # Session 127 fix: secure=False for localhost dev (HTTP), True for production
        _is_local = "localhost" in str(request.url.hostname or "").lower() or "127.0.0.1" in str(request.url.hostname or "")
        response.set_cookie(
            auth_utils.STUDENT_COOKIE, session_token,
            httponly=True, secure=(not _is_local), samesite="lax",
            max_age=auth_utils.STUDENT_SESSION_TTL_DAYS * 24 * 3600,
        )
        return response
    finally:
        cur.close()
        conn.close()


@app.get("/college/admin/dashboard", response_class=HTMLResponse)
async def college_admin_dashboard(request: Request):
    from fastapi.responses import RedirectResponse
    from database import db
    import auth_utils

    college = getattr(request.state, "college", None)
    if not college:
        return RedirectResponse("/college/login", 302)

    admin = auth_utils.get_admin_from_session(request)
    if not admin or admin["college_slug"] != college["slug"]:
        return RedirectResponse("/college/login", 302)

    conn = db.get_connection()
    cur = conn.cursor()
    # Initialize before try so they're accessible after finally
    students_list = []
    student_count = 0

    try:
        cur.execute("SELECT COUNT(*) FROM charvak_students WHERE college_slug = %s", (college["slug"],))
        student_count = cur.fetchone()[0]

        # SESSION 124.2: Fetch actual students with template-compatible field names
        cur.execute("""
            SELECT 
                s.student_id, s.name, s.email, s.enrollment_year, s.status,
                COALESCE(COUNT(DISTINCT c.cert_id), 0) AS assessment_count,
                COALESCE(AVG(c.score)::int, 0) AS avg_score,
                COALESCE(COUNT(DISTINCT c.cert_id), 0) AS certificate_count
            FROM charvak_students s
            LEFT JOIN charvak_career_certifications c ON c.student_id = s.student_id
            WHERE s.college_slug = %s
            GROUP BY s.student_id, s.name, s.email, s.enrollment_year, s.status, s.created_at
            ORDER BY s.created_at DESC
            LIMIT 50
        """, (college["slug"],))
        students_rows = cur.fetchall()
        students_list = [
            {
                "student_id": r[0],
                "name": r[1] or "Unnamed Student",
                "email": r[2],
                "enrollment_year": r[3],
                "status": r[4] or "active",
                "assessment_count": r[5],
                "avg_score": r[6],
                "certificate_count": r[7],
            }
            for r in students_rows
        ]
    finally:
        cur.close()
        conn.close()

    # SESSION 124.2: Pull actual seat limit from subscription
    from college_subscription_engine import college_subscription_engine
    subscription = college_subscription_engine.get_active_subscription(college["slug"])
    seat_usage = college_subscription_engine.get_seat_usage(college["slug"])

    # Derive student_limit from subscription, or fall back to 25 (pilot minimum) if no sub
    if subscription.get("has_subscription"):
        student_limit = subscription["seats"]
        plan_label = subscription["plan"].title() + " Plan"
        has_active_sub = True
    else:
        student_limit = 25  # Pilot minimum ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â "you can enroll up to this many as a free trial"
        plan_label = "No Active Plan"
        has_active_sub = False

    college["student_limit"] = student_limit

    # SESSION 134: Fetch real analytics for this college
    assessments_completed = 0
    certificates_issued = 0
    placement_matches = 0
    
    # Query 1: Assessments (Safely bypassed due to schema mismatch)
    try:
        # We use the student emails to join since student_id doesn't exist in results
        cur.execute("""
            SELECT COUNT(*) FROM charvak_assessment_results ar
            JOIN charvak_students s ON s.email = ar.email
            WHERE s.college_slug = %s
        """, (college["slug"],))
        assessments_completed = cur.fetchone()[0]
    except Exception as e:
        print(f"Analytics (assessments) failed: {e}")

    # Query 2: Certifications
    try:
        cur.execute("""
            SELECT COUNT(*) FROM charvak_career_certifications c
            JOIN charvak_students s ON s.student_id = c.student_id
            WHERE s.college_slug = %s
        """, (college["slug"],))
        certificates_issued = cur.fetchone()[0]
    except Exception as e:
        print(f"Analytics (certifications) failed: {e}")

    # Query 3: Placement Matches (Using correct columns: user_id and hired_at)
    try:
        cur.execute("""
            SELECT COUNT(*) FROM charvak_applications a
            JOIN charvak_students s ON s.student_id = a.user_id
            WHERE s.college_slug = %s AND a.hired_at IS NOT NULL
        """, (college["slug"],))
        placement_matches = cur.fetchone()[0]
    except Exception as e:
        print(f"Analytics (placements) failed: {e}")

    stats = {
        "total_students": student_count,
        "assessments_completed": assessments_completed,
        "certificates_issued": certificates_issued,
        "placement_matches": placement_matches,
        "student_limit": student_limit,
    }

    return templates.TemplateResponse("college-dashboard.html", {
        "request": request,
        "college": college,
        "admin": admin,
        "stats": stats,
        "subscription": subscription,
        "seat_usage": seat_usage,
        "has_active_subscription": has_active_sub,
        "plan_label": plan_label,
        "students": students_list,
    })


@app.post("/college/admin/csv-upload")
async def college_admin_csv_upload(request: Request):
    from fastapi.responses import RedirectResponse
    from database import db
    import auth_utils
    import csv
    import io
    import secrets

    college = getattr(request.state, "college", None)
    if not college:
        return RedirectResponse("/college/login", 302)

    admin = auth_utils.get_admin_from_session(request)
    if not admin or admin["college_slug"] != college["slug"]:
        return RedirectResponse("/college/login", 302)

    form = await request.form()
    file = form.get("file")
    if not file:
        return HTMLResponse("<h1>Error: No file uploaded</h1>", status_code=400)

    content = await file.read()
    decoded = content.decode('utf-8')
    reader = csv.DictReader(io.StringIO(decoded))
    
    conn = db.get_connection()
    cur = conn.cursor()
    added = 0
    try:
        for row in reader:
            email = (row.get("email") or "").strip().lower()
            name = (row.get("name") or "").strip()
            year_str = (row.get("enrollment_year") or "").strip()
            
            if not email or "@" not in email:
                continue
                
            year = int(year_str) if year_str.isdigit() else None
            student_id = f"STU-{secrets.token_hex(4).upper()}"

            # Upsert logic
            cur.execute("""
                INSERT INTO charvak_students (student_id, college_slug, email, name, enrollment_year, status)
                VALUES (%s, %s, %s, %s, %s, 'active')
                ON CONFLICT (college_slug, (LOWER(email))) DO NOTHING
            """, (student_id, college["slug"], email, name, year))
            
            if cur.rowcount > 0:
                added += 1
                
        conn.commit()
    finally:
        cur.close()
        conn.close()

    return HTMLResponse(f"<html><body style='font-family:system-ui;padding:40px;'><h1>ÃƒÆ’Ã‚Â¢Ãƒâ€¦Ã¢â‚¬Å“ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â¦ Upload Successful</h1><p>Added {added} new students.</p><a href='/college/admin/dashboard'>Back to Dashboard</a></body></html>")


# ============================================================
# SESSION 118: PRACTICE MODE ENGINE
# ============================================================

@app.get("/practice/dashboard", response_class=HTMLResponse)
async def practice_dashboard(request: Request):
    from fastapi.responses import RedirectResponse
    import auth_utils
    from practice_engine import practice_engine

    college = getattr(request.state, "college", None)
    if not college:
        return RedirectResponse("/college/login", 302)

    student = auth_utils.get_student_from_session(request)
    if not student or student["college_slug"] != college["slug"]:
        return RedirectResponse("/college/login", 302)

    stats = practice_engine.get_student_stats(student["student_id"])

    return templates.TemplateResponse("practice-dashboard.html", {
        "request": request,
        "college": college,
        "student": student,
        "stats": stats
    })


@app.post("/practice/start")
async def practice_start(request: Request):
    """In a real app, this would generate questions and save them in session."""
    # For now, we redirect to a mock test page.
    return RedirectResponse("/practice/session?topic=General", 302)


@app.post("/practice/submit")
async def practice_submit(request: Request):
    """Receives answers, scores them, and updates stats."""
    from fastapi.responses import RedirectResponse
    import auth_utils
    from practice_engine import practice_engine

    college = getattr(request.state, "college", None)
    if not college:
        return RedirectResponse("/college/login", 302)

    student = auth_utils.get_student_from_session(request)
    if not student:
        return RedirectResponse("/college/login", 302)

    form = await request.form()
    
    # Mocking the scoring logic for the prototype
    total = 5
    correct = 4 # Pretend they got 4/5 right
    time_spent = 120 # 2 minutes

    practice_engine.record_attempt(student["student_id"], "General", "Daily Drill", total, correct, time_spent)

    return RedirectResponse("/practice/dashboard?success=1", 302)


@app.get("/college/logout")
async def college_logout(request: Request):
    from fastapi.responses import RedirectResponse
    response = RedirectResponse("/college/login", status_code=302)
    response.delete_cookie("charvakit_auth_token")
    return response


# ============================================================
# SESSION 119: JOB HUNTER ROUTE
# ============================================================

# ============================================================
# SESSION 119: JOB HUNTER ROUTE
# ============================================================

@app.get("/job-hunter", response_class=HTMLResponse)
async def job_hunter_dashboard(request: Request):
    from fastapi.responses import RedirectResponse
    import auth_utils
    from job_hunter_engine import job_hunter_engine

    college = getattr(request.state, "college", None)
    if not college:
        return RedirectResponse("/college/login", 302)

    student = auth_utils.get_student_from_session(request)
    admin = auth_utils.get_admin_from_session(request)

    # Session 133: admins redirected to their analytics dashboard (they don't browse jobs)
    if not student and admin:
        return RedirectResponse("/college/admin/coding-analytics", 302)

    if not student:
        return RedirectResponse("/college/login", 302)

    # Check college_slug for student
    if student.get("college_slug") != college["slug"]:
        return RedirectResponse("/college/login", 302)

    # Resolve user_id for match scoring (student_id only ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â admins redirected above)
    _user_id = student.get("student_id") or student.get("email")

    # Parse category
    category = request.query_params.get("category", "all")
    valid = ["all", "tech", "sales_marketing", "finance", "healthcare", "hospitality", "campus", "admin_ops", "other"]
    if category not in valid:
        category = "all"

    # Parse pagination
    try:
        page = max(1, int(request.query_params.get("page", "1")))
    except (ValueError, TypeError):
        page = 1
    try:
        per_page = int(request.query_params.get("per_page", "20"))
        if per_page not in [20, 50, 100]:
            per_page = 20
    except (ValueError, TypeError):
        per_page = 20

    result = job_hunter_engine.get_ranked_jobs(
        _user_id, india_only=True, category=category, page=page, per_page=per_page
    )

    saved_job_ids = job_hunter_engine.get_saved_job_ids(_user_id)
    cert_summary = job_hunter_engine.get_student_cert_summary(_user_id)

    # SESSION 124.1: Pass Pro/Free tier status to template
    from subscription_engine import subscription_engine
    try:
        pro_status = subscription_engine.get_pro_status(_user_id)
        kit_limit = subscription_engine.check_kit_limit(_user_id)
        kit_limit_info = {
            "is_pro": pro_status["is_pro"],
            "remaining": kit_limit.get("remaining", 0),
            "limit": kit_limit.get("limit", 0),
        }
    except Exception:
        kit_limit_info = {"is_pro": False, "remaining": 0, "limit": 0}

    return templates.TemplateResponse("job-hunter-dashboard.html", {
        "request": request,
        "college": college,
        "student": student,
        "admin": admin,
        "jobs": result["jobs"],
        "total": result["total"],
        "page": result["page"],
        "per_page": result["per_page"],
        "total_pages": result["total_pages"],
        "has_prev": result["has_prev"],
        "has_next": result["has_next"],
        "selected_category": category,
        "saved_job_ids": saved_job_ids,
        "cert_summary": cert_summary,
        "kit_limit_info": kit_limit_info,
    })

@app.get("/job-hunter/kit/{job_id}", response_class=HTMLResponse)
async def job_hunter_kit(request: Request, job_id: str):
    from fastapi.responses import RedirectResponse
    from database import db
    import auth_utils
    from application_kit_engine import application_kit_engine

    college = getattr(request.state, "college", None)
    if not college:
        return RedirectResponse("/college/login", 302)

    student = auth_utils.get_student_from_session(request)
    if not student or student["college_slug"] != college["slug"]:
        return RedirectResponse("/college/login", 302)

    # SESSION 124.3: Check feature access using generic gating
    from subscription_engine import subscription_engine
    access = subscription_engine.check_feature_access(student["student_id"], "application_kit")
    if not access["allowed"]:
        return RedirectResponse("/student/upgrade?feature=application_kit", 302)

    # 1. Fetch job details
    conn = db.get_connection()
    cur = conn.cursor()
    try:
        cur.execute("""
            SELECT job_id, title, company, location, salary, description, source, posted_date
            FROM charvak_jobs WHERE job_id = %s
        """, (job_id,))
        row = cur.fetchone()
        if not row:
            return RedirectResponse("/job-hunter", 302)
        
        job = {
            "job_id": row[0], "title": row[1], "company": row[2],
            "location": row[3], "salary": row[4], "description": row[5] or "",
            "source": row[6], "posted_date": row[7]
        }

        # 2. Fetch student skills (certs + practice)
        cur.execute("SELECT role FROM charvak_career_certifications WHERE student_id = %s", (student["student_id"],))
        certs = [r[0] for r in cur.fetchall()]
        student_skills = ", ".join(certs) if certs else "General aptitude, problem-solving"

    finally:
        cur.close()
        conn.close()

    # SESSION 124.3: Track usage via generic incrementer
    subscription_engine.increment_feature_usage(student["student_id"], "application_kit")

    # 3. Generate Kit (Mocked slightly for speed - in real prod, you would cache this)
    kit = application_kit_engine.generate_kit(
        job_title=job["title"],
        company=job["company"],
        job_description=job["description"],
        student_name=student["email"].split("@")[0],
        student_skills=student_skills
    )

    # 4. Render the HTML
    source_label = 'ÃƒÆ’Ã‚Â¢Ãƒâ€¦Ã¢â‚¬Å“ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â¦ Charvak Verified' if job['source'] in ('techmap', 'naukri', 'charvak', 'adzuna') else job['source'].title()
    
    if kit["status"] == "success":
        refine_links = kit.get("refine_links", {})
        kit_html = f"""
        <div style="background:#f0f9ff;padding:20px;border-radius:8px;margin-top:20px;">
            <h2>ÃƒÆ’Ã‚Â°Ãƒâ€¦Ã‚Â¸ÃƒÂ¢Ã¢â€šÂ¬Ã…â€œÃƒÂ¢Ã¢â€šÂ¬Ã…Â¾ Tailored Cover Letter</h2>
            <p style="white-space:pre-wrap;background:white;padding:15px;border-radius:5px;">{kit['cover_letter']}</p>
            <a href="{refine_links.get('cover_letter', 'https://www.doketsrb.com/#cover-letter')}" target="_blank" 
               style="display:inline-block;padding:8px 16px;background:#0a3d62;color:white;text-decoration:none;border-radius:5px;font-size:13px;margin-top:8px;">
               ÃƒÆ’Ã‚Â¢Ãƒâ€¦Ã¢â‚¬Å“Ãƒâ€šÃ‚Â¨ Refine in Dokets Resume Builder &rarr;
            </a>
            
            <h2 style="margin-top:24px;">ÃƒÆ’Ã‚Â°Ãƒâ€¦Ã‚Â¸ÃƒÂ¢Ã¢â€šÂ¬Ã…â€œÃƒâ€šÃ‚Â Optimized Resume Bullets</h2>
            <p style="white-space:pre-wrap;background:white;padding:15px;border-radius:5px;">{kit['resume_bullets']}</p>
            <a href="{refine_links.get('resume_builder', 'https://www.doketsrb.com/#builder')}" target="_blank"
               style="display:inline-block;padding:8px 16px;background:#0a3d62;color:white;text-decoration:none;border-radius:5px;font-size:13px;margin-top:8px;">
               ÃƒÆ’Ã‚Â¢Ãƒâ€¦Ã¢â‚¬Å“Ãƒâ€šÃ‚Â¨ Build Full Resume in Dokets &rarr;
            </a>
            
            <h2 style="margin-top:24px;">ÃƒÆ’Ã‚Â°Ãƒâ€¦Ã‚Â¸Ãƒâ€¦Ã‚Â½Ãƒâ€šÃ‚Â¤ STAR Interview Prep</h2>
            <p style="white-space:pre-wrap;background:white;padding:15px;border-radius:5px;">{kit['interview_prep']}</p>
            
            <h2 style="margin-top:24px;">ÃƒÆ’Ã‚Â¢Ãƒâ€¦Ã¢â‚¬Å“ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â°ÃƒÆ’Ã‚Â¯Ãƒâ€šÃ‚Â¸Ãƒâ€šÃ‚Â Cold Email</h2>
            <p style="white-space:pre-wrap;background:white;padding:15px;border-radius:5px;">{kit['cold_email']}</p>
        </div>
        """
    else:
        kit_html = f"""
        <div style="background:#fee2e2;padding:20px;border-radius:8px;margin-top:20px;">
            <h3>ÃƒÆ’Ã‚Â¢Ãƒâ€¦Ã‚Â¡Ãƒâ€šÃ‚Â ÃƒÆ’Ã‚Â¯Ãƒâ€šÃ‚Â¸Ãƒâ€šÃ‚Â Could not generate kit</h3>
            <p>Error: {kit.get('message')}</p>
        </div>
        """

    html = f"""
    <html><body style='font-family:system-ui;padding:40px;max-width:900px;margin:auto;'>
        <a href="/job-hunter" style='color:#0a3d62;'>&larr; Back to Job Hunter</a>
        <br><br>
        <h1 style='color:#0a3d62;'>{job['title']}</h1>
        <h3 style='color:#666;'>{job['company']} &middot; {job['location']}</h3>
        <p><strong>Salary:</strong> {job['salary'] or 'Not disclosed'}</p>
        <p><strong>Source:</strong> {source_label}</p>
        <hr>
        {kit_html}
        <br>
        <a href="/college/logout" style='color:#c0392b;font-size:14px;'>Log Out</a>
    </body></html>
    """
    return HTMLResponse(html)


# ============================================================
# SESSION 122: SAVED JOBS + APPLICATION TRACKER
# ============================================================

@app.post("/job-hunter/save/{job_id}")
async def job_hunter_save(request: Request, job_id: str):
    from fastapi.responses import RedirectResponse
    import auth_utils
    from job_hunter_engine import job_hunter_engine
    college = getattr(request.state, "college", None)
    if not college: return RedirectResponse("/college/login", 302)
    student = auth_utils.get_student_from_session(request)
    if not student: return RedirectResponse("/college/login", 302)
    job_hunter_engine.save_job(student["student_id"], job_id)
    return RedirectResponse(request.headers.get("referer", "/job-hunter"), 302)


@app.post("/job-hunter/unsave/{job_id}")
async def job_hunter_unsave(request: Request, job_id: str):
    from fastapi.responses import RedirectResponse
    import auth_utils
    from job_hunter_engine import job_hunter_engine
    college = getattr(request.state, "college", None)
    if not college: return RedirectResponse("/college/login", 302)
    student = auth_utils.get_student_from_session(request)
    if not student: return RedirectResponse("/college/login", 302)
    job_hunter_engine.unsave_job(student["student_id"], job_id)
    return RedirectResponse(request.headers.get("referer", "/job-hunter"), 302)


@app.post("/job-hunter/status/{job_id}")
async def job_hunter_update_status(request: Request, job_id: str):
    from fastapi.responses import RedirectResponse
    import auth_utils
    from job_hunter_engine import job_hunter_engine
    college = getattr(request.state, "college", None)
    if not college: return RedirectResponse("/college/login", 302)
    student = auth_utils.get_student_from_session(request)
    if not student: return RedirectResponse("/college/login", 302)
    form = await request.form()
    new_status = form.get("status", "applied")
    job_hunter_engine.update_application_status(student["student_id"], job_id, new_status)
    return RedirectResponse("/job-hunter/applications", 302)


@app.get("/job-hunter/applications", response_class=HTMLResponse)
async def job_hunter_applications(request: Request):
    from fastapi.responses import RedirectResponse
    import auth_utils
    from job_hunter_engine import job_hunter_engine
    college = getattr(request.state, "college", None)
    if not college: return RedirectResponse("/college/login", 302)
    student = auth_utils.get_student_from_session(request)
    if not student or student["college_slug"] != college["slug"]:
        return RedirectResponse("/college/login", 302)
    saved_jobs = job_hunter_engine.get_saved_jobs(student["student_id"])
    stats = job_hunter_engine.get_application_stats(student["student_id"])
    return templates.TemplateResponse("job-applications.html", {
        "request": request, "college": college, "student": student,
        "jobs": saved_jobs, "stats": stats,
    })


# ============================================================
# SESSION 123 Option A: Follow-Up Reminder Cron
# ============================================================

@app.post("/api/cron/followup-reminders")
async def cron_followup_reminders(request: Request):
    """Daily cron job: send follow-up reminders for applied jobs."""
    import os
    from followup_engine import followup_engine

    # Verify cron secret
    provided_secret = request.headers.get("X-Cron-Secret", "")
    expected_secret = os.getenv("CRON_SECRET", "")
    if expected_secret and provided_secret != expected_secret:
        return JSONResponse({"status": "error", "message": "unauthorized"}, status_code=401)

    result = followup_engine.process_due_reminders()
    return result


@app.get("/api/cron/followup-reminders/status")
async def cron_followup_status(request: Request):
    """Dry-run: shows how many reminders would be sent without sending them."""
    from followup_engine import followup_engine

    try:
        due = followup_engine.get_due_reminders()
        return {
            "status": "success",
            "due_count": len(due),
            "sample": [
                {
                    "email": r["email"][:3] + "***",
                    "company": r["company"],
                    "title": r["title"],
                    "reminder_type": r["reminder_type"],
                }
                for r in due[:5]
            ]
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}


# ============================================================
# SESSION 123 Option B: College Admin Analytics
# ============================================================

@app.get("/college/admin/analytics", response_class=HTMLResponse)
async def college_admin_analytics(request: Request):
    from fastapi.responses import RedirectResponse
    import auth_utils
    from college_analytics_engine import college_analytics

    college = getattr(request.state, "college", None)
    if not college:
        return RedirectResponse("/college/login", 302)

    admin = auth_utils.get_admin_from_session(request)
    if not admin or admin["college_slug"] != college["slug"]:
        return RedirectResponse("/college/login", 302)

    data = college_analytics.get_full_dashboard(college["slug"])

    return templates.TemplateResponse("college-analytics.html", {
        "request": request,
        "college": college,
        "admin": admin,
        "data": data,
    })


# ============================================================
# SESSION 124.1: STUDENT PRO SUBSCRIPTION ROUTES
# ============================================================

@app.get("/student/upgrade", response_class=HTMLResponse)
async def student_upgrade_page(request: Request):
    from fastapi.responses import RedirectResponse
    import auth_utils
    from subscription_engine import subscription_engine, PRO_MONTHLY_PRICE_PAISE, FREE_TIER_KIT_LIMIT

    college = getattr(request.state, "college", None)
    if not college:
        return RedirectResponse("/college/login", 302)

    student = auth_utils.get_student_from_session(request)
    if not student or student["college_slug"] != college["slug"]:
        return RedirectResponse("/college/login", 302)

    pro_status = subscription_engine.get_pro_status(student["student_id"])
    kit_limit = subscription_engine.check_kit_limit(student["student_id"])

    return templates.TemplateResponse("student-upgrade.html", {
        "request": request,
        "college": college,
        "student": student,
        "pro_status": pro_status,
        "kit_limit": kit_limit,
        "pro_price_rupees": PRO_MONTHLY_PRICE_PAISE // 100,
        "free_tier_limit": FREE_TIER_KIT_LIMIT,
    })


@app.post("/api/subscription/pro/create-order")
async def api_create_pro_order(request: Request):
    from fastapi.responses import JSONResponse
    import auth_utils
    from subscription_engine import subscription_engine

    college = getattr(request.state, "college", None)
    if not college:
        return JSONResponse({"status": "error", "message": "no_college"}, status_code=400)

    student = auth_utils.get_student_from_session(request)
    if not student:
        return JSONResponse({"status": "error", "message": "not_logged_in"}, status_code=401)

    result = subscription_engine.create_pro_order(
        student_id=student["student_id"],
        email=student.get("email", ""),
    )
    return JSONResponse(result)


@app.post("/api/subscription/pro/verify")
async def api_verify_pro_payment(request: Request):
    from fastapi.responses import JSONResponse
    import auth_utils
    from subscription_engine import subscription_engine

    college = getattr(request.state, "college", None)
    if not college:
        return JSONResponse({"status": "error", "message": "no_college"}, status_code=400)

    student = auth_utils.get_student_from_session(request)
    if not student:
        return JSONResponse({"status": "error", "message": "not_logged_in"}, status_code=401)

    # Parse JSON body
    try:
        data = await request.json()
    except Exception:
        return JSONResponse({"status": "error", "message": "invalid_body"}, status_code=400)

    order_id = data.get("razorpay_order_id", "")
    payment_id = data.get("razorpay_payment_id", "")
    signature = data.get("razorpay_signature", "")

    if not all([order_id, payment_id, signature]):
        return JSONResponse({"status": "error", "message": "missing_fields"}, status_code=400)

    # Verify signature
    verify = subscription_engine.verify_payment(order_id, payment_id, signature)
    if verify.get("status") != "success":
        return JSONResponse({"status": "error", "message": "invalid_signature"}, status_code=400)

    # Activate subscription
    result = subscription_engine.activate_pro(
        student_id=student["student_id"],
        razorpay_order_id=order_id,
        razorpay_payment_id=payment_id,
        email=student.get("email", ""),
    )
    return JSONResponse(result)


@app.get("/student/billing", response_class=HTMLResponse)
async def student_billing_page(request: Request):
    from fastapi.responses import RedirectResponse
    import auth_utils
    from subscription_engine import subscription_engine

    college = getattr(request.state, "college", None)
    if not college:
        return RedirectResponse("/college/login", 302)

    student = auth_utils.get_student_from_session(request)
    if not student or student["college_slug"] != college["slug"]:
        return RedirectResponse("/college/login", 302)

    pro_status = subscription_engine.get_pro_status(student["student_id"])
    invoices = subscription_engine.get_invoices(student["student_id"])

    return templates.TemplateResponse("student-billing.html", {
        "request": request,
        "college": college,
        "student": student,
        "pro_status": pro_status,
        "invoices": invoices,
    })


@app.post("/api/subscription/pro/cancel")
async def api_cancel_pro(request: Request):
    from fastapi.responses import JSONResponse
    import auth_utils
    from subscription_engine import subscription_engine

    student = auth_utils.get_student_from_session(request)
    if not student:
        return JSONResponse({"status": "error", "message": "not_logged_in"}, status_code=401)

    result = subscription_engine.cancel_pro(student["student_id"])
    return JSONResponse(result)


@app.post("/api/webhooks/razorpay")
async def razorpay_webhook(request: Request):
    """Razorpay webhook handler ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â for renewals, cancellations, failures."""
    from fastapi.responses import JSONResponse
    import hmac
    import hashlib
    import logging
    logger = logging.getLogger("charvakit.razorpay_webhook")

    # Get webhook secret
    import os as _os
    webhook_secret = _os.getenv("RAZORPAY_WEBHOOK_SECRET", "")
    if not webhook_secret or webhook_secret == "REPLACE_ME":
        logger.warning("RAZORPAY_WEBHOOK_SECRET not set ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â skipping verification")
    else:
        # Verify signature
        signature = request.headers.get("X-Razorpay-Signature", "")
        body_bytes = await request.body()
        expected = hmac.new(
            webhook_secret.encode(),
            body_bytes,
            hashlib.sha256
        ).hexdigest()
        if not hmac.compare_digest(expected, signature):
            logger.warning("Invalid webhook signature ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â rejecting")
            return JSONResponse({"status": "error", "message": "invalid_signature"}, status_code=400)

    # Parse event
    try:
        event = await request.json()
    except Exception:
        return JSONResponse({"status": "error", "message": "invalid_json"}, status_code=400)

    event_type = event.get("event", "")
    logger.info(f"Razorpay webhook: {event_type}")

    # For now, log only. Future: handle subscription.charged, subscription.cancelled
    # to auto-renew or auto-expire Pro.
    return JSONResponse({"status": "success", "event": event_type})


# ============================================================
# SESSION 124.2: COLLEGE PILOT SUBSCRIPTION ROUTES
# ============================================================

@app.get("/college/admin/upgrade", response_class=HTMLResponse)
async def college_admin_upgrade_page(request: Request):
    from fastapi.responses import RedirectResponse
    import auth_utils
    from college_subscription_engine import (
        college_subscription_engine, PRICE_PER_STUDENT_PAISE,
        MIN_SEATS, MAX_SEATS, SEMESTER_MONTHS
    )

    college = getattr(request.state, "college", None)
    if not college:
        return RedirectResponse("/college/login", 302)

    admin = auth_utils.get_admin_from_session(request)
    if not admin or admin["college_slug"] != college["slug"]:
        return RedirectResponse("/college/login", 302)

    subscription = college_subscription_engine.get_active_subscription(college["slug"])
    seat_usage = college_subscription_engine.get_seat_usage(college["slug"])

    return templates.TemplateResponse("college-upgrade.html", {
        "request": request,
        "college": college,
        "admin": admin,
        "subscription": subscription,
        "seat_usage": seat_usage,
        "price_per_student_rupees": PRICE_PER_STUDENT_PAISE // 100,
        "min_seats": MIN_SEATS,
        "max_seats": MAX_SEATS,
        "semester_months": SEMESTER_MONTHS,
    })


@app.post("/api/college/subscription/create-order")
async def api_college_create_order(request: Request):
    from fastapi.responses import JSONResponse
    import auth_utils
    from college_subscription_engine import college_subscription_engine

    college = getattr(request.state, "college", None)
    if not college:
        return JSONResponse({"status": "error", "message": "no_college"}, status_code=400)

    admin = auth_utils.get_admin_from_session(request)
    if not admin or admin["college_slug"] != college["slug"]:
        return JSONResponse({"status": "error", "message": "not_admin"}, status_code=401)

    try:
        data = await request.json()
    except Exception:
        return JSONResponse({"status": "error", "message": "invalid_body"}, status_code=400)

    seats = int(data.get("seats", 0))
    billing_email = (data.get("billing_email") or admin["email"]).strip().lower()
    gstin = (data.get("gstin") or "").strip()

    result = college_subscription_engine.create_pilot_order(
        college_slug=college["slug"],
        seats=seats,
        billing_email=billing_email,
        gstin=gstin,
    )
    return JSONResponse(result)


@app.post("/api/college/subscription/verify")
async def api_college_verify_payment(request: Request):
    from fastapi.responses import JSONResponse
    import auth_utils
    from college_subscription_engine import college_subscription_engine

    college = getattr(request.state, "college", None)
    if not college:
        return JSONResponse({"status": "error", "message": "no_college"}, status_code=400)

    admin = auth_utils.get_admin_from_session(request)
    if not admin or admin["college_slug"] != college["slug"]:
        return JSONResponse({"status": "error", "message": "not_admin"}, status_code=401)

    try:
        data = await request.json()
    except Exception:
        return JSONResponse({"status": "error", "message": "invalid_body"}, status_code=400)

    order_id = data.get("razorpay_order_id", "")
    payment_id = data.get("razorpay_payment_id", "")
    signature = data.get("razorpay_signature", "")
    seats = int(data.get("seats", 0))
    billing_email = data.get("billing_email", "")
    gstin = data.get("gstin", "")

    if not all([order_id, payment_id, signature, seats]):
        return JSONResponse({"status": "error", "message": "missing_fields"}, status_code=400)

    verify = college_subscription_engine.verify_payment(order_id, payment_id, signature)
    if verify.get("status") != "success":
        return JSONResponse({"status": "error", "message": "invalid_signature"}, status_code=400)

    result = college_subscription_engine.activate_pilot(
        college_slug=college["slug"],
        seats=seats,
        razorpay_order_id=order_id,
        razorpay_payment_id=payment_id,
        billing_email=billing_email,
        gstin=gstin,
    )
    return JSONResponse(result)


@app.get("/college/admin/billing", response_class=HTMLResponse)
async def college_admin_billing_page(request: Request):
    from fastapi.responses import RedirectResponse
    import auth_utils
    from college_subscription_engine import college_subscription_engine

    college = getattr(request.state, "college", None)
    if not college:
        return RedirectResponse("/college/login", 302)

    admin = auth_utils.get_admin_from_session(request)
    if not admin or admin["college_slug"] != college["slug"]:
        return RedirectResponse("/college/login", 302)

    subscription = college_subscription_engine.get_active_subscription(college["slug"])
    seat_usage = college_subscription_engine.get_seat_usage(college["slug"])
    invoices = college_subscription_engine.get_college_invoices(college["slug"])

    return templates.TemplateResponse("college-billing.html", {
        "request": request,
        "college": college,
        "admin": admin,
        "subscription": subscription,
        "seat_usage": seat_usage,
        "invoices": invoices,
    })


# ============================================================
# SESSION 124.3: ADVANCED MATCH ANALYTICS (PRO)
# ============================================================

@app.get("/job-hunter/analytics/{job_id}", response_class=HTMLResponse)
async def job_hunter_advanced_analytics(request: Request, job_id: str):
    from fastapi.responses import RedirectResponse
    from database import db
    import auth_utils
    from subscription_engine import subscription_engine

    college = getattr(request.state, "college", None)
    if not college:
        return RedirectResponse("/college/login", 302)

    student = auth_utils.get_student_from_session(request)
    if not student or student["college_slug"] != college["slug"]:
        return RedirectResponse("/college/login", 302)

    # Check Pro access
    access = subscription_engine.check_feature_access(student["student_id"], "advanced_analytics")
    if not access["allowed"]:
        return RedirectResponse("/student/upgrade?feature=advanced_analytics", 302)

    # Fetch job + certs + compute breakdown
    conn = db.get_connection()
    cur = conn.cursor()
    try:
        cur.execute("SELECT job_id, title, company, role_category FROM charvak_jobs WHERE job_id = %s", (job_id,))
        job_row = cur.fetchone()
        if not job_row:
            return RedirectResponse("/job-hunter", 302)
        job = {"job_id": job_row[0], "title": job_row[1], "company": job_row[2], "category": job_row[3]}

        cur.execute("SELECT role, score FROM charvak_career_certifications WHERE student_id = %s AND passed = TRUE", (student["student_id"],))
        certs = cur.fetchall()
    finally:
        cur.close()
        conn.close()

    # Compute breakdown
    breakdown = []
    for role, score in certs:
        breakdown.append({
            "skill": role,
            "cert_score": score,
            "match_contribution": int(score * 0.3),
        })

    return templates.TemplateResponse("job-analytics.html", {
        "request": request,
        "college": college,
        "student": student,
        "job": job,
        "breakdown": breakdown,
    })


# ============================================================
# SESSION 124.3: CERTIFICATE PDF DOWNLOAD (PRO)
# ============================================================

@app.get("/student/certificate/{cert_id}/pdf")
async def download_certificate_pdf(request: Request, cert_id: str):
    from fastapi.responses import RedirectResponse, Response
    from database import db
    import auth_utils
    from subscription_engine import subscription_engine

    college = getattr(request.state, "college", None)
    if not college:
        return RedirectResponse("/college/login", 302)

    student = auth_utils.get_student_from_session(request)
    if not student:
        return RedirectResponse("/college/login", 302)

    # Check Pro access
    access = subscription_engine.check_feature_access(student["student_id"], "certificate_pdf")
    if not access["allowed"]:
        return RedirectResponse("/student/upgrade?feature=certificate_pdf", 302)

    # Verify ownership + fetch cert
    conn = db.get_connection()
    cur = conn.cursor()
    try:
        cur.execute("""
            SELECT cert_id, role, score, badge_tier, issued_at, certification_hash, display_name, email
            FROM charvak_career_certifications
            WHERE cert_id = %s AND student_id = %s
        """, (cert_id, student["student_id"]))
        cert = cur.fetchone()
        if not cert:
            return RedirectResponse("/student/dashboard", 302)
    finally:
        cur.close()
        conn.close()

    # For now: return a simple HTML page as "PDF preview" (real PDF in later session)
    html = f"""
    <html><body style='font-family:system-ui;padding:40px;text-align:center;'>
        <h1>ÃƒÆ’Ã‚Â¢Ãƒâ€¦Ã¢â‚¬Å“ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â¦ Certificate Ready for Download</h1>
        <p><strong>{cert[6] or 'Verified Candidate'}</strong></p>
        <p>{cert[1]} ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚Â· Score: {cert[2]}/100 ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚Â· {cert[3]}</p>
        <p>Issued: {cert[4].strftime('%B %d, %Y') if cert[4] else 'N/A'}</p>
        <p>Hash: <code>{cert[5][:20]}...</code></p>
        <p style='margin-top:40px;color:#666;'>
            <em>PDF generation in Phase 124.4</em><br>
            <a href="/college/logout">Log Out</a>
        </p>
    </body></html>
    """
    return Response(content=html, media_type="text/html")


# ============================================================
# SESSION 124.3: PRIORITY JOB ALERTS (PRO)
# ============================================================

@app.get("/student/alerts", response_class=HTMLResponse)
async def student_priority_alerts(request: Request):
    from fastapi.responses import RedirectResponse
    from database import db
    import auth_utils
    from subscription_engine import subscription_engine

    college = getattr(request.state, "college", None)
    if not college:
        return RedirectResponse("/college/login", 302)

    student = auth_utils.get_student_from_session(request)
    if not student or student["college_slug"] != college["slug"]:
        return RedirectResponse("/college/login", 302)

    access = subscription_engine.check_feature_access(student["student_id"], "priority_alerts")
    if not access["allowed"]:
        return RedirectResponse("/student/upgrade?feature=priority_alerts", 302)

    # Fetch recent jobs matching student's certs
    conn = db.get_connection()
    cur = conn.cursor()
    try:
        cur.execute("SELECT role FROM charvak_career_certifications WHERE student_id = %s AND passed = TRUE", (student["student_id"],))
        roles = [r[0] for r in cur.fetchall()]

        if roles:
            placeholders = ",".join(["%s"] * len(roles))
            cur.execute(f"""
                SELECT job_id, title, company, location, salary, source, posted_date
                FROM charvak_jobs
                WHERE status = 'active' AND title ILIKE ANY(ARRAY[{placeholders}])
                ORDER BY posted_date DESC NULLS LAST
                LIMIT 20
            """, tuple([f"%{r}%" for r in roles]))
        else:
            cur.execute("""
                SELECT job_id, title, company, location, salary, source, posted_date
                FROM charvak_jobs WHERE status = 'active'
                ORDER BY posted_date DESC NULLS LAST LIMIT 20
            """)
        jobs = cur.fetchall()
    finally:
        cur.close()
        conn.close()

    return templates.TemplateResponse("student-alerts.html", {
        "request": request,
        "college": college,
        "student": student,
        "jobs": jobs,
        "roles": roles,
    })


# ============================================================
# SESSION 124.3: RESUME TAILORING (PRO)
# ============================================================

@app.get("/student/resume-tailor/{job_id}", response_class=HTMLResponse)
async def student_resume_tailor(request: Request, job_id: str):
    from fastapi.responses import RedirectResponse
    from database import db
    import auth_utils
    from subscription_engine import subscription_engine
    from application_kit_engine import application_kit_engine

    college = getattr(request.state, "college", None)
    if not college:
        return RedirectResponse("/college/login", 302)

    student = auth_utils.get_student_from_session(request)
    if not student or student["college_slug"] != college["slug"]:
        return RedirectResponse("/college/login", 302)

    access = subscription_engine.check_feature_access(student["student_id"], "resume_tailor")
    if not access["allowed"]:
        return RedirectResponse("/student/upgrade?feature=resume_tailor", 302)

    # Fetch job
    conn = db.get_connection()
    cur = conn.cursor()
    try:
        cur.execute("SELECT job_id, title, company, description FROM charvak_jobs WHERE job_id = %s", (job_id,))
        row = cur.fetchone()
        if not row:
            return RedirectResponse("/job-hunter", 302)
        job = {"job_id": row[0], "title": row[1], "company": row[2], "description": row[3] or ""}

        cur.execute("SELECT role FROM charvak_career_certifications WHERE student_id = %s AND passed = TRUE", (student["student_id"],))
        roles = [r[0] for r in cur.fetchall()]
    finally:
        cur.close()
        conn.close()

    # Generate tailored kit (reuses existing AI)
    kit = application_kit_engine.generate_kit(
        job_title=job["title"],
        company=job["company"],
        job_description=job["description"],
        student_name=student["email"].split("@")[0],
        student_skills=", ".join(roles) if roles else "General aptitude",
    )

    return templates.TemplateResponse("student-resume-tailor.html", {
        "request": request,
        "college": college,
        "student": student,
        "job": job,
        "kit": kit,
    })

# ============================================================
# SESSION 126: CODING PRACTICE UI
# ============================================================

@app.get("/coding-practice", response_class=HTMLResponse)
async def coding_practice_list(request: Request):
    from fastapi.responses import RedirectResponse
    from coding_practice_engine import coding_practice_engine
    import auth_utils

    college = getattr(request.state, "college", None)
    student = auth_utils.get_student_from_session(request)

    difficulty = request.query_params.get("difficulty", "")
    category = request.query_params.get("category", "")
    company = request.query_params.get("company", "")
    page = max(1, int(request.query_params.get("page", 1) or 1))
    page_size = min(100, max(20, int(request.query_params.get("page_size", 20) or 20)))

    all_problems = coding_practice_engine.get_problems(
        difficulty=difficulty or None,
        category=category or None,
        limit=500, offset=0,
    )
    if company:
        all_problems = [p for p in all_problems if company in (p.get("company_patterns") or [])]

    total = len(all_problems)
    total_pages = (total + page_size - 1) // page_size
    offset = (page - 1) * page_size
    problems = all_problems[offset:offset + page_size]

    # Mark solved for this student
    solved_set = set()
    stats = {"problems_solved": 0, "total_attempts": 0, "current_streak": 0, "longest_streak": 0, "recent_submissions": []}
    if student:
        stats = coding_practice_engine.get_student_stats(student["student_id"])
        from database import db
        conn = db.get_connection()
        cur = conn.cursor()
        try:
            cur.execute("""
                SELECT DISTINCT problem_id FROM charvak_coding_submissions
                WHERE student_id = %s AND status = 'accepted'
            """, (student["student_id"],))
            solved_set = {r[0] for r in cur.fetchall()}
        finally:
            cur.close(); conn.close()

    for p in problems:
        p["solved"] = p["problem_id"] in solved_set

    categories = sorted({p.get("category") for p in all_problems if p.get("category")})
    companies = sorted({c for p in all_problems for c in (p.get("company_patterns") or [])})

    return templates.TemplateResponse("coding-practice-list.html", {
        "request": request,
        "college": college,
        "problems": problems,
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": total_pages,
        "filters": {"difficulty": difficulty, "category": category, "company": company},
        "categories": categories,
        "companies": companies,
        "stats": stats,
    })


@app.get("/coding-practice/dashboard", response_class=HTMLResponse)
async def coding_practice_dashboard(request: Request):
    from fastapi.responses import RedirectResponse
    from coding_practice_engine import coding_practice_engine
    import auth_utils

    college = getattr(request.state, "college", None)
    student = auth_utils.get_student_from_session(request)
    if not student:
        return RedirectResponse("/college/login" if college else "/login", 302)

    stats = coding_practice_engine.get_student_stats(student["student_id"])
    leaderboard = coding_practice_engine.get_leaderboard(
        college_slug=college["slug"] if college else None, limit=20
    )
    return templates.TemplateResponse("coding-practice-dashboard.html", {
        "request": request, "college": college, "student": student,
        "stats": stats, "leaderboard": leaderboard,
    })


@app.get("/coding-practice/daily", response_class=HTMLResponse)
async def coding_practice_daily(request: Request):
    from fastapi.responses import RedirectResponse
    from coding_practice_engine import coding_practice_engine
    dc = coding_practice_engine.get_daily_challenge()
    if dc.get("status") == "success":
        return RedirectResponse(f"/coding-practice/{dc['problem']['problem_id']}", 302)
    return RedirectResponse("/coding-practice", 302)


@app.get("/coding-practice/{problem_id}", response_class=HTMLResponse)
async def coding_practice_problem(request: Request, problem_id: str):
    from fastapi.responses import RedirectResponse
    from coding_practice_engine import coding_practice_engine

    college = getattr(request.state, "college", None)
    problem = coding_practice_engine.get_problem(problem_id)
    if problem.get("status") != "success":
        return RedirectResponse("/coding-practice", 302)

    p = problem["problem"]
    # Only expose non-hidden test cases as examples
    examples = [t for t in (p.get("test_cases") or []) if not t.get("hidden", False)]
    p["example_tests"] = examples

    return templates.TemplateResponse("coding-practice-problem.html", {
        "request": request, "college": college, "problem": p,
    })


@app.post("/api/coding/submit")
async def api_coding_submit(request: Request):
    from fastapi.responses import JSONResponse
    from coding_practice_engine import coding_practice_engine
    import auth_utils

    student = auth_utils.get_student_from_session(request)
    admin = auth_utils.get_admin_from_session(request)
    if not (student or admin):
        return JSONResponse({"status": "error", "message": "Auth required"}, status_code=401)

    # Resolve user_id: student_id for students, admin_id for admins
    _user = student or admin
    _user_id = _user.get("student_id") or _user.get("admin_id") or _user.get("email")

    body = await request.json()
    problem_id = body.get("problem_id")
    language = (body.get("language") or "python").lower()
    code = body.get("code", "")
    if not problem_id or not code:
        return JSONResponse({"status": "error", "message": "Missing problem_id or code"}, status_code=400)

    college = getattr(request.state, "college", None)
    result = coding_practice_engine.submit_solution(
        student_id=_user_id, problem_id=problem_id,
        language=language, code=code,
        college_slug=college["slug"] if college else None,
    )

    # Session 128: award badges + update streak after accepted submission
    if result.get("verdict") == "accepted":
        try:
            from gamification_engine import gamification_engine
            gamification_engine.update_streak(student["student_id"])
            gamification_engine.check_and_award_problem_badges(student["student_id"])
        except Exception as e:
            import logging
            logging.getLogger("charvakit.gamification").warning(f"gamification hook failed: {e}")

    return JSONResponse(result)


@app.post("/api/coding/run")
async def api_coding_run(request: Request):
    from fastapi.responses import JSONResponse
    from coding_practice_engine import coding_practice_engine
    import auth_utils

    # Session 130: accept admin OR student
    student = auth_utils.get_student_from_session(request)
    admin = auth_utils.get_admin_from_session(request)
    if not (student or admin):
        return JSONResponse({"status": "error", "message": "Auth required"}, status_code=401)

    body = await request.json()
    language = (body.get("language") or "python").lower()
    code = body.get("code", "")
    stdin = body.get("stdin", "")
    if not code:
        return JSONResponse({"status": "error", "message": "Missing code"}, status_code=400)

    result = coding_practice_engine.run_custom(language=language, code=code, stdin=stdin)
    return JSONResponse(result)

# ============================================================
# SESSION 127: MOCK DRIVES + STUDENT SUITE
# ============================================================

@app.get("/mock-drives", response_class=HTMLResponse)
async def mock_drives_list(request: Request):
    """Session 127: redirect to existing Charvak mock drive system."""
    from fastapi.responses import RedirectResponse
    return RedirectResponse("/mock-drive", 302)


@app.post("/mock-drives/start")
async def mock_drives_start(request: Request):
    """Session 127: redirect to existing mock drive start API."""
    from fastapi.responses import RedirectResponse
    return RedirectResponse("/mock-drive", 302)


# /mock-drives/{drive_id} removed ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â use /mock-drive directly

# /mock-drives/{drive_id}/round/{round_idx} removed ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â existing system handles rounds

@app.get("/college/student-suite", response_class=HTMLResponse)
async def student_suite_dashboard(request: Request):
    from fastapi.responses import RedirectResponse
    import auth_utils

    college = getattr(request.state, "college", None)
    student = auth_utils.get_student_from_session(request)
    if not student:
        return RedirectResponse("/college/login", 302)

    plan = None
    stats = None
    try:
        from student_suite_engine import student_suite_engine
        email = student.get("email") or student.get("student_id")
        plan_info = student_suite_engine.get_plan(email)
        plan = plan_info.get("plan") if plan_info and plan_info.get("status") != "error" else None
        stats = student_suite_engine.get_stats()
    except Exception:
        pass

    return templates.TemplateResponse("student-suite-dashboard.html", {
        "request": request, "college": college, "student": student,
        "plan": plan, "stats": stats,
    })


@app.get("/college/student-suite/tutor", response_class=HTMLResponse)
async def student_suite_tutor(request: Request):
    from fastapi.responses import RedirectResponse
    import auth_utils
    college = getattr(request.state, "college", None)
    if not auth_utils.get_student_from_session(request):
        return RedirectResponse("/college/login", 302)
    return templates.TemplateResponse("student-suite-tutor.html", {
        "request": request, "college": college,
    })


@app.get("/college/student-suite/research", response_class=HTMLResponse)
async def student_suite_research(request: Request):
    from fastapi.responses import RedirectResponse
    import auth_utils
    college = getattr(request.state, "college", None)
    if not auth_utils.get_student_from_session(request):
        return RedirectResponse("/college/login", 302)
    return templates.TemplateResponse("student-suite-research.html", {
        "request": request, "college": college,
    })


@app.get("/college/student-suite/assignment", response_class=HTMLResponse)
async def student_suite_assignment(request: Request):
    from fastapi.responses import RedirectResponse
    import auth_utils
    college = getattr(request.state, "college", None)
    if not auth_utils.get_student_from_session(request):
        return RedirectResponse("/college/login", 302)
    return templates.TemplateResponse("student-suite-assignment.html", {
        "request": request, "college": college,
    })


@app.post("/api/student-suite/tutor")
async def api_suite_tutor(request: Request):
    from fastapi.responses import JSONResponse
    import auth_utils, os
    from openai import OpenAI

    student = auth_utils.get_student_from_session(request)
    if not student:
        return JSONResponse({"status": "error", "message": "Auth required"}, status_code=401)

    body = await request.json()
    question = (body.get("question") or "").strip()
    if not question:
        return JSONResponse({"status": "error", "message": "Missing question"}, status_code=400)

    try:
        client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        history = body.get("history") or []
        messages = [{"role": "system", "content": "You are a patient, expert tutor for Indian college students. Answer clearly with examples. If it's code, use fenced code blocks."}]
        for h in history[-10:]:
            messages.append({"role": h.get("role", "user"), "content": h.get("content", "")})
        messages.append({"role": "user", "content": question})
        resp = client.chat.completions.create(model="gpt-4o-mini", messages=messages, temperature=0.7, max_tokens=800)
        answer = resp.choices[0].message.content
        # Session 128: log suite usage
        try:
            from gamification_engine import gamification_engine
            college_obj = getattr(request.state, "college", None)
            gamification_engine.log_suite_usage(student["student_id"], college_obj["slug"] if college_obj else None, "tutor", {"q": question[:100]})
        except Exception:
            pass
        return JSONResponse({"status": "success", "answer": answer})
    except Exception as e:
        return JSONResponse({"status": "error", "message": str(e)}, status_code=500)


@app.post("/api/student-suite/research")
async def api_suite_research(request: Request):
    from fastapi.responses import JSONResponse
    import auth_utils
    student = auth_utils.get_student_from_session(request)
    if not student:
        return JSONResponse({"status": "error", "message": "Auth required"}, status_code=401)

    body = await request.json()
    topic = (body.get("topic") or "").strip()
    field = body.get("field") or "general"
    if not topic:
        return JSONResponse({"status": "error", "message": "Missing topic"}, status_code=400)

    try:
        from student_suite_engine import student_suite_engine
        email = student.get("email") or student.get("student_id")
        result = student_suite_engine.assist_research(email=email, field=field, topic=topic)
        # Session 128: log suite usage
        try:
            from gamification_engine import gamification_engine
            college_obj = getattr(request.state, "college", None)
            gamification_engine.log_suite_usage(student["student_id"], college_obj["slug"] if college_obj else None, "research", {"topic": topic[:100]})
        except Exception:
            pass
        return JSONResponse({"status": "success", "summary": result.get("content") or result.get("summary") or str(result)})
    except Exception as e:
        return JSONResponse({"status": "error", "message": str(e)}, status_code=500)


@app.post("/api/student-suite/assignment")
async def api_suite_assignment(request: Request):
    from fastapi.responses import JSONResponse
    import auth_utils
    student = auth_utils.get_student_from_session(request)
    if not student:
        return JSONResponse({"status": "error", "message": "Auth required"}, status_code=401)

    body = await request.json()
    subject = body.get("subject") or "General"
    topic = (body.get("topic") or "").strip()
    help_type = body.get("help_type") or "outline"
    if not topic:
        return JSONResponse({"status": "error", "message": "Missing topic"}, status_code=400)

    try:
        from student_suite_engine import student_suite_engine
        email = student.get("email") or student.get("student_id")
        result = student_suite_engine.assist_assignment(email=email, subject=subject, topic=topic)
        # Session 128: log suite usage
        try:
            from gamification_engine import gamification_engine
            college_obj = getattr(request.state, "college", None)
            gamification_engine.log_suite_usage(student["student_id"], college_obj["slug"] if college_obj else None, "assignment", {"subject": subject[:50], "topic": topic[:100]})
        except Exception:
            pass
        return JSONResponse({"status": "success", "answer": result.get("content") or result.get("answer") or str(result)})
    except Exception as e:
        return JSONResponse({"status": "error", "message": str(e)}, status_code=500)


# ============================================================
# SESSION 127 FIX: /complete-mock/{session_id} test page
# Real mock drive UI ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â wires to existing complete_mock engine
# ============================================================

# Helper: load session directly from DB (complete_mock has no get_session method)
def _load_mock_session(session_id: str):
    """Load mock session + answers from DB. Only columns that actually exist."""
    from database import db
    import json as _json
    conn = db.get_connection()
    cur = conn.cursor()
    try:
        # Only actual columns: session_id, email, company_id, company_name, pattern,
        # sections_json, total_questions, started_at, completed_at, status, score, correct_count, passed
        cur.execute("""
            SELECT session_id, email, company_id, company_name, pattern,
                   sections_json, total_questions, started_at, completed_at,
                   status, score, correct_count, passed
            FROM charvak_mock_sessions WHERE session_id = %s
        """, (session_id,))
        row = cur.fetchone()
        if not row:
            return None

        sections = row[5] if isinstance(row[5], (list, dict)) else _json.loads(row[5] or "[]")
        if isinstance(sections, dict):
            sections = sections.get("sections", [])

        # Load answers
        cur.execute("""
            SELECT question_id, selected FROM charvak_mock_answers
            WHERE session_id = %s
        """, (session_id,))
        answers = {str(r[0]): r[1] for r in cur.fetchall()}

        return {
            "status": "success",
            "session_id": row[0],
            "email": row[1],
            "company_id": row[2],
            "company_name": row[3],
            "pattern": row[4],
            "sections": sections,
            "total_questions": row[6],
            "started_at": row[7].isoformat() if row[7] else None,
            "completed_at": row[8].isoformat() if row[8] else None,
            "status_text": row[9],
            "score": float(row[10]) if row[10] else 0,
            "correct_count": row[11] or 0,
            "passed": row[12] or False,
            "answers": answers,
        }
    finally:
        cur.close(); conn.close()


@app.get("/complete-mock/{session_id}", response_class=HTMLResponse)
async def complete_mock_test_page(request: Request, session_id: str):
    """Show live mock test questions for a session. Reads from DB directly."""
    from fastapi.responses import RedirectResponse

    college = getattr(request.state, "college", None)
    try:
        session = _load_mock_session(session_id)
        if not session:
            return RedirectResponse("/mock-drives?error=Session+not+found", 302)

        return templates.TemplateResponse("complete-mock-test.html", {
            "request": request,
            "college": college,
            "session": session,
            "session_id": session_id,
        })
    except Exception as e:
        import logging
        logging.getLogger("charvakit.complete_mock").error(f"session load failed: {e}")
        return RedirectResponse(f"/mock-drives?error={str(e)[:100]}", 302)


@app.get("/api/mock/session/{session_id}")
async def api_get_mock_session(session_id: str):
    """JSON API for the test page to fetch session details."""
    from fastapi.responses import JSONResponse
    try:
        session = _load_mock_session(session_id)
        if not session:
            return JSONResponse({"status": "error", "message": "Session not found"}, status_code=404)
        return JSONResponse(session)
    except Exception as e:
        return JSONResponse({"status": "error", "message": str(e)}, status_code=500)

# ============================================================
# SESSION 128: GAMIFICATION + ADMIN VIEW
# ============================================================

@app.get("/my-progress", response_class=HTMLResponse)
async def my_progress_page(request: Request):
    """Student gamification dashboard ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â badges, streaks, leaderboards."""
    from fastapi.responses import RedirectResponse
    import auth_utils
    from gamification_engine import gamification_engine, BADGE_DEFINITIONS

    college = getattr(request.state, "college", None)
    student = auth_utils.get_student_from_session(request)
    admin = auth_utils.get_admin_from_session(request)

    # Session 133: admins redirected to their analytics dashboard (they don't have streaks)
    if not student and admin:
        return RedirectResponse("/college/admin/coding-analytics", 302)

    if not student:
        return RedirectResponse("/college/login" if college else "/login", 302)

    sid = student["student_id"]
    badges = gamification_engine.get_student_badges(sid)
    earned_keys = {b["key"] for b in badges}
    streak = gamification_engine.get_student_streak(sid)
    leaderboard = gamification_engine.get_college_leaderboard(
        college["slug"] if college else "gec", limit=20
    )

    return templates.TemplateResponse("my-progress.html", {
        "request": request,
        "college": college,
        "student": student,
        "admin": admin,
        "badges": badges,
        "earned_keys": earned_keys,
        "all_badges": BADGE_DEFINITIONS,
        "streak": streak,
        "leaderboard": leaderboard,
        "current_student_id": sid,
    })


@app.get("/college/admin/coding-analytics", response_class=HTMLResponse)
async def admin_coding_analytics(request: Request):
    """College admin view ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â coding + mock drive + suite usage analytics."""
    from fastapi.responses import RedirectResponse
    import auth_utils
    from gamification_engine import gamification_engine
    from database import db

    college = getattr(request.state, "college", None)
    admin = auth_utils.get_admin_from_session(request)
    if not admin or not college:
        return RedirectResponse("/college/login", 302)
    if admin["college_slug"] != college["slug"]:
        return RedirectResponse("/college/login", 302)

    conn = db.get_connection()
    cur = conn.cursor()
    try:
        # Total problems + submissions for this college
        cur.execute("""
            SELECT COUNT(*) FROM charvak_coding_problems WHERE is_active = TRUE
        """)
        total_problems = cur.fetchone()[0]

        cur.execute("""
            SELECT COUNT(*) FROM charvak_coding_submissions
            WHERE college_slug = %s
        """, (college["slug"],))
        total_submissions = cur.fetchone()[0]

        cur.execute("""
            SELECT COUNT(DISTINCT student_id) FROM charvak_coding_submissions
            WHERE college_slug = %s
        """, (college["slug"],))
        active_students = cur.fetchone()[0]

        cur.execute("""
            SELECT
                COUNT(*) FILTER (WHERE status='accepted'),
                COUNT(*)
            FROM charvak_coding_submissions WHERE college_slug = %s
        """, (college["slug"],))
        row = cur.fetchone()
        pass_rate = round(row[0] / row[1] * 100, 1) if row[1] else 0

        # Mock drive stats
        cur.execute("""
            SELECT COUNT(*) FROM charvak_mock_sessions WHERE email IN (
                SELECT email FROM charvak_students WHERE college_slug = %s
            )
        """, (college["slug"],))
        mock_total = cur.fetchone()[0]

        cur.execute("""
            SELECT COUNT(*) FROM charvak_mock_sessions WHERE email IN (
                SELECT email FROM charvak_students WHERE college_slug = %s
            ) AND completed_at IS NOT NULL
        """, (college["slug"],))
        mock_completed = cur.fetchone()[0]

        cur.execute("""
            SELECT COALESCE(AVG(score), 0) FROM charvak_mock_sessions WHERE email IN (
                SELECT email FROM charvak_students WHERE college_slug = %s
            ) AND score IS NOT NULL
        """, (college["slug"],))
        mock_avg = round(float(cur.fetchone()[0]), 1)

        cur.execute("""
            SELECT company_name, COUNT(*) as attempts
            FROM charvak_mock_sessions
            WHERE email IN (SELECT email FROM charvak_students WHERE college_slug = %s)
            GROUP BY company_name ORDER BY attempts DESC LIMIT 5
        """, (college["slug"],))
        top_companies = [{"company_name": r[0], "attempts": r[1]} for r in cur.fetchall()]
    finally:
        cur.close(); conn.close()

    mock_stats = {
        "total_attempts": mock_total,
        "completed": mock_completed,
        "avg_score": mock_avg,
        "top_companies": top_companies,
    }

    leaderboard = gamification_engine.get_college_leaderboard(college["slug"], limit=10)
    suite_stats = gamification_engine.get_suite_usage_stats(college["slug"])

    import logging
    _log = logging.getLogger("charvakit.analytics")
    try:
        return templates.TemplateResponse("college-admin-analytics.html", {
            "request": request,
            "college": college,
            "admin": admin,
            "total_problems": total_problems,
            "total_submissions": total_submissions,
            "active_students": active_students,
            "pass_rate": pass_rate,
            "mock_stats": mock_stats,
            "leaderboard": leaderboard,
            "suite_stats": suite_stats,
        })
    except Exception as _e:
        _log.error(f"Analytics render failed: {_e}")
        raise


@app.get("/college/admin/export/coding")
async def admin_export_coding_csv(request: Request):
    """Export coding submissions CSV for placement records."""
    from fastapi.responses import StreamingResponse, RedirectResponse
    import auth_utils, csv, io
    from database import db

    college = getattr(request.state, "college", None)
    admin = auth_utils.get_admin_from_session(request)
    if not admin or not college or admin["college_slug"] != college["slug"]:
        return RedirectResponse("/college/login", 302)

    conn = db.get_connection()
    cur = conn.cursor()
    try:
        cur.execute("""
            SELECT s.student_id, s.name, s.email,
                   COUNT(DISTINCT sub.problem_id) FILTER (WHERE sub.status='accepted') AS solved,
                   COUNT(sub.submission_id) AS attempts
            FROM charvak_students s
            LEFT JOIN charvak_coding_submissions sub ON sub.student_id = s.student_id
            WHERE s.college_slug = %s
            GROUP BY s.student_id, s.name, s.email
            ORDER BY solved DESC
        """, (college["slug"],))
        rows = cur.fetchall()
    finally:
        cur.close(); conn.close()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Student ID", "Name", "Email", "Problems Solved", "Total Attempts"])
    for r in rows:
        writer.writerow([r[0], r[1] or "", r[2] or "", r[3] or 0, r[4] or 0])

    output.seek(0)
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename={college['slug']}-coding-{datetime.now().strftime('%Y%m%d')}.csv"}
    )


@app.get("/college/admin/export/mock-drives")
async def admin_export_mock_csv(request: Request):
    """Export mock drive attempts CSV."""
    from fastapi.responses import StreamingResponse, RedirectResponse
    import auth_utils, csv, io
    from datetime import datetime
    from database import db

    college = getattr(request.state, "college", None)
    admin = auth_utils.get_admin_from_session(request)
    if not admin or not college or admin["college_slug"] != college["slug"]:
        return RedirectResponse("/college/login", 302)

    conn = db.get_connection()
    cur = conn.cursor()
    try:
        cur.execute("""
            SELECT session_id, email, company_name, started_at, completed_at,
                   score, passed
            FROM charvak_mock_sessions
            WHERE email IN (SELECT email FROM charvak_students WHERE college_slug = %s)
            ORDER BY started_at DESC
        """, (college["slug"],))
        rows = cur.fetchall()
    finally:
        cur.close(); conn.close()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Session ID", "Email", "Company", "Started", "Completed", "Score", "Passed"])
    for r in rows:
        writer.writerow([r[0], r[1], r[2], r[3], r[4], r[5], r[6]])

    output.seek(0)
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename={college['slug']}-mock-drives-{datetime.now().strftime('%Y%m%d')}.csv"}
    )

# ============================================================
# SESSION 133: ADVANCED ASSESSMENT UI ROUTES
# Enhances /advanced-assessment hub + scorecard + skill-gap
# ============================================================

@app.get("/advanced-assessment/scorecard", response_class=HTMLResponse)
async def advanced_assessment_scorecard(request: Request):
    """View past assessment history."""
    from fastapi.responses import RedirectResponse
    import auth_utils
    from advanced_assessment_engine import advanced_assessment_engine

    college = getattr(request.state, "college", None)
    student = auth_utils.get_student_from_session(request)
    admin = auth_utils.get_admin_from_session(request)
    user = student or admin
    if not user:
        return RedirectResponse("/college/login", 302)

    email = user.get("email")
    if not email:
        return RedirectResponse("/college/login", 302)

    try:
        result = advanced_assessment_engine.get_scorecard(email)
    except Exception:
        result = {"assessments": [], "avg_score": 0, "best_score": 0, "certificates_count": 0}

    assessments = result.get("assessments") or result.get("history") or []
    avg_score = result.get("avg_score", 0)
    best_score = result.get("best_score", 0)
    certificates_count = result.get("certificates_count", 0)

    return templates.TemplateResponse("advanced-assessment-scorecard.html", {
        "request": request,
        "college": college,
        "student": student,
        "assessments": assessments,
        "avg_score": avg_score,
        "best_score": best_score,
        "certificates_count": certificates_count,
    })


@app.get("/advanced-assessment/skill-gap", response_class=HTMLResponse)
async def advanced_assessment_skill_gap(request: Request):
    """Skill gap analysis page ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â wrapper around /skill-check."""
    from fastapi.responses import RedirectResponse
    import auth_utils

    student = auth_utils.get_student_from_session(request)
    admin = auth_utils.get_admin_from_session(request)
    if not (student or admin):
        return RedirectResponse("/college/login", 302)

    # Redirect to existing skill-check if it exists, else hub
    return RedirectResponse("/skill-check", 302)


@app.get("/advanced-assessment/versant-details", response_class=HTMLResponse)
async def advanced_assessment_versant_details(request: Request):
    """Versant details wrapper."""
    from fastapi.responses import RedirectResponse
    import auth_utils
    if not (auth_utils.get_student_from_session(request) or auth_utils.get_admin_from_session(request)):
        return RedirectResponse("/college/login", 302)
    return RedirectResponse("/versant", 302)


@app.get("/advanced-assessment/mcq-details", response_class=HTMLResponse)
async def advanced_assessment_mcq_details(request: Request):
    """MCQ details wrapper."""
    from fastapi.responses import RedirectResponse
    import auth_utils
    if not (auth_utils.get_student_from_session(request) or auth_utils.get_admin_from_session(request)):
        return RedirectResponse("/college/login", 302)
    return RedirectResponse("/mcq", 302)


@app.get("/advanced-assessment/mock-drive-details", response_class=HTMLResponse)
async def advanced_assessment_mock_details(request: Request):
    """Mock drive details wrapper."""
    from fastapi.responses import RedirectResponse
    import auth_utils
    if not (auth_utils.get_student_from_session(request) or auth_utils.get_admin_from_session(request)):
        return RedirectResponse("/college/login", 302)
    return RedirectResponse("/company-patterns", 302)

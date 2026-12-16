"""
Coaching Center Gate Helpers — Session 154
Plan-based limits for coaching centers.
"""
import json


def _get_center_or_none(request):
    return getattr(request.state, "coaching_center", None)


def require_coaching_plan(request, minimum_plan="starter"):
    """Raise 402 if center's plan is below minimum."""
    from fastapi import HTTPException
    center = _get_center_or_none(request)
    if not center:
        raise HTTPException(status_code=401, detail="Not a coaching center")
    plan_rank = {"trial": 0, "starter": 1, "growth": 2, "enterprise": 3}
    if plan_rank.get(center.get("plan", "trial"), 0) < plan_rank.get(minimum_plan, 1):
        raise HTTPException(status_code=402, detail="Upgrade to " + minimum_plan + " required")
    return center


def can_add_student(center):
    """Check if center can add more students."""
    from database import db
    conn = db.get_connection()
    cur = conn.cursor()
    try:
        cur.execute(
            "SELECT COUNT(DISTINCT bs.student_id) "
            "FROM charvak_coaching_batch_students bs "
            "JOIN charvak_coaching_batches b ON b.batch_id = bs.batch_id "
            "WHERE b.center_id = %s",
            (center["center_id"],)
        )
        used = cur.fetchone()[0]
    finally:
        cur.close()
        conn.close()
    limit = center.get("student_limit", 10)
    return {
        "allowed": used < limit,
        "used": used,
        "limit": limit,
        "remaining": max(0, limit - used),
        "plan": center.get("plan", "trial"),
    }


def can_add_batch(center):
    """Check if center can create more batches."""
    from database import db
    conn = db.get_connection()
    cur = conn.cursor()
    try:
        cur.execute(
            "SELECT COUNT(*) FROM charvak_coaching_batches "
            "WHERE center_id = %s AND is_active = TRUE",
            (center["center_id"],)
        )
        used = cur.fetchone()[0]
    finally:
        cur.close()
        conn.close()
    limit = center.get("batch_limit", 1)
    return {
        "allowed": used < limit,
        "used": used,
        "limit": limit,
        "remaining": max(0, limit - used),
        "plan": center.get("plan", "trial"),
    }


def get_coaching_exam_access(center):
    """Get exam slugs the center is subscribed to."""
    from database import db
    conn = db.get_connection()
    cur = conn.cursor()
    try:
        cur.execute(
            "SELECT exam_slug FROM charvak_coaching_exam_subscriptions "
            "WHERE center_id = %s AND is_active = TRUE",
            (center["center_id"],)
        )
        return [r[0] for r in cur.fetchall()]
    finally:
        cur.close()
        conn.close()


def has_coaching_feature(center, feature):
    """Check if plan includes a feature (from charvak_coaching_plans)."""
    from database import db
    conn = db.get_connection()
    cur = conn.cursor()
    try:
        cur.execute(
            "SELECT features_json FROM charvak_coaching_plans WHERE plan_id = %s",
            (center.get("plan", "trial"),)
        )
        row = cur.fetchone()
        if not row:
            return False
        features = row[0] or {}
        if isinstance(features, str):
            features = json.loads(features)
        return bool(features.get(feature, False))
    finally:
        cur.close()
        conn.close()

# ============================================================
# SESSION 158: Coaching Student-Level Plan Gates + Usage
# ============================================================
from datetime import date

def get_student_plan(student_id, center_id):
    """Return the student's current plan dict from charvak_coaching_student_plans."""
    from database import db
    from pricing_config import COACHING_STUDENT_PLANS

    conn = db.get_connection()
    cur = conn.cursor()
    try:
        cur.execute(
            "SELECT plan FROM charvak_coaching_student_plans "
            "WHERE student_id = %s AND center_id = %s AND is_active = TRUE",
            (student_id, center_id)
        )
        row = cur.fetchone()
        plan_id = row[0] if row else "free"
        return {"plan_id": plan_id, "plan": COACHING_STUDENT_PLANS.get(plan_id, COACHING_STUDENT_PLANS["free"])}
    finally:
        cur.close()
        conn.close()


def check_student_usage(student_id, feature, limit):
    """Check if student is under daily usage limit. Returns dict {allowed, used, limit, remaining}."""
    from database import db

    conn = db.get_connection()
    cur = conn.cursor()
    try:
        cur.execute(
            "SELECT usage_count FROM charvak_coaching_usage "
            "WHERE student_id = %s AND feature = %s AND usage_date = CURRENT_DATE",
            (student_id, feature)
        )
        row = cur.fetchone()
        used = row[0] if row else 0
        allowed = (limit == -1) or (used < limit)
        return {
            "allowed": allowed,
            "used": used,
            "limit": limit,
            "remaining": max(0, limit - used) if limit != -1 else 999,
        }
    finally:
        cur.close()
        conn.close()


def increment_student_usage(student_id, feature):
    """Increment usage counter for today (upsert)."""
    from database import db

    conn = db.get_connection()
    cur = conn.cursor()
    try:
        cur.execute(
            "INSERT INTO charvak_coaching_usage (student_id, feature, usage_date, usage_count) "
            "VALUES (%s, %s, CURRENT_DATE, 1) "
            "ON CONFLICT (student_id, feature, usage_date) "
            "DO UPDATE SET usage_count = charvak_coaching_usage.usage_count + 1",
            (student_id, feature)
        )
        conn.commit()
    finally:
        cur.close()
        conn.close()


def can_use_student_feature(student_id, center_id, feature):
    """Combined gate: check plan allows feature + daily limit not exceeded.
    Returns {allowed, reason, plan_id, used, limit, remaining}.
    """
    plan_info = get_student_plan(student_id, center_id)
    plan = plan_info["plan"]
    plan_id = plan_info["plan_id"]

    feature_map = {
        "ai_messages": "ai_daily",
        "practice_questions": "practice_daily",
        "mock_drives": "mock_monthly",
        "certificates": "certs_monthly",
    }
    limit_key = feature_map.get(feature, "ai_daily")
    limit = plan.get(limit_key, 0)

    if limit == 0:
        return {"allowed": False, "reason": "plan_not_allowed", "plan_id": plan_id, "used": 0, "limit": 0, "remaining": 0}

    usage = check_student_usage(student_id, feature, limit)
    if not usage["allowed"]:
        return {"allowed": False, "reason": "daily_limit_reached", "plan_id": plan_id, **usage}

    return {"allowed": True, "reason": "ok", "plan_id": plan_id, **usage}

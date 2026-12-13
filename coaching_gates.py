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
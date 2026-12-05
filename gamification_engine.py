"""
Gamification Engine — Session 128
Badges, streaks, leaderboards for coding practice.
"""
import os, uuid, json, logging
from datetime import datetime, timezone, date
from database import db

logger = logging.getLogger("charvakit.gamification")


BADGE_DEFINITIONS = {
    "first_code": {"name": "First Code Accepted", "icon": "🎯", "desc": "Solved your first problem"},
    "10_problems": {"name": "10 Problems Solved", "icon": "🔟", "desc": "Solved 10 problems"},
    "50_problems": {"name": "50 Problems Solved", "icon": "🏅", "desc": "Solved 50 problems"},
    "100_problems": {"name": "100 Problems Solved", "icon": "🏆", "desc": "Solved 100 problems"},
    "7_day_streak": {"name": "7-Day Streak", "icon": "🔥", "desc": "7 consecutive days of coding"},
    "30_day_streak": {"name": "30-Day Streak", "icon": "⚡", "desc": "30 consecutive days of coding"},
    "first_mock_drive": {"name": "Mock Drive Champion", "icon": "🎓", "desc": "Completed your first mock drive"},
    "ai_tutor_first": {"name": "Curious Learner", "icon": "🤖", "desc": "First AI Tutor question"},
    "hard_problem": {"name": "Hard Problem Slayer", "icon": "💪", "desc": "Solved a hard problem"},
}


class GamificationEngine:
    def award_badge(self, student_id, badge_key):
        if badge_key not in BADGE_DEFINITIONS:
            return {"status": "error", "message": "Unknown badge"}
        badge = BADGE_DEFINITIONS[badge_key]
        badge_id = "BADGE-" + uuid.uuid4().hex[:10].upper()
        conn = db.get_connection()
        cur = conn.cursor()
        try:
            cur.execute("""
                INSERT INTO charvak_coding_badges
                (badge_id, student_id, badge_key, badge_name, badge_icon)
                VALUES (%s, %s, %s, %s, %s)
                ON CONFLICT (student_id, badge_key) DO NOTHING
            """, (badge_id, student_id, badge_key, badge["name"], badge["icon"]))
            conn.commit()
            inserted = cur.rowcount > 0
            return {"status": "success", "awarded": inserted, "badge": badge}
        finally:
            cur.close(); conn.close()

    def get_student_badges(self, student_id):
        conn = db.get_connection()
        cur = conn.cursor()
        try:
            cur.execute("""
                SELECT badge_key, badge_name, badge_icon, awarded_at
                FROM charvak_coding_badges WHERE student_id = %s
                ORDER BY awarded_at DESC
            """, (student_id,))
            return [{"key": r[0], "name": r[1], "icon": r[2],
                     "awarded_at": r[3].isoformat() if r[3] else None}
                    for r in cur.fetchall()]
        finally:
            cur.close(); conn.close()

    def update_streak(self, student_id):
        """Update streak based on today's activity."""
        today = date.today()
        conn = db.get_connection()
        cur = conn.cursor()
        try:
            cur.execute("""
                SELECT current_streak, longest_streak, last_activity, total_days
                FROM charvak_student_streaks WHERE student_id = %s
            """, (student_id,))
            row = cur.fetchone()

            if not row:
                cur.execute("""
                    INSERT INTO charvak_student_streaks
                    (student_id, current_streak, longest_streak, last_activity, total_days)
                    VALUES (%s, 1, 1, %s, 1)
                """, (student_id, today))
                new_streak, new_longest = 1, 1
            else:
                curr, longest, last, total = row
                if last == today:
                    new_streak = curr
                    new_longest = longest
                    new_total = total
                elif last and (today - last).days == 1:
                    new_streak = curr + 1
                    new_longest = max(longest, new_streak)
                    new_total = total + 1
                else:
                    new_streak = 1
                    new_longest = max(longest, 1)
                    new_total = total + 1
                cur.execute("""
                    UPDATE charvak_student_streaks
                    SET current_streak = %s, longest_streak = %s,
                        last_activity = %s, total_days = %s, updated_at = NOW()
                    WHERE student_id = %s
                """, (new_streak, new_longest, today, new_total, student_id))

            conn.commit()

            # Award streak badges
            if new_streak >= 7:
                self.award_badge(student_id, "7_day_streak")
            if new_streak >= 30:
                self.award_badge(student_id, "30_day_streak")

            return {"current_streak": new_streak, "longest_streak": new_longest}
        finally:
            cur.close(); conn.close()

    def get_student_streak(self, student_id):
        conn = db.get_connection()
        cur = conn.cursor()
        try:
            cur.execute("""
                SELECT current_streak, longest_streak, last_activity, total_days
                FROM charvak_student_streaks WHERE student_id = %s
            """, (student_id,))
            r = cur.fetchone()
            if not r:
                return {"current_streak": 0, "longest_streak": 0, "total_days": 0}
            return {"current_streak": r[0], "longest_streak": r[1],
                    "last_activity": r[2].isoformat() if r[2] else None,
                    "total_days": r[3]}
        finally:
            cur.close(); conn.close()

    def check_and_award_problem_badges(self, student_id):
        """After solving a problem, check if any milestone badges should be awarded."""
        conn = db.get_connection()
        cur = conn.cursor()
        try:
            cur.execute("""
                SELECT COUNT(DISTINCT problem_id) FROM charvak_coding_submissions
                WHERE student_id = %s AND status = 'accepted'
            """, (student_id,))
            solved = cur.fetchone()[0] or 0

            if solved >= 1:
                self.award_badge(student_id, "first_code")
            if solved >= 10:
                self.award_badge(student_id, "10_problems")
            if solved >= 50:
                self.award_badge(student_id, "50_problems")
            if solved >= 100:
                self.award_badge(student_id, "100_problems")

            # Check hard problem
            cur.execute("""
                SELECT COUNT(*) FROM charvak_coding_submissions s
                JOIN charvak_coding_problems p ON p.problem_id = s.problem_id
                WHERE s.student_id = %s AND s.status = 'accepted' AND p.difficulty = 'hard'
            """, (student_id,))
            if (cur.fetchone()[0] or 0) >= 1:
                self.award_badge(student_id, "hard_problem")
        finally:
            cur.close(); conn.close()

    def get_college_leaderboard(self, college_slug, limit=20):
        """Top coders in a college."""
        conn = db.get_connection()
        cur = conn.cursor()
        try:
            cur.execute("""
                SELECT s.student_id, s.name, s.email,
                       COUNT(DISTINCT sub.problem_id) FILTER (WHERE sub.status='accepted') AS solved,
                       COALESCE(st.current_streak, 0) AS streak
                FROM charvak_students s
                LEFT JOIN charvak_coding_submissions sub ON sub.student_id = s.student_id
                LEFT JOIN charvak_student_streaks st ON st.student_id = s.student_id
                WHERE s.college_slug = %s
                GROUP BY s.student_id, s.name, s.email, st.current_streak
                ORDER BY solved DESC, streak DESC
                LIMIT %s
            """, (college_slug, limit))
            return [{"student_id": r[0], "name": r[1] or "Student",
                     "email": r[2], "problems_solved": r[3], "streak": r[4]}
                    for r in cur.fetchall()]
        finally:
            cur.close(); conn.close()

    def get_global_leaderboard(self, limit=50):
        conn = db.get_connection()
        cur = conn.cursor()
        try:
            cur.execute("""
                SELECT s.student_id, s.name, s.college_slug,
                       COUNT(DISTINCT sub.problem_id) FILTER (WHERE sub.status='accepted') AS solved
                FROM charvak_students s
                LEFT JOIN charvak_coding_submissions sub ON sub.student_id = s.student_id
                GROUP BY s.student_id, s.name, s.college_slug
                HAVING COUNT(DISTINCT sub.problem_id) FILTER (WHERE sub.status='accepted') > 0
                ORDER BY solved DESC
                LIMIT %s
            """, (limit,))
            return [{"student_id": r[0], "name": r[1] or "Student",
                     "college": r[2], "problems_solved": r[3]}
                    for r in cur.fetchall()]
        finally:
            cur.close(); conn.close()

    def log_suite_usage(self, student_id, college_slug, feature, detail=None):
        """Log AI Tutor/Research/Assignment usage for admin analytics."""
        log_id = "LOG-" + uuid.uuid4().hex[:12].upper()
        conn = db.get_connection()
        cur = conn.cursor()
        try:
            cur.execute("""
                INSERT INTO charvak_suite_usage_log
                (log_id, student_id, college_slug, feature, detail)
                VALUES (%s, %s, %s, %s, %s)
            """, (log_id, student_id, college_slug, feature, json.dumps(detail or {})))
            conn.commit()
            return {"status": "success", "log_id": log_id}
        finally:
            cur.close(); conn.close()

    def get_suite_usage_stats(self, college_slug, days=30):
        """Admin view: which features are being used."""
        conn = db.get_connection()
        cur = conn.cursor()
        try:
            cur.execute("""
                SELECT feature, COUNT(*) AS uses,
                       COUNT(DISTINCT student_id) AS unique_students
                FROM charvak_suite_usage_log
                WHERE college_slug = %s AND used_at >= NOW() - INTERVAL '%s days'
                GROUP BY feature ORDER BY uses DESC
            """, (college_slug, days))
            return [{"feature": r[0], "uses": r[1], "unique_students": r[2]}
                    for r in cur.fetchall()]
        finally:
            cur.close(); conn.close()


gamification_engine = GamificationEngine()
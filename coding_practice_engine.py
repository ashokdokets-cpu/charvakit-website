"""
Coding Practice Engine — Session 125
Reuses judge0_client for execution. Complete end-to-end.
"""
import os
import uuid
import json
import logging
from datetime import datetime, timezone, date
from database import db
from judge0_client import Judge0Client, LANGUAGE_IDS

logger = logging.getLogger("charvakit.coding_practice")


class CodingPracticeEngine:
    def __init__(self):
        self.judge0 = Judge0Client()

    # ── Problem bank ────────────────────────────────────────────
    def get_problems(self, difficulty=None, category=None, limit=50, offset=0):
        conn = db.get_connection()
        cur = conn.cursor()
        try:
            sql = """SELECT problem_id, title, difficulty, category, tags,
                            company_patterns, is_active
                     FROM charvak_coding_problems
                     WHERE is_active = TRUE"""
            params = []
            if difficulty:
                sql += " AND difficulty = %s"
                params.append(difficulty)
            if category:
                sql += " AND category = %s"
                params.append(category)
            sql += " ORDER BY difficulty, title LIMIT %s OFFSET %s"
            params.extend([limit, offset])
            cur.execute(sql, params)
            rows = cur.fetchall()
            return [
                {"problem_id": r[0], "title": r[1], "difficulty": r[2],
                 "category": r[3], "tags": r[4] or [],
                 "company_patterns": r[5] or []}
                for r in rows
            ]
        finally:
            cur.close(); conn.close()

    def get_problem(self, problem_id):
        conn = db.get_connection()
        cur = conn.cursor()
        try:
            cur.execute("""
                SELECT problem_id, title, difficulty, category, tags, description,
                       starter_code, test_cases, time_limit_ms, memory_limit_mb,
                       company_patterns
                FROM charvak_coding_problems
                WHERE problem_id = %s AND is_active = TRUE
            """, (problem_id,))
            r = cur.fetchone()
            if not r:
                return {"status": "error", "message": "Problem not found"}
            return {
                "status": "success",
                "problem": {
                    "problem_id": r[0], "title": r[1], "difficulty": r[2],
                    "category": r[3], "tags": r[4] or [],
                    "description": r[5],
                    "starter_code": r[6] or {},
                    "test_cases": r[7] or [],
                    "time_limit_ms": r[8], "memory_limit_mb": r[9],
                    "company_patterns": r[10] or [],
                }
            }
        finally:
            cur.close(); conn.close()

    # ── Submission (main flow) ─────────────────────────────────
    def submit_solution(self, student_id, problem_id, language, code,
                        college_slug=None):
        problem = self.get_problem(problem_id)
        if problem.get("status") != "success":
            return problem

        p = problem["problem"]
        test_cases = p["test_cases"]
        if not test_cases:
            return {"status": "error", "message": "No test cases for this problem"}

        # Run all test cases via judge0_client
        result = self.judge0.run_test_cases(
            source_code=code,
            test_cases=test_cases,
            language_id=LANGUAGE_IDS.get(language.lower(), 71),
            timeout_ms=p["time_limit_ms"],
        )

        # Persist submission
        submission_id = "SUB-" + uuid.uuid4().hex[:12]
        tests_passed = result.get("passed", 0)
        tests_total = result.get("total", len(test_cases))
        status = "accepted" if tests_passed == tests_total and tests_total > 0 else "wrong_answer"
        if result.get("status") == "error":
            status = "runtime_error"

        first = (result.get("results") or [{}])[0]
        exec_time = int((first.get("time_s") or 0) * 1000)
        mem_kb = first.get("memory_kb") or 0

        conn = db.get_connection()
        cur = conn.cursor()
        try:
            cur.execute("""
                INSERT INTO charvak_coding_submissions
                (submission_id, student_id, problem_id, college_slug, language,
                 code, status, tests_passed, tests_total, execution_time_ms,
                 memory_used_kb, test_details)
                VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
            """, (submission_id, student_id, problem_id, college_slug, language,
                  code, status, tests_passed, tests_total, exec_time, mem_kb,
                  json.dumps(result.get("results") or [])))
            conn.commit()
        finally:
            cur.close(); conn.close()

        # Update progress
        self._update_progress(student_id, problem_id, status)

        # Build per-case details from judge0 results
        raw_cases = result.get("cases") or result.get("results") or []
        case_details = []
        for idx, c in enumerate(raw_cases):
            if not isinstance(c, dict):
                continue
            tc = test_cases[idx] if idx < len(test_cases) else {}
            case_details.append({
                "case_index": idx,
                "passed": bool(c.get("passed")),
                "stdout": c.get("stdout", ""),
                "expected": tc.get("expected_output", ""),
                "stderr": c.get("stderr", ""),
                "time_s": c.get("time_s", 0),
            })

        return {
            "status": "success",
            "submission_id": submission_id,
            "verdict": status,
            "tests_passed": tests_passed,
            "tests_total": tests_total,
            "execution_time_ms": exec_time,
            "memory_used_kb": mem_kb,
            "details": case_details,
        }

    def run_custom(self, language, code, stdin="", timeout_ms=5000):
        result = self.judge0.run_code(
            source_code=code, stdin=stdin,
            language_id=LANGUAGE_IDS.get(language.lower(), 71),
            timeout_ms=timeout_ms,
        )
        return result

    # ── Progress & stats ───────────────────────────────────────
    def _update_progress(self, student_id, problem_id, status):
        """Recompute progress from scratch — idempotent, no drift possible."""
        conn = db.get_connection()
        cur = conn.cursor()
        try:
            now = datetime.now(timezone.utc)
            today = now.date()

            # 1. Recompute solved = count of DISTINCT problems with an accepted submission
            cur.execute("""
                SELECT COUNT(DISTINCT problem_id)
                FROM charvak_coding_submissions
                WHERE student_id = %s AND status = 'accepted'
            """, (student_id,))
            solved = cur.fetchone()[0] or 0

            # 2. Recompute total attempts = count of all submissions
            cur.execute("""
                SELECT COUNT(*) FROM charvak_coding_submissions WHERE student_id = %s
            """, (student_id,))
            attempts = cur.fetchone()[0] or 0

            # 3. Get or init streak data
            cur.execute("""
                SELECT current_streak, longest_streak, last_practice_at
                FROM charvak_coding_progress WHERE student_id = %s
            """, (student_id,))
            row = cur.fetchone()

            if not row:
                # First-ever submission for this student
                streak = 1
                longest = 1
            else:
                prev_streak, prev_longest, last_practice = row
                # Streak logic:
                #  - same day as last practice → keep streak
                #  - yesterday → +1
                #  - older → reset to 1
                if last_practice:
                    lp_date = last_practice.date() if hasattr(last_practice, "date") else last_practice
                    if lp_date == today:
                        streak = prev_streak or 1
                    elif (today - lp_date).days == 1:
                        streak = (prev_streak or 0) + 1
                    else:
                        streak = 1
                else:
                    streak = 1
                longest = max(prev_longest or 1, streak)

            # 4. Upsert the progress row
            cur.execute("""
                INSERT INTO charvak_coding_progress
                (student_id, problems_solved, total_attempts, current_streak,
                 longest_streak, last_practice_at, updated_at)
                VALUES (%s,%s,%s,%s,%s,%s,NOW())
                ON CONFLICT (student_id) DO UPDATE SET
                    problems_solved = EXCLUDED.problems_solved,
                    total_attempts = EXCLUDED.total_attempts,
                    current_streak = EXCLUDED.current_streak,
                    longest_streak = EXCLUDED.longest_streak,
                    last_practice_at = EXCLUDED.last_practice_at,
                    updated_at = NOW()
            """, (student_id, solved, attempts, streak, longest, now))
            conn.commit()
        finally:
            cur.close(); conn.close()

    def get_student_stats(self, student_id):
        conn = db.get_connection()
        cur = conn.cursor()
        try:
            cur.execute("""
                SELECT problems_solved, total_attempts, current_streak,
                       longest_streak, last_practice_at
                FROM charvak_coding_progress WHERE student_id = %s
            """, (student_id,))
            row = cur.fetchone()
            if not row:
                return {"problems_solved": 0, "total_attempts": 0,
                        "current_streak": 0, "longest_streak": 0,
                        "last_practice_at": None, "recent_submissions": []}

            cur.execute("""
                SELECT problem_id, status, submitted_at
                FROM charvak_coding_submissions
                WHERE student_id = %s
                ORDER BY submitted_at DESC LIMIT 10
            """, (student_id,))
            recent = [{"problem_id": r[0], "status": r[1],
                       "submitted_at": r[2].isoformat() if r[2] else None}
                      for r in cur.fetchall()]

            return {
                "problems_solved": row[0], "total_attempts": row[1],
                "current_streak": row[2], "longest_streak": row[3],
                "last_practice_at": row[4].isoformat() if row[4] else None,
                "recent_submissions": recent,
            }
        finally:
            cur.close(); conn.close()

    def get_leaderboard(self, college_slug=None, limit=20):
        conn = db.get_connection()
        cur = conn.cursor()
        try:
            if college_slug:
                cur.execute("""
                    SELECT p.student_id, p.problems_solved, p.current_streak
                    FROM charvak_coding_progress p
                    JOIN charvak_students s ON s.student_id = p.student_id
                    WHERE s.college_slug = %s
                    ORDER BY p.problems_solved DESC, p.current_streak DESC
                    LIMIT %s
                """, (college_slug, limit))
            else:
                cur.execute("""
                    SELECT student_id, problems_solved, current_streak
                    FROM charvak_coding_progress
                    ORDER BY problems_solved DESC, current_streak DESC
                    LIMIT %s
                """, (limit,))
            return [{"student_id": r[0], "problems_solved": r[1],
                     "current_streak": r[2]} for r in cur.fetchall()]
        finally:
            cur.close(); conn.close()

    def get_daily_challenge(self):
        """Rotates deterministically by date — same problem all day."""
        conn = db.get_connection()
        cur = conn.cursor()
        try:
            cur.execute("SELECT COUNT(*) FROM charvak_coding_problems WHERE is_active = TRUE")
            total = cur.fetchone()[0]
            if total == 0:
                return {"status": "error", "message": "No problems seeded"}
            idx = date.today().toordinal() % total
            cur.execute("""
                SELECT problem_id, title, difficulty, category
                FROM charvak_coding_problems WHERE is_active = TRUE
                ORDER BY problem_id LIMIT 1 OFFSET %s
            """, (idx,))
            r = cur.fetchone()
            return {"status": "success", "problem": {
                "problem_id": r[0], "title": r[1],
                "difficulty": r[2], "category": r[3],
            }}
        finally:
            cur.close(); conn.close()


coding_practice_engine = CodingPracticeEngine()
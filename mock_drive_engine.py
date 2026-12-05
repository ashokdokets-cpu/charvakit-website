"""
Mock Drive Engine — Session 127
Uses charvak_advanced_mock_drives (drive_id, email, company, data, started_at, updated_at)
All state stored in the `data` JSONB column.
"""
import os, json, uuid, logging
from datetime import datetime, timezone
from database import db

logger = logging.getLogger("charvakit.mock_drive")


COMPANY_PATTERNS = {
    "tcs_nqt": {
        "name": "TCS NQT",
        "rounds": [
            {"type": "aptitude", "count": 20, "duration_min": 25},
            {"type": "coding", "count": 2, "duration_min": 30},
            {"type": "technical", "count": 10, "duration_min": 20},
            {"type": "hr", "count": 5, "duration_min": 10},
        ],
    },
    "infosys": {
        "name": "Infosys",
        "rounds": [
            {"type": "aptitude", "count": 15, "duration_min": 20},
            {"type": "coding", "count": 2, "duration_min": 30},
            {"type": "technical", "count": 8, "duration_min": 15},
            {"type": "hr", "count": 5, "duration_min": 10},
        ],
    },
    "wipro": {
        "name": "Wipro",
        "rounds": [
            {"type": "aptitude", "count": 15, "duration_min": 20},
            {"type": "coding", "count": 2, "duration_min": 25},
            {"type": "technical", "count": 8, "duration_min": 15},
            {"type": "hr", "count": 5, "duration_min": 10},
        ],
    },
    "cognizant": {
        "name": "Cognizant",
        "rounds": [
            {"type": "aptitude", "count": 15, "duration_min": 20},
            {"type": "coding", "count": 2, "duration_min": 25},
            {"type": "technical", "count": 8, "duration_min": 15},
            {"type": "hr", "count": 5, "duration_min": 10},
        ],
    },
    "capgemini": {
        "name": "Capgemini",
        "rounds": [
            {"type": "aptitude", "count": 15, "duration_min": 20},
            {"type": "coding", "count": 1, "duration_min": 20},
            {"type": "technical", "count": 5, "duration_min": 15},
            {"type": "hr", "count": 5, "duration_min": 10},
        ],
    },
    "generic": {
        "name": "Generic Placement",
        "rounds": [
            {"type": "aptitude", "count": 10, "duration_min": 15},
            {"type": "coding", "count": 1, "duration_min": 20},
            {"type": "technical", "count": 5, "duration_min": 15},
            {"type": "hr", "count": 3, "duration_min": 10},
        ],
    },
}


class MockDriveEngine:
    def list_patterns(self):
        return [
            {
                "key": k, "name": v["name"],
                "round_count": len(v["rounds"]),
                "total_questions": sum(r["count"] for r in v["rounds"]),
                "est_duration_min": sum(r["duration_min"] for r in v["rounds"]),
            }
            for k, v in COMPANY_PATTERNS.items()
        ]

    def start_drive(self, student_id, company_key):
        if company_key not in COMPANY_PATTERNS:
            return {"status": "error", "message": "Unknown company pattern"}

        pattern = COMPANY_PATTERNS[company_key]
        drive_id = "MD-" + uuid.uuid4().hex[:12].upper()

        data = {
            "status": "in_progress",
            "company_key": company_key,
            "company_name": pattern["name"],
            "rounds": pattern["rounds"],
            "current_round_idx": 0,
            "scores": {},
            "student_id": student_id,
        }

        conn = db.get_connection()
        cur = conn.cursor()
        try:
            cur.execute("""
                INSERT INTO charvak_advanced_mock_drives
                (drive_id, email, company, data, started_at, updated_at)
                VALUES (%s, %s, %s, %s, NOW(), NOW())
            """, (drive_id, student_id, pattern["name"], json.dumps(data)))
            conn.commit()

            return {
                "status": "success",
                "drive_id": drive_id,
                "company": pattern["name"],
                "rounds": pattern["rounds"],
                "current_round_idx": 0,
            }
        except Exception as e:
            logger.error(f"start_drive failed: {e}")
            return {"status": "error", "message": str(e)}
        finally:
            cur.close(); conn.close()

    def get_drive(self, drive_id):
        conn = db.get_connection()
        cur = conn.cursor()
        try:
            cur.execute("""
                SELECT drive_id, email, company, data, started_at, updated_at
                FROM charvak_advanced_mock_drives
                WHERE drive_id = %s
            """, (drive_id,))
            r = cur.fetchone()
            if not r:
                return {"status": "error", "message": "Drive not found"}

            data = r[3] if isinstance(r[3], dict) else json.loads(r[3] or "{}")
            return {
                "status": "success",
                "drive": {
                    "drive_id": r[0],
                    "student_id": r[1],
                    "company": r[2],
                    "data": data,
                    "rounds": data.get("rounds", []),
                    "current_round_idx": data.get("current_round_idx", 0),
                    "status_text": data.get("status", "unknown"),
                    "scores": data.get("scores", {}),
                    "started_at": r[4].isoformat() if r[4] else None,
                    "updated_at": r[5].isoformat() if r[5] else None,
                },
            }
        finally:
            cur.close(); conn.close()

    def list_student_drives(self, student_id):
        conn = db.get_connection()
        cur = conn.cursor()
        try:
            cur.execute("""
                SELECT drive_id, company, data, started_at, updated_at
                FROM charvak_advanced_mock_drives
                WHERE email = %s
                ORDER BY started_at DESC
                LIMIT 20
            """, (student_id,))
            out = []
            for r in cur.fetchall():
                data = r[2] if isinstance(r[2], dict) else json.loads(r[2] or "{}")
                out.append({
                    "drive_id": r[0],
                    "company": r[1],
                    "status": data.get("status", "unknown"),
                    "current_round_idx": data.get("current_round_idx", 0),
                    "round_count": len(data.get("rounds", [])),
                    "started_at": r[3].isoformat() if r[3] else None,
                    "updated_at": r[4].isoformat() if r[4] else None,
                })
            return out
        finally:
            cur.close(); conn.close()

    def complete_round(self, drive_id, round_idx, score_data):
        drive = self.get_drive(drive_id)
        if drive.get("status") != "success":
            return drive
        d = drive["drive"]
        if round_idx != d["current_round_idx"]:
            return {"status": "error", "message": f"Wrong round index (expected {d['current_round_idx']}, got {round_idx})"}

        data = d["data"]
        scores = data.get("scores", {})
        scores[str(round_idx)] = score_data
        data["scores"] = scores

        next_idx = round_idx + 1
        is_complete = next_idx >= len(d["rounds"])
        data["current_round_idx"] = next_idx
        if is_complete:
            data["status"] = "completed"

        conn = db.get_connection()
        cur = conn.cursor()
        try:
            cur.execute("""
                UPDATE charvak_advanced_mock_drives
                SET data = %s, updated_at = NOW()
                WHERE drive_id = %s
            """, (json.dumps(data), drive_id))
            conn.commit()
        finally:
            cur.close(); conn.close()

        return {
            "status": "success",
            "next_round_idx": next_idx if not is_complete else None,
            "completed": is_complete,
            "scores": scores,
        }


mock_drive_engine = MockDriveEngine()
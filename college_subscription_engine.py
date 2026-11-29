"""
College Pilot Subscription Engine - Session 124.2
Pricing: ₹499/student/semester

College admin buys seats. Students get free access.
"""
import os
import logging
import secrets
import hmac
import hashlib
from datetime import datetime, timedelta, timezone
from typing import Dict
from database import db

logger = logging.getLogger("charvakit.college_subscription")

# Pricing constants — ONLY ₹499/student/semester is visible
PRICE_PER_STUDENT_PAISE = 49900  # ₹499
SEMESTER_MONTHS = 6
MIN_SEATS = 25
MAX_SEATS = 5000


def _init_razorpay():
    import razorpay
    return razorpay.Client(auth=(
        os.getenv("RAZORPAY_KEY_ID", ""),
        os.getenv("RAZORPAY_KEY_SECRET", ""),
    ))


class CollegeSubscriptionEngine:
    def get_active_subscription(self, college_slug: str) -> Dict:
        """Get the current active subscription for a college."""
        conn = db.get_connection()
        cur = conn.cursor()
        try:
            cur.execute("""
                SELECT subscription_id, plan, seats, amount_paise, price_per_student_paise,
                       status, started_at, expires_at, semester_number, auto_renew
                FROM charvak_college_subscriptions
                WHERE college_slug = %s AND status = 'active'
                  AND (expires_at IS NULL OR expires_at > NOW())
                ORDER BY created_at DESC
                LIMIT 1
            """, (college_slug,))
            row = cur.fetchone()
            if row:
                return {
                    "has_subscription": True,
                    "subscription_id": row[0],
                    "plan": row[1],
                    "seats": row[2],
                    "amount_paise": row[3],
                    "price_per_student_paise": row[4],
                    "status": row[5],
                    "started_at": row[6],
                    "expires_at": row[7],
                    "semester_number": row[8],
                    "auto_renew": row[9],
                }
            return {"has_subscription": False}
        finally:
            cur.close()
            conn.close()

    def get_seat_usage(self, college_slug: str) -> Dict:
        """Current seat usage for a college."""
        conn = db.get_connection()
        cur = conn.cursor()
        try:
            # Count enrolled students
            cur.execute("SELECT COUNT(*) FROM charvak_students WHERE college_slug = %s", (college_slug,))
            student_count = cur.fetchone()[0]

            # Get subscribed seats
            cur.execute("""
                SELECT COALESCE(SUM(seats), 0) FROM charvak_college_subscriptions
                WHERE college_slug = %s AND status = 'active'
                  AND (expires_at IS NULL OR expires_at > NOW())
            """, (college_slug,))
            total_seats = cur.fetchone()[0]

            return {
                "students_enrolled": student_count,
                "seats_purchased": total_seats,
                "seats_available": max(0, total_seats - student_count),
                "is_full": student_count >= total_seats if total_seats > 0 else False,
            }
        finally:
            cur.close()
            conn.close()

    def create_pilot_order(self, college_slug: str, seats: int, billing_email: str = "", gstin: str = "") -> Dict:
        """Create a Razorpay order for pilot subscription."""
        if seats < MIN_SEATS:
            return {"status": "error", "message": f"Minimum {MIN_SEATS} seats required"}
        if seats > MAX_SEATS:
            return {"status": "error", "message": f"Maximum {MAX_SEATS} seats. Contact sales for larger deployments."}

        amount_paise = seats * PRICE_PER_STUDENT_PAISE

        try:
            client = _init_razorpay()
            order = client.order.create({
                "amount": amount_paise,
                "currency": "INR",
                "receipt": f"pilot_{college_slug}_{int(datetime.now().timestamp())}",
                "notes": {
                    "college_slug": college_slug,
                    "plan": "pilot",
                    "seats": str(seats),
                    "billing_email": billing_email,
                },
            })
            logger.info(f"Created pilot order {order['id']} for {college_slug} ({seats} seats, ₹{amount_paise/100})")
            return {
                "status": "success",
                "order_id": order["id"],
                "amount": order["amount"],
                "currency": order["currency"],
                "seats": seats,
                "price_per_student_paise": PRICE_PER_STUDENT_PAISE,
                "amount_rupees": amount_paise // 100,
                "key_id": os.getenv("RAZORPAY_KEY_ID", ""),
            }
        except Exception as e:
            logger.error(f"Failed to create pilot order: {e}")
            return {"status": "error", "message": str(e)}

    def verify_payment(self, razorpay_order_id: str, razorpay_payment_id: str, razorpay_signature: str) -> Dict:
        try:
            key_secret = os.getenv("RAZORPAY_KEY_SECRET", "")
            body = f"{razorpay_order_id}|{razorpay_payment_id}"
            expected = hmac.new(key_secret.encode(), body.encode(), hashlib.sha256).hexdigest()
            if not hmac.compare_digest(expected, razorpay_signature):
                return {"status": "error", "message": "Invalid signature"}
            return {"status": "success", "verified": True}
        except Exception as e:
            logger.error(f"Signature verification failed: {e}")
            return {"status": "error", "message": str(e)}

    def activate_pilot(self, college_slug: str, seats: int, razorpay_order_id: str, razorpay_payment_id: str,
                       billing_email: str = "", gstin: str = "") -> Dict:
        """Activate pilot subscription after successful payment."""
        subscription_id = f"CSUB-{secrets.token_hex(6).upper()}"
        invoice_id = f"CINV-{secrets.token_hex(6).upper()}"
        now = datetime.now(timezone.utc)
        expires_at = now + timedelta(days=SEMESTER_MONTHS * 30)
        amount_paise = seats * PRICE_PER_STUDENT_PAISE

        conn = db.get_connection()
        cur = conn.cursor()
        try:
            # Expire any existing active subscription
            cur.execute("""
                UPDATE charvak_college_subscriptions
                SET status = 'expired'
                WHERE college_slug = %s AND status = 'active'
            """, (college_slug,))

            # Create new subscription
            cur.execute("""
                INSERT INTO charvak_college_subscriptions
                (subscription_id, college_slug, plan, seats, amount_paise, 
                 price_per_student_paise, status, razorpay_order_id, razorpay_payment_id,
                 started_at, expires_at, semester_number)
                VALUES (%s, %s, 'pilot', %s, %s, %s, 'active', %s, %s, %s, %s, 1)
            """, (subscription_id, college_slug, seats, amount_paise, PRICE_PER_STUDENT_PAISE,
                  razorpay_order_id, razorpay_payment_id, now, expires_at))

            # Create invoice
            cur.execute("""
                INSERT INTO charvak_college_invoices
                (invoice_id, college_slug, subscription_id, razorpay_payment_id, razorpay_order_id,
                 amount_paise, seats, status, description, gstin, billing_email)
                VALUES (%s, %s, %s, %s, %s, %s, %s, 'paid',
                        'Charvak Pilot Plan - Semester 1 (₹499/student)', %s, %s)
            """, (invoice_id, college_slug, subscription_id, razorpay_payment_id, razorpay_order_id,
                  amount_paise, seats, gstin, billing_email))

            conn.commit()
            logger.info(f"Activated pilot for {college_slug}: {seats} seats until {expires_at}")
            return {
                "status": "success",
                "subscription_id": subscription_id,
                "seats": seats,
                "expires_at": expires_at.isoformat(),
            }
        except Exception as e:
            conn.rollback()
            logger.error(f"Failed to activate pilot: {e}")
            return {"status": "error", "message": str(e)}
        finally:
            cur.close()
            conn.close()

    def get_college_invoices(self, college_slug: str) -> list:
        conn = db.get_connection()
        cur = conn.cursor()
        try:
            cur.execute("""
                SELECT invoice_id, amount_paise, seats, currency, status, description, invoice_date, razorpay_payment_id
                FROM charvak_college_invoices
                WHERE college_slug = %s
                ORDER BY invoice_date DESC
            """, (college_slug,))
            return [
                {
                    "invoice_id": r[0],
                    "amount_paise": r[1],
                    "seats": r[2],
                    "currency": r[3],
                    "status": r[4],
                    "description": r[5],
                    "invoice_date": r[6],
                    "razorpay_payment_id": r[7],
                }
                for r in cur.fetchall()
            ]
        finally:
            cur.close()
            conn.close()


college_subscription_engine = CollegeSubscriptionEngine()
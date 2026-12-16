"""
Coaching Center Batch & Student Routes — Session 155
"""
import uuid
import csv
import io
from fastapi import Request
from fastapi.responses import RedirectResponse
from database import db


def register_routes(app, templates, get_coaching_admin_from_session, can_add_batch, can_add_student, get_coaching_exam_access):
    """Register all coaching batch/student routes."""
    
    @app.get("/coaching/admin/batches/new", response_class=None)
    async def coaching_batch_new_page(request: Request):
        from fastapi.responses import HTMLResponse
        center = getattr(request.state, "coaching_center", None)
        if not center:
            return RedirectResponse("/coaching/login", 302)
        admin = get_coaching_admin_from_session(request)
        if not admin or admin.get("center_id") != center["center_id"]:
            return RedirectResponse("/coaching/login", 302)
        
        batch_gate = can_add_batch(center)
        if not batch_gate["allowed"]:
            return RedirectResponse("/coaching/admin/upgrade?feature=batch_limit", 302)
        
        exams = get_coaching_exam_access(center)
        
        return templates.TemplateResponse("coaching-batch-new.html", {
            "request": request,
            "center": center,
            "admin": admin,
            "batch_gate": batch_gate,
            "exams": exams,
        })
    
    @app.post("/coaching/admin/batches/create")
    async def coaching_batch_create(request: Request):
        center = getattr(request.state, "coaching_center", None)
        if not center:
            return RedirectResponse("/coaching/login", 302)
        admin = get_coaching_admin_from_session(request)
        if not admin or admin.get("center_id") != center["center_id"]:
            return RedirectResponse("/coaching/login", 302)
        
        batch_gate = can_add_batch(center)
        if not batch_gate["allowed"]:
            return RedirectResponse("/coaching/admin/upgrade?feature=batch_limit", 302)
        
        form = await request.form()
        name = (form.get("name") or "").strip()
        exam_type = (form.get("exam_type") or "").strip()
        description = (form.get("description") or "").strip()
        student_limit = int(form.get("student_limit") or 50)
        
        if not name:
            return RedirectResponse("/coaching/admin/batches/new?error=name_required", 302)
        
        batch_id = "BATCH-" + uuid.uuid4().hex[:12].upper()
        conn = db.get_connection()
        cur = conn.cursor()
        try:
            cur.execute(
                "INSERT INTO charvak_coaching_batches "
                "(batch_id, center_id, name, exam_type, description, student_limit, is_active) "
                "VALUES (%s, %s, %s, %s, %s, %s, TRUE)",
                (batch_id, center["center_id"], name, exam_type, description, student_limit)
            )
            conn.commit()
            return RedirectResponse("/coaching/admin/dashboard?batch_created=1", 302)
        except Exception as e:
            conn.rollback()
            print(f"[coaching] Batch create error: {e}", flush=True)
            return RedirectResponse("/coaching/admin/batches/new?error=db_error", 302)
        finally:
            cur.close()
            conn.close()
    
    @app.get("/coaching/admin/students/import", response_class=None)
    async def coaching_students_import_page(request: Request):
        center = getattr(request.state, "coaching_center", None)
        if not center:
            return RedirectResponse("/coaching/login", 302)
        admin = get_coaching_admin_from_session(request)
        if not admin or admin.get("center_id") != center["center_id"]:
            return RedirectResponse("/coaching/login", 302)
        
        student_gate = can_add_student(center)
        batches = []
        conn = db.get_connection()
        cur = conn.cursor()
        try:
            cur.execute(
                "SELECT batch_id, name, exam_type FROM charvak_coaching_batches "
                "WHERE center_id = %s AND is_active = TRUE ORDER BY name",
                (center["center_id"],)
            )
            batches = [{"batch_id": r[0], "name": r[1], "exam_type": r[2]} for r in cur.fetchall()]
        finally:
            cur.close()
            conn.close()
        
        return templates.TemplateResponse("coaching-students-import.html", {
            "request": request,
            "center": center,
            "admin": admin,
            "student_gate": student_gate,
            "batches": batches,
        })
    
    @app.post("/coaching/admin/students/import")
    async def coaching_students_import(request: Request):
        center = getattr(request.state, "coaching_center", None)
        if not center:
            return RedirectResponse("/coaching/login", 302)
        admin = get_coaching_admin_from_session(request)
        if not admin or admin.get("center_id") != center["center_id"]:
            return RedirectResponse("/coaching/login", 302)
        
        form = await request.form()
        file = form.get("file")
        batch_id = (form.get("batch_id") or "").strip()
        
        if not file or not batch_id:
            return RedirectResponse("/coaching/admin/students/import?error=missing_fields", 302)
        
        content_bytes = await file.read()
        decoded = content_bytes.decode("utf-8-sig")
        reader = csv.DictReader(io.StringIO(decoded))
        
        conn = db.get_connection()
        cur = conn.cursor()
        imported = 0
        skipped = 0
        gate_blocked = False
        
        try:
            for row in reader:
                email = (row.get("email") or row.get("Email") or "").strip().lower()
                name = (row.get("name") or row.get("Name") or "").strip()
                
                if not email or not name:
                    skipped += 1
                    continue
                
                if not can_add_student(center)["allowed"]:
                    gate_blocked = True
                    break
                
                student_id = "STU-COACH-" + uuid.uuid4().hex[:10].upper()
                try:
                    cur.execute(
                        "INSERT INTO charvak_students (student_id, college_slug, name, email, status) "
                        "VALUES (%s, %s, %s, %s, 'active') "
                        "ON CONFLICT (email) DO NOTHING",
                        (student_id, center["slug"], name, email)
                    )
                    conn.commit()
                    
                    cur.execute(
                        "SELECT student_id FROM charvak_students WHERE email = %s AND college_slug = %s",
                        (email, center["slug"])
                    )
                    _sid_row = cur.fetchone()
                    if not _sid_row:
                        skipped += 1
                        continue
                    actual_sid = _sid_row[0]
                    
                    cur.execute(
                        "INSERT INTO charvak_coaching_batch_students (batch_id, student_id) "
                        "VALUES (%s, %s) ON CONFLICT DO NOTHING",
                        (batch_id, actual_sid)
                    )
                    conn.commit()
                    imported += 1
                except Exception as e:
                    conn.rollback()
                    skipped += 1
                    print(f"[coaching] Import error for {email}: {e}", flush=True)
            
            redirect_url = f"/coaching/admin/students/import?imported={imported}&skipped={skipped}"
            if gate_blocked:
                redirect_url += "&gate_blocked=1"
            return RedirectResponse(redirect_url, 302)
        finally:
            cur.close()
            conn.close()
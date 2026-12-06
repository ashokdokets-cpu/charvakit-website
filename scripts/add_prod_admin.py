"""
Add hr@charvakit.com as college admin for gec.
Safe to run multiple times (checks if exists first).
Run via Render API one-off job.
"""
import os
import uuid
import psycopg2

def main():
    email = "hr@charvakit.com"
    college_slug = "gec"
    
    conn = psycopg2.connect(os.getenv("DATABASE_URL"))
    cur = conn.cursor()
    try:
        cur.execute("SELECT admin_id FROM charvak_college_admins WHERE email = %s", (email,))
        row = cur.fetchone()
        if row:
            print(f"✅ {email} already exists as admin (ID: {row[0]})")
            return
        
        admin_id = "ADM-" + uuid.uuid4().hex[:8].upper()
        cur.execute("""
            INSERT INTO charvak_college_admins
            (admin_id, email, college_slug, status, created_at)
            VALUES (%s, %s, %s, 'active', NOW())
        """, (admin_id, email, college_slug))
        conn.commit()
        print(f"✅ Added {email} as admin of {college_slug} (ID: {admin_id})")
    except Exception as e:
        print(f"❌ Error: {e}")
        raise
    finally:
        cur.close()
        conn.close()

if __name__ == "__main__":
    main()
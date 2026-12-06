import os, sys
sys.path.insert(0, os.getcwd())
from dotenv import load_dotenv
load_dotenv('.env.local', override=True)
import psycopg2

conn = psycopg2.connect(os.getenv('DATABASE_URL'))
cur = conn.cursor()

# Table 1: Problems bank
cur.execute("""
CREATE TABLE IF NOT EXISTS charvak_coding_problems (
    problem_id        TEXT PRIMARY KEY,
    title             TEXT NOT NULL,
    difficulty        TEXT NOT NULL CHECK (difficulty IN ('easy','medium','hard')),
    category          TEXT,
    tags              JSONB DEFAULT '[]'::jsonb,
    description       TEXT NOT NULL,
    starter_code      JSONB DEFAULT '{}'::jsonb,
    test_cases        JSONB NOT NULL,
    time_limit_ms     INTEGER DEFAULT 2000,
    memory_limit_mb   INTEGER DEFAULT 256,
    company_patterns  JSONB DEFAULT '[]'::jsonb,
    is_active         BOOLEAN DEFAULT TRUE,
    created_at        TIMESTAMPTZ DEFAULT NOW()
);
""")
print("✅ charvak_coding_problems created")

# Table 2: Submissions
cur.execute("""
CREATE TABLE IF NOT EXISTS charvak_coding_submissions (
    submission_id     TEXT PRIMARY KEY,
    student_id        TEXT NOT NULL,
    problem_id        TEXT NOT NULL,
    college_slug      TEXT,
    language          TEXT NOT NULL,
    code              TEXT NOT NULL,
    status            TEXT NOT NULL,
    tests_passed      INTEGER DEFAULT 0,
    tests_total       INTEGER DEFAULT 0,
    execution_time_ms INTEGER,
    memory_used_kb    INTEGER,
    test_details      JSONB DEFAULT '[]'::jsonb,
    submitted_at      TIMESTAMPTZ DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_coding_sub_student ON charvak_coding_submissions(student_id);
CREATE INDEX IF NOT EXISTS idx_coding_sub_problem ON charvak_coding_submissions(problem_id);
CREATE INDEX IF NOT EXISTS idx_coding_sub_college ON charvak_coding_submissions(college_slug);
""")
print("✅ charvak_coding_submissions created")

# Table 3: Progress tracking
cur.execute("""
CREATE TABLE IF NOT EXISTS charvak_coding_progress (
    student_id        TEXT PRIMARY KEY,
    problems_solved   INTEGER DEFAULT 0,
    total_attempts    INTEGER DEFAULT 0,
    current_streak    INTEGER DEFAULT 0,
    longest_streak    INTEGER DEFAULT 0,
    last_practice_at  TIMESTAMPTZ,
    weak_categories   JSONB DEFAULT '{}'::jsonb,
    updated_at        TIMESTAMPTZ DEFAULT NOW()
);
""")
print("✅ charvak_coding_progress created")

conn.commit()

# ============================================================
# SESSION 128: Gamification tables
# ============================================================
print("\n=== Session 128 tables ===")

cur.execute("""
CREATE TABLE IF NOT EXISTS charvak_coding_badges (
    badge_id       TEXT PRIMARY KEY,
    student_id     TEXT NOT NULL,
    badge_key      TEXT NOT NULL,
    badge_name     TEXT NOT NULL,
    badge_icon     TEXT,
    awarded_at     TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(student_id, badge_key)
)
""")
cur.execute("CREATE INDEX IF NOT EXISTS idx_badges_student ON charvak_coding_badges(student_id)")
cur.execute("CREATE INDEX IF NOT EXISTS idx_badges_key ON charvak_coding_badges(badge_key)")
print("✅ charvak_coding_badges")

cur.execute("""
CREATE TABLE IF NOT EXISTS charvak_student_streaks (
    student_id     TEXT PRIMARY KEY,
    current_streak INTEGER DEFAULT 0,
    longest_streak INTEGER DEFAULT 0,
    last_activity  DATE,
    total_days     INTEGER DEFAULT 0,
    updated_at     TIMESTAMPTZ DEFAULT NOW()
)
""")
print("✅ charvak_student_streaks")

cur.execute("""
CREATE TABLE IF NOT EXISTS charvak_suite_usage_log (
    log_id         TEXT PRIMARY KEY,
    student_id     TEXT NOT NULL,
    college_slug   TEXT,
    feature        TEXT NOT NULL,
    detail         JSONB DEFAULT '{}'::jsonb,
    used_at        TIMESTAMPTZ DEFAULT NOW()
)
""")
cur.execute("CREATE INDEX IF NOT EXISTS idx_suite_usage_student ON charvak_suite_usage_log(student_id)")
cur.execute("CREATE INDEX IF NOT EXISTS idx_suite_usage_college ON charvak_suite_usage_log(college_slug)")
cur.execute("CREATE INDEX IF NOT EXISTS idx_suite_usage_feature ON charvak_suite_usage_log(feature)")
print("✅ charvak_suite_usage_log")

conn.commit()
print("\n🎉 Session 128 migration complete")

cur.close()
conn.close()
print("\n🎉 Migration complete")

# ============================================================

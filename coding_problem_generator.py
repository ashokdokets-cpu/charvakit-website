"""
AI Coding Problem Generator — Session 125
Uses OpenAI to generate problems with test cases, validates via Judge0, inserts into DB.
Usage:
    python coding_problem_generator.py --count 10 --difficulty medium --category arrays
    python coding_problem_generator.py --count 5 --company tcs_nqt
"""
import os, sys, json, uuid, argparse, logging
sys.path.insert(0, os.getcwd())
from datetime import datetime
from dotenv import load_dotenv
load_dotenv('.env.local', override=True)
load_dotenv()

import psycopg2
from openai import OpenAI
from judge0_client import Judge0Client, LANGUAGE_IDS

logger = logging.getLogger("charvakit.coding_gen")
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

openai_client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
judge0 = Judge0Client()

DIFFICULTY_SPECS = {
    "easy": {"case_count": 3, "description": "1 concept, simple I/O, no edge cases beyond boundaries"},
    "medium": {"case_count": 4, "description": "2 concepts, includes edge cases (empty, negative, large)"},
    "hard": {"case_count": 5, "description": "Optimization required, tricky edge cases, complexity matters"},
}

CATEGORIES = ["arrays", "strings", "hashing", "sorting", "searching", "recursion",
              "dp", "stack", "two-pointers", "basics", "math", "sliding-window",
              "backtracking", "heap", "binary-search"]

COMPANY_CONTEXT = {
    "tcs_nqt": "TCS NQT pattern — emphasis on arrays, strings, basic math, 1-2 medium problems",
    "infosys": "Infosys pattern — strings, arrays, DP, moderate difficulty",
    "wipro": "Wipro pattern — basics, conditionals, loops, simple arrays",
    "cognizant": "Cognizant pattern — strings, hashing, sorting",
    "capgemini": "Capgemini pattern — arrays, strings, math",
    "generic": "Generic placement pattern — well-rounded mix",
}


def generate_problem(difficulty: str, category: str, company: str = "generic") -> dict:
    """Generate one problem via OpenAI. Returns dict or None on failure."""
    spec = DIFFICULTY_SPECS[difficulty]
    company_desc = COMPANY_CONTEXT.get(company, COMPANY_CONTEXT["generic"])

    prompt = f"""Generate ONE coding interview problem for Indian college placement prep.

Requirements:
- Difficulty: {difficulty} ({spec['description']})
- Category: {category}
- Company pattern: {company_desc}
- Problem must have a clear function from stdin → stdout
- Must have exactly {spec['case_count']} test cases:
  * First case: visible (hidden=false), basic example
  * Rest: hidden=true, includes edge cases
- Test case inputs must be exactly matchable (no ambiguity)
- Provide starter code templates for python and java (just the skeleton, no solution)
- DO NOT include the solution in starter_code

Return STRICT JSON (no markdown):
{{
  "title": "Short descriptive title",
  "description": "Full problem statement. Explain input format, output format, and constraints. 2-3 paragraphs.",
  "starter_code": {{
    "python": "def solve():\\n    # your code here\\n    pass\\n\\nif __name__ == '__main__':\\n    solve()\\n",
    "java": "import java.util.*;\\npublic class Main {{\\n    public static void main(String[] args) {{\\n        Scanner sc = new Scanner(System.in);\\n        // your code here\\n    }}\\n}}\\n",
    "cpp": "#include <iostream>\\nusing namespace std;\\nint main() {{\\n    // your code here\\n    return 0;\\n}}\\n",
    "javascript": "// your code here\\nconst lines = require('fs').readFileSync(0, 'utf8').trim().split('\\n');\\n",
    "go": "package main\\nimport (\\n    \"bufio\"\\n    \"fmt\"\\n    \"os\"\\n)\\nfunc main() {{\\n    _ = bufio.NewReader(os.Stdin)\\n    _ = fmt.Println\\n    // your code here\\n}}\\n"
  }},
  "reference_solutions": {{
    "python": "COMPLETE working Python solution.",
    "java": "COMPLETE working Java solution (class Main, reads stdin, writes stdout)."
  }},
  "reference_solution_python": "COMPLETE working Python solution that reads from stdin and prints to stdout. No explanation, just code.",
  "test_cases": [
    {{"input": "3 5\\n", "expected_output": "8\\n", "hidden": false}},
    {{"input": "10 20\\n", "expected_output": "30\\n", "hidden": true}}
  ],
  "tags": ["tag1", "tag2"],
  "company_patterns": ["{company}"],
  "category": "{category}",
  "difficulty": "{difficulty}"
}}

The reference_solution_python MUST pass all test cases when run through Judge0."""

    try:
        resp = openai_client.chat.completions.create(
            model=(os.getenv("OPENAI_MODEL") or "gpt-5.4-nano"),
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
            response_format={"type": "json_object"},
        )
        data = json.loads(resp.choices[0].message.content)
        return data
    except Exception as e:
        logger.warning(f"OpenAI failed: {e}")
        return None


def validate_problem(problem: dict) -> bool:
    """Run reference solution against all test cases via Judge0. Return True if all pass."""
    cases = problem.get("test_cases", [])
    if not cases:
        logger.warning("No test cases")
        return False

    # Prefer new multi-language reference_solutions; fall back to legacy python-only
    refs = problem.get("reference_solutions") or {}
    if not refs and problem.get("reference_solution_python"):
        refs = {"python": problem["reference_solution_python"]}

    if not refs:
        logger.warning("No reference solutions")
        return False

    # Validate every provided reference solution
    for lang, ref in refs.items():
        if lang not in LANGUAGE_IDS:
            logger.warning(f"Unsupported language {lang}, skipping validation")
            continue
        result = judge0.run_test_cases(
            source_code=ref,
            test_cases=cases,
            language_id=LANGUAGE_IDS[lang],
            timeout_ms=5000,
        )
        if result.get("status") != "success":
            logger.warning(f"[{lang}] Judge0 failed: {result.get('message')}")
            return False
        total = result.get("total", 0)
        passed = result.get("passed", 0)
        if total == 0 or passed != total:
            logger.warning(f"[{lang}] Validation failed: {passed}/{total}")
            for c in result.get("cases", []):
                if not c.get("passed"):
                    logger.warning(f"  [{lang}] Case {c['case_index']}: stdout={c.get('stdout')!r} stderr={c.get('stderr')[:100]!r}")
                    break
            return False
        logger.info(f"✅ [{lang}] Validated {passed}/{total} cases")

    return True


def insert_problem(problem: dict) -> bool:
    """Insert validated problem into DB. Returns True on success."""
    try:
        conn = psycopg2.connect(os.getenv('DATABASE_URL'))
        cur = conn.cursor()
        problem_id = f"CP-AI-{uuid.uuid4().hex[:8].upper()}"

        cur.execute("""
            INSERT INTO charvak_coding_problems
            (problem_id, title, difficulty, category, tags, description,
             starter_code, test_cases, company_patterns, is_active)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,TRUE)
        """, (
            problem_id,
            problem["title"],
            problem["difficulty"],
            problem["category"],
            json.dumps(problem.get("tags", [])),
            problem["description"],
            json.dumps(problem.get("starter_code", {})),
            json.dumps(problem["test_cases"]),
            json.dumps(problem.get("company_patterns", [])),
        ))
        conn.commit()
        cur.close(); conn.close()
        logger.info(f"✅ Inserted {problem_id}: {problem['title']}")
        return True
    except Exception as e:
        logger.warning(f"Insert failed: {e}")
        return False


def generate_batch(count: int, difficulty: str, category: str, company: str = "generic"):
    """Generate N problems, validating each. Skips invalid ones."""
    inserted = 0
    attempts = 0
    max_attempts = count * 3  # allow up to 3x retries

    while inserted < count and attempts < max_attempts:
        attempts += 1
        logger.info(f"--- Attempt {attempts}/{max_attempts} (need {count - inserted} more) ---")
        problem = generate_problem(difficulty, category, company)
        if not problem:
            continue

        # Required fields check
        if not all(k in problem for k in ("title", "description", "test_cases", "reference_solution_python")):
            logger.warning("Missing required fields, skipping")
            continue

        if not validate_problem(problem):
            continue

        if insert_problem(problem):
            inserted += 1

    logger.info(f"\n{'='*50}\nDONE: Inserted {inserted}/{count} (attempts: {attempts})")
    return inserted


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--count", type=int, default=5)
    parser.add_argument("--difficulty", choices=["easy", "medium", "hard"], default="medium")
    parser.add_argument("--category", default="arrays", choices=CATEGORIES)
    parser.add_argument("--company", default="generic", choices=list(COMPANY_CONTEXT.keys()))
    args = parser.parse_args()

    generate_batch(args.count, args.difficulty, args.category, args.company)
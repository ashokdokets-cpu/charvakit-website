import os, sys, json
sys.path.insert(0, os.getcwd())
from dotenv import load_dotenv
load_dotenv('.env.local', override=True)
import psycopg2

GENERIC_STARTERS = {
    "cpp": "#include <iostream>\n#include <vector>\n#include <string>\nusing namespace std;\n\nint main() {\n    // your code here\n    return 0;\n}\n",
    "javascript": "// your code here\nconst data = require('fs').readFileSync(0, 'utf8').trim();\nconsole.log(data);\n",
    "go": 'package main\nimport (\n    "bufio"\n    "fmt"\n    "os"\n)\nfunc main() {\n    reader := bufio.NewReader(os.Stdin)\n    _ = reader\n    _ = fmt.Println\n    // your code here\n}\n',
}

conn = psycopg2.connect(os.getenv('DATABASE_URL'))
cur = conn.cursor()
cur.execute("SELECT problem_id, starter_code FROM charvak_coding_problems")
rows = cur.fetchall()
updated = 0
for pid, starter in rows:
    sc = starter or {}
    changed = False
    for lang, code in GENERIC_STARTERS.items():
        if lang not in sc:
            sc[lang] = code
            changed = True
    if changed:
        cur.execute("UPDATE charvak_coding_problems SET starter_code = %s WHERE problem_id = %s",
                    (json.dumps(sc), pid))
        updated += 1
conn.commit()
print(f"✅ Backfilled starter code for {updated} problems (with cpp, javascript, go)")
cur.close(); conn.close()
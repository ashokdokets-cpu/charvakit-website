import os, sys, json
sys.path.insert(0, os.getcwd())
from dotenv import load_dotenv
load_dotenv('.env.local', override=True)
import psycopg2

# 30 problems: easy (12), medium (12), hard (6)
# Each: (id, title, difficulty, category, tags, description, starter, test_cases, company_patterns)
PROBLEMS = [
    # ── EASY (12) ──
    ("CP-001", "Sum of Two Numbers", "easy", "basics", ["math"],
     "Read two integers from stdin (space-separated) and print their sum.",
     {"python": "a, b = map(int, input().split())\nprint(a + b)\n",
      "java": "import java.util.*;\npublic class Main {\n  public static void main(String[] a) {\n    Scanner s=new Scanner(System.in);\n    int x=s.nextInt(),y=s.nextInt();\n    System.out.println(x+y);\n  }\n}\n"},
     [{"input": "3 5\n", "expected_output": "8\n", "hidden": False},
      {"input": "10 20\n", "expected_output": "30\n", "hidden": True},
      {"input": "-5 5\n", "expected_output": "0\n", "hidden": True}],
     ["tcs_nqt", "wipro"]),

    ("CP-002", "Even or Odd", "easy", "basics", ["conditionals"],
     "Read one integer. Print 'Even' if even, else 'Odd'.",
     {"python": "n = int(input())\nprint('Even' if n%2==0 else 'Odd')\n"},
     [{"input": "4\n", "expected_output": "Even\n", "hidden": False},
      {"input": "7\n", "expected_output": "Odd\n", "hidden": True},
      {"input": "0\n", "expected_output": "Even\n", "hidden": True}],
     ["tcs_nqt"]),

    ("CP-003", "Factorial", "easy", "recursion", ["math"],
     "Read n and print n! (assume n >= 0, n <= 12).",
     {"python": "import math\nn = int(input())\nprint(math.factorial(n))\n"},
     [{"input": "5\n", "expected_output": "120\n", "hidden": False},
      {"input": "0\n", "expected_output": "1\n", "hidden": True},
      {"input": "10\n", "expected_output": "3628800\n", "hidden": True}],
     ["infosys", "wipro"]),

    ("CP-004", "Reverse a String", "easy", "strings", ["two-pointers"],
     "Read a string and print it reversed.",
     {"python": "s = input().strip()\nprint(s[::-1])\n"},
     [{"input": "hello\n", "expected_output": "olleh\n", "hidden": False},
      {"input": "abc\n", "expected_output": "cba\n", "hidden": True}],
     ["tcs_nqt", "cognizant"]),

    ("CP-005", "Count Vowels", "easy", "strings", ["counting"],
     "Read a string and print the count of vowels (a,e,i,o,u, case-insensitive).",
     {"python": "s=input().lower()\nprint(sum(1 for c in s if c in 'aeiou'))\n"},
     [{"input": "Hello World\n", "expected_output": "3\n", "hidden": False},
      {"input": "xyz\n", "expected_output": "0\n", "hidden": True},
      {"input": "AEIOU\n", "expected_output": "5\n", "hidden": True}],
     ["tcs_nqt"]),

    ("CP-006", "Maximum of Three", "easy", "basics", ["conditionals"],
     "Read 3 integers (space-separated). Print the maximum.",
     {"python": "a,b,c=map(int,input().split())\nprint(max(a,b,c))\n"},
     [{"input": "3 7 2\n", "expected_output": "7\n", "hidden": False},
      {"input": "-1 -5 -3\n", "expected_output": "-1\n", "hidden": True}],
     ["wipro"]),

    ("CP-007", "FizzBuzz", "easy", "basics", ["loops"],
     "Print numbers 1..n. Multiples of 3: 'Fizz', multiples of 5: 'Buzz', both: 'FizzBuzz'.",
     {"python": "n=int(input())\nfor i in range(1,n+1):\n    print('FizzBuzz' if i%15==0 else 'Fizz' if i%3==0 else 'Buzz' if i%5==0 else i)\n"},
     [{"input": "15\n", "expected_output": "1\n2\nFizz\n4\nBuzz\nFizz\n7\n8\nFizz\nBuzz\n11\nFizz\n13\n14\nFizzBuzz\n", "hidden": False}],
     ["tcs_nqt", "infosys"]),

    ("CP-008", "Palindrome Check", "easy", "strings", ["two-pointers"],
     "Read a string. Print 'YES' if palindrome, else 'NO'.",
     {"python": "s=input().strip()\nprint('YES' if s==s[::-1] else 'NO')\n"},
     [{"input": "racecar\n", "expected_output": "YES\n", "hidden": False},
      {"input": "hello\n", "expected_output": "NO\n", "hidden": True}],
     ["wipro", "cognizant"]),

    ("CP-009", "Sum of Array", "easy", "arrays", ["loops"],
     "Read n and n integers. Print their sum.",
     {"python": "n=int(input())\nprint(sum(map(int,input().split())))\n"},
     [{"input": "5\n1 2 3 4 5\n", "expected_output": "15\n", "hidden": False},
      {"input": "3\n-1 0 1\n", "expected_output": "0\n", "hidden": True}],
     ["tcs_nqt"]),

    ("CP-010", "Multiplication Table", "easy", "loops", ["loops"],
     "Read n. Print n*1 to n*10, each on a new line as 'n x i = result'.",
     {"python": "n=int(input())\nfor i in range(1,11):\n    print(f'{n} x {i} = {n*i}')\n"},
     [{"input": "3\n", "expected_output": "3 x 1 = 3\n3 x 2 = 6\n3 x 3 = 9\n3 x 4 = 12\n3 x 5 = 15\n3 x 6 = 18\n3 x 7 = 21\n3 x 8 = 24\n3 x 9 = 27\n3 x 10 = 30\n", "hidden": False}],
     ["wipro"]),

    ("CP-011", "Print Matrix", "easy", "arrays", ["2d-arrays"],
     "Read rows r, cols c, then r*c integers. Print the matrix row by row.",
     {"python": "r,c=map(int,input().split())\nv=list(map(int,input().split()))\nfor i in range(r):\n    print(' '.join(str(v[i*c+j]) for j in range(c)))\n"},
     [{"input": "2 3\n1 2 3 4 5 6\n", "expected_output": "1 2 3\n4 5 6\n", "hidden": False}],
     ["tcs_nqt"]),

    ("CP-012", "Largest Element", "easy", "arrays", ["arrays"],
     "Read n and n integers. Print the largest.",
     {"python": "n=int(input())\nprint(max(map(int,input().split())))\n"},
     [{"input": "5\n3 9 1 7 2\n", "expected_output": "9\n", "hidden": False}],
     ["wipro"]),

    # ── MEDIUM (12) ──
    ("CP-013", "Two Sum", "medium", "arrays", ["hashing", "two-sum"],
     "Read n and n integers, then target t. Print indices (space-separated) of two numbers summing to t, or -1.",
     {"python": "n=int(input())\na=list(map(int,input().split()))\nt=int(input())\nseen={}\nfor i,x in enumerate(a):\n    if t-x in seen:\n        print(seen[t-x],i);break\n    seen[x]=i\nelse:\n    print(-1)\n"},
     [{"input": "4\n2 7 11 15\n9\n", "expected_output": "0 1\n", "hidden": False},
      {"input": "3\n1 2 3\n100\n", "expected_output": "-1\n", "hidden": True}],
     ["infosys", "tcs_nqt"]),

    ("CP-014", "Valid Parentheses", "medium", "strings", ["stack"],
     "Read a string of (),{},[]. Print 'YES' if valid, else 'NO'.",
     {"python": "s=input().strip()\nst=[]\np={')':'(',']':'[','}':'{'}\nfor c in s:\n    if c in '([{':st.append(c)\n    elif not st or st.pop()!=p.get(c):print('NO');break\nelse:print('YES' if not st else 'NO')\n"},
     [{"input": "()[]{}\n", "expected_output": "YES\n", "hidden": False},
      {"input": "(]\n", "expected_output": "NO\n", "hidden": True}],
     ["tcs_nqt", "wipro"]),

    ("CP-015", "Fibonacci", "medium", "recursion", ["dp"],
     "Read n. Print the nth Fibonacci number (F(0)=0, F(1)=1).",
     {"python": "n=int(input())\na,b=0,1\nfor _ in range(n):a,b=b,a+b\nprint(a)\n"},
     [{"input": "10\n", "expected_output": "55\n", "hidden": False},
      {"input": "0\n", "expected_output": "0\n", "hidden": True}],
     ["infosys", "wipro"]),

    ("CP-016", "Anagram Check", "medium", "strings", ["hashing"],
     "Read two strings. Print 'YES' if anagrams, else 'NO'.",
     {"python": "a=input().strip();b=input().strip()\nprint('YES' if sorted(a)==sorted(b) else 'NO')\n"},
     [{"input": "listen\nsilent\n", "expected_output": "YES\n", "hidden": False},
      {"input": "abc\ndef\n", "expected_output": "NO\n", "hidden": True}],
     ["tcs_nqt", "cognizant"]),

    ("CP-017", "Binary Search", "medium", "searching", ["binary-search"],
     "Read n, sorted array of n ints, target t. Print index or -1.",
     {"python": "n=int(input())\na=list(map(int,input().split()))\nt=int(input())\nl,r=0,n-1\nwhile l<=r:\n    m=(l+r)//2\n    if a[m]==t:print(m);break\n    elif a[m]<t:l=m+1\n    else:r=m-1\nelse:print(-1)\n"},
     [{"input": "5\n1 3 5 7 9\n5\n", "expected_output": "2\n", "hidden": False}],
     ["infosys"]),

    ("CP-018", "Longest Substring Without Repeating", "medium", "strings", ["sliding-window"],
     "Read a string. Print length of longest substring without repeating characters.",
     {"python": "s=input().strip()\nseen={};l=ans=0\nfor i,c in enumerate(s):\n    if c in seen and seen[c]>=l:l=seen[c]+1\n    seen[c]=i\n    ans=max(ans,i-l+1)\nprint(ans)\n"},
     [{"input": "abcabcbb\n", "expected_output": "3\n", "hidden": False},
      {"input": "bbbb\n", "expected_output": "1\n", "hidden": True}],
     ["tcs_nqt"]),

    ("CP-019", "Merge Two Sorted Arrays", "medium", "arrays", ["two-pointers"],
     "Read n1, arr1, n2, arr2. Print merged sorted array.",
     {"python": "n1=int(input());a=list(map(int,input().split()))\nn2=int(input());b=list(map(int,input().split()))\nprint(' '.join(map(str,sorted(a+b))))\n"},
     [{"input": "3\n1 3 5\n3\n2 4 6\n", "expected_output": "1 2 3 4 5 6\n", "hidden": False}],
     ["wipro"]),

    ("CP-020", "First Non-Repeating Char", "medium", "strings", ["hashing"],
     "Read a string. Print the first non-repeating character, or '-1'.",
     {"python": "s=input().strip()\nfrom collections import Counter\nc=Counter(s)\nfor x in s:\n    if c[x]==1:print(x);break\nelse:print(-1)\n"},
     [{"input": "aabbc\n", "expected_output": "c\n", "hidden": False},
      {"input": "aabbcc\n", "expected_output": "-1\n", "hidden": True}],
     ["tcs_nqt"]),

    ("CP-021", "Remove Duplicates", "medium", "arrays", ["two-pointers"],
     "Read n and n ints. Print unique values in original order, space-separated.",
     {"python": "n=int(input())\na=list(map(int,input().split()))\nseen=set();out=[]\nfor x in a:\n    if x not in seen:seen.add(x);out.append(x)\nprint(' '.join(map(str,out)))\n"},
     [{"input": "5\n1 2 2 3 1\n", "expected_output": "1 2 3\n", "hidden": False}],
     ["wipro"]),

    ("CP-022", "Count Pairs with Sum", "medium", "arrays", ["hashing"],
     "Read n, n ints, and target t. Print count of pairs summing to t.",
     {"python": "n=int(input());a=list(map(int,input().split()));t=int(input())\nc={};ans=0\nfor x in a:\n    ans+=c.get(t-x,0);c[x]=c.get(x,0)+1\nprint(ans)\n"},
     [{"input": "4\n1 2 3 4\n5\n", "expected_output": "2\n", "hidden": False}],
     ["infosys"]),

    ("CP-023", "GCD", "medium", "math", ["math"],
     "Read two integers. Print their GCD.",
     {"python": "import math\na,b=map(int,input().split())\nprint(math.gcd(a,b))\n"},
     [{"input": "12 18\n", "expected_output": "6\n", "hidden": False},
      {"input": "7 13\n", "expected_output": "1\n", "hidden": True}],
     ["wipro"]),

    ("CP-024", "Rotate Array by K", "medium", "arrays", ["arrays"],
     "Read n, array, k. Right-rotate by k.",
     {"python": "n=int(input());a=list(map(int,input().split()));k=int(input())\nk%=n\nprint(' '.join(map(str,a[-k:]+a[:-k] if k else a)))\n"},
     [{"input": "5\n1 2 3 4 5\n2\n", "expected_output": "4 5 1 2 3\n", "hidden": False}],
     ["tcs_nqt"]),

    # ── HARD (6) ──
    ("CP-025", "Longest Palindromic Substring", "hard", "strings", ["dp"],
     "Read a string. Print the longest palindromic substring.",
     {"python": "s=input().strip()\nn=len(s);st=0;mx=1\nfor i in range(n):\n    for l,r in [(i,i),(i,i+1)]:\n        while l>=0 and r<n and s[l]==s[r]:\n            if r-l+1>mx:mx=r-l+1;st=l\n            l-=1;r+=1\nprint(s[st:st+mx])\n"},
     [{"input": "babad\n", "expected_output": "bab\n", "hidden": False},
      {"input": "cbbd\n", "expected_output": "bb\n", "hidden": True}],
     ["tcs_nqt"]),

    ("CP-026", "N-Queens Count", "hard", "backtracking", ["backtracking"],
     "Read n. Print number of ways to place n queens on n x n board.",
     {"python": "n=int(input())\ndef solve(r,cols,d1,d2):\n    if r==n:return 1\n    c=0\n    for col in range(n):\n        if col in cols or r-col in d1 or r+col in d2:continue\n        cols.add(col);d1.add(r-col);d2.add(r+col)\n        c+=solve(r+1,cols,d1,d2)\n        cols.remove(col);d1.remove(r-col);d2.remove(r+col)\n    return c\nprint(solve(0,set(),set(),set()))\n"},
     [{"input": "4\n", "expected_output": "2\n", "hidden": False},
      {"input": "1\n", "expected_output": "1\n", "hidden": True}],
     ["infosys"]),

    ("CP-027", "Edit Distance", "hard", "dp", ["dp"],
     "Read two strings. Print min edit distance.",
     {"python": "a=input().strip();b=input().strip()\nm,n=len(a),len(b)\ndp=[[0]*(n+1) for _ in range(m+1)]\nfor i in range(m+1):dp[i][0]=i\nfor j in range(n+1):dp[0][j]=j\nfor i in range(1,m+1):\n    for j in range(1,n+1):\n        if a[i-1]==b[j-1]:dp[i][j]=dp[i-1][j-1]\n        else:dp[i][j]=1+min(dp[i-1][j],dp[i][j-1],dp[i-1][j-1])\nprint(dp[m][n])\n"},
     [{"input": "horse\nros\n", "expected_output": "3\n", "hidden": False}],
     ["tcs_nqt"]),

    ("CP-028", "Kth Largest Element", "hard", "sorting", ["heap"],
     "Read n, n ints, k. Print kth largest.",
     {"python": "import heapq\nn=int(input());a=list(map(int,input().split()));k=int(input())\nprint(heapq.nlargest(k,a)[-1])\n"},
     [{"input": "5\n3 1 4 1 5\n2\n", "expected_output": "4\n", "hidden": False}],
     ["wipro"]),

    ("CP-029", "Word Break", "hard", "dp", ["dp"],
     "Read string s, then n, then n dict words. Print 'YES' if s can be segmented, else 'NO'.",
     {"python": "s=input().strip();n=int(input());w=set(input().split())\ndp=[False]*(len(s)+1);dp[0]=True\nfor i in range(1,len(s)+1):\n    for j in range(i):\n        if dp[j] and s[j:i] in w:dp[i]=True;break\nprint('YES' if dp[len(s)] else 'NO')\n"},
     [{"input": "leetcode\n2\nleet code\n", "expected_output": "YES\n", "hidden": False}],
     ["infosys"]),

    ("CP-030", "Maximum Subarray Sum", "hard", "dp", ["kadane"],
     "Read n and n ints. Print max subarray sum.",
     {"python": "n=int(input());a=list(map(int,input().split()))\nbest=cur=a[0]\nfor x in a[1:]:\n    cur=max(x,cur+x);best=max(best,cur)\nprint(best)\n"},
     [{"input": "9\n-2 1 -3 4 -1 2 1 -5 4\n", "expected_output": "6\n", "hidden": False}],
     ["tcs_nqt", "infosys"]),
]

conn = psycopg2.connect(os.getenv('DATABASE_URL'))
cur = conn.cursor()
inserted = 0
for p in PROBLEMS:
    pid, title, diff, cat, tags, desc, starter, tests, patterns = p
    cur.execute("""
        INSERT INTO charvak_coding_problems
        (problem_id, title, difficulty, category, tags, description,
         starter_code, test_cases, company_patterns, is_active)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,TRUE)
        ON CONFLICT (problem_id) DO NOTHING
    """, (pid, title, diff, cat, json.dumps(tags), desc,
          json.dumps(starter), json.dumps(tests), json.dumps(patterns)))
    if cur.rowcount > 0:
        inserted += 1
conn.commit()
cur.execute("SELECT COUNT(*) FROM charvak_coding_problems")
total = cur.fetchone()[0]
print(f"✅ Inserted {inserted} problems (total in DB: {total})")
cur.close(); conn.close()
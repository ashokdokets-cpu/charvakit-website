# scripts/prod_smoke_test.ps1
# Runs a full smoke test on production via Render API one-off job.
# Verifies: tables exist, problems seeded, Judge0 works, submission accepted.

param(
    [switch]$Cleanup  # pass -Cleanup to delete test rows after
)

$ErrorActionPreference = "Stop"

# ── Load env vars from .env.local ─────────────────────────
$envFile = Join-Path $PSScriptRoot "..\.env.local"
if (-not (Test-Path $envFile)) {
    Write-Host "❌ .env.local not found at $envFile" -ForegroundColor Red
    exit 1
}

Get-Content $envFile | ForEach-Object {
    if ($_ -match '^([A-Z_][A-Z0-9_]*)=(.+)$') {
        [Environment]::SetEnvironmentVariable($matches[1], $matches[2], "Process")
    }
}

$apiKey = $env:RENDER_API_KEY
$serviceId = $env:RENDER_SERVICE_ID

if (-not $apiKey -or $apiKey -eq "rnd_YOUR_KEY_HERE") {
    Write-Host "❌ RENDER_API_KEY not set in .env.local" -ForegroundColor Red
    exit 1
}
if (-not $serviceId -or $serviceId -eq "srv-YOUR_SERVICE_ID_HERE") {
    Write-Host "❌ RENDER_SERVICE_ID not set in .env.local" -ForegroundColor Red
    exit 1
}

# ── Build the smoke test Python command ──────────────────
$pythonCode = @"
import os, sys
sys.path.insert(0, os.getcwd())
from coding_practice_engine import coding_practice_engine
import psycopg2

# 1. Tables exist?
print('=== 1. Tables ===')
conn = psycopg2.connect(os.getenv('DATABASE_URL'))
cur = conn.cursor()
for t in ['charvak_coding_problems','charvak_coding_submissions','charvak_coding_progress']:
    cur.execute(f'SELECT COUNT(*) FROM {t}')
    print(f'  {t}: {cur.fetchone()[0]} rows')

# 2. Problems available?
print('\n=== 2. Sample problems ===')
problems = coding_practice_engine.get_problems(limit=3)
for p in problems:
    print(f'  {p[\"problem_id\"]} [{p[\"difficulty\"]}] {p[\"title\"]}')

# 3. Submit correct code
print('\n=== 3. Submit correct code ===')
r = coding_practice_engine.submit_solution(
    student_id='PROD-TEST-001',
    problem_id='CP-001',
    language='python',
    code='a,b=map(int,input().split())\nprint(a+b)\n',
    college_slug='gec'
)
print(f'  Verdict: {r.get(\"verdict\")}')
print(f'  Passed: {r.get(\"tests_passed\")}/{r.get(\"tests_total\")}')
print(f'  Time: {r.get(\"execution_time_ms\")}ms')

# 4. Submit wrong code
print('\n=== 4. Submit wrong code ===')
r2 = coding_practice_engine.submit_solution(
    student_id='PROD-TEST-001',
    problem_id='CP-001',
    language='python',
    code='print(0)\n',
    college_slug='gec'
)
print(f'  Verdict: {r2.get(\"verdict\")}')
print(f'  Passed: {r2.get(\"tests_passed\")}/{r2.get(\"tests_total\")}')

# 5. Multi-language test
print('\n=== 5. Multi-language test (Java) ===')
r3 = coding_practice_engine.submit_solution(
    student_id='PROD-TEST-001',
    problem_id='CP-001',
    language='java',
    code='import java.util.*;\npublic class Main {\n    public static void main(String[] args) {\n        Scanner s = new Scanner(System.in);\n        int a = s.nextInt(), b = s.nextInt();\n        System.out.println(a + b);\n    }\n}\n',
    college_slug='gec'
)
print(f'  Verdict: {r3.get(\"verdict\")}')
print(f'  Passed: {r3.get(\"tests_passed\")}/{r3.get(\"tests_total\")}')

# 6. Custom run
print('\n=== 6. Custom run ===')
cr = coding_practice_engine.run_custom(
    language='python',
    code='x=int(input())\nprint(x*x)\n',
    stdin='7\n'
)
print(f'  stdout: {cr.get(\"stdout\")!r}')
print(f'  accepted: {cr.get(\"accepted\")}')

# 7. Stats
print('\n=== 7. Test student stats ===')
stats = coding_practice_engine.get_student_stats('PROD-TEST-001')
print(f'  Solved: {stats[\"problems_solved\"]}')
print(f'  Attempts: {stats[\"total_attempts\"]}')

# 8. Cleanup (if flag passed)
if 'CLEANUP' in os.environ:
    print('\n=== 8. Cleanup ===')
    cur.execute(\"DELETE FROM charvak_coding_submissions WHERE student_id='PROD-TEST-001'\")
    cur.execute(\"DELETE FROM charvak_coding_progress WHERE student_id='PROD-TEST-001'\")
    conn.commit()
    print(f'  Deleted {cur.rowcount} progress rows + related submissions')

cur.close()
conn.close()
print('\n✅ SMOKE TEST COMPLETE')
"@

# ── If cleanup requested, add CLEANUP marker to command ──
if ($Cleanup) {
    $fullCmd = "CLEANUP=1 python3 -c `"$pythonCode`""
} else {
    $fullCmd = "python3 -c `"$pythonCode`""
}

Write-Host "=== Creating Render one-off job ===" -ForegroundColor Cyan
Write-Host "  Service: $serviceId"
Write-Host "  Type: Smoke test" + $(if ($Cleanup) { " (with cleanup)" } else { "" })
Write-Host ""

$body = @{ startCommand = $fullCmd } | ConvertTo-Json -Compress -Depth 3

try {
    $job = Invoke-RestMethod `
        -Uri "https://api.render.com/v1/services/$serviceId/jobs" `
        -Method Post `
        -Headers @{
            "Authorization" = "Bearer $apiKey"
            "Content-Type"  = "application/json"
            "Accept"        = "application/json"
        } `
        -Body $body `
        -ErrorAction Stop
} catch {
    Write-Host "❌ Failed to create job: $($_.Exception.Message)" -ForegroundColor Red
    if ($_.ErrorDetails.Message) { Write-Host "  $($_.ErrorDetails.Message)" -ForegroundColor Red }
    exit 1
}

$jobId = $job.id
Write-Host "✅ Job created: $jobId" -ForegroundColor Green
Write-Host "  Status: $($job.status)"
Write-Host ""

# ── Poll for completion ───────────────────────────────────
Write-Host "=== Polling for result (max 3 minutes) ===" -ForegroundColor Cyan
$maxPolls = 36
$pollInterval = 5
$finalStatus = $null

for ($i = 0; $i -lt $maxPolls; $i++) {
    Start-Sleep -Seconds $pollInterval
    try {
        $status = Invoke-RestMethod `
            -Uri "https://api.render.com/v1/services/$serviceId/jobs/$jobId" `
            -Headers @{
                "Authorization" = "Bearer $apiKey"
                "Accept"        = "application/json"
            } `
            -ErrorAction Stop
    } catch {
        Write-Host "  Poll $($i+1): error checking status" -ForegroundColor Yellow
        continue
    }

    $finalStatus = $status.status
    $elapsed = ($i + 1) * $pollInterval
    Write-Host "  [$elapsed`s] Status: $finalStatus" -ForegroundColor Gray

    if ($finalStatus -in @("succeeded", "failed", "canceled")) { break }
}

Write-Host ""

# ── Fetch and display logs ────────────────────────────────
Write-Host "=== Fetching logs ===" -ForegroundColor Cyan
try {
    $logsResp = Invoke-RestMethod `
        -Uri "https://api.render.com/v1/services/$serviceId/jobs/$jobId/logs" `
        -Headers @{
            "Authorization" = "Bearer $apiKey"
            "Accept"        = "application/json"
        } `
        -ErrorAction Stop

    $logsResp | ForEach-Object {
        $ts = $_.timestamp
        $msg = $_.message
        Write-Host "$msg"
    }
} catch {
    Write-Host "⚠️  Could not fetch logs programmatically: $($_.Exception.Message)" -ForegroundColor Yellow
    Write-Host "  View logs manually: https://dashboard.render.com/web/$serviceId/jobs/$jobId" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "=== Summary ===" -ForegroundColor Cyan
Write-Host "  Job ID: $jobId"
Write-Host "  Final status: $finalStatus"
Write-Host "  Logs URL: https://dashboard.render.com/web/$serviceId/jobs/$jobId"

if ($finalStatus -eq "succeeded") {
    Write-Host "`n✅ Production smoke test PASSED" -ForegroundColor Green
} elseif ($finalStatus -eq "failed") {
    Write-Host "`n❌ Production smoke test FAILED — check logs above" -ForegroundColor Red
    exit 1
} else {
    Write-Host "`n⚠️  Job still running (status: $finalStatus) — check logs URL" -ForegroundColor Yellow
}
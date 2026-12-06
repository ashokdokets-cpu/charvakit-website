# scripts/verify_prod_cleanup.ps1
param([switch]$Inspect)

$envFile = Join-Path $PSScriptRoot "..\.env.local"
Get-Content $envFile | ForEach-Object {
    if ($_ -match '^([A-Z_][A-Z0-9_]*)=(.+)$') {
        [Environment]::SetEnvironmentVariable($matches[1], $matches[2], "Process")
    }
}
$apiKey = $env:RENDER_API_KEY
$serviceId = $env:RENDER_SERVICE_ID

$cmd = @"
import os, psycopg2
conn = psycopg2.connect(os.getenv('DATABASE_URL'))
cur = conn.cursor()
cur.execute('SELECT COUNT(*) FROM charvak_coding_problems')
print(f'Problems: {cur.fetchone()[0]}')
cur.execute('SELECT COUNT(*) FROM charvak_coding_submissions')
print(f'Submissions: {cur.fetchone()[0]}')
cur.execute(\"SELECT COUNT(*) FROM charvak_coding_submissions WHERE student_id='PROD-TEST-001'\")
leftover = cur.fetchone()[0]
print(f'Leftover PROD-TEST-001 submissions: {leftover}')
cur.execute('SELECT COUNT(*) FROM charvak_coding_progress')
print(f'Progress rows: {cur.fetchone()[0]}')
cur.close(); conn.close()
if leftover == 0:
    print('CLEANUP_VERIFIED: 0 test rows remaining')
else:
    print(f'CLEANUP_INCOMPLETE: {leftover} test rows remain')
"@

$body = @{ startCommand = "python3 -c `"$cmd`"" } | ConvertTo-Json -Compress -Depth 3

$job = Invoke-RestMethod `
    -Uri "https://api.render.com/v1/services/$serviceId/jobs" `
    -Method Post `
    -Headers @{ "Authorization" = "Bearer $apiKey"; "Content-Type" = "application/json"; "Accept" = "application/json" } `
    -Body $body

Write-Host "Job: $($job.id)" -ForegroundColor Cyan
Write-Host "Waiting for completion..." -ForegroundColor Gray

for ($i = 0; $i -lt 36; $i++) {
    Start-Sleep -Seconds 5
    $s = Invoke-RestMethod `
        -Uri "https://api.render.com/v1/services/$serviceId/jobs/$($job.id)" `
        -Headers @{ "Authorization" = "Bearer $apiKey"; "Accept" = "application/json" }
    Write-Host "  [$((($i+1)*5))s] $($s.status)" -ForegroundColor Gray
    if ($s.status -in @("succeeded","failed","canceled")) { break }
}

Write-Host "`n=== Final status: $($s.status) ===" -ForegroundColor Cyan
Write-Host "Logs URL: https://dashboard.render.com/web/$serviceId/jobs/$($job.id)" -ForegroundColor Yellow
Write-Host "`nOpen the logs URL in browser to see the actual counts."
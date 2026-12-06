# Load env vars
Get-Content (Join-Path $PSScriptRoot "..\.env.local") | ForEach-Object {
    if ($_ -match '^([A-Z_][A-Z0-9_]*)=(.+)$') {
        [Environment]::SetEnvironmentVariable($matches[1], $matches[2], "Process")
    }
}
$apiKey = $env:RENDER_API_KEY
$serviceId = $env:RENDER_SERVICE_ID

# Simple check — just DB counts, no engine imports
$cmd = @"
import os
import psycopg2
conn = psycopg2.connect(os.getenv('DATABASE_URL'), connect_timeout=10)
cur = conn.cursor()
cur.execute('SELECT COUNT(*) FROM charvak_coding_problems')
print(f'problems={cur.fetchone()[0]}')
cur.execute('SELECT COUNT(*) FROM charvak_coding_submissions')
print(f'submissions={cur.fetchone()[0]}')
cur.close()
conn.close()
print('DONE')
"@

$body = @{ startCommand = "python3 -c `"$cmd`"" } | ConvertTo-Json -Compress -Depth 3

$job = Invoke-RestMethod `
    -Uri "https://api.render.com/v1/services/$serviceId/jobs" `
    -Method Post `
    -Headers @{ "Authorization" = "Bearer $apiKey"; "Content-Type" = "application/json"; "Accept" = "application/json" } `
    -Body $body

Write-Host "Simple check job: $($job.id)" -ForegroundColor Cyan
Write-Host "Logs URL: https://dashboard.render.com/web/$serviceId/jobs/$($job.id)" -ForegroundColor Yellow
Write-Host ""

# Poll for 2 min
for ($i = 0; $i -lt 24; $i++) {
    Start-Sleep -Seconds 5
    $s = Invoke-RestMethod `
        -Uri "https://api.render.com/v1/services/$serviceId/jobs/$($job.id)" `
        -Headers @{ "Authorization" = "Bearer $apiKey"; "Accept" = "application/json" }
    Write-Host "  [$((($i+1)*5))s] $($s.status)" -ForegroundColor Gray
    if ($s.status -in @("succeeded","failed","canceled")) { break }
}
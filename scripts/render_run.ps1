# scripts/render_run.ps1
# Usage: .\scripts\render_run.ps1 "python3 scripts/something.py"
param(
    [Parameter(Mandatory=$true)]
    [string]$Command
)

Get-Content "$PSScriptRoot\..\.env.local" | ForEach-Object {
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
if (-not $serviceId -or $serviceId -eq "srv_YOUR_SERVICE_ID_HERE") {
    Write-Host "❌ RENDER_SERVICE_ID not set in .env.local" -ForegroundColor Red
    exit 1
}

Write-Host "=== Creating one-off job on Render ===" -ForegroundColor Cyan
Write-Host "  Service: $serviceId"
Write-Host "  Command: $Command"
Write-Host ""

$body = @{ startCommand = $Command } | ConvertTo-Json -Compress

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

    Write-Host "✅ Job created: $($job.id)" -ForegroundColor Green
    Write-Host "  Logs: https://dashboard.render.com/web/$serviceId/jobs/$($job.id)"
    Write-Host ""
    Write-Host "⏳ Polling for completion (max 2 min)..." -ForegroundColor Yellow

    $finalStatus = $null
    for ($i = 0; $i -lt 24; $i++) {
        Start-Sleep -Seconds 5
        $s = Invoke-RestMethod `
            -Uri "https://api.render.com/v1/services/$serviceId/jobs/$($job.id)" `
            -Headers @{ "Authorization" = "Bearer $apiKey"; "Accept" = "application/json" }
        Write-Host "  [$((($i+1)*5))s] $($s.status)" -ForegroundColor Gray
        if ($s.status -in @("succeeded","failed","canceled")) {
            $finalStatus = $s.status
            break
        }
    }

    Write-Host ""
    if ($finalStatus -eq "succeeded") {
        Write-Host "✅ JOB SUCCEEDED" -ForegroundColor Green
        Write-Host "  Open logs: https://dashboard.render.com/web/$serviceId/jobs/$($job.id)"
        Write-Host "  (Check the logs to see if the script printed success)"
    } elseif ($finalStatus -eq "failed") {
        Write-Host "❌ JOB FAILED — check logs: https://dashboard.render.com/web/$serviceId/jobs/$($job.id)" -ForegroundColor Red
    } else {
        Write-Host "⏳ Still running after 2 min — check logs manually" -ForegroundColor Yellow
    }
} catch {
    Write-Host "❌ Failed to create job: $($_.Exception.Message)" -ForegroundColor Red
    if ($_.ErrorDetails.Message) { Write-Host "  $($_.ErrorDetails.Message)" -ForegroundColor Red }
    exit 1
}
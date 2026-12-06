# Load env vars
Get-Content (Join-Path $PSScriptRoot "..\.env.local") | ForEach-Object {
    if ($_ -match '^([A-Z_][A-Z0-9_]*)=(.+)$') {
        [Environment]::SetEnvironmentVariable($matches[1], $matches[2], "Process")
    }
}

$apiKey = $env:RENDER_API_KEY
$serviceId = $env:RENDER_SERVICE_ID
$jobId = "job-dc905759el5s739fu530"  # from the previous run

$status = Invoke-RestMethod `
    -Uri "https://api.render.com/v1/services/$serviceId/jobs/$jobId" `
    -Headers @{ "Authorization" = "Bearer $apiKey"; "Accept" = "application/json" }

Write-Host "Job status: $($status.status)" -ForegroundColor Cyan
Write-Host "Finished at: $($status.finishedAt)" -ForegroundColor Cyan
Write-Host "Started at:  $($status.startedAt)" -ForegroundColor Cyan
Write-Host "Logs URL:    https://dashboard.render.com/web/$serviceId/jobs/$jobId" -ForegroundColor Yellow
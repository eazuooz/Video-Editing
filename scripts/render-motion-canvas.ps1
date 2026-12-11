# Opens the Motion Canvas editor. Use the "Render" tab in the browser UI
# to export video/frames into shared/output/motion-canvas.
# Usage: powershell -NoProfile -ExecutionPolicy Bypass -File ./scripts/render-motion-canvas.ps1

param(
    [string]$Project = 'motion-canvas',
    [string]$Version = 'development'
)
Set-Location "$PSScriptRoot/../motion-canvas"
& "$PSScriptRoot/Invoke-ProductionJob.ps1" -Project $Project -Version $Version -Command npm.cmd -ArgumentList @('start')
exit $LASTEXITCODE

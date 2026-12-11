# Renders either a named project's Manim file or every legacy scene.
# Usage:
#   powershell -NoProfile -ExecutionPolicy Bypass -File ./scripts/render-manim.ps1 -Project camera-shake
#   powershell -NoProfile -ExecutionPolicy Bypass -File ./scripts/render-manim.ps1 -Quality ql

param(
    [ValidateSet("ql", "qm", "qh", "qk")]
    [string]$Quality = "qh",
    [ValidatePattern('^[a-z0-9]+(?:-[a-z0-9]+)*$')]
    [string]$Project = "",
    [string]$Version = "development"
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$manimRoot = [System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot "../manim"))
Set-Location $manimRoot

if (-not [string]::IsNullOrWhiteSpace($Project)) {
    $sceneFile = Join-Path $manimRoot "projects/$Project/scene.py"
    if (-not (Test-Path -LiteralPath $sceneFile -PathType Leaf)) {
        throw "Manim project not found: $sceneFile"
    }

    $mediaDir = Join-Path $manimRoot "../shared/output/manim/$Project"
    & "$PSScriptRoot/Invoke-ProductionJob.ps1" -Project $Project -Version $Version -Command manim -ArgumentList @('render', "-$Quality", '--media_dir', $mediaDir, $sceneFile)
    exit $LASTEXITCODE
}

Get-ChildItem -LiteralPath (Join-Path $manimRoot "scenes") -Filter "*.py" | ForEach-Object {
    & "$PSScriptRoot/Invoke-ProductionJob.ps1" -Project 'manim-legacy' -Version $Version -Command manim -ArgumentList @('render', "-$Quality", $_.FullName)
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}

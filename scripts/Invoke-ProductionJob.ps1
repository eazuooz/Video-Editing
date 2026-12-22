# New production jobs only. Existing resource/ownership guards must pass first.
# Call with an argument array; never construct a shell command string.
[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)][string]$Project,
    [Parameter(Mandatory = $true)][string]$Version,
    [Parameter(Mandatory = $true)][string]$Command,
    [string[]]$ArgumentList = @(),
    [ValidateSet('General', 'Unity')][string]$Engine = 'General'
)
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$executable = Get-Command -Name $Command -CommandType Application,ExternalScript -ErrorAction Stop | Select-Object -First 1
$helper = Join-Path $PSScriptRoot 'production-storage.cjs'
$settingsText = & node $helper --job $Project $Version
if ($LASTEXITCODE -ne 0) { throw 'Production storage validation failed. C-drive fallback is disabled.' }
$settings = ($settingsText -join "`n") | ConvertFrom-Json
$childArguments = @($ArgumentList)
if ($Engine -eq 'Unity') {
    if ($childArguments | Where-Object { $_ -match '^-giCustomCacheLocation(?:=|$)' }) {
        throw 'The launcher owns -giCustomCacheLocation; remove the duplicate override.'
    }
    $childArguments += @('-giCustomCacheLocation', [string]$settings.unityGiCache)
}
foreach ($directory in $settings.directories) {
    [System.IO.Directory]::CreateDirectory([string]$directory) | Out-Null
}
# Recheck physical paths after creation, rejecting junctions to C or other drives.
& node $helper @($settings.directories) | Out-Null
if ($LASTEXITCODE -ne 0) { throw 'Created storage path does not resolve to a production drive (E or D).' }
$previous = @{}
$jobExitCode = 1
try {
    foreach ($property in $settings.environment.PSObject.Properties) {
        $previous[$property.Name] = [Environment]::GetEnvironmentVariable($property.Name, 'Process')
        [Environment]::SetEnvironmentVariable($property.Name, [string]$property.Value, 'Process')
    }
    & $executable.Source @childArguments
    $jobExitCode = $LASTEXITCODE
}
finally {
    foreach ($name in $previous.Keys) {
        if ($null -eq $previous[$name]) {
            Remove-Item -LiteralPath ('Env:' + $name) -ErrorAction SilentlyContinue
        }
        else {
            [Environment]::SetEnvironmentVariable($name, $previous[$name], 'Process')
        }
    }
}
exit $jobExitCode

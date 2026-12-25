# usage: voice.ps1 -Code B01 -Slug be01 [-Ahead]
# Records one Sakurai episode's voice, then prints the machine read-back and a dry run of the caption timing.
# Before asking for the GPU it leaves the card free for a moment, so the Shorts session's waiting voice job
# (it polls every 5 s for "no lease") can go first; while a lease of another project exists it waits.
param([Parameter(Mandatory)][string]$Code, [switch]$Ahead)
Set-Location D:\Github\VideoEditing
$ErrorActionPreference = 'Continue'
$py = './qwen3-tts/.venv/Scripts/python.exe'
$lease = 'shared/output/GPU_HANDOFF.json'
# a lease whose process has ended no longer counts (the shared guard treats it the same way)
function Get-LeaseProject {
    if (-not (Test-Path $lease)) { return $null }
    try { $held = Get-Content $lease -Raw | ConvertFrom-Json } catch { return 'unreadable' }
    if ($held.coordinator.pid -and -not (Get-Process -Id $held.coordinator.pid -ErrorAction SilentlyContinue)) { return $null }
    $held.project
}
$pre = @('-B','-X','utf8','-u','production/batches/sakurai-258/prepare_voice.py')
if ($Ahead) { $pre += @('--ahead', $Code) }
$line = (& ./scripts/Invoke-ProductionJob.ps1 -Project sakurai-258 -Version quality-20261220 -Command $py -ArgumentList $pre | Where-Object { $_ -match "^$Code [0-9a-f]{64}" } | Select-Object -First 1)
$line
$identity = ($line -split ' ')[1]
if (-not $identity -or $identity.Length -ne 64) { 'no identity'; exit 1 }
$manifest = ($line -split ' ', 3)[2]
$slug = Split-Path (Split-Path (Split-Path $manifest -Parent) -Parent) -Leaf
$take = "local/$slug/" + $identity.Substring(0, 16)
# own earlier job first, then a lease-free pause, then any other project's job
$n = 0; while ((Get-LeaseProject) -like 'sakurai-*' -and $n -lt 360) { Start-Sleep -Seconds 5; $n++ }
$quiet = 0; $total = 0
while ($total -lt 1500) {
    $p = Get-LeaseProject
    if ($p) { $quiet = 0 } else { $quiet += 5 }
    if ($quiet -ge 25) { break }
    Start-Sleep -Seconds 5; $total += 5
}
# the read-back of the job before this one still uses the card for about a minute after its lease ends;
# prepare_voice would read that as "busy" and choose the CPU, so wait until the card is really idle
$calm = 0; $total = 0
while ($total -lt 900 -and $calm -lt 3) {
    $r = (nvidia-smi --query-gpu=utilization.gpu,memory.free --format=csv,noheader,nounits) -split ','
    if ((Get-LeaseProject) -or [int]$r[0] -ge 12 -or [int]$r[1] -lt 9000) { $calm = 0 } else { $calm++ }
    Start-Sleep -Seconds 5; $total += 5
}
"starting $Code voice $(Get-Date -Format HH:mm:ss) calm=$calm"
& ./scripts/Invoke-ProductionJob.ps1 -Project sakurai-258 -Version quality-20261220 -Command $py -ArgumentList ($pre + @('--after-design', $identity))
"voice exit $LASTEXITCODE"
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $py -B -X utf8 production/batches/sakurai-258/hear.py --work $take
& ./scripts/Invoke-ProductionJob.ps1 -Project sakurai-258 -Version quality-20261220 -Command $py -ArgumentList @('-u','-B','-X','utf8','production/batches/sakurai-258/cue_clock.py','--code',$Code,'--work',('E:\Github\VideoEditing\production\batches\sakurai-258\' + $take.Replace('/','\')),'--check') | Select-Object -Last 8
"take $take identity $identity"

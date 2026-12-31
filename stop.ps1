$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
if (!(Test-Path data/instance)) {Write-Host 'Geen door Mateory gestarte server.';return}
$id=[guid](Get-Content data/instance -Raw)
New-Item -ItemType File -Path "data/$id.stop" -Force | Out-Null
for ($i=0; $i -lt 80; $i++) {
    Start-Sleep -Milliseconds 250
    if (!(Test-Path data/instance)) {Write-Host 'Mateory gestopt.';return}
}
throw 'Geen bevestiging van afsluiten. Controleer data/server.log.'
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
New-Item -ItemType Directory -Force data | Out-Null
if (!(Test-Path .venv/Scripts/python.exe)) {
    python -m venv .venv
    if ($LASTEXITCODE) {throw 'Installeer Python 3.13 met pip.'}
}
$python = '.venv/Scripts/python.exe'
& $python -m pip install --disable-pip-version-check -r requirements.txt -c requirements.lock
if ($LASTEXITCODE) {throw 'Installatie Python-pakketten mislukt.'}
& $python -c "from src.api import app; from src.analysis import engine_path; print(engine_path())"
if ($LASTEXITCODE) { & ./install-engine.ps1 }
npm.cmd --prefix web ci --no-fund --no-audit
if ($LASTEXITCODE) {throw 'Controleer Node 24, npm en je internetverbinding.'}
npm.cmd --prefix web run build
if ($LASTEXITCODE) {throw 'Frontendbuild mislukt.'}
Write-Host 'Mateory Chess is klaar om te starten.'
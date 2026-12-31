param([switch]$NoBrowser)
$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
$url='http://127.0.0.1:8765'
function Test-Mateory {
    try {
        $health = Invoke-RestMethod "$url/api/health" -TimeoutSec 2
        return ($health.ok -and (Invoke-WebRequest $url -UseBasicParsing -TimeoutSec 2).Content.Contains('<title>Mateory Chess</title>'))
    } catch {return $false}
}
if (!(Test-Mateory)) {
    $python='.venv/Scripts/python.exe'
    $ready=(Test-Path $python) -and (Test-Path web/dist/index.html)
    if ($ready) {
        & $python -c "from src.api import app; from src.analysis import engine_path; print(engine_path())"
        $ready=($LASTEXITCODE -eq 0)
    }
    if (!$ready) { & ./setup.ps1 }
    & $python -c "from src.api import app; from src.analysis import session; s=session(); e=s.__enter__(); print(e.id['name']); s.__exit__(None,None,None)"
    if ($LASTEXITCODE) {throw 'Controleer Stockfish en .env of voer setup.ps1 uit.'}
    $process=Start-Process -FilePath $python -ArgumentList '-m','src.serve' -WorkingDirectory $PSScriptRoot -WindowStyle Hidden -PassThru -RedirectStandardOutput data/start.log -RedirectStandardError data/server.log
    for ($i=0; $i -lt 25; $i++) {
        Start-Sleep -Milliseconds 400
        if (Test-Mateory) {break}
        if ($process.HasExited) {break}
    }
    if (!(Test-Mateory)) {throw 'Start mislukt. Controleer poort 8765 en data/server.log.'}
}
Write-Host "Mateory Chess draait op $url"
if (!$NoBrowser) { Start-Process $url }
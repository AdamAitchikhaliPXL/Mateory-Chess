$ErrorActionPreference = 'Stop'
$root = Join-Path $PSScriptRoot 'engines'
New-Item -ItemType Directory -Force -Path $root | Out-Null
$zip = Join-Path $root 'sf19.zip'
$url = 'https://github.com/official-stockfish/Stockfish/releases/download/sf_19/stockfish-windows-x86-64-universal.zip'
$expected = '3c8bf1f9ea66a09350a40df4f632288285ac206d99f33ab5842c408fc30b48a7'
if (!(Test-Path $zip) -or (Get-FileHash $zip).Hash -ne $expected) {
    curl.exe --proto '=https' --proto-redir '=https' --fail --location --silent --show-error --retry 2 -o $zip $url
    if ($LASTEXITCODE -ne 0) { throw 'Download van Stockfish 19 mislukt.' }
}
if ((Get-FileHash $zip).Hash -ne $expected) { throw 'Stockfish SHA-256 klopt niet.' }
Expand-Archive -LiteralPath $zip -DestinationPath (Join-Path $root 'sf19') -Force
Write-Host 'Stockfish 19 geverifieerd en uitgepakt.'

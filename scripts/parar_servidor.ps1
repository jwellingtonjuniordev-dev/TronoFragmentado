$ErrorActionPreference = "Stop"
$root = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$pidFile = Join-Path $root ".trono-testes\server.pid"
if (-not (Test-Path $pidFile)) { Write-Host "[Trono] Nenhum servidor gerido por este script."; exit 0 }
$serverPid = (Get-Content $pidFile -Raw).Trim()
if ($serverPid -notmatch '^\d+$') { throw "PID invalido; nao sera encerrado nenhum processo." }
$proc = Get-CimInstance Win32_Process -Filter "ProcessId=$serverPid" -ErrorAction SilentlyContinue
if (-not $proc) { Remove-Item $pidFile -Force; Write-Host "[Trono] Servidor ja estava parado."; exit 0 }
if ($proc.CommandLine -notmatch 'uvicorn\s+main:app' -or $proc.CommandLine -notmatch '\-\-port\s+8000') {
    throw "PID $serverPid pertence a outro comando. Nao sera encerrado."
}
Stop-Process -Id ([int]$serverPid) -ErrorAction Stop
Remove-Item $pidFile -Force
Write-Host "[Trono] Servidor de testes encerrado."

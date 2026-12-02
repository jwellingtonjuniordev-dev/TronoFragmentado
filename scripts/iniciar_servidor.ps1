$ErrorActionPreference = "Stop"
$root = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$server = Join-Path $root "server"
$runtime = Join-Path $root ".trono-testes"
$pidFile = Join-Path $runtime "server.pid"
$logFile = Join-Path $runtime "server.log"
$errFile = Join-Path $runtime "server.err.log"
New-Item -ItemType Directory -Path $runtime -Force | Out-Null
if (Test-Path $pidFile) {
    $oldPid = (Get-Content $pidFile -Raw).Trim()
    if ($oldPid -match '^\d+$' -and (Get-Process -Id ([int]$oldPid) -ErrorAction SilentlyContinue)) {
        throw "Servidor registrado com PID $oldPid. Use parar_servidor.bat primeiro."
    }
    Remove-Item $pidFile -Force
}
$busy = Get-NetTCPConnection -LocalPort 8000 -State Listen -ErrorAction SilentlyContinue
if ($busy) { throw "A porta 8000 ja esta ocupada. Nao sera encerrado outro processo." }
$venvPython = Join-Path $server ".venv\Scripts\python.exe"
if (Test-Path $venvPython) {
    $python = $venvPython
} else {
    $cmd = Get-Command python -ErrorAction SilentlyContinue
    if (-not $cmd) { throw "Python nao encontrado. Instale Python 3.11+ e adicione ao PATH." }
    $python = $cmd.Source
}
& $python -c "import fastapi, uvicorn" 2>$null
if ($LASTEXITCODE -ne 0) { throw "Dependencias ausentes. Execute: cd server; python -m pip install -r requirements.txt" }
$env:TRONO_REQUIRE_AUTH = "1"
$p = Start-Process -FilePath $python -ArgumentList @("-m","uvicorn","main:app","--host","127.0.0.1","--port","8000") -WorkingDirectory $server -PassThru -RedirectStandardOutput $logFile -RedirectStandardError $errFile -WindowStyle Hidden
Set-Content -Path $pidFile -Value $p.Id
$ready = $false
for ($i=0; $i -lt 30; $i++) {
    Start-Sleep -Milliseconds 500
    if ($p.HasExited) { break }
    try {
        $r = Invoke-WebRequest -UseBasicParsing -Uri "http://127.0.0.1:8000/health" -TimeoutSec 2
        if ($r.StatusCode -eq 200) { $ready = $true; break }
    } catch {}
}
if (-not $ready) {
    if (-not $p.HasExited) { Stop-Process -Id $p.Id -ErrorAction SilentlyContinue }
    Remove-Item $pidFile -ErrorAction SilentlyContinue
    throw "Servidor nao ficou pronto. Consulte $errFile e $logFile"
}
Write-Host "[Trono] Servidor de testes ONLINE em http://127.0.0.1:8000/health"
Write-Host "[Trono] Logs: $logFile e $errFile"
Write-Host "[Trono] Para parar: parar_servidor.bat"
# Preferir Godot no PATH; procurar também a instalação local conhecida do projeto.
$godot = Get-Command godot -ErrorAction SilentlyContinue
$godotPath = if ($godot) { $godot.Source } else { $null }
if (-not $godotPath) {
    $candidates = @(
        (Join-Path $root "Godot_v4.7.2-stable_win64.exe"),
        "C:\Projects\TronoFragmentado\Godot_v4.7.2-stable_win64.exe"
    )
    foreach ($candidate in $candidates) {
        if (Test-Path -LiteralPath $candidate -PathType Leaf) {
            $godotPath = $candidate
            break
        }
    }
}
if ($godotPath -and (Test-Path (Join-Path $root "client\project.godot"))) {
    Write-Host "[Trono] A abrir o cliente Godot: $godotPath"
    Start-Process -FilePath $godotPath -ArgumentList @("--path", ('"' + (Join-Path $root "client") + '"')) | Out-Null
} else {
    Write-Host "[Trono] Godot nao encontrado. Abra client\project.godot manualmente."
}

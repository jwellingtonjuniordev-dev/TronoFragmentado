param(
    [Parameter(Mandatory=$true)]
    [ValidateSet('Atualizar','Publicar','Iniciar','Verificar')]
    [string]$Acao
)

$ErrorActionPreference = 'Stop'
$root = $PSScriptRoot
$branch = 'integracao/mvp-1.1.0.8.12'
$remote = "origin/$branch"
$python = Join-Path $root 'server\.venv\Scripts\python.exe'
$scratch = $null
$server = $null

function Run($program, [string[]]$arguments) {
    & $program @arguments
    if ($LASTEXITCODE -ne 0) { throw "$program falhou (codigo $LASTEXITCODE)." }
}

function Git {
    Run git.exe $args
}

function Sync-State {
    Git status --short --branch | Out-Host
    if ((Git branch --show-current) -ne $branch) { throw "Seleciona primeiro a branch $branch." }
    foreach ($url in @(Git remote get-url origin; Git remote get-url --push origin)) {
        if ($url -notmatch '^(https://github\.com/|git@github\.com:|ssh://git@github\.com/)jwellingtonjuniordev-dev/TronoFragmentado(\.git)?/?$') {
            throw 'O origin aponta para outro repositorio.'
        }
    }
    Git fetch origin "+refs/heads/${branch}:refs/remotes/origin/$branch" | Out-Host
    $ahead, $behind = (Git rev-list --left-right --count "HEAD...${remote}") -split '\s+'
    Write-Host "Local $(Git rev-parse HEAD)  Remoto $(Git rev-parse $remote)"
    Write-Host "Commits apenas locais: $ahead; apenas remotos: $behind."
    Git log --left-right --oneline "HEAD...${remote}" | Out-Host
    return [int]$ahead, [int]$behind
}

function Python-Ready([switch]$Tests) {
    if (!(Test-Path -LiteralPath $python)) {
        Run py @('-3.12','-m','venv',(Join-Path $root 'server\.venv'))
    }
    Run $python @('-c','import sys; assert sys.version_info[:2] == (3, 12)')
    $requirements = if ($Tests) { 'tests/requirements-websocket.txt' } else { 'server/requirements.txt' }
    $base = if ($Tests) { $scratch } else { $root }
    Run $python @('-m','pip','install','-r',(Join-Path $base $requirements))
    Run $python @('-m','pip','check')
}

function Find-Godot {
    if ($env:GODOT_EXE) {
        return (Get-Item -LiteralPath $env:GODOT_EXE).FullName
    }
    foreach ($name in @('godot4.exe','godot.exe','Godot_v4*win64_console.exe','Godot_v4*win64.exe')) {
        $command = Get-Command $name -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
        if ($command) { return $command.Source }
    }
    foreach ($directory in @($root, (Join-Path (Split-Path -Parent $root) 'TronoFragmentado'))) {
        foreach ($filter in @('Godot_v4*win64_console.exe','Godot_v4*win64.exe')) {
            $candidate = Get-ChildItem -LiteralPath $directory -Filter $filter -File -ErrorAction SilentlyContinue |
                Sort-Object Name -Descending | Select-Object -First 1
            if ($candidate) { return $candidate.FullName }
        }
    }
    throw 'Godot 4 indisponivel. Adiciona-o ao PATH ou define GODOT_EXE com o caminho completo.'
}

function New-Scratch {
    $script:scratch = Join-Path ([IO.Path]::GetTempPath()) "trono-$([guid]::NewGuid())"
    New-Item -ItemType Directory -Path $scratch | Out-Null
}

function New-Snapshot([string]$tree) {
    New-Scratch
    $previousIndex = $env:GIT_INDEX_FILE
    try {
        $env:GIT_INDEX_FILE = Join-Path $scratch 'snapshot.index'
        Git read-tree $tree
        Git checkout-index --all "--prefix=$($scratch.Replace('\','/'))/"
        Remove-Item -LiteralPath $env:GIT_INDEX_FILE
    } finally { $env:GIT_INDEX_FILE = $previousIndex }
}

function Import-Godot($godot, $project) {
    $log = Join-Path $scratch 'godot-import.log'
    $arguments = '--headless --path "' + $project + '" --import --log-file "' + $log + '"'
    $job = Start-Process -FilePath $godot -ArgumentList $arguments -NoNewWindow -Wait -PassThru
    if ($job.ExitCode -ne 0) { throw "Importacao Godot falhou (codigo $($job.ExitCode))." }
    if (!(Test-Path -LiteralPath $log)) { throw 'A importacao Godot nao gerou o log.' }
    # O painel de profiling do editor pode avisar antes do primeiro arranque do cliente.
    $errors = @(Get-Content -LiteralPath $log | Where-Object {
        $_ -match '^(SCRIPT ERROR|ERROR):' -and $_ -ne "ERROR: Could not open 'user://' directory: 'user://'."
    })
    if ($errors.Count) {
        $errors | Out-Host
        throw 'A importacao Godot registou erros ou nao gerou o log.'
    }
}

function Start-Server($project, $port) {
    $start = [Diagnostics.ProcessStartInfo]::new($python, "serve_local.py --port $port")
    $start.WorkingDirectory = Join-Path $project 'server'
    $start.UseShellExecute = $false
    $start.CreateNoWindow = $true
    $start.RedirectStandardInput = $true
    $process = [Diagnostics.Process]::Start($start)
    $script:server = $process
    for ($i = 0; $i -lt 40; $i++) {
        if ($process.HasExited) { throw 'O servidor terminou durante o arranque.' }
        try {
            $health = Invoke-RestMethod "http://127.0.0.1:$port/health" -TimeoutSec 1
            if ($health.status -eq 'ok' -and !$process.HasExited) { return }
        } catch { Start-Sleep -Milliseconds 250 }
    }
    throw 'O servidor nao ficou pronto.'
}

function Test-Snapshot {
    Python-Ready -Tests
    $env:TRONO_DATA_DIR = Join-Path $scratch 'data'
    Push-Location $scratch
    try {
        Run $python @('-m','compileall','-q','server','tests')
        # Escolhe uma porta efemera para o smoke test, longe da instancia de jogo.
        $listener = [Net.Sockets.TcpListener]::new([Net.IPAddress]::Loopback, 0)
        $listener.Start()
        try { $port = $listener.LocalEndpoint.Port } finally { $listener.Stop() }
        Start-Server $scratch $port
        $env:TRONO_BASE_URL = "http://127.0.0.1:$port"
        Run $python @('-m','unittest','discover','-s','tests','-v')
        Push-Location server
        try { Run $python @('-m','unittest','discover','-s','tests','-v') }
        finally { Pop-Location }
        Import-Godot (Find-Godot) (Join-Path $scratch 'client')
    } finally { Pop-Location }
}

function Review-Paths([string[]]$paths) {
    foreach ($path in $paths) {
        if ($path -ceq 'server/backup_local.py') { continue }
        if ($path.StartsWith('"') -or $path -match '(^|/)(\.git|\.godot|\.import|\.venv|venv|__pycache__|\.pytest_cache|data|backups?|backup[_-][^/]*)(/|$)|(^|/)(\.env($|\.)|secrets?([./_-]|$)|credentials?([./_-]|$)|id_(rsa|ed25519)($|\.))|\.(sqlite3?|db)([-.]|$)|\.(pem|key|pfx|p12|zip|py[co])$') {
            throw "Ficheiro local ou sensivel no conjunto a publicar: $path"
        }
    }
}

Set-Location -LiteralPath $root
try {
    switch ($Acao) {
        'Verificar' { $null = Sync-State }
        'Atualizar' {
            $ahead, $behind = Sync-State
            if ($ahead) { throw 'Ha commits locais. Resolve a divergencia ou publica-os primeiro.' }
            $godot = Find-Godot
            Run py @('-3.12','server/backup_local.py')
            Git pull --no-rebase --no-autostash --ff-only origin $branch
            New-Snapshot HEAD
            Import-Godot $godot (Join-Path $scratch 'client')
            Write-Host 'Atualizacao e importacao de verificacao concluidas.'
        }
        'Iniciar' {
            $godot = Find-Godot
            Python-Ready
            if (Get-NetTCPConnection -LocalPort 8000 -State Listen -ErrorAction SilentlyContinue) {
                throw 'A porta 8000 ja esta ocupada. Fecha a instancia anterior.'
            }
            New-Scratch
            $project = Join-Path $scratch 'client'
            & robocopy (Join-Path $root 'client') $project /E /XD .godot .import /XJ /NFL /NDL /NJH /NJS /NP
            if ($LASTEXITCODE -ge 8) { throw 'Falha ao preparar a copia local do cliente.' }
            Run $python @((Join-Path $root "importar_cliente.py"), $godot, $project)
            Start-Server $root 8000
            $client = Start-Process -FilePath $godot -ArgumentList ('--path "' + $project + '"') -PassThru
            $client.WaitForExit()
            if ($client.ExitCode -ne 0) { throw "Godot terminou com codigo $($client.ExitCode)." }
        }
        'Publicar' {
            $ahead, $behind = Sync-State
            if ($behind) { throw 'O remoto tem commits novos. Atualiza antes de publicar.' }
            $staged = @(Git -c core.quotePath=false diff --cached --name-only --no-renames)
            if ($ahead -and $staged.Count) { throw 'Reve os commits pendentes com o indice vazio antes de publicar.' }
            if (!$ahead -and !$staged.Count) { throw 'Seleciona ficheiros explicitamente com git add -- caminho.' }
            $head = Git rev-parse HEAD
            if ($ahead) {
                Review-Paths @(Git -c core.quotePath=false log -m --format= --name-only --no-renames "$remote..HEAD")
                Git --no-pager log --stat -p "$remote..HEAD"
                New-Snapshot HEAD
            } else {
                $tree = Git write-tree
                Review-Paths @(Git -c core.quotePath=false diff --name-only --no-renames $head $tree)
                Git --no-pager diff --check $head $tree
                Git --no-pager diff --stat -p $head $tree
                New-Snapshot $tree
            }
            Write-Host 'Reve o diff integral, incluindo credenciais eventualmente inseridas no codigo.'
            if ((Read-Host 'Escreve REVER para confirmar a revisao e executar os testes') -cne 'REVER') { break }
            Test-Snapshot
            if ((Git branch --show-current) -ne $branch -or (Git rev-parse HEAD) -ne $head) {
                throw 'A branch ou o HEAD mudou durante os testes.'
            }
            if (!$ahead) {
                $message = Read-Host 'Mensagem do commit'
                if (!$message.Trim()) { throw 'Mensagem de commit vazia.' }
                if ((Read-Host 'Escreve COMMIT para confirmar') -cne 'COMMIT') { break }
                if ((Git branch --show-current) -ne $branch -or (Git rev-parse HEAD) -ne $head) {
                    throw 'A branch ou o HEAD mudou depois da revisao.'
                }
                if ((Git write-tree) -ne $tree) { throw 'O indice mudou depois da revisao.' }
                Git commit -m $message
                $head = Git rev-parse HEAD
                if ((Git rev-parse 'HEAD^{tree}') -ne $tree) { throw 'O commit difere da arvore testada.' }
            }
            if ((Read-Host "Escreve PUBLICAR para enviar $head para $remote") -ceq 'PUBLICAR') {
                Git push --no-follow-tags origin "${head}:refs/heads/$branch"
            }
        }
    }
} catch {
    Write-Host "ERRO: $_" -ForegroundColor Red
    exit 1
} finally {
    if ($server -and !$server.HasExited) {
        $server.StandardInput.Close()
        if (!$server.WaitForExit(10000)) {
            & taskkill.exe /PID $server.Id /T /F | Out-Host
            $server.WaitForExit()
        }
    }
    if ($scratch -and (Test-Path -LiteralPath $scratch)) {
        $resolved = (Resolve-Path -LiteralPath $scratch).Path
        $temp = [IO.Path]::GetFullPath([IO.Path]::GetTempPath()).TrimEnd('\')
        if ((Split-Path -Parent $resolved) -eq $temp -and (Split-Path -Leaf $resolved) -match '^trono-[a-f0-9-]{36}$') {
            Remove-Item -LiteralPath $resolved -Recurse -Force
        }
    }
}

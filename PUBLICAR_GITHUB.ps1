$ErrorActionPreference = 'Stop'
$python = if (Get-Command py -ErrorAction SilentlyContinue) { 'py' } else { 'python' }
& $python (Join-Path $PSScriptRoot 'publicar.py')
exit $LASTEXITCODE

# Compatibilidade com o atalho antigo. Usa a revisao e os testes do fluxo atual.
$ErrorActionPreference = 'Stop'
& (Join-Path $PSScriptRoot 'TRONO_WINDOWS.ps1') -Acao Publicar

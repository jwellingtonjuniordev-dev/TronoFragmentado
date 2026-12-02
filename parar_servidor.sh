#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PIDFILE="$ROOT/.trono-testes/server.pid"
if [[ ! -f "$PIDFILE" ]]; then echo "[Trono] Nenhum PID registado."; exit 0; fi
PID="$(cat "$PIDFILE")"
if [[ ! "$PID" =~ ^[0-9]+$ ]]; then echo "[Trono] PID invalido."; exit 1; fi
if ! kill -0 "$PID" 2>/dev/null; then rm -f "$PIDFILE"; echo "[Trono] Ja estava parado."; exit 0; fi
if ! ps -p "$PID" -o args= | grep -Eq 'uvicorn main:app.*--port 8000'; then
  echo "[Trono] PID pertence a outro processo; nao sera encerrado."; exit 1
fi
kill "$PID"
rm -f "$PIDFILE"
echo "[Trono] Servidor parado."

#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
RUNTIME="$ROOT/.trono-testes"
mkdir -p "$RUNTIME"
PIDFILE="$RUNTIME/server.pid"
if [[ -f "$PIDFILE" ]] && kill -0 "$(cat "$PIDFILE")" 2>/dev/null; then
  echo "[Trono] Servidor ja iniciado (PID $(cat "$PIDFILE"))."
  exit 1
fi
if command -v ss >/dev/null && ss -ltn '( sport = :8000 )' | grep -q ':8000'; then
  echo "[Trono] Porta 8000 ocupada."
  exit 1
fi
PYTHON="$ROOT/server/.venv/bin/python"
if [[ ! -x "$PYTHON" ]]; then PYTHON="$(command -v python3 || true)"; fi
if [[ -z "$PYTHON" ]]; then echo "[Trono] Python 3 nao encontrado."; exit 1; fi
"$PYTHON" -c 'import fastapi, uvicorn' || { echo "Instale: python3 -m pip install -r server/requirements.txt"; exit 1; }
(cd "$ROOT/server"; TRONO_REQUIRE_AUTH=1 exec "$PYTHON" -m uvicorn main:app --host 127.0.0.1 --port 8000) >"$RUNTIME/server.log" 2>"$RUNTIME/server.err.log" &
PID=$!
echo "$PID" >"$PIDFILE"
READY=0
for _ in $(seq 1 30); do
  if ! kill -0 "$PID" 2>/dev/null; then break; fi
  if "$PYTHON" -c 'import urllib.request; urllib.request.urlopen("http://127.0.0.1:8000/health",timeout=1)' >/dev/null 2>&1; then READY=1; break; fi
  sleep 0.5
done
if [[ "$READY" != 1 ]]; then
  kill "$PID" 2>/dev/null || true
  rm -f "$PIDFILE"
  echo "[Trono] Falha ao iniciar; consulte $RUNTIME/server.err.log"
  exit 1
fi
echo "[Trono] Servidor ONLINE. Logs em $RUNTIME. Para parar: ./parar_servidor.sh"
if command -v godot >/dev/null && [[ -f "$ROOT/client/project.godot" ]]; then
  godot --path "$ROOT/client" >/dev/null 2>&1 &
else
  echo "[Trono] Abra client/project.godot manualmente no Godot."
fi

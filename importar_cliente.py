"""Recuperação da importação temporária do cliente 1.1.0.8.12."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile


def prepare(exe, project, logs):
    logs.mkdir(parents=True, exist_ok=True)
    print("Diagnostico do Godot:", logs, flush=True)
    base = [exe, '--headless', '--path', str(project)]

    def run(name, flags):
        log = logs / (name + '.txt')
        with log.open('wb') as stream:
            code = subprocess.run(base + flags, stdout=stream, stderr=subprocess.STDOUT).returncode
        text = log.read_text(encoding='utf-8', errors='replace')
        errors = [s for s in text.splitlines() if s.startswith(('SCRIPT ERROR:', 'ERROR:'))
                  and s != "ERROR: Could not open 'user://' directory: 'user://'."]
        print(name, 'codigo', code, flush=True)
        return code, text, errors

    print('A importar recursos. Aguarde o fim da verificacao...', flush=True)
    for index, flags in enumerate((['--recovery-mode','--single-threaded-scene'], []), 1):
        code, _, errors = run('importar'+str(index), flags + ['--import'])
        if errors or code not in (0,-1073741819,3221225477,-11,139):
            continue
        if code:
            print('Falha nativa. A verificar se o cliente ficou completo.', flush=True)
        result, output, problems = run('verificar'+str(index),
            ['--script', str(Path(__file__).with_name('verificar_cliente.gd').resolve())])
        if not result and not problems and 'TRONO_CENA_OK' in output:
            print('Cena principal validada.')
            return 0
    print('Falha ao validar o cliente. Consulte os relatorios em', logs)
    return 1


if __name__ == '__main__':
    folder = Path(os.environ.get('LOCALAPPDATA', tempfile.gettempdir()))/'TronoFragmentado'/'diagnostico'
    sys.exit(prepare(sys.argv[1], Path(sys.argv[2]), folder))

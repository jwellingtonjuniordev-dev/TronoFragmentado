"""Selecionar o editor Godot e chamar o iniciador de ensaio sem mudar o PATH."""
import os
from pathlib import Path
import subprocess
import sys


def escolher():
    try:
        from tkinter import Tk, filedialog
        root = Tk()
        root.withdraw()
        try:
            return filedialog.askopenfilename(
                parent=root, title="Selecione o Godot 4.7.2 extraido (arquivo .exe)",
                filetypes=[("Godot", "Godot*.exe"), ("Executaveis", "*.exe")])
        finally:
            root.destroy()
    except ImportError:
        return input('Cole o caminho completo do Godot .exe: ').strip().strip('"')


def iniciar(pasta, caminho):
    bat = pasta / 'TESTAR_MVP_1_1_0_8_12.bat'
    if not bat.is_file():
        raise ValueError('Extraia os dois arquivos da correcao ao lado de ' + bat.name)
    if not caminho:
        print('Selecao cancelada.')
        return 0
    exe = Path(caminho)
    if not exe.is_file() or exe.suffix.lower() != '.exe' or not exe.name.lower().startswith('godot'):
        raise ValueError('Escolha o executavel Godot extraido do ZIP oficial.')
    env = dict(os.environ, GODOT_EXE=str(exe.resolve()))
    return subprocess.call(['cmd.exe','/d','/c',bat.name], cwd=pasta, env=env)


if __name__ == '__main__':
    try:
        sys.exit(iniciar(Path(__file__).resolve().parent, escolher()))
    except (OSError,ValueError) as error:
        sys.exit(str(error))

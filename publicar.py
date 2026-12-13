"""Publicação assistida para clones locais e pacotes extraídos."""
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = "https://github.com/jwellingtonjuniordev-dev/TronoFragmentado.git"
ROOT = Path(__file__).resolve().parent
EXTENSIONS = {"client": {".gd", ".godot", ".import", ".png", ".tscn", ".uid", ".wav"},
              "server": {".py"}, "tests": {".gd", ".py"}, "docs": {".md"}}
FILES = {"README.md", "PROMPT_PROJETO.md", "AGENTS.md", "server/requirements.txt",
         "PUBLICAR_GITHUB.ps1", "PUBLICAR_GITHUB.bat", "publicar.py", ".gitignore"}


def git(folder, *args, capture=False):
    result = subprocess.run(["git", *args], cwd=folder, check=True, text=True,
                            stdout=subprocess.PIPE if capture else None)
    if capture:
        return result.stdout.strip()


def allowed(path):
    if path.as_posix() in FILES:
        return True
    if any(part.startswith(".") or part.lower() in {"backups", "data", "venv", "__pycache__", "secrets"}
           for part in path.parts):
        return False
    return path.suffix in EXTENSIONS.get(path.parts[0], set())


def publish(source, repo):
    version = re.search(r"""^VERSION\s*=\s*['"]([0-9.]+)['"]""",
                        (source/"server/main.py").read_text(encoding="utf-8"), re.M)
    if not version or not (source/"client/project.godot").is_file():
        raise ValueError("Extraia o projeto completo antes de publicar.")
    with tempfile.TemporaryDirectory(prefix="trono-") as tmp:
        target = Path(tmp)/"repo"
        git(tmp, "clone", "--depth", "1", "--branch", "main", repo, str(target))
        remote = git(target, "rev-parse", "HEAD", capture=True)
        if (source/".git").exists():
            base = git(source, "rev-parse", "origin/main", capture=True)
        elif (source/"BASE_GITHUB.txt").is_file():
            base = (source/"BASE_GITHUB.txt").read_text().strip()
        else:
            base = source.name.removeprefix("TronoFragmentado-")
        for file in source.rglob("*"):
            path = file.relative_to(source)
            if not allowed(path) or not file.is_file() or file.resolve() != file:
                continue
            dest = target/path
            if dest.resolve() != dest:
                raise ValueError(f"Caminho inesperado no destino: {path}")
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(file, dest)
        git(target, "add", "--", ".")
        if not git(target, "diff", "--cached", "--name-only", capture=True):
            print("GitHub ja esta atualizado.")
            return
        if base != remote:
            raise ValueError("Base desatualizada ou desconhecida. Compare com a main atual antes de publicar.")
        git(target, "diff", "--cached", "--check")
        git(target, "diff", "--cached", "--stat")
        if input("Publicar na main publica? Digite PUBLICAR para confirmar: ").strip() != "PUBLICAR":
            print("Cancelado.")
            return
        git(target, "commit", "-m", "Atualizar MVP "+version[1])
        git(target, "push", "origin", "HEAD:main")
        sha = git(target, "rev-parse", "HEAD", capture=True)
        if git(target, "ls-remote", "origin", "refs/heads/main", capture=True).split()[0] != sha:
            raise ValueError("Nao foi possivel confirmar o commit remoto.")
        if (source/"BASE_GITHUB.txt").is_file():
            (source/"BASE_GITHUB.txt").write_text(sha+"\n")
        print("Publicado:", sha)


if __name__ == "__main__":
    try:
        publish(ROOT, REPO)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        sys.exit(f"Publicacao interrompida. Verifique a mensagem do Git, acesso e identidade. {error}")

"""Cria snapshots SQLite locais antes de atualizar o clone."""
import os
import sqlite3
import tempfile
import time
from contextlib import closing
from datetime import datetime
from pathlib import Path


def data_directory():
    override = os.environ.get("TRONO_DATA_DIR")
    if override:
        return Path(override).expanduser().resolve()
    for parent in Path(__file__).resolve().parents:
        if parent.name.lower() == "tronofragmentado":
            return parent / "data"
    return Path.home() / "TronoFragmentado" / "data"


def backup_databases(directory, sources):
    existing = [(label, path) for label, path in sources if path.exists()]
    if not existing:
        print("Sem bases SQLite locais para copiar.")
        return
    directory.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    with tempfile.TemporaryDirectory(prefix=".trono-", dir=directory) as temporary:
        for label, path in existing:
            target = Path(temporary) / f"{label}.sqlite3"
            deadline = time.monotonic() + 30

            def guard(_status, _remaining, _total):
                if time.monotonic() > deadline:
                    raise TimeoutError(f"Tempo excedido ao copiar {path}")

            with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)) as source:
                with closing(sqlite3.connect(target)) as destination:
                    source.backup(destination, pages=128, progress=guard)
                    if destination.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
                        raise RuntimeError(f"Backup SQLite inconsistente: {path}")
        for target in Path(temporary).iterdir():
            with tempfile.NamedTemporaryFile(
                prefix=f"{stamp}-{target.stem}-", suffix=".sqlite3", dir=directory, delete=False
            ) as output:
                final = Path(output.name)
            try:
                target.replace(final)
            except BaseException:
                final.unlink()
                raise
            print(f"Backup verificado: {final}")


if __name__ == "__main__":
    data = data_directory()
    backup_databases(data / "backups", [
        ("ativo", data / "characters.sqlite3"),
        ("legado", Path(__file__).resolve().with_name("characters.sqlite3")),
    ])

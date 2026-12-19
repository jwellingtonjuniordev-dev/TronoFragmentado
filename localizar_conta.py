"""Seleciona o banco de ensaio sem copiar senhas para o console ou alterar a origem."""
import os
import sqlite3
import subprocess
import sys
import tempfile
from contextlib import closing
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FILE = 'characters.sqlite3'


def sources(base, project, home):
    roots = [project/'server', project/'data', home/'TronoFragmentado'/'data',
             Path('C:/Projects/TronoFragmentado/data')]
    roots.extend(p/'data' for p in project.parents if p.name.lower()=='tronofragmentado')
    roots.extend(base.glob('ensaio-*'))
    roots.extend((base/'recuperados').glob('*'))
    roots.extend((base/'recuperados-1.1.0.8.10').glob('*'))
    roots.extend((base/"recuperados-1.1.0.8.12").glob("*"))
    roots.extend((base/'recuperados-1.1.0.8.11').glob('*'))
    for folder in roots:
        yield folder/FILE
        yield from (folder/'backups').glob('*.sqlite3')


def readonly(path):
    return sqlite3.connect(path.resolve().as_uri()+'?mode=ro',uri=True,timeout=3)


def inspect(path, username):
    with closing(readonly(path)) as db:
        tables = {r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        if 'characters' not in tables:
            raise ValueError('sem tabela de personagens')
        if not {'accounts','character_owners'} <= tables:
            raise ValueError('banco antigo sem contas vinculadas')
        fields = {r[1] for r in db.execute('PRAGMA table_info(accounts)')}
        if not {'username','id','salt','password_hash','created_at'} <= fields:
            raise ValueError('formato de contas incompativel')
        account = db.execute('SELECT id FROM accounts WHERE username=?',(username.strip(),)).fetchone()
        if not account:
            return None
        return db.execute('''SELECT count(*) FROM character_owners o JOIN characters c
                             ON c.name=o.character_name WHERE o.account_id=?''',account).fetchone()[0]


def matches(paths, username):
    found = []
    for path in dict.fromkeys(p.resolve() for p in paths if p.is_file()):
        try:
            count = inspect(path,username)
            if count is not None:
                found.append((path,count))
        except (sqlite3.Error,OSError,ValueError) as err:
            print('Ignorado:',path,'-',err)
    return sorted(found,key=lambda row:(row[1],row[0].stat().st_mtime),reverse=True)


def pool(base,current):
    if current.name=="ensaio-1.1.0.8.12":
        return base/"recuperados-1.1.0.8.12"
    if current.name=="ensaio-1.1.0.8.11":
        return base/"recuperados-1.1.0.8.11"
    return base/('recuperados-1.1.0.8.10' if current.name=='ensaio-1.1.0.8.10' else 'recuperados')


def recover(path, base, username, current=None):
    # A unique directory keeps all existing saves, including empty trials, intact.
    parent = pool(base,current or base)
    parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=parent) as work:
        snapshot = Path(work)/FILE
        with closing(readonly(path)) as src, closing(sqlite3.connect(snapshot)) as dst:
            src.backup(dst)
            if dst.execute('PRAGMA integrity_check').fetchall()!=[('ok',)]:
                raise ValueError('Falha de integridade na copia.')
            if dst.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='account_sessions'").fetchone():
                with dst:
                    dst.execute('DELETE FROM account_sessions')
        if inspect(snapshot,username) is None:
            raise ValueError('Conta ausente na copia.')
        target = Path(tempfile.mkdtemp(prefix=datetime.now().strftime('%Y%m%d-%H%M%S-'),dir=parent))
        snapshot.rename(target/FILE)
        return target


def choose(base, current):
    print('Banco de ensaio:',current/FILE)
    print('Para jogar com uma conta existente, digite o utilizador do login.')
    print('Nao digite a senha nem o nome do personagem.')
    username = input('Conta (Enter para usar o ensaio atual): ').strip()
    if not username:
        return current
    paths = list(sources(base,ROOT,Path.home()))
    while True:
        found = matches(paths,username)
        for i,(path,count) in enumerate(found,1):
            direct = path==current/FILE or path.parent.parent==pool(base,current) and path.name==FILE
            action = 'CONTINUAR' if direct else 'CRIAR COPIA'
            date = datetime.fromtimestamp(path.stat().st_mtime).strftime('%d/%m/%Y %H:%M')
            print(f'[{i}] {action} | {count} personagem(ns) | {date}\n    {path}')
        if not found:
            print('Conta nao encontrada nos bancos locais verificados.')
        cmd = input('Numero, A para indicar outro arquivo SQLite ou Enter para cancelar: ').strip()
        if not cmd:
            return None
        if cmd.lower()=='a':
            extra = Path(input('Caminho completo do arquivo: ').strip().strip('"'))
            if extra.is_file():
                paths.append(extra)
            else:
                print('Arquivo nao encontrado.')
        elif cmd.isdecimal() and 1<=int(cmd)<=len(found):
            path = found[int(cmd)-1][0]
            if path==current/FILE or (path.parent.parent==pool(base,current) and path.name==FILE):
                return path.parent
            return recover(path,base,username,current)


def main():
    base = (Path(os.environ['LOCALAPPDATA'])/'TronoFragmentado').resolve()
    selected = choose(base,Path(os.environ['TRONO_DATA_DIR']).resolve())
    if selected is None:
        return 0
    print('Banco selecionado:',selected/FILE,flush=True)
    env = dict(os.environ,TRONO_DATA_DIR=str(selected),TRONO_PORT='8000')
    return subprocess.call(['cmd.exe','/d','/c','INICIAR_JOGO.bat'],cwd=ROOT,env=env)


if __name__=='__main__':
    try:
        sys.exit(main())
    except (OSError,ValueError,sqlite3.Error,EOFError) as error:
        sys.exit('Falha ao selecionar a base: '+str(error))

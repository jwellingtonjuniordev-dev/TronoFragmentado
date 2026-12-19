from localizar_conta import ROOT, sources, readonly
from pathlib import Path
from contextlib import closing
import os
import sqlite3

base = Path(os.environ['LOCALAPPDATA'])/'TronoFragmentado'
found = False
for path in dict.fromkeys(p.resolve() for p in sources(base, ROOT, Path.home()) if p.is_file()):
    try:
        with closing(readonly(path)) as db:
            rows = db.execute("""SELECT a.username, group_concat(o.character_name, ', ')
                FROM accounts a LEFT JOIN character_owners o ON o.account_id=a.id
                GROUP BY a.id, a.username ORDER BY a.username""").fetchall()
        if rows:
            found = True
            print('\nBanco:',path)
            for login, heroes in rows:
                print('Login:',login,' | Personagens:',heroes or '(nenhum)')
    except (sqlite3.Error, OSError) as exc:
        print('Ignorado:',path,exc)
if not found:
    print('Nenhuma conta encontrada nos bancos locais verificados.')

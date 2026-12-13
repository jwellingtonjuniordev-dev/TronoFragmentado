"""One local account per hero. Legacy ownership is verified by the operator."""
import hashlib
import hmac
import secrets
import sqlite3


def init(db):
    db.execute('CREATE TABLE IF NOT EXISTS accounts (hero TEXT PRIMARY KEY, salt BLOB NOT NULL, digest BLOB NOT NULL)')


def derive(password, salt):
    return hashlib.scrypt(password.encode(), salt=salt, n=32768, r=8, p=2, maxmem=67108864)


def authenticate(path, hero, password, register=False, recovery=False):
    if not isinstance(password, str) or not 10 <= len(password) <= 128:
        return False
    with sqlite3.connect(path) as db:
        row = db.execute('SELECT salt,digest FROM accounts WHERE hero=?', (hero,)).fetchone()
        if not register and not recovery:
            return bool(row and hmac.compare_digest(derive(password,row[0]),row[1]))
        exists = db.execute('SELECT 1 FROM characters WHERE name=?',(hero,)).fetchone()
        if recovery:
            if not (exists or row):
                return False
        elif row or exists:
            return False
        salt = secrets.token_bytes(16)
        query = 'INSERT OR REPLACE' if recovery else 'INSERT OR IGNORE'
        return db.execute(query+' INTO accounts VALUES (?,?,?)',
                          (hero,salt,derive(password,salt))).rowcount == 1


if __name__ == '__main__':
    from getpass import getpass
    import main
    main.init_db()
    name = input('Herói existente: ').strip()
    password = getpass('Nova senha (10–128 caracteres): ')
    if password != getpass('Confirme: ') or not authenticate(main.DB_PATH,name,password,recovery=True):
        raise SystemExit('Verifique o nome e a senha.')
    print('Senha definida.')

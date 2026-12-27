"""Run three independent Godot clients against a disposable local world."""
import json
import sqlite3
import os
import socket
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path
import uvicorn

root = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'server'))
with tempfile.TemporaryDirectory() as tmp:
    os.environ['TRONO_DATA_DIR'] = tmp
    os.environ["TRONO_REQUIRE_AUTH"] = "1"
    import main, account_security
    main.LEGACY_DB_PATH = Path(tmp)/'absent'
    main.init_db()
    plaza = bool(os.getenv('TEST_PLAZA'))
    def fixture(name):
        extra = dict(gender='feminino') if os.getenv('TEST_FEMALE') else {}
        return {**_fixture(name), **extra}
    def _fixture(name):
        if plaza or os.getenv('TEST_HOUSES'):
            return dict(name=name,level=5,inventory={'Pele de lobo':1})
        if os.getenv('TEST_BOARD') or os.getenv('TEST_MAPS') or os.getenv('TEST_FIELD') or os.getenv('TEST_FIELD_NAV'):
            return dict(name=name, dungeon_claimed=True, dungeon_stage=4, gold=200,
                        chronicle=dict(step=3,rep=15,faction='Vigias do Sino'))
        return dict(name=name, crypt_quest='completed', combat_class=name,
                                      level=12, hp=300, max_hp=300)
    reconnect = bool(os.getenv('TEST_RECONNECT'))
    cut = []
    original_status = main.status
    async def spawn(pid):
        hero = main.players[pid]
        if hero['name'] and not hero.get('spawned'):
            hero.update(x=780 if plaza else 1380,y=290 if plaza else 1040,spawned=True)
            if os.getenv('TEST_FIELD') or os.getenv('TEST_FIELD_NAV'): hero.update(x=410,y=410)
            if os.getenv('TEST_HOUSES'):
                x, y = main.interiors.door(main.OBSTACLES[0])
                hero.update(x=x, y=y)
        if reconnect and not cut and hero.get('dungeon_stage') == 1:
            # Drop the transport after the SQLite commit, before the next profile.
            cut.append(pid)
            for connection in tuple(server.server_state.connections):
                connection.transport.abort()
            return
        await original_status(pid)
    main.status = spawn
    sock = socket.socket()
    sock.bind(('127.0.0.1',0))
    server = uvicorn.Server(uvicorn.Config(main.app,log_level='warning'))
    thread = threading.Thread(target=server.run,kwargs={'sockets':[sock]},daemon=True)
    thread.start()
    for _ in range(100):
        if server.started:
            break
        time.sleep(.05)
    assert server.started
    cmd = [os.environ.get('GODOT','godot'),'--headless','--path',str(root/'client')]
    subprocess.run(cmd+['--import'],check=True,stdout=subprocess.DEVNULL)
    runs = []
    classes = ['Guerreiro','Mago'] if os.getenv('TEST_DUO') else ['Guerreiro','Mago','Arqueiro']
    if os.getenv('TEST_BOARD') or os.getenv('TEST_MAPS') or os.getenv('TEST_FIELD') or os.getenv('TEST_FIELD_NAV') or os.getenv('TEST_HOUSES') or reconnect or plaza:
        classes = ['Guerreiro']
    for cls in classes:
        owner = account_security.create_account(main.DB_PATH,cls,"teste-local-123")
        with sqlite3.connect(main.DB_PATH) as db:
            db.execute("INSERT INTO characters(name,data) VALUES (?,?)",(cls,json.dumps(fixture(cls))))
        db.close()
        main.claim_new_character(main.DB_PATH,owner,cls)
        # Godot no Windows ignora XDG_DATA_HOME; a sessão gravada é separada pela chave TRONO_DATA_DIR.
        env = dict(os.environ,TEST_CLASS=cls,XDG_DATA_HOME=tmp+'/'+cls,TRONO_DATA_DIR=tmp+'/'+cls,TRONO_PORT=str(sock.getsockname()[1]))
        log = ['--log-file',os.path.join(os.environ['GODOT_LOG_DIR'],cls+'.log')] if os.getenv('GODOT_LOG_DIR') else []
        runs.append(subprocess.Popen(cmd+log+['--max-fps','60','--script',str(root/'tests/play.gd')],env=env))
    results = [proc.wait(timeout=80) for proc in runs]
    server.should_exit = True
    thread.join(5)
    if reconnect:
        assert len(cut) == 1
    assert results == [0]*len(classes), results

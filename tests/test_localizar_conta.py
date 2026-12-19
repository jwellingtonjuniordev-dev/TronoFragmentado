import os
import sqlite3
import sys
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

root = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
sys.path.insert(0,str(root/'server'))
import account_security as auth
import localizar_conta as launcher


class Launcher(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name).resolve()/'Trono com espaço'
        self.current = self.base/'ensaio-1.1.0.8.9'
        self.old = self.base/'ensaio-1.1.0.8.8'/launcher.FILE
        for path in (self.old,self.current/launcher.FILE):
            path.parent.mkdir(parents=True)
            auth.init_accounts(path)
            with closing(sqlite3.connect(path)) as db, db:
                db.execute('CREATE TABLE characters(name TEXT PRIMARY KEY,data TEXT)')
        owner = auth.create_account(self.old,'ContaAntiga','senha-local-teste')
        with closing(sqlite3.connect(self.old)) as db, db:
            db.execute("INSERT INTO characters VALUES ('Nara','{}')")
        auth.claim_new_character(self.old,owner,'Nara')
        self.token = auth.issue_session(self.old,owner)

    def test_wrong_database_and_recovery(self):
        self.assertIsNone(auth.authenticate(self.current/launcher.FILE,'ContaAntiga','senha-local-teste'))
        before = self.old.read_bytes()
        new = launcher.recover(self.old,self.base,'contaantiga')/launcher.FILE
        self.assertEqual(self.old.read_bytes(),before)
        self.assertIsNotNone(auth.resolve_session(self.old,self.token))
        self.assertIsNone(auth.resolve_session(new,self.token))
        account = auth.authenticate(new,'ContaAntiga','senha-local-teste')
        self.assertTrue(auth.owns_character(new,account,'Nara'))
        self.assertIsNone(auth.authenticate(new,'ContaAntiga','senha-incorreta'))
        self.assertIsNone(launcher.inspect(self.current/launcher.FILE,'ContaAntiga'))

    def test_continue_copy(self):
        copy = launcher.recover(self.old,self.base,'ContaAntiga')
        with patch.object(launcher,'sources',return_value=[copy/launcher.FILE]),patch('builtins.input',side_effect=['ContaAntiga','1']):
            self.assertEqual(launcher.choose(self.base,self.current),copy)
        self.assertEqual(len(list((self.base/'recuperados').iterdir())),1)

    def test_safe_cancel_and_bad_file(self):
        bad = self.base/'antiga.sqlite3'
        bad.write_bytes(b'bad')
        self.assertEqual(launcher.matches([bad,self.old,self.old],'ContaAntiga'),[(self.old,1)])
        with patch.object(launcher,'sources',return_value=[self.old]),patch('builtins.input',side_effect=['Inexistente','']):
            self.assertIsNone(launcher.choose(self.base,self.current))
        with patch('builtins.input',return_value=''):
            self.assertEqual(launcher.choose(self.base,self.current),self.current)

    def test_launch_environment(self):
        with patch.dict(os.environ,LOCALAPPDATA=str(self.base.parent),TRONO_DATA_DIR=str(self.current),GODOT_EXE='godot.exe'),patch.object(launcher,'sources',return_value=[self.old]),patch('builtins.input',side_effect=['ContaAntiga','1']),patch.object(launcher.subprocess,'call',return_value=0) as run:
            self.assertEqual(launcher.main(),0)
            env = run.call_args.kwargs['env']
            self.assertEqual(env['GODOT_EXE'],'godot.exe')
            self.assertEqual(launcher.inspect(Path(env['TRONO_DATA_DIR'])/launcher.FILE,'ContaAntiga'),1)

    def test_isolated_trial(self):
        previous = launcher.recover(self.old,self.base,'ContaAntiga')
        current = self.base/'ensaio-1.1.0.8.10'
        with patch.object(launcher,'sources',return_value=[previous/launcher.FILE]),patch('builtins.input',side_effect=['ContaAntiga','1']):
            trial = launcher.choose(self.base,current)
        self.assertNotEqual(previous,trial)
        with closing(sqlite3.connect(trial/launcher.FILE)) as db, db:
            db.execute("UPDATE characters SET data='changed'")
        with patch.object(launcher,'sources',return_value=[trial/launcher.FILE]),patch('builtins.input',side_effect=['ContaAntiga','1']):
            self.assertEqual(launcher.choose(self.base,current),trial)
        with closing(launcher.readonly(previous/launcher.FILE)) as db:
            self.assertEqual(db.execute('SELECT data FROM characters').fetchone()[0],'{}')

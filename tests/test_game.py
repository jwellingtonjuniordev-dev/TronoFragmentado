import asyncio
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'server'))
import main as game
import account_security


class Client:
    """Drive the real socket handler, synchronizing on its next receive."""
    def __init__(self):
        self.inbox = asyncio.Queue()
        self.ready = asyncio.Event()
        self.events = []

    async def accept(self):
        pass

    async def send_text(self, text):
        await self.send_json(json.loads(text))

    async def send_json(self, msg):
        self.events.append(msg)
        if msg['type'] == 'welcome':
            self.id = msg['id']

    async def receive_json(self):
        self.ready.set()
        msg = await self.inbox.get()
        if msg is None:
            raise game.WebSocketDisconnect()
        return msg

    async def send(self, kind, **args):
        self.ready.clear()
        await self.inbox.put(dict(type=kind, **args))
        await asyncio.sleep(0)
        if self.task.done():
            await self.task
            raise AssertionError('socket fechado')
        await asyncio.wait_for(self.ready.wait(), 3)

    async def dungeon(self, action, **args):
        await self.send('dungeon_action', action=action, **args)

    async def close(self):
        await self.inbox.put(None)
        await self.task

    @property
    def hero(self):
        return game.players[self.id]


class Game(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        storage = patch.multiple(game, DATA_DIR=root, DB_PATH=str(root/'test.sqlite3'),
                                 LEGACY_DB_PATH=root/'absent')
        storage.start()
        self.addCleanup(storage.stop)
        game.init_db()
        auth = patch.dict(os.environ,TRONO_REQUIRE_AUTH='1')
        auth.start()
        self.addCleanup(auth.stop)
        self.owner = account_security.create_account(game.DB_PATH,'testuser','teste-local-123')

    async def connect(self, name):
        c = Client()
        c.task = asyncio.create_task(game.socket(c))
        self.addAsyncCleanup(c.close)
        await asyncio.wait_for(c.ready.wait(), 2)
        await c.send('auth_login',username='testuser',password='teste-local-123')
        await c.send('name', name=name, **{'class':name if name in game.COMBAT_CLASSES else 'Guerreiro'})
        return c

    async def finish(self, c):
        p = c.hero
        p.update(x=1380, y=1040)
        await c.dungeon('enter')
        for stage in range(4):
            self.assertEqual(p['dungeon_run_stage'], stage)
            for _ in range(8):
                await c.dungeon('walk', dx=1, dy=0)
            for _ in range(25):
                p['dungeon_next_basic_attack'] = 0
                await c.dungeon('attack')
                if p['dungeon_run_stage'] != stage:
                    break
        self.assertFalse(p['dungeon_active'])
        self.assertTrue(p['dungeon_claimed'])

    async def test_rewards(self):
        c = await self.connect('Aldor')
        p = c.hero
        p.update(x=350, y=340, quest='completed', forest_quest='completed',
                 guardian_quest='completed', crypt_quest='ready', skill_tree={'Mago': []})
        for _ in range(2):
            await c.send('interact')
        self.assertEqual((p['gold'], p['level'], p['xp']), (400, 3, 100))
        self.assertEqual(p['inventory']['Fragmento de metal antigo'], 2)
        await self.finish(c)
        await c.close()
        game.init_db()
        c = await self.connect('Aldor')
        await self.finish(c)
        saved = game.load_character('Aldor')
        self.assertEqual((saved['gold'], saved['level'], saved['xp']), (1080, 5, 160))
        self.assertIn(saved['inventory']['Fragmento de metal antigo'], (5,6))
        self.assertEqual(saved['crypt_repeat_clears'],1)
        self.assertEqual(saved['skill_tree'], {'Mago': []})
        self.assertEqual(saved['crypt_quest'], 'completed')

    async def test_guardian(self):
        c = await self.connect('Aldor')
        p = c.hero
        p.update(x=1380, y=1040, crypt_quest='completed', dungeon_stage=3)
        await c.dungeon('enter')
        for hp, phase in [(171,1),(170,2),(86,2),(85,3)]:
            p.update(dungeon_enemy_hp=hp, dungeon_pos=[2,2], dungeon_enemy_pos=[8,2],
                     dungeon_special_next=0, hp=100)
            await game.crypt_tick(c.id,p,3,100)
            self.assertEqual(p['dungeon_boss_phase'], phase)
            self.assertEqual(len(p['dungeon_special_cells']), 3+phase*2)
            self.assertAlmostEqual(p['dungeon_special_fire_at'], 101.55-phase*.15)
            await game.crypt_tick(c.id,p,3,102)
            self.assertEqual(p['hp'], 100-(17+5*phase))
        for phase in (2,3):
            self.assertEqual(sum(f'FASE {phase}!' in e.get('text','') for e in c.events),1)
        p.update(dungeon_pos=[3,1], dungeon_special_next=0)
        await game.crypt_tick(c.id,p,3,105)
        self.assertTrue(all(game.crypt_valid(cell) for cell in p['dungeon_special_cells']))
        before = p['hp']
        p['dungeon_pos'] = [0,4]
        await game.crypt_tick(c.id,p,3,107)
        self.assertEqual(p['hp'],before)
        await c.dungeon('leave')
        await c.dungeon('enter')
        self.assertEqual(p['dungeon_boss_phase'],1)

    async def test_classes(self):
        for cls in ('Guerreiro','Mago','Arqueiro'):
            c = await self.connect(cls)
            await c.send('choose_class', **{'class': cls})
            self.assertEqual(c.hero['combat_class'], cls)
            c.hero['crypt_quest'] = 'completed'
            await self.finish(c)

    async def test_connections(self):
        a = await self.connect('Aldor')
        b = await self.connect('Borin')
        clone = await self.connect('Aldor')
        self.assertFalse(clone.hero['name'])
        a.hero.update(x=1380,y=1040,crypt_quest='completed',dungeon_stage=2)
        await a.dungeon('enter')
        await a.close()
        a = await self.connect('Aldor')
        self.assertEqual(a.hero['dungeon_stage'],2)
        self.assertFalse(a.hero.get('dungeon_active'))
        self.assertEqual(b.hero['dungeon_stage'],0)

    def test_paths(self):
        cells = [(x,y) for x in range(game.CRYPT_WIDTH) for y in range(game.CRYPT_HEIGHT) if game.crypt_valid((x,y))]
        self.assertEqual(len(cells),80)
        for start in cells:
            for dest in cells:
                pos = start
                for _ in cells:
                    if pos == dest:
                        break
                    nxt = game.crypt_next_step(pos,dest)
                    self.assertIn(nxt,cells)
                    self.assertEqual(sum(abs(a-b) for a,b in zip(pos,nxt)),1)
                    pos = nxt
                self.assertEqual(pos,dest)

    async def campaign(self, c, oath=0):
        p = c.hero
        p['dungeon_claimed'] = True
        await c.send('journal',action='talk0')
        self.assertFalse(p['chronicle'])
        for i,(_,x,y,_) in enumerate(game.chronicle.STOPS):
            p.update(x=x,y=y)
            if i==1:
                await c.send('journal',action='talk1')
                self.assertEqual(p['chronicle']['step'],1)
                p['inventory']['Fragmento de madeira']=6
            key = f'talk{i}' if i < 2 else f'oath{oath}'
            await c.send('journal',action=key)
            await c.send('journal',action=key)
        self.assertEqual(p['gold'],250)
        self.assertEqual(p['inventory']['Fragmento de madeira'],0)

    async def test_campaign(self):
        c = await self.connect('Aldor')
        await self.campaign(c)
        await c.close()
        loaded = await self.connect('Aldor')
        self.assertEqual(loaded.hero['chronicle'],dict(step=3,rep=10,faction='Vigias do Sino'))

    async def test_party(self):
        a,b,c = [await self.connect(n) for n in ('Aldor','Borin','Celeste')]
        for client in (a,b,c):
            client.hero.update(x=1380,y=1040,crypt_quest='completed')
        await a.send('journal',action='invite:'+b.id)
        await c.send('journal',action='accept:'+a.id)
        self.assertNotIn('partner',c.hero)
        await b.send('journal',action='accept:'+a.id)
        await c.dungeon('enter')
        for expected in (700,780):
            await b.dungeon('enter')
            self.assertFalse(b.hero.get('dungeon_active'))
            await self.finish(a)
            for client in (a,b):
                self.assertEqual(client.hero['gold'],expected)
                self.assertTrue(game.load_character(client.hero['name'])['dungeon_claimed'])
            self.assertEqual(c.hero['dungeon_enemy_hp'],90)
        await a.dungeon('enter')
        await b.dungeon('enter')
        await a.close()
        self.assertFalse(b.hero['dungeon_active'])
        self.assertNotIn('partner',b.hero)

    async def trail(self,c,region):
        from collections import deque
        await c.send('journal',action='travel:'+region)
        await c.send('journal',action='collect')
        self.assertEqual(c.hero['chronicle']['region'],region)
        rows = game.chronicle.board(c.hero)
        queue = deque([(0,4,[])])
        seen = set()
        while queue:
            x,y,path = queue.popleft()
            if (x,y) in seen:
                continue
            seen.add((x,y))
            if rows[y][x]=='X':
                break
            for key,(dx,dy) in game.chronicle.DIRECTIONS.items():
                a,b = x+dx,y+dy
                if 0<=a<7 and 0<=b<5 and rows[b][a]!='#':
                    queue.append((a,b,path+[key]))
        self.assertEqual(rows[y][x],'X')
        for key in path:
            await c.send('journal',action='step:'+key)
        for _ in range(2):
            await c.send('journal',action='collect')
        self.assertFalse(game.chronicle.board(c.hero))

    async def test_trails(self):
        c = await self.connect('Aldor')
        await self.campaign(c,1)
        await c.send('journal',action='travel:serra')
        self.assertFalse(game.chronicle.board(c.hero))
        await self.trail(c,'vale')
        await self.trail(c,'serra')
        self.assertEqual(c.hero['chronicle']['rep'],20)
        self.assertEqual(c.hero['inventory']['Cristal sonoro'],1)
        self.assertEqual(c.hero['inventory']['Resina lunar'],1)

    async def test_mastery(self):
        c = await self.connect('Aldor')
        await self.campaign(c)
        p = c.hero
        await c.send('journal',action='promote')
        self.assertFalse(game.chronicle.mastery(p)[0])
        p['chronicle']['rep'] = 20
        p.update(gold=300,x=1380,y=1040,crypt_quest='completed',dungeon_stage=4)
        for cls,(title,atk,defense,extra,heal) in game.chronicle.PATHS.items():
            c = await self.connect(cls)
            await self.campaign(c)
            p = c.hero
            p['chronicle']['rep'] = 20
            p.update(gold=100,x=1380,y=1040,crypt_quest='completed',dungeon_stage=4)
            before = game.bonuses(p)
            await c.send('journal',action='promote')
            await c.send('journal',action='promote')
            self.assertEqual(game.bonuses(p),(before[0]+atk,before[1]+defense))
            await c.dungeon('enter')
            p.update(dungeon_pos=[9,3],strike_at=0,hp=50)
            await c.dungeon('strike')
            self.assertEqual(p['hp'],50+heal)
            hp = p['dungeon_enemy_hp']
            self.assertEqual(hp,90-14-game.bonuses(p)[0]-extra)
            p['dungeon_next_basic_attack']=0
            await c.dungeon('strike')
            self.assertEqual(p['dungeon_enemy_hp'],hp)
            await c.dungeon('leave')
            self.assertEqual(p['gold'],0)
            self.assertEqual(game.load_character(cls)['chronicle']['paths'],[cls])

    async def test_trades(self):
        c = await self.connect('Aldor')
        await self.campaign(c,1)
        p = c.hero
        for trade,(raw,product,goods) in game.chronicle.TRADES.items():
            p['inventory'][raw]=2
            for verb in ['make','make','make','sell','exchange','sell']:
                await c.send('journal',action=verb+':'+trade)
            self.assertEqual(p['inventory'][goods],1)
            self.assertEqual(p['inventory'][product],0)
            self.assertEqual(p['professions'][trade],50)
        self.assertEqual(game.load_character('Aldor')['gold'],410)

    async def test_world(self):
        c = await self.connect('Aldor')
        p = c.hero
        p.update(x=1735,y=1060)
        for _ in range(2):
            await c.send('open_chest',chest_id='forest_ancient_01')
        self.assertEqual(sum(m['type']=='chest_reward' for m in c.events),1)
        p.update(x=550,y=340)
        wood = dict(kind='wood',x=550,y=360,radius=10,ready_at=0)
        with patch.dict(game.RESOURCE_WORLD,{'tree':wood},clear=True):
            for _ in range(2):
                await c.send('gather',node_id='tree')
            self.assertEqual(p['inventory']['Fragmento de madeira'],3)
        p['inventory']['Fragmento de madeira'] = 6
        with patch.object(game.random,'random', return_value=0):
            for _ in range(2):
                await c.send('craft',recipe='wood_plank')
        self.assertEqual(p['inventory']['Tabua de madeira'],1)
        await c.send('buy',item='Espada de ferro')
        await c.send('equip',item='Espada de ferro')
        self.assertEqual(p['equipment']['weapon'],'Espada de ferro')
        mob = game.new_monster(0,'guardiao',590,395)
        mob.update(x=570,y=360)
        with patch.dict(game.monsters,{'0':mob},clear=True):
            await c.send('class_skill')
            after = mob['hp']
            self.assertLess(after,420)
            await c.send('class_skill')
            self.assertEqual(mob['hp'],after)
        await c.close()
        c = await self.connect('Aldor')
        self.assertEqual(c.hero['equipment']['weapon'],'Espada de ferro')
        self.assertEqual(c.hero['skill_mastery']['Guerreiro'],1)
        self.assertIn('forest_ancient_01',c.hero['chest_cooldowns'])

    async def test_phase_during_warning(self):
        c = await self.connect('Aldor')
        p = c.hero
        game.start_room(p,3)
        p.update(dungeon_enemy_hp=171,dungeon_special_next=0)
        await game.crypt_tick(c.id,p,3,100)
        p['dungeon_enemy_hp'] = 170
        await game.crypt_tick(c.id,p,3,102)
        self.assertEqual(p['hp'],78)

    async def test_old_save(self):
        old = dict(name='Veterano',gold=888,level=9,inventory={'Pocao pequena':17},
                   skill_tree={'Guerreiro':['power']},dungeon_claimed=True,dungeon_stage=4)
        with game.sqlite3.connect(game.DB_PATH) as db:
            db.execute('INSERT INTO characters VALUES(?,?)',('Veterano',json.dumps(old)))
        game.claim_new_character(game.DB_PATH,self.owner,'Veterano')
        c = await self.connect('Veterano')
        for field in ('gold','level','skill_tree','dungeon_claimed','dungeon_stage'):
            self.assertEqual(c.hero[field],old[field])
        self.assertEqual(c.hero['inventory']['Pocao pequena'],17)
        self.assertEqual(c.hero['chronicle'],{})

    async def test_registration_and_owner(self):
        c = Client()
        c.task = asyncio.create_task(game.socket(c))
        self.addAsyncCleanup(c.close)
        await asyncio.wait_for(c.ready.wait(),2)
        await c.send('auth_register',username='Novo',password='curta')
        self.assertEqual(c.events[-1]['type'],'auth_error')
        await c.send('auth_register',username='Novo',password='nova-conta-123')
        await c.send('name',name='Aurora',**{'class':'Mago'})
        await c.send('choose_class',**{'class':'Guerreiro'})
        self.assertEqual(c.hero['combat_class'],'Mago')
        await c.close()
        other = await self.connect('Aldor')
        await other.send('select_hero',name='Aurora')
        self.assertEqual(other.hero['name'],'Aldor')

    def test_incompatible_db(self):
        db = game.DATA_DIR/'parallel.sqlite3'
        with game.sqlite3.connect(db) as conn:
            conn.execute('CREATE TABLE accounts(hero TEXT PRIMARY KEY, salt BLOB, digest BLOB)')
            conn.execute("INSERT INTO accounts VALUES ('Aldor',NULL,NULL)")
        with self.assertRaisesRegex(ValueError,'incompatível'):
            account_security.init_accounts(db)
        with game.sqlite3.connect(db) as conn:
            self.assertEqual(conn.execute('SELECT hero FROM accounts').fetchall(),[('Aldor',)])

    async def test_marks_bank_and_repeat_gear(self):
        c = await self.connect('Aldor')
        p = c.hero
        p.update(rune_watch_quest='completed',bank_items={'Pocao pequena':7})
        for x,y in [game.TESSA,*(mark[:2] for mark in game.VALEDOURO_MARKS),game.TESSA,game.TESSA]:
            p.update(x=x,y=y)
            await c.send('interact')
        self.assertEqual(p['valedouro_marks_step'],4)
        self.assertEqual(p['gold'],100+game.VALEDOURO_REWARD_GOLD)
        p.update(dungeon_stage=4,dungeon_claimed=True,crypt_dry_streak=7,crypt_quest='completed')
        with patch.object(game.random,'random',return_value=.99):
            await self.finish(c)
        await c.close()
        saved = game.load_character('Aldor')
        self.assertEqual(saved['bank_items'],{'Pocao pequena':7})
        self.assertEqual(saved['valedouro_marks_step'],4)
        self.assertEqual(saved['crypt_dry_streak'],0)
        self.assertEqual(saved['crypt_repeat_clears'],1)
        self.assertTrue(saved['gear_bag'])

    async def test_backup_restore(self):
        from backup_local import backup_databases
        from shutil import copyfile
        hero = await self.connect('Aldor')
        await self.campaign(hero)
        hero.hero.update(valedouro_marks_step=3,bank_items={'Erva rara':2})
        await hero.close()
        directory = game.DATA_DIR/'backups'
        backup_databases(directory,[('active',Path(game.DB_PATH))])
        restored = game.DATA_DIR/'restored.sqlite3'
        copyfile(next(directory.glob('*.sqlite3')),restored)
        with patch.object(game,'DB_PATH',str(restored)):
            game.init_db()
            after = await self.connect('Aldor')
            self.assertEqual(after.hero['chronicle']['step'],3)
            self.assertEqual(after.hero['bank_items']['Erva rara'],2)
            self.assertEqual(after.hero['valedouro_marks_step'],3)
            await after.close()

    async def test_duo_final_hit(self):
        a,b = [await self.connect(n) for n in ('Aldor','Borin')]
        for c in (a,b):
            c.hero.update(x=1380,y=1040,crypt_quest='completed',dungeon_stage=3)
        await a.send('journal',action='invite:'+b.id)
        await b.send('journal',action='accept:'+a.id)
        await a.dungeon('enter')
        await b.dungeon('enter')
        for c in (a,b):
            c.hero.update(dungeon_pos=[9,3],dungeon_enemy_hp=1)
        await asyncio.gather(a.dungeon('attack'),b.dungeon('attack'))
        for c in (a,b):
            saved = game.load_character(c.hero['name'])
            self.assertEqual(saved['gold'],700)
            self.assertEqual(saved['crypt_repeat_clears'],0)
            self.assertTrue(saved['dungeon_claimed'])

    def test_world_guardian_names(self):
        bosses = {kind:game.new_monster(i,kind,x,y) for i,(x,y,kind) in enumerate(game.SPAWNS)
                  if kind in ('guardiao','guardiao_tempestade')}
        with patch.object(game,'monsters',bosses):
            names = {m['kind']:(m['display_name'],m['max_hp']) for m in game.public_monsters()}
        self.assertEqual(names,{'guardiao':('Guardião da Ruína',420),
                                'guardiao_tempestade':('Guardião do Sino Partido',680)})
        self.assertIn('Velkran',game.CRYPT_NAMES[-1])

    async def test_guardian_quest_identity(self):
        c = await self.connect('Aldor')
        p = c.hero
        p.update(x=350,y=340,quest='completed',forest_quest='completed',guardian_quest='locked')
        await c.send('interact')
        self.assertIn('Guardião da Ruína',c.events[-1]['text'])
        await game.award_monster_kill(c.id,p,dict(kind='guardiao_tempestade',x=1840,y=860))
        self.assertEqual(p['guardian_quest'],'active')
        self.assertEqual(p['inventory']['Marca da Tempestade'],1)
        self.assertNotIn('Selo das Ruinas',p['inventory'])
        await game.award_monster_kill(c.id,p,dict(kind='guardiao',x=1560,y=1050))
        self.assertEqual(p['guardian_quest'],'ready')
        self.assertEqual(p['inventory']['Selo das Ruinas'],1)
        await c.send('interact')
        self.assertEqual(game.load_character('Aldor')['guardian_quest'],'completed')

    async def test_duo_reconnect_after_room(self):
        """A queda encerra a tentativa, mas preserva a sala de ambos."""
        a = await self.connect('Aldor')
        b = await self.connect('Borin')

        async def enter_pair(first, second):
            for member in (first, second):
                member.hero.update(x=1380, y=1040)
            await first.send('journal', action='invite:'+second.id)
            await second.send('journal', action='accept:'+first.id)
            await first.dungeon('enter')
            await second.dungeon('enter')

        for member in (a, b):
            member.hero['crypt_quest'] = 'completed'
        await enter_pair(a, b)
        a.hero.update(dungeon_pos=[9,3], dungeon_enemy_hp=1)
        await a.dungeon('attack')
        await a.close()
        self.assertFalse(b.hero['dungeon_active'])
        previous_id = a.id
        a = await self.connect('Aldor')
        self.assertNotEqual(a.id, previous_id)
        self.assertNotIn('partner', a.hero)
        await enter_pair(a, b)
        for member in (a, b):
            self.assertTrue(member.hero['dungeon_active'])
            self.assertEqual(member.hero['dungeon_run_stage'], 1)
            self.assertEqual(member.hero['dungeon_enemy_hp'], game.CRYPT_MAX_HP[1])
            self.assertEqual(member.hero['gold'], 100)
            self.assertFalse(member.hero['dungeon_claimed'])

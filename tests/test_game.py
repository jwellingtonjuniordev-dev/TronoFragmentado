import asyncio
import json
import math
import os
import sys
import tempfile
import unittest
from contextlib import closing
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

    async def test_field_routes(self):
        from collections import deque
        a = game.adventure
        for region in a.GATES:
            self.assertFalse(a.walkable(region,False,790,510))
            seen = {a.HOME}
            todo = deque(seen)
            while todo:
                x,y = todo.popleft()
                for pair in [(x+10,y),(x-10,y),(x,y+10),(x,y-10)]:
                    if pair not in seen and a.walkable(region,False,*pair):
                        todo.append(pair)
                        seen.add(pair)
            for x,y in [a.DOORS[region],a.LINK,(650,565),(1060,625),(1420,245)]:
                self.assertTrue(a.walkable(region,False,x,y))
                self.assertTrue(any(abs(x-i)+abs(y-j)<12 for i,j in seen))

    async def test_field_hunts(self):
        a = game.adventure
        one,two = await self.connect('Aldor'),await self.connect('Mira')
        await one.send('adventure',action='enter')
        self.assertNotIn('_field',one.hero)
        one.hero['partner'],two.hero['partner'] = two.id,one.id
        for client in (one,two):
            p = client.hero
            p.update(dungeon_claimed=True,x=410,y=410,hp=500,max_hp=500,
                     chronicle=dict(step=3,rep=10,faction='Vigias do Sino'))
            await client.send('adventure',action='enter')
            f = p['_field']
            f['pos'] = a.LINK
            await client.send('adventure',action='use')
            self.assertEqual(f['region'],'vale')
            p['chronicle']['rep'] = 15
        for region in ('vale','serra'):
            for client in (one,two):
                p = client.hero
                f = p['_field']
                self.assertEqual(f['region'],region)
                f['pos'] = a.DOORS[region]
                await client.send('adventure',action='use')
                self.assertTrue(f['inside'])
                f['pos'] = a.NPC
                await client.send('adventure',action='use')
                f['pos'] = a.EXIT
                await client.send('adventure',action='use')
                await client.send('adventure',action='attack')
                self.assertEqual(f['life'][0],85 if region=='vale' else 110)
                for index,pos in enumerate([(650,565),(1060,625),(1420,245)],1):
                    f['pos'] = pos
                    for _ in range(20):
                        p['_swing'] = 0
                        await client.send('adventure',action='attack')
                        if f['stage'] != index: break
                    self.assertEqual(f['stage'],index+1)
                f['pos'] = a.DOORS[region]
                await client.send('adventure',action='use')
                f['pos'] = a.NPC
                for _ in range(2): await client.send('adventure',action='use')
                self.assertEqual(p['inventory'][a.REWARDS[region]],1)
                if client is one:
                    await client.send('adventure',action='ritual')
                    self.assertFalse(f['duo'])
            gold = [c.hero['gold'] for c in (one,two)]
            await asyncio.gather(*(c.send('adventure',action='ritual') for c in (one,two)))
            for client,prior in zip((one,two),gold):
                saved = game.load_character(client.hero['name'])
                self.assertEqual(saved['gold'],prior+80)
                self.assertIn(region,saved['chronicle']['rituals'])
                f = client.hero['_field']
                f['pos'] = a.EXIT
                await client.send('adventure',action='use')
                f['pos'] = a.LINK
                await client.send('adventure',action='use')
                self.assertNotEqual(region,client.hero['_field']['region'])

    async def test_auto_and_log(self):
        for cls,key in [('Arqueiro','destreza'),('Mago','inteligencia'),('Guerreiro','forca')]:
            c = await self.connect(cls)
            p = c.hero
            p.update(level=3,quest='completed',guardian_quest='ready')
            await c.send('auto_attributes')
            await c.send('auto_attributes')
            self.assertEqual(p['attributes'][key],11)
            self.assertEqual(game.ensure_attributes(p),0)
            await c.send('journal',action='history')
            log = [e['journal'] for e in c.events if 'journal' in e][-1]
            self.assertIn('✓ Caça aos lobos',log)
            self.assertNotIn('✓ O Selo das Ruínas',log)

    async def test_collect_after_reopen(self):
        a,b = await self.connect('Aldor'),await self.connect('Borin')
        a.hero['inventory']['Pele de lobo']=1
        await a.send('drop',item='Pele de lobo')
        b.hero.update(x=a.hero['x'],y=a.hero['y'])
        game.init_db()
        self.assertEqual(len(game.plaza.ground(game.DB_PATH)['items']),1)
        await asyncio.gather(a.send('pickup'),b.send('pickup'))
        self.assertFalse(game.plaza.ground(game.DB_PATH)['items'])
        self.assertEqual(sum(game.load_character(n)['inventory'].get('Pele de lobo',0)
                             for n in ('Aldor','Borin')),1)

    async def test_expired_session(self):
        token = account_security.issue_session(game.DB_PATH,self.owner,60)
        c = Client()
        c.task = asyncio.create_task(game.socket(c))
        self.addAsyncCleanup(c.close)
        await c.ready.wait()
        with patch.object(account_security.time,'time',return_value=game.time.time()+61):
            await c.send('auth_resume',token=token)
        self.assertEqual(c.events[-1]['type'],'auth_error')
        await c.send('auth_login',username='testuser',password='teste-local-123')
        self.assertTrue(any(e['type']=='welcome' for e in c.events))

    async def test_guild_permissions(self):
        a,b,c = [await self.connect(n) for n in ('Aldor','Borin','Corin')]
        a.hero.update(x=780,y=290)
        await a.send('guild',name='Aurora')
        await a.send('social',action='invite',target='Borin')
        await b.send('social',action='accept')
        self.assertEqual(game.social.role(b.hero),'Membro')
        await b.send('social',action='invite',target='Corin')
        self.assertIsNone(game.social.invitation(game.players,c.hero))
        await a.send('social',action='promote',target='Borin')
        self.assertEqual(game.social.role(game.load_character('Borin')),'Oficial')
        await b.send('social',action='invite',target='Corin')
        self.assertIs(game.social.invitation(game.players,c.hero),b.hero)
        await a.send('social',action='demote',target='Borin')
        await c.send('social',action='accept')
        self.assertFalse(c.hero['guild'])
        await a.send('social',action='invite',target='Corin')
        c.hero['_guild_invite']['until']=0
        await c.send('social',action='accept')
        self.assertFalse(c.hero['guild'])
        await b.send('social',action='leave')
        self.assertFalse(game.load_character('Borin')['guild'])
        await a.send('social',action='leave')
        self.assertEqual(a.hero['guild'],'Aurora')

    async def test_social_privacy(self):
        a,b = await self.connect('Aldor'),await self.connect('Borin')
        await a.send('social',action='add',target='borin')
        self.assertEqual(game.load_character('Aldor')['social']['contacts'],['Borin'])
        await a.send('social',action='block',target='Borin')
        self.assertEqual(game.load_character('Aldor')['social']['contacts'],[])
        for channel in ('Mundial','Amigo'):
            b.hero.pop('_chat_at',None)
            await b.send('chat',channel=channel,text='oculto',target='Aldor')
        self.assertFalse(any(e.get('text')=='oculto' for e in a.events))
        await a.send('social',action='unblock',target='Borin')
        b.hero.pop('_chat_at',None)
        await b.send('chat',channel='Amigo',text='visível',target='Aldor')
        self.assertEqual(a.events[-1]['text'],'visível')

    async def test_ground(self):
        a,b = await self.connect('Aldor'),await self.connect('Borin')
        p = a.hero
        name = 'Espada de ferro'
        gear = game.new_gear(name,4)
        gear['enchant'] = 'Furia'
        game.gear_put(p,gear)
        p['inventory'][name] = 1
        await a.send('drop',item=name,gear_id='invalid')
        self.assertIn(gear,p['gear_bag'])
        await a.send('drop',item=name,gear_id=gear['id'])
        self.assertNotIn(gear,p['gear_bag'])
        b.hero.update(x=1500,y=1200)
        await b.send('pickup')
        self.assertNotIn(gear,b.hero['gear_bag'])
        b.hero.update(x=p['x'],y=p['y'])
        await b.send('pickup')
        await a.send('pickup')
        self.assertEqual(game.load_character('Borin')['gear_bag'].count(gear),1)
        self.assertNotIn(gear,game.load_character('Aldor')['gear_bag'])
        p['inventory']['Pele de lobo']=2
        await a.send('drop',item='Pele de lobo')
        self.assertEqual(p['inventory']['Pele de lobo'],1)
        await a.send('pickup')
        self.assertEqual(p['inventory']['Pele de lobo'],2)

    async def test_channels_and_guild(self):
        a,b,c = [await self.connect(n) for n in ('Aldor','Borin','Corin')]
        await a.send('guild',name='Aurora')
        self.assertFalse(a.hero.get('guild'))
        for user in (a,b):
            user.hero.update(x=780,y=290)
            await user.send('guild',name='Aurora' if user is a else 'aurora')
        self.assertEqual(game.load_character('Aldor')['guild'],'Aurora')
        self.assertFalse(b.hero.get('guild'))
        a.hero['partner'],b.hero['partner']=b.id,a.id
        for channel in ('Mundial','Grupo','Amigo','NPC'):
            a.hero.pop('_chat_at',None)
            await a.send('chat',channel=channel,text='Olá',target='Borin')
            def received(client):
                return any(e.get('type')=='chat' and e['channel']==channel for e in client.events)
            self.assertTrue(received(a))
            self.assertEqual(received(b),channel!='NPC')
            self.assertEqual(received(c),channel=='Mundial')

    async def test_rewards(self):
        c = await self.connect('Aldor')
        p = c.hero
        p.update(x=350, y=340, quest='completed', forest_quest='completed',
                 guardian_quest='completed', crypt_quest='ready', skill_tree={'Mago': []})
        for _ in range(2):
            await c.send('interact')
        self.assertEqual((p['gold'], p['level'], p['xp']), (game.STARTING_GOLD+300, 3, 100))
        self.assertEqual(p['inventory']['Fragmento de metal antigo'], 2)
        await self.finish(c)
        await c.close()
        game.init_db()
        c = await self.connect('Aldor')
        await self.finish(c)
        saved = game.load_character('Aldor')
        self.assertEqual((saved['gold'], saved['level'], saved['xp']), (game.STARTING_GOLD+980, 5, 160))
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
        self.assertEqual(p['gold'],game.STARTING_GOLD+150)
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
        for expected in (game.STARTING_GOLD+600,game.STARTING_GOLD+680):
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

    async def test_expedition_isolation(self):
        c = await self.connect('Aldor')
        await self.campaign(c)
        p = c.hero
        await c.send('journal',action='travel:vale')
        p['inventory']['Pele de lobo']=1
        await c.send('drop',item='Pele de lobo')
        self.assertEqual(p['inventory']['Pele de lobo'],1)
        await c.send('journal',action='step:Norte')
        self.assertEqual(game.expedition(p)['cell'],[0,4])
        await c.send('journal',action='step:Leste')
        saved = game.load_character('Aldor')
        self.assertEqual(game.public_player(p)['expedition'],dict(region='vale',cell=[1,4]))
        self.assertEqual(game.expedition(saved),game.expedition(p))
        await c.send('journal',action='return')
        self.assertFalse(game.expedition(p))
        self.assertEqual(p['chronicle']['rep'],10)
        self.assertFalse(p['inventory'].get('Resina lunar'))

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
        self.assertEqual(game.load_character('Aldor')['gold'],game.STARTING_GOLD+310)

    async def test_simultaneous_spawn_can_move(self):
        # Três heróis criados ao mesmo tempo nasciam no mesmo ponto e ficavam presos.
        clients = [await self.connect(n) for n in ('Aldor','Borin','Cael')]
        spots = {(c.hero['x'],c.hero['y']) for c in clients}
        self.assertEqual(len(spots),3)
        for c in clients:
            c.hero.update(x=480.,y=360.)
        starts = [(c.hero['x'],c.hero['y']) for c in clients]
        with patch.dict(game.monsters,{},clear=True):
            for c,(dx,dy) in zip(clients,((1,0),(-1,0),(0,1))):
                for _ in range(3):
                    c.hero['_move_clock'] = None
                    await c.send('move',dx=dx,dy=dy)
        for c,start in zip(clients,starts):
            self.assertGreater(math.dist(start,(c.hero['x'],c.hero['y'])),20)

    async def test_position_restored_on_login(self):
        # O herói volta ao sítio onde saiu; um ponto inválido cai na praça.
        c = await self.connect('Aldor')
        c.hero.update(x=900., y=610.)
        game.save_character(c.hero)
        await c.close()
        c = await self.connect('Aldor')
        self.assertEqual((c.hero['x'], c.hero['y']), (900., 610.))
        c.hero.update(x=-50., y=99999.)
        game.save_character(c.hero)
        await c.close()
        c = await self.connect('Aldor')
        self.assertIn((c.hero['x'], c.hero['y']), game.SPAWN_POINTS)

    async def test_move_rate_limited(self):
        c = await self.connect('Aldor')
        p = c.hero
        with patch.dict(game.monsters,{},clear=True):
            p.update(x=480.,y=600.)
            with patch.object(game.time,'monotonic',return_value=1000.):
                for _ in range(40):
                    await c.send('move',dx=1,dy=0)
        # Rajada máxima de 4 passos de 14 px, nunca 40.
        self.assertLessEqual(p['x']-480.,4*game.SPEED_PER_TICK+.01)
        self.assertGreater(p['x'],480.)

    async def test_buy_other_class_item_refused(self):
        c = await self.connect('Arqueiro')
        p = c.hero
        p.update(x=550,y=340,gold=2000)
        gold = p['gold']
        await c.send('buy',item='Espada de ferro')
        self.assertEqual(p['gold'],gold)
        self.assertNotIn('Espada de ferro',p['inventory'])
        await c.send('buy',item='Arco do Aprendiz')
        self.assertEqual(p['inventory'].get('Arco do Aprendiz'),1)

    async def test_every_item_equips_for_its_classes(self):
        """Cada classe equipa tudo o que lhe pertence e recusa o resto sem perder o item."""
        for cls in game.COMBAT_CLASSES:
            c = await self.connect(cls)
            p = c.hero
            p.update(level=99)
            for item, info in game.ITEMS.items():
                p['inventory'][item] = p['inventory'].get(item, 0) + 1
                p['gear_bag'].append(game.new_gear(item))
                slot = info['slot']
                await c.send('equip', item=item)
                allowed = game.CLASS_EXCLUSIVE_ITEMS.get(item, cls) == cls
                with self.subTest(classe=cls, item=item):
                    if allowed:
                        self.assertEqual(p['equipment'][slot], item)
                        self.assertEqual(p['gear_equipped'][slot]['name'], item)
                    else:
                        self.assertNotEqual(p['equipment'][slot], item)
                        self.assertGreaterEqual(p['inventory'].get(item, 0), 1)
                if allowed:
                    await c.send('unequip', item=item)
                    with self.subTest(classe=cls, item=item, acao='retirar'):
                        self.assertIsNone(p['equipment'][slot])
                        self.assertGreaterEqual(p['inventory'].get(item, 0), 1)
            p['hp'] = 1
            p['inventory']['Pocao pequena'] = 1
            await c.send('use', item='Pocao pequena')
            self.assertEqual(p['hp'], 36)
            p['mana'] = 0
            p['inventory']['Pocao de mana'] = 1
            await c.send('use_mana_potion')
            self.assertGreater(p['mana'], 0)
            await c.close()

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
        with closing(game.sqlite3.connect(game.DB_PATH)) as db, db:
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
        with closing(game.sqlite3.connect(db)) as conn, conn:
            conn.execute('CREATE TABLE accounts(hero TEXT PRIMARY KEY, salt BLOB, digest BLOB)')
            conn.execute("INSERT INTO accounts VALUES ('Aldor',NULL,NULL)")
        with self.assertRaisesRegex(ValueError,'incompatível'):
            account_security.init_accounts(db)
        with closing(game.sqlite3.connect(db)) as conn, conn:
            self.assertEqual(conn.execute('SELECT hero FROM accounts').fetchall(),[('Aldor',)])

    async def test_marks_bank_and_repeat_gear(self):
        c = await self.connect('Aldor')
        p = c.hero
        p.update(rune_watch_quest='completed',bank_items={'Pocao pequena':7})
        for x,y in [game.TESSA,*(mark[:2] for mark in game.VALEDOURO_MARKS),game.TESSA,game.TESSA]:
            p.update(x=x,y=y)
            await c.send('interact')
        self.assertEqual(p['valedouro_marks_step'],4)
        self.assertEqual(p['gold'],game.STARTING_GOLD+game.VALEDOURO_REWARD_GOLD)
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

    async def test_sentinel_and_storm_guardian_quests(self):
        c = await self.connect('Aldor')
        p = c.hero
        p.update(quest='completed', forest_quest='completed', guardian_quest='completed', crypt_quest='completed',
                 dungeon_claimed=True, bell_echo_quest='completed', rune_ruins_quest='completed',
                 rune_watch_quest='completed', valedouro_marks_step=4, level=10)
        p.update(x=game.TESSA[0], y=game.TESSA[1])
        with patch.object(game.random, 'random', return_value=.99):
            await c.send('interact')
            self.assertEqual(p['sentinel_quest'], 'active')
            self.assertEqual(p['storm_quest'], 'locked')
            # Guardião antes do tempo não conta; saqueadores também não.
            for kind in ('guardiao_tempestade', 'saqueador', 'lobo'):
                await game.award_monster_kill(c.id, p, {'kind': kind, 'x': 1700., 'y': 450.})
            self.assertEqual(p['sentinel_kills'], 0)
            self.assertEqual(p['storm_quest'], 'locked')
            for _ in range(game.SENTINEL_QUEST_KILLS):
                await game.award_monster_kill(c.id, p, {'kind': 'sentinela_runica', 'x': 1730., 'y': 455.})
            self.assertEqual(p['sentinel_quest'], 'ready')
            gold = p['gold']
            await c.send('interact')
            self.assertEqual(p['sentinel_quest'], 'completed')
            self.assertEqual(p['gold'], gold + game.SENTINEL_REWARD[1])
            await c.send('interact')
            self.assertEqual(p['storm_quest'], 'active')
            await game.award_monster_kill(c.id, p, {'kind': 'guardiao_tempestade', 'x': 1840., 'y': 860.})
            self.assertEqual(p['storm_quest'], 'ready')
            gold = p['gold']
            await c.send('interact')
            self.assertEqual(p['storm_quest'], 'completed')
            self.assertEqual(p['gold'], gold + game.STORM_REWARD[1])
        await c.close()
        saved = game.load_character('Aldor')
        self.assertEqual(saved['sentinel_quest'], 'completed')
        self.assertEqual(saved['storm_quest'], 'completed')

    async def test_skill_cooldowns_and_mana_limits(self):
        for cls in game.COMBAT_CLASSES:
            p = {'combat_class': cls}
            book = game.skill_book(p)
            self.assertEqual([e['key'] for e in book], [1, 2, 3, 5])
            for entry in book:
                with self.subTest(classe=cls, tecla=entry['key']):
                    self.assertLessEqual(entry['cd'], 4.5)
                    self.assertLessEqual(entry['mana'], 20)
                    self.assertGreater(entry['mana'], 0)
            normal = [e for e in book if e['key'] in (1, 3)]
            for entry in normal:
                self.assertLessEqual(entry['cd'], 3.0)

    async def test_extra_skills_each_class(self):
        casos = {'Guerreiro': 'Giro Cortante', 'Mago': 'Raio Gelido', 'Arqueiro': 'Chuva de Flechas'}
        for cls, label in casos.items():
            c = await self.connect(cls)
            p = c.hero
            p.update(mana=p['max_mana'], hp=p['max_hp'])
            p['equipment']['weapon'] = {'Guerreiro': 'Espada de ferro', 'Mago': 'Cajado do Aprendiz', 'Arqueiro': 'Arco do Aprendiz'}[cls]
            mobs = {}
            for i in range(3):
                mob = game.new_monster(i, 'lobo', 590 + i * 20, 395)
                mob.update(x=p['x'] + 40 + i * 15, y=p['y'], hp=900, max_hp=900)
                mobs[str(i)] = mob
            with self.subTest(classe=cls), patch.dict(game.monsters, mobs, clear=True):
                before = p['mana']
                await c.send('extra_skill', slot=3)
                self.assertLess(mobs['0']['hp'], 900, label)
                self.assertEqual(before - p['mana'], game.EXTRA_SKILLS[cls][3]['mana'])
                hp_after = mobs['0']['hp']
                await c.send('extra_skill', slot=3)            # recarga ainda ativa
                self.assertEqual(mobs['0']['hp'], hp_after)
                mana_after = p['mana']
                await c.send('extra_skill', slot=5)
                if cls == 'Guerreiro':
                    self.assertGreater(p['rage_until'], 0)
                else:
                    self.assertLess(mobs['0']['hp'], hp_after)
                self.assertLess(p['mana'], mana_after)
                if cls == 'Mago':
                    self.assertIn('slow', mobs['0']['effects'])
            await c.close()

    async def test_healing_combat_uses_healing_effect(self):
        """Curas e mana de combate saem como healing_effect (numero), nunca como item_float."""
        c = await self.connect('Guerreiro')
        p = c.hero
        p.update(mana=p['max_mana'], hp=p['max_hp'] - 40)
        p['equipment']['weapon'] = 'Espada de ferro'
        await c.send('extra_skill', slot=5)                     # Brado de Guerra
        heals = [m for m in c.events if m['type'] == 'healing_effect']
        self.assertEqual(len(heals), 1)
        self.assertGreater(heals[0]['amount'], 0)
        self.assertNotIn('kind', heals[0])
        # Vida cheia: nada a curar, nenhuma mensagem.
        p.update(hp=p['max_hp'], mana=p['max_mana'])
        p['skill_ready_at'] = {}
        c.events.clear()
        await c.send('extra_skill', slot=5)
        self.assertFalse([m for m in c.events if m['type'] == 'healing_effect'])
        # Vigor: roubo de vida ao usar a habilidade de classe.
        p.update(hp=p['max_hp'] - 40, mana=p['max_mana'])
        p['skill_tree'] = {'Guerreiro': ['technique']}
        mob = game.new_monster(0, 'guardiao', 590, 395)
        mob.update(x=p['x'] + 20, y=p['y'])
        c.events.clear()
        with patch.dict(game.monsters, {'0': mob}, clear=True):
            await c.send('class_skill')
        heals = [m for m in c.events if m['type'] == 'healing_effect']
        self.assertTrue(heals and heals[0]['amount'] > 0)
        self.assertFalse([m for m in c.events if m['type'] == 'item_float' and '+' in m.get('text', '') and 'HP' in m.get('text', '')])
        await c.close()

    async def test_mage_attunement_emits_mana_effect(self):
        c = await self.connect('Mago')
        p = c.hero
        p.update(mana=p['max_mana'] - 50)
        p['equipment']['weapon'] = 'Cajado do Aprendiz'
        p['skill_tree'] = {'Mago': ['technique']}
        mob = game.new_monster(0, 'lobo', 590, 395)
        mob.update(x=p['x'] + 40, y=p['y'], hp=900, max_hp=900)
        with patch.dict(game.monsters, {'0': mob}, clear=True):
            await c.send('class_skill')
        gains = [m for m in c.events if m['type'] == 'healing_effect' and m.get('kind') == 'mana']
        self.assertEqual(len(gains), 1)
        self.assertGreater(gains[0]['amount'], 0)
        self.assertFalse([m for m in c.events if m['type'] == 'item_float' and 'MP' in m.get('text', '')])
        await c.close()

    async def test_extra_skill_needs_weapon_mana_and_known_slot(self):
        c = await self.connect('Aldor')
        p = c.hero
        p.update(mana=100)
        p['equipment']['weapon'] = None
        p['gear_equipped'] = {}
        mob = game.new_monster(0, 'lobo', 590, 395)
        mob.update(x=p['x'] + 40, y=p['y'], hp=500, max_hp=500)
        with patch.dict(game.monsters, {'0': mob}, clear=True):
            await c.send('extra_skill', slot=3)
            self.assertEqual(mob['hp'], 500)                   # sem arma
            p['equipment']['weapon'] = 'Espada de ferro'
            p['mana'] = 1
            await c.send('extra_skill', slot=3)
            self.assertEqual(mob['hp'], 500)                   # sem mana
            p['mana'] = 100
            await c.send('extra_skill', slot=4)
            await c.send('extra_skill', slot=99)
            self.assertEqual(mob['hp'], 500)                   # slots inexistentes
        await c.close()

    async def test_mana_regenerates(self):
        c = await self.connect('Aldor')
        p = c.hero
        p['mana'] = 10
        game.regen_mana(p)
        self.assertEqual(p['mana'], 10 + game.MANA_REGEN_PER_PULSE)
        p['mana'] = p['max_mana']
        game.regen_mana(p)
        self.assertEqual(p['mana'], p['max_mana'])
        await c.close()

    async def connect_with(self, name, **extra):
        c = Client()
        c.task = asyncio.create_task(game.socket(c))
        self.addAsyncCleanup(c.close)
        await asyncio.wait_for(c.ready.wait(), 2)
        await c.send('auth_login', username='testuser', password='teste-local-123')
        await c.send('name', name=name, **{'class': 'Mago'}, **extra)
        return c

    async def test_gender_chosen_at_creation_and_persisted(self):
        c = await self.connect_with('Elara', gender='feminino')
        self.assertEqual(c.hero['gender'], 'feminino')
        self.assertEqual(game.public_player(c.hero)['gender'], 'feminino')
        self.assertIn('gender', game.SAVE_FIELDS)
        await c.close()
        again = await self.connect_with('Elara', gender='masculino')   # tentar mudar depois não tem efeito
        self.assertEqual(again.hero['gender'], 'feminino')
        await again.close()
        self.assertEqual(game.load_character('Elara')['gender'], 'feminino')

    async def test_gender_defaults_and_validation(self):
        for name, extra, expected in (('Brenno', {}, 'masculino'), ('Cesar', {'gender': 'xyz'}, 'masculino'),
                                      ('Dora', {'gender': 'FEMININO'}, 'feminino')):
            with self.subTest(name=name):
                c = await self.connect_with(name, **extra)
                self.assertEqual(c.hero['gender'], expected)
                await c.close()

    async def test_old_hero_gets_new_quest_defaults(self):
        c = await self.connect('Aldor')
        for key in ('sentinel_quest', 'sentinel_kills', 'storm_quest'):
            self.assertIn(key, game.SAVE_FIELDS)
            self.assertIn(key, c.hero)
        self.assertEqual(c.hero['sentinel_quest'], 'locked')
        await c.close()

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
            self.assertEqual(saved['gold'],game.STARTING_GOLD+600)
            self.assertEqual(saved['crypt_repeat_clears'],0)
            self.assertTrue(saved['dungeon_claimed'])

    def test_world_guardian_names(self):
        bosses = {kind:game.new_monster(i,kind,x,y) for i,(x,y,kind) in enumerate(game.SPAWNS)
                  if kind in ('guardiao','guardiao_tempestade')}
        with patch.object(game,'monsters',bosses):
            names = {m['kind']:(m['display_name'],m['max_hp']) for m in game.public_monsters()}
        self.assertEqual(names,{'guardiao':('Guardião da Ruína',420),
                                'guardiao_tempestade':('Guardião do Sino Partido',2400)})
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
            self.assertEqual(member.hero['gold'], game.STARTING_GOLD)
            self.assertFalse(member.hero['dungeon_claimed'])

    async def test_campaign_from_registration(self):
        """Virtual combat clock. Travel is skipped, never progression or rewards."""
        from types import SimpleNamespace
        import random
        import time

        for cls in game.COMBAT_CLASSES:
            clock = SimpleNamespace(now=1000.,time=time.time)
            clock.monotonic = lambda: clock.now
            with self.subTest(cls=cls), patch.object(game,'time',clock), \
                 patch.object(game,'random',random.Random(87)), patch.dict(game.monsters,{},clear=True):
                c = Client()
                c.task = asyncio.create_task(game.socket(c))
                self.addAsyncCleanup(c.close)
                await asyncio.wait_for(c.ready.wait(),2)
                await c.send('auth_register',username=cls,password='teste-local-123')
                await c.send('name',name=cls,create_only=True,**{'class':cls})
                p = c.hero
                self.assertEqual((p['level'],p['gold'],p['combat_class']),(1,game.STARTING_GOLD,cls))
                report = {}

                async def talk(n=1,point=game.TESSA):
                    p['x'],p['y'] = point
                    for _ in range(n):
                        await c.send('interact')

                async def hunt(kind,count):
                    hits = 0
                    for i in range(count):
                        mob = game.new_monster(i,kind,590,395)
                        game.monsters.clear()
                        game.monsters[mob['id']] = mob
                        p.update(x=mob['x']-40,y=mob['y'])
                        for _ in range(50):
                            await c.send('attack',target_id=mob['id'])
                            hits += 1
                            clock.now += .6
                            if not mob['alive']:
                                break
                        self.assertFalse(mob['alive'])
                    return hits

                async def crypt():
                    p.update(x=1380,y=1040)
                    await c.dungeon('enter')
                    hits = pots = 0
                    start = clock.now
                    for tick in range(240):
                        if not p.get('dungeon_active'):
                            break
                        stage = p['dungeon_run_stage']
                        await game.crypt_tick(c.id,p,stage,clock.now)
                        if p['hp'] <= 60:
                            before = p['inventory'].get('Pocao pequena',0)
                            await c.dungeon('heal')
                            pots += before-p['inventory'].get('Pocao pequena',0)
                        gap = sum(abs(a-b) for a,b in zip(p['dungeon_pos'],p['dungeon_enemy_pos']))
                        if gap > {'Guerreiro':1,'Mago':2,'Arqueiro':3}[cls]:
                            await c.dungeon('walk',dx=1,dy=0)
                        elif clock.now >= p['dungeon_next_basic_attack']:
                            await c.dungeon('attack')
                            hits += 1
                        clock.now += .4
                    self.assertFalse(p['dungeon_active'])
                    self.assertTrue(p['dungeon_claimed'])
                    return (hits,round(clock.now-start,1),pots,p['gold'])

                await talk()
                report['lobos'] = await hunt('lobo',3)
                await talk(2)
                for i,(x,y) in enumerate([(1735,1060),(1170,1010)],1):
                    p.update(x=x,y=y)
                    await c.send('open_chest',chest_id=f'forest_ancient_0{i}')
                await talk(2)
                report['ruina'] = await hunt('guardiao',1)
                await talk(2)
                portal = (1380,1040)
                await talk(point=portal)
                report['ecos'] = await hunt('saqueador',3)
                await talk()
                self.assertEqual(p['crypt_quest'],'completed')
                report['entrada'] = (p['level'],p['gold'])
                report['cripta'] = await crypt()
                await talk(3)
                await talk(point=portal)
                await talk(2)
                report['vigilia'] = await hunt('saqueador',5)
                await talk(2)
                for x,y,*_ in game.VALEDOURO_MARKS:
                    await talk(point=(x,y))
                await talk()
                self.assertEqual(p['valedouro_marks_step'],4)
                trees = {str(i):dict(kind='wood',x=550+i*30,y=360,radius=10,ready_at=0) for i in range(2)}
                with patch.dict(game.RESOURCE_WORLD,trees,clear=True):
                    p.update(x=550,y=340)
                    for tree in trees:
                        await c.send('gather',node_id=tree)
                for (_,x,y,_),key in zip(game.chronicle.STOPS,['talk0','talk1','oath0']):
                    p.update(x=x,y=y)
                    await c.send('journal',action=key)
                report['juramento'] = p['gold']
                for region,trade in [('vale','Alquimia'),('serra','Lapidação')]:
                    await self.trail(c,region)
                    await c.send('journal',action='make:'+trade)
                    await c.send('journal',action='sell:'+trade)
                self.assertEqual(p['gold'],report['juramento']+130)
                await c.send('journal',action='promote')
                self.assertEqual(game.chronicle.mastery(p)[0],game.chronicle.PATHS[cls][0])
                report['especializacao'] = p['gold']
                report['repeticao'] = await crypt()
                self.assertEqual(p['gold'],report['especializacao']+80)
                await c.close()
                saved = game.load_character(cls)
                self.assertEqual(saved['crypt_repeat_clears'],1)
                self.assertEqual(saved['chronicle']['paths'],[cls])
                self.assertEqual(saved['journey']['contracts'],130)
                self.assertEqual(saved['chronicle']['completed'],{'Vale das Brumas':1,'Serra do Eco':1,'Contrato de Alquimia':1,'Contrato de Lapidação':1})
                self.assertEqual(saved['journey']['repeats'],80)
                self.assertEqual(saved['journey']['heals'],report['cripta'][2]+report['repeticao'][2])
                print('Campanha',cls,report)

    async def test_orders_both_factions(self):
        for i,(name,region,trade,title) in enumerate([
            ('Aldor','serra','Lapidação','Voz do Sino'),
            ('Borin','vale','Alquimia','Mestre das Pontes')]):
            c = await self.connect(name)
            await self.campaign(c,i)
            await c.send('journal',action='accept_order')
            self.assertNotIn('commission',c.hero['chronicle'])
            await self.trail(c,'vale')
            await self.trail(c,'serra')
            await c.send('journal',action='accept_order')
            _,x,y,_ = game.chronicle.STOPS[2-i]
            c.hero.update(x=x,y=y)
            await c.send('journal',action='deliver_order')
            self.assertEqual(c.hero['chronicle']['commission'],'active')
            await c.send('journal',action='make:'+trade)
            c.hero.update(x=300,y=300)
            await c.send('journal',action='deliver_order')
            self.assertEqual(c.hero['chronicle']['rep'],20)
            c.hero.update(x=x,y=y)
            for _ in range(2):
                await c.send('journal',action='deliver_order')
            await c.close()
            saved = game.load_character(name)
            self.assertEqual(saved['chronicle']['rep'],30)
            self.assertEqual(saved['chronicle']['honor'],title)
            self.assertEqual(saved['inventory'][game.chronicle.TRADES[trade][1]],0)
            self.assertEqual(saved['gold'],game.STARTING_GOLD+150)

    async def test_journey_clock(self):
        from types import SimpleNamespace
        import time
        clock = SimpleNamespace(now=500.,time=time.time)
        clock.monotonic = lambda:clock.now
        with patch.object(game,'time',clock):
            c = await self.connect('Aldor')
            c.hero.update(x=350,y=340)
            await c.send('interact')
            clock.now += 65
            await c.close()
            clock.now += 5000
            c = await self.connect('Aldor')
            clock.now += 5
            await c.send('journal',action='history')
            self.assertIn('01:10',c.events[-1]['journal'])
            await c.send('journal',action='history')
            self.assertIn('history',c.events[-1]['options'])

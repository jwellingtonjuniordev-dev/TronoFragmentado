r"""Playtest Trono Fragmentado com três perfis de jogador via WebSocket real.

Uso (Windows, a partir da raiz):
  set TRONO_DATA_DIR=%TEMP%\trono-playtest   (NUNCA a pasta dos jogadores)
  server\.venv\Scripts\python.exe -m uvicorn main:app --app-dir server --port 8765
  server\.venv\Scripts\python.exe tests\playtest_perfis.py 8765 server resultado.json
Cria as contas novato01, speedrunner e domingueira e joga em paralelo:
iniciante (Guerreiro, anda em linha reta, não bebe poções), pró (Arqueiro, rota
otimizada + sondagens de trapaça) e casual (Mago, duas sessões curtas com reconexão).
"""
import asyncio, json, math, os, random, sys, time
import websockets

PORT, SERVER_DIR, OUT = int(sys.argv[1]), sys.argv[2], sys.argv[3]
sys.path.insert(0, SERVER_DIR)
import main as world  # só para ler geometria e constantes (sem iniciar o servidor)

GENDER = os.getenv('PERFIS_GENDER', 'masculino')  # feminino: as três contas criam heroínas
URI = f'ws://127.0.0.1:{PORT}/ws'
TESSA, SMITH = world.TESSA, world.BLACKSMITH
CHESTS = {'forest_ancient_01': (1735., 1060.), 'forest_ancient_02': (1170., 1010.), 'valley_supply_01': (1030., 665.)}


class Bot:
    def __init__(self, persona, user, hero, cls):
        self.persona, self.user, self.hero, self.cls = persona, user, hero, cls
        self.log, self.findings, self.notices = [], [], []
        self.profile, self.me, self.monsters = {}, {}, {}
        self.id = None
        self.others = {}
        self.stuck_log = []
        self.token = None
        self.stats = dict(moves=0, attacks=0, kills=0, deaths=0, potions=0, stuck=0, msgs=0)
        self.t0 = time.monotonic()

    def note(self, text):
        stamp = f'{time.monotonic()-self.t0:6.1f}s'
        self.log.append(f'[{stamp}] {text}')
        print(f'{self.persona:9} {stamp} {text}', flush=True)

    def find(self, sev, text):
        self.findings.append(dict(severidade=sev, texto=text))
        self.note(f'!! {sev}: {text}')

    # ---------- rede ----------
    async def connect(self):
        self.ws = await websockets.connect(URI, max_size=2**24)
        self.reader = asyncio.create_task(self.read())

    async def read(self):
        try:
            async for raw in self.ws:
                m = json.loads(raw)
                self.stats['msgs'] += 1
                t = m.get('type')
                if t == 'welcome':
                    self.id = m['id']
                    for mon in m.get('monsters', []): self.monsters[str(mon['id'])] = mon
                elif t == 'auth_ok' and m.get('token'):
                    self.token = m['token']
                elif t == 'auth_error':
                    self.notices.append('AUTH: ' + m.get('text', ''))
                elif t == 'profile':
                    before = self.profile.get('hp')
                    self.profile = m
                elif t == 'guardian_dash_warning':
                    self.stats['investidas'] = self.stats.get('investidas', 0) + 1
                elif t == 'monster_attack' and m.get('target_id') == self.id and m.get('kind') == 'guardiao':
                    self.stats['dano_guardiao'] = self.stats.get('dano_guardiao', 0) + int(m.get('damage', 0))
                elif t == 'guardian_pulse_resolved':
                    for h in m.get('hits', []):
                        if h.get('target_id') == self.id: self.stats['dano_guardiao'] = self.stats.get('dano_guardiao', 0) + int(h.get('damage', 0))
                elif t == 'monsters':
                    self.monsters = {str(x['id']): x for x in m['monsters']}
                elif t in ('state', 'join'):
                    pl = m.get('player', {})
                    if pl.get('id') == self.id: self.me = pl
                    else: self.others[pl.get('id')] = pl
                elif t in ('notice', 'npc'):
                    self.notices.append((m.get('name', '') + ': ' if t == 'npc' else '') + m.get('text', ''))
                    txt = m.get('text', '')
                    if 'derrotado' in txt.lower():
                        self.stats['deaths'] += 1
                        self.note(f'MORREU: {txt}')
        except websockets.ConnectionClosed:
            pass

    async def send(self, kind, **a):
        await self.ws.send(json.dumps(dict(type=kind, **a)))

    async def wait_for(self, pred, timeout=3.0):
        end = time.monotonic() + timeout
        while time.monotonic() < end:
            if pred(): return True
            await asyncio.sleep(0.05)
        return False

    async def close(self):
        await self.ws.close()
        self.reader.cancel()

    # ---------- utilitários de jogo ----------
    @property
    def pos(self):
        return float(self.me.get('x', 480)), float(self.me.get('y', 360))

    def dist(self, target):
        x, y = self.pos
        return math.hypot(x - target[0], y - target[1])

    async def step(self, dx, dy, rate=0.05):
        await self.send('move', dx=dx, dy=dy)
        self.stats['moves'] += 1
        await asyncio.sleep(rate)

    async def walk_straight(self, target, stop=40, budget=20.0, rate=0.05):
        """Anda em linha reta como quem só aperta WASD na direção do alvo."""
        end = time.monotonic() + budget
        last, still = self.pos, 0
        while self.dist(target) > stop and time.monotonic() < end:
            x, y = self.pos
            d = math.hypot(target[0] - x, target[1] - y) or 1
            await self.step((target[0] - x) / d, (target[1] - y) / d, rate)
            if math.hypot(self.pos[0] - last[0], self.pos[1] - last[1]) < 1:
                still += 1
            else:
                still = 0
            last = self.pos
            if still == 20:
                x, y = self.pos
                near = [f"jogador {o.get('id','')[:4]}@{o['x']:.0f},{o['y']:.0f}" for o in self.others.values() if math.hypot(o['x']-x,o['y']-y) < 40]
                near += [f"{m['kind']}@{m['x']:.0f},{m['y']:.0f}" for m in self.monsters.values() if m.get('alive') and math.hypot(m['x']-x,m['y']-y) < 40]
                static = world.blocked(x+(target[0]-x)/max(1,math.hypot(target[0]-x,target[1]-y))*14, y+(target[1]-y)/max(1,math.hypot(target[0]-x,target[1]-y))*14, include_entities=False)
                self.stuck_log.append((round(x), round(y), static, near))
                return False  # preso
        await self.send('move', dx=0, dy=0)
        return self.dist(target) <= stop

    def path(self, target):
        """BFS em grelha de 20 px usando a geometria do servidor (só estática)."""
        G = 20
        start = (round(self.pos[0] / G), round(self.pos[1] / G))
        goal = (round(target[0] / G), round(target[1] / G))
        free = lambda c: not world.blocked(c[0] * G, c[1] * G, include_entities=False)
        from collections import deque
        prev, q = {start: None}, deque([start])
        while q:
            c = q.popleft()
            if abs(c[0] - goal[0]) + abs(c[1] - goal[1]) <= 2:
                out = []
                while c: out.append((c[0] * G, c[1] * G)); c = prev[c]
                return out[::-1]
            for d in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
                n = (c[0] + d[0], c[1] + d[1])
                if n not in prev and 0 < n[0] < 96 and 0 < n[1] < 64 and free(n):
                    prev[n] = c; q.append(n)
        return [target]

    async def walk_smart(self, target, stop=40, budget=25.0):
        for wp in self.path(target)[1::2] + [target]:
            if self.dist(target) <= stop: break
            if not await self.walk_straight(wp, stop=14, budget=budget / 4):
                # desvia de uma entidade (lobo, jogador) e tenta de novo
                await self.walk_straight((self.pos[0] + random.choice((-40, 40)), self.pos[1] + random.choice((-40, 40))), stop=5, budget=1)
        await self.send('move', dx=0, dy=0)
        return self.dist(target) <= stop

    def nearest(self, kind=None, maxd=9999):
        alive = [m for m in self.monsters.values() if m.get('alive') and (kind is None or m['kind'] == kind)]
        alive = [m for m in alive if self.dist((m['x'], m['y'])) <= maxd]
        return min(alive, key=lambda m: self.dist((m['x'], m['y'])), default=None)

    async def drink_if(self, ratio):
        p = self.profile
        if p and p['hp'] < p['max_hp'] * ratio:
            for pot in ('Pocao media', 'Pocao pequena'):
                if p['inventory'].get(pot, 0) > 0:
                    await self.send('use', item=pot)
                    self.stats['potions'] += 1
                    self.note(f'bebeu {pot} com {p["hp"]}/{p["max_hp"]} HP')
                    await asyncio.sleep(0.3)
                    return True
        return False

    def kill_count(self):
        inv = self.profile.get('inventory', {})
        return sum(inv.get(k, 0) for k in ('Pele de lobo', 'Retalho de tecido', 'Selo das Ruinas', 'Lasca de runa'))

    async def hunt(self, kind, count_needed, *, aim=True, potion_at=0.35, use_skill=False, budget=90, kite=False):
        start_kills = self.kill_count()
        end = time.monotonic() + budget
        rng = {'Guerreiro': 60, 'Mago': 118, 'Arqueiro': 140}[self.cls]
        while time.monotonic() < end and self.kill_count() - start_kills < count_needed:
            if potion_at: await self.drink_if(potion_at)
            target = self.nearest(kind)
            if not target:
                await asyncio.sleep(0.5); continue
            tpos = (target['x'], target['y'])
            if self.dist(tpos) > rng:
                ok = await (self.walk_smart(tpos, stop=rng - 10, budget=8) if aim else self.walk_straight(tpos, stop=rng - 10, budget=8))
                if not ok:
                    self.stats['stuck'] += 1
                continue
            if kite and self.dist(tpos) < 60:
                x, y = self.pos
                d = self.dist(tpos) or 1
                for _ in range(4): await self.step((x - tpos[0]) / d, (y - tpos[1]) / d)
            if use_skill:
                await self.send('class_skill')
            await self.send('attack', target_id=str(target['id']) if aim else '')
            self.stats['attacks'] += 1
            await asyncio.sleep(0.6)
        got = self.kill_count() - start_kills
        self.stats['kills'] += got
        return got

    async def login_and_create(self, register=True):
        await self.connect()
        await asyncio.sleep(0.3)
        await self.send('auth_register' if register else 'auth_login', username=self.user, password='senha-teste-123')
        if not await self.wait_for(lambda: self.id is not None, 5):
            self.find('alta', f'login falhou: {self.notices[-3:]}')
            return False
        await self.send('name', name=self.hero, **{'class': self.cls}, gender=GENDER, create_only=register)
        ok = await self.wait_for(lambda: self.profile.get('name') == self.hero, 5)
        await asyncio.sleep(0.4)
        if ok and register and self.profile.get('gender') != GENDER:
            self.find('alta', f"género guardado {self.profile.get('gender')!r}, esperado {GENDER!r}")
        return ok

    def summary(self):
        p = self.profile
        return dict(nivel=p.get('level'), xp=p.get('xp'), ouro=p.get('gold'), hp=f"{p.get('hp')}/{p.get('max_hp')}",
                    missao_lobos=p.get('quest'), missao_floresta=p.get('forest_quest'), kills_total=p.get('kills'),
                    inventario=p.get('inventory'), equipamento=p.get('equipment'))


# ================= PERFIS =================
async def iniciante(b: Bot):
    b.note('cria conta e herói Guerreiro, sem ler nada')
    if not await b.login_and_create(): return
    s = b.profile
    b.note(f'entrou: nível {s["level"]}, {s["hp"]} HP, {s["gold"]} ouro, inventário {s["inventory"]}')
    # 1) Não sabe onde está a Tessa; anda pelo mapa a esmo
    for _ in range(3):
        await b.walk_straight((b.pos[0] + random.uniform(-200, 200), b.pos[1] + random.uniform(-150, 150)), budget=3)
    # 2) Aperta "atacar" sem ninguém por perto
    await b.send('attack'); await asyncio.sleep(0.4)
    b.note(f'atacou o vazio -> "{b.notices[-1] if b.notices else ""}"')
    # 3) Vai direto a um lobo em linha reta, sem mirar, sem poção
    got = await b.hunt('lobo', 3, aim=False, potion_at=0, budget=60)
    b.note(f'caçou sem missão ativa: {got} lobos, {b.stats["deaths"]} mortes, preso {b.stats["stuck"]}x')
    # 4) Descobre a Tessa (anda em linha reta até ela)
    reached = await b.walk_straight(TESSA, stop=55, budget=25)
    if not reached:
        b.find('média', f'iniciante andando em linha reta ficou preso a caminho da Tessa em {tuple(round(v) for v in b.pos)}')
        await b.walk_smart(TESSA, stop=55)
    await b.send('interact'); await asyncio.sleep(0.5)
    b.note(f'Tessa: "{b.notices[-1]}"')
    if s.get('kills', 0) >= 3 and b.profile.get('quest') == 'active':
        b.note('lobos mortos ANTES de aceitar a missão contam para a missão')
    await b.send('interact'); await asyncio.sleep(0.5)
    b.note(f'Tessa de novo: "{b.notices[-1]}" (missão={b.profile.get("quest")})')
    got = await b.hunt('lobo', 3, aim=False, potion_at=0, budget=70)
    await b.walk_smart(TESSA, stop=55)
    await b.send('interact'); await asyncio.sleep(0.6)
    b.note(f'entrega: "{b.notices[-1]}" missão={b.profile.get("quest")}')
    # 5) Tenta usar habilidade sem arma
    await b.send('class_skill'); await asyncio.sleep(0.4)
    b.note(f'habilidade 4 sem arma -> "{b.notices[-1]}"')
    # 6) Erra o nome ao tentar trocar de herói
    await b.send('select_hero', name='xx'); await asyncio.sleep(0.4)
    b.note(f'seleciona herói inválido -> "{b.notices[-1]}"')


async def pro(b: Bot):
    b.note('cria Arqueiro, rota otimizada + sondagens de exploits')
    if not await b.login_and_create(): return
    await b.walk_smart(TESSA, stop=55); await b.send('interact'); await asyncio.sleep(0.4)
    b.note(f'Tessa em {time.monotonic()-b.t0:.1f}s: "{b.notices[-1]}" missão={b.profile.get("quest")}')
    await b.send('auto_attributes'); await asyncio.sleep(0.3)
    got = await b.hunt('lobo', 3, aim=True, potion_at=0.45, budget=60, kite=True)
    await b.walk_smart(TESSA, stop=55); await b.send('interact'); await asyncio.sleep(0.5)
    b.note(f'missão dos lobos: {b.profile.get("quest")} em {time.monotonic()-b.t0:.1f}s (nível {b.profile.get("level")})')
    await b.send('interact'); await asyncio.sleep(0.4)  # aceita floresta
    for cid in ('valley_supply_01', 'forest_ancient_02'):
        ok = await b.walk_smart(CHESTS[cid], stop=70, budget=30)
        await b.send('open_chest', chest_id=cid); await asyncio.sleep(0.4)
        b.note(f'baú {cid}: chegou={ok} -> "{b.notices[-1]}"')
        await b.send('open_chest', chest_id=cid); await asyncio.sleep(0.3)
        b.note(f'reabrir baú imediatamente -> "{b.notices[-1]}"')
    await b.walk_smart(TESSA, stop=55); await b.send('interact'); await asyncio.sleep(0.5)
    b.note(f'missão floresta: {b.profile.get("forest_quest")} (nível {b.profile.get("level")}, ouro {b.profile.get("gold")})')

    # ---- sondagens de exploit ----
    # a) speed hack: 2 s a 20 msg/s (cliente real) contra 2 s a ~500 msg/s
    async def speed(rate, direction):
        await b.walk_smart((480, 395), stop=20)  # praça: sem monstros no caminho
        x0, y0, t = b.pos[0], b.pos[1], time.monotonic()
        while time.monotonic() - t < 2.0:
            await b.send('move', dx=direction[0], dy=direction[1]); await asyncio.sleep(rate)
        await asyncio.sleep(0.3)
        return math.hypot(b.pos[0] - x0, b.pos[1] - y0) / 2.0
    # um obstáculo ou monstro no caminho dá uma medição falsa: tenta outra direção até haver movimento
    normal, fast = 0.0, 0.0
    for direction in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        normal = await speed(0.05, direction)
        if normal >= 150:
            fast = await speed(0.002, direction)
            break
    if fast == 0.0:
        b.find('baixa', 'medição de velocidade inconclusiva: o herói não se moveu em nenhuma direção')
    b.note(f'velocidade sustentada: cliente normal {normal:.0f} px/s, cliente modificado {fast:.0f} px/s')
    if fast > max(normal, 1) * 1.6:
        b.find('alta', f'speed hack: mensagens "move" sem limite de ritmo ({normal:.0f} vs {fast:.0f} px/s)')
    # b) entradas inválidas
    hp0 = dict(b.profile)
    for bad in (dict(dx='NaN', dy=0), dict(dx=1e308, dy=1e308), dict(dx=None, dy=None)):
        await b.send('move', **bad)
    await b.send('sell', item='Pocao pequena', quantity=-50)
    await b.send('buy', item='Espada de ferro')  # longe do ferreiro
    await b.send('attack', target_id='999999')
    await b.send('open_chest', chest_id='forest_ancient_01')  # longe do baú
    await b.send('use', item='Pocao completa')
    await asyncio.sleep(0.8)
    alive = not b.ws.close_code
    b.note(f'entradas inválidas: conexão viva={alive}, ouro {hp0.get("gold")}->{b.profile.get("gold")}, últimos avisos {b.notices[-3:]}')
    if not alive: b.find('alta', 'conexão caiu após entrada inválida')
    if b.profile.get('gold', 0) > hp0.get('gold', 0): b.find('alta', 'ganhou ouro com entrada inválida')
    # c) compra legítima de equipamento
    await b.walk_smart(SMITH, stop=70)
    await b.send('buy', item='Espada de ferro'); await asyncio.sleep(0.4)
    await b.send('equip', item='Espada de ferro'); await asyncio.sleep(0.4)
    b.note(f'ferreiro: "{b.notices[-2]}" / "{b.notices[-1]}"')
    # d) mesma conta, mesmo herói em 2 conexões
    twin = Bot('pro-2', b.user, b.hero, b.cls)
    await twin.connect(); await asyncio.sleep(0.2)
    await twin.send('auth_login', username=b.user, password='senha-teste-123')
    await twin.wait_for(lambda: twin.id is not None, 4)
    await twin.send('select_hero', name=b.hero); await asyncio.sleep(0.6)
    b.note(f'login duplo do mesmo herói -> "{twin.notices[-1] if twin.notices else "sem resposta"}"')
    if twin.profile.get('name') == b.hero:
        b.find('alta', 'mesmo herói carregado em duas conexões ao mesmo tempo (risco de duplicação)')
    await twin.close()
    # e) guardião (teste de dificuldade)
    lvl = b.profile.get('level')
    g = b.nearest('guardiao')
    if g:
        hp_before, deaths_before = b.profile['hp'], b.stats['deaths']
        await b.hunt('guardiao', 1, aim=True, potion_at=0.5, use_skill=True, budget=45, kite=True)
        b.note(f'Guardião da Ruína no nível {lvl}: hp do chefe agora {b.monsters.get(str(g["id"]),{}).get("hp")}, mortes {b.stats["deaths"]-deaths_before}, dano sofrido {b.stats.get("dano_guardiao", 0)}, investidas {b.stats.get("investidas", 0)}')
        if b.cls == 'Arqueiro' and b.stats.get('dano_guardiao', 0) == 0:
            b.find('media', 'Guardião: o Arqueiro venceu sem sofrer dano (andar para trás ainda funciona)')


async def casual(b: Bot):
    b.note('cria Mago, joga em sessões curtas')
    if not await b.login_and_create(): return
    # sessão 1: conversa, mata 1 lobo, colhe algo e sai
    await b.walk_smart(TESSA, stop=55); await b.send('interact'); await asyncio.sleep(0.4)
    await b.hunt('lobo', 1, aim=True, potion_at=0.3, budget=40)
    nodes = b.profile.get('resource_nodes', [])
    if nodes:
        n = min(nodes, key=lambda n: b.dist((n['x'], n['y'])))
        await b.walk_smart((n['x'], n['y']), stop=45, budget=20)
        await b.send('gather', node_id=n['id']); await asyncio.sleep(0.5)
        b.note(f'colheita {n["kind"]}: "{b.notices[-1]}"')
    snap = dict(level=b.profile['level'], xp=b.profile['xp'], gold=b.profile['gold'], kills=b.profile['kills'],
                quest=b.profile['quest'], inv=dict(b.profile['inventory']), pos=b.pos)
    token = b.token
    b.note(f'sai do jogo (sessão 1): {snap}')
    await b.close(); await asyncio.sleep(2)
    # sessão 2: volta com o token salvo (como o cliente faz) e seleciona o herói
    b.me, b.profile, b.id = {}, {}, None
    await b.connect(); await asyncio.sleep(0.2)
    await b.send('auth_resume', token=token)
    if not await b.wait_for(lambda: b.id is not None, 4):
        b.find('média', 'retomar sessão com token falhou; precisou de senha')
        await b.close(); await b.connect(); await asyncio.sleep(0.2)
        await b.send('auth_login', username=b.user, password='senha-teste-123')
        await b.wait_for(lambda: b.id is not None, 4)
    await b.send('list_heroes'); await asyncio.sleep(0.3)
    await b.send('select_hero', name=b.hero)
    await b.wait_for(lambda: b.profile.get('name') == b.hero, 4); await asyncio.sleep(0.4)
    now = dict(level=b.profile['level'], xp=b.profile['xp'], gold=b.profile['gold'], kills=b.profile['kills'],
               quest=b.profile['quest'], inv=dict(b.profile['inventory']), pos=b.pos)
    lost = {k: (snap[k], now[k]) for k in snap if k != 'pos' and snap[k] != now[k]}
    b.note(f'voltou (sessão 2): diferenças={lost or "nenhuma"}, posição {tuple(round(v) for v in snap["pos"])} -> {tuple(round(v) for v in now["pos"])}')
    if lost: b.find('alta', f'progresso perdido ao reconectar: {lost}')
    if math.hypot(snap['pos'][0] - now['pos'][0], snap['pos'][1] - now['pos'][1]) > 50:
        b.find('baixa', 'posição não é guardada entre sessões: herói volta para o ponto inicial')
    # sessão 2: termina a missão dos lobos devagar, bebendo poção cedo
    await b.hunt('lobo', 3, aim=True, potion_at=0.6, budget=70)
    await b.walk_smart(TESSA, stop=55); await b.send('interact'); await asyncio.sleep(0.5)
    b.note(f'entrega à Tessa: "{b.notices[-1]}"')
    await b.send('journal', action='history'); await asyncio.sleep(0.4)
    b.note(f'abriu o diário; missão={b.profile.get("quest")}')
    await b.send('auto_attributes'); await asyncio.sleep(0.3)


async def run(persona, fn, *args):
    b = Bot(persona, *args)
    try:
        await asyncio.wait_for(fn(b), 300)
    except Exception as e:
        b.find('alta', f'bot interrompido: {type(e).__name__}: {e}')
    b.note(f'resumo: {b.summary()} stats={b.stats}')
    try: await b.close()
    except Exception: pass
    return dict(persona=persona, heroi=b.hero, classe=b.cls, stats=b.stats, final=b.summary(),
                achados=b.findings, presos=b.stuck_log[:30], log=b.log, avisos=b.notices[-40:])


async def sonda_login():
    """Depois das três partidas: 7 senhas erradas seguidas têm de ser travadas (a conta e o endereço)."""
    ws = await websockets.connect(URI, max_size=2**24)
    texts = []
    for _ in range(world.LOGIN_FAIL_LIMIT + 1):
        await ws.send(json.dumps(dict(type='auth_login', username='speedrunner', password='errada-errada')))
        for _ in range(5):
            m = json.loads(await asyncio.wait_for(ws.recv(), 5))
            if m.get('type') == 'auth_error':
                texts.append(m.get('text', ''))
                break
    await ws.close()
    travado = 'Demasiadas' in texts[-1] if texts else False
    print(f'login  sonda: {len(texts)} respostas, última {texts[-1] if texts else None!r}, travado={travado}', flush=True)
    return dict(persona='sonda_login', travado=travado, respostas=texts)


async def main_():
    res = await asyncio.gather(
        run('iniciante', iniciante, 'novato01', 'Novato', 'Guerreiro'),
        run('pro', pro, 'speedrunner', 'Veloz', 'Arqueiro'),
        run('casual', casual, 'domingueira', 'Luar', 'Mago'))
    res.append(await sonda_login())
    json.dump(res, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

asyncio.run(main_())

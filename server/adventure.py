"""Private regional hunts and shared bell ritual. Positions live only for this session."""
import math
import time

import chronicle
import party

GATES = {'vale': (410, 410), 'serra': (580, 410)}
HOME = (240, 918)
LINK = (1450, 828)
NPC = (480, 345)
EXIT = (480, 545)
DOORS = {'vale': (680, 318), 'serra': (460, 318)}
REWARDS = {'vale': 'Colete do Salgueiro', 'serra': 'Couraça do Eco'}


def gate_hint(p, region):
    c = p['chronicle']
    if not p['dungeon_claimed']:
        return 'F4 · Purifica a Cripta antes de iniciar Q001.'
    step = c.get('step', 0)
    if step < 3:
        return ('Q001 · Fala com Tessa pelo F4 junto dela.',
                'Q002 · Entrega 6 Fragmentos de madeira a Halen pelo F4.',
                'Q003 · Escolhe uma facção junto a Elira pelo F4.')[step]
    rep = c.get('rep', 0)
    if region == 'serra' and rep < 15:
        return f'Serra · Reputação {rep}/15. F4 > Explorar Vale das Brumas. Entrega a expedição (+5).'
    if region == 'vale' and rep < 10:
        return f'Vale · Reputação {rep}/10. Completa uma expedição no F4 (+5).'
    return ''


def walkable(region, inside, x, y):
    if inside:
        return 185 <= x <= 775 and 315 <= y <= 550
    rows = chronicle.TRAILS[region][1]
    if not (150 <= x <= 1650 and 175 <= y <= 995):
        return False
    if abs(x-790) < 68:
        return any(row[2:4] == '..' and abs(y-230-i*172) <= 23 for i, row in enumerate(rows))
    return not any(abs(y-230-i*172) <= 63 and abs(x-240-j*220) <= 84
                   for i, row in enumerate(rows) for j, tile in enumerate(row) if tile == '#')


def arrive(p, region):
    p.pop('ready_until', None)
    p['walking'] = False
    stage = p['chronicle'].get('hunts', {}).get(region, 0)
    p['_field'] = dict(region=region, free=True, cell=[0, 4], pos=HOME, inside=False,
                       stage=stage, duo=region in p['chronicle'].get('rituals', []),
                       life=[85, 100, 240] if region == 'vale' else [110, 125, 300],
                       rows=chronicle.TRAILS[region][1], tip='')
    p['_move_at'] = time.monotonic() - .05


def move(p, msg):
    f = p['_field']
    now = time.monotonic()
    distance = min(.12, now-p['_move_at'])*235
    p['_move_at'] = now
    dx, dy = msg.get('dx'), msg.get('dy')
    if dx not in (-1, 0, 1) or dy not in (-1, 0, 1) or not (dx or dy):
        return
    x, y = f['pos']
    steps = max(1, math.ceil(distance/5))
    d = distance / steps / math.hypot(dx, dy)
    for _ in range(steps):
        if walkable(f['region'], f['inside'], x+d*dx, y):
            x += d*dx
        if walkable(f['region'], f['inside'], x, y+d*dy):
            y += d*dy
    f.update(pos=(x, y), tip='')


def progress(game, p):
    f = p['_field']
    f['stage'] += 1
    p['chronicle'].setdefault('hunts', {})[f['region']] = f['stage']
    game.save_character(p)


def strike(game, p):
    f = p['_field']
    i = f['stage']-1
    if not 0 <= i < 3 or f['inside']:
        return 'Sem alvo ativo.'
    if math.dist(f['pos'], [(650, 565), (1060, 625), (1420, 245)][i]) > 120:
        return 'Aproxima-te do alvo.'
    now = time.monotonic()
    if now < p.get('_swing', 0):
        return f['tip']
    p['_swing'] = now+.36
    attack, defense = game.bonuses(p)
    damage = 22+attack
    f['life'][i] -= damage
    if f['life'][i] <= 0:
        progress(game, p)
        return 'Vitória! Segue o próximo objetivo.'
    hit = max(2, (10, 14, 21)[i]-defense//3)
    p['hp'] -= hit
    if p['hp'] <= 0:
        p['hp'] = p['max_hp']
        arrive(p, f['region'])
        game.save_character(p)
        return 'Regressaste ao portal. O adversário recuperou a vida.'
    return f'Golpe de {damage} · Sofreste {hit} de dano'


def at_ritual(f, region):
    return f and f['region'] == region and f['inside'] and math.dist(f['pos'], NPC) <= 105 and f['stage'] == 5


def interact(game, p):
    f = p['_field']
    region = f['region']
    pos = f['pos']
    if f['inside']:
        if math.dist(pos, EXIT) <= 85:
            f.update(inside=False, pos=DOORS[region])
            return ''
        if math.dist(pos, NPC) > 105:
            return 'Aproxima-te do habitante ou da saída.'
        if f['stage'] == 0:
            progress(game, p)
            return ('Lina · A cheia levou o meu pai. Ajuda-me a proteger a ponte de Halen das raízes.'
                    if region == 'vale' else 'Oren · Prometi a Elira guardar o bronze. Um cavaleiro roubou o badalo.')
        if f['stage'] == 4:
            game.award_crypt_gear(p, REWARDS[region])
            progress(game, p)
            return 'Recebeste '+REWARDS[region]
        return 'Volta com a tua dupla para tocar o sino.' if f['stage'] == 5 else 'Segue o rasto marcado.'
    if math.dist(pos, HOME) <= 80:
        p.pop('_field')
        return ''
    if math.dist(pos, LINK) <= 80:
        dest = 'vale' if region == 'serra' else 'serra'
        hint = gate_hint(p, dest)
        if hint:
            return hint
        arrive(p, dest)
        return ''
    if math.dist(pos, DOORS[region]) <= 87:
        f.update(inside=True, pos=EXIT)
        return ''
    return 'Usa E junto à porta ou ao portal.'


async def handle(game, p, msg):
    pid = p['id']
    action = msg.get('action')
    f = p.get('_field')
    if p.get('dungeon_active') or p['chronicle'].get('region') or p['hp'] <= 0:
        return
    if not f:
        if action != 'enter':
            return
        pos = (p['x'], p['y'])
        region = min(GATES, key=lambda k: math.dist(pos, GATES[k]))
        hint = gate_hint(p, region)
        if math.dist(pos, GATES[region]) > 95:
            hint = 'Aproxima-te do círculo de '+chronicle.TRAILS[region][0]+' e prime V.'
        if hint:
            await game.send(pid, dict(type='notice', text=hint))
            return
        arrive(p, region)
    elif action == 'move':
        move(p, msg)
        await game.send(pid, dict(type='field', pos=f['pos']))
        await game.broadcast(dict(type='state', player=game.public_player(p)))
        return
    elif action == 'attack':
        tip = strike(game, p)
        p['_field']['tip'] = tip
    elif action == 'use':
        tip = interact(game, p)
        if p.get('_field'):
            p['_field']['tip'] = tip
    elif action == 'ritual':
        mate = party.partner(game.players, p)
        region = f['region']
        other = mate and mate.get('_field')
        if at_ritual(f, region) and at_ritual(other, region) and not (other['duo'] or f['duo']):
            for hero in (p, mate):
                hero['gold'] += 80
                hero['chronicle'].setdefault('rituals', []).append(region)
                hero['_field'].update(duo=True, tip='Sinos em uníssono · +80 ouro')
            game.save_party([p, mate])
            await game.status(mate['id'])
        else:
            f['tip'] = 'Ambos devem concluir a caça e estar junto ao habitante, sem prémio anterior.'
    else:
        return
    await game.status(pid)
    await game.broadcast(dict(type='state', player=game.public_player(p)))

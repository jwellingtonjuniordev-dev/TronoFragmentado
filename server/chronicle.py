"""Server-owned campaign and available journal actions."""
import math

STOPS = [
    ('Tessa',350,300,'O sino calou-se, mas o bronze ainda vibra. Leva a notícia a Halen.'),
    ('Halen',980,320,'Precisamos de uma ponte. Entrega 6 Fragmentos de madeira para abrir a rota de Elira.'),
    ('Elira',490,730,'O caminho está livre. Quem deve guardar o sino? A tua escolha será permanente.'),
]
FACTIONS = ('Vigias do Sino','Liga dos Artesãos')


def journal(p):
    state = p['chronicle']
    step = state.get('step',0)
    actions = {}
    if not p['dungeon_claimed']:
        text = 'Purifica a Cripta para iniciar a campanha de Valedouro.'
    elif step < len(STOPS):
        name,x,y,line = STOPS[step]
        text = f'Q00{step+1} · {name} ({x}, {y}) — {line}'
        if step == 2:
            actions['oath0'] = f'{FACTIONS[0]} · +3 defesa'
            actions['oath1'] = f'{FACTIONS[1]} · +10 ouro por contrato'
        else:
            actions[f'talk{step}'] = f'Falar com {name}'
    else:
        text = f"Valedouro em paz · {state['faction']} · Reputação {state['rep']}"
        text += trails(state,actions)
        if not state.get('region'):
            text += '\n'+workshop(p,actions)
            text += commission(p,actions)
    return text, actions


def act(p, key):
    state = p['chronicle']
    step = state.get('step',0)
    if key not in journal(p)[1]:
        return 'Objetivo indisponível.'
    if step == 3:
        if key in ("accept_order","deliver_order"):
            return fulfill(p,key)
        if key.startswith(('promote','make:','exchange:','sell:')):
            return work(p,key)
        return explore(p,key)
    name,x,y,_ = STOPS[step]
    if math.hypot(p['x']-x,p['y']-y) > 85:
        return f'Aproxima-te de {name}.'
    if step == 1:
        item = 'Fragmento de madeira'
        if p['inventory'].get(item,0) < 6:
            return 'Recolhe seis fragmentos de madeira.'
        p['inventory'][item] -= 6
    if step == 2:
        state.update(faction=FACTIONS[int(key[-1])],rep=10)
    state['step'] = step+1
    p['gold'] += 50
    return f'{name} · objetivo concluído (+50 ouro).'

# Each trail is an independent, persistent expedition on the campaign board.
TRAILS = {
    'vale': ('Vale das Brumas', ('..#...X','.#..##.','...#...','##...#.','....#..'), 'Resina lunar'),
    'serra': ('Serra do Eco', ('.#....X','...##.#','##.#...','...##.#','.#....#'), 'Cristal sonoro'),
}
DIRECTIONS = {'Norte':(0,-1),'Sul':(0,1),'Oeste':(-1,0),'Leste':(1,0)}


def trails(state, actions):
    region = state.get('region')
    if not region:
        for key,(title,_,_) in TRAILS.items():
            if key == 'vale' or state['rep'] >= 15:
                actions['travel:'+key] = 'Explorar '+title
        return ' · Serra desbloqueada com 15 de reputação' if state['rep'] < 15 else ''
    title,rows,resource = TRAILS[region]
    x,y = state['cell']
    for key,(dx,dy) in DIRECTIONS.items():
        nx,ny = x+dx,y+dy
        if 0 <= ny < len(rows) and 0 <= nx < len(rows[0]) and rows[ny][nx] != '#':
            actions['step:'+key] = key
    if rows[y][x] == 'X':
        actions['collect'] = 'Entregar a expedição · '+resource
    actions['return'] = 'Abandonar expedição'
    return f'\n{title} · @ herói   # obstáculo   X destino'


def board(p):
    state = p['chronicle']
    if not state.get('region'):
        return []
    rows = list(TRAILS[state['region']][1])
    x,y = state['cell']
    rows[y] = rows[y][:x]+'@'+rows[y][x+1:]
    return rows


def explore(p,key):
    state = p['chronicle']
    if key.startswith('travel:'):
        state.update(region=key.split(':')[1],cell=[0,4])
        return 'Segue a estrada até à marca dourada. F4 para consultar o diário.'
    if key.startswith('step:'):
        dx,dy = DIRECTIONS[key.split(':')[1]]
        x,y = state['cell']
        state['cell'] = [x+dx,y+dy]
        return 'Trilho percorrido.'
    region = state.pop('region')
    del state['cell']
    if key == 'collect':
        record(state,TRAILS[region][0])
        item = TRAILS[region][2]
        p['inventory'][item] = p['inventory'].get(item,0)+1
        state['rep'] += 5
        return f'+1 {item} · +5 reputação'
    return 'Regressaste a Valedouro.'

# Name, attack, defence, special strike damage, healing.
PATHS = {
    'Guerreiro': ('Paladino', 3, 10, 12, 24),
    'Mago': ('Arcanista', 10, 2, 36, 0),
    'Arqueiro': ('Patrulheiro', 7, 5, 24, 12),
}
TRADES = {
    'Alquimia': ('Resina lunar','Elixir da névoa','Pocao completa'),
    'Lapidação': ('Cristal sonoro','Gema do eco','Barra de ferro'),
}


def mastery(p):
    cls = p['combat_class']
    if cls in p['chronicle'].get('paths',[]):
        return PATHS[cls]
    return ('',0,0,0,0)


def contract(state, xp):
    level = 1+min(9,xp//50)
    return level, 60+level*5+(10 if state['faction']==FACTIONS[1] else 0)


def workshop(p, actions):
    state = p['chronicle']
    inv = p['inventory']
    name,atk,defense,_,_ = PATHS[p['combat_class']]
    if mastery(p)[0]:
        info = f'{name} · +{atk} ataque e +{defense} defesa · [4] na Cripta'
    else:
        info = f'{name} · requer 20 de reputação e 100 ouro'
        if state['rep'] >= 20:
            actions['promote'] = 'Especializar · '+name
    for trade,(raw,product,goods) in TRADES.items():
        level,price = contract(state,p['professions'].get(trade,0))
        actions['make:'+trade] = f'{trade} Nv.{level} · {raw} ({inv.get(raw,0)}) → {product}'
        if inv.get(product,0):
            actions['sell:'+trade] = f'Entregar {product} · +{price} ouro'
            actions['exchange:'+trade] = f'Trocar {product} por {goods}'
    return info


def work(p,key):
    state = p['chronicle']
    if key == 'promote':
        if p['gold'] < 100:
            return 'Faltam moedas.'
        p['gold'] -= 100
        state.setdefault('paths',[]).append(p['combat_class'])
        return 'Especialização desbloqueada · '+mastery(p)[0]
    verb,trade = key.split(':')
    raw,product,goods = TRADES[trade]
    inv = p['inventory']
    cost = raw if verb == 'make' else product
    if inv.get(cost,0) < 1:
        return 'Faltam materiais.'
    inv[cost] -= 1
    if verb == 'make':
        p['professions'][trade] = p['professions'].get(trade,0)+25
        inv[product] = inv.get(product,0)+1
        return f'+1 {product} · +25 XP em {trade}'
    if verb == 'exchange':
        inv[goods] = inv.get(goods,0)+1
        return '+1 '+goods
    level,price = contract(state,p['professions'].get(trade,0))
    record(state,'Contrato de '+trade)
    p['gold'] += price
    return f'Contrato cumprido · +{price} ouro'


def commission(p, actions):
    state = p['chronicle']
    if state['rep'] < 20:
        return ''
    watch = state['faction'] == FACTIONS[0]
    title = 'O último toque' if watch else 'A ponte de âmbar'
    phase = state.get('commission')
    if phase == 'done':
        return '\n' + title + ' · ' + state['honor']
    if phase != 'active':
        actions['accept_order'] = 'Missão de facção · '+title
        return ''
    if watch:
        actions['deliver_order'] = 'Entregar a Gema do eco a Elira'
        return '\nElira (490, 730) ouve um sino sob a serra. Lapida um cristal sonoro para afinar o sino.'
    actions['deliver_order'] = 'Entregar o Elixir da névoa a Halen'
    return '\nHalen (980, 320) precisa de selar a ponte antes da chuva. Prepara um elixir com resina lunar.'


def fulfill(p, key):
    state = p['chronicle']
    if key == 'accept_order':
        state['commission'] = 'active'
        return 'Missão de facção iniciada.'
    watch = state['faction'] == FACTIONS[0]
    name,x,y,_ = STOPS[2 if watch else 1]
    item = TRADES['Lapidação' if watch else 'Alquimia'][1]
    if math.hypot(p['x']-x,p['y']-y) > 85:
        return 'Aproxima-te de '+name+'.'
    if p['inventory'].get(item,0) < 1:
        return 'Falta '+item+'.'
    p['inventory'][item] -= 1
    state.update(commission='done',rep=state['rep']+10,
                 honor='Voz do Sino' if watch else 'Mestre das Pontes')
    return ('O sino voltou a tocar.' if watch else 'A ponte resistiu à chuva.')+' +10 de reputação.'


def record(state,label):
    totals = state.setdefault('completed',{})
    totals[label] = totals.get(label,0)+1

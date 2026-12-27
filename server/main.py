"""MVP 0.3 - authoritative demo combat, quests and loot; in-memory, not production auth."""
import asyncio
import logging
import party
import chronicle
import adventure
import journey
import plaza
import social
import interiors
import sys
import copy
import json
import math
import heapq
import random
import time
import uuid
import sqlite3
import os
from pathlib import Path
from contextlib import asynccontextmanager, suppress, closing
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from account_security import init_accounts, create_account, authenticate, issue_session, resolve_session, owns_character, claim_new_character, revoke_session

WIDTH, HEIGHT = 1920., 1280.
SPEED_PER_TICK, RADIUS = 14., 11.
OBSTACLES = [(115, 100, 155, 115), (620, 110, 190, 135), (100, 410, 180, 135), (685, 420, 170, 120)]
OBSTACLES += [(1110.0, 115.0, 155.0, 115.0), (1450.0, 125.0, 190.0, 135.0), (1100.0, 440.0, 180.0, 135.0), (1500.0, 430.0, 170.0, 120.0), (120.0, 825.0, 155.0, 115.0), (640.0, 825.0, 190.0, 135.0), (120.0, 1070.0, 180.0, 135.0), (685.0, 1070.0, 170.0, 120.0)]
TESSA = (350., 300.)
BLACKSMITH = (550., 310.)
BANK_KEEPER = (665., 310.)
BANK_RANGE = 85.0
SMITH_STOCK = {'Arco do Aprendiz', 'Colete do Explorador', 'Cajado do Aprendiz', 'Veste do Aprendiz', 'Espada de ferro', 'Escudo de ferro', 'Armadura de placas reais', 'Escudo reforcado de aco', 'Escudo de madeira', 'Lamina real de Valedouro', 'Espada de cavaleiro', 'Armadura de couro', 'Armadura do trono', 'Escudo da muralha', 'Armadura de ferro', 'Espada de aco do Guardiao'}
SPAWNS = [(570., 210., 'lobo'), (755., 270., 'lobo'), (590., 395., 'lobo'), (375., 460., 'lobo'), (820., 385., 'saqueador')]
SPAWNS += [(1220., 345., 'lobo'), (1620., 345., 'lobo'),
           (420., 925., 'lobo'), (900., 1060., 'saqueador'),
           (1380., 965., 'lobo'), (1770., 1030., 'saqueador')]
SPAWNS += [(1180., 850., 'lobo'), (1450., 860., 'lobo'), (1710., 1080., 'lobo'), (1520., 1190., 'saqueador')]
# Extra distributed farming spots; safe_spawn relocates blocked points.
SPAWNS += [(235., 655., 'lobo'), (710., 690., 'lobo'), (1080., 620., 'saqueador'),
           (1240., 180., 'lobo'), (1540., 215., 'saqueador'), (1790., 640., 'lobo'),
           (260., 1070., 'lobo'), (710., 1150., 'saqueador'), (1160., 1120., 'lobo'),
           (1690., 740., 'saqueador')]
# Eastern Rune Outpost: additional patrols, using existing combat and loot rules.
# Spawn points are validated against world obstacles by safe_spawn.
SPAWNS += [(1690., 385., 'saqueador'), (1820., 495., 'saqueador'),
           (1740., 555., 'saqueador'), (1825., 305., 'lobo')]
SPAWNS += [(1560., 1050., 'guardiao')]
SPAWNS += [(1730., 455., 'sentinela_runica'), (1800., 420., 'sentinela_runica')]
# Novo chefe de mundo: Planalto da Tempestade, a leste de Valedouro.
SPAWNS += [(1840., 860., 'guardiao_tempestade')]
# World resource geometry is shared and authoritative; harvested objects disappear
# entirely (visual and collision) for 40 seconds, then respawn at safe new sites.
CHEST_POSITIONS = [(1735.,1060.), (1170.,1010.), (1030.,665.)]
RESOURCE_WORLD = {}  # id -> {x,y,kind,ready_at,radius}
RESOURCE_LAYOUT_VERSION = '1'
RESOURCE_TYPES = {'wood': (43, 13.), 'ore': (22, 21.), 'herb': (11, 13.)}
RESOURCE_DISTRICTS = [(0., 0., 960., 640.), (960., 0., WIDTH, 640.),
                      (0., 640., 960., HEIGHT), (960., 640., WIDTH, HEIGHT)]
# Estradas das texturas terrain_0/1/2. A floresta cobre terrain_3.
PAVED_ROADS = [(440, 0, 528, HEIGHT), (1400, 0, 1488, 640),
               (0, 278, WIDTH, 366), (0, 918, 960, 1006)]
# Limites conservadores do trilho em faixas de 40 px de forest_ground.png.
FOREST_TRAIL = [(122, 262), (174, 310), (222, 350), (262, 381),
                (293, 400), (312, 412), (324, 420), (332, 429),
                (341, 444), (356, 471), (383, 506), (418, 550),
                (462, 606), (518, 659), (571, 709), (621, 755)]
RESOURCE_EXCLUSIONS = PAVED_ROADS + [
    (960 + left, 640 + row * 40, 960 + right, 680 + row * 40)
    for row, (left, right) in enumerate(FOREST_TRAIL)
] + [(1390, 950, 1700, 1215), (1413, 613, 1477, 678), (450, 970, 510, 1020),
     (1718, 397, 1762, 482)] + [(x - 7, 661, x + 116, 739) for x in (1140, 1390, 1670)]


# As portas das casas ficam livres de árvores, rochas e ervas.
RESOURCE_EXCLUSIONS += [(interiors.door(r)[0] - 20, r[1] + r[3], interiors.door(r)[0] + 20, r[1] + r[3] + 40) for r in OBSTACLES]


def safe_resource(x, y, kind, radius, exclude=None, resource_gap=30.):
    # A copa e a arte da rocha/erva também ficam fora das vias.
    half_width = 41. if kind == 'wood' else radius * 1.5
    above = 91. if kind == 'wood' else radius * 2.2
    below = radius
    if not (half_width + 12 < x < WIDTH - half_width - 12
            and above + 12 < y < HEIGHT - below - 12):
        return False
    if any(left - half_width - 8 <= x <= right + half_width + 8
           and top - below - 8 <= y <= bottom + above + 8
           for left, top, right, bottom in RESOURCE_EXCLUSIONS):
        return False
    if any(rx - radius - 28 < x < rx + rw + radius + 28
           and ry - radius - 52 < y < ry + rh + radius + 28 for rx, ry, rw, rh in OBSTACLES):
        return False
    if any(math.hypot(x-cx,y-cy)<radius+85 for cx,cy in CHEST_POSITIONS): return False
    if any(math.hypot(x-nx,y-ny)<radius+50 for nx,ny in (TESSA,BLACKSMITH,BANK_KEEPER)): return False
    if any(math.hypot(x-bx,y-by)<radius+br+14 for bx,by,br in BARRELS): return False
    if any(rx-radius-12 < x < rx+rw+radius+12 and ry-radius-12 < y < ry+rh+radius+12 for rx,ry,rw,rh in FENCES): return False
    if any(math.hypot(x-p['x'], y-p['y']) < radius+35 for p in players.values()): return False
    if any(m['alive'] and math.hypot(x-m['x'], y-m['y']) < radius+35 for m in monsters.values()): return False
    return all(node_id == exclude or
               math.hypot(x - other['x'], y - other['y']) >= radius + other['radius'] + resource_gap
               for node_id, other in RESOURCE_WORLD.items())


def random_resource_position(kind, radius, *, exclude=None, previous=None, district=None):
    world = (0., 0., WIDTH, HEIGHT)
    bounds = (district, world) if district else (world,)
    for gap in (30., 15., 0.):
        for left, top, right, bottom in bounds:
            for _ in range(600):
                x = round(random.uniform(left, right), 1)
                y = round(random.uniform(top, bottom), 1)
                if previous and math.hypot(x - previous[0], y - previous[1]) < 150:
                    continue
                if safe_resource(x, y, kind, radius, exclude, gap):
                    return x, y
    return None


def init_resources(saved=None):
    saved = saved or {}
    RESOURCE_WORLD.clear()
    for kind, (count, radius) in RESOURCE_TYPES.items():
        districts = RESOURCE_DISTRICTS.copy()
        random.shuffle(districts)
        for i in range(count):
            node_id = f'{kind}_{i}'
            previous = saved.get(node_id, {})
            district = districts[i % len(districts)]
            pos = random_resource_position(kind, radius, district=district)
            if pos is None:
                # Mantém o recurso invisível até o ciclo normal encontrar espaço.
                RESOURCE_WORLD[node_id] = {'x': -1000., 'y': -1000., 'kind': kind,
                                           'radius': radius, 'ready_at': max(time.time() + 5., previous.get('ready_at', 0.))}
                continue
            x, y = pos
            RESOURCE_WORLD[node_id] = {'x': x, 'y': y, 'kind': kind, 'radius': radius,
                                       'ready_at': previous.get('ready_at', 0.)}


def available_nodes(p=None):
    return [{'id':node_id,'x':node['x'],'y':node['y'],'kind':node['kind'],
             'chance':100 if node['kind']=='wood' else (70 if node['kind']=='ore' else 20),
             'radius':node['radius']}
            for node_id,node in RESOURCE_WORLD.items() if node['ready_at'] == 0.]

def save_world():
    with closing(sqlite3.connect(DB_PATH)) as db, db:
        db.execute('CREATE TABLE IF NOT EXISTS world_state (key TEXT PRIMARY KEY, data TEXT NOT NULL)')
        db.executemany(
            'INSERT INTO world_state(key,data) VALUES (?,?) ON CONFLICT(key) DO UPDATE SET data=excluded.data',
            [('resources', json.dumps(RESOURCE_WORLD)), ('resource_layout', RESOURCE_LAYOUT_VERSION)],
        )


def load_world():
    with closing(sqlite3.connect(DB_PATH)) as db, db:
        db.execute('CREATE TABLE IF NOT EXISTS world_state (key TEXT PRIMARY KEY, data TEXT NOT NULL)')
        state = dict(db.execute("SELECT key,data FROM world_state WHERE key IN ('resources', 'resource_layout')"))
    try:
        saved = json.loads(state.get('resources', '{}'))
    except ValueError:
        saved = {}
    if not isinstance(saved, dict) or not all(isinstance(node, dict) for node in saved.values()):
        saved = {}
    if saved and state.get('resource_layout') == RESOURCE_LAYOUT_VERSION:
        RESOURCE_WORLD.clear()
        RESOURCE_WORLD.update(saved)
        return
    init_resources(saved)
    save_world()


GENDERS = {'masculino': 'masculino', 'feminino': 'feminino'}
COMBAT_CLASSES = {'Guerreiro': {'attack': 8, 'defense': 7, 'skill_mult': 1.65}, 'Mago': {'attack': 3, 'defense': 4, 'skill_mult': 2.10}, 'Arqueiro': {'attack': 6, 'defense': 5, 'skill_mult': 1.85}}

SUBCLASS_TOOLS = {'Machado de lenhador':'lenhador','Picareta de mineiro':'mineiro','Kit de herbalista':'herbalista', 'Machado de aco':'lenhador', 'Picareta de aco':'mineiro', 'Kit botanico':'herbalista'}

CLASS_EQUIPMENT_RECIPES = {
    'aurora_blade': ({'Barra de ferro': 10, 'Lasca de runa': 12, 'Fragmento de metal antigo': 5}, 'Lamina da Aurora de Valedouro', 0.55),
    'mist_bow': ({'Tabua de madeira': 12, 'Lasca de runa': 12, 'Nucleo runico': 2}, 'Arco da Bruma Antiga', 0.55),
    'sky_staff': ({'Fragmento de madeira': 20, 'Lasca de runa': 12, 'Nucleo runico': 3}, 'Cajado do Firmamento', 0.50),
    'bastion_armor': ({'Barra de ferro': 18, 'Fragmento de metal antigo': 10, 'Nucleo runico': 3}, 'Armadura do Bastião', 0.40),
    'shadow_vest': ({'Pele de lobo': 20, 'Retalho de tecido': 18, 'Nucleo runico': 3}, 'Colete da Sombra Verde', 0.45),
    'star_mantle': ({'Retalho de tecido': 24, 'Erva rara': 10, 'Nucleo runico': 4}, 'Manto das Estrelas', 0.40),
    'guard_sword': ({'Barra de ferro': 5, 'Lasca de runa': 4}, 'Espada da Guarda de Valedouro', 0.7),
    'ranger_bow': ({'Tabua de madeira': 5, 'Lasca de runa': 5}, 'Arco do Vigia Runico', 0.7),
    'mage_staff': ({'Fragmento de madeira': 12, 'Lasca de runa': 5, 'Nucleo runico': 1}, 'Cajado do Eco Runico', 0.65),
    'guard_armor': ({'Barra de ferro': 6, 'Pele de lobo': 4}, 'Couraca da Guarda', 0.7),
    'ranger_armor': ({'Pele de lobo': 8, 'Retalho de tecido': 5}, 'Colete do Batedor', 0.75),
    'mage_armor': ({'Retalho de tecido': 10, 'Erva rara': 2}, 'Manto do Eco', 0.75),
}

CRAFT_RECIPES = {
    'iron_bar': ({'Minerio de ferro':3}, 'Barra de ferro', 0.80),
    'stone_block': ({'Fragmento de rocha':6}, 'Bloco de pedra', 0.80),
    'wood_plank': ({'Fragmento de madeira':6}, 'Tabua de madeira', 0.80),
    'wood_shield': ({'Tabua de madeira':2,'Pele de lobo':3}, 'Escudo reforcado', 0.65),
    'stone_armor': ({'Bloco de pedra':2,'Barra de ferro':1}, 'Armadura de pedra', 0.40),
    'fang_blade': ({'Presa de lobo':2, 'Barra de ferro':1}, 'Lamina de presas', 0.60),
    'medium_potion': ({'Erva rara':1, 'Pocao pequena':2}, 'Pocao media', 0.55),
    'full_potion': ({'Erva rara':3, 'Pocao media':2, 'Fragmento de metal antigo':1}, 'Pocao completa', 0.15),
    'raider_shield': ({'Adaga enferrujada':4,'Barra de ferro':3,'Tabua de madeira':2}, 'Escudo do saqueador', 0.25),
    'raider_sword': ({'Adaga enferrujada':6,'Barra de ferro':4,'Presa de lobo':3}, 'Espada do saqueador', 0.12),
    'lumber_axe': ({'Fragmento de madeira':12,'Barra de ferro':2}, 'Machado de lenhador', 0.80),
    'mining_pick': ({'Fragmento de rocha':12,'Barra de ferro':3}, 'Picareta de mineiro', 0.75),
    'herbal_kit': ({'Erva rara':2,'Tabua de madeira':2}, 'Kit de herbalista', 0.65),
    'steel_axe': ({'Fragmento de madeira':24,'Barra de ferro':5,'Adaga enferrujada':2}, 'Machado de aco', 0.55),
    'steel_pick': ({'Fragmento de rocha':24,'Barra de ferro':6,'Minerio de ferro':5}, 'Picareta de aco', 0.50),
    'botanical_kit': ({'Erva rara':5,'Tabua de madeira':4,'Fragmento de metal antigo':1}, 'Kit botanico', 0.45),
    'ancient_blade': ({'Fragmento de metal antigo':5, 'Barra de ferro':6, 'Presa de lobo':8, 'Fragmento de madeira':12}, 'Espada ancestral', 0.03),
    'rune_blade': ({'Lasca de runa':8, 'Nucleo runico':1, 'Barra de ferro':4}, 'Lamina da Vigilia Runica', 0.65),
}
# Common materials, shop equipment, and these four crafted items can be sold.
# Other protected rare drops remain unsellable; rusty daggers are tradeable crafting drops.
CRAFT_RECIPES.update(CLASS_EQUIPMENT_RECIPES)

SELL_PRICES = {'Adaga enferrujada':18, 'Pele de lobo':5,'Retalho de tecido':8,'Madeira':3,
               'Fragmento de madeira':2,'Fragmento de rocha':2,'Minerio de ferro':12,
               'Barra de ferro':25,'Bloco de pedra':14,'Tabua de madeira':14,
               'Espada de ferro':32,'Escudo de madeira':22,'Armadura de couro':45,
               'Pocao pequena':8, 'Lamina de presas':110, 'Escudo reforcado':95, 'Armadura de pedra':180, 'Escudo do saqueador':240, 'Machado de lenhador':60, 'Picareta de mineiro':75, 'Kit de herbalista':85, 'Machado de aco':140, 'Picareta de aco':170, 'Kit botanico':190, 'Armadura de ferro':325, 'Escudo reforcado de aco':425, 'Espada de aco do Guardiao':625}
# Upgrade por tipo de equipamento e por personagem (nao por unidade individual).
# Nunca destrói o equipamento; falhas consomem recursos.
UPGRADE_CHANCES = (90, 80, 70, 60, 50, 40, 30, 20, 12, 5)
def upgrade_cost(level):
    return {'gold': 100*(level+1), 'Barra de ferro': 1+level//2,
            'Minerio de ferro': 2+level, 'Fragmento de metal antigo': 1 if level>=6 else 0}

GATHER_COOLDOWN = 40.0
players, connections, monsters = {}, {}, {}
# Persistent storage outside version-specific folders. Set TRONO_DATA_DIR to override.
def data_directory():
    override = os.environ.get('TRONO_DATA_DIR')
    if override:
        return Path(override).expanduser().resolve()
    for parent in Path(__file__).resolve().parents:
        if parent.name.lower() == 'tronofragmentado':
            return parent / 'data'
    return Path.home() / 'TronoFragmentado' / 'data'

DATA_DIR = data_directory()
DB_PATH = str(DATA_DIR / 'characters.sqlite3')
LEGACY_DB_PATH = Path(__file__).resolve().parent / 'characters.sqlite3'

def prepare_storage():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if not Path(DB_PATH).exists() and LEGACY_DB_PATH.exists():
        # SQLite online backup: safely seed a new central DB, never overwrite one.
        with closing(sqlite3.connect(f'file:{LEGACY_DB_PATH.as_posix()}?mode=ro', uri=True)) as source, source:
            with closing(sqlite3.connect(DB_PATH)) as destination, destination:
                source.backup(destination)
        print(f'[Trono] Base antiga migrada para: {DB_PATH}')
    print(f'[Trono] Base de dados ativa: {DB_PATH}')
CLASS_EXCLUSIVE_ITEMS = {
    'Lamina da Aurora de Valedouro': 'Guerreiro',
    'Arco da Bruma Antiga': 'Arqueiro',
    'Cajado do Firmamento': 'Mago',
    'Armadura do Bastião': 'Guerreiro',
    'Colete da Sombra Verde': 'Arqueiro',
    'Manto das Estrelas': 'Mago',
    'Arco do Aprendiz': 'Arqueiro',
    'Colete do Explorador': 'Arqueiro',
    'Cajado do Aprendiz': 'Mago',
    'Veste do Aprendiz': 'Mago',
    'Espada da Guarda de Valedouro': 'Guerreiro',
    'Arco do Vigia Runico': 'Arqueiro',
    'Cajado do Eco Runico': 'Mago',
    'Couraca da Guarda': 'Guerreiro',
    'Colete do Batedor': 'Arqueiro',
    'Manto do Eco': 'Mago',
}
# Politica universal: armas de espada, escudos e armaduras de placas pertencem ao Guerreiro.
# Apenas a armadura de couro basica e partilhada pelas tres classes.
CLASS_EXCLUSIVE_ITEMS.update({
    name: ('Arqueiro' if ('Arco' in name or 'Colete' in name or 'Aljava' in name)
           else 'Mago' if ('Cajado' in name or 'Manto' in name or 'Veste' in name or 'Orbe' in name)
           else 'Guerreiro')
    for name in (
        'Espada de ferro', 'Escudo de madeira', 'Lamina de presas', 'Espada ancestral',
        'Escudo reforcado', 'Armadura de pedra', 'Escudo do saqueador',
        'Espada do saqueador', 'Lamina da Vigilia Runica', 'Armadura de ferro',
        'Escudo reforcado de aco', 'Espada de aco do Guardiao', 'Espada de cavaleiro',
        'Lamina real de Valedouro', 'Escudo de ferro', 'Escudo da muralha',
        'Armadura de placas reais', 'Armadura do trono',
        'Lamina do Sino Partido', 'Escudo do Sino Partido', 'Armadura do Sino Partido',
        'Arco do Sino Partido', 'Aljava do Sino Partido', 'Colete do Sino Partido',
        'Cajado do Sino Partido', 'Orbe do Sino Partido', 'Manto do Sino Partido',
    )
})
EQUIPMENT_LEVEL_REQUIREMENTS = {'Lamina da Aurora de Valedouro': 40, 'Arco da Bruma Antiga': 40, 'Cajado do Firmamento': 40, 'Armadura do Bastião': 60, 'Colete da Sombra Verde': 60, 'Manto das Estrelas': 60, 'Arco do Aprendiz': 1, 'Colete do Explorador': 1, 'Cajado do Aprendiz': 1, 'Veste do Aprendiz': 1, 'Espada da Guarda de Valedouro': 20, 'Arco do Vigia Runico': 20, 'Cajado do Eco Runico': 20, 'Couraca da Guarda': 20, 'Colete do Batedor': 20, 'Manto do Eco': 20}

ITEMS = {'Espada de ferro': {'slot':'weapon','attack':8,'price':65}, 'Escudo de madeira': {'slot':'offhand','defense':3,'price':45}, 'Armadura de couro': {'slot':'armor','defense':5,'price':90}, 'Lamina de presas': {'slot':'weapon','attack':14,'price':0}, 'Espada ancestral': {'slot':'weapon','attack':38,'price':0}, 'Escudo reforcado': {'slot':'offhand','defense':6,'price':0}, 'Armadura de pedra': {'slot':'armor','defense':10,'price':0}, 'Escudo do saqueador': {'slot':'offhand','defense':13,'price':0}, 'Espada do saqueador': {'slot':'weapon','attack':25,'price':0}, 'Lamina da Vigilia Runica': {'slot':'weapon','attack':30,'price':0}, 'Armadura de ferro': {'slot':'armor','defense':16,'price':650}, 'Escudo reforcado de aco': {'slot':'offhand','defense':19,'price':850}, 'Espada de aco do Guardiao': {'slot':'weapon','attack':32,'price':1250}, 'Espada de cavaleiro': {'slot':'weapon','attack':18,'price':520}, 'Lamina real de Valedouro': {'slot':'weapon','attack':46,'price':2800}, 'Escudo de ferro': {'slot':'offhand','defense':11,'price':480}, 'Escudo da muralha': {'slot':'offhand','defense':29,'price':1950}, 'Armadura de placas reais': {'slot':'armor','defense':25,'price':1600}, 'Armadura do trono': {'slot':'armor','defense':37,'price':3400}, 'Lamina do Sino Partido': {'slot':'weapon','attack':35,'price':0}, 'Escudo do Sino Partido': {'slot':'offhand','defense':20,'price':0}, 'Armadura do Sino Partido': {'slot':'armor','defense':30,'price':0}}
ITEMS.update({
    'Lamina da Aurora de Valedouro': {'slot':'weapon','attack':44,'defense':0,'price':0},
    'Arco da Bruma Antiga': {'slot':'weapon','attack':42,'defense':0,'price':0},
    'Cajado do Firmamento': {'slot':'weapon','attack':41,'defense':0,'price':0},
    "Colete do Salgueiro": dict(slot="armor",attack=0,defense=26,price=0),
    "Couraça do Eco": dict(slot="armor",attack=0,defense=32,price=0),
    'Armadura do Bastião': {'slot':'armor','attack':0,'defense':40,'price':0},
    'Colete da Sombra Verde': {'slot':'armor','attack':0,'defense':30,'price':0},
    'Manto das Estrelas': {'slot':'armor','attack':0,'defense':25,'price':0},
    'Arco do Aprendiz': {'slot':'weapon', 'attack':11, 'defense':0, 'price':180},
    'Colete do Explorador': {'slot':'armor', 'attack':0, 'defense':9, 'price':210},
    'Cajado do Aprendiz': {'slot':'weapon', 'attack':12, 'defense':0, 'price':180},
    'Veste do Aprendiz': {'slot':'armor', 'attack':0, 'defense':8, 'price':210},
    'Espada da Guarda de Valedouro': {'slot':'weapon', 'attack':29, 'defense':0, 'price':0},
    'Arco do Vigia Runico': {'slot':'weapon', 'attack':27, 'defense':0, 'price':0},
    'Cajado do Eco Runico': {'slot':'weapon', 'attack':26, 'defense':0, 'price':0},
    'Couraca da Guarda': {'slot':'armor', 'attack':0, 'defense':24, 'price':0},
    'Colete do Batedor': {'slot':'armor', 'attack':0, 'defense':17, 'price':0},
    'Manto do Eco': {'slot':'armor', 'attack':0, 'defense':13, 'price':0},
})


ITEMS.update({
    'Arco do Sino Partido': {'slot':'weapon', 'attack':35, 'defense':0, 'price':0},
    'Aljava do Sino Partido': {'slot':'offhand', 'attack':0, 'defense':20, 'price':0},
    'Colete do Sino Partido': {'slot':'armor', 'attack':0, 'defense':30, 'price':0},
    'Cajado do Sino Partido': {'slot':'weapon', 'attack':35, 'defense':0, 'price':0},
    'Orbe do Sino Partido': {'slot':'offhand', 'attack':0, 'defense':20, 'price':0},
    'Manto do Sino Partido': {'slot':'armor', 'attack':0, 'defense':30, 'price':0},
})

# Loja de Mago e Arqueiro: três níveis (1-5, 12, 20) de arma, armadura e item de mão.
NEW_CASTER_RANGER_GEAR = {
    'Arco de cacador':      ('weapon', 15, 0, 380, 5),   'Arco composto':        ('weapon', 24, 0, 900, 12),
    'Arco longo de teixo':  ('weapon', 33, 0, 1700, 20), 'Colete de cacador':     ('armor', 0, 13, 480, 5),
    'Colete de couro batido': ('armor', 0, 19, 1050, 12), 'Colete do Patrulheiro': ('armor', 0, 26, 2000, 20),
    'Aljava de couro':      ('offhand', 0, 6, 300, 5),   'Aljava reforcada':      ('offhand', 0, 12, 900, 12),
    'Cajado de carvalho':   ('weapon', 16, 0, 380, 5),   'Cajado de cristal':     ('weapon', 25, 0, 900, 12),
    'Cajado do Arquimago':  ('weapon', 34, 0, 1700, 20), 'Veste de seda':         ('armor', 0, 10, 450, 5),
    'Manto do Conjurador':  ('armor', 0, 16, 1000, 12),  'Manto do Arquimago':    ('armor', 0, 23, 1900, 20),
    'Orbe de vidro':        ('offhand', 0, 6, 300, 5),   'Orbe do Vidente':       ('offhand', 0, 12, 900, 12),
}
for _name, (_slot, _atk, _def, _price, _lvl) in NEW_CASTER_RANGER_GEAR.items():
    ITEMS[_name] = {'slot': _slot, 'attack': _atk, 'defense': _def, 'price': _price}
    CLASS_EXCLUSIVE_ITEMS[_name] = ('Arqueiro' if any(k in _name for k in ('Arco', 'Colete', 'Aljava')) else 'Mago')
    EQUIPMENT_LEVEL_REQUIREMENTS[_name] = _lvl
    SELL_PRICES[_name] = _price // 2

SELL_PRICES.update({name: ITEMS[name]['price']//2 for name in SMITH_STOCK if name not in SELL_PRICES})

# MVP 1.0.6.1: explicit tradeable loot/materials, consumables and craft gear.
# Quest-only Selo das Ruinas is deliberately excluded.
SELL_PRICES.update({
    'Lamina do Sino Partido': 490,
    'Escudo do Sino Partido': 360,
    'Armadura do Sino Partido': 580,
    'Presa de lobo': 12,
    'Pocao de mana': 10,
    'Pocao media': 20,
    'Pocao completa': 55,
    'Erva rara': 22,
    'Fragmento de metal antigo': 45,
    'Lasca de runa': 35,
    'Nucleo runico': 180,
    'Lamina da Vigilia Runica': 420,
    'Espada ancestral': 750,
    'Espada do saqueador': 320,
})
# Shop equipment is tradeable even if it was added after the original price list.
SELL_PRICES.update({
    name: max(1, int(ITEMS[name]['price']) // 2)
    for name in SMITH_STOCK
    if name in ITEMS and name not in SELL_PRICES and int(ITEMS[name].get('price', 0)) > 0
})
# MVP 1.0.8.8.1: class-exclusive crafted gear has a valid resale value.
# Keep sale prices server-side and independent from the item's shop price,
# because crafted equipment intentionally has price=0 in ITEMS.
SELL_PRICES.update({
    'Espada da Guarda de Valedouro': 340,
    'Arco do Vigia Runico': 320,
    'Cajado do Eco Runico': 320,
    'Couraca da Guarda': 300,
    'Colete do Batedor': 240,
    'Manto do Eco': 220,
})

SELL_PRICES.update({
    'Lamina da Aurora de Valedouro': 780,
    'Arco da Bruma Antiga': 760,
    'Cajado do Firmamento': 760,
    'Armadura do Bastião': 1150,
    'Colete da Sombra Verde': 1000,
    'Manto das Estrelas': 980,
})

SELL_PRICES.update({
    'Arco do Sino Partido': 490,
    'Aljava do Sino Partido': 360,
    'Colete do Sino Partido': 580,
    'Cajado do Sino Partido': 490,
    'Orbe do Sino Partido': 360,
    'Manto do Sino Partido': 580,
})

# Explicit quest safeguard (do not sell the Guardian's quest proof).
SELL_PRICES.pop('Selo das Ruinas', None)
PROFESSIONS = {'wood': 'lenhador', 'ore': 'mineiro', 'herb': 'herbalista'}
PROFESSION_XP = {'wood': 12, 'ore': 16, 'herb': 20}

def profession_level(xp):
    # Each new level requires progressively more total experience.
    level = 1
    while xp >= 50 * level * (level + 1) // 2:
        level += 1
    return level

def profession_progress(xp):
    level = profession_level(xp)
    start = 50 * (level - 1) * level // 2
    end = 50 * level * (level + 1) // 2
    return {'level': level, 'xp': xp - start, 'xp_next': end - start, 'total_xp': xp}

DEFAULT_EQUIPMENT = {'weapon':None,'offhand':None,'armor':None}

# Cada unidade de equipamento recebe um identificador persistente.
ENCHANTS = {
    'Furia': {'attack': 3, 'defense': 0, 'chance': 0.65},
    'Protecao': {'attack': 0, 'defense': 3, 'chance': 0.50},
    'Runico': {'attack': 5, 'defense': 5, 'chance': 0.20},
}
def new_gear(name, level=0):
    return {'id': uuid.uuid4().hex, 'name': name, 'level': max(0,min(10,int(level))), 'enchant': ''}

def migrate_gear(p):
    # Migração idempotente: equipamentos existentes recebem o seu nível legado.
    p.setdefault('gear_bag', [])
    p.setdefault('gear_equipped', {})
    if p.get('gear_migrated','combat_class'):
        # Reconciliacao conservadora de inventarios anteriores.
        for name, count in p.get('inventory',{}).items():
            if name in ITEMS:
                missing = max(0,int(count)-sum(1 for g in p['gear_bag'] if g.get('name')==name))
                for _ in range(missing): p['gear_bag'].append(new_gear(name))
        return
    old = p.get('upgrade_levels', {})
    for slot, name in p['equipment'].items():
        if name in ITEMS:
            p['gear_equipped'][slot] = new_gear(name, old.get(name, 0))
    for name, qty in p['inventory'].items():
        if name in ITEMS:
            for _ in range(max(0,int(qty))):
                p['gear_bag'].append(new_gear(name, old.get(name, 0)))
    p['gear_migrated'] = True

def gear_take(p, name, gear_id=None):
    for i, gear in enumerate(p['gear_bag']):
        if gear.get('name') == name and (gear_id is None or gear.get('id') == gear_id):
            return p['gear_bag'].pop(i)
    return None


def gear_put(p, gear):
    if gear:
        p['gear_bag'].append(gear)


def init_db():
    prepare_storage()
    with closing(sqlite3.connect(DB_PATH)) as db, db:
        db.execute('CREATE TABLE IF NOT EXISTS characters (name TEXT PRIMARY KEY, data TEXT NOT NULL)')
        plaza.init(db)
    init_accounts(DB_PATH)


SAVE_FIELDS = ('hp','max_hp','level','xp','gold','inventory','quest','kills','equipment','name','opened_chests','chest_cooldowns','forest_quest','forest_quest_chests','guardian_quest','guardian_quest_kills','crypt_quest','crypt_raiders','dungeon_stage','dungeon_claimed','gather_cooldowns','gather_positions','professions','subclass_tool','upgrade_levels','gear_bag','gear_equipped','gear_migrated','bank_items','bank_gear','bank_intro_done','bank_supply_progress','bank_supply_done','bell_echo_quest','rune_ruins_quest','rune_watch_quest','rune_watch_kills','sentinel_quest','sentinel_kills','storm_quest','gender','valedouro_marks_step','combat_class','mana','max_mana','mana_potion_starter','skill_mastery','skill_tree','attributes','attribute_hp_bonus','crypt_dry_streak','crypt_repeat_clears','chronicle','journey','guild','social')

def character_row(p):
    sync_level_mana(p)
    sync_attribute_vitality(p)
    journey.update(p,time.monotonic())
    data = {k:p[k] for k in SAVE_FIELDS}
    # Última posição em Valedouro; expedições e cripta guardam a sua à parte.
    data['last_pos'] = [round(float(p['x']), 1), round(float(p['y']), 1)]
    # Dentro de uma casa guarda-se a porta: ao voltar, o herói reaparece cá fora.
    if p.get('_house') is not None:
        data['last_pos'] = list(interiors.door(OBSTACLES[p['_house']]))
    return p['name'],json.dumps(data)


def write_character(db,p):
    name, data = character_row(p)
    if db.execute('UPDATE characters SET data=? WHERE name=?',(data,name)).rowcount != 1:
        raise RuntimeError('Personagem ausente durante a transação.')


def save_party(members):
    rows = [character_row(p) for p in members]
    with closing(sqlite3.connect(DB_PATH)) as db, db:
        db.executemany('INSERT INTO characters(name,data) VALUES(?,?) ON CONFLICT(name) DO UPDATE SET data=excluded.data',rows)


def save_character(p):
    save_party([p])


def character_name_exists(name):
    # Unicidade sem diferenciar maiusculas/minusculas.
    with closing(sqlite3.connect(DB_PATH)) as db, db:
        return db.execute('SELECT 1 FROM characters WHERE name=? COLLATE NOCASE LIMIT 1', (name,)).fetchone() is not None

def list_saved_heroes():
    # Consulta apenas nomes e classes, sem expor inventario ou progresso completo.
    with closing(sqlite3.connect(DB_PATH)) as db:
        rows = db.execute('SELECT name, data FROM characters ORDER BY name COLLATE NOCASE').fetchall()
    result = []
    for name, raw in rows:
        try:
            hero_class = json.loads(raw).get('combat_class', 'Guerreiro')
        except (ValueError, TypeError):
            hero_class = 'Guerreiro'
        result.append({'name': name, 'class': hero_class})
    return result

def load_character(name):
    with closing(sqlite3.connect(DB_PATH)) as db:
        row = db.execute('SELECT data FROM characters WHERE name=? COLLATE NOCASE',(name,)).fetchone()
    return json.loads(row[0]) if row else None

ATTRIBUTES = ('forca', 'vitalidade', 'destreza', 'inteligencia', 'agilidade')
ATTRIBUTE_BASE = 5

def ensure_attributes(p):
    raw = p.get('attributes', {})
    if not isinstance(raw, dict):
        raw = {}
    # Atributos sao individuais do personagem e nao dependem da classe ativa.
    clean = {key: max(ATTRIBUTE_BASE, min(1000, int(raw.get(key, ATTRIBUTE_BASE)))) for key in ATTRIBUTES}
    earned = max(0, int(p.get('level', 1)) - 1) * 5
    spent = sum(value - ATTRIBUTE_BASE for value in clean.values())
    if spent > earned:
        # Conserva a integridade de um save inconsistente sem atribuir pontos extras.
        remaining = earned
        for key in ATTRIBUTES:
            allocation = min(remaining, clean[key] - ATTRIBUTE_BASE)
            clean[key] = ATTRIBUTE_BASE + allocation
            remaining -= allocation
    p['attributes'] = clean
    return max(0, earned - sum(value - ATTRIBUTE_BASE for value in clean.values()))

def sync_attribute_vitality(p):
    """Apply vitality as a delta; preserves existing HP and prior level bonuses."""
    ensure_attributes(p)
    target = max(0, int(p['attributes']['vitalidade']) - ATTRIBUTE_BASE) * 3
    previous = max(0, int(p.get('attribute_hp_bonus', 0)))
    delta = target - previous
    if delta:
        p['max_hp'] = max(1, int(p.get('max_hp', 100)) + delta)
        p['hp'] = min(p['max_hp'], max(0, int(p.get('hp', p['max_hp'])) + delta))
    p['attribute_hp_bonus'] = target


def attribute_evasion(p):
    """1% dodge per 5 invested agility, capped at 20%."""
    ensure_attributes(p)
    return min(0.20, max(0, int(p['attributes']['agilidade']) - ATTRIBUTE_BASE) // 5 * 0.01)

def class_combat_traits(p):
    """Server-authoritative combat identity; no client-provided stat values."""
    ensure_attributes(p)
    attributes = p['attributes']
    cls = p.get('combat_class', 'Guerreiro')
    return {
        'warrior_reduction': 0.10 if cls == 'Guerreiro' else 0.0,
        'archer_critical': min(0.15, max(0, attributes['destreza'] - ATTRIBUTE_BASE) // 10 * 0.01) if cls == 'Arqueiro' else 0.0,
        'mage_mana_on_hit': 2 if cls == 'Mago' else 0,
    }


CRYPT_CLASS_SETS = {
    'Guerreiro': ['Lamina do Sino Partido', 'Escudo do Sino Partido', 'Armadura do Sino Partido'],
    'Arqueiro': ['Arco do Sino Partido', 'Aljava do Sino Partido', 'Colete do Sino Partido'],
    'Mago': ['Cajado do Sino Partido', 'Orbe do Sino Partido', 'Manto do Sino Partido'],
}

def crypt_missing_class_items(p):
    """Class-only set pieces absent from inventory, equipment, and bank."""
    owned = set()
    for item in CRYPT_CLASS_SETS.get(p.get('combat_class', 'Guerreiro'), ()):
        if (p.get('inventory', {}).get(item, 0) > 0
                or item in p.get('equipment', {}).values()
                or p.get('bank_items', {}).get(item, 0) > 0):
            owned.add(item)
    return [item for item in CRYPT_CLASS_SETS.get(p.get('combat_class', 'Guerreiro'), ()) if item not in owned]


def award_crypt_gear(p, item):
    """Server-only award, one persistent unique gear instance."""
    p['inventory'][item] = p['inventory'].get(item, 0) + 1
    p.setdefault('gear_bag', []).append(new_gear(item))


def reconcile_class_equipment(p):
    """Idempotent, server-authoritative migration; never discards unique gear IDs."""
    character_class = p.get('combat_class', 'Guerreiro')
    removed = []
    for slot, item in list(p.get('equipment', {}).items()):
        if not item or CLASS_EXCLUSIVE_ITEMS.get(item, character_class) == character_class:
            continue
        p['equipment'][slot] = None
        p['inventory'][item] = p['inventory'].get(item, 0) + 1
        gear = p.get('gear_equipped', {}).pop(slot, None)
        if gear is None:
            gear = new_gear(item, p.get('upgrade_levels', {}).get(item, 0))
        gear_put(p, gear)
        removed.append(item)
    return removed


def bonuses(p):
    attack = 0; defense = 0
    for item in p['equipment'].values():
        if item in ITEMS:
            attack += ITEMS[item].get('attack',0)
            defense += ITEMS[item].get('defense',0)
    for slot, item in p['equipment'].items():
        if item in ITEMS:
            level = max(0, min(10, int(p.get('gear_equipped',{}).get(slot,{}).get('level', p.get('upgrade_levels', {}).get(item, 0)))))
            if ITEMS[item].get('attack',0): attack += level*2
            if ITEMS[item].get('defense',0): defense += level*2
            enchant = ENCHANTS.get(p.get('gear_equipped',{}).get(slot,{}).get('enchant',''), {})
            attack += enchant.get('attack',0)
            defense += enchant.get('defense',0)
    # Set bonus: count only currently equipped distinct pieces, never bag contents.
    crypt_set = set(CRYPT_CLASS_SETS.get(p.get('combat_class', 'Guerreiro'), ()))
    equipped_crypt = len(crypt_set.intersection(set(p.get('equipment', {}).values())))
    if equipped_crypt >= 2:
        defense += 8
    if equipped_crypt == 3:
        attack += 12
    ensure_attributes(p)
    a = p['attributes']
    class_name = p.get('combat_class', 'Guerreiro')
    class_bonus = COMBAT_CLASSES.get(class_name, {})
    nodes = p.get('skill_tree', {}).get(class_name, [])
    # Bónus passivos apenas da classe ativa.
    tree_attack = 5 if 'power' in nodes else 0
    tree_defense = 5 if 'guard' in nodes else 0
    tree_attack += 7 if 'mastery' in nodes else 0
    tree_defense += 7 if 'resilience' in nodes else 0
    # Atributos melhoram o combate; especializacao depende da classe ativa.
    physical = (a['forca'] - 5) if class_name == 'Guerreiro' else (a['destreza'] - 5) if class_name == 'Arqueiro' else (a['inteligencia'] - 5)
    protection = (a['vitalidade'] - 5) // 2
    _,extra_atk,extra_def,_,_ = chronicle.mastery(p)
    attack += extra_atk
    defense += extra_def
    if p['chronicle'].get('faction') == chronicle.FACTIONS[0]:
        defense += 3
    return attack + class_bonus.get('attack', 0) + tree_attack + physical, defense + class_bonus.get('defense', 0) + tree_defense + protection


def distance(a, b):
    return math.hypot(a['x'] - b['x'], a['y'] - b['y'])

# Scene geometry is authoritative on the server and mirrored in the client.
BARRELS = [(295., 220., 12.), (728., 258., 12.)]
BARRELS += [(1240.0, 265.0, 12.0), (1532.0, 280.0, 12.0), (315.0, 930.0, 12.0)]
FENCES = [(70., 382., 82., 10.), (690., 405., 65., 10.)]
FENCES += [(1150.0, 388.0, 90.0, 10.0), (1510.0, 392.0, 85.0, 10.0), (90.0, 1015.0, 90.0, 10.0)]


def blocked(x, y, radius=RADIUS, ignore_id=None, include_entities=True):
    if interiors.is_room(x):
        # Dentro de uma casa: só as paredes, os móveis, o morador e quem lá está.
        if interiors.blocked(interiors.house_at(x), x, y, radius):
            return True
        return include_entities and any(
            pid != ignore_id and (x-other['x'])**2 + (y-other['y'])**2 < (radius+RADIUS)**2
            for pid, other in players.items())
    if not (radius <= x <= WIDTH-radius and radius <= y <= HEIGHT-radius):
        return True
    for rx, ry, rw, rh in OBSTACLES + FENCES:
        cx, cy = max(rx, min(x, rx+rw)), max(ry, min(y, ry+rh))
        if (x-cx)**2 + (y-cy)**2 < radius**2:
            return True
    for tx, ty, tr in BARRELS + [(n['x'],n['y'],n['radius']) for n in RESOURCE_WORLD.values() if n['ready_at'] == 0.]:
        if (x-tx)**2 + (y-ty)**2 < (radius+tr)**2:
            return True
    if include_entities:
        if ignore_id != 'npc:tessa' and (x-TESSA[0])**2 + (y-TESSA[1])**2 < (radius+12.)**2:
            return True
        if ignore_id != 'npc:ferreiro' and (x-BLACKSMITH[0])**2 + (y-BLACKSMITH[1])**2 < (radius+12.)**2:
            return True
        if ignore_id != 'npc:armazem' and (x-BANK_KEEPER[0])**2 + (y-BANK_KEEPER[1])**2 < (radius+12.)**2:
            return True
        for pid, other in players.items():
            if pid != ignore_id and not expedition(other) and (x-other['x'])**2 + (y-other['y'])**2 < (radius+RADIUS)**2:
                return True
        for mid, monster in monsters.items():
            if monster['alive'] and 'monster:'+mid != ignore_id and (x-monster['x'])**2 + (y-monster['y'])**2 < (radius+11.)**2:
                return True
    return False


def move_with_obstacles(x, y, dx, dy, ignore_id=None):
    # Swept substeps prevent tunneling across narrow trunks at high movement speed.
    steps = max(1, math.ceil(max(abs(dx),abs(dy))/4.))
    sx, sy = dx/steps, dy/steps
    # Heróis sobrepostos (entrada simultânea, renascimento no mesmo ponto) ficavam
    # presos para sempre: qualquer passo continuava dentro do outro corpo. Enquanto
    # houver sobreposição, só a geometria fixa bloqueia, para poderem separar-se.
    entities = not blocked(x, y, ignore_id=ignore_id) or blocked(x, y, include_entities=False)
    for _ in range(steps):
        if not blocked(x+sx,y,ignore_id=ignore_id,include_entities=entities): x += sx
        if not blocked(x,y+sy,ignore_id=ignore_id,include_entities=entities): y += sy
    return x,y


SPAWN_POINTS = [(480.,360.), (480.,395.), (440.,395.), (520.,395.), (480.,430.), (440.,430.), (520.,430.), (440.,360.), (520.,360.)]


def free_spawn(pid):
    """Primeiro ponto de entrada livre na praça; o último serve de recurso."""
    for candidate in SPAWN_POINTS:
        if not blocked(*candidate, ignore_id=pid):
            return candidate
    return SPAWN_POINTS[0]


def saved_position(data, pid, fallback):
    """Volta ao sítio onde o herói saiu, se o ponto ainda for válido e estiver livre."""
    pos = data.get('last_pos')
    try:
        x, y = float(pos[0]), float(pos[1])
    except (TypeError, ValueError, IndexError, KeyError):
        return fallback
    if not (math.isfinite(x) and math.isfinite(y)):
        return fallback
    if not blocked(x, y, ignore_id=pid):
        return x, y
    # Outro herói ou um monstro em cima (por exemplo à porta de uma casa): tenta mesmo ao lado.
    if not blocked(x, y, ignore_id=pid, include_entities=False):
        for dx, dy in ((-26, 0), (26, 0), (0, 26), (-26, 26), (26, 26), (-52, 0), (52, 0), (0, 52)):
            if not blocked(x + dx, y + dy, ignore_id=pid):
                return x + dx, y + dy
    return fallback


MOVE_INTERVAL, MOVE_BURST = 0.05, 4.
STARTING_GOLD = 200

# ---- Balanceamento dos inimigos do mundo (vida, dano e recompensa num só sítio) ----
# pulse: dano do pulso dos Guardiões em cada fase.
MONSTER_STATS = {
    'lobo': dict(hp=45, damage=7, xp=30, gold=(3, 8)),
    'saqueador': dict(hp=75, damage=11, xp=50, gold=(8, 15)),
    'sentinela_runica': dict(hp=400, damage=45, xp=110, gold=(22, 36)),
    'guardiao': dict(hp=420, damage=22, xp=350, gold=(250, 250), pulse=(28, 35, 43)),
    'guardiao_tempestade': dict(hp=2400, damage=60, xp=1200, gold=(700, 700), pulse=(90, 115, 140)),
}
# A defesa abate ao golpe, mas nunca o anula: passa sempre pelo menos esta parte.
MIN_DAMAGE_FRACTION = 0.25


def mitigate(raw, defense):
    return max(math.ceil(raw * MIN_DAMAGE_FRACTION), raw - defense)
GUARDIAN_DASH_MIN, GUARDIAN_DASH_MAX, GUARDIAN_DASH_STOP, GUARDIAN_DASH_WARNING = 100., 260., 45., 0.8


def accept_move(p, now):
    """Limita o ritmo de 'move' ao do cliente (20/s) com pequena folga para rajadas de rede."""
    last = p.get('_move_clock')
    tokens = MOVE_BURST if last is None else min(MOVE_BURST, p.get('_move_tokens', MOVE_BURST) + (now - last) / MOVE_INTERVAL)
    p['_move_clock'] = now
    if tokens < 1.:
        p['_move_tokens'] = tokens
        return False
    p['_move_tokens'] = tokens - 1.
    return True


def monster_route(m, target):
    """A* on coarse cells, ignoring dynamic entities to avoid thrashing.
    Returns an empty path for unreachable destinations.
    """
    size = 24.
    max_x, max_y = int(WIDTH//size)-1, int(HEIGHT//size)-1
    start = (min(max_x,int(m['x']//size)), min(max_y,int(m['y']//size)))
    # Find an accessible cell around the target, not the player's occupied cell.
    candidates = []
    for angle in range(16):
        theta = 2*math.pi*angle/16
        x,y = target['x']+(38. if m['kind']=='guardiao' else 43.)*math.cos(theta),target['y']+(38. if m['kind']=='guardiao' else 43.)*math.sin(theta)
        cell = (int(x//size),int(y//size))
        if 0<=cell[0]<=max_x and 0<=cell[1]<=max_y and not blocked((cell[0]+.5)*size,(cell[1]+.5)*size,include_entities=False):
            candidates.append(cell)
    if not candidates: return []
    goals = set(candidates)
    queue = [(0.,start)]; costs={start:0.}; parent={}
    found = None
    while queue:
        _,node=heapq.heappop(queue)
        if node in goals:
            found=node;break
        for dx,dy in ((0,1),(0,-1),(1,0),(-1,0)):
            nx,ny=node[0]+dx,node[1]+dy
            if not (0<=nx<=max_x and 0<=ny<=max_y):continue
            if blocked((nx+.5)*size,(ny+.5)*size,include_entities=False):continue
            nxt=(nx,ny);new_cost=costs[node]+1.
            if new_cost>=costs.get(nxt,float('inf')):continue
            costs[nxt]=new_cost;parent[nxt]=node
            heuristic=min(abs(nx-gx)+abs(ny-gy) for gx,gy in goals)
            heapq.heappush(queue,(new_cost+heuristic,nxt))
    if found is None:return []
    path=[]
    while found!=start:
        path.append(((found[0]+.5)*size,(found[1]+.5)*size))
        found=parent[found]
    path.reverse()
    return path

def move_monster(m, target, step):
    now=time.monotonic()
    # Replan at most once per 1.5 s, or if the target moves substantially.
    last=m.get('route_target',(float('inf'),float('inf')))
    if now>=m.get('next_route_at',0.) or math.hypot(target['x']-last[0],target['y']-last[1])>65.:
        m['route']=monster_route(m,target)
        m['route_target']=(target['x'],target['y'])
        m['next_route_at']=now+1.5
    path=m.get('route',[])
    if not path:return False
    before=(m['x'],m['y'])
    while path and math.hypot(m['x']-path[0][0],m['y']-path[0][1])<(5. if m['kind']=='guardiao' else 12.):
        path.pop(0)
    if not path:return False
    dx,dy=path[0][0]-m['x'],path[0][1]-m['y']
    dist=math.hypot(dx,dy)
    if dist<.01:return False
    m['x'],m['y']=move_with_obstacles(*before,dx/dist*min(step,dist),dy/dist*min(step,dist),ignore_id='monster:'+m['id'])
    moved=math.hypot(m['x']-before[0],m['y']-before[1])
    if moved<.15:
        # Wait instead of oscillating against a tree or another entity.
        m['route']=[]
        m['next_route_at']=now+1.8
    return moved>.15

# Safe, randomized spawn positions. Uses the same authoritative geometry as movement.
# Keep monsters away from the decorative ruins gateway (not part of collision data).
RUINS_VISUAL = (1410., 1010., 1625., 1180.)

def spawn_is_safe(x, y, kind, ignore_id=None):
    radius = 23. if kind in ('guardiao', 'guardiao_tempestade') else 14.
    if blocked(x, y, radius=radius, ignore_id=ignore_id):
        return False
    # Prevent creatures appearing inside the stone gateway/ruins graphics.
    x0, y0, x1, y1 = RUINS_VISUAL
    if x0-radius < x < x1+radius and y0-radius < y < y1+radius:
        return False
    return True

def safe_spawn(center_x, center_y, kind, ignore_id=None):
    # O Guardião da Ruína patrulha a zona livre a norte das ruínas e nunca nasce dentro delas.
    # O do Sino Partido fica no seu lugar de SPAWNS, no Planalto, longe de quem vai à Cripta.
    if kind == 'guardiao':
        center_x, center_y = 1540., 965.
        spread = 58.
    elif kind == 'guardiao_tempestade':
        spread = 40.
    else:
        spread = 80.
    for attempt in range(140):
        angle = random.random() * math.tau
        radius = spread * math.sqrt(random.random())
        x = round(center_x + math.cos(angle) * radius, 1)
        y = round(center_y + math.sin(angle) * radius, 1)
        if spawn_is_safe(x, y, kind, ignore_id=ignore_id):
            return x, y
    # Deterministic fallback for crowded spawn areas, no blocked placement.
    for ring in range(0, 13):
        for dx in range(-ring, ring+1):
            for dy in range(-ring, ring+1):
                if max(abs(dx), abs(dy)) != ring:
                    continue
                x, y = center_x + dx * 20., center_y + dy * 20.
                if spawn_is_safe(x, y, kind, ignore_id=ignore_id):
                    return x, y
    raise RuntimeError(f'Nao foi encontrado spawn livre para {kind} perto de {(center_x, center_y)}')

def new_monster(i, kind, x, y):
    hp = MONSTER_STATS[kind]['hp']
    home_x, home_y = x, y
    x, y = safe_spawn(x, y, kind)
    # O do Sino renasce sempre à volta do mesmo ponto; sem isto a zona ia derivando até aos baús.
    if kind != 'guardiao_tempestade':
        home_x, home_y = x, y
    return {'id': str(i), 'kind': kind, 'x': x, 'y': y, 'home_x': home_x, 'home_y': home_y,
            'hp': hp, 'max_hp': hp, 'alive': True, 'respawn_at': 0., 'last_hit': 0., 'last_special': time.monotonic(), 'effects': {}, 'boss_phase': 1, 'pulse_warning': None}

async def broadcast(message):
    encoded = json.dumps(message)
    for ws in list(connections.values()):
        try:
            await ws.send_text(encoded)
        except (RuntimeError, OSError, WebSocketDisconnect):
            pass

async def send(pid, message):
    ws = connections.get(pid)
    if ws:
        with suppress(WebSocketDisconnect, RuntimeError, OSError):
            await ws.send_json(message)

# Os identificadores de combate e de saque permanecem estáveis.
GUARDIAN_NAMES = {
    'guardiao_tempestade': 'Guardião do Sino Partido',
    'guardiao': 'Guardião da Ruína',
}


def monster_name(kind):
    return GUARDIAN_NAMES.get(kind, kind.replace('_', ' ').capitalize())


def public_monsters():
    return [{**{k: m[k] for k in ('id', 'kind', 'x', 'y', 'hp', 'max_hp', 'alive')}, 'display_name': monster_name(m['kind']), 'boss_phase': m.get('boss_phase', 1), 'effects': {effect: max(0.0, round(data['until'] - time.monotonic(), 1)) for effect, data in m.get('effects', {}).items() if data['until'] > time.monotonic()}} for m in monsters.values()]

def expedition(p):
    if p.get("_field"):
        return {k:p["_field"][k] for k in ("free","region","cell","pos","inside")}
    state = p.get('chronicle',{})
    if not state.get('region'):
        return {}
    return {'region':state['region'],'cell':state['cell']}


def public_player(p):
    return {'expedition':expedition(p), 'gender':p.get('gender', 'masculino'), 'house':p.get('_house', -1)} | {k: p[k] for k in ('id', 'x', 'y', 'hp', 'max_hp', 'level', 'facing', 'walking', 'equipment', 'combat_class')}

# Mensagens que fazem sentido dentro de uma casa; o resto pede para sair primeiro.
INDOOR_KINDS = {'move', 'leave_house', 'enter_house', 'interact', 'chat', 'social', 'equip', 'unequip', 'use',
                'use_mana_potion', 'unlock_skill_node', 'allocate_attribute', 'auto_attributes', 'equip_tool', 'unequip_tool'}


async def enter_house(pid, p, index):
    if p.get('_house') is not None or not 0 <= index < len(OBSTACLES):
        return
    if p['hp'] <= 0 or p.get('dungeon_active') or expedition(p):
        return
    door_x, door_y = interiors.door(OBSTACLES[index])
    if math.hypot(p['x'] - door_x, p['y'] - door_y) > interiors.DOOR_RANGE:
        await send(pid, {'type':'notice','text':'Aproxima-te da porta para entrar.'})
        return
    p['_house'] = index
    p['x'], p['y'] = interiors.spawn(index)
    # Outro herói pode estar parado à entrada: sobe um pouco até haver lugar.
    for step in range(8):
        if not blocked(p['x'], p['y'] - step * 24, ignore_id=pid):
            p['y'] -= step * 24
            break
    p['walking'] = False
    p['facing'] = 'up'
    p.pop('ready_until', None)
    await send(pid, {'type':'house_entered', 'room':interiors.payload(index), 'x':p['x'], 'y':p['y']})
    await broadcast({'type':'state','player':public_player(p)})


async def leave_house(pid, p):
    index = p.pop('_house', None)
    if index is None:
        return
    p['x'], p['y'] = interiors.door(OBSTACLES[index])
    p['walking'] = False
    p['facing'] = 'down'
    await send(pid, {'type':'house_left', 'x':p['x'], 'y':p['y']})
    await broadcast({'type':'state','player':public_player(p)})
    save_character(p)


def sync_level_mana(p):
    """One additional max MP per level above 1 (1% of base 100 MP)."""
    target = 100 + max(0, int(p.get('level', 1)) - 1)
    old_max = max(1, int(p.get('max_mana', 100)))
    old_mana = max(0, int(p.get('mana', old_max)))
    p['max_mana'] = target
    p['mana'] = min(target, old_mana + max(0, target - old_max))


# Etapas persistidas: 0 por iniciar, 1-2 investigação, 3 entrega, 4 concluída.
VALEDOURO_MARKS = (
    (1445., 645., "Fonte da praça leste", "Sob a borda da fonte, a runa aponta para a velha rota de abastecimento."),
    (350., 1020., "Lanterna da estrada sul", "A lanterna tem a mesma marca. As duas runas traçam a antiga rota de Valedouro."),
)
VALEDOURO_REWARD_XP = 220
VALEDOURO_REWARD_GOLD = 240


SENTINEL_QUEST_KILLS = 5
SENTINEL_REWARD = (280, 320)   # XP, ouro
STORM_REWARD = (500, 600)


def grant_reward(p, xp, gold):
    p['xp'] += xp
    p['gold'] += gold
    while p['xp'] >= p['level'] * 100:
        p['xp'] -= p['level'] * 100
        p['level'] += 1
        p['max_hp'] += 10
        p['hp'] = p['max_hp']


def valedouro_marks_profile(p):
    if p.get('rune_watch_quest') != 'completed':
        return {}
    step = p.get('valedouro_marks_step', 0)
    reward = f"{VALEDOURO_REWARD_XP} XP | {VALEDOURO_REWARD_GOLD} ouro"
    if step in (1, 2):
        x, y, name, _ = VALEDOURO_MARKS[step - 1]
        return {
            'state': 'active', 'goal': f"Examina {name} (E). Marcas: {step - 1}/2.",
            'target': [x, y], 'reward': reward,
        }
    state, goal = {
        0: ('locked', 'Fala com Tessa para investigar as marcas.'),
        3: ('ready', 'Regressa a Tessa com as duas marcas.'),
        4: ('completed', 'A antiga rota de Valedouro foi identificada.'),
    }[step]
    return {'state': state, 'goal': goal, 'reward': reward}


def interact_valedouro_marks(p):
    if not p['name'] or expedition(p) or p.get('dungeon_active') or p['hp'] <= 0 or p.get('rune_watch_quest') != 'completed':
        return None
    step = p.get('valedouro_marks_step', 0)
    position = (p['x'], p['y'])
    if step in (1, 2):
        x, y, name, clue = VALEDOURO_MARKS[step - 1]
        if math.dist(position, (x, y)) <= 55.:
            p['valedouro_marks_step'] = step + 1
            save_character(p)
            return name, f"{clue} {valedouro_marks_profile(p)['goal']}"
    if math.dist(position, TESSA) > 68.:
        return None
    if step == 0:
        p['valedouro_marks_step'] = 1
        save_character(p)
        return 'Tessa', 'A inscrição menciona duas marcas na vila. Procura a primeira junto à fonte da praça leste.'
    if step == 3:
        p['valedouro_marks_step'] = 4
        p['gold'] += VALEDOURO_REWARD_GOLD
        p['xp'] += VALEDOURO_REWARD_XP
        while p['xp'] >= p['level'] * 100:
            p['xp'] -= p['level'] * 100
            p['level'] += 1
            p['max_hp'] += 10
            p['hp'] = p['max_hp']
        save_character(p)
        return 'Tessa', (
            'A rota de abastecimento voltará a servir Valedouro! '
            f'Recebeste {VALEDOURO_REWARD_XP} XP e {VALEDOURO_REWARD_GOLD} ouro.'
        )
    if step == 4 and not (p.get('sentinel_quest') == 'completed' and p.get('storm_quest') == 'completed'):
        return None   # a conversa segue para as missões seguintes de Tessa
    return 'Tessa', valedouro_marks_profile(p)['goal']


async def status(pid):
    p = players.get(pid)
    if p:
        sync_level_mana(p)
        attribute_points = ensure_attributes(p)
        sync_attribute_vitality(p)
        journey.update(p,time.monotonic())
        text, actions = chronicle.journal(p)
        mate = party.partner(players,p)
        actions.update(party.options(players,p))
        if p.get('history_open'):
            text = journey.summary(p)
            actions = {'history':'Voltar à campanha'}
        else:
            actions['history'] = 'Histórico de aventura'
        ally = dict(name=mate['name'],hp=mate['hp'],pos=mate.get('dungeon_pos')) if mate else {}
        await send(pid, {'type': 'profile', 'expedition':expedition(p), "field":p.get("_field",{}), 'advanced':chronicle.mastery(p)[0],
                         'special_cd':max(0,p.get('strike_at',0)-time.monotonic()),
                         'board':[] if p.get('history_open') else chronicle.board(p), 'ally':ally, 'journal': text, 'guild':p['guild'], 'options':actions, 'hp': p['hp'], 'max_hp': p['max_hp'],
                         'level': p['level'], 'xp': p['xp'], 'xp_next': p['level']*100, 'attributes': p['attributes'], 'attribute_points': attribute_points, 'attribute_evasion': int(attribute_evasion(p)*100), 'class_traits': class_combat_traits(p),
                         'gold': p['gold'], 'mana':p.get('mana',100), 'max_mana':p.get('max_mana',100), 'inventory': p['inventory'],
                         'valedouro_marks': valedouro_marks_profile(p),
                         'quest': p['quest'], 'kills': p['kills'], 'equipment':p['equipment'],
                         'name':p['name'], 'combat_class':p.get('combat_class','Guerreiro'), 'gender':p.get('gender','masculino'), 'skill_mastery':p.get('skill_mastery',{}), 'skill_tree':p.get('skill_tree',{}), 'opened_chests':p.get('opened_chests', []), 'chest_cooldowns':p.get('chest_cooldowns', {}), 'forest_quest':p.get('forest_quest', 'locked'), 'forest_quest_chests':p.get('forest_quest_chests', []), 'guardian_quest':p.get('guardian_quest','locked'), 'guardian_quest_kills':p.get('guardian_quest_kills',0), 'crypt_quest':p.get('crypt_quest','locked'), 'crypt_raiders':p.get('crypt_raiders',0), 'dungeon_stage':p.get('dungeon_run_stage',p.get('dungeon_stage',0)) if p.get('dungeon_active') else p.get('dungeon_stage',0), 'dungeon_claimed':p.get('dungeon_claimed',False), 'dungeon_active':p.get('dungeon_active',False), 'dungeon_enemy_hp':p.get('dungeon_enemy_hp',0), 'dungeon_boss_phase':(3 if int(p.get('dungeon_enemy_hp',260)) <= 85 else (2 if int(p.get('dungeon_enemy_hp',260)) <= 170 else 1)) if int(p.get('dungeon_run_stage',p.get('dungeon_stage',0))) == 3 else 0, 'dungeon_enemy_attack_in':max(0.0, float(p.get('dungeon_enemy_next_hit',0.0))-time.monotonic()), 'dungeon_special_cells':p.get('dungeon_special_cells',[]), 'dungeon_special_in':max(0.0,float(p.get('dungeon_special_fire_at',0.0))-time.monotonic()) if p.get('dungeon_special_cells') else 0.0, 'dungeon_pos':p.get('dungeon_pos',list(CRYPT_HERO_START)), 'dungeon_enemy_pos':p.get('dungeon_enemy_pos',list(CRYPT_ENEMY_START)), 'dungeon_enemy_name':CRYPT_NAMES[min(3,max(0,int(p.get('dungeon_run_stage',p.get('dungeon_stage',0)))))], 'gather_cooldowns':p.get('gather_cooldowns', {}), 'subclass_tool':p.get('subclass_tool'), 'upgrade_levels':p.get('upgrade_levels',{}), 'gear_equipped':p.get('gear_equipped',{}), 'gear_bag':p.get('gear_bag',[]), 'bank_items':p.get('bank_items',{}), 'bank_gear':p.get('bank_gear',[]), 'bank_intro_done':p.get('bank_intro_done',False), 'bank_supply_progress':p.get('bank_supply_progress',{}), 'bank_supply_done':p.get('bank_supply_done',False), 'bell_echo_quest':p.get('bell_echo_quest','locked'), 'rune_ruins_quest':p.get('rune_ruins_quest','locked'), 'rune_watch_quest':p.get('rune_watch_quest','locked'), 'rune_watch_kills':p.get('rune_watch_kills',0), 'sentinel_quest':p.get('sentinel_quest','locked'), 'sentinel_kills':p.get('sentinel_kills',0), 'storm_quest':p.get('storm_quest','locked'), 'professions':{k:profession_progress(int(p.get('professions', {}).get(k, 0))) for k in ('lenhador','mineiro','herbalista')}, 'resource_nodes':available_nodes(p), 'server_time':time.time(), 'skill_book':skill_book(p), 'attack':17+p['level']*3+bonuses(p)[0], 'defense':bonuses(p)[1]})

# MVP 0.9.7: vantagens e resistencias calculadas exclusivamente no servidor.
# Multiplicadores aplicam-se apenas as habilidades exclusivas de classe.
CLASS_DAMAGE_AFFINITY = {
    'lobo': {'Guerreiro': 1.0, 'Mago': 1.15, 'Arqueiro': 1.0},
    'saqueador': {'Guerreiro': 1.10, 'Mago': 1.0, 'Arqueiro': 1.0},
    'guardiao': {'Guerreiro': 0.85, 'Mago': 0.75, 'Arqueiro': 0.90},
    'guardiao_tempestade': {'Guerreiro': 0.90, 'Mago': 0.85, 'Arqueiro': 1.05},
}

def class_affinity(kind, combat_class):
    return CLASS_DAMAGE_AFFINITY.get(kind, {}).get(combat_class, 1.0)


# ---- Habilidades (teclas 1, 2, 3 e 5; a 4 é a especialização) ----
# Recarga: 3 s nas habilidades normais, 4,5 s nas mais fortes. Mana reduzida em relação à 1.1.0.8.12.
ARCANE_SKILL_CD, ARCANE_SKILL_MANA = 3.0, 10
CLASS_SKILL_CD, CLASS_SKILL_MANA = 4.5, 16
RAGE_DAMAGE_MULT = 1.25
MANA_REGEN_PER_PULSE = 3          # a cada 2 s com o herói vivo e fora da Cripta
# slot -> especificação. center: 'target' = área à volta do alvo; 'self' = à volta do herói.
EXTRA_SKILLS = {
    'Guerreiro': {
        3: dict(id='giro', label='Giro Cortante', mult=1.35, range=95, cd=3.0, mana=12, center='self', radius=95, max_targets=5),
        5: dict(id='brado', label='Brado de Guerra', mult=0.0, range=0, cd=4.5, mana=14, buff=True),
    },
    'Mago': {
        3: dict(id='raio_gelido', label='Raio Gelido', mult=1.45, range=135, cd=3.0, mana=10, slow=3.5),
        5: dict(id='nova_arcana', label='Nova Arcana', mult=1.60, range=110, cd=4.5, mana=20, center='self', radius=110, max_targets=6),
    },
    'Arqueiro': {
        3: dict(id='chuva_flechas', label='Chuva de Flechas', mult=1.25, range=150, cd=3.0, mana=12, center='target', radius=90, max_targets=4),
        5: dict(id='disparo_mortal', label='Disparo Mortal', mult=2.60, range=160, cd=4.5, mana=18, execute=0.30),
    },
}


def skill_book(p):
    cls = p.get('combat_class', 'Guerreiro')
    book = [{'key': 1, 'label': 'Golpe Arcano', 'cd': ARCANE_SKILL_CD, 'mana': ARCANE_SKILL_MANA},
            {'key': 2, 'label': {'Guerreiro': 'Corte Heroico', 'Mago': 'Explosao Arcana', 'Arqueiro': 'Flecha Precisa'}.get(cls, 'Corte Heroico'),
             'cd': CLASS_SKILL_CD, 'mana': CLASS_SKILL_MANA}]
    for slot, spec in sorted(EXTRA_SKILLS.get(cls, {}).items()):
        book.append({'key': slot, 'label': spec['label'], 'cd': spec['cd'], 'mana': spec['mana']})
    return book


def regen_mana(p):
    if p.get('name') and p.get('hp', 0) > 0 and not p.get('dungeon_active'):
        p['mana'] = min(p.get('max_mana', 100), p.get('mana', 0) + MANA_REGEN_PER_PULSE)


async def cast_extra_skill(pid, p, slot):
    cls = p.get('combat_class', 'Guerreiro')
    spec = EXTRA_SKILLS.get(cls, {}).get(slot)
    if not spec or p['hp'] <= 0 or not p.get('name') or p.get('dungeon_active'):
        return
    now = time.monotonic()
    ready = p.setdefault('skill_ready_at', {})
    remaining = ready.get(slot, 0.0) - now
    if remaining > 0:
        await send(pid, {'type': 'notice', 'text': f"{spec['label']} disponivel em {remaining:.1f}s."})
        return
    if not p.get('equipment', {}).get('weapon') and not p.get('gear_equipped', {}).get('weapon'):
        await send(pid, {'type': 'notice', 'text': 'Equipa uma arma para usar habilidades especiais.'})
        return
    target = None
    if not spec.get('buff'):
        candidates = [m for m in monsters.values() if m['alive'] and distance(p, m) <= spec['range']]
        if not candidates:
            await send(pid, {'type': 'notice', 'text': 'Nenhum inimigo ao alcance (%d px).' % spec['range']})
            return
        target = min(candidates, key=lambda enemy: distance(p, enemy))
    if p.get('mana', 100) < spec['mana']:
        await send(pid, {'type': 'notice', 'text': f"Mana insuficiente: precisas de {spec['mana']} MP. Usa J."})
        return
    p['mana'] = p.get('mana', 100) - spec['mana']
    ready[slot] = now + spec['cd']
    p['last_attack'] = now
    if spec.get('buff'):
        healed = min(p['max_hp'] - p['hp'], max(1, round(p['max_hp'] * 0.15)))
        p['hp'] += healed
        p['rage_until'] = now + 6.0
        await broadcast({'type': 'skill_cast', 'x': p['x'], 'y': p['y'], 'source_x': p['x'], 'source_y': p['y'], 'attacker_id': pid,
                         'damage': 0, 'class_skill': True, 'class_name': cls, 'label': spec['label'], 'cooldown': spec['cd'], 'slot': slot})
        if healed > 0:
            await send(pid, {'type': 'healing_effect', 'target_id': pid, 'x': p['x'], 'y': p['y'], 'amount': healed})
        await status(pid)
        return
    base = max(1, 17 + p['level'] * 3 + bonuses(p)[0])
    if p.get('rage_until', 0) > now:
        base = max(1, round(base * RAGE_DAMAGE_MULT))
    base = max(1, round(base * spec['mult']))
    targets = [target]
    if spec.get('radius'):
        centre = p if spec.get('center') == 'self' else target
        pool = [m for m in monsters.values() if m['alive'] and m['id'] != target['id']
                and math.hypot(m['x'] - centre['x'], m['y'] - centre['y']) <= spec['radius']]
        pool.sort(key=lambda m: math.hypot(m['x'] - centre['x'], m['y'] - centre['y']))
        targets.extend(pool[:spec['max_targets'] - 1])
        if spec.get('center') == 'self':
            # À volta do herói: o alvo principal também tem de estar no raio.
            targets = [m for m in targets if math.hypot(m['x'] - p['x'], m['y'] - p['y']) <= spec['radius'] + 1.0] or [target]
    await broadcast({'type': 'skill_cast', 'x': target['x'], 'y': target['y'], 'source_x': p['x'], 'source_y': p['y'], 'attacker_id': pid,
                     'damage': base, 'class_skill': True, 'class_name': cls, 'label': spec['label'], 'cooldown': spec['cd'], 'slot': slot})
    for index, m in enumerate(targets):
        damage = base if index == 0 else max(1, round(base * 0.7))
        damage = max(1, round(damage * class_affinity(m['kind'], cls)))
        if spec.get('execute') and m['hp'] <= m['max_hp'] * spec['execute']:
            damage = max(1, round(damage * 1.35))
        if spec.get('slow') and m['hp'] > damage:
            m.setdefault('effects', {})['slow'] = {'until': now + (spec['slow'] * 0.5 if m['kind'] in ('guardiao', 'guardiao_tempestade') else spec['slow'])}
        m['hp'] = max(0, m['hp'] - damage)
        await send(pid, {'type': 'notice', 'text': f'{monster_name(m["kind"])}: -{damage} HP'})
        await broadcast({'type': 'combat_hit', 'target_id': m['id'], 'x': m['x'], 'y': m['y'], 'damage': damage, 'attacker_id': pid, 'critical': False, 'skill': True})
        if m['hp'] == 0:
            m['alive'] = False
            m['respawn_at'] = now + (300 if m['kind'] == 'guardiao_tempestade' else (180 if m['kind'] == 'guardiao' else 9))
            await award_monster_kill(pid, p, m)
    save_character(p)
    await status(pid)
    await broadcast({'type': 'monsters', 'monsters': public_monsters()})


async def award_monster_kill(pid, p, m):
    """Award a confirmed kill once, whether from direct damage or burn."""
    stats = MONSTER_STATS[m['kind']]
    earned_xp = stats['xp']
    p['xp']+=earned_xp
    low, high = stats['gold']
    gold = low if low == high else random.randint(low, high)
    p['gold']+=gold
    item='Marca da Tempestade' if m['kind']=='guardiao_tempestade' else ('Selo das Ruinas' if m['kind']=='guardiao' else ('Lasca de runa' if m['kind']=='sentinela_runica' else ('Pele de lobo' if m['kind']=='lobo' else 'Retalho de tecido')))
    p['inventory'][item]=p['inventory'].get(item,0)+1
    if random.random() < 0.15:
        p['inventory']['Pocao de mana'] = p['inventory'].get('Pocao de mana', 0) + 1
        await send(pid, {'type':'item_float','x':m['x'],'y':m['y']-18,'text':'+1 Pocao de mana'})
    if m['kind'] == 'sentinela_runica' and random.random() < 0.12:
        p['inventory']['Nucleo runico'] = p['inventory'].get('Nucleo runico', 0) + 1
        await send(pid, {'type':'notice','text':'Loot epico (12%): Nucleo runico!'})
        await send(pid, {'type':'item_float','x':m['x'],'y':m['y']-18,'text':'+1 Nucleo runico'})
    if m['kind'] == 'guardiao_tempestade':
        storm_rewards = {
            'Guerreiro': ('Lamina da Aurora de Valedouro', 'Armadura do Bastião'),
            'Arqueiro': ('Arco da Bruma Antiga', 'Colete da Sombra Verde'),
            'Mago': ('Cajado do Firmamento', 'Manto das Estrelas'),
        }
        # The real item names are resolved from ITEMS, avoiding invalid loot.
        choices = storm_rewards.get(p.get('combat_class', 'Guerreiro'), storm_rewards['Guerreiro'])
        for reward, chance in zip(choices, (0.15, 0.07)):
            if reward in ITEMS and random.random() < chance:
                award_crypt_gear(p, reward)
                await send(pid, {'type':'notice','text':f'Guardião do Sino Partido: equipamento raro {reward}! (classe exclusiva)'})
                await send(pid, {'type':'item_float','x':m['x'],'y':m['y']-25,'text':'+' + reward})
    # Quest progress is awarded only by a confirmed guardian kill.
    if m['kind'] == 'guardiao' and p.get('guardian_quest') == 'active':
        p['guardian_quest_kills'] = max(1, int(p.get('guardian_quest_kills', 0)))
        p['guardian_quest'] = 'ready'
        await send(pid, {'type':'notice', 'text':'Missão: Guardião da Ruína derrotado! Entrega um Selo a Tessa.'})
    # Independent rare loot roll per defeated monster.
    rare_item = {'lobo':'Presa de lobo', 'saqueador':'Adaga enferrujada',
                 'guardiao':'Fragmento de metal antigo'}.get(m['kind'])
    rare_chance = 0.20 if m['kind']=='saqueador' else 0.15
    rare_drop = bool(rare_item and random.random() < rare_chance)
    if rare_drop:
        p['inventory'][rare_item] = p['inventory'].get(rare_item, 0) + 1
        await send(pid, {'type':'notice', 'text':f'Loot raro ({int(rare_chance*100)}%): {rare_item}!'})
    if m['kind'] == 'saqueador' and p.get('crypt_quest') == 'investigated':
        p['crypt_raiders'] = min(3, int(p.get('crypt_raiders', 0)) + 1)
        if p['crypt_raiders'] >= 3:
            p['crypt_quest'] = 'ready'
            await send(pid, {'type':'notice', 'text':'Ecos da Cripta: 3 saqueadores derrotados. Regressa a Tessa!'})
    if m['kind'] == 'saqueador' and p.get('rune_watch_quest') == 'active':
        p['rune_watch_kills'] = min(5, int(p.get('rune_watch_kills', 0)) + 1)
        if p['rune_watch_kills'] >= 5:
            p['rune_watch_quest'] = 'ready'
            await send(pid, {'type':'notice','text':'Vigilia das Runas: 5 saqueadores derrotados. Regressa a Tessa!'})
    if m['kind'] == 'sentinela_runica' and p.get('sentinel_quest') == 'active':
        p['sentinel_kills'] = min(SENTINEL_QUEST_KILLS, int(p.get('sentinel_kills', 0)) + 1)
        if p['sentinel_kills'] >= SENTINEL_QUEST_KILLS:
            p['sentinel_quest'] = 'ready'
            await send(pid, {'type':'notice','text':f'Sentinelas Runicas: {SENTINEL_QUEST_KILLS} derrotadas. Regressa a Tessa!'})
    if m['kind'] == 'guardiao_tempestade' and p.get('storm_quest') == 'active':
        p['storm_quest'] = 'ready'
        await send(pid, {'type':'notice','text':'Guardião do Sino Partido derrotado! Regressa a Tessa.'})
    if m['kind']=='lobo' and p['quest']=='active': p['kills']+=1
    while p['xp']>=p['level']*100:
        p['xp']-=p['level']*100; p['level']+=1; p['max_hp']+=10; p['hp']=p['max_hp']
    await send(pid,{'type':'notice','text':f'Loot: {item}, {gold} ouro. +XP!' + (' Selo das Ruinas: entrega a Tessa na missão do Guardião da Ruína.' if m['kind']=='guardiao' else '')})
    await send(pid,{'type':'combat_reward','x':m['x'],'y':m['y'],'gold':gold,'xp':earned_xp})
    await send(pid,{'type':'item_float','x':m['x'],'y':m['y'],'text':'+' + item})
    if rare_item and p['inventory'].get(rare_item, 0) > 0 and rare_drop:
        await send(pid,{'type':'item_float','x':m['x'],'y':m['y'],'text':'+' + rare_item})
    await status(pid)
    save_character(p)

# MVP 1.0.4: IA tática da Cripta, simulada pelo servidor.
CRYPT_WIDTH, CRYPT_HEIGHT = 12, 7
CRYPT_HERO_START = (1, 3)
CRYPT_ENEMY_START = (10, 3)
CRYPT_BLOCKS = {(4, 1), (4, 5), (7, 1), (7, 5)}
CRYPT_MAX_HP = (90, 140, 190, 260)
CRYPT_NAMES = ('Esqueleto Errante', 'Sentinela Ossuda', 'Eco Corrompido', 'Velkran O Guardião da Cripta')

def crypt_valid(cell):
    return 0 <= cell[0] < CRYPT_WIDTH and 0 <= cell[1] < CRYPT_HEIGHT and tuple(cell) not in CRYPT_BLOCKS

def crypt_next_step(start, target):
    # BFS evita pilares, sem atravessar paredes nem o jogador.
    from collections import deque
    start, target = tuple(start), tuple(target)
    queue = deque([start]); previous = {start: None}
    while queue:
        cell = queue.popleft()
        if cell == target:
            break
        for delta in ((1,0),(-1,0),(0,1),(0,-1)):
            nxt = (cell[0]+delta[0], cell[1]+delta[1])
            if nxt not in previous and crypt_valid(nxt):
                previous[nxt] = cell; queue.append(nxt)
    if target not in previous:
        return start
    current = target
    while previous[current] is not None and previous[current] != start:
        current = previous[current]
    return current

def start_room(p, stage, index=0):
    now = time.monotonic()
    p.update(dungeon_active=True,dungeon_run_stage=stage,dungeon_pos=[CRYPT_HERO_START[0],CRYPT_HERO_START[1]+index],
             dungeon_enemy_pos=list(CRYPT_ENEMY_START),dungeon_enemy_hp=CRYPT_MAX_HP[stage],
             dungeon_enemy_next_hit=now+1.8,dungeon_next_basic_attack=0.,
             dungeon_special_cells=[],dungeon_boss_phase=1,dungeon_special_next=now+5)


def advance_room(p,stage,index):
    p['dungeon_stage'] = max(stage,p['dungeon_stage'])
    if stage < 4:
        start_room(p,stage,index)
    else:
        p.update(dungeon_active=False,dungeon_run_stage=4)
    if stage == 4 and not p.get('dungeon_claimed',False):
        p['dungeon_claimed'] = True
        p['dungeon_stage'] = 4
        p['gold'] += 600
        p['xp'] += 700
        p['inventory']['Fragmento de metal antigo'] = p['inventory'].get('Fragmento de metal antigo',0)+3
        while p['xp'] >= p['level']*100:
            p['xp'] -= p['level']*100
            p['level'] += 1
            p['max_hp'] += 10
            p['hp'] = p['max_hp']
        return 'Sino Partido purificado! 700 XP, 600 ouro e 3 fragmentos antigos.'
    elif stage == 4:
        # Repeatable reward, server-only. Unique first-clear reward remains untouched.
        repeat_gold = 80
        repeat_xp = 60
        p['gold'] += repeat_gold
        journey.count(p,'repeats',repeat_gold)
        p['xp'] += repeat_xp
        found_fragment = random.random() < 0.20
        if found_fragment:
            p['inventory']['Fragmento de metal antigo'] = p['inventory'].get('Fragmento de metal antigo', 0) + 1
        while p['xp'] >= p['level'] * 100:
            p['xp'] -= p['level'] * 100
            p['level'] += 1
            p['max_hp'] += 10
            p['hp'] = p['max_hp']
        # Rare equipment is granted only by the server, with a unique gear id.
        class_rewards = CRYPT_CLASS_SETS.get(p.get('combat_class', 'Guerreiro'), CRYPT_CLASS_SETS['Guerreiro'])
        reward_suffix = ' + 1 fragmento antigo raro!' if found_fragment else ''
        p['crypt_repeat_clears'] = int(p.get('crypt_repeat_clears', 0)) + 1
        won_any_gear = False
        for item_name, chance in zip(class_rewards, (0.08, 0.06, 0.04)):
            if random.random() < chance:
                award_crypt_gear(p, item_name)
                won_any_gear = True
                reward_suffix += ' + ' + item_name.upper() + ' (raro)!'
        if won_any_gear:
            p['crypt_dry_streak'] = 0
        else:
            p['crypt_dry_streak'] = int(p.get('crypt_dry_streak', 0)) + 1
            if p['crypt_dry_streak'] >= 8:
                missing = crypt_missing_class_items(p)
                # Prioritize uncollected pieces; if set is complete,
                # award one random class piece, never another class's.
                guaranteed = random.choice(missing if missing else class_rewards)
                award_crypt_gear(p, guaranteed)
                p['crypt_dry_streak'] = 0
                reward_suffix += ' + RECOMPENSA GARANTIDA: ' + guaranteed.upper() + '!'
        progress = 8 - int(p['crypt_dry_streak'])
        return f'Cripta purificada novamente! +{repeat_gold} ouro, +{repeat_xp} XP.{reward_suffix} Protecao de saque: {progress} repeticoes sem equipamento ate a garantia.'
    else:
        return f'Sala {stage}/4 concluida! A sala {stage+1}/4 foi aberta automaticamente.'


async def crypt_tick(active_pid, hero, stage, now):
    hero_pos = tuple(hero.get('dungeon_pos', CRYPT_HERO_START))
    enemy_pos = tuple(hero.get('dungeon_enemy_pos', CRYPT_ENEMY_START))
    notices = []
    # Guardian phases are derived from HP, not saved as extra state.
    if stage == 3:
        boss_hp = int(hero.get('dungeon_enemy_hp', 260))
        phase = 3 if boss_hp <= 85 else (2 if boss_hp <= 170 else 1)
        old_phase = int(hero.get('dungeon_boss_phase', 1))
        if phase > old_phase:
            hero['dungeon_boss_phase'] = phase
            notices.append(f'GUARDIAO: FASE {phase}! Os ataques especiais ficaram mais perigosos.')
    else:
        phase = 1
    # Server-authoritative telegraphed attacks: lock the target cells
    # before damage, allowing the player to dodge with WASD or click.
    if stage >= 1:
        pending = hero.get('dungeon_special_cells', [])
        if pending and now >= float(hero.get('dungeon_special_fire_at', 0.0)):
            threatened = {tuple(c) for c in pending}
            if hero_pos in threatened:
                special_damage = hero['dungeon_special_damage']
                hero['hp'] = max(1, int(hero['hp']) - special_damage)
                notices.append(f'Ataque especial de {CRYPT_NAMES[stage]}: -{special_damage} HP!')
            else:
                notices.append('Esquivaste o ataque especial!')
            hero['dungeon_special_cells'] = []
            hero['dungeon_special_next'] = now + (7.0 if stage < 3 else (6.0 - (phase - 1) * 0.75))
        elif not pending and now >= float(hero.get('dungeon_special_next', now + 8.0)):
            x, y = hero_pos
            offsets = [(0, 0)]
            if stage == 2:
                offsets += [(-1, 0), (1, 0)]
            elif stage >= 3:
                offsets += [(-1, 0), (1, 0), (0, -1), (0, 1)]
                if phase >= 2:
                    offsets += [(-2, 0), (2, 0)]
                if phase >= 3:
                    offsets += [(0, -2), (0, 2)]
            hero['dungeon_special_cells'] = [[x + dx, y + dy] for dx, dy in offsets if crypt_valid((x+dx,y+dy))]
            hero['dungeon_special_damage'] = (0,10,14,22+(phase-1)*5)[stage]
            hero['dungeon_special_fire_at'] = now + (1.4 if stage < 3 else (1.4 - (phase - 1) * 0.15))
            notices.append('ATENCAO: sai das casas vermelhas!')

    dungeon_distance = abs(hero_pos[0]-enemy_pos[0])+abs(hero_pos[1]-enemy_pos[1])
    if dungeon_distance > 1:
        mate = party.partner(players,hero)
        step = enemy_pos if mate and active_pid > mate['id'] else crypt_next_step(enemy_pos,hero_pos)
        if mate and list(step) == mate['dungeon_pos']:
            step = enemy_pos
        if step != hero_pos and step != enemy_pos:
            if mate:
                mate['dungeon_enemy_pos'] = list(step)
            hero['dungeon_enemy_pos'] = list(step)
    elif now >= float(hero.get('dungeon_enemy_next_hit', 0.)):
        damage = (5, 8, 11, 16)[min(stage,3)]
        hero['hp'] = max(1, int(hero['hp']) - damage)
        hero['dungeon_enemy_next_hit'] = now + (1.8 if stage < 3 else 1.25)
        notices.append(f'{CRYPT_NAMES[stage]} atacou: -{damage} HP.')
    for message in notices:
        await send(active_pid,dict(type="notice",text=message))
    await status(active_pid)

async def simulation():
    tick_count = 0
    while True:
        await asyncio.sleep(.2)
        tick_count += 1
        world_changed = False
        for node_id, resource in RESOURCE_WORLD.items():
            if resource['ready_at'] and resource['ready_at'] <= time.time():
                old=(resource['x'],resource['y'])
                pos = random_resource_position(resource['kind'], resource['radius'],
                                               exclude=node_id, previous=old)
                if pos is None:
                    resource['ready_at'] = time.time() + 5.0
                    continue
                nx, ny = pos
                resource.update(x=nx,y=ny,ready_at=0.)
                world_changed=True
        if world_changed:
            save_world()
        if tick_count % 10 == 0:
            for active_pid in list(connections):
                if active_pid in players:
                    regen_mana(players[active_pid])
                    await status(active_pid)
        now = time.monotonic()
        # A cada 0.4 s, cada inimigo da Cripta aproxima-se do heroi.
        # Ataques tem intervalo independente do movimento.
        if tick_count % 2 == 0:
            for active_pid, hero in list(players.items()):
                if not hero.get('dungeon_active') or active_pid not in connections:
                    continue
                stage = int(hero.get('dungeon_run_stage', hero.get('dungeon_stage', 0)))
                if stage >= 4 or hero.get('hp', 0) <= 0:
                    continue
                await crypt_tick(active_pid,hero,stage,now)
        changed = False
        for m in monsters.values():
            if not m['alive']:
                if now >= m['respawn_at']:
                    try:
                        x, y = safe_spawn(m['home_x'], m['home_y'], m['kind'], ignore_id='monster:'+m['id'])
                    except RuntimeError:
                        # A temporarily crowded spawn area must never stop the entire world loop.
                        m['respawn_at'] = now + 3.0
                        continue
                    m.update(x=x, y=y, hp=m['max_hp'], alive=True, route=[], next_route_at=0., last_special=now, effects={}, boss_phase=1, pulse_warning=None, dash_warning=None)
                    changed = True
                    if m['kind'] in ('guardiao', 'guardiao_tempestade'):
                        await broadcast({'type':'guardian_spawned', 'text':f'O {monster_name(m["kind"]).upper()} DESPERTOU!' })
                continue
            # Boss phases: transitions are server-owned and reset on respawn.
            if m['kind'] in ('guardiao', 'guardiao_tempestade'):
                health_ratio = m['hp'] / max(1, m['max_hp'])
                new_phase = 3 if health_ratio <= 0.25 else (2 if health_ratio <= 0.60 else 1)
                if new_phase > m.get('boss_phase', 1):
                    m['boss_phase'] = new_phase
                    m['last_special'] = now  # Fair warning before the next pulse.
                    if m['kind'] == 'guardiao_tempestade':
                        # A luta é curta: o pulso da nova fase arranca 2 s depois, não 7 ou 5.
                        m['last_special'] = now - {2: 5.0, 3: 3.0}[new_phase]
                    await broadcast({'type': 'guardian_phase', 'phase': new_phase,
                                     'x': m['x'], 'y': m['y'],
                                     'text': monster_name(m['kind']).upper() + (' · FASE 2!' if new_phase == 2 else ' · FÚRIA FINAL!')})
                    changed = True
            # Debuffs are resolved by the server, not the client.
            for effect_name, effect in list(m.get('effects', {}).items()):
                if now >= effect['until']:
                    del m['effects'][effect_name]
                    changed = True
                    continue
                if effect_name == 'burn' and now >= effect.get('next_tick', 0):
                    effect['next_tick'] = now + 1.0
                    dot = min(m['hp'], int(effect.get('damage', 4)))
                    m['hp'] -= dot
                    if dot:
                        await broadcast({'type':'combat_hit','target_id':m['id'],'x':m['x'],'y':m['y'],'damage':dot,'attacker_id':'burn','effect':'burn'})
                        changed = True
                    if m['hp'] <= 0:
                        # Burn kills share the exact same rewards as direct attacks.
                        owner_pid = str(effect.get('owner_pid', ''))
                        m['alive'] = False
                        m['respawn_at'] = now + (300 if m['kind']=='guardiao_tempestade' else (180 if m['kind']=='guardiao' else 9))
                        m['effects'] = {}
                        if owner_pid in players and players[owner_pid].get('hp', 0) > 0:
                            await award_monster_kill(owner_pid, players[owner_pid], m)
                        changed = True
                        break
            if not m['alive']:
                continue
            # Server-authoritative telegraphed guardian pulse: the boss stays in place
            # while charging, and every living hero may dodge the marked area.
            if m['kind'] in ('guardiao', 'guardiao_tempestade') and m.get('pulse_warning') is not None:
                warning = m['pulse_warning']
                if now >= warning['expires']:
                    m['pulse_warning'] = None
                    m['last_special'] = now
                    hits = []
                    for victim in players.values():
                        if not victim['name'] or expedition(victim) or victim.get('dungeon_active') or victim.get('_house') is not None or victim.get('hp', 0) <= 0:
                            continue
                        if math.hypot(victim['x'] - warning['x'], victim['y'] - warning['y']) > warning['radius']:
                            continue
                        dealt = mitigate(warning['damage'], bonuses(victim)[1])
                        victim['hp'] = max(0, victim['hp'] - dealt)
                        hits.append({'target_id': victim['id'], 'target_x': victim['x'], 'target_y': victim['y'], 'damage': dealt})
                        if victim['hp'] == 0:
                            victim['x'], victim['y'], victim['hp'] = 480., 360., victim['max_hp']
                            await send(victim['id'], {'type': 'notice', 'text': f'Foste derrotado pelo pulso do {monster_name(m["kind"])}.' })
                            await broadcast({'type': 'state', 'player': public_player(victim)})
                        await status(victim['id'])
                    await broadcast({'type': 'guardian_pulse_resolved', 'attacker_id': m['id'], 'x': warning['x'], 'y': warning['y'],
                                     'radius': warning['radius'], 'phase': warning['phase'], 'hits': hits})
                continue
            # Investida do Guardião da Ruína: contra quem o ataca de longe (arco, cajado) ele fecha a
            # distância depois de um aviso curto. Sem isto, andar para trás vencia-o sem sofrer dano.
            if m['kind'] == 'guardiao' and m.get('dash_warning') is not None:
                dash = m['dash_warning']
                if now >= dash['expires']:
                    m['dash_warning'] = None
                    m['last_dash'] = now
                    target = players.get(dash['target'])
                    if 'stun' not in m.get('effects', {}) and target and target['name'] and target['hp'] > 0 and not expedition(target) and not target.get('dungeon_active') and target.get('_house') is None:
                        gap = distance(target, m) - GUARDIAN_DASH_STOP
                        if gap > 0:
                            ux, uy = (target['x'] - m['x']) / max(1., distance(target, m)), (target['y'] - m['y']) / max(1., distance(target, m))
                            for _ in range(int(gap // 12) + 1):
                                m['x'], m['y'] = move_with_obstacles(m['x'], m['y'], ux * min(12., gap), uy * min(12., gap), ignore_id='monster:' + m['id'])
                                gap -= 12
                                if gap <= 0:
                                    break
                            m['route'] = []
                            m['next_route_at'] = 0.
                    changed = True
                continue
            if 'stun' in m.get('effects', {}):
                continue
            nearest = min((p for p in players.values() if p['name'] and not expedition(p) and not p.get('dungeon_active') and p.get('_house') is None and p['hp'] > 0),
                          key=lambda p: distance(p, m), default=None)
            if nearest is None:
                continue
            dist = distance(nearest, m)
            if (m['kind'] == 'guardiao' and m.get('pulse_warning') is None and m.get('dash_warning') is None
                    and GUARDIAN_DASH_MIN < dist <= GUARDIAN_DASH_MAX
                    and now - m.get('last_dash', now - 99.) >= {1: 5.0, 2: 4.0, 3: 3.5}[m.get('boss_phase', 1)]):
                m['dash_warning'] = {'target': nearest['id'], 'expires': now + GUARDIAN_DASH_WARNING}
                await broadcast({'type': 'guardian_dash_warning', 'x': m['x'], 'y': m['y'],
                                 'tx': nearest['x'], 'ty': nearest['y'], 'duration': GUARDIAN_DASH_WARNING})
                continue
            if 24 < dist < (GUARDIAN_DASH_MAX if m['kind']=='guardiao' else 145):
                step = min(4., dist-24) * (1.35 if m['kind'] in ('guardiao','guardiao_tempestade') and m.get('boss_phase', 1) == 3 else 1.0) * ((0.70 if m['kind'] in ('guardiao','guardiao_tempestade') else 0.45) if 'slow' in m.get('effects', {}) else 1.0)
                changed = move_monster(m, nearest, step) or changed
            # Guardian: 3 phases; pulse frequency, radius and damage escalate.
            phase = m.get('boss_phase', 1) if m['kind'] in ('guardiao', 'guardiao_tempestade') else 1
            pulse_cooldown = {1: 9.0, 2: 7.0, 3: 5.0}[phase]
            pulse_radius = {1: 92.0, 2: 115.0, 3: 135.0}[phase]
            if m['kind'] in ('guardiao', 'guardiao_tempestade') and dist <= pulse_radius and now-m.get('last_special', now) >= pulse_cooldown:
                charge_seconds = 1.65 if phase == 1 else (1.35 if phase == 2 else 1.10)
                m['pulse_warning'] = {'x': m['x'], 'y': m['y'], 'radius': pulse_radius,
                                      'damage': MONSTER_STATS[m['kind']]['pulse'][phase - 1],
                                      'phase': phase, 'expires': now + charge_seconds}
                await broadcast({'type': 'guardian_pulse_warning', 'attacker_id': m['id'], 'x': m['x'], 'y': m['y'],
                                 'radius': pulse_radius, 'duration': charge_seconds, 'phase': phase})
                continue
            if dist < (58 if m['kind'] in ('guardiao', 'guardiao_tempestade') else 31) and now-m['last_hit'] >= (({1: 2.3, 2: 1.9, 3: 1.5}[m.get('boss_phase', 1)]) if m['kind'] in ('guardiao', 'guardiao_tempestade') else 1.7):
                m['last_hit'] = now
                dealt = mitigate(MONSTER_STATS[m['kind']]['damage'], bonuses(nearest)[1])
                if random.random() < attribute_evasion(nearest):
                    await broadcast({'type':'monster_attack','attacker_id':m['id'], 'target_id':nearest['id'], 'kind':m['kind'], 'x':nearest['x'], 'y':nearest['y'], 'damage':0, 'miss':True, 'attacker_x':m['x'], 'attacker_y':m['y']})
                    continue
                if class_combat_traits(nearest)['warrior_reduction']:
                    dealt = max(0, round(dealt * 0.90))
                nearest['hp'] = max(0, nearest['hp'] - dealt)
                await broadcast({'type':'monster_attack','attacker_id':m['id'],
                                 'target_id':nearest['id'], 'kind':m['kind'],
                                 'x':nearest['x'], 'y':nearest['y'],
                                 'damage':dealt, 'attacker_x':m['x'], 'attacker_y':m['y']})
                await status(nearest['id'])
                if nearest['hp'] == 0:
                    nearest['x'], nearest['y'], nearest['hp'] = 480., 360., nearest['max_hp']
                    await send(nearest['id'], {'type':'notice','text':'Foste derrotado e regressaste a Valedouro.'})
                    await status(nearest['id'])
                    await broadcast({'type':'state','player':public_player(nearest)})
        if changed:
            await broadcast({'type':'monsters','monsters':public_monsters()})

@asynccontextmanager
async def lifespan(_app):
    init_db()
    load_world()
    monsters.clear()
    for i, (x, y, kind) in enumerate(SPAWNS):
        monsters[str(i)] = new_monster(i, kind, x, y)
    task = asyncio.create_task(simulation())
    yield
    task.cancel()
    with suppress(asyncio.CancelledError):
        await task

VERSION = '1.1.0.8.12'
app = FastAPI(title='Cronicas do Trono Fragmentado', version=VERSION, lifespan=lifespan)

@app.get('/health')
def health():
    return {'status':'ok', 'version':VERSION, 'players':len(players)}

# Limite de tentativas de login falhadas: por nome de utilizador e por endereço, numa janela deslizante.
LOGIN_FAIL_LIMIT = 6
LOGIN_FAIL_WINDOW = 300.0
login_failures = {}


def login_keys(username, host):
    return ('u:' + str(username).casefold(), 'h:' + str(host))


def login_blocked(keys, now=None):
    """Segundos até poder tentar de novo (0 = livre)."""
    now = time.monotonic() if now is None else now
    wait = 0.0
    for key in keys:
        recent = [t for t in login_failures.get(key, []) if now - t < LOGIN_FAIL_WINDOW]
        if recent:
            login_failures[key] = recent
        else:
            login_failures.pop(key, None)
        if len(recent) >= LOGIN_FAIL_LIMIT:
            wait = max(wait, LOGIN_FAIL_WINDOW - (now - recent[0]))
    return wait


def login_failed(keys, now=None):
    now = time.monotonic() if now is None else now
    for key in keys:
        login_failures.setdefault(key, []).append(now)


def login_succeeded(keys):
    login_failures.pop(keys[0], None)       # o endereço continua a contar: só a conta é perdoada


@app.websocket('/ws')
async def socket(ws: WebSocket):
    await ws.accept()
    pid = str(uuid.uuid4())
    require_auth = os.environ.get('TRONO_REQUIRE_AUTH', '1') == '1'
    account_id = None
    session_token = None
    p = {'id':pid, 'x':480., 'y':360., 'hp':100, 'max_hp':100, 'level':1, 'xp':0,
         'gold':0, 'inventory':{}, 'quest':'not_started', 'kills':0,
         'facing':'down', 'walking':False, 'last_attack':0.,
         'name':'', 'attribute_hp_bonus':0, 'attributes':{key:5 for key in ATTRIBUTES}, 'equipment':dict(DEFAULT_EQUIPMENT), 'opened_chests':[], 'chest_cooldowns':{}, 'forest_quest':'locked', 'forest_quest_chests':[], 'guardian_quest':'locked', 'guardian_quest_kills':0, 'crypt_quest':'locked', 'crypt_raiders':0, 'dungeon_stage':0, 'dungeon_claimed':False, 'crypt_dry_streak':0, 'crypt_repeat_clears':0, 'gather_cooldowns':{}, 'gather_positions':{}, 'professions':{'lenhador':0,'mineiro':0,'herbalista':0}, 'subclass_tool':None, 'upgrade_levels':{}, 'gear_bag':[], 'gear_equipped':{}, 'gear_migrated':False, 'bank_items':{}, 'bank_gear':[], 'bank_intro_done':False, 'bank_supply_progress':{}, 'bank_supply_done':False, 'bell_echo_quest':'locked', 'rune_ruins_quest':'locked', 'rune_watch_quest':'locked', 'rune_watch_kills':0, 'sentinel_quest':'locked', 'sentinel_kills':0, 'storm_quest':'locked', 'gender':'masculino', 'valedouro_marks_step':0, 'combat_class':'Guerreiro', 'mana':100, 'max_mana':100, 'mana_potion_starter':False, 'skill_mastery':{}, 'skill_tree':{}}
    for candidate in [(480.,360.), (480.,395.), (440.,395.), (520.,395.), (480.,430.), (440.,430.)]:
        if not blocked(*candidate, ignore_id=pid):
            p['x'],p['y'] = candidate
            break
    p['chronicle'] = {}
    p['journey'] = {}
    p['guild'] = ''
    p['social'] = {}
    fresh_hero_template = copy.deepcopy(p)
    joined = False
    async def enter_world():
        nonlocal joined
        if joined:
            return
        connections[pid], players[pid] = ws, p
        joined = True
        await send(pid, {'type':'welcome','version':VERSION,'id':pid,'players':[public_player(v) for v in players.values()],
                         'monsters':public_monsters(), 'house_doors':[interiors.door(r) for r in OBSTACLES]})
        await send(pid, {'type':'notice','text':'Pressiona Z para escolher um heroi existente, ou N para criar um novo.'})
        await status(pid)
        await broadcast({'type':'join','player':public_player(p)})
    if require_auth:
        await ws.send_json({'type':'auth_required', 'text':'Inicia sessao para entrar no mundo.'})
    else:
        await enter_world()
    try:
        while True:
            msg = await ws.receive_json()
            if not isinstance(msg, dict):
                continue
            kind = msg.get('type')
            if joined and kind in ('auth_login','auth_resume','auth_register'):
                await ws.send_json(dict(type='auth_error',text='Termina a sessão antes de trocar de conta.'))
                continue
            if kind in ('auth_login','auth_register'):
                username, password = msg.get('username'), msg.get('password')
                if not isinstance(username, str) or not isinstance(password, str) or len(username) > 32 or len(password) > 1024:
                    await ws.send_json({'type':'auth_error', 'text':'Credenciais invalidas.'})
                    continue
                if kind == 'auth_register':
                    try:
                        verified = await asyncio.to_thread(create_account, DB_PATH, username, password)
                    except (ValueError, sqlite3.IntegrityError):
                        await ws.send_json(dict(type='auth_error',text='Nome indisponível ou dados inválidos.'))
                        continue
                else:
                    keys = login_keys(username, getattr(getattr(ws, 'client', None), 'host', ''))
                    wait = login_blocked(keys)
                    if wait > 0:
                        await ws.send_json({'type':'auth_error', 'text':'Demasiadas tentativas. Espera %d s.' % math.ceil(wait)})
                        continue
                    verified = await asyncio.to_thread(authenticate, DB_PATH, username, password)
                    if verified is None:
                        login_failed(keys)
                    else:
                        login_succeeded(keys)
                if verified is None:
                    await ws.send_json({'type':'auth_error', 'text':'Credenciais invalidas.'})
                    continue
                account_id = verified
                session_token = issue_session(DB_PATH, account_id)
                await ws.send_json({'type':'auth_ok', 'token':session_token})
                await enter_world()
                continue
            if kind == 'auth_resume':
                account_id = resolve_session(DB_PATH, msg.get('token'))
                session_token = msg.get('token') if account_id else None
                await ws.send_json({'type':'auth_ok'} if account_id else {'type':'auth_error', 'text':'Sessao invalida.'})
                if account_id:
                    await enter_world()
                continue
            if kind == 'auth_logout':
                if account_id is None or not session_token:
                    await ws.send_json({'type':'auth_error', 'text':'Sessao nao autenticada.'})
                    continue
                revoke_session(DB_PATH, session_token)
                session_token = None
                account_id = None
                await ws.send_json({'type':'auth_logged_out'})
                await ws.close(code=1000)
                break
            if require_auth and account_id is None:
                await ws.send_json({'type':'auth_required', 'text':'Autenticacao necessaria.'})
                continue
            if p.get('dungeon_active') and kind not in ('dungeon_action','chat'):
                continue
            if kind == 'list_heroes':
                await send(pid, {'type': 'hero_list', 'heroes': [h for h in list_saved_heroes() if not require_auth or owns_character(DB_PATH, account_id, h['name'])]})
                continue
            if kind == 'check_hero_name':
                # Verificacao no servidor: a interface nao decide se um nome e unico.
                candidate = str(msg.get('name','')).strip()
                valid = 3 <= len(candidate) <= 20 and candidate.replace('_','').isalnum()
                occupied = (character_name_exists(candidate) or any(
                    other.get('name','').casefold() == candidate.casefold()
                    for other in players.values() if other['id'] != pid)) if valid else True
                await send(pid, {'type':'hero_name_check', 'name':candidate, 'exists':occupied})
                continue
            if kind in ('name', 'select_hero'):
                name = str(msg.get('name','')).strip()
                if not (3 <= len(name) <= 20 and name.replace('_','').isalnum()):
                    await send(pid,{'type':'notice','text':'Nome: 3-20 letras/numeros/underscore.'}); continue
                if any(other['name']==name for other in players.values() if other['id']!=pid):
                    await send(pid,{'type':'notice','text':'Esse heroi ja esta ligado.'}); continue
                if require_auth and kind == 'select_hero' and not owns_character(DB_PATH, account_id, name):
                    await send(pid, {'type':'notice','text':'Heroi nao pertence a esta conta.'})
                    continue
                if require_auth and kind == 'name' and character_name_exists(name) and not owns_character(DB_PATH, account_id, name):
                    await send(pid, {'type':'notice','text':'Heroi nao pertence a esta conta.'})
                    continue
                if p.get('partner'):
                    await send(pid,dict(type='notice',text='Sai da dupla em F4 antes de trocar de herói.'))
                    continue
                # Selecionar nunca cria um heroi e nunca herda dados do anterior.
                data = load_character(name)
                if kind == 'select_hero' and data is None:
                    await send(pid, {'type':'notice','text':'Heroi nao encontrado. Pressiona Z e escolhe novamente.'})
                    continue
                if p.get('name') and p['name'] != name:
                    save_character(p)
                if msg.get('create_only', False) and (character_name_exists(name) or any(
                        other.get('name','').casefold() == name.casefold()
                        for other in players.values() if other['id'] != pid)):
                    await send(pid, {'type':'notice','text':'Nome ja utilizado. Escolhe outro.'})
                    continue
                p.clear()
                p.update(copy.deepcopy(fresh_hero_template))
                # O modelo guarda o ponto livre do momento da ligação; outro herói
                # pode tê-lo ocupado entretanto.
                p['x'], p['y'] = free_spawn(pid)
                requested_class = str(msg.get('class', ''))
                if not data and requested_class not in COMBAT_CLASSES:
                    await send(pid, {'type':'notice','text':'Escolhe Guerreiro, Mago ou Arqueiro antes de criar o heroi.'})
                    continue
                if data:
                    p.update({k:v for k,v in data.items() if k in SAVE_FIELDS})
                    p['equipment']={**DEFAULT_EQUIPMENT,**p.get('equipment',{})}
                    p['x'], p['y'] = saved_position(data, pid, (p['x'], p['y']))
                else:
                    p['name']=name
                    p['combat_class']=requested_class
                    # O género só se escolhe aqui; valores inválidos ou em falta (clientes antigos) ficam masculinos.
                    p['gender']=GENDERS.get(str(msg.get('gender', '')).lower(), 'masculino')
                    p['class_locked']=True
                    p['inventory']['Pocao pequena']=2
                    p['gold']=STARTING_GOLD
                # Migracao: herois anteriores conservam a classe que ja tinham.
                # A partir desta versao, a classe passa a ser definitiva.
                p['class_locked'] = True
                p.setdefault('bank_items', {})
                p.setdefault('bank_gear', [])
                p.setdefault('bank_intro_done', False)
                p.setdefault('bank_supply_progress', {})
                p.setdefault('bank_supply_done', False)
                p.setdefault('bell_echo_quest', 'locked')
                p.setdefault('rune_ruins_quest', 'locked')
                p.setdefault('rune_watch_quest', 'locked')
                p.setdefault('rune_watch_kills', 0)
                p.setdefault('sentinel_quest', 'locked')
                p.setdefault('sentinel_kills', 0)
                p.setdefault('storm_quest', 'locked')
                p['gender'] = p.get('gender') if p.get('gender') in GENDERS.values() else 'masculino'
                p.setdefault('skill_mastery', {})
                p.setdefault('skill_tree', {})
                p['crypt_dry_streak'] = max(0, min(7, int(p.get('crypt_dry_streak', 0))))
                p['crypt_repeat_clears'] = max(0, int(p.get('crypt_repeat_clears', 0)))
                p.setdefault('max_mana', 100)
                p.setdefault('mana', p['max_mana'])
                if not p.get('mana_potion_starter', False):
                    p['inventory']['Pocao de mana'] = p['inventory'].get('Pocao de mana', 0) + 5
                    p['mana_potion_starter'] = True
                sync_level_mana(p)
                migrate_gear(p)
                removed_incompatible = reconcile_class_equipment(p)
                if removed_incompatible:
                    await send(pid, {'type':'notice','text':'Equipamento de outra classe movido para a mochila: ' + ', '.join(removed_incompatible)})
                if require_auth and data is None:
                    claim_new_character(DB_PATH, account_id, name)
                save_character(p)
                await send(pid,{'type':'notice','text':f'Heroi {name} carregado e guardado.'})
                await send(pid,plaza.ground(DB_PATH))
                await send(pid, {'type':'hero_selected','name':p['name']})
                await status(pid)
                await broadcast({'type':'state','player':public_player(p)})
                continue
            if not p['name']:
                continue
            if p.get('_house') is not None:
                # Do diário, o histórico e o grupo não mexem no mundo; o resto é lá fora.
                diary = str(msg.get('action', '')) if kind == 'journal' else ''
                if kind not in INDOOR_KINDS and not (diary == 'history' or diary.startswith(('accept:', 'invite:', 'disband'))):
                    await send(pid, {'type':'notice','text':'Sai da casa para fazer isso.'})
                    continue
                if kind == 'leave_house':
                    await leave_house(pid, p)
                    continue
                if kind == 'interact':
                    house = p['_house']
                    if math.dist((p['x'], p['y']), interiors.npc_position(house)) <= interiors.TALK_RANGE:
                        _, _, resident, _, _, line = interiors.HOUSES[house]
                        await send(pid, {'type':'npc','name':resident,'text':line})
                    else:
                        await send(pid, {'type':'notice','text':'Aproxima-te do morador para conversar.'})
                    continue
            if kind == 'enter_house':
                index = msg.get('house')
                if isinstance(index, int) and not isinstance(index, bool):
                    await enter_house(pid, p, index)
                continue
            if kind == "adventure":
                await adventure.handle(sys.modules[__name__],p,msg)
                continue
            if p.get("_field") and kind not in ("chat","social"):
                continue
            if expedition(p) and kind not in ('journal','chat','social'):
                continue
            if kind == 'social':
                result, other = social.change(players,p,str(msg.get('action','')),
                                              str(msg.get('target','')).strip(),save_character)
                if other:
                    await send(other['id'],dict(**social.panel(players,other),text='Atualização de guilda · F9'))
                    await status(other['id'])
                await send(pid,dict(**social.panel(players,p),text=result))
                if result:
                    await status(pid)
                continue
            if kind == 'chat':
                await plaza.chat(sys.modules[__name__],p,msg)
                continue
            if kind in ('guild','drop','pickup'):
                result = plaza.transact(sys.modules[__name__],p,msg)
                if kind != 'guild':
                    await broadcast(plaza.ground(DB_PATH))
                await send(pid,dict(type='notice',text=result))
                await status(pid)
                continue
            if kind == 'auto_attributes':
                plaza.allocate(p,ensure_attributes(p))
                save_character(p)
                await status(pid)
                continue
            if kind == 'journal' and not p.get('dungeon_active'):
                key = str(msg.get('action',''))
                if key == 'history':
                    p['history_open'] = not p.get('history_open')
                    await status(pid)
                    continue
                if key.startswith(('accept:', 'invite:', 'disband')):
                    result, other = party.action(players,p,key)
                    if other:
                        info = f"{p['name']} convida-te para a Cripta · F4" if key.startswith('invite:') else result
                        await send(other['id'],dict(type='notice',text=info))
                        await status(other['id'])
                else:
                    before = p['gold']
                    previous = expedition(p)
                    result = chronicle.act(p,key)
                    if previous != expedition(p):
                        p['walking'] = False
                        p.pop('ready_until',None)
                        save_character(p)
                        await broadcast(dict(type='state',player=public_player(p)))
                        await send(pid,dict(type='notice',text=result))
                        await status(pid)
                        continue
                    if key.startswith('sell:') and p['gold'] > before:
                        journey.count(p,'contracts',p['gold']-before)
                save_character(p)
                await send(pid,dict(type='notice',text=result))
                await status(pid)
                continue
            if kind == 'use_mana_potion':
                if p['inventory'].get('Pocao de mana', 0) <= 0:
                    await send(pid, {'type':'notice','text':'Sem pocoes de mana no inventario.'})
                elif p.get('mana',100) >= p.get('max_mana',100):
                    await send(pid, {'type':'notice','text':'Mana ja esta cheia.'})
                else:
                    before = p.get('mana',100)
                    p['mana'] = min(p.get('max_mana',100), before + 50)
                    journey.count(p,'mana')
                    p['inventory']['Pocao de mana'] -= 1
                    if p['inventory']['Pocao de mana'] <= 0:
                        del p['inventory']['Pocao de mana']
                    await send(pid, {'type':'notice','text':f'Pocao de mana: +{p["mana"] - before} MP.'})
                save_character(p)
                await status(pid)
                continue
            if kind == 'unlock_skill_node':
                if not p.get('name'):
                    await send(pid, {'type':'notice','text':'Carrega primeiro o heroi.'})
                    continue
                cls = p.get('combat_class', 'Guerreiro')
                node = str(msg.get('node',''))
                nodes = p.setdefault('skill_tree', {}).setdefault(cls, [])
                mastery_level = min(5, max(0, int(p.get('skill_mastery', {}).get(cls, 0))) // 8)
                required = {'power':1, 'guard':3, 'mastery':4, 'resilience':5, 'technique':2}
                if node not in required:
                    await send(pid, {'type':'notice','text':'Talento desconhecido.'})
                elif node in nodes:
                    await send(pid, {'type':'notice','text':'Talento ja desbloqueado.'})
                elif mastery_level < required[node]:
                    await send(pid, {'type':'notice','text':f'Precisas de maestria nivel {required[node]} nesta classe.'})
                elif node in ('guard', 'mastery', 'resilience', 'technique') and 'power' not in nodes:
                    await send(pid, {'type':'notice','text':'Desbloqueia primeiro o talento de ataque.'})
                else:
                    nodes.append(node)
                    save_character(p)
                    await status(pid)
                    await send(pid, {'type':'notice','text':f'Talento {node} desbloqueado para {cls}!'})
                continue
            if kind == 'allocate_attribute':
                if not p.get('name'):
                    await send(pid, {'type':'notice','text':'Carrega primeiro o personagem.'})
                    continue
                attribute = str(msg.get('attribute', ''))
                available = ensure_attributes(p)
                if attribute not in ATTRIBUTES or available < 1:
                    await send(pid, {'type':'notice','text':'Atributo invalido ou pontos insuficientes.'})
                    await status(pid)
                    continue
                p['attributes'][attribute] += 1
                save_character(p)
                await status(pid)
                await send(pid, {'type':'notice','text':f'{attribute.capitalize()} aumentado! Restam {available-1} pontos.'})
                continue
            if kind == 'choose_class':
                if not p['name']:
                    await send(pid,{'type':'notice','text':'Carrega primeiro o teu heroi com N.'})
                    continue
                if p.get('class_locked', False):
                    await send(pid,{'type':'notice','text':'A classe deste personagem e definitiva e nao pode ser alterada.'})
                    continue
                chosen = str(msg.get('class',''))
                if chosen not in COMBAT_CLASSES:
                    await send(pid,{'type':'notice','text':'Classe invalida.'})
                    continue
                # Itens exclusivos nunca ficam ativos numa classe incompatível.
                # Retira-os para a mochila, preservando ID, melhoria e encantamento.
                for equipped_slot, equipped_name in list(p['equipment'].items()):
                    if equipped_name and CLASS_EXCLUSIVE_ITEMS.get(equipped_name) not in (None, chosen):
                        p['equipment'][equipped_slot] = None
                        p['inventory'][equipped_name] = p['inventory'].get(equipped_name, 0) + 1
                        gear_put(p, p['gear_equipped'].pop(equipped_slot, None))
                p['combat_class'] = chosen
                await broadcast({'type':'state','player':public_player(p)})
                save_character(p)
                await status(pid)
                await send(pid,{'type':'notice','text':f'Classe ativa: {chosen}. Os atributos foram atualizados.'})
                continue
            if kind == 'bank_transfer':
                if p.get('name') and distance(p, {'x':BANK_KEEPER[0], 'y':BANK_KEEPER[1]}) > BANK_RANGE:
                    await send(pid, {'type':'notice','text':'Aproxima-te da Guardiã do Armazém para transferir itens.'})
                    continue
                if not p.get('name'):
                    await send(pid, {'type':'notice','text':'Carrega primeiro o heroi (N).'})
                    continue
                direction = str(msg.get('direction',''))
                item = str(msg.get('item',''))
                gear_id = str(msg.get('gear_id',''))
                if direction not in ('deposit','withdraw') or not item or len(item) > 100:
                    await send(pid, {'type':'notice','text':'Pedido de armazem invalido.'})
                    continue
                bank_items = p.setdefault('bank_items', {})
                bank_gear = p.setdefault('bank_gear', [])
                source = p['inventory'] if direction == 'deposit' else bank_items
                target = bank_items if direction == 'deposit' else p['inventory']
                source_gear = p['gear_bag'] if direction == 'deposit' else bank_gear
                target_gear = bank_gear if direction == 'deposit' else p['gear_bag']
                if item == 'Selo das Ruinas':
                    await send(pid, {'type':'notice','text':'Itens de missao nao podem ser armazenados.'})
                    continue
                if int(source.get(item,0)) < 1:
                    await send(pid, {'type':'notice','text':'Item indisponivel no compartimento de origem.'})
                    continue
                if item in ITEMS:
                    gear = next((entry for entry in source_gear if entry.get('id') == gear_id and entry.get('name') == item), None)
                    if not gear:
                        await send(pid, {'type':'notice','text':'Equipamento individual nao encontrado.'})
                        continue
                    source_gear.remove(gear)
                    target_gear.append(gear)
                elif gear_id:
                    await send(pid, {'type':'notice','text':'Identificador inesperado.'})
                    continue
                source[item] -= 1
                if source[item] == 0:
                    del source[item]
                target[item] = int(target.get(item,0)) + 1
                # Recompensa unica por personagem na primeira entrega ao armazem.
                first_deposit = direction == 'deposit' and not p.get('bank_intro_done', False)
                if first_deposit:
                    p['bank_intro_done'] = True
                    p['gold'] += 75
                    p['inventory']['Pocao pequena'] = int(p['inventory'].get('Pocao pequena', 0)) + 2
                # Segunda missao: deposito cumulativo de recursos, por personagem.
                # A contagem e feita apenas nos depositos validos pelo servidor.
                supply_completed_now = False
                if direction == 'deposit' and p.get('bank_intro_done', False) and not p.get('bank_supply_done', False):
                    goals = {'Fragmento de madeira': 5, 'Fragmento de rocha': 3}
                    if item in goals:
                        progress = p.setdefault('bank_supply_progress', {})
                        progress[item] = min(goals[item], int(progress.get(item, 0)) + 1)
                        if all(int(progress.get(resource, 0)) >= needed for resource, needed in goals.items()):
                            p['bank_supply_done'] = True
                            p['gold'] += 180
                            p['xp'] += 120
                            supply_completed_now = True
                save_character(p)
                await status(pid)
                if supply_completed_now:
                    await send(pid, {'type':'notice','text':'Guardiã: Reserva de Valedouro concluida! +180 ouro e +120 XP.'})
                elif first_deposit:
                    await send(pid, {'type':'notice','text':'Guardiã: Excelente! Missao A primeira entrega concluida! +75 ouro e +2 Pocoes pequenas.'})
                else:
                    await send(pid, {'type':'notice','text':('Guardado' if direction == 'deposit' else 'Retirado') + ': ' + item})
                continue
            if kind in ('buy','equip','unequip','use','sell','equip_tool','unequip_tool'):
                if not p['name']:
                    await send(pid,{'type':'notice','text':'Primeiro escolhe um nome com N.'}); continue
                item = str(msg.get('item',''))
                if kind=='equip_tool' and item in SUBCLASS_TOOLS and p['inventory'].get(item,0)>0:
                    old=p.get('subclass_tool')
                    if old:
                        p['inventory'][old]=p['inventory'].get(old,0)+1
                    p['inventory'][item]-=1
                    if p['inventory'][item]<=0: del p['inventory'][item]
                    p['subclass_tool']=item
                    await send(pid,{'type':'notice','text':f'Ferramenta ativa: {item}. Apenas uma de cada vez.'})
                elif kind=='unequip_tool' and item in SUBCLASS_TOOLS and p.get('subclass_tool')==item:
                    p['subclass_tool']=None
                    p['inventory'][item]=p['inventory'].get(item,0)+1
                    await send(pid,{'type':'notice','text':f'Retiraste {item}.'})
                elif kind=='buy' and item in SMITH_STOCK and distance(p,{'x':BLACKSMITH[0],'y':BLACKSMITH[1]})<=90:
                    price=ITEMS[item]['price']
                    required_class = CLASS_EXCLUSIVE_ITEMS.get(item)
                    if required_class and p.get('combat_class', 'Guerreiro') != required_class:
                        # Evita gastar ouro num item que esta classe nunca poderá equipar.
                        await send(pid,{'type':'notice','text':f'{item} é exclusivo da classe {required_class}. Compra não realizada.'})
                    elif p['gold']>=price:
                        p['gold']-=price; p['inventory'][item]=p['inventory'].get(item,0)+1
                        if item in ITEMS: p['gear_bag'].append(new_gear(item))
                        await send(pid,{'type':'notice','text':f'Compraste {item} por {price} ouro.'})
                    else: await send(pid,{'type':'notice','text':'Ouro insuficiente.'})
                elif kind=='equip' and item in ITEMS and p['inventory'].get(item,0)>0:
                    required_class = CLASS_EXCLUSIVE_ITEMS.get(item)
                    if required_class and p.get('combat_class', 'Guerreiro') != required_class:
                        await send(pid, {'type':'notice','text':f'{item} exige a classe {required_class}. O equipamento foi preservado.'})
                        continue
                    required_level = EQUIPMENT_LEVEL_REQUIREMENTS.get(item, 1)
                    if p['level'] < required_level:
                        await send(pid, {'type':'notice','text':f'{item} exige nivel {required_level}. Nivel atual: {p["level"]}. O item continua na mochila.'})
                        continue
                    gear_id = str(msg.get('gear_id','')) or None
                    chosen_gear = gear_take(p,item,gear_id)
                    if chosen_gear is None:
                        await send(pid,{'type':'notice','text':'Unidade de equipamento nao encontrada.'})
                        continue
                    slot=ITEMS[item]['slot']; previous=p['equipment'][slot]
                    p['inventory'][item]-=1
                    if p['inventory'][item]==0: del p['inventory'][item]
                    if previous:
                        p['inventory'][previous]=p['inventory'].get(previous,0)+1
                        gear_put(p,p['gear_equipped'].pop(slot,None))
                    p['equipment'][slot]=item
                    p['gear_equipped'][slot]=chosen_gear
                    await send(pid,{'type':'notice','text':f'Equipaste {item}.'})
                    await broadcast({'type':'state','player':public_player(p)})
                elif kind=='unequip' and item in ITEMS and p['equipment'].get(ITEMS[item]['slot'])==item:
                    slot=ITEMS[item]['slot']
                    p['equipment'][slot]=None
                    gear_put(p,p['gear_equipped'].pop(slot,None))
                    p['inventory'][item]=p['inventory'].get(item,0)+1
                    await send(pid,{'type':'notice','text':f'Retiraste {item}.'})
                    await broadcast({'type':'state','player':public_player(p)})
                elif kind=='use' and item in ('Pocao pequena','Pocao media','Pocao completa') and p['inventory'].get(item,0)>0 and p['hp']<p['max_hp']:
                    p['inventory'][item]-=1
                    if p['inventory'][item]==0: del p['inventory'][item]
                    journey.count(p,'heals')
                    hp_before = p['hp']
                    p['hp']=min(p['max_hp'],p['hp']+{'Pocao pequena':35,'Pocao media':100,'Pocao completa':p['max_hp']}[item])
                    healed = p['hp'] - hp_before
                    await broadcast({'type':'healing_effect', 'target_id':pid,
                                     'x':p['x'], 'y':p['y'], 'amount':healed})
                    await send(pid,{'type':'notice','text':f'Pocao usada: +{healed} HP.'})
                elif kind=='sell' and item in SELL_PRICES and distance(p,{'x':BLACKSMITH[0],'y':BLACKSMITH[1]})<=90:
                    try: quantity=int(msg.get('quantity',1))
                    except (ValueError,TypeError): quantity=0
                    if quantity < 1 or quantity > 9999:
                        await send(pid,{'type':'notice','text':'Quantidade invalida: escolhe entre 1 e 9999.'})
                    elif p['inventory'].get(item,0)<quantity:
                        await send(pid,{'type':'notice','text':f'So tens {p["inventory"].get(item,0)}x {item}; lote pedido: {quantity}.'})
                    else:
                        gear_id = str(msg.get('gear_id','')) or None
                        if item in ITEMS and gear_id:
                            if quantity != 1 or not any(g.get('id')==gear_id and g.get('name')==item for g in p['gear_bag']):
                                await send(pid,{'type':'notice','text':'Venda individual invalida.'})
                                continue
                        p['inventory'][item]-=quantity
                        if item in ITEMS:
                            for n in range(quantity):
                                gear_take(p,item,gear_id if n == 0 else None)
                        if p['inventory'][item]==0: del p['inventory'][item]
                        earned=SELL_PRICES[item]*quantity
                        p['gold']+=earned
                        await send(pid,{'type':'notice','text':f'Vendeste {quantity}x {item} por {earned} ouro.'})
                else:
                    await send(pid,{'type':'notice','text':'Acao indisponivel, item em falta ou longe do ferreiro.'})
                save_character(p); await status(pid)
                continue
            if kind == 'upgrade':
                if not p['name'] or distance(p,{'x':BLACKSMITH[0],'y':BLACKSMITH[1]})>90:
                    await send(pid,{'type':'notice','text':'Aproxima-te do Ferreiro para melhorar equipamentos.'}); continue
                slot = str(msg.get('slot',''))
                if slot not in DEFAULT_EQUIPMENT:
                    await send(pid,{'type':'notice','text':'Espaco de equipamento invalido.'}); continue
                item = p['equipment'].get(slot)
                if item not in ITEMS:
                    await send(pid,{'type':'notice','text':'Equipa primeiro um item neste espaco.'}); continue
                gear = p['gear_equipped'].get(slot)
                if not gear: continue
                current = max(0, min(10, int(gear.get('level',0))))
                if current >= 10:
                    await send(pid,{'type':'notice','text':f'{item} ja esta no nivel maximo +10.'}); continue
                costs = upgrade_cost(current)
                if p['gold'] < costs['gold'] or any(p['inventory'].get(k,0)<v for k,v in costs.items() if k!='gold' and v>0):
                    await send(pid,{'type':'notice','text':f'Materiais ou ouro insuficientes para melhorar {item}.'}); continue
                p['gold'] -= costs['gold']
                for material, amount in costs.items():
                    if material == 'gold' or amount == 0: continue
                    p['inventory'][material] -= amount
                    if p['inventory'][material] == 0: del p['inventory'][material]
                success = random.random() < UPGRADE_CHANCES[current]/100.
                if success:
                    gear['level'] = current + 1
                await send(pid, {'type':'craft_result','success':success,'item':f'{item} +{current+1}', 'x':p['x'],'y':p['y']})
                await send(pid,{'type':'notice','text':f'{"SUCESSO" if success else "FALHOU"}: {item} +{current+1}. Materiais consumidos; equipamento preservado.'})
                save_character(p); await status(pid)
                continue
            if kind == 'enchant':
                if not p['name'] or distance(p,{'x':BLACKSMITH[0],'y':BLACKSMITH[1]}) > 90:
                    await send(pid,{'type':'notice','text':'Aproxima-te do Ferreiro.'}); continue
                slot = str(msg.get('slot',''))
                chosen = str(msg.get('enchant',''))
                gear = p.get('gear_equipped',{}).get(slot)
                if not gear or chosen not in ENCHANTS:
                    await send(pid,{'type':'notice','text':'Seleciona um equipamento e encantamento valido.'}); continue
                if gear.get('enchant'):
                    await send(pid,{'type':'notice','text':'Este equipamento ja tem encantamento.'}); continue
                cost = {'gold': 900, 'Barra de ferro': 2, 'Fragmento de metal antigo': 1}
                if p['gold'] < cost['gold'] or any(p['inventory'].get(k,0)<v for k,v in cost.items() if k!='gold'):
                    await send(pid,{'type':'notice','text':'Encantamento requer 900 ouro, 2 barras e 1 fragmento antigo.'}); continue
                p['gold'] -= cost['gold']
                for material in ('Barra de ferro','Fragmento de metal antigo'):
                    p['inventory'][material] -= cost[material]
                    if not p['inventory'][material]: del p['inventory'][material]
                success = random.random() < ENCHANTS[chosen]['chance']
                if success: gear['enchant'] = chosen
                await send(pid,{'type':'craft_result','success':success,'item':chosen,'x':p['x'],'y':p['y']})
                await send(pid,{'type':'notice','text':('Encantamento '+chosen+' aplicado!' if success else 'Encantamento falhou; equipamento preservado.')})
                save_character(p); await status(pid)
                continue
            if kind == 'move':
                dx, dy = msg.get('dx'), msg.get('dy')
                if any(isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) for v in (dx,dy)):
                    continue
                mag = math.hypot(dx,dy)
                if mag > .01 and not accept_move(p, time.monotonic()):
                    continue  # mensagens acima do ritmo do cliente não aceleram o herói
                if mag > 1:
                    dx,dy = dx/mag,dy/mag
                p['x'], p['y'] = move_with_obstacles(p['x'], p['y'], dx*SPEED_PER_TICK, dy*SPEED_PER_TICK, ignore_id=pid)
                p['walking']=mag>.01
                if abs(dx)>abs(dy): p['facing']='right' if dx>0 else 'left'
                elif abs(dy)>.01: p['facing']='down' if dy>0 else 'up'
                if p.get('_house') is not None and p['walking'] and dy >= 0 and interiors.in_exit(p['_house'], p['x'], p['y']):
                    await leave_house(pid, p)
                    continue
                await broadcast({'type':'state','player':public_player(p)})
            elif kind == 'open_chest':
                # Cooldowns are Unix timestamps, saved per character in SQLite.
                # Old opened_chests are migrated to a fresh 5-minute cooldown once.
                chest_id = str(msg.get('chest_id', ''))
                chest_positions = {
                    'forest_ancient_01': (1735.0, 1060.0),
                    'forest_ancient_02': (1170.0, 1010.0),
                    'valley_supply_01': (1030.0, 665.0),
                }
                if not p['name']:
                    await send(pid, {'type':'notice','text':'Escolhe primeiro o nome do heroi (N).'})
                elif chest_id not in chest_positions:
                    await send(pid, {'type':'notice','text':'Bau desconhecido.'})
                elif math.hypot(p['x']-chest_positions[chest_id][0], p['y']-chest_positions[chest_id][1]) > 85.0:
                    await send(pid, {'type':'notice','text':'Aproxima-te do bau para abrir.'})
                else:
                    now = time.time()
                    cooldowns = p.setdefault('chest_cooldowns', {})
                    if chest_id in p.get('opened_chests', []) and chest_id not in cooldowns:
                        cooldowns[chest_id] = now + 300.0
                        save_character(p)
                    remaining = max(0, int(math.ceil(float(cooldowns.get(chest_id, 0)) - now)))
                    if remaining:
                        await send(pid, {'type':'notice','text':f'Bau vazio. Reaparece em {remaining//60:02d}:{remaining%60:02d}.'})
                    else:
                        cooldowns[chest_id] = now + 300.0
                        # Quest progress is only earned on a successful chest opening.
                        if p.get('forest_quest') == 'active':
                            discoveries = p.setdefault('forest_quest_chests', [])
                            if chest_id not in discoveries:
                                discoveries.append(chest_id)
                                if len(discoveries) >= 2:
                                    p['forest_quest'] = 'ready'
                                    await send(pid, {'type':'notice','text':'Exploracao concluida! Regressa a Tessa para receber a recompensa.'})
                        p['gold'] += 75
                        p['xp'] += 60
                        p['inventory']['Pocao pequena'] = p['inventory'].get('Pocao pequena', 0) + 2
                        while p['xp'] >= p['level']*100:
                            p['xp'] -= p['level']*100
                            p['level'] += 1
                            p['max_hp'] += 10
                            p['hp'] = p['max_hp']
                        save_character(p)
                        await status(pid)
                        await send(pid, {'type':'chest_reward','chest_id':chest_id,
                                         'x':chest_positions[chest_id][0],
                                         'y':chest_positions[chest_id][1],
                                         'gold':75,'xp':60,'potions':2})
                        await send(pid, {'type':'notice','text':'Bau: +75 ouro, +60 XP, +2 pocoes! Volta em 5 minutos.'})
            elif kind == 'smith_interact':
                if distance(p, {'x':BLACKSMITH[0], 'y':BLACKSMITH[1]}) <= 95:
                    await send(pid, {'type':'smith_dialog', 'name':'Ferreiro', 'text':'Bem-vindo a minha forja! Queres comprar, vender ou fabricar equipamentos e pocoes?'})
                else:
                    await send(pid, {'type':'notice', 'text':'Aproxima-te do Ferreiro para conversar.'})
            elif kind == 'dungeon_action':
                action = str(msg.get('action',''))
                stage = int(p.get('dungeon_run_stage',p.get('dungeon_stage',0))) if p.get('dungeon_active') else int(p.get('dungeon_stage',0))
                if not p.get('name') or p.get('crypt_quest') != 'completed':
                    await send(pid, {'type':'notice','text':'Conclui primeiro Ecos da Cripta com Tessa.'})
                    continue
                if action == 'enter':
                    if math.hypot(p['x']-1500.,p['y']-1040.) > 175.:
                        await send(pid, {'type':'notice','text':'Aproxima-te do portal da Cripta para entrar.'})
                        continue
                    if p.get('dungeon_active'):
                        continue
                    mate = party.partner(players,p)
                    members = [p]
                    if mate:
                        now = time.monotonic()
                        p['ready_until'] = now+30
                        if (expedition(mate) or mate.get('_house') is not None or mate.get('ready_until',0) < now or mate['crypt_quest'] != 'completed'
                                or math.hypot(mate['x']-1500,mate['y']-1040)>175):
                            await send(pid,dict(type='notice',text='À espera do par por 30 s. Ambos devem usar K no portal.'))
                            continue
                        members.append(mate)
                        stage = min(stage,mate['dungeon_stage'])
                    for index,member in enumerate(members):
                        member.pop('ready_until',None)
                        start_room(member,stage if stage < 4 else 0,index)
                    for member in members:
                        await status(member['id'])
                    continue
                elif action == 'leave':
                    mate = party.partner(players,p)
                    p['dungeon_active'] = False
                    if mate:
                        mate['dungeon_active'] = False
                        await status(mate['id'])
                    await send(pid,dict(type='notice',text='Expedição encerrada. Salas concluídas guardadas.'))
                elif action == 'walk':
                    if not p.get('dungeon_active') or stage >= 4:
                        continue
                    dx, dy = int(msg.get('dx',0)), int(msg.get('dy',0))
                    if abs(dx)+abs(dy) != 1:
                        continue
                    # Corredor por sala: 12 x 7. Os pilares bloqueiam a passagem.
                    old = p.get('dungeon_pos',list(CRYPT_HERO_START))
                    nx,ny = int(old[0])+dx,int(old[1])+dy
                    # A mesma regra de colisão é usada pela IA e pelo herói.
                    if crypt_valid((nx,ny)) and (nx,ny) != tuple(p.get('dungeon_enemy_pos',list(CRYPT_ENEMY_START))):
                        p['dungeon_pos'] = [nx,ny]
                    await status(pid)
                elif action in ('attack','heal','strike'):
                    if not p.get('dungeon_active') or stage >= 4 or p.get('hp',0) <= 0:
                        continue
                    if action == 'heal':
                        if p['inventory'].get('Pocao pequena',0) < 1:
                            await send(pid, {'type':'notice','text':'Sem pocoes pequenas para curar.'})
                            continue
                        journey.count(p,'heals')
                        p['inventory']['Pocao pequena'] -= 1
                        p['hp'] = min(p['max_hp'],p['hp']+40)
                    else:
                        crypt_now = time.monotonic()
                        if crypt_now < float(p.get('dungeon_next_basic_attack', 0.0)):
                            continue
                        cell = p.get('dungeon_pos',CRYPT_HERO_START)
                        enemy_cell = p.get('dungeon_enemy_pos',CRYPT_ENEMY_START)
                        dungeon_distance = abs(int(cell[0])-int(enemy_cell[0]))+abs(int(cell[1])-int(enemy_cell[1]))
                        crypt_class = str(p.get('combat_class', 'Guerreiro'))
                        crypt_range = 1 if crypt_class == 'Guerreiro' else (3 if crypt_class == 'Arqueiro' else 2)
                        if dungeon_distance > crypt_range:
                            await send(pid, {'type':'notice','text':f'Fora de alcance: {dungeon_distance} casas. Alcance de {crypt_class}: {crypt_range} casas.'})
                            continue
                        damage = max(12, 12 + p['level']*2 + bonuses(p)[0])
                        if action == 'strike':
                            title,_,_,extra,heal = chronicle.mastery(p)
                            if not title or crypt_now < p.get('strike_at',0):
                                continue
                            p['strike_at'] = crypt_now+8
                            damage += extra
                            p['hp'] = min(p['max_hp'],p['hp']+heal)
                        p['dungeon_next_basic_attack'] = crypt_now + 0.65
                        p['dungeon_enemy_hp'] = max(0, int(p.get('dungeon_enemy_hp',90))-damage)
                    mate = party.partner(players,p)
                    members = [p,mate] if mate else [p]
                    if mate:
                        mate['dungeon_enemy_hp'] = p['dungeon_enemy_hp']
                    if p['dungeon_enemy_hp'] <= 0:
                        # Commit every transition before yielding to the other socket.
                        messages = [advance_room(member,stage+1,i) for i,member in enumerate(members)]
                        save_party(members)
                        for member,message in zip(members,messages):
                            await send(member['id'],dict(type='notice',text=message))
                    else:
                        save_character(p)
                    if mate:
                        await status(mate['id'])
                await status(pid)
            elif kind == 'interact':
                marks_dialogue = interact_valedouro_marks(p)
                if marks_dialogue:
                    speaker, dialogue = marks_dialogue
                    await status(pid)
                    await send(pid, {'type':'npc', 'name':speaker, 'text':dialogue})
                    continue
                # Primeiro capitulo da Cripta do Sino Partido: pista ambiental
                # validada no servidor; nunca aceitar posicoes enviadas pelo cliente.
                if p.get('bell_echo_quest') == 'completed' and p.get('rune_ruins_quest','locked') == 'active' and math.hypot(p['x']-1500., p['y']-1040.) <= 175.:
                    p['rune_ruins_quest'] = 'ready'
                    if p['name']: save_character(p)
                    await status(pid)
                    await send(pid, {'type':'npc','name':'Pedra Runica','text':'As marcas da pedra respondem ao Eco do Sino. Uma inscricao aponta para as profundezas de Valedouro. Regressa a Tessa.'})
                elif p.get('rune_ruins_quest') == 'ready' and math.hypot(p['x']-1500., p['y']-1040.) <= 175.:
                    await send(pid, {'type':'npc','name':'Pedra Runica','text':'A inscricao foi copiada. Regressa a Tessa para concluir a investigacao.'})
                elif p.get('crypt_quest') == 'completed' and math.hypot(p['x']-1500., p['y']-1040.) <= 175.:
                    await send(pid, {'type':'npc','name':'Portal da Cripta','text':'O selo foi quebrado. Pressiona K para entrar na Cripta do Sino Partido.'})
                elif p.get('crypt_quest') == 'active' and math.hypot(p['x']-1500., p['y']-1040.) <= 175.:
                    p['crypt_quest'] = 'investigated'
                    if p['name']: save_character(p)
                    await status(pid)
                    await send(pid, {'type':'npc','name':'Ecos da Cripta','text':'Entre as pedras ha um sino partido e marcas de saqueadores. Derrota 3 saqueadores e regressa a Tessa.'})
                elif math.hypot(p['x']-TESSA[0],p['y']-TESSA[1]) > 68:
                    await send(pid,{'type':'npc','name':'Sistema','text':'Aproxima-te de Tessa.'})
                elif p['quest']=='not_started':
                    p['quest']='active'
                    await send(pid,{'type':'npc','name':'Tessa','text':'Derrota 3 lobos e regressa para receberes uma recompensa!'})
                    await status(pid)
                elif p['quest']=='active' and p['kills']>=3:
                    p['quest']='completed'; p['gold']+=50; p['xp']+=100
                    p['inventory']['Pocao pequena']=p['inventory'].get('Pocao pequena',0)+2
                    while p['xp']>=p['level']*100:
                        p['xp']-=p['level']*100; p['level']+=1; p['max_hp']+=10; p['hp']=p['max_hp']
                    await send(pid,{'type':'npc','name':'Tessa','text':'Valedouro agradece! Recebeste 100 XP, 50 ouro e 2 pocoes.'})
                    if p['name']: save_character(p)
                    await status(pid)
                elif p['quest']=='completed' and p.get('forest_quest', 'locked') == 'locked':
                    p['forest_quest'] = 'active'
                    p['forest_quest_chests'] = []
                    if p['name']: save_character(p)
                    await status(pid)
                    await send(pid,{'type':'npc','name':'Tessa','text':'Explora a floresta! Abre 2 baus diferentes e regressa para receber uma recompensa.'})
                elif p['quest']=='completed' and p.get('forest_quest') == 'ready':
                    p['forest_quest'] = 'completed'
                    p['gold'] += 150
                    p['xp'] += 200
                    p['inventory']['Pocao pequena'] = p['inventory'].get('Pocao pequena',0) + 3
                    while p['xp'] >= p['level']*100:
                        p['xp'] -= p['level']*100
                        p['level'] += 1
                        p['max_hp'] += 10
                        p['hp'] = p['max_hp']
                    if p['name']: save_character(p)
                    await status(pid)
                    await send(pid,{'type':'npc','name':'Tessa','text':'Exploracao concluida! Recebeste 200 XP, 150 ouro e 3 pocoes.'})
                elif p['quest']=='completed' and p.get('forest_quest') == 'active':
                    await send(pid,{'type':'npc','name':'Tessa','text':f'Explora mais baus diferentes: {len(p.get("forest_quest_chests", []))}/2.'})
                elif p['quest']=='completed' and p.get('forest_quest') == 'completed' and p.get('guardian_quest','locked') == 'locked':
                    p['guardian_quest'] = 'active'
                    p['guardian_quest_kills'] = 0
                    if p['name']: save_character(p)
                    await status(pid)
                    await send(pid,{'type':'npc','name':'Tessa','text':'O Guardião da Ruína ameaça Valedouro. Derrota-o uma vez, recolhe o Selo das Ruinas e regressa. Nao vendas a reliquia!'})
                elif p['quest']=='completed' and p.get('guardian_quest') == 'active':
                    count = int(p.get('guardian_quest_kills',0))
                    seal = int(p['inventory'].get('Selo das Ruinas',0))
                    await send(pid,{'type':'npc','name':'Tessa','text':f'Derrota o Guardião da Ruína ({min(count,1)}/1) e traz um Selo das Ruinas ({min(seal,1)}/1).'})
                elif p['quest']=='completed' and p.get('guardian_quest') == 'ready':
                    if int(p['inventory'].get('Selo das Ruinas',0)) < 1:
                        p['guardian_quest'] = 'active'
                        if p['name']: save_character(p)
                        await status(pid)
                        await send(pid,{'type':'npc','name':'Tessa','text':'Perdeste o Selo. Derrota novamente o Guardião da Ruína e traz-me um Selo das Ruinas.'})
                    else:
                        p['inventory']['Selo das Ruinas'] -= 1
                        if p['inventory']['Selo das Ruinas'] == 0:
                            del p['inventory']['Selo das Ruinas']
                        p['guardian_quest'] = 'completed'
                        p['gold'] += 500
                        p['xp'] += 450
                        p['inventory']['Pocao pequena'] = p['inventory'].get('Pocao pequena',0) + 5
                        while p['xp'] >= p['level']*100:
                            p['xp'] -= p['level']*100; p['level'] += 1; p['max_hp'] += 10; p['hp'] = p['max_hp']
                        if p['name']: save_character(p)
                        await status(pid)
                        await send(pid,{'type':'npc','name':'Tessa','text':'A reliquia foi entregue! Recebeste 450 XP, 500 ouro e 5 pocoes. A vila esta mais segura.'})
                elif p.get('guardian_quest') == 'completed' and p.get('crypt_quest','locked') == 'locked':
                    p['crypt_quest'] = 'active'
                    p['crypt_raiders'] = 0
                    if p['name']: save_character(p)
                    await status(pid)
                    await send(pid, {'type':'npc','name':'Tessa','text':'Ecos da Cripta do Sino Partido: investiga as ruinas a sudeste, perto do Guardião da Ruína. Usa E junto ao portal antigo.'})
                elif p.get('crypt_quest') == 'active':
                    await send(pid, {'type':'npc','name':'Tessa','text':'Procura o portal antigo a sudeste das ruinas e usa E para investigar.'})
                elif p.get('crypt_quest') == 'investigated':
                    await send(pid, {'type':'npc','name':'Tessa','text':f'Os saqueadores escondem a entrada. Derrota-os: {int(p.get("crypt_raiders",0))}/3.'})
                elif p.get('crypt_quest') == 'ready':
                    p['crypt_quest'] = 'completed'
                    p['gold'] += 300
                    p['xp'] += 400
                    p['inventory']['Fragmento de metal antigo'] = p['inventory'].get('Fragmento de metal antigo', 0) + 2
                    while p['xp'] >= p['level']*100:
                        p['xp'] -= p['level']*100; p['level'] += 1; p['max_hp'] += 10; p['hp'] = p['max_hp']
                    if p['name']: save_character(p)
                    await status(pid)
                    await send(pid, {'type':'npc','name':'Tessa','text':'O Sino Partido guarda um segredo. Recebeste 400 XP, 300 ouro e 2 fragmentos antigos. A Cripta sera a nossa proxima expedicao.'})
                elif p.get('crypt_quest') == 'completed' and not p.get('dungeon_claimed', False):
                    await send(pid, {'type':'npc','name':'Tessa','text':'A primeira pista da Cripta foi descoberta. Vence Velkran na Cripta e regressa para uma nova missao.'})
                elif p.get('crypt_quest') == 'completed' and p.get('bell_echo_quest','locked') == 'locked':
                    p['bell_echo_quest'] = 'active'
                    save_character(p)
                    await status(pid)
                    await send(pid, {'type':'npc','name':'Tessa','text':'O Eco do Sino: traz-me 3 Fragmentos de metal antigo para estudar o som da reliquia. Regressa quando os tiveres na mochila.'})
                elif p.get('bell_echo_quest') == 'active':
                    have = int(p['inventory'].get('Fragmento de metal antigo', 0))
                    if have >= 3:
                        p['inventory']['Fragmento de metal antigo'] = have - 3
                        if p['inventory']['Fragmento de metal antigo'] == 0:
                            del p['inventory']['Fragmento de metal antigo']
                        p['bell_echo_quest'] = 'completed'
                        p['gold'] += 240
                        p['xp'] += 180
                        p['inventory']['Pocao pequena'] = p['inventory'].get('Pocao pequena', 0) + 2
                        while p['xp'] >= p['level'] * 100:
                            p['xp'] -= p['level'] * 100
                            p['level'] += 1
                            p['max_hp'] += 10
                            p['hp'] = p['max_hp']
                        save_character(p)
                        await status(pid)
                        await send(pid, {'type':'npc','name':'Tessa','text':'O Eco do Sino foi estudado! Recebeste 180 XP, 240 ouro e 2 pocoes. As runas revelam um novo misterio.'})
                    else:
                        await send(pid, {'type':'npc','name':'Tessa','text':f'O Eco do Sino: tens {have}/3 Fragmentos de metal antigo na mochila. Os guardados no armazem nao contam para a entrega.'})
                elif p.get('bell_echo_quest') == 'completed' and p.get('rune_ruins_quest','locked') == 'locked':
                    p['rune_ruins_quest'] = 'active'
                    if p['name']: save_character(p)
                    await status(pid)
                    await send(pid, {'type':'npc','name':'Tessa','text':'As Pedras que Cantam: regressa ao portal das ruinas a sudeste, junto a Cripta. Aproxima-te e pressiona E para ler a inscricao.'})
                elif p.get('rune_ruins_quest') == 'active':
                    await send(pid, {'type':'npc','name':'Tessa','text':'Vai ate ao portal das ruinas, junto a Cripta, e usa E para examinar a Pedra Runica.'})
                elif p.get('rune_ruins_quest') == 'ready':
                    p['rune_ruins_quest'] = 'completed'
                    p['gold'] += 300
                    p['xp'] += 250
                    while p['xp'] >= p['level'] * 100:
                        p['xp'] -= p['level'] * 100
                        p['level'] += 1
                        p['max_hp'] += 10
                        p['hp'] = p['max_hp']
                    if p['name']: save_character(p)
                    await status(pid)
                    await send(pid, {'type':'npc','name':'Tessa','text':'As Pedras que Cantam concluida! Recebeste 250 XP e 300 ouro. A inscricao sera a chave da proxima expedicao.'})
                elif p.get('rune_ruins_quest') == 'completed' and p.get('rune_watch_quest','locked') == 'locked':
                    p['rune_watch_quest'] = 'active'
                    p['rune_watch_kills'] = 0
                    save_character(p)
                    await status(pid)
                    await send(pid, {'type':'npc','name':'Tessa','text':'Vigilia das Runas: os saqueadores querem roubar a inscricao. Derrota 5 saqueadores nas estradas e regressa a mim.'})
                elif p.get('rune_watch_quest') == 'active':
                    await send(pid, {'type':'npc','name':'Tessa','text':f'Vigilia das Runas: {int(p.get("rune_watch_kills",0))}/5 saqueadores derrotados. Continua a proteger Valedouro.'})
                elif p.get('rune_watch_quest') == 'ready':
                    p['rune_watch_quest'] = 'completed'
                    p['gold'] += 350
                    p['xp'] += 300
                    while p['xp'] >= p['level'] * 100:
                        p['xp'] -= p['level'] * 100
                        p['level'] += 1
                        p['max_hp'] += 10
                        p['hp'] = p['max_hp']
                    save_character(p)
                    await status(pid)
                    await send(pid, {'type':'npc','name':'Tessa','text':'Vigilia das Runas concluida! Recebeste 300 XP e 350 ouro. A inscricao esta protegida.'})
                elif p.get('valedouro_marks_step', 0) >= 4 and p.get('sentinel_quest', 'locked') == 'locked':
                    p['sentinel_quest'] = 'active'
                    p['sentinel_kills'] = 0
                    save_character(p)
                    await status(pid)
                    await send(pid, {'type':'npc','name':'Tessa','text':f'As Sentinelas Runicas despertaram junto as ruinas. Derrota {SENTINEL_QUEST_KILLS} delas e regressa a mim.'})
                elif p.get('sentinel_quest') == 'active':
                    await send(pid, {'type':'npc','name':'Tessa','text':f'Sentinelas Runicas: {int(p.get("sentinel_kills",0))}/{SENTINEL_QUEST_KILLS} derrotadas.'})
                elif p.get('sentinel_quest') == 'ready':
                    p['sentinel_quest'] = 'completed'
                    grant_reward(p, *SENTINEL_REWARD)
                    save_character(p)
                    await status(pid)
                    await send(pid, {'type':'npc','name':'Tessa','text':f'Sentinelas Runicas concluida! Recebeste {SENTINEL_REWARD[0]} XP e {SENTINEL_REWARD[1]} ouro. Resta o Guardião do Sino Partido.'})
                elif p.get('sentinel_quest') == 'completed' and p.get('storm_quest', 'locked') == 'locked':
                    p['storm_quest'] = 'active'
                    save_character(p)
                    await status(pid)
                    await send(pid, {'type':'npc','name':'Tessa','text':'O Guardião do Sino Partido ronda o Planalto da Tempestade, a leste. Derrota-o e regressa a mim. Leva poções e, se puderes, um companheiro.'})
                elif p.get('storm_quest') == 'active':
                    await send(pid, {'type':'npc','name':'Tessa','text':'O Guardião do Sino Partido ainda ronda o Planalto da Tempestade. Derrota-o e regressa a mim.'})
                elif p.get('storm_quest') == 'ready':
                    p['storm_quest'] = 'completed'
                    grant_reward(p, *STORM_REWARD)
                    save_character(p)
                    await status(pid)
                    await send(pid, {'type':'npc','name':'Tessa','text':f'O Guardião do Sino Partido caiu! Recebeste {STORM_REWARD[0]} XP e {STORM_REWARD[1]} ouro. Valedouro agradece.'})
                elif p['quest']=='completed':
                    await send(pid,{'type':'npc','name':'Tessa','text':'Obrigada por protegeres a vila e explorares a floresta!'})
                else:
                    await send(pid,{'type':'npc','name':'Tessa','text':f'Continua a caca: {p["kills"]}/3 lobos.'})
            elif kind == 'craft':
                if not p['name']:
                    await send(pid, {'type':'notice','text':'Escolhe um nome com N antes de fabricar.'})
                    continue
                if distance(p, {'x':BLACKSMITH[0], 'y':BLACKSMITH[1]}) > 100:
                    await send(pid, {'type':'notice','text':'Para fabricar, aproxima-te do ferreiro na estrada a leste de Tessa.'})
                    continue
                recipe = CRAFT_RECIPES.get(str(msg.get('recipe', '')))
                if not recipe:
                    await send(pid, {'type':'notice','text':'Receita desconhecida.'})
                    continue
                materials, output, chance = recipe
                tool_profession = SUBCLASS_TOOLS
                if output in tool_profession and profession_level(int(p.get('professions', {}).get(tool_profession[output], 0))) < (6 if output in ('Machado de aco','Picareta de aco','Kit botanico') else 3):
                    await send(pid, {'type':'notice','text':'Nivel de profissao insuficiente para ' + output + ' (' + tool_profession[output] + ')' + ' para fabricar esta ferramenta.'})
                    continue
                if output in SUBCLASS_TOOLS and (p['inventory'].get(output,0)>0 or p.get('subclass_tool')==output):
                    await send(pid, {'type':'notice','text':'Ja possuis esta ferramenta. So podes ter uma de cada tipo; vende a antiga antes de fabricar outra.'})
                    continue
                if any(p['inventory'].get(k, 0) < v for k, v in materials.items()):
                    await send(pid, {'type':'notice','text':'Faltam materiais para ' + output + ': ' + ', '.join(f'{k} {p["inventory"].get(k,0)}/{v}' for k,v in materials.items())})
                    continue
                for k, v in materials.items():
                    p['inventory'][k] -= v
                    if p['inventory'][k] <= 0:
                        del p['inventory'][k]
                success = random.random() < chance
                if success:
                    p['inventory'][output] = p['inventory'].get(output, 0) + 1
                    if output in ITEMS: p['gear_bag'].append(new_gear(output))
                save_character(p)
                await status(pid)
                await send(pid, {'type':'notice','text':('SUCESSO! Criaste ' + output if success else 'FALHOU! Nao conseguiste criar ' + output) + f' ({int(chance*100)}% de sucesso). Materiais consumidos.'})
                await send(pid, {'type':'craft_result','success':success,'item':output,'chance':int(chance*100),'x':p['x'],'y':p['y']})
            elif kind == 'gather':
                if not p['name']:
                    await send(pid, {'type':'notice','text':'Escolhe primeiro um nome com N.'})
                    continue
                node_id = str(msg.get('node_id', ''))
                node = RESOURCE_WORLD.get(node_id)
                if node is None:
                    await send(pid, {'type':'notice','text':'Recurso desconhecido.'})
                    continue
                x,y = node['x'],node['y']
                resource_type = node['kind']
                chance = 1.0 if resource_type=='wood' else (0.70 if resource_type=='ore' else 0.20)
                tool_names = {'wood':('Machado de lenhador','Machado de aco'),'ore':('Picareta de mineiro','Picareta de aco'),'herb':('Kit de herbalista','Kit botanico')}
                active_tool = p.get('subclass_tool')
                has_tool = active_tool in tool_names[resource_type]
                advanced_tool = active_tool == tool_names[resource_type][1]
                profession_name = PROFESSIONS[resource_type]
                skill_level = profession_level(int(p.get('professions', {}).get(profession_name, 0)))
                if advanced_tool and skill_level >= 6 and resource_type != 'wood':
                    chance = min(1.0, chance + 0.20)
                elif has_tool and skill_level >= 3 and resource_type != 'wood':
                    chance = min(1.0, chance + 0.10)
                if math.hypot(p['x']-x,p['y']-y)>85.0:
                    await send(pid, {'type':'notice','text':'Aproxima-te do recurso assinalado para recolher.'})
                    continue
                if node['ready_at'] != 0.:
                    await send(pid, {'type':'notice','text':'Recurso temporariamente indisponivel.'})
                    continue
                node['ready_at']=time.time()+GATHER_COOLDOWN
                save_world()
                # Authoritative animation event: client only renders it; the server awards loot.
                await send(pid, {'type':'gather_result', 'kind':resource_type, 'x':x, 'y':y})
                inv=p['inventory']
                if resource_type=='wood':
                    item,amount='Fragmento de madeira',5 if advanced_tool and skill_level >= 6 else (4 if has_tool and skill_level >= 3 else 3)
                elif resource_type=='ore':
                    item,amount=('Minerio de ferro',1) if random.random()<chance else ('Fragmento de rocha',3)
                else:
                    item,amount=('Erva rara',1) if random.random()<chance else ('',0)
                # Extra independent drop: 30% per successful rock gathering.
                # It does not replace iron ore or common rock fragments.
                if resource_type == 'ore' and random.random() < 0.30:
                    rare_name = 'Fragmento de metal antigo'
                    inv[rare_name] = inv.get(rare_name, 0) + 1
                    await send(pid, {'type':'notice','text':'Mineracao: +1 Fragmento de metal antigo! (30% de chance).'})
                    await send(pid, {'type':'item_float','x':p['x'],'y':p['y']-18,'text':'+1 Fragmento de metal antigo'})
                if item:
                    inv[item]=inv.get(item,0)+amount
                    await send(pid, {'type':'notice','text':f'Recolheste {amount}x {item}! Probabilidade do material raro: {int(chance*100)}%.'})
                    await send(pid, {'type':'item_float','x':p['x'],'y':p['y'],'text':f'+{amount} {item}'})
                else:
                    await send(pid, {'type':'notice','text':f'Erva rara nao encontrada ({int(chance*100)}% de sucesso). Tenta novamente noutro recurso.'})
                # Professions progress for a valid gathering attempt, including rare misses.
                skill = PROFESSIONS[resource_type]
                experience = PROFESSION_XP[resource_type]
                skills = p.setdefault('professions', {})
                previous_level = profession_level(int(skills.get(skill, 0)))
                skills[skill] = int(skills.get(skill, 0)) + experience
                new_level = profession_level(skills[skill])
                await send(pid, {'type':'notice', 'text':f'{skill.capitalize()}: +{experience} XP de profissao' + (f' | NOVO NIVEL {new_level}!' if new_level > previous_level else '')})
                if new_level > previous_level:
                    await send(pid, {'type':'item_float','x':p['x'],'y':p['y']-25,'text':f'{skill.upper()} NIVEL {new_level}!'})
                save_character(p)
                await status(pid)
            elif kind == 'extra_skill':
                await cast_extra_skill(pid, p, int(msg.get('slot', 0) or 0))
            elif kind in ('attack', 'skill', 'class_skill'):
                now=time.monotonic()
                special = kind in ('skill', 'class_skill')
                class_special = kind == 'class_skill'
                class_name_selected = p.get('combat_class', 'Guerreiro')
                class_specs = {'Guerreiro': ('Corte Heroico', 1.85, 80, CLASS_SKILL_CD), 'Mago': ('Explosao Arcana', 2.30, 115, CLASS_SKILL_CD), 'Arqueiro': ('Flecha Precisa', 2.00, 145, CLASS_SKILL_CD)}
                class_label, class_mult, class_range, class_cd = class_specs.get(class_name_selected, class_specs['Guerreiro'])
                if p['hp'] <= 0: continue
                if special:
                    # Cooldown is authoritative, per connected character, and cannot be bypassed by the client.
                    remaining = (class_cd - (now - p.get('last_class_skill', -1e9))) if class_special else (ARCANE_SKILL_CD - (now - p.get('last_skill', -1e9)))
                    if remaining > 0:
                        await send(pid, {'type':'notice','text':f'{class_label if class_special else "Golpe Arcano"} disponivel em {remaining:.1f}s.'})
                        continue
                    if not p.get('equipment', {}).get('weapon') and not p.get('gear_equipped', {}).get('weapon'):
                        await send(pid, {'type':'notice','text':'Equipa uma arma para usar habilidades especiais.'})
                        continue
                elif now-p['last_attack']<.55:
                    continue
                basic_range = {'Guerreiro': 65, 'Mago': 125, 'Arqueiro': 150}.get(class_name_selected, 65)
                effective_range = class_range if class_special else (95 if special else basic_range)
                candidates=[m for m in monsters.values() if m['alive'] and distance(p,m)<=effective_range]
                if not candidates:
                    await send(pid,{'type':'notice','text':'Nenhum inimigo ao alcance (%d px).' % effective_range})
                    continue
                requested_target = str(msg.get('target_id', '')) if kind == 'attack' else ''
                if requested_target:
                    matching = [enemy for enemy in candidates if str(enemy.get('id', '')) == requested_target]
                    if not matching:
                        continue
                    m = matching[0]
                else:
                    m=min(candidates,key=lambda enemy:distance(p,enemy))
                mana_cost = (CLASS_SKILL_MANA if class_special else ARCANE_SKILL_MANA) if special else 0
                if p.get('mana', 100) < mana_cost:
                    await send(pid, {'type':'notice','text':f'Mana insuficiente: precisas de {mana_cost} MP. Usa J.'})
                    continue
                if special:
                    p['mana'] = p.get('mana', 100) - mana_cost
                    await status(pid)
                    if class_special:
                        p['last_class_skill'] = now
                    else:
                        p['last_skill'] = now
                    p['last_attack'] = now
                else:
                    p['last_attack'] = now
                damage=max(1, 17+p['level']*3+bonuses(p)[0])
                if p.get('rage_until', 0) > now:
                    damage = max(1, round(damage * RAGE_DAMAGE_MULT))
                traits = class_combat_traits(p)
                critical_hit = (not special and traits['archer_critical'] > 0
                                and random.random() < traits['archer_critical'])
                if critical_hit:
                    damage = max(1, round(damage * 1.5))
                    await send(pid, {'type':'notice','text':'CRITICO! O Arqueiro causou +50% de dano.'})
                if not special and traits['mage_mana_on_hit'] and p.get('mana', 0) < p.get('max_mana', 100):
                    p['mana'] = min(p.get('max_mana', 100), p.get('mana', 0) + traits['mage_mana_on_hit'])
                    await status(pid)
                if special:
                    multiplier = class_mult if class_special else COMBAT_CLASSES.get(p.get('combat_class','Guerreiro'), COMBAT_CLASSES['Guerreiro'])['skill_mult']
                    # Maestria: +5% de dano por nivel (maximo 5).
                    # Cada 8 acertos validos aumenta um nivel, por habilidade e classe.
                    mastery_key = class_name_selected if class_special else 'Arcano'
                    mastery = p.setdefault('skill_mastery', {})
                    hits = max(0, int(mastery.get(mastery_key, 0)))
                    mastery_level = min(5, hits // 8)
                    damage = max(1, round(damage * multiplier * (1.0 + 0.05 * mastery_level)))
                    if hits < 40:
                        mastery[mastery_key] = hits + 1
                        if (hits + 1) % 8 == 0:
                            await send(pid, {'type':'notice','text':f'Maestria {mastery_key}: nivel {(hits + 1) // 8}! +{((hits + 1) // 8) * 5}% dano.'})
                    save_character(p)
                    await status(pid)
                    await broadcast({'type':'skill_cast','x':m['x'],'y':m['y'],'source_x':p['x'],'source_y':p['y'],'attacker_id':pid,'damage':damage, 'class_skill':class_special, 'class_name':class_name_selected, 'label':class_label if class_special else 'GOLPE ARCANO', 'cooldown':class_cd if class_special else ARCANE_SKILL_CD, 'slot':2 if class_special else 1})
                targets = [m]
                if class_special and class_name_selected in ('Guerreiro', 'Mago'):
                    # Server-side area targeting; all enemies must be alive and within the cast range.
                    radius = 78 if class_name_selected == 'Guerreiro' else 110
                    max_targets = 3 if class_name_selected == 'Guerreiro' else 6
                    nearby = [enemy for enemy in candidates if enemy['id'] != m['id']
                              and math.hypot(enemy['x']-m['x'], enemy['y']-m['y']) <= radius]
                    nearby.sort(key=lambda enemy: math.hypot(enemy['x']-m['x'], enemy['y']-m['y']))
                    targets.extend(nearby[:max_targets-1])
                class_nodes = p.get('skill_tree', {}).get(class_name_selected, [])
                technique_active = class_special and 'technique' in class_nodes
                if technique_active and class_name_selected == 'Mago':
                    mana_before = p.get('mana', 0)
                    p['mana'] = min(p.get('max_mana', 100), mana_before + 8)
                    mana_gain = p['mana'] - mana_before
                    if mana_gain > 0:
                        await send(pid, {'type':'healing_effect', 'target_id':pid, 'x':p['x'], 'y':p['y'], 'amount':mana_gain, 'kind':'mana'})
                for target_index, target in enumerate(targets):
                    m = target
                    target_damage = damage if target_index == 0 else max(1, round(damage * (0.75 if class_name_selected == 'Guerreiro' else 0.65)))
                    if class_special:
                        affinity = class_affinity(m['kind'], class_name_selected)
                        target_damage = max(1, round(target_damage * affinity))
                        if affinity != 1.0:
                            tag = 'VULNERAVEL' if affinity > 1.0 else 'RESISTIU'
                            await broadcast({'type':'item_float', 'x':m['x'], 'y':m['y']-40, 'text':f'{tag} {int(abs(1.0-affinity)*100)}%'})
                    if technique_active and class_name_selected == 'Arqueiro' and m['kind'] == 'guardiao':
                        target_damage = max(1, round(target_damage * 1.2))
                    if technique_active and class_name_selected == 'Guerreiro':
                        healed = min(p['max_hp'] - p['hp'], max(1, round(target_damage * 0.10)))
                        if healed > 0:
                            p['hp'] += healed
                            await send(pid, {'type':'healing_effect', 'target_id':pid, 'x':p['x'], 'y':p['y'], 'amount':healed})
                    if class_special and m['hp'] > target_damage:
                        # Guardiao resiste a atordoamento; nao fica preso em stun permanente.
                        if class_name_selected == 'Guerreiro' and m['kind'] != 'guardiao':
                            m.setdefault('effects', {})['stun'] = {'until':now + 1.3}
                        elif class_name_selected == 'Mago':
                            m.setdefault('effects', {})['burn'] = {'until':now + (2.1 if m['kind'] == 'guardiao' else 3.1), 'next_tick':now + 1.0, 'damage':max(1, round(target_damage * (0.02 if m['kind'] == 'guardiao' else 0.04))), 'owner_pid':pid}
                        elif class_name_selected == 'Arqueiro':
                            m.setdefault('effects', {})['slow'] = {'until':now + (2.0 if m['kind'] == 'guardiao' else 4.0)}
                    m['hp']=max(0,m['hp']-target_damage)
                    await send(pid,{'type':'notice','text':f'{monster_name(m["kind"])}: -{target_damage} HP'})
                    await broadcast({'type':'combat_hit','target_id':m['id'],'x':m['x'],'y':m['y'],'damage':target_damage,'attacker_id':pid,'critical':bool(critical_hit and target_index == 0),'skill':special})
                    if m['hp']==0:
                        m['alive']=False; m['respawn_at']=now+(300 if m['kind']=='guardiao_tempestade' else (180 if m['kind']=='guardiao' else 9))
                        await award_monster_kill(pid, p, m)
                if p['name']: save_character(p)
                if technique_active: await status(pid)
                await broadcast({'type':'monsters','monsters':public_monsters()})
    except WebSocketDisconnect:
        pass
    except (RuntimeError, ValueError):
        logging.exception("[Trono WS] Ligacao encerrada com erro")
    except Exception:
        logging.exception("[Trono WS] Falha inesperada")
        raise
    finally:
        if joined:
            if p['name']: save_character(p)
            mate = party.disband(players,p)
            connections.pop(pid,None); players.pop(pid,None)
            if mate:
                await status(mate['id'])
            await broadcast({'type':'leave','id':pid})

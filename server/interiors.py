"""Interiores das casas de Valedouro: fonte única de portas, divisões, móveis e moradores.

Sem dependências: o servidor usa-o para as colisões, o gerador de arte (tools/procedural/interiores.py)
importa-o para desenhar nos mesmos sítios, e o cliente recebe a divisão na mensagem de entrada.
Cada casa tem a sua divisão fora do mapa, em x = ROOM_BASE + i*ROOM_STEP, para que as distâncias a
monstros, NPCs, baús e recursos sejam sempre enormes lá dentro.
Coordenadas dos móveis: locais à divisão; (x, y) é o meio da base (os pés).
"""

ROOM_BASE, ROOM_STEP = 4000., 1200.
ROOM_W, ROOM_H = 480, 432
FLOOR = (24, 122, 456, 402)          # zona dos pés: x0, y0, x1, y1
EXIT = (240, 396)                    # portal de saída
SPAWN = (240, 354)                   # onde se aparece ao entrar
EXIT_HALF_W, EXIT_TOP = 30, 386      # pisar aqui sai da casa
DOOR_RANGE = 46.                     # distância à porta, lá fora, para entrar
TALK_RANGE = 90.
NPC_RADIUS = 12.

# Posição da porta na arte de cada fachada (fração da largura), pela mesma ordem do main.gd:
# cottage, workshop, guild, townhall.
DOOR_FRACTION = (0.30, 0.24, 0.31, 0.67)

# nome: (largura, altura, meia-largura sólida, profundidade sólida)
SPRITES = {
    'hearth': (96, 104, 46, 20), 'bed': (80, 112, 38, 84), 'table': (88, 62, 42, 28), 'stool': (30, 32, 13, 14),
    'wardrobe': (64, 104, 30, 22), 'plant': (34, 52, 14, 14), 'chest': (48, 40, 22, 20),
    'furnace': (104, 128, 50, 36), 'anvil': (60, 46, 26, 20), 'workbench': (112, 76, 54, 38), 'crates': (56, 70, 26, 30),
    'barrel': (36, 48, 16, 18), 'trough': (72, 36, 34, 18), 'rack': (80, 96, 38, 12),
    'counter': (168, 60, 82, 26), 'shelf': (72, 112, 34, 26), 'longtable': (120, 64, 58, 34),
    'desk': (144, 70, 70, 30), 'column': (36, 128, 15, 18), 'bookcase': (72, 112, 34, 26), 'bench': (88, 40, 42, 16),
}

LAYOUTS = {
    'home': {'npc': (262, 214), 'furniture': [
        ('hearth', 104, 142), ('wardrobe', 320, 144), ('bed', 412, 232), ('table', 138, 274), ('stool', 72, 276),
        ('stool', 204, 276), ('chest', 426, 336), ('plant', 46, 392)]},
    'workshop': {'npc': (236, 214), 'furniture': [
        ('furnace', 92, 156), ('rack', 250, 134), ('workbench', 386, 168), ('anvil', 146, 238), ('crates', 424, 292),
        ('barrel', 48, 318), ('trough', 88, 384), ('barrel', 434, 392)]},
    'guild': {'npc': (240, 154), 'furniture': [
        ('shelf', 68, 150), ('counter', 240, 196), ('shelf', 412, 150), ('longtable', 112, 304), ('longtable', 368, 304),
        ('barrel', 46, 392), ('barrel', 434, 392)]},
    'townhall': {'npc': (240, 172), 'furniture': [
        ('bookcase', 70, 150), ('column', 140, 188), ('desk', 240, 220), ('column', 340, 188), ('bookcase', 410, 150),
        ('bench', 76, 304), ('bench', 404, 304), ('plant', 46, 392), ('plant', 434, 392)]},
}

# Pela ordem de OBSTACLES no servidor. (tipo de divisão, nome, morador, figura, tom, fala)
HOUSES = (
    ('home', 'Casa da Rosa', 'Dona Rosa', 'Mira', (1.0, 0.86, 0.86),
     'Entra, entra. Os baús da floresta voltam a encher-se uns minutos depois: vale a pena passar lá outra vez.'),
    ('guild', 'Salão dos Caçadores', 'Caçador Nuno', 'Halen', (0.86, 1.0, 0.86),
     'Antes de investir, o Guardião da Ruína mostra uma linha vermelha. Sai dela para o lado.'),
    ('guild', 'Salão da Guarda', 'Sargento Brás', 'Ferreiro', (0.84, 0.88, 1.0),
     'Quando o chão ficar vermelho à volta de um Guardião, corre para fora do círculo.'),
    ('townhall', 'Casa do Concelho', 'Escrivã Leonor', 'Elira', (1.0, 0.92, 0.78),
     'O Bento paga pela primeira coisa que guardares no armazém. Poucos se lembram de ir lá.'),
    ('workshop', 'Oficina do Carpinteiro', 'Mestre Vasco', 'Bento', (0.92, 0.82, 0.70),
     'Os recursos recolhidos com G reaparecem noutro sítio. Anda à procura, não fiques à espera.'),
    ('townhall', 'Arquivo das Runas', 'Arquivista Ilda', 'Elira', (0.82, 0.86, 1.0),
     'As Sentinelas Rúnicas largam lascas de runa, e de vez em quando um núcleo. A forja precisa de ambos.'),
    ('home', 'Casa do Lenhador', 'Tio Gaspar', 'Halen', (0.95, 0.85, 0.74),
     'Um machado de lenhador só rende mais depois de ganhares prática a cortar. Não desistas.'),
    ('guild', 'Casa dos Mercadores', 'Mercadora Sancha', 'Mira', (0.86, 0.96, 1.0),
     'Os materiais que não usas vendem-se ao Ferreiro. Na mochila, clica neles com o botão direito.'),
    ('workshop', 'Oficina da Tecelã', 'Tecelã Alda', 'Tessa', (0.90, 0.86, 1.0),
     'Os saqueadores largam retalhos de tecido. Às vezes largam uma adaga enferrujada, que a forja aproveita.'),
    ('home', 'Casa da Herbalista', 'Benilde', 'Tessa', (0.82, 1.0, 0.84),
     'A erva rara é teimosa: nem todos os arbustos a dão. Um kit de herbalista ajuda.'),
    ('guild', 'Salão do Sino', 'Frei Anselmo', 'Bento', (0.82, 0.82, 0.90),
     'As peças do Sino saem da Cripta. Duas protegem-te mais; as três também te fazem bater com mais força.'),
    ('workshop', 'Oficina do Mineiro', 'Mineiro Rui', 'Ferreiro', (0.90, 0.90, 0.82),
     'Três pedaços de minério fazem uma barra. Na rocha também aparece metal antigo.'),
)


def variant(rect):
    return abs(int(rect[0] * 3 + rect[1])) % 4


def door(rect):
    """Ponto à frente da porta, já fora da colisão da casa."""
    x, y, w, h = rect
    art_w = max(118., w + 26.)
    return (round(x + w * 0.5 - art_w * 0.5 + DOOR_FRACTION[variant(rect)] * art_w, 1), round(y + h + 16., 1))


def origin(index):
    return (ROOM_BASE + index * ROOM_STEP, 0.)


def is_room(x):
    return x >= ROOM_BASE - ROOM_STEP * 0.5


def house_at(x):
    return int((x - ROOM_BASE + ROOM_STEP * 0.5) // ROOM_STEP)


def colliders(index):
    """Retângulos sólidos (x0, y0, x1, y1) locais dos móveis da casa."""
    out = []
    for name, x, y in LAYOUTS[HOUSES[index][0]]['furniture']:
        _, _, half, depth = SPRITES[name]
        out.append((x - half, y - depth, x + half, y))
    return out


def blocked(index, x, y, radius):
    """Colisão fixa dentro da divisão; (x, y) em coordenadas do mundo."""
    if not 0 <= index < len(HOUSES):
        return True
    ox, oy = origin(index)
    lx, ly = x - ox, y - oy
    x0, y0, x1, y1 = FLOOR
    if not (x0 + radius <= lx <= x1 - radius and y0 <= ly <= y1):
        return True
    for left, top, right, bottom in colliders(index):
        cx, cy = max(left, min(lx, right)), max(top, min(ly, bottom))
        if (lx - cx) ** 2 + (ly - cy) ** 2 < radius ** 2:
            return True
    nx, ny = LAYOUTS[HOUSES[index][0]]['npc']
    return (lx - nx) ** 2 + (ly - ny) ** 2 < (radius + NPC_RADIUS) ** 2


def in_exit(index, x, y):
    ox, oy = origin(index)
    return abs(x - ox - EXIT[0]) <= EXIT_HALF_W and y - oy >= EXIT_TOP


def npc_position(index):
    ox, oy = origin(index)
    nx, ny = LAYOUTS[HOUSES[index][0]]['npc']
    return (ox + nx, oy + ny)


def spawn(index):
    ox, oy = origin(index)
    return (ox + SPAWN[0], oy + SPAWN[1])


def payload(index):
    """Tudo o que o cliente precisa para desenhar e navegar a divisão."""
    kind, name, resident, face, tint, _ = HOUSES[index]
    layout = LAYOUTS[kind]
    return {
        'house': index, 'kind': kind, 'name': name, 'origin': list(origin(index)), 'size': [ROOM_W, ROOM_H],
        'floor': list(FLOOR), 'exit': list(EXIT), 'colliders': [list(c) for c in colliders(index)],
        'furniture': [{'sprite': s, 'x': x, 'y': y, 'w': SPRITES[s][0], 'h': SPRITES[s][1]}
                      for s, x, y in layout['furniture']],
        'npc': {'name': resident, 'face': face, 'tint': list(tint), 'x': layout['npc'][0], 'y': layout['npc'][1]},
    }

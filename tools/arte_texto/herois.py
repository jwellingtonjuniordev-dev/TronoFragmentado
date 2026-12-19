"""Heróis em pixel art definida por texto.

Cada parte do corpo é uma grelha de letras; cada letra é uma cor da PALETA.
As partes são montadas em 4 direções (frente, costas, esquerda, direita) × 4
quadros (parado + 3 de marcha) numa grelha lógica de 48×56 e ampliadas 2× para
as células de 96×112 do atlas existente (384×448), com o mesmo layout:
cabeça no topo (y≈6), cinto em y≈58, pés em y≈104, centro x=48.

Também devolve os pontos da mão direita, mão esquerda e costas por quadro, para
o cliente prender armas e escudos exatamente onde a mão está.
"""
from __future__ import annotations

ESCALA = 2
LW, LH = 48, 56          # quadro lógico
CX = 24                  # centro lógico

PALETA_BASE = {
    'o': '2a1c18',  # contorno
    'h': '8b5632', 'H': '5e3820', 'L': 'bf834b',  # cabelo
    's': 'f2c29e', 'S': 'd3906f',                 # pele
    'e': '2b2236', 'i': '3f6fae', 'm': 'a65545',  # olhos, íris, boca
    'w': 'f0e5cf', 'W': 'c7b493',                 # camisa
    'v': '7c4a2b', 'V': '55301b',                 # colete
    'b': '3b2517', 'k': 'e2b44c',                 # cinto, fivela
    'p': '62402c', 'P': '42291c',                 # calças
    't': '6e4731', 'T': '3e271a',                 # botas
    'g': '8e5b37',                                # braçadeira
    # cores livres para trajes completos
    'a': '9aa3ad', 'A': '626b76', 'x': 'd9e0e6',  # aço
    'c': '3b5c9e', 'C': '263c6c',                 # capa
    'd': 'd8a64a', 'D': '9c7130',                 # dourado
    'f': '4f6e45', 'F': '33492d',                 # couro verde do patrulheiro
    'r': '7a5634', 'R': '4d3420',                 # madeira do arco
    'n': 'efe7d6',                                # corda
}

# ---------------------------------------------------------------- FRENTE
CABECA_FRENTE = [
    ".....oooooo.....",
    "...ooLLhhhhoo...",
    "..oLLhhhhhhhho..",
    ".oLhhhhhhLhhhho.",
    ".ohhhhhhLhhhhho.",
    "ohhhhhhLhhhhhhHo",
    "ohhhhhLhhhhhhhHo",
    "ohHhhhhhhhhhhHHo",
    "oHhsshhhhhsshhHo",
    "oHssssshssssssHo",
    "oHsseessssseesHo",
    "oHssiEssssEissHo",
    ".oSssssssssssSo.",
    "..oSssssmmsssSo.",
    "...oSssssssSSo..",
    "....ooSSSSSoo...",
    "......oSSo......",
]

TRONCO_FRENTE = [
    "...oowwwwoo...",
    "..owwwwwwwwo..",
    ".owvwwwwwwvwo.",
    "owvvwwwwwwvvwo",
    "ovvvwwWwwwvvvo",
    "ovvvVwwwwVvvvo",
    "ovvvvwwwwvvvvo",
    "ovVvvwwWwvvVvo",
    "ovVvvwwwwvvVvo",
    "obbbbbbkbbbbbo",
    "obbbbbkkkbbbbo",
    "oppppppppppppo",
    "opppppPPpppppo",
    "opppppoopppppo",
]

BRACO_FRENTE = [
    ".oo.",
    "owwo",
    "owwo",
    "owWo",
    "owWo",
    "owwo",
    "owWo",
    "oggo",
    "oggo",
    "oSso",
    "oSso",
    ".oo.",
]

PERNA_FRENTE = [
    "opppPo",
    "opppPo",
    "opppPo",
    "oppPPo",
    "opppPo",
    "opppPo",
    "opppPo",
    "oppPPo",
    "opppPo",
    "opppPo",
    "otttTo",
    "otttTo",
    "otttTo",
    "ottttTo",
    "ottttTo",
    "oTTTTTo",
    ".ooooo.",
]

# ---------------------------------------------------------------- COSTAS
CABECA_COSTAS = [
    ".....oooooo.....",
    "...ooLLhhhhoo...",
    "..oLLhhhhhhhho..",
    ".oLhhhhhhLhhhho.",
    ".ohhhhhhLhhhhho.",
    "ohhhhhhLhhhhhhHo",
    "ohhhhhLhhhhhhhHo",
    "ohHhhhhhhhLhhHHo",
    "oHhhhhhhhLhhhhHo",
    "oHHhhhhhLhhhhHHo",
    "oHHhhhhhhhhhhHHo",
    ".oHHhhhhhhhhHHo.",
    ".oHHHhhhhhhHHHo.",
    "..oHHHHHHHHHHo..",
    "...oHHHHHHHHo...",
    "....ooSSSSoo....",
    "......oSSo......",
]

TRONCO_COSTAS = [
    "...oowwwwoo...",
    "..owwwwwwwwo..",
    ".owvvvvvvvvwo.",
    "owvvvvvvvvvvwo",
    "ovvvvvvvvvvvvo",
    "ovvvvvVVvvvvvo",
    "ovvvvvVVvvvvvo",
    "ovVvvvvvvvvVvo",
    "ovVvvvvvvvvVvo",
    "obbbbbbbbbbbbo",
    "obbbbbbbbbbbbo",
    "oppppppppppppo",
    "opppppPPpppppo",
    "opppppoopppppo",
]

# ---------------------------------------------------------------- PERFIL (virado à esquerda)
CABECA_PERFIL = [
    "....oooooo......",
    "..ooLLhhhhoo....",
    ".oLLhhhhhhhhoo..",
    "ohhhhhhLhhhhhho.",
    "ohhhhhLhhhhhhhho",
    "ohhhhLhhhhhhhhHo",
    "ohhhhhhhhhhhHHHo",
    "oshhhhhhhhhHHHHo",
    "osshhhshhhhhHHHo",
    "ossssssshhhhHHo.",
    "oeesssssShhhHHo.",
    "oiEssssssShHHo..",
    ".osssssssSSHo...",
    ".omsssssSSSo....",
    "..oSsssSSoo.....",
    "...ooSSSo.......",
    ".....oSSo.......",
]

TRONCO_PERFIL = [
    "..oowwoo..",
    ".owwwwwwo.",
    ".owvvvvwwo",
    "owvvvvvvwo",
    "ovvvvvvvvo",
    "ovvvvVvvvo",
    "ovvvvVvvvo",
    "ovvvvvvvvo",
    "ovvvvvvvvo",
    "obkbbbbbbo",
    "obbbbbbbbo",
    "oppppppppo",
    "oppppppPpo",
    ".opppppPo.",
]

BRACO_PERFIL = [
    ".oo.",
    "owwo",
    "owwo",
    "owWo",
    "owWo",
    "owwo",
    "owWo",
    "oggo",
    "oggo",
    "osSo",
    "oSSo",
    ".oo.",
]

PERNA_PERFIL = [
    "opppPo..",
    "opppPo..",
    "opppPo..",
    "oppPPo..",
    "opppPo..",
    "opppPo..",
    "opppPo..",
    "oppPPo..",
    "opppPo..",
    "opppPo..",
    "otttTo..",
    "otttTo..",
    "otttTo..",
    "otttttTo",
    "otttttTo",
    "oTTTTTTo",
    ".oooooo.",
]

for _nome, _parte in list(globals().items()):
    if _nome.isupper() and not _nome.startswith('PERNA') and isinstance(_parte, list) and _parte and isinstance(_parte[0], str):
        assert len({len(r) for r in _parte}) == 1, (_nome, [len(r) for r in _parte])

PALETA_BASE['E'] = 'ffffff'


def encurtar(perna, n):
    """Perna dobrada: tira n linhas do meio da calça para o pé subir."""
    return perna[:4] + perna[4 + n:] if n else perna


def _norm(part):
    w = max(len(r) for r in part)
    return [r.ljust(w, '.') for r in part]


def _blit(canvas, part, x, y, mirror=False, shear=0.0):
    """shear: deslocamento horizontal acumulado até à última linha (pernas em passada)."""
    part = _norm(part)
    h = max(1, len(part) - 1)
    for j, row in enumerate(part):
        if mirror:
            row = row[::-1]
        dx = round(shear * j / h)
        for i, ch in enumerate(row):
            if ch == '.':
                continue
            yy, xx = y + j, x + i + dx
            if 0 <= yy < LH and 0 <= xx < LW:
                canvas[yy][xx] = ch


def _blank():
    return [['.'] * LW for _ in range(LH)]


def _width(part):
    return len(_norm(part)[0])


Y_PERNA = 33  # topo das pernas; pés terminam em y=51 (104 px)

# Ciclo de marcha: 0 parado, 1 passo A, 2 passagem, 3 passo B.
BOB = [0, 1, 0, 1]


def quadro_frente(frame, partes):
    c = _blank()
    bob = BOB[frame]
    lift_l = 1 if frame == 1 else 0
    lift_r = 1 if frame == 3 else 0
    # pernas (y 34..44 + botas); a perna que avança encolhe 1 px de altura
    perna = partes['perna_f']
    _blit(c, encurtar(perna, 2 * lift_l), 18, Y_PERNA)
    _blit(c, encurtar(perna, 2 * lift_r), 24, Y_PERNA, mirror=True)
    for extra in partes.get('atras_f', []):
        extra(c, frame, bob)
    tronco = partes['tronco_f']
    tx = CX - _width(tronco) // 2
    _blit(c, tronco, tx, 19 + bob)
    # braços balançam em oposição às pernas
    sw_l = [0, 1, 0, -1][frame]
    braco = partes['braco_f']
    _blit(c, braco, tx - 2, 20 + bob + max(0, sw_l))
    _blit(c, braco, tx + _width(tronco) - 2, 20 + bob + max(0, -sw_l), mirror=True)
    cabeca = partes['cabeca_f']
    _blit(c, cabeca, CX - _width(cabeca) // 2, 3 + bob)
    for extra in partes.get('frente_f', []):
        extra(c, frame, bob)
    mao_dir = (tx - 2 + 2, 20 + bob + max(0, sw_l) + 10)      # mão direita do herói (lado esquerdo do ecrã)
    mao_esq = (tx + _width(tronco), 20 + bob + max(0, -sw_l) + 10)
    return c, mao_dir, mao_esq


def quadro_costas(frame, partes):
    c = _blank()
    bob = BOB[frame]
    lift_l = 1 if frame == 3 else 0
    lift_r = 1 if frame == 1 else 0
    perna = partes['perna_f']
    _blit(c, encurtar(perna, 2 * lift_l), 18, Y_PERNA)
    _blit(c, encurtar(perna, 2 * lift_r), 24, Y_PERNA, mirror=True)
    tronco = partes['tronco_c']
    tx = CX - _width(tronco) // 2
    sw_l = [0, -1, 0, 1][frame]
    braco = partes['braco_f']
    _blit(c, braco, tx - 2, 20 + bob + max(0, sw_l))
    _blit(c, braco, tx + _width(tronco) - 2, 20 + bob + max(0, -sw_l), mirror=True)
    _blit(c, tronco, tx, 19 + bob)
    cabeca = partes['cabeca_c']
    _blit(c, cabeca, CX - _width(cabeca) // 2, 3 + bob)
    for extra in partes.get('frente_c', []):
        extra(c, frame, bob)
    # de costas, a mão direita fica do lado direito do ecrã
    mao_dir = (tx + _width(tronco), 20 + bob + max(0, -sw_l) + 10)
    mao_esq = (tx - 2 + 2, 20 + bob + max(0, sw_l) + 10)
    return c, mao_dir, mao_esq


# inclinação das pernas (perna da frente, perna de trás) por quadro, em píxeis lógicos no pé
PASSADA = [(0, 0), (-5, 4), (-1, 1), (4, -4)]
BALANCO = [0, 2, 0, -2]


def quadro_perfil(frame, partes):
    """Perfil virado à esquerda (linha 2 do atlas)."""
    c = _blank()
    bob = BOB[frame]
    perna = partes['perna_p']
    fx, bx = PASSADA[frame]
    base_x = CX - 3
    # perna de trás mais escura (sombra)
    tras = [r.replace('p', 'P').replace('t', 'T') for r in perna]
    _blit(c, encurtar(tras, 2 if frame == 2 else 0), base_x, Y_PERNA, shear=bx)
    braco = partes['braco_p']
    tronco = partes['tronco_p']
    tx = CX - _width(tronco) // 2
    # braço de trás
    braco_tras = [r.replace('w', 'W').replace('g', 'V').replace('s', 'S') for r in braco]
    _blit(c, braco_tras, tx + 5 - BALANCO[frame], 20 + bob)
    for extra in partes.get('atras_p', []):
        extra(c, frame, bob)
    _blit(c, tronco, tx, 19 + bob)
    _blit(c, perna, base_x - 1, Y_PERNA, shear=fx)
    cabeca = partes['cabeca_p']
    _blit(c, cabeca, CX - _width(cabeca) // 2 - 1, 3 + bob)
    _blit(c, braco, tx + 3 + BALANCO[frame], 20 + bob)
    for extra in partes.get('frente_p', []):
        extra(c, frame, bob)
    mao_dir = (tx + 3 + BALANCO[frame] + 2, 20 + bob + 10)
    mao_esq = (tx + 5 - BALANCO[frame] + 2, 20 + bob + 10)
    return c, mao_dir, mao_esq


def espelhar(c):
    return [row[::-1] for row in c]


PARTES_BASE = dict(cabeca_f=CABECA_FRENTE, tronco_f=TRONCO_FRENTE, braco_f=BRACO_FRENTE,
                   perna_f=PERNA_FRENTE, cabeca_c=CABECA_COSTAS, tronco_c=TRONCO_COSTAS,
                   cabeca_p=CABECA_PERFIL, tronco_p=TRONCO_PERFIL, braco_p=BRACO_PERFIL,
                   perna_p=PERNA_PERFIL)


def atlas(partes=PARTES_BASE, paleta=PALETA_BASE):
    """Devolve (imagem PIL 384×448, pontos) com pontos[direcao][quadro] em píxeis reais."""
    from PIL import Image
    img = Image.new('RGBA', (LW * ESCALA * 4, LH * ESCALA * 4), (0, 0, 0, 0))
    cores = {k: tuple(int(v[i:i + 2], 16) for i in (0, 2, 4)) + (255,) for k, v in paleta.items()}
    pontos = []
    for direcao in range(4):
        linha = []
        for frame in range(4):
            if direcao == 0:
                c, md, me = quadro_frente(frame, partes)
            elif direcao == 1:
                c, md, me = quadro_costas(frame, partes)
            else:
                c, md, me = quadro_perfil(frame, partes)
                if direcao == 3:
                    c = espelhar(c)
                    md = (LW - 1 - md[0], md[1])
                    me = (LW - 1 - me[0], me[1])
            ox, oy = frame * LW * ESCALA, direcao * LH * ESCALA
            for y, row in enumerate(c):
                for x, ch in enumerate(row):
                    if ch == '.':
                        continue
                    if ch not in cores:
                        raise ValueError(f'letra sem cor: {ch!r}')
                    for dy in range(ESCALA):
                        for dx in range(ESCALA):
                            img.putpixel((ox + x * ESCALA + dx, oy + y * ESCALA + dy), cores[ch])
            centro = lambda p: (p[0] * ESCALA + ESCALA // 2 + 1, p[1] * ESCALA + ESCALA // 2)
            linha.append(dict(mao_dir=centro(md), mao_esq=centro(me)))
        pontos.append(linha)
    return img, pontos


# ---------------------------------------------------------------- TRAJES COMPLETOS
def trocar(parte, mapa):
    return [''.join(mapa.get(ch, ch) for ch in row) for row in parte]


def com_trocas(mapa_tronco, mapa_braco, mapa_perna, extras=None):
    partes = dict(PARTES_BASE)
    for chave in ('tronco_f', 'tronco_c', 'tronco_p'):
        partes[chave] = trocar(partes[chave], mapa_tronco)
    for chave in ('braco_f', 'braco_p'):
        partes[chave] = trocar(partes[chave], mapa_braco)
    for chave in ('perna_f', 'perna_p'):
        partes[chave] = trocar(partes[chave], mapa_perna)
    partes.update(extras or {})
    return partes


CAPA_COSTAS = [
    "..ocCCCCCCco..",
    ".occccccccccco",
    "occcccccccccco",
    "occcdccccdccco",
    "occccccccccco.",
    "occccccccccco.",
    "oCcccccccccCco",
    "oCccccdccccCco",
    "oCcccdddcccCco",
    "oCccccdccccCco",
    "oCcccccccccCco",
    "oCCcccccccCCco",
    "oCCcccccccCCco",
    "oCCCcccccCCCco",
    "odddddddddddo.",
    ".ooooooooooo..",
]


def _capa_costas(c, frame, bob):
    _blit(c, CAPA_COSTAS, CX - 7, 20 + bob, shear=[0, -1, 0, 1][frame])


def _capa_frente(c, frame, bob):
    # pontas da capa que aparecem atrás dos braços e das pernas
    for x in (CX - 9, CX + 7):
        for y in range(22 + bob, 41 + bob):
            if 0 <= x < LW and c[y][x] == '.':
                c[y][x] = 'C' if y < 40 + bob else 'd'
            if 0 <= x + 1 < LW and c[y][x + 1] == '.':
                c[y][x + 1] = 'c'


def _capa_perfil(c, frame, bob):
    ondula = [0, 1, 0, 1][frame]
    for y in range(21 + bob, 42 + bob):
        largura = 2 + (y - 21 - bob) // 5
        for i in range(largura):
            x = CX + 4 + i + (ondula if y > 30 + bob else 0)
            if x < LW and c[y][x] == '.':
                c[y][x] = 'd' if y == 41 + bob else ('C' if i == largura - 1 else 'c')


GUERREIRO_PLACAS = com_trocas(
    {'w': 'c', 'W': 'C', 'v': 'a', 'V': 'A', 'b': 'D', 'k': 'd', 'p': 'a', 'P': 'A'},
    {'w': 'a', 'W': 'A', 'g': 'x'},
    {'p': 'a', 'P': 'A', 't': 'x', 'T': 'A'},
    {'atras_f': [_capa_frente], 'frente_c': [_capa_costas], 'atras_p': [_capa_perfil]},
)

ALJAVA_COSTAS = [
    ".nn.",
    "oRRo",
    "orro",
    "orro",
    "orro",
    "orRo",
    "orro",
    "orro",
    ".oo.",
]


def _aljava_costas(c, frame, bob):
    _blit(c, ALJAVA_COSTAS, CX + 1, 18 + bob)


def _aljava_ombro(c, frame, bob):
    # alça diagonal no peito
    for i in range(8):
        x, y = CX - 4 + i, 21 + bob + i
        if c[y][x] not in '.o':
            c[y][x] = 'R'


def _aljava_perfil(c, frame, bob):
    _blit(c, ALJAVA_COSTAS, CX + 3, 18 + bob)


ARQUEIRO_SINO = com_trocas(
    {'v': 'f', 'V': 'F', 'w': 'W', 'k': 'd'},
    {'g': 'f'},
    {'t': 'R', 'T': 'o'},
    {'frente_f': [_aljava_ombro], 'frente_c': [_aljava_costas], 'atras_p': [_aljava_perfil]},
)

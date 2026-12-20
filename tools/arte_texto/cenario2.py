"""Placas, lanternas e barracas em pixel art, desenhadas píxel a píxel (como cenario.py).

python cenario2.py <pasta_client> [pasta_previa]     (requer Pillow; use PYTHONPATH se necessário)

Grava em client/assets/visual110:
  lanterna.png        8 quadros: chama a tremer numa lanterna de ferro com poste
  barraca.png         8 quadros: toldo listrado a ondular sobre a banca com mercadorias
  placa_regiao.png    placa de madeira com dois postes (225 px de texto) — 1 quadro
  placa_distrito.png  placa suspensa dos bairros — 1 quadro
O texto continua a ser escrito pelo jogo, num painel escuro reservado dentro da placa.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path
from PIL import Image
sys.path.insert(0, str(Path(__file__).parent))
from cenario import CONTORNO, QUADROS, Tela, cor, ruido, tom, ARDOSIA, MUSGO

MADEIRA = ['d3a868', 'c08d58', 'a87648', '8c603f', '6e4a33', '4e3425', '35241b']
FERRO = ['b8c0c4', '8f9aa0', '6b767d', '4f5a61', '39434a', '262d33']
TOLDO_V = ['e0645a', 'c4463f', 'a3322f', '7e2428']
TOLDO_C = ['fbeed0', 'ead7b0', 'cfb78c', 'a8926c']
CHAMA = ['fff8d0', 'ffe58a', 'ffbe4a', 'f08a2a', 'c4521c']


def retangulo(t, x0, y0, w, h, rampa, luz=0.7, s=0, grao=0.10):
    for y in range(y0, y0 + h):
        for x in range(x0, x0 + w):
            t.p(x, y, tom(rampa, luz - 0.30 * (y - y0) / max(1, h), x, y, s, grao))


def tabuas(t, x0, y0, w, h, s=0, altura=8, luz=0.72):
    """Tábuas horizontais com veio, junta escura, realce em cima e sombra em baixo."""
    for y in range(y0, y0 + h):
        linha = (y - y0) // altura
        dy = (y - y0) % altura
        for x in range(x0, x0 + w):
            base = luz - 0.06 * (linha % 3) - 0.10 * dy / altura
            c = tom(MADEIRA, base, x + linha * 13, y, s + linha, 0.16)
            if dy == altura - 1:
                c = cor(MADEIRA[5])
            elif dy == 0:
                c = cor(MADEIRA[1])
            elif ruido(x // 3 + linha * 5, y, s + 7) > 0.86:
                c = cor(MADEIRA[4])      # veio
            t.p(x, y, c)
        # pregos nas pontas da tábua
        if dy == altura // 2:
            for px in (x0 + 3, x0 + w - 4):
                t.p(px, y, cor(FERRO[1]))
                t.p(px, y + 1, cor(FERRO[4]))


def poste(t, x, y0, y1, largura=6, s=0):
    for y in range(y0, y1):
        for dx in range(largura):
            luz = 0.78 - 0.50 * dx / (largura - 1)
            t.p(x + dx, y, tom(MADEIRA, luz, x + dx, y, s, 0.14))


# ------------------------------------------------------------------ lanterna
def lanterna(f):
    W, H = 34, 74
    t = Tela(W, H)
    cx = 17
    # base de pedra
    for y in range(66, 74):
        meia = 7 + (y - 66) // 3
        for x in range(cx - meia, cx + meia + 1):
            t.p(x, y, tom(ARDOSIA, 0.72 - 0.4 * (x - cx + meia) / (2 * meia) - 0.08 * (y - 66) / 8, x, y, 3, 0.16))
    # poste de ferro com realce
    for y in range(22, 66):
        for dx in range(-2, 3):
            t.p(cx + dx, y, tom(FERRO, 0.85 - 0.18 * (dx + 2), cx + dx, y, 5, 0.06))
    for y in (30, 46, 60):
        for dx in range(-3, 4):
            t.p(cx + dx, y, cor(FERRO[3]))
    # braço em voluta
    for i in range(0, 11):
        t.p(cx + 3 + i, 26 - int(i * i / 22), cor(FERRO[2]))
    # gaiola da lanterna: caixa com vidro quente
    y0, y1 = 6, 24
    luz_f = 0.80 + 0.20 * math.sin(f / QUADROS * math.tau * 2) + 0.06 * math.sin(f * 2.3)
    for y in range(y0, y1):
        for x in range(cx - 8, cx + 9):
            d = math.hypot((x - cx) / 7.0, (y - (y0 + 9)) / 9.0)
            v = max(0.0, 1.0 - d * 0.75) * luz_f
            i = 1 if v > 0.72 else 2 if v > 0.50 else 3 if v > 0.30 else 4
            t.p(x, y, cor(CHAMA[i]))
    # chama
    altura = 8 + int(round(2 * math.sin(f / QUADROS * math.tau) + math.sin(f * 1.7)))
    oscila = int(round(math.sin(f / QUADROS * math.tau * 2)))
    for k in range(altura):
        meia = max(0, int((1 - k / altura) * 3.2 * math.sin(math.pi * (k + 1.5) / (altura + 2)) + 0.4))
        for dx in range(-meia, meia + 1):
            c = CHAMA[0] if abs(dx) <= meia // 2 and k < altura * 0.55 else CHAMA[1] if abs(dx) < meia else CHAMA[2]
            t.p(cx + dx + (oscila if k > altura * 0.6 else 0), y1 - 3 - k, cor(c))
    # armação de ferro: cantos, travessas e vidro entre elas
    for y in range(y0, y1):
        for x in (cx - 8, cx + 8, cx - 4, cx + 4):
            t.p(x, y, cor(FERRO[4] if x in (cx - 8, cx + 8) else FERRO[3]))
    for x in range(cx - 8, cx + 9):
        t.p(x, y0, cor(FERRO[3]))
        t.p(x, y1 - 1, cor(FERRO[4]))
        t.p(x, y1, cor(FERRO[5]))
    # telhado piramidal e argola
    for y in range(0, 7):
        meia = 3 + y
        for x in range(cx - meia, cx + meia + 1):
            t.p(x, y, tom(FERRO, 0.8 - 0.5 * (x - cx + meia) / (2 * meia), x, y, 9, 0.08))
    t.p(cx, 0, cor(FERRO[0]))
    t.contorno()
    return t.img


# ------------------------------------------------------------------ barraca
def barraca(f):
    W, H = 124, 98
    t = Tela(W, H)
    ond = lambda x, fase=0.0: 1.6 * math.sin(x * 0.16 + f / QUADROS * math.tau + fase)
    # postes laterais
    poste(t, 5, 30, 90, 6, 1)
    poste(t, W - 11, 30, 90, 6, 2)
    # bancada: frente de tábuas, tampo com sombra
    tabuas(t, 8, 64, 108, 26, s=11, altura=9)
    retangulo(t, 4, 58, 116, 8, MADEIRA, 0.85, 4, 0.12)
    for x in range(4, 120):
        t.p(x, 58, cor(MADEIRA[0]))
        t.p(x, 65, cor(MADEIRA[5]))
    # mercadorias: caixas, frutas, pão e jarros
    def maca(cx, cy, c1, c2):
        for dy in range(-3, 4):
            for dx in range(-3, 4):
                if dx * dx + dy * dy <= 9:
                    t.p(cx + dx, cy + dy, cor(c1 if dx + dy < 1 else c2))
        t.p(cx - 1, cy - 2, cor('ffffff', 160))
    for i in range(4):
        maca(16 + i * 7, 55 - (i % 2), 'e0554a', 'a2332f')
    for i in range(3):
        maca(48 + i * 7, 56 - (i % 2), 'a9d05a', '6f9a35')
    for i in range(2):                                            # pães
        for dx in range(-5, 6):
            for dy in range(-3, 4):
                if (dx / 5) ** 2 + (dy / 3) ** 2 <= 1:
                    t.p(80 + i * 13 + dx, 54 + dy, tom(MADEIRA, 0.9 - 0.3 * (dy + 3) / 6, dx, dy, 3, 0.1))
    for cx in (106,):                                             # jarro de barro
        for dy in range(-10, 2):
            meia = 4 - abs(dy + 4) * 0.4
            for dx in range(-int(meia) - 1, int(meia) + 2):
                t.p(cx + dx, 56 + dy, tom(MADEIRA, 0.82 - 0.4 * (dx + 5) / 10, dx, dy, 5, 0.12))
    for y in range(48, 58):
        t.p(40, y, cor(MADEIRA[4]))
    # caixote atrás
    retangulo(t, 94, 44, 14, 14, MADEIRA, 0.8, 8)
    for x in range(94, 108):
        t.p(x, 51, cor(MADEIRA[5]))
    # toldo: listras vermelhas e creme, aba recortada em ondas
    for x in range(0, W):
        lista = (x // 9) % 2
        rampa = TOLDO_V if lista == 0 else TOLDO_C
        topo = 8 + int(abs(x - W / 2) * 0.10)
        base = 33 + int(ond(x)) + (3 if (x % 9) in (3, 4, 5) else 0)
        for y in range(topo, base + 1):
            v = 0.82 - 0.50 * (y - topo) / (base - topo + 1) - 0.07 * math.sin(x * 0.5)
            c = tom(rampa, v, x, y, 21, 0.06)
            if y >= base - 1:
                c = cor(rampa[3])
            t.p(x, y, c)
    # vara do topo e bandeira
    for x in range(14, W - 14):
        t.p(x, 7 + int(abs(x - W / 2) * 0.10), cor(MADEIRA[1]))
    for y in range(0, 8):
        t.p(W // 2, y, cor(MADEIRA[3]))
    for k in range(12):
        bx = W // 2 + 1 + k
        for dy in range(0, 4 - k // 4):
            t.p(bx, 1 + dy + int(math.sin(f / QUADROS * math.tau + k * 0.5)), cor('d94b49' if dy < 2 else 'a3322f'))
    t.contorno()
    return t.img


# ------------------------------------------------------------------ placas
def placa_regiao():
    W, H = 231, 66
    t = Tela(W, H)
    poste(t, 14, 36, 66, 8, 2)
    poste(t, W - 22, 36, 66, 8, 3)
    # moldura escura, tábuas e painel de texto
    retangulo(t, 0, 0, W, 40, MADEIRA, 0.30, 5, 0.06)
    tabuas(t, 3, 3, W - 6, 34, s=17, altura=17, luz=0.78)
    retangulo(t, 8, 8, W - 16, 24, MADEIRA, 0.16, 9, 0.05)
    for x in range(8, W - 8):
        t.p(x, 8, cor(MADEIRA[6]))
        t.p(x, 31, cor(MADEIRA[1]))                  # luz na borda inferior do painel
    for x in range(0, W):
        t.p(x, 0, cor(MADEIRA[2]))
    for px, py in ((6, 6), (W - 7, 6), (6, 33), (W - 7, 33)):
        for dx, dy in ((0, 0), (1, 0), (0, 1)):
            t.p(px + dx, py + dy, cor(FERRO[1] if dx + dy == 0 else FERRO[4]))
    # musgo e folhas nas bases dos postes
    for x in range(10, 28, 2):
        if ruido(x, 3) > 0.3:
            t.p(x, 64, cor(MUSGO[1]))
            t.p(x, 65, cor(MUSGO[2]))
    t.contorno()
    return t.img


def placa_distrito():
    W, H = 188, 58
    t = Tela(W, H)
    # correntes
    for cx in (22, W - 23):
        for y in range(0, 9):
            t.p(cx, y, cor(FERRO[0] if y % 3 == 0 else FERRO[3]))
            if y % 3 == 1:
                t.p(cx + 1, y, cor(FERRO[4]))
    retangulo(t, 0, 8, W, 48, MADEIRA, 0.28, 5, 0.06)
    tabuas(t, 3, 11, W - 6, 42, s=23, altura=14, luz=0.80)
    retangulo(t, 8, 15, W - 16, 34, MADEIRA, 0.14, 12, 0.05)
    for x in range(8, W - 8):
        t.p(x, 15, cor(MADEIRA[6]))
        t.p(x, 48, cor(MADEIRA[1]))
    for x in range(0, W):
        t.p(x, 8, cor(MADEIRA[2]))
    for px, py in ((6, 13), (W - 7, 13), (6, 49), (W - 7, 49)):
        t.p(px, py, cor(FERRO[1]))
        t.p(px + 1, py, cor(FERRO[4]))
    t.contorno()
    return t.img


def folha(func):
    quadros = [func(f) for f in range(QUADROS)]
    w, h = quadros[0].size
    out = Image.new('RGBA', (w * QUADROS, h), (0, 0, 0, 0))
    for i, q in enumerate(quadros):
        out.paste(q, (i * w, 0))
    return out


PECAS = {'lanterna.png': lambda: folha(lanterna), 'barraca.png': lambda: folha(barraca),
         'placa_regiao.png': placa_regiao, 'placa_distrito.png': placa_distrito}

if __name__ == '__main__':
    destino = Path(sys.argv[1]) / 'assets' / 'visual110'
    previa = Path(sys.argv[2]) if len(sys.argv) > 2 else None
    for nome, func in PECAS.items():
        img = func()
        img.save(destino / nome)
        print(nome, img.size)
        if previa:
            bg = Image.new('RGBA', img.size, (58, 104, 58, 255))
            bg.alpha_composite(img)
            esc = 3 if img.width < 600 else 2
            bg.resize((img.width * esc, img.height * esc), Image.NEAREST).save(previa / nome)

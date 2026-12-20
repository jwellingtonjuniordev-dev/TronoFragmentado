"""Peças de cenário em pixel art 2D, desenhadas píxel a píxel com a paleta do mapa.

python cenario.py <pasta_client> [pasta_previa]     (requer Pillow)

Gera folhas horizontais de QUADROS quadros em client/assets/visual110:
  fonte_runas.png      chafariz de dois andares do Bairro das Runas, água em cascata
  fonte_artifices.png  fonte pequena junto à Elira (Vila dos Artífices)
  obelisco_runas.png   obelisco das runas guardado pelas sentinelas, runas a pulsar
Escala 1:1 com o mundo (como casas e árvores), contorno escuro, luz de cima à esquerda.
O pé de cada sprite é o centro da última linha útil (ver PES).
"""
from __future__ import annotations

import math
import sys
from pathlib import Path
from PIL import Image

QUADROS = 8

# Paletas tiradas de visual063/ruins.png e das casas de visual110.
CONTORNO = (46, 38, 43, 255)
PEDRA = ['ecdcc0', 'd7bc9d', 'c1a485', 'b1966f', '9f8565', '867060', '67554e', '534840']
ARDOSIA = ['c9d6d6', 'a6b6b8', '8597a0', '6b7d88', '56666f', '45525b', '36414a', '2b333b']
AGUA = ['184563', '226489', '2f86ad', '4fb0d2', '86d6ea', 'c8f2fb', 'f4feff']
MUSGO = ['a7a04e', '837249', '5f6a35', '3f4a24']
RUNA = ['1f6f8f', '35a9d4', '65d8ff', 'b8f3ff', 'f2feff']


def cor(h, a=255):
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def ruido(x, y, s=0):
    """Ruído determinista 0..1 para textura de pedra (sem aleatoriedade entre execuções)."""
    n = (x * 374761393 + y * 668265263 + s * 2147483647) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n & 0xFFFF) / 65535.0


class Tela:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.img = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        self.px = self.img.load()

    def p(self, x, y, c):
        x, y = int(round(x)), int(round(y))
        if 0 <= x < self.w and 0 <= y < self.h and c[3] > 0:
            if c[3] < 255 and self.px[x, y][3] > 0:
                a = c[3] / 255
                b = self.px[x, y]
                c = (round(c[0] * a + b[0] * (1 - a)), round(c[1] * a + b[1] * (1 - a)), round(c[2] * a + b[2] * (1 - a)), 255)
            self.px[x, y] = c

    def contorno(self):
        """Contorno exterior de 1 px, como nos sprites de casas e árvores."""
        alvo = []
        for y in range(self.h):
            for x in range(self.w):
                if self.px[x, y][3] == 0 and any(
                        0 <= x + dx < self.w and 0 <= y + dy < self.h and self.px[x + dx, y + dy][3] > 0 and self.px[x + dx, y + dy] != CONTORNO
                        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    alvo.append((x, y))
        for x, y in alvo:
            self.px[x, y] = CONTORNO


def tom(rampa, luz, x, y, s=0, grao=0.10):
    """Escolhe o tom da rampa (0 = mais claro) a partir da luz 0..1, com grão de pedra."""
    v = 1.0 - luz + (ruido(x, y, s) - 0.5) * grao
    i = max(0, min(len(rampa) - 1, int(v * (len(rampa) - 1) + 0.5)))
    return cor(rampa[i])


# ---------------------------------------------------------------- bacia e taças

def bacia(t, cx, cy, rx, ry, parede, f, s=0, runa=False):
    """Bacia redonda de pedra vista de 3/4: parede da frente, borda e água com ondas."""
    # parede da frente (cilindro): luz pela posição horizontal, juntas de blocos
    for x in range(cx - rx, cx + rx + 1):
        u = (x - cx) / rx
        if abs(u) > 1:
            continue
        topo = cy + ry * math.sqrt(1 - u * u)
        for y in range(int(topo), int(topo + parede) + 1):
            luz = 0.78 - 0.45 * (u + 1) / 2 - 0.18 * (y - topo) / max(1, parede)
            c = tom(PEDRA, luz, x, y, s)
            bloco = int((x - cx + rx) / 11 + (1 if (y - topo) > parede / 2 else 0) * 0.5)
            if abs(y - (topo + parede / 2)) < 0.6 or (int(x - cx + rx + (5 if y - topo > parede / 2 else 0)) % 11 == 0):
                c = cor(PEDRA[6])
            t.p(x, y, c)
        if parede:
            t.p(x, topo + parede + 1, cor(PEDRA[7]))
    # borda: anel entre a elipse exterior e a interior
    ri, rj = rx - 5, ry - 3
    for y in range(cy - ry - 1, cy + ry + 2):
        for x in range(cx - rx, cx + rx + 1):
            fora = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            dentro = ((x - cx) / ri) ** 2 + ((y - cy) / rj) ** 2
            if fora <= 1 and dentro > 1:
                luz = 0.95 - 0.4 * ((x - cx) / rx + 1) / 2 + (0.12 if y < cy else -0.05)
                t.p(x, y, tom(PEDRA, luz, x, y, s + 1, 0.16))
            elif dentro <= 1:
                agua(t, x, y, cx, cy, ri, rj, f)
    # aresta interior escura (sombra da borda sobre a água, lado de trás)
    for x in range(cx - ri, cx + ri + 1):
        u = (x - cx) / ri
        y = cy - rj * math.sqrt(max(0, 1 - u * u))
        t.p(x, y + 1, cor(AGUA[0]))
    if runa:
        # faixa de runas na parede da frente; a luz percorre-as da esquerda para a direita
        for n, u in enumerate((-0.62, -0.31, 0.0, 0.31, 0.62)):
            x = cx + u * rx
            topo = cy + ry * math.sqrt(1 - u * u)
            runa_entalhada(t, int(x), int(topo + parede / 2), f, n, n / 5)


def agua(t, x, y, cx, cy, rx, ry, f):
    """Água com reflexos e anéis de ondulação que se afastam do centro."""
    d = math.sqrt(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2)
    base = 2 if d > 0.55 else 3
    c = AGUA[base]
    anel = (d * 6 - f * 6 / QUADROS) % 1.0
    if anel < 0.16 and d > 0.25:
        c = AGUA[4]
    if ruido(x // 2, y, f) > 0.965:
        c = AGUA[5]
    if y < cy - ry * 0.55:
        c = AGUA[1]
    t.p(x, y, cor(c))


def taca(t, cx, cy, rx, ry, fundo, f, s=0):
    """Taça superior: borda elíptica, água e o bojo por baixo."""
    for y in range(cy, cy + fundo + 1):
        k = (y - cy) / fundo
        meia = rx * math.sqrt(max(0, 1 - k * k)) * 0.95 + 2
        for x in range(int(cx - meia), int(cx + meia) + 1):
            u = (x - cx) / max(1, meia)
            t.p(x, y, tom(PEDRA, 0.8 - 0.5 * (u + 1) / 2 - 0.2 * k, x, y, s))
    bacia(t, cx, cy, rx, ry, 0, f, s + 3)


def coluna(t, cx, y0, y1, meia, s=0):
    for y in range(y0, y1 + 1):
        for x in range(cx - meia, cx + meia + 1):
            u = (x - cx) / meia
            luz = 0.85 - 0.55 * (u + 1) / 2
            c = tom(PEDRA, luz, x, y, s)
            if (y - y0) % 9 == 0:
                c = cor(PEDRA[5])
            t.p(x, y, c)


def bica(t, x0, y0, x1, y1, f, largura=2, curva=1.0):
    """Fio de água a cair, com faixas de espuma que descem a cada quadro (cascata)."""
    passos = max(2, int(abs(y1 - y0)))
    for i in range(passos + 1):
        k = i / passos
        x = x0 + (x1 - x0) * (k ** 0.6) * curva + (x1 - x0) * (1 - curva) * k
        y = y0 + (y1 - y0) * k
        faixa = (y - f * 3) % 7
        for w in range(largura):
            c = AGUA[5] if faixa < 1.6 else (AGUA[4] if w == 0 else AGUA[3])
            t.p(x + w - largura // 2, y, cor(c, 235))
    salpico(t, x1, y1, f)


def salpico(t, x, y, f):
    """Espuma e gotas no ponto onde a água bate."""
    for dx in range(-3, 4):
        if abs(dx) < 3 or f % 2 == 0:
            t.p(x + dx, y, cor(AGUA[6] if abs(dx) < 2 else AGUA[5]))
    fase = f % 4
    for lado in (-1, 1):
        t.p(x + lado * (2 + fase), y - 2 - (fase % 2), cor(AGUA[5]))
        if fase < 2:
            t.p(x + lado * (4 + fase), y - 1, cor(AGUA[4]))


def jato(t, cx, y_base, altura, f):
    """Repuxo vertical com gotas que sobem e caem."""
    for y in range(y_base - altura, y_base + 1):
        k = (y_base - y) / altura
        c = AGUA[6] if (y + f * 2) % 5 < 2 else AGUA[5]
        t.p(cx, y, cor(c))
        if k < 0.7:
            t.p(cx - 1, y, cor(AGUA[4], 220))
    for i in range(3):
        a = (f / QUADROS + i / 3) % 1.0
        dx = (i - 1) * (2 + a * 4)
        dy = -altura + a * a * (altura + 2) - a * 3
        t.p(cx + dx, y_base + dy, cor(AGUA[5]))


GLIFOS = [
    ["#...", "##..", "#.#.", "##..", "#.#."],   # R
    ["#..#", ".##.", "#..#", ".##.", "#..#"],
    [".##.", "#..#", "####", "#..#", "#..#"],
    ["###.", ".#..", ".##.", ".#..", "###."],
    ["#.#.", "#.#.", "###.", ".#..", ".#.."],
    [".#..", "###.", ".#..", "#.#.", "#.#."],
]


def runa_entalhada(t, cx, cy, f, indice=0, fase=0.0):
    """Runa entalhada que acende e apaga; o halo semitransparente dá o brilho."""
    g = GLIFOS[indice % len(GLIFOS)]
    onda = (fase - f / QUADROS) % 1.0
    nivel = 4 if onda < 0.15 else (3 if onda < 0.35 else 2)
    for j, linha in enumerate(g):
        for i, ch in enumerate(linha):
            if ch == '#':
                x, y = cx - 2 + i, cy - 2 + j
                if nivel >= 3:
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        t.p(x + dx, y + dy, cor(RUNA[1], 110 if nivel == 4 else 60))
    for j, linha in enumerate(g):
        for i, ch in enumerate(linha):
            if ch == '#':
                t.p(cx - 2 + i, cy - 2 + j, cor(RUNA[nivel]))


# ---------------------------------------------------------------- peças

def fonte_runas(f):
    """Chafariz de dois andares: a taça alta transborda em quatro cascatas para a bacia.
    Cabe na colisão do servidor (1413,613)-(1477,678) e termina antes da barraca da frente."""
    t = Tela(84, 98)
    cx = 42
    bacia(t, cx, 74, 34, 11, 9, f, s=1, runa=True)
    coluna(t, cx, 44, 76, 4, s=2)
    for dx in (-11, 11):
        bica(t, cx + dx * 0.85, 42, cx + dx * 1.3, 70, f, 2)
    taca(t, cx, 41, 15, 5, 7, f, s=4)
    coluna(t, cx, 30, 39, 2, s=5)
    for y in range(27, 31):
        for x in range(cx - 4, cx + 5):
            if (x - cx) ** 2 / 16 + (y - 29) ** 2 / 4 <= 1:
                t.p(x, y, tom(PEDRA, 0.9 - (x - cx + 4) / 12, x, y, 6))
    jato(t, cx, 26, 11, f)
    for dx in (-14, -5, 5, 14):
        x0 = cx + dx
        y0 = 41 + 5 * math.sqrt(max(0, 1 - (dx / 15) ** 2))
        bica(t, x0, y0, cx + dx * 1.55, 79, f, 3 if abs(dx) < 10 else 2)
    t.contorno()
    return t.img


def fonte_artifices(f):
    """Fonte pequena de bairro: bacia baixa e um pilar com bica de leão-de-pedra."""
    t = Tela(80, 82)
    cx = 40
    bacia(t, cx, 56, 32, 12, 10, f, s=11)
    coluna(t, cx, 30, 58, 4, s=12)
    # capitel e bica
    for y in range(24, 31):
        for x in range(cx - 7, cx + 8):
            if abs(x - cx) <= 7 - max(0, 27 - y):
                t.p(x, y, tom(PEDRA, 0.9 - (x - cx + 7) / 18 - (y - 24) / 20, x, y, 13))
    for x in range(cx - 2, cx + 3):
        t.p(x, 36, cor(PEDRA[6]))
    t.p(cx, 37, cor(PEDRA[7]))
    bica(t, cx, 38, cx + 1, 60, f, 3, curva=0.0)
    for dx in (-9, 9):
        bica(t, cx + dx * 0.3, 28, cx + dx * 1.6, 58, f, 2)
    for i, x in enumerate((cx - 18, cx + 20)):
        for dy in range(3):
            t.p(x + dy, 62 + dy, cor(MUSGO[1 + dy % 2]))
    t.contorno()
    return t.img


def obelisco_runas(f):
    """Obelisco de ardósia com runas que acendem de baixo para cima, sobre plinto de dois degraus."""
    t = Tela(64, 140)
    # pé: (32, 127) no ponto (1740, 482), a base da colisão do servidor
    cx = 32
    base = 128

    def degrau(y_top, meia, topo, frente, s):
        for y in range(y_top, y_top + topo):
            for x in range(cx - meia, cx + meia + 1):
                t.p(x, y, tom(PEDRA, 0.92 - 0.25 * (x - cx + meia) / (2 * meia), x, y, s, 0.14))
        for y in range(y_top + topo, y_top + topo + frente):
            for x in range(cx - meia, cx + meia + 1):
                c = tom(PEDRA, 0.55 - 0.3 * (x - cx + meia) / (2 * meia), x, y, s + 1, 0.14)
                if (x - cx + meia) % 13 == 0 or y == y_top + topo:
                    c = cor(PEDRA[6])
                t.p(x, y, c)

    degrau(base - 18, 23, 7, 11, 21)
    degrau(base - 32, 16, 6, 8, 23)
    # fuste: dois lados visíveis, o esquerdo iluminado
    topo_y, pe_y = 22, base - 32
    for y in range(topo_y, pe_y):
        k = (y - topo_y) / (pe_y - topo_y)
        meia = 6 + 5 * k
        aresta = cx - meia * 0.25
        for x in range(int(cx - meia), int(cx + meia) + 1):
            esquerda = x <= aresta
            luz = (0.70 - 0.12 * (aresta - x) / meia) if esquerda else (0.30 - 0.15 * (x - aresta) / meia)
            c = tom(ARDOSIA, luz, x, y, 31, 0.12)
            if abs(x - aresta) < 0.6:
                c = cor(ARDOSIA[1])
            t.p(x, y, c)
    # piramídio
    for y in range(8, topo_y):
        meia = 7 * (y - 8) / (topo_y - 8)
        for x in range(int(cx - meia), int(cx + meia) + 1):
            t.p(x, y, tom(ARDOSIA, 0.78 if x <= cx - meia * 0.25 else 0.35, x, y, 33))
    # fenda
    fy, fx = 46, cx + 3
    for i in range(22):
        fx += 1 if i % 5 == 2 else (-1 if i % 7 == 4 else 0)
        t.p(fx, fy + i, cor(ARDOSIA[7]))
    # runas entalhadas na face da frente; a luz sobe pela coluna a cada quadro
    for i in range(5):
        gy = pe_y - 9 - i * 15
        k = (gy - topo_y) / (pe_y - topo_y)
        runa_entalhada(t, cx - 1, gy, f, i + 1, i / 5)
    # musgo e pedras soltas no plinto
    for x in range(cx - 23, cx + 24, 3):
        if ruido(x, 7) > 0.55:
            t.p(x, base - 19, cor(MUSGO[0]))
            t.p(x + 1, base - 19, cor(MUSGO[1]))
    for x, y in ((cx - 20, base - 6), (cx + 17, base - 4)):
        for dx in range(3):
            t.p(x + dx, y, cor(MUSGO[2]))
    # centelhas de runa a subir à volta
    for i in range(4):
        a = (f / QUADROS + i / 4) % 1.0
        x = cx + (-17 if i % 2 else 17) + int(math.sin(a * math.tau + i) * 3)
        y = pe_y - 6 - a * 70
        t.p(x, y, cor(RUNA[3] if a < 0.6 else RUNA[2]))
    t.contorno()
    return t.img


PECAS = {'fonte_runas.png': fonte_runas, 'fonte_artifices.png': fonte_artifices, 'obelisco_runas.png': obelisco_runas}


def folha(func):
    quadros = [func(f) for f in range(QUADROS)]
    w, h = quadros[0].size
    out = Image.new('RGBA', (w * QUADROS, h), (0, 0, 0, 0))
    for i, q in enumerate(quadros):
        out.paste(q, (i * w, 0))
    return out


if __name__ == '__main__':
    destino = Path(sys.argv[1]) / 'assets' / 'visual110'
    previa = Path(sys.argv[2]) if len(sys.argv) > 2 else None
    for nome, func in PECAS.items():
        img = folha(func)
        img.save(destino / nome)
        print(nome, img.size)
        if previa:
            bg = Image.new('RGBA', img.size, (58, 104, 58, 255))
            bg.alpha_composite(img)
            bg.resize((img.width * 3, img.height * 3), Image.NEAREST).save(previa / nome)

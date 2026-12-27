"""Cenário procedural em estilo 2D pintado — 2.ª prévia.

Diretriz (docs/ARTE_PROCEDURAL.md): só o cenário é procedural; personagens, NPCs e itens ficam na arte
2D original. A versão anterior foi rejeitada por parecer "3D": aqui NÃO há luz por normais, especular,
reflexo, gradientes contínuos nem sombra projetada. Só há bandas de 3–6 tons (a rocha usa também meios-tons), com o
tom dado pela CAMADA (anel da roseta, topo/frente da rocha), e ruído quantizado em manchas.
Alfa 0/255. Tudo determinístico (hash inteiro, sem RNG).

Gera (caminho relativo a client/assets/procedural):
  visual110/decor_reference_strip.png  295×75 — 4 arbustos/ervas + 1 rocha, nas caixas fixas de main.gd
      (_draw_bush x = 0/63/121/179, larguras 63/58/58/53; _draw_rock (232,0,63,75)). O jogo reduz cada
      caixa para 39×32,5 px (arbusto, r=13) ou 60,9×52,5 px (rocha, r=21) com filtro Nearest e câmara
      fracionária; expedition.gd usa as caixas do arbusto liso e da rocha em r×r, r = 18..33.
      As formas dos arbustos/ervas estão em unidades de ECRÃ (39×32,5), avaliadas no centro de cada
      píxel da caixa; as da rocha em px da caixa (≈ ecrã na horizontal). Os traços que têm de
      sobreviver à redução medem pelo menos ~2 px da caixa.
  visual063/forest_ground.png  960×640 — relva da floresta + trilho de terra. A relva usa a fórmula de
      tools/arte_texto/terreno.py em coordenadas do MUNDO (+960, +640): os primeiros 40 px mantêm os
      valores da cidade para emendar com ela, depois fica mais lisa e escurece para o interior.
  visual110/tree_{oak,autumn,blossom,pine}.png — as 4 árvores, em tools/procedural/arvores.py.

Dependências: o chão LÊ três PNG originais de client/assets — visual063/forest_ground.png (máscara do
trilho; server/main.py FOREST_TRAIL depende dela), visual110/terrain_1.png e visual110/terrain_2.png
(pontas das estradas na costura de cima e da esquerda). Se mudarem, o chão e o SHA de referência mudam.
"""
from pathlib import Path

import numpy as np
from PIL import Image

from . import raster as R

RAIZ = Path(__file__).resolve().parents[2]
ASSETS = RAIZ / 'client' / 'assets'
STRIP_H = 75

# --------------------------------------------------------------------------- paletas (escritas à mão)
# relva da cidade (tools/arte_texto/terreno.py) — a floresta emenda com ela
RELVA = [(36, 76, 52), (43, 88, 58), (52, 100, 64), (62, 113, 71), (76, 128, 80), (96, 148, 92)]
# tons mais escuros acrescentados por baixo da rampa da cidade para o interior da floresta
FLORESTA = [(22, 52, 40), (27, 61, 45), (31, 68, 48)]
FLOR_CIDADE = (242, 208, 106)
TERRA = [(82, 62, 45), (104, 84, 59), (112, 92, 64), (120, 100, 71)]    # margem + 3 tons próximos
SEIXO = [(70, 60, 54), (124, 114, 100), (164, 154, 134)]
FOLHA_SECA = (150, 112, 56)
FLOR_MATA = (222, 184, 96)
CAPIM = [(66, 104, 56), (92, 128, 58)]             # pé e lâmina dos traços de capim
# decoração: tons medidos no original (arbustos amarelo-lima no topo, pedra malva quente, musgo ocre)
CONTORNO = (22, 30, 24)
CONTORNO_ROCHA = (38, 28, 42)
FOLHA = [(24, 44, 30), (38, 72, 32), (62, 104, 36), (104, 146, 40), (160, 190, 48), (214, 226, 84)]
ERVA = [(16, 84, 52), (84, 170, 48), (190, 220, 80)]              # metade escura, viva, nervura
ERVA_CURTA = [(84, 112, 36), (150, 170, 50), (190, 220, 80)]
ROSA = [(150, 44, 92), (232, 104, 156), (250, 176, 208)]          # rebordo, pétala, luz
SULCO = (192, 70, 124)
MIOLO = (255, 240, 190)
BAGA = [(96, 22, 24), (214, 50, 36), (255, 150, 96)]
PEDRA = [(56, 44, 58), (88, 74, 90), (122, 106, 120), (160, 144, 150), (206, 190, 184), (236, 222, 212)]
MUSGO = [(92, 96, 32), (140, 146, 40), (186, 186, 52), (222, 212, 84)]


# --------------------------------------------------------------------------- ruído inteiro (= terreno.py)
def h(x, y, s=0):
    """Hash inteiro de terreno.py, vetorizado (exato em uint64: nenhum intermédio passa de 2^63)."""
    x = np.asarray(x, dtype=np.int64).astype(np.uint64)
    y = np.asarray(y, dtype=np.int64).astype(np.uint64)
    M = np.uint64(0xFFFFFFFF)
    n = (x * np.uint64(374761393) + y * np.uint64(668265263) + np.uint64(s * 2147483647)) & M
    n = ((n ^ (n >> np.uint64(13))) * np.uint64(1274126177)) & M
    return ((n ^ (n >> np.uint64(16))) & np.uint64(0xFFFF)).astype(np.float64) / 65535.0


def suave(x, y, esc, s):
    gx, gy = x / esc, y / esc
    x0, y0 = np.floor(gx), np.floor(gy)
    fx, fy = gx - x0, gy - y0
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    x0, y0 = x0.astype(np.int64), y0.astype(np.int64)
    a, b = h(x0, y0, s), h(x0 + 1, y0, s)
    c, d = h(x0, y0 + 1, s), h(x0 + 1, y0 + 1, s)
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def _viz(mask, dx, dy, fora=False):
    """mask deslocada: out[y,x] = mask[y+dy, x+dx] (fora da imagem → fora)."""
    H, W = mask.shape
    out = np.full_like(mask, fora)
    ys0, ys1 = max(0, -dy), min(H, H - dy)
    xs0, xs1 = max(0, -dx), min(W, W - dx)
    out[ys0:ys1, xs0:xs1] = mask[ys0 + dy:ys1 + dy, xs0 + dx:xs1 + dx]
    return out


# =========================================================================== sprites (caixas da tira)
class Caixa:
    """Caixa w×alt (75 na tira); X, Y = coordenadas de ECRÃ (tw×th) do centro de cada píxel da caixa."""

    def __init__(self, w, tw, th, alt=STRIP_H):
        self.w = w
        yy, xx = np.mgrid[0:alt, 0:w]
        self.xx, self.yy = xx, yy
        self.X, self.Y = (xx + 0.5) * tw / w, (yy + 0.5) * th / alt
        self.img = np.zeros((alt, w, 4), dtype=np.uint8)

    def pintar(self, m, cor):
        self.img[m] = tuple(cor) + (255,)

    def contornar(self, cor, cima=2, baixo=2):
        """Contorno exterior em losango: 2 px de lado e 2-3 px em cima/baixo. A redução é maior na
        vertical (75 → 32,5) do que na horizontal, daí a espessura diferente."""
        op = self.img[..., 3] > 0
        b = np.zeros_like(op)
        for dx in (-2, -1, 0, 1, 2):
            for dy in range(-baixo, cima + 1):          # _viz(dy > 0) olha para baixo: borda de cima
                if abs(dx) / 2 + abs(dy) / (cima if dy > 0 else baixo) <= 1:
                    b |= _viz(op, dx, dy)
        self.pintar(b & ~op, cor)


def folha(c, px, py, ang, comp, larg, b, rampa=FOLHA):
    """Folha em losango com a PONTA em (px, py), a apontar para `ang`."""
    ca, sa = np.cos(ang), np.sin(ang)
    u = ((c.X - px) * ca + (c.Y - py) * sa) / comp + 1.0
    v = -(c.X - px) * sa + (c.Y - py) * ca
    q = np.clip(u, 0, 1)
    meia = larg / 2 * np.where(q < 0.6, 0.6 + 0.67 * q, ((1 - q) / 0.4) ** 0.75)
    m = (u > 0) & (u <= 1) & (np.abs(v) <= meia)
    sep = (u > -0.05) & (u <= 1.0 + 0.45 / comp) & (np.abs(v) <= meia + 0.40)
    c.pintar(sep, rampa[max(0, b - 2)])
    baixo = (v if ca >= 0 else -v) > 0
    c.pintar(m, rampa[b])
    c.pintar(m & baixo, rampa[max(0, b - 1)])
    c.pintar(m & (u > 0.55) & ~baixo, rampa[min(5, b + 1)])


# anéis: (raio x, raio y, centro y, folhas, comprimento, largura, tom)
ANEIS = [(15.4, 9.4, 20.0, 13, 7.4, 4.7, 2), (11.6, 6.8, 19.2, 11, 6.4, 4.8, 3),
         (8.0, 4.6, 17.8, 8, 5.8, 4.4, 4), (4.2, 2.6, 16.4, 6, 5.2, 4.0, 4)]


def arbusto(w, semente, brilho=0, vivas=0.22):
    """Roseta larga e baixa: 4 anéis de folhas de trás para a frente. O tom vem do anel e da altura
    (topo claro, base escura), nunca de luz lateral. `brilho` sobe os anéis de dentro; `vivas` é o
    limiar das folhas mais claras do centro (menor = mais folhas)."""
    c = Caixa(w, 39.0, 32.5)
    cx = 19.5
    c.pintar(R.sd_elipse(c.X, c.Y, cx, 20.0, 10.5, 6.2) <= 0, FOLHA[0])
    for k, (rx, ry, cy, n, comp, larg, tom) in enumerate(ANEIS):
        fs = []
        for i in range(n):
            j1, j2, j3 = (float(h(i, k, semente + s)) - 0.5 for s in (0, 1, 2))
            a = -np.pi / 2 + 2 * np.pi * (i + 0.5 * (k % 2) + (0.2 if k == 0 else 0.35) * j1) / n
            s = np.sin(a)
            esc = 1.0 + (0.08 * j2 if k == 0 else 0.22 * j2)
            b = tom + (1 if s < -0.55 and k < 3 else 0) - (1 if s > 0.45 and k > 0 else 0)
            if j3 > (0.36 if k < 2 else vivas):
                b += 1
            if j3 < -0.40:
                b -= 1
            b = min(5, max(1, b + (brilho if k >= 1 else 0)))
            fs.append((cy + ry * esc * s, cx + rx * esc * np.cos(a), a, comp * (1 + 0.2 * j3), larg, b))
        for (py, px, a, co, la, b) in sorted(fs):
            folha(c, px, py, np.arctan2(np.sin(a) * 0.85, np.cos(a)), co, la, b)
    return c


def flor(c, fx, fy, r=1.0):
    """Flor de 5 pétalas (7-8 px de ecrã): rebordo, pétala, luz nas três de cima, sulcos e miolo."""
    ang = [-np.pi / 2 + k * 2 * np.pi / 5 for k in range(5)]
    ds = [np.hypot(c.X - fx - 2.15 * r * np.cos(a), c.Y - fy - 2.05 * r * np.sin(a)) for a in ang]
    for d in ds:
        c.pintar(d < 1.85 * r, ROSA[0])
    for d in ds:
        c.pintar(d < 1.42 * r, ROSA[1])
    for k in (0, 1, 4):
        a = ang[k]
        c.pintar(np.hypot(c.X - fx - 2.35 * r * np.cos(a) + .1, c.Y - fy - 2.3 * r * np.sin(a) + .2) < 1.15 * r, ROSA[2])
    for a in ang:                                         # sulco escuro entre pétalas
        a += np.pi / 5
        u = (c.X - fx) * np.cos(a) + (c.Y - fy) * np.sin(a)
        v = -(c.X - fx) * np.sin(a) + (c.Y - fy) * np.cos(a)
        c.pintar((u > 1.5 * r) & (u < 3.4 * r) & (np.abs(v) < 0.42), SULCO)
    c.pintar(np.hypot(c.X - fx, c.Y - fy) < 1.05 * r, MIOLO)


# centros em unidades de ecrã (39×32,5)
FLORES_XY = ((20.5, 13.6), (11.5, 17.8), (26.0, 21.4))
BAGAS_XY = ((14.0, 14.6), (25.6, 16.6), (12.0, 21.5), (22.0, 22.4), (29.0, 21.0))


def arbusto_florido(w=63):
    c = arbusto(w, 11)
    folha(c, 6.2, 11.8, -2.5, 4.8, 4.2, 3, [ROSA[0], ROSA[0], SULCO, ROSA[1], ROSA[2], ROSA[2]])      # botão
    for x, y in FLORES_XY:
        flor(c, x, y)
    c.contornar(CONTORNO)
    return c.img


def arbusto_liso(w=58):
    c = arbusto(w, 50, 1)
    c.contornar(CONTORNO)
    return c.img


def arbusto_bagas(w=58):
    c = arbusto(w, 37, vivas=-0.50)
    for x, y in BAGAS_XY:
        d = np.hypot(c.X - x, c.Y - y)
        c.pintar(d < 2.5, BAGA[0])
        c.pintar(d < 1.95, BAGA[1])
        c.pintar(np.hypot(c.X - x + 0.6, c.Y - y + 0.7) < 1.0, BAGA[2])
    c.contornar(CONTORNO)
    return c.img


def lamina(c, p0, p1, p2, larg, luz, tons, p3=None):
    """Folha comprida em torno de uma Bézier; `luz` (+1/-1) = lado claro da linha central."""
    pts = np.array(R.bezier(p0, p1, p2, n=60) if p3 is None else R.bezier(p0, p1, p3, p2, n=60), dtype=float)
    tg = np.gradient(pts, axis=0)
    tg /= np.hypot(tg[:, 0], tg[:, 1])[:, None]
    dx = c.X[..., None] - pts[:, 0]
    dy = c.Y[..., None] - pts[:, 1]
    i = np.argmin(dx * dx + dy * dy, axis=2)
    d = np.sqrt((dx * dx + dy * dy).min(axis=2))
    t = i / (len(pts) - 1.0)
    s = np.take_along_axis(dx, i[..., None], 2)[..., 0] * -tg[i, 1] + np.take_along_axis(dy, i[..., None], 2)[..., 0] * tg[i, 0]
    s = s * luz
    meia = larg / 2 * np.where(t < 0.5, 0.62 + 0.76 * t, np.clip((1 - t) / 0.5, 0, 1) ** 0.7)
    c.pintar((d <= meia + 0.35) & (c.img[..., 3] > 0), CONTORNO)
    m = d <= meia
    c.pintar(m, tons[1])
    c.pintar(m & (s < -0.12 * larg), tons[0])
    c.pintar(m & (s > 0.02 * larg) & (s < 0.24 * larg) & (t > 0.12) & (t < 0.93), tons[2])


def erva_alta(w=53):
    """Três folhas grandes arqueadas e duas curtas amareladas junto ao chão."""
    c = Caixa(w, 39.0, 32.5)
    b = 27.8
    lamina(c, (19.3, b), (17.4, 21.5), (26.4, 14.4), 5.4, -1, ERVA, p3=(19.6, 12.0))
    lamina(c, (17.4, b), (16.6, 19.5), (3.8, 18.8), 5.8, 1, ERVA, p3=(9.6, 13.0))
    lamina(c, (22.0, b), (22.8, 21.5), (35.2, 20.0), 5.6, -1, ERVA, p3=(29.0, 14.6))
    lamina(c, (16.2, b), (13.4, 22.8), (3.6, 26.0), 4.2, 1, ERVA_CURTA, p3=(8.2, 20.8))
    lamina(c, (23.2, b), (25.8, 22.8), (35.4, 26.2), 4.2, -1, ERVA_CURTA, p3=(30.8, 20.8))
    c.img[c.Y > 28.0] = 0
    c.contornar(CONTORNO, 3, 2)
    return c.img


def _tom(c, m, rampa, nivel):
    """Pinta m com a rampa em meios-tons: `nivel` (0..len-1) arredondado a 0,5."""
    q = np.clip(np.round(nivel * 2), 0, 2 * len(rampa) - 2).astype(np.int64)
    r = np.array(rampa, dtype=np.int64)
    cores = ((r[q // 2] + r[(q + 1) // 2]) // 2).astype(np.uint8)
    c.img[m, :3] = cores[m]
    c.img[m, 3] = 255


SILHUETA_ROCHA = [(3, 47), (4, 41), (8, 37), (12, 35), (13, 28), (16, 21), (22, 17), (30, 13.5), (46, 13.5), (50, 17),
                  (52, 23), (56, 26), (57, 33), (56, 39), (59, 46), (59, 55), (56, 61), (48, 64), (37, 63), (32, 62),
                  (27, 65), (14, 65), (7, 62), (3, 56)]


def rocha(w=63):
    """Uma só massa de pedra com um patamar mais baixo à frente; faces, patamares e musgo são manchas de
    limites irregulares pintadas na mesma silhueta. Coordenadas em px da caixa."""
    c = Caixa(w, 60.9, 52.5)
    U, V = c.xx + 0.5, c.yy + 0.5
    n1 = suave(U, V, 7.0, 71) - 0.5
    n2 = suave(U, V, 3.0, 72) - 0.5
    grao = h(c.xx // 2, c.yy // 2, 73) - 0.5
    P, Q = U + 5 * n1 + 2 * n2, V + 4 * n2 + 2 * n1               # coordenadas tortas: nenhum limite a direito
    corpo = R.sd_poligono(U, V, SILHUETA_ROCHA) <= 0
    # frente: facetas largas por x, mais escura para a base
    faces = np.interp(P, [3, 9, 12, 20, 24, 30, 34, 42, 46, 52, 57], [1.2, 1.6, 2.5, 2.6, 2.0, 1.7, 2.8, 3.0, 2.0, 1.7, 1.0])
    alta = np.interp(P, [13, 18, 27, 31, 42, 46, 57], [1.5, 2.0, 2.0, 3.5, 3.3, 1.8, 1.2])
    degrau = np.interp(U, [3, 12, 24, 31, 35, 44, 59], [41, 38, 41, 48, 50, 45, 44])   # onde começa o patamar
    nivel = np.where(Q < degrau, alta, faces) - 0.9 * np.clip((V - 55) / 9, 0, 1)
    nivel = nivel + 0.7 * n1 + 0.8 * n2 + 0.25 * grao
    for x, y0, y1, d in ((18, 29, 36, -0.8), (28, 28, 40, -0.9), (38, 33, 43, 0.7), (47, 28, 41, -0.8),
                         (12, 50, 60, 0.7), (21, 52, 62, -0.8), (41, 54, 61, 0.6), (51, 52, 60, -0.7)):
        nivel = nivel + d * ((c.xx == x + (V > (y0 + y1) / 2)) & (V > y0) & (V < y1))
    # topo claro e patamares: o limite com a frente é torto e a aresta só acende em troços
    topo = R.sd_poligono(P, Q, [(13, 27), (16, 19), (24, 14), (31, 10), (47, 10), (52, 18), (56, 26), (49, 28), (43, 33),
                                (34, 34), (28, 28), (20, 29)]) <= 0
    nivel = np.where(topo, 4.2 + 1.5 * n1 + 1.0 * n2 + 0.3 * grao, nivel)
    pat = ((Q >= degrau) & (Q < degrau + np.interp(U, [3, 16, 31, 33, 46, 59], [6, 9, 3, 2, 7, 3])))
    nivel = np.where(pat, 3.1 + 1.4 * n1 + 0.8 * n2, nivel)
    aresta = topo & ~_viz(topo, 0, 1) & (n2 > 0.02)
    nivel = np.where(aresta, 5.0, nivel)
    # sombra de encosto do patamar e fenda central: finas e interrompidas
    enc = (np.abs(V - degrau) < 0.8) & (U > 5) & (U < 57) & (n1 + n2 < 0.12)
    fenda = (np.abs(U - np.interp(V, [48, 55, 64], [32, 33, 32])) < 0.9) & (V > 48)
    nivel = np.where(enc, np.minimum(nivel, 1.4), np.where(fenda, 0.6, nivel))
    _tom(c, corpo, PEDRA, nivel)
    # musgo: manchas com bordo em tufos e pingos, sem cobrir os patamares por inteiro
    d = np.minimum.reduce([R.sd_elipse(U, V, *e) for e in (
        (43, 17, 11, 6), (50, 25, 5, 7), (12, 41, 7, 4.5), (22, 45, 8, 4.5), (41, 50, 6, 4), (51, 46, 7, 4.5))])
    for x, y0, y1 in ((37, 20, 28), (45, 22, 31), (52, 28, 36), (9, 43, 51), (17, 46, 55), (25, 47, 54), (42, 51, 59), (50, 48, 56)):
        d = np.minimum(d, R.sd_traco(U, V, [(x, y0), (x + 0.5, y1)], 1.8, 0.7))
    mg = corpo & (d + 5.0 * n2 + 0.8 * grao < 0.4)
    cima = suave(U, V + 1.5, 3.0, 72) - 0.5 - n2                  # diferença vertical do ruído: luz por tufo
    _tom(c, mg, MUSGO, 2.1 - 0.22 * np.clip(d + 3, 0, 5) + 1.6 * n1 + 3.0 * cima + 0.9 * grao + 0.5 * (V < 24))
    c.pintar(mg & ~_viz(mg, 0, 1), MUSGO[0])
    c.contornar(CONTORNO_ROCHA, 2, 3)
    return c.img


# --------------------------------------------------------------------------- tira de decoração
# (x da caixa, largura) — caixas de main.gd/_draw_bush e _draw_rock e de expedition.gd (idx -2)
CAIXAS = [(0, 63), (63, 58), (121, 58), (179, 53), (232, 63)]
STRIP_W = 295


def tira_decoracao():
    out = np.zeros((STRIP_H, STRIP_W, 4), dtype=np.uint8)
    for (x0, w), peca in zip(CAIXAS, (arbusto_florido, arbusto_liso, arbusto_bagas, erva_alta, rocha)):
        out[:, x0:x0 + w] = peca(w)
    return out


# =========================================================================== chão da floresta
FW, FH = 960, 640
OX, OY = 960, 640          # origem da floresta no mundo


def mascara_trilho(orig):
    """Trilho de terra do forest_ground.png original (castanho: r > g + 10 e r < 140; as flores
    amarelas (210,180,97) ficam fora). Buracos isolados (≥ 6 de 8 vizinhos no trilho) são fechados."""
    o = orig.astype(np.int32)
    m = (o[..., 0] > o[..., 1] + 10) & (o[..., 0] < 140)
    viz = sum(_viz(m, dx, dy).astype(np.int32) for dx in (-1, 0, 1) for dy in (-1, 0, 1) if dx or dy)
    return m | (viz >= 6)


def _eh_relva(a):
    a = a.astype(np.int32)
    return (a[..., 1] > a[..., 0] + 12) & (a[..., 1] > a[..., 2] + 12)


def _ler_rgb(rel):
    with Image.open(ASSETS / rel) as im:
        return np.array(im.convert('RGB'))


def chao_floresta():
    orig = _ler_rgb('visual063/forest_ground.png')
    t1, t2 = _ler_rgb('visual110/terrain_1.png'), _ler_rgb('visual110/terrain_2.png')
    trilho = mascara_trilho(orig)
    # "calçada" alargada com 3 px de contexto da cidade em cima e à esquerda (pontas das estradas)
    P = 3
    cal = np.zeros((FH + P, FW + P), dtype=bool)
    cal[P:, P:] = trilho
    cal[:P, P:] = ~_eh_relva(t1[-P:, :])
    cal[P:, :P] = ~_eh_relva(t2[:, -P:])
    perto = np.full((FH, FW), 9, dtype=np.int32)
    for d in (3, 2, 1):
        q = np.zeros((FH, FW), dtype=bool)
        for dx, dy in ((d, 0), (-d, 0), (0, d), (0, -d)):
            q |= _viz(cal, dx, dy)[P:, P:]
        perto[q] = d

    yy, xx = np.mgrid[0:FH, 0:FW]
    X, Y = (xx + OX).astype(np.float64), (yy + OY).astype(np.float64)
    Xi, Yi = xx + OX, yy + OY
    dist = np.minimum(xx, yy).astype(np.float64)
    longe = np.clip((dist - 40) / 40.0, 0, 1)           # 0 = valores da cidade (costura) .. 1 = floresta
    # --- relva: fórmula de terreno.py (mesmas seeds) → índice 0..5 da rampa da cidade
    v = 0.55 * suave(X, Y, 22, 1) + 0.30 * suave(X, Y, 9, 2) + 0.15 * suave(X, Y, 3, 3)
    v = v + (h(Xi, Yi, 4) - 0.5) * (0.10 - 0.06 * longe)
    v = v + np.where(((Xi + Yi) % 2 == 0) & (v > 0.45) & (v < 0.55), 0.05 * (1 - longe), 0.0)
    i = np.clip((v * 6).astype(np.int32), 0, 5)
    i = np.where(perto == 1, 0, np.where(perto == 2, np.minimum(i, 1), np.where(perto == 3, np.minimum(i, 2), i)))
    # escurecimento para o interior: desce até 3 tons na rampa estendida (FLORESTA + RELVA),
    # por manchas (ruído largo quantizado) e não por gradiente
    rampa = np.array(FLORESTA + RELVA, dtype=np.uint8)
    desce = np.clip(dist / 150.0, 0, 1) * 3.4 + (suave(X, Y, 34, 31) - 0.5) * 1.6
    desce = np.clip(np.floor(desce), 0, 3).astype(np.int32)
    idx = i + 3 - desce
    out = rampa[idx]

    # --- trilho de terra (só dentro da máscara): manchas largas de 3 tons próximos, margem escura interrompida
    # `lado` = distância ao centro do trilho nessa linha: seguir X - centro alonga as manchas no sentido do caminho
    centro = np.array([np.nonzero(l)[0].mean() if l.any() else np.nan for l in trilho])
    ys = np.arange(FH)
    centro = np.interp(ys, ys[~np.isnan(centro)], centro[~np.isnan(centro)])
    centro = np.convolve(np.pad(centro, 12, mode='edge'), np.ones(25) / 25, mode='valid')
    lado = xx - centro[:, None] + 2000
    tv = 0.72 * suave(lado, Y / 2.2, 9, 41) + 0.28 * suave(lado, Y / 1.4, 3.5, 42) + (h(Xi, Yi, 43) - 0.5) * 0.07
    ti = 1 + (tv > 0.36).astype(np.int32) + (tv > 0.62)     # 1..3 (0 = margem)
    relva = ~trilho
    borda = trilho & (_viz(relva, 1, 0) | _viz(relva, -1, 0) | _viz(relva, 0, 1) | _viz(relva, 0, -1))
    ti = np.where(borda & (suave(X, Y, 4, 47) < 0.62), 0, ti)
    out[trilho] = np.array(TERRA, dtype=np.uint8)[ti[trilho]]
    # seixos de 2-3 px (luz em cima, sombra em baixo), longe da margem
    dentro = trilho.copy()
    for dx, dy in ((3, 0), (-3, 0), (0, 3), (0, -3)):
        dentro &= _viz(trilho, dx, dy)
    seixo = dentro & (h(Xi, Yi, 44) < 0.0011)
    largo = seixo & (h(Xi, Yi, 45) > 0.5)
    corpo = seixo | _viz(seixo, -1, 0) | _viz(largo, -2, 0)
    out[_viz(corpo, 0, -1)] = SEIXO[0]
    out[corpo] = SEIXO[1]
    out[seixo] = SEIXO[2]
    # tufos da margem: lâminas de relva que invadem o trilho 1-3 px (não alteram a máscara)
    pe = borda & (h(Xi, Yi, 48) < 0.13)
    alcance = 1 + (h(Xi, Yi, 49) * 3).astype(np.int32)
    for sx, sy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        lado = pe & _viz(relva, -sx, -sy)               # a relva está atrás; cresce para dentro
        for k in range(3):
            m = _viz(lado & (alcance > k), -sx * k, -sy * k) & trilho
            out[m] = rampa[2 + k]

    # --- tufos (só na relva): na costura como na cidade, mais raros para dentro
    r = h(Xi, Yi, 21)
    dens_cidade = np.where(desce >= 2, 0.055, np.where(desce == 1, 0.040, 0.030))
    dens_mata = np.where(desce >= 2, 0.030, np.where(desce == 1, 0.022, 0.018))
    dens = dens_cidade * (1 - longe) + dens_mata * longe
    miolo = (xx >= 2) & (yy >= 2) & (xx < FW - 2) & (yy < FH - 2)
    tufo = relva & (r < dens) & miolo
    lean = np.where(h(Xi, Yi, 22) < 0.5, -1, 1)
    alto = h(Xi, Yi, 23) > 0.5

    def na_relva(y, x):
        return relva[np.clip(y, 0, FH - 1), np.clip(x, 0, FW - 1)]

    # pé escuro, lâmina média, ponta clara (cores relativas ao tom local: emenda com a cidade);
    # para dentro a ponta perde um tom, para não virar ruído
    ty, tx = np.nonzero(tufo)
    bi, ln = idx[ty, tx], lean[ty, tx]
    suav = (longe[ty, tx] >= 0.5).astype(np.int32)
    for dx, dy, cor in ((0, 0, rampa[np.maximum(bi - 2 + suav, 0)]), (ln, -1, rampa[np.minimum(bi + 2 - suav, 8)]),
                        (ln, -2, rampa[np.minimum(bi + 3 - suav, 8)])):
        a, b = ty + dy, tx + dx
        ok = na_relva(a, b)
        out[a[ok], b[ok]] = cor[ok]
    a, b = ty - 2, tx
    ok = alto[ty, tx] & na_relva(a, b)
    out[a[ok], b[ok]] = rampa[np.minimum(bi[ok] + 2 - suav[ok], 8)]

    # --- capim: grupos de 2-3 traços inclinados de 1×4-5 px, como no original
    gy, gx = np.nonzero(relva & (h(Xi, Yi, 51) < 0.0024 * longe))
    n = 2 + (h(gx + OX, gy + OY, 52) > 0.5)
    for j in range(3):
        for k in range(5):
            comp = 4 + (h(gx + OX, gy + OY, 53 + j) > 0.5)
            y = gy - k + (j == 1) * 2
            x = gx + j * 4 + (k + 1) // 2
            ok = (j < n) & (k < comp) & (y >= 0) & (x < FW) & (y < FH) & na_relva(y, x)
            out[y[ok], x[ok]] = CAPIM[0] if k < 2 else CAPIM[1]

    # --- flores: as da cidade só na costura; na floresta, raras e em cruz de 3×3
    flor = relva & (r >= dens) & (r < dens + 0.0008 * (1 - longe) ** 2) & (yy < FH - 1)
    fy, fx = np.nonzero(flor)
    out[fy, fx] = FLOR_CIDADE
    inteira = miolo & relva
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        inteira &= _viz(relva, dx, dy)
    cruz = inteira & (longe >= 0.5) & (h(Xi, Yi, 25) < 0.00016)
    for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
        out[_viz(cruz, dx, dy)] = FLOR_MATA
    folha_seca = inteira & (desce >= 2) & (h(Xi, Yi, 26) < 0.0004)
    out[folha_seca | _viz(folha_seca, -1, 0) & relva] = FOLHA_SECA

    alfa = np.full((FH, FW, 1), 255, dtype=np.uint8)
    return np.concatenate([out, alfa], axis=2), trilho


# =========================================================================== saída para gerar.py
def gerar_cenario():
    """{caminho relativo a client/assets/procedural → array RGBA uint8}."""
    from . import arvores               # aqui para não haver importação circular (arvores usa Caixa e h)
    chao, _ = chao_floresta()
    return {
        'visual110/decor_reference_strip.png': tira_decoracao(),
        'visual063/forest_ground.png': chao,
        **arvores.gerar_arvores(),
    }

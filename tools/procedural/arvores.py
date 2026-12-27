"""As 4 árvores do cenário (visual110/tree_*.png), no mesmo estilo dos arbustos de cenario.py.

O jogo estica sempre a textura para 82×94 px com filtro Nearest (main.gd _draw_tree; expedições ~74×98).
Cada árvore é desenhada numa grelha LÓGICA (≤ 82×94, 1 célula ≈ 1 px de ecrã) e só depois ampliada por
Nearest para o tamanho exato do original: com a câmara inteira o jogo recupera a grelha.

Estilo (docs/CENARIO_PLANO.md 3.3): a copa é feita de cachos e cada cacho de FOLHAS soltas em leque. O tom é
da folha inteira — andar do cacho + posição (cima-esquerda mais clara) + hash —, nunca de uma normal ou de
um gradiente. Contorno exterior de 1 px, alfa 0/255, sem sombra no chão. A base assenta na última linha.
"""
import numpy as np

from . import raster as R
from .cenario import Caixa, _viz, h, suave

TW, TH = 82, 94
# nome → (largura, altura) do original que substitui
TAMANHOS = {'oak': (100, 105), 'autumn': (87, 110), 'blossom': (89, 110), 'pine': (74, 110)}

# rampas (escuro → claro), a partir das cores dominantes medidas nos originais
CARVALHO = [(32, 54, 42), (48, 78, 48), (72, 106, 54), (104, 140, 58), (146, 178, 62), (194, 214, 72), (226, 238, 92)]
OUTONO = [(100, 50, 34), (150, 78, 40), (190, 104, 44), (224, 136, 50), (243, 168, 58), (252, 200, 74), (254, 230, 118)]
CEREJA = [(112, 34, 74), (172, 60, 112), (216, 90, 144), (240, 126, 172), (251, 166, 199), (254, 204, 222), (255, 236, 242)]
PINHO = [(30, 44, 50), (44, 68, 66), (60, 92, 76), (82, 120, 86), (114, 152, 90), (156, 190, 102), (198, 222, 120)]
CASCA = [(54, 34, 34), (94, 58, 46), (136, 88, 56), (182, 126, 72), (226, 176, 104)]
CASCA_CEREJA = [(54, 28, 38), (92, 50, 54), (130, 78, 74), (168, 110, 96), (204, 150, 126)]
MUSGO = [(92, 92, 40), (140, 138, 52), (186, 178, 72)]
CONTORNO = {'oak': (26, 28, 26), 'autumn': (48, 26, 26), 'blossom': (52, 20, 38), 'pine': (20, 24, 32)}


def _hs(i, k, s):
    return float(h(i, k, s)) - 0.5


def folha(c, px, py, ang, comp, larg, b, rampa, bico=0.7):
    """Folha com a ponta em (px, py) a apontar para `ang`: separação escura, corpo, metade de baixo mais
    escura e ponta clara. `bico` maior = ponta mais aguçada."""
    ca, sa = np.cos(ang), np.sin(ang)
    u = ((c.X - px) * ca + (c.Y - py) * sa) / comp + 1.0
    v = -(c.X - px) * sa + (c.Y - py) * ca
    q = np.clip(u, 0, 1)
    meia = larg / 2 * np.where(q < 0.55, 0.55 + 0.82 * q, ((1 - q) / 0.45) ** bico)
    n = len(rampa) - 1
    b = min(n, max(0, b))
    c.pintar((u > 0) & (u <= 1 + 0.6 / comp) & (np.abs(v) <= meia + 0.6), rampa[max(0, b - 2)])
    m = (u > 0) & (u <= 1) & (np.abs(v) <= meia)
    baixo = (v if sa > ca else -v) < -0.35          # metade oposta à luz (cima-esquerda)
    c.pintar(m, rampa[b])
    c.pintar(m & baixo, rampa[max(0, b - 1)])
    c.pintar(m & (u > 0.45) & (u < 0.92) & ~baixo, rampa[min(n, b + 1)])


def florinha(c, x, y, b, rampa):
    """Flor aberta de 5×5 px: quatro pétalas claras recortadas; rebordo um tom abaixo."""
    dx, dy = np.floor(c.X) - round(x), np.floor(c.Y) - round(y)
    op = c.img[..., 3] > 0
    c.pintar(op & (np.abs(dx) + np.abs(dy) <= 3) & (np.maximum(np.abs(dx), np.abs(dy)) <= 2), rampa[max(0, b - 1)])
    c.pintar(op & (np.minimum(np.abs(dx), np.abs(dy)) <= 0) & (np.maximum(np.abs(dx), np.abs(dy)) <= 2), rampa[b])
    c.pintar(op & (np.abs(dx) <= 1) & (np.abs(dy) <= 1), rampa[b])
    c.pintar(op & (dx <= 0) & (dy <= 0) & (dx + dy >= -2), rampa[min(len(rampa) - 1, b + 1)])


def cacho(c, cx, cy, rx, ry, tom, sem, rampa, comp=8.4, larg=5.6, bico=0.5, aneis=(-0.5, 0.35, 1.1), lado=1.0, acaso=0.9):
    """Leque de folhas de fora para dentro. O centro do leque fica acima do meio do cacho, por isso as
    folhas da frente pendem; as de cima e da esquerda sobem um tom, as de baixo descem."""
    sombra = R.sd_elipse(c.X, c.Y, cx + 0.6, cy + 2.6, rx, ry) <= 0           # separa do cacho de trás
    c.pintar(sombra & (c.img[..., 3] > 0), rampa[max(0, tom - 3)])
    c.pintar(R.sd_elipse(c.X, c.Y, cx, cy, rx * 0.8, ry * 0.8) <= 0, rampa[max(0, tom - 2)])
    for k, f in enumerate((1.0, 0.66, 0.30)):
        n = max(4, int(round(2 * np.pi * f * (rx + ry) / 2 / (larg * 0.95))))
        folhas = []
        for i in range(n):
            j1, j2, j3 = (_hs(i, k, sem + s) for s in (0, 1, 2))
            a = 2 * np.pi * (i + 0.5 * (k % 2) + 0.45 * j1) / n
            co, se = np.cos(a), np.sin(a)
            e = f * (1 + 0.24 * j2)
            x, y = cx + rx * e * co, cy - (1 - f) * ry * 0.30 + ry * e * se
            luz = lado * (-0.45 * co - 0.9 * se) + acaso * j3 + aneis[k]
            folhas.append((y, x, np.arctan2(se * 0.9 + 0.30, co), comp * (1 + 0.25 * j3), tom + int(np.round(luz))))
        for y, x, a, co, b in sorted(folhas):
            folha(c, x, y, a, co, larg, b, rampa, bico)


def tronco(c, cx, topo, meia, ramos, raizes, rampa, sem, musgo=(), chao=93.0):
    """Tronco: silhueta por SDF limiarizada e estrias verticais de casca em bandas duras."""
    X, Y = c.X, c.Y
    t = np.clip((Y - topo) / (chao - topo), 0, 1)
    meia_y = meia * np.interp(t, [0, 0.35, 0.6, 0.8, 1], [0.72, 0.9, 1.0, 1.12, 1.45])
    corpo = (np.abs(X - cx) <= meia_y) & (Y >= topo) & (Y <= chao)
    for pts, r0, r1 in ramos:
        m = R.sd_traco(X, Y, pts, r0, r1) <= 0
        c.pintar(m, rampa[1])
        c.pintar(m & ~_viz(m, 0, -1), rampa[2])
        c.pintar(m & ~_viz(m, 0, 1), rampa[0])
    # raízes: dedos curtos, cada um com luz em cima e sombra em baixo
    for pts, r0, r1, b in raizes:
        m = (R.sd_traco(X, Y, pts, r0, r1) <= 0) & (Y <= chao)
        c.pintar((R.sd_traco(X, Y, pts, r0 + 0.8, r1 + 0.8) <= 0) & (c.img[..., 3] > 0) & (Y <= chao), rampa[0])
        c.pintar(m, rampa[b])
        c.pintar(m & (~_viz(m, 0, -1) | ~_viz(m, 0, -2)), rampa[min(4, b + 1)])
        c.pintar(m & ~_viz(m, 0, 1), rampa[max(0, b - 1)])
    # estrias: o tom é da estria (por x torto), descendo para a direita
    s = (X - cx) / meia_y + 0.28 * (suave(X, Y, 7.0, sem) - 0.5)
    estria = suave(X * 2.4, Y * 0.42, 5.0, sem + 1)
    niv = np.interp(s, [-1, -0.7, -0.3, 0.15, 0.6, 1], [1.2, 2.1, 3.0, 2.6, 1.6, 0.7]) + (estria - 0.5) * 4.4 - 2.0 * np.clip((0.45 - t) / 0.25, 0, 1)
    niv = np.clip(np.round(niv), 0, 4).astype(int)
    for b in range(5):
        c.pintar(corpo & (niv == b), rampa[b])
    for i in range(7):                     # fendas e fios de luz: traços verticais tortos de 6-12 px
        x0 = cx + meia * (-0.72 + 0.24 * i) + 1.2 * _hs(i, 1, sem)
        y0 = topo + (chao - topo) * (0.40 + 0.38 * float(h(i, 2, sem)))
        alt = 7 + 9 * float(h(i, 3, sem))
        m = (np.abs(X - x0 - 1.4 * (suave(Y, Y * 0, 5.0, sem + 9 + i) - 0.5)) < 0.62) & (Y > y0) & (Y < y0 + alt) & corpo
        c.pintar(m, rampa[(1, 4, 1, 4, 0, 3, 0)[i]])
    for x, y, rx, ry in musgo:
        d = R.sd_elipse(X, Y, x, y, rx, ry) + 1.6 * (suave(X, Y, 2.5, sem + 2) - 0.5)
        m = (d <= 0) & (c.img[..., 3] > 0)
        c.pintar(m, MUSGO[1])
        c.pintar(m & (Y < y - 0.2) & (X < x + rx * 0.4), MUSGO[2])
        c.pintar(m & ~_viz(m, 0, 1), MUSGO[0])


def _acabar(c, nome):
    """Contorno exterior de 1 px (vizinhança de 4) e ampliação Nearest para o tamanho do original."""
    op = c.img[..., 3] > 0
    viz = sum(_viz(op, dx, dy).astype(int) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
    c.pintar(~op & (viz > 0), CONTORNO[nome])
    W, H = TAMANHOS[nome]
    a, w = c.img.shape[:2]
    return c.img[(np.arange(H) * 2 + 1) * a // (2 * H)][:, (np.arange(W) * 2 + 1) * w // (2 * W)]


def saia(c, cx, y0, y1, w, tom, sem):
    """Andar do pinheiro: ramos descaídos em dentes, do ápice (cx, y0) para um arco em y1 (pontas dos lados
    um pouco mais altas). Dois planos: franja escura atrás, ramos claros e mais curtos à frente."""
    X, Y = c.X, c.Y
    cone = R.sd_poligono(X, Y, [(cx, y0), (cx + w * 0.80, y1 - 4), (cx, y1 - 2), (cx - w * 0.80, y1 - 4)]) <= 0
    c.pintar(cone, PINHO[1])
    c.pintar(cone & (Y < y0 + 0.62 * (y1 - y0)) & (Y > y0 + 6), PINHO[0])
    for plano, (f, larg, comp, dt) in enumerate(((1.0, 6.0, 13.0, -2), (0.86, 6.4, 17.0, 0), (0.50, 5.6, 16.0, 2))):
        n = max(2, int(round(2 * w * f / (5.2 if plano == 0 else 7.4))))
        ramos = []
        for i in range(n):
            u = 2 * (i + 0.5) / n - 1 + 0.10 * _hs(i, plano, sem)
            x = cx + w * f * u + (5.0 * _hs(plano, 9, sem) if plano else 0)      # andares desencontrados
            y = y0 + (y1 - y0) * (0.94, 1.0, 0.94)[plano] - 2.6 * abs(u) ** 1.5 + 2.4 * _hs(i, plano, sem + 1)
            ang = np.arctan2(1.0, 1.5 * u)
            b = tom + dt + int(np.round(0.2 - 0.6 * u + 1.2 * _hs(i, plano, sem + 2)))
            ramos.append((-abs(u), x, y, ang, comp * min(1.0, 0.42 + w / 45), larg, b))
        for _, x, y, ang, co, la, b in sorted(ramos):
            folha(c, x, y, ang, co, la, b, PINHO, 0.8)


def carvalho():
    """Copa larga e pesada em andares, tronco grosso com forquilha e raízes com musgo."""
    c = Caixa(TW, TW, TH, TH)

    def f(x, y, rx, ry, tom, s):
        cacho(c, x, y, rx, ry, tom, s, CARVALHO)
    f(43, 51, 16, 8, 1, 301)
    tronco(c, 43.4, 52, 6.8, [([(40, 76), (32, 67), (26, 59)], 3.2, 2.2), ([(47, 76), (56, 67), (61, 59)], 3.2, 2.2)],
           [([(39, 84), (33, 88), (28.5, 90)], 3.8, 2.4, 2), ([(48, 84), (54, 88), (58.5, 89.8)], 3.8, 2.4, 1),
            ([(45, 86), (48, 91)], 3.0, 2.4, 2), ([(42, 86), (40, 91)], 3.4, 2.8, 3)], CASCA, 61,
           [(31, 87.6, 4.2, 2.4), (56, 87.6, 3.8, 2.2), (39.6, 89.8, 2.8, 1.8)])
    f(20, 58, 9, 6.5, 2, 302)
    f(67, 58, 9, 6.5, 1, 303)
    for x, y, a, b in ((37.5, 61.5, 1.9, 2), (49.5, 62, 1.2, 1), (43.5, 63.5, 1.5, 2)):       # folhas sobre a junção
        folha(c, x, y, a, 8.4, 5.6, b, CARVALHO, 0.5)
    f(12.5, 48, 8, 7.5, 2, 304)
    f(71, 47, 7.5, 8, 1, 305)
    f(43, 46, 12, 8, 2, 312)
    f(21, 26, 12, 8.5, 3, 306)
    f(64, 27, 12.5, 9, 2, 307)
    f(43, 13, 16, 8.5, 4, 308)
    f(62, 42, 14, 9, 3, 309)
    f(24, 42, 14.5, 9, 4, 310)
    f(43, 28, 16, 9.5, 4, 311)
    return _acabar(c, 'oak')


def outono():
    """Copa em cúpula mais baixa, folhas pontiagudas, tufos soltos por baixo e tronco esguio."""
    c = Caixa(TW, TW, TH, TH)

    def f(x, y, rx, ry, tom, s):
        cacho(c, x, y, rx, ry, tom, s, OUTONO, comp=8.8, larg=5.4, bico=0.95)
    f(39, 52, 13, 6, 1, 401)
    tronco(c, 39, 50, 5.2, [([(36, 73), (28, 65), (23, 56)], 2.6, 1.8), ([(42, 73), (50, 65), (55, 56)], 2.6, 1.8)],
           [([(35, 85), (30, 89), (24.5, 90.6)], 3.2, 2.0, 2), ([(43, 85), (48, 89), (53.5, 90.9)], 3.2, 2.0, 1),
            ([(39, 86), (38, 91)], 3.0, 2.6, 3)], CASCA, 71, [(29, 88.4, 3.2, 1.8), (38, 90, 3.0, 1.8)])
    f(20, 61, 8, 5.5, 2, 402)
    f(59, 61, 8, 5.5, 2, 403)
    f(38, 46, 13, 8, 3, 404)
    f(18, 30, 11.5, 8.5, 3, 405)
    f(61, 30, 11.5, 8.5, 3, 406)
    f(40, 19, 17, 8.5, 4, 407)
    f(17, 45, 14, 8.5, 4, 408)
    f(61, 45, 14.5, 8.5, 4, 409)
    f(39, 32, 17, 9.5, 4, 410)
    return _acabar(c, 'autumn')


def cerejeira():
    """Muitos cachos pequenos e redondos de flor, com vãos onde se veem os ramos."""
    c = Caixa(TW, TW, TH, TH)

    def f(x, y, rx, ry, tom, s):
        # pétalas curtas e largas com tons misturados ao acaso (sem centro claro: não pode parecer uma bola)
        cacho(c, x, y, rx, ry, tom, s, CEREJA, comp=6.0, larg=5.0, bico=0.4, aneis=(-0.4, 0.4, 0.5), lado=0.9, acaso=0.9)
        for i in range(int(rx * ry / 20)):
            a, r = 2 * np.pi * float(h(i, 5, s)), 0.25 + 0.55 * float(h(i, 6, s))
            florinha(c, x + rx * r * np.cos(a), y - 0.8 + ry * r * np.sin(a), min(5, tom + 1 + (np.sin(a) < 0)), CEREJA)
    f(38, 47, 9, 6, 1, 501)
    tronco(c, 39, 44, 5.0, [([(36, 73), (28, 66), (18, 58)], 2.6, 1.6), ([(42, 72), (50, 65), (60, 57)], 2.6, 1.6),
                            ([(41, 58), (49, 48), (54, 40)], 2.4, 1.6), ([(37, 58), (29, 48), (24, 40)], 2.4, 1.6)],
           [([(35, 85), (30, 89), (24.5, 90.9)], 3.0, 1.9, 2), ([(43, 85), (48, 89), (53.5, 90.9)], 3.0, 1.9, 1),
            ([(39, 86), (41, 91)], 3.0, 2.4, 2)], CASCA_CEREJA, 81)
    f(9.5, 56, 6.5, 6, 2, 502)
    f(19, 59, 9, 7, 3, 514)
    f(68, 55, 6.5, 6, 2, 503)
    f(58, 58, 9.5, 7, 3, 515)
    f(9.5, 34, 7.5, 9, 2, 504)
    f(70, 37, 7, 10, 2, 505)
    f(40, 30, 16, 12, 2, 516)
    f(20, 19, 10.5, 9, 3, 506)
    f(56, 18, 10.5, 9, 3, 507)
    f(38, 12, 12.5, 8.5, 3, 508)
    f(21, 45, 11.5, 8.5, 3, 509)
    f(40, 45, 10, 8.5, 3, 510)
    f(58, 40, 11.5, 10, 3, 511)
    f(23, 31, 12, 9.5, 3, 512)
    f(44, 27, 12.5, 9.5, 3, 513)
    return _acabar(c, 'blossom')


def pinheiro():
    """Cinco saias de ramos descaídos; a textura nativa tem 74 px de largura, por isso a grelha também."""
    c = Caixa(TAMANHOS['pine'][0], TW, TH, TH)
    cx = 42.0
    tronco(c, cx, 70, 5.8, [], [([(38, 87), (33, 90), (29, 91)], 3.0, 1.9, 2), ([(46, 87), (51, 90), (55, 90.8)], 3.0, 1.9, 1),
                                ([(42, 87), (41.6, 91)], 3.2, 2.6, 3)], CASCA, 91)
    for y0, y1, w, s in ((47, 78, 37, 605), (35, 63, 31, 604), (24, 48, 25, 603), (13, 34, 18.5, 602), (3, 20, 12.5, 601)):
        saia(c, cx, y0, y1, w, 3, s)
    folha(c, cx, 2.5, -np.pi / 2, 9, 4.4, 4, PINHO, 1.0)
    return _acabar(c, 'pine')


def gerar_arvores():
    return {'visual110/tree_%s.png' % n: f() for n, f in (('oak', carvalho), ('autumn', outono),
                                                          ('blossom', cerejeira), ('pine', pinheiro))}

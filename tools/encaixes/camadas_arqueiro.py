"""Separa a arte pintada do arqueiro (hero_archer.png) em corpo, aljava e arco.

Módulo usado por trajes_arqueiro_mago.py. As máscaras são polígonos medidos à mão em cada uma das
16 células de 96x112 (linhas: frente, costas, esquerda, direita; colunas: repouso e 3 de marcha).
Invariante (conferida por trajes_arqueiro_mago.py): corpo, aljava e arco sobrepostos por esta ordem
reproduzem a arte limpa píxel a píxel; por isso a ordem de desenho é a mesma nas quatro direções.
"""
from PIL import Image

from limpar_fundo import limpar

W, H = 96, 112
VIZ4 = ((1, 0), (-1, 0), (0, 1), (0, -1))

ARCO = [
    [   # frente: arco à direita do ecrã; a ponta de baixo reaparece atrás da capa no quadro 0
        [[(69, 25), (82, 25), (82, 68), (77, 70), (76, 75), (70, 80), (69, 79), (69, 75), (70, 73), (71, 70), (70, 67),
          (71, 62), (72, 57), (73, 50), (72, 45), (69, 41), (67, 44), (67, 40), (69, 37)],
         [(65, 80), (68, 80), (69, 90), (68, 97.5), (63, 97.5), (63, 92), (65, 90)]],
        [[(66, 27), (76, 27), (80, 45), (80, 67), (76, 70), (75, 76), (72, 77), (66, 82), (60, 85), (58, 84), (59, 82),
          (64, 79.5), (68, 76), (69, 73), (71, 69), (71, 67), (69, 66), (70, 63), (70, 58), (73, 57), (73, 50), (69, 42), (66, 40)]],
        [[(67, 29), (78, 29), (81, 48), (81, 67), (76, 69), (75, 76), (68, 81), (63, 86), (60, 89.5), (58, 89), (58, 85),
          (60, 84), (60, 82.5), (65, 79), (67, 78), (67.5, 75), (69, 73), (69.5, 67.5), (70, 66), (70, 60), (74, 57), (74, 50), (70, 43), (67, 39)]],
        [[(67, 26), (78, 26), (82, 48), (82, 67), (77, 69), (76, 76), (70, 80), (65, 84), (62, 89), (60, 89), (59, 85),
          (62, 82), (66, 79), (69, 76), (70, 73), (71, 68), (70, 66), (70, 60), (73, 57), (74, 50), (70, 43), (67, 38)]],
    ],
    [   # costas: arco à esquerda do ecrã
        [[(17, 25), (28, 25), (29.5, 29), (29.5, 41), (25, 41), (23, 46), (22, 55), (25, 61), (26, 64), (25, 67), (25, 69),
          (28, 73), (29.5, 77), (28, 81), (24, 79), (20, 73), (19, 68), (15, 67), (15, 60), (14, 50), (16, 42), (22, 34), (17, 31)]],
        [[(17, 25), (27, 25), (30, 33), (29.5, 40), (26, 41), (23, 46), (22, 55), (24, 58), (27, 59), (27, 62.5), (24, 63),
          (24, 67), (27, 71), (28, 76), (25, 77), (21, 73), (19, 66), (14, 63), (14, 50), (17, 40), (23, 33), (17, 31)]],
        [[(17, 24), (27, 24), (28, 33), (31, 40), (29.5, 44), (26, 41), (22, 46), (22, 54), (26, 55), (28, 58.5), (27.5, 62),
          (24, 63), (27, 67), (26, 70), (28, 74), (28, 77), (25, 77), (20, 72), (18, 65), (14, 63), (14, 45), (18, 36), (23, 32), (17, 31)]],
        [[(17, 24), (27, 24), (28, 33), (31, 38), (30, 42.5), (26, 41), (22, 46), (22, 54), (25, 58), (28, 59), (28, 62),
          (25, 63), (25, 67), (28, 73), (29, 77), (26, 79), (21, 73), (18, 66), (15, 64), (14, 45), (18, 36), (23, 32), (17, 31)]],
    ],
    [   # esquerda: arco à frente do corpo, punho na mão de trás
        [[(17, 35), (29, 35), (29, 46), (26, 55), (28, 61), (31, 65), (31, 68), (30, 70), (31, 72.5), (25, 72.5), (25, 66),
          (19, 61), (19, 48), (23, 43), (17, 43)]],
        [[(16, 34), (28, 34), (28.5, 46), (25, 54), (26, 60), (29, 63), (31, 66), (30, 72.5), (24, 73), (24, 66), (17, 61),
          (17, 50), (21, 44), (16, 43)]],
        [[(16, 35), (29, 35), (29, 47), (26, 55), (28, 60), (31, 63), (31, 71), (28, 72.5), (26, 72), (25, 66), (20, 61),
          (20, 48), (24, 44), (16, 42)]],
        [[(16, 36), (27, 36), (28, 46), (25, 55), (27, 60), (31, 64), (32, 68), (31, 73), (26, 73.5), (25, 68), (20, 62),
          (20, 48), (23, 45), (16, 44)]],
    ],
    [   # direita
        [[(67, 35), (80, 35), (80, 43), (75, 44), (76, 60), (72, 66), (69, 67), (69, 73), (64, 73), (64, 65), (65, 61),
          (69, 60), (71, 56), (70, 48), (67, 45)]],
        [[(67, 36), (80, 36), (80, 44), (74, 45), (76, 50), (76, 62), (72, 66), (68, 67), (68, 73), (63.5, 73), (63.5, 66),
          (64, 62), (68, 60), (71, 57), (71, 49), (67, 47)]],
        [[(68, 36), (81, 36), (81, 44), (75, 45), (77, 50), (77, 62), (73, 67), (68, 68), (68, 73), (63, 73), (63, 69),
          (64, 64), (67, 60), (71, 58), (70, 47), (68, 46)]],
        [[(69, 36), (81, 36), (81, 44), (75, 45), (77, 50), (77, 62), (73, 67), (70, 68), (70, 74), (64, 74), (64, 68),
          (65, 64), (69, 60), (71, 57), (70, 47), (68, 47)]],
    ],
]

ALJAVA = [
    [
        [[(13, 22), (29, 22), (31, 28), (32, 30), (33, 33), (32, 36), (30, 38), (28, 40), (27, 43), (26, 49.5), (20, 49.5), (20, 40), (13, 37)]],
        [[(15, 19), (30, 19), (31.5, 27), (32, 32), (33, 36), (30, 38), (28, 41), (26.5, 46.5), (21, 46), (21, 38), (15, 32)]],
        [[(15, 16), (29, 16), (32, 22), (33, 31), (33, 35), (30, 37), (28, 40), (26.5, 45), (23, 44), (23, 35), (15, 28)]],
        [[(15, 16), (29, 16), (32, 21), (32.5, 29), (33, 33), (32, 36), (29, 38), (27, 41), (26, 45), (23, 44), (23, 35), (15, 28)]],
    ],
    [
        [[(64, 28), (67, 22), (79, 24), (82, 31), (78, 38), (73, 41), (73, 47), (66, 50), (62, 54), (59, 58), (53, 65), (51, 69),
          (47, 70), (44, 67), (45, 61), (49, 55), (53, 48), (57, 43), (58, 38), (61, 33), (64, 32)]],
        [[(62, 27), (66, 20), (78, 21), (81, 30), (76, 37), (72, 40), (71, 46), (67, 48), (62, 54), (57, 59), (53, 64), (51, 66.5),
          (46, 67), (43, 64), (43, 61), (47, 54), (52, 47), (56, 43), (57, 38), (60, 33)]],
        [[(63, 29), (66, 21), (78, 21), (81, 30), (76, 36), (71, 39), (71, 46), (66, 48), (61, 53), (56, 59), (52, 64), (50, 66.5),
          (44, 67), (42, 64), (43, 59), (47, 53), (51, 47), (55, 43), (57, 38), (60, 34)]],
        [[(63, 27), (67, 20), (79, 21), (82, 30), (76, 37), (72, 39), (72, 46), (67, 48), (62, 54), (57, 60), (53, 65), (51, 67),
          (45, 67), (43, 64), (44, 60), (48, 54), (52, 47), (56, 43), (58, 38), (61, 33)]],
    ],
    [
        [[(60, 26), (66, 21), (77, 27), (76, 32), (70, 37), (69, 44), (67, 50), (64, 56), (61, 56.5), (60, 53), (58, 50), (56.5, 46),
          (56.5, 41), (58, 38), (59, 34)]],
        [[(61, 27), (66, 22), (79, 28), (78, 33), (71, 39), (70, 45), (67, 51), (65, 56), (62, 57), (60, 53), (58.5, 48), (57.5, 42),
          (58.5, 38), (60, 34)]],
        [[(61, 27), (66, 21), (79, 28), (78, 33), (71, 38), (70, 45), (67, 51), (65, 56), (62, 58), (60, 54), (58.5, 49), (58, 42),
          (59, 37), (61, 34)]],
        [[(62, 29), (67, 23), (80, 29), (79, 33), (72, 39), (71, 46), (68, 52), (66, 57), (63, 57), (61, 51), (59.5, 47), (59.5, 40),
          (60, 36), (62, 34)]],
    ],
    [
        [[(16, 28), (25, 21), (33, 29), (32.5, 34), (35.5, 35.5), (35.5, 46), (35, 48), (33, 52), (31, 56), (29, 56), (26, 47), (24, 40), (17, 33)]],
        [[(15, 28), (24, 21), (32, 29), (32, 34), (35.5, 36), (35.5, 46), (34, 50), (32, 55), (30, 57), (27, 50), (23, 43), (23, 40), (15, 33)]],
        [[(15, 28), (24, 21), (32, 29), (32, 34), (35.5, 36), (35.5, 46), (34, 50), (32, 55), (30, 57), (27, 50), (23, 43), (23, 40), (15, 33)]],
        [[(15, 28), (24, 21), (32, 29), (32, 34), (35.5, 36), (35.5, 46), (34, 50), (32, 55), (30, 57), (27, 50), (22, 43), (22, 40), (15, 33)]],
    ],
]
# Eixo do tronco de costas (x -> 2*eixo - x), para refazer a metade tapada pela aljava.
EIXO_COSTAS = [49.0, 49.0, 48.5, 50.0]
# Restos da corda do arco (direção, quadro, x0, y0, x1, y1): riscos soltos de 1 px, apagados antes de separar.
CORDA = [(0, 0, 66, 37, 69, 44), (0, 1, 65, 36, 67.5, 41), (1, 0, 27, 34, 30, 42), (1, 1, 27, 34, 30, 41),
         (1, 2, 27, 34, 29, 44), (1, 3, 27, 34, 30, 43)]
# Capa tapada pelo braço de baixo do arco, de frente: (quadro, polígono) preenchido com o verde escuro da capa.
CAPA_FRENTE = {0: [(63, 80), (70, 78), (70, 88), (66, 89), (63, 88)],
               1: [(62, 80), (68, 74), (71, 76), (71, 82), (66, 82), (62, 84)],
               3: [(62, 81), (69, 74), (71, 77), (71, 83), (67, 83), (62, 86)]}


def dentro(poli, x, y):
    x, y = x + 0.5, y + 0.5
    r = False
    j = len(poli) - 1
    for i in range(len(poli)):
        (xi, yi), (xj, yj) = poli[i], poli[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            r = not r
        j = i
    return r


def mascara(polis):
    return {(x, y) for y in range(H) for x in range(W) if any(dentro(p, x, y) for p in polis)}


def luz(p):
    return (p[0] * 30 + p[1] * 59 + p[2] * 11) / 100


def limpar_celulas(im):
    """Fundo branco, halo cinzento do recorte e salpicos soltos."""
    limpar(im)
    px = im.load()
    for _ in range(2):      # halo neutro que sobrou, encostado à transparência
        fora = []
        for y in range(im.height):
            for x in range(im.width):
                r, g, b, a = px[x, y]
                if a and max(r, g, b) - min(r, g, b) <= 14 and min(r, g, b) >= 95 and any(
                        0 <= x + i < im.width and 0 <= y + j < im.height and px[x + i, y + j][3] == 0 for i, j in VIZ4):
                    fora.append((x, y))
        for q in fora:
            px[q] = (0, 0, 0, 0)
    for y in range(im.height):   # fundo branco preso entre as pernas
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if a and y % H >= 76 and min(r, g, b) >= 205 and max(r, g, b) - min(r, g, b) <= 8 and sum(
                    luz(px[x + i, y]) for i in (-2, 2)) < 130:
                px[x, y] = (0, 0, 0, 0)
    for d in range(4):
        for f in range(4):
            for grupo in grupos(px, f * W, d * H, f * W + W, d * H + H):
                if len(grupo) < 14:
                    for q in grupo:
                        px[q] = (0, 0, 0, 0)
    for d, f, x0, y0, x1, y1 in CORDA:
        for y in range(y0, y1):
            for x in range(x0, int(x1)):
                if dentro(ARCO[d][f][0], x, y) and luz(px[f * W + x, d * H + y]) < 200:
                    px[f * W + x, d * H + y] = (0, 0, 0, 0)
    return im


def refazer_costas(corpo, tapado, f):
    """Costas sob a aljava: espelha a metade esquerda e fecha o centro com a cor do tecido vizinho."""
    px = corpo.load()
    eixo = EIXO_COSTAS[f]
    novos = {}
    for (x, y) in tapado:
        if y < 35:              # o capuz fica com o contorno próprio
            continue
        m = int(round(2 * eixo - x - 1))
        if 0 <= m < W and (m, y) not in tapado and px[m, y][3]:
            novos[x, y] = px[m, y]
    for q, c in novos.items():
        px[q] = c
    falta = {q for q in tapado if q not in novos and 40 <= q[0] <= 58 and 42 <= q[1] <= 71}
    for y in sorted({q[1] for q in falta}):
        xs = sorted(x for x, yy in falta if yy == y)
        # abaixo do cinto procura tecido (verde com luz); acima serve o vizinho imediato
        serve = (lambda p: p[3] and p[1] > p[0] and luz(p) > 45) if y >= 61 else (lambda p: p[3])
        a, b = xs[0] - 1, xs[-1] + 1
        while not serve(px[a, y]) and a > 30:
            a -= 1
        while not serve(px[b, y]) and b < 70:
            b += 1
        for x in xs:
            t = (x - a) / (b - a)
            s = 1.0 - (0.22 if x == int(eixo) and y >= 61 else 0.0)      # costura a meio
            px[x, y] = tuple(round((px[a, y][i] * (1 - t) + px[b, y][i] * t) * s) for i in range(3)) + (255,)


def contornar(corpo, tapado):
    """Fecha com contorno escuro a borda do corpo que a peça tapava (só dentro da máscara da peça)."""
    px = corpo.load()
    novos = [(x, y) for (x, y) in tapado if px[x, y][3] == 0 and any(
        0 <= x + i < W and 0 <= y + j < H and px[x + i, y + j][3] and luz(px[x + i, y + j]) > 38 for i, j in VIZ4)]
    for q in novos:
        px[q] = (14, 10, 10, 255)


def grupos(px, x0, y0, x1, y1):
    vistos, saida = set(), []
    for yy in range(y0, y1):
        for xx in range(x0, x1):
            if (xx, yy) in vistos or px[xx, yy][3] == 0:
                continue
            pilha, grupo = [(xx, yy)], []
            vistos.add((xx, yy))
            while pilha:
                x, y = pilha.pop()
                grupo.append((x, y))
                for i in (-1, 0, 1):
                    for j in (-1, 0, 1):
                        n = (x + i, y + j)
                        if x0 <= n[0] < x1 and y0 <= n[1] < y1 and n not in vistos and px[n][3]:
                            vistos.add(n)
                            pilha.append(n)
            saida.append(grupo)
    return sorted(saida, key=len, reverse=True)


def soltos(corpo, *pecas):
    """Lascas do contorno da peça que ficaram no corpo passam para a peça mais próxima."""
    px = corpo.load()
    for grupo in grupos(px, 0, 0, W, H)[1:]:
        def dist(m):
            return min(abs(x - a) + abs(y - b) for x, y in grupo[:6] for a, b in m)
        peca = min(pecas, key=lambda p: dist(p[1]))[0].load()
        for q in grupo:
            peca[q] = px[q]
            px[q] = (0, 0, 0, 0)


def separar(im):
    """Devolve (corpo, aljava, arco), folhas de 4x4 células, a partir da arte já limpa."""
    corpo, aljava, arco = (Image.new('RGBA', im.size, (0, 0, 0, 0)) for _ in range(3))
    for d in range(4):
        for f in range(4):
            cel = im.crop((f * W, d * H, f * W + W, d * H + H))
            c, q, b = cel.copy(), Image.new('RGBA', (W, H)), Image.new('RGBA', (W, H))
            pc, pq, pb = c.load(), q.load(), b.load()
            m_arco, m_alj = mascara(ARCO[d][f]), mascara(ALJAVA[d][f])
            for m, p in ((m_arco, pb), (m_alj - m_arco, pq)):
                for xy in m:
                    if pc[xy][3]:
                        p[xy] = pc[xy]
                        pc[xy] = (0, 0, 0, 0)
            if d == 1:
                refazer_costas(c, m_alj, f)
            if d == 0 and f in CAPA_FRENTE:
                capa = mascara([CAPA_FRENTE[f]])
                for (x, y) in capa & m_arco:
                    if pc[x, y][3] == 0:
                        borda = any((x + i, y + j) not in capa and pc[x + i, y + j][3] == 0 for i, j in VIZ4)
                        pc[x, y] = (12, 14, 12, 255) if borda else (26, 46 + (x + y) % 3 * 3, 30, 255)
            soltos(c, (q, m_alj), (b, m_arco))
            contornar(c, m_arco | m_alj)
            for folha, cam in ((corpo, c), (aljava, q), (arco, b)):
                folha.paste(cam, (f * W, d * H))
    return corpo, aljava, arco


def conferir(im, corpo, aljava, arco):
    """Píxeis em que as camadas empilhadas diferem da arte limpa (tem de dar 0)."""
    t = corpo.copy()
    t.alpha_composite(aljava)
    t.alpha_composite(arco)
    a, b = im.load(), t.load()
    return sum(1 for y in range(im.height) for x in range(im.width) if a[x, y][3] and a[x, y] != b[x, y])

"""Recupera a arte pintada do mago (hero_mage.png) e separa-a em corpo, punho e mapa de partes.

Módulo usado por trajes_arqueiro_mago.py. A hero_mage.png foi recortada como "cor para alfa" sobre
preto: contornos, mangas e botas ficaram transparentes e à volta sobra um anel cinzento. Aqui:
- a silhueta é o que fica dentro do anel; o RGB volta multiplicado pelo alfa (era arte sobre preto);
- as botas perderam-se em quase todas as células: entram as do arqueiro, na pose equivalente;
- a cabeça passa a ser a do corpo base (hero_unarmed_detailed.png), para o herói não mudar de rosto;
- o cajado pintado sai todo: cada cajado é desenhado a partir do seu ícone (cajados.py) entre os pontos HASTE;
- a frente aberta da túnica, a bainha de costas e o forro, que o recorte desfez, são redesenhados aqui.
O mapa de partes diz de onde veio cada píxel (TUNICA, FORRO, PERNAS, CABECA_P, MAO, JOIA, OURO), para
recolorir por peça e não por matiz.
Coordenadas medidas à mão na célula de 96x112 (linhas: frente, costas, esquerda, direita).
"""
import colorsys

from PIL import Image

from camadas_arqueiro import H, VIZ4, W, contornar, dentro, grupos, luz, mascara

CRISTAL = [
    [[(14, 30), (24, 17), (34, 30), (31, 38), (31, 43), (28, 48), (23, 48), (18, 42), (18, 38)],
     [(15, 30), (22, 16), (33, 28), (32, 35), (30, 43), (29, 48), (25, 48), (19, 42)],
     [(14.5, 29), (22, 15), (34, 27), (33, 34), (31, 43), (30, 48), (25.5, 48), (20, 42), (19, 36)],
     [(14, 28), (21, 15), (33, 27), (32, 34), (31, 42), (28.5, 46.5), (24.5, 46.5), (19, 41), (18, 36)]],
    [[(62.5, 28), (71, 14), (82, 28), (79, 38), (74, 42), (72, 45.5), (67.5, 45.5), (66, 40), (64, 37)],
     [(61.5, 28), (71, 14), (81, 26), (78, 37), (73, 42), (70, 45), (65.5, 45), (64.5, 40), (63, 35)],
     [(61, 27), (71, 14), (81, 26), (77, 38), (72, 43), (70, 45), (66, 45), (64, 39)],
     [(62, 28), (71, 14), (82, 27), (78, 38), (73, 42), (70, 45), (66, 45), (64.5, 39)]],
    [[(15.5, 31), (23, 21), (33, 31), (31, 38), (30, 46), (28, 48), (25, 48), (20, 41)],
     [(11.5, 30), (19, 19), (30, 30), (28, 40), (27, 48), (23, 48), (16, 39)],
     [(10.5, 30), (17, 19), (29, 30), (28, 38), (26, 47), (22, 47), (15, 39)],
     [(10.5, 29), (17, 18), (29, 29), (28, 38), (26, 46), (23, 46), (14, 37)]],
    [[(62, 33), (73, 21), (80, 32), (74, 43), (70, 48), (64.5, 48), (64, 40), (62.5, 38)],
     [(66, 33), (77, 20), (84, 32), (78, 42), (73, 47), (68, 47), (68, 40), (66, 38)],
     [(66.5, 32), (77, 18), (84.5, 30), (78, 41), (73, 46.5), (69, 46.5), (68.5, 40), (66.5, 37)],
     [(66, 32), (77, 19), (84, 31), (78, 42), (72, 47), (68.5, 47), (68, 40), (66, 37)]],
]
# Haste do cajado pintado, medida na arte (só para a apagar).
HASTE_ARTE = [
    [((26, 45), (29.5, 98)), ((27, 45), (33, 95)), ((27.5, 45), (34.7, 94)), ((26, 45), (33.5, 94))],
    [((69.7, 43), (69.5, 78)), ((67.7, 43), (66.5, 74)), ((67.5, 43), (65.5, 70)), ((68, 43), (66.5, 70))],
    [((27.5, 45), (36.5, 86)), ((25, 45), (33, 86)), ((24.5, 45), (34, 86)), ((25.5, 44), (34, 86))],
    [((66.7, 45), (60, 86)), ((70, 45), (62, 86)), ((71, 45), (62, 86)), ((70.7, 45), (62, 86))],
]
# Haste dos cajados novos: de perfil o topo fica à frente do rosto, sem o tapar.
HASTE = [
    [((26, 45), (29.5, 98)), ((27, 45), (33, 95)), ((27.5, 45), (34.7, 94)), ((26, 45), (33.5, 94))],
    [((69.7, 43), (69.5, 78)), ((67.7, 43), (66.5, 74)), ((67.5, 43), (65.5, 70)), ((68, 43), (66.5, 70))],
    [((24, 45), (37, 86)), ((20.5, 45), (34, 86)), ((20, 45), (33.5, 80)), ((20.5, 44), (34.5, 86))],
    [((70, 45), (59.5, 86)), ((74.5, 45), (61, 86)), ((75.5, 45), (62, 82)), ((75, 45), (61.5, 86))],
]
PUNHO = [
    [(22, 55, 32, 67), (23, 53, 33, 66), (24, 52, 35, 65), (24, 52, 34, 65)],
    [(66, 53, 74, 67), (64, 50, 71, 63), (64, 49, 71, 63), (63, 49, 71, 63)],
    [(27, 51, 36, 65), (23, 50, 34, 65), (23, 49, 33.5, 63), (23, 48, 33.5, 62)],
    [(59, 51, 69, 66), (61, 50, 72, 65), (62, 49, 73, 63), (62, 49, 72, 63)],
]
# Manga entre o punho da frente e a túnica (só de perfil; na arte ficou transparente).
MANGA_FRENTE = {(2, 0): [(33, 53), (41, 50), (42, 61), (34, 62)], (2, 1): [(31, 53), (39, 49), (40, 60), (32, 62)],
                (2, 2): [(31, 52), (38, 49), (39, 60), (31, 61)], (2, 3): [(31, 51), (38, 48), (39, 59), (31, 60)],
                (3, 0): [(54, 50), (62, 53), (61, 62), (53, 61)], (3, 1): [(57, 49), (65, 53), (64, 62), (56, 60)],
                (3, 2): [(58, 49), (65, 52), (65, 61), (57, 60)], (3, 3): [(57, 48), (65, 51), (65, 60), (56, 59)]}
# O que fica abaixo da bainha sai (botas perdidas) e entram as pernas do arqueiro.
BAINHA = [
    [[(10, 112), (10, 97), (34, 97), (34, 91.5), (42, 91.5), (42, 97), (60, 97), (60, 91.5), (68, 91.5), (70, 97), (86, 97), (86, 112)],
     [(10, 112), (10, 96), (36, 95), (37, 89.5), (66, 89.5), (70, 95), (86, 95), (86, 112)],
     [(10, 112), (10, 96), (42, 95), (43, 91.5), (64, 91.5), (70, 96), (86, 96), (86, 112)],
     [(10, 112), (10, 96), (42, 95), (43, 91.5), (66, 91.5), (70, 96), (86, 96), (86, 112)]],
    [[(5, 112), (5, 98), (26, 97), (28, 93), (36, 92.5), (40, 96), (44, 99), (49, 96), (53, 92.5), (62, 91), (65, 92), (73, 93), (80, 93), (80, 112)],
     [(5, 112), (5, 97), (20, 96), (25, 94), (28, 88), (36, 86), (44, 88.5), (52, 86), (57, 85), (62, 86), (64, 90), (75, 92), (75, 112)],
     [(5, 112), (5, 97), (27, 96), (34, 88), (40, 84), (46, 83), (52, 82), (64, 84), (66, 88), (75, 90), (75, 112)],
     [(5, 112), (5, 96), (30, 95), (36, 88), (45, 84), (50, 85), (56, 90), (60, 94), (66, 90), (68, 92), (80, 92), (80, 112)]],
    [[(5, 112), (5, 93), (33, 92.5), (42, 91), (44, 92), (52, 94), (63, 92.5), (65, 94), (68, 98), (76, 98), (90, 98), (90, 112)],
     [(5, 112), (5, 92), (30, 91.5), (38, 91), (40, 93.5), (47, 93), (48, 90), (52, 91), (56, 94.5), (60, 90), (63, 90), (66, 95), (70, 90), (92, 88), (92, 112)],
     [(5, 112), (5, 88), (27, 87.5), (38, 86), (43, 87), (46, 92), (48, 96.5), (52, 96), (58, 90), (68, 86), (72, 92), (76, 97), (92, 92), (92, 112)],
     [(5, 112), (5, 92), (28, 92), (33, 87), (36, 92), (50, 93), (54, 88), (60, 95.5), (66, 92), (74, 97), (80, 90), (92, 88), (92, 112)]],
    [[(3, 112), (3, 98), (20, 97), (31, 99), (33, 93), (36, 94), (49, 94), (51, 91.5), (63, 93.5), (90, 92), (90, 112)],
     [(3, 112), (3, 88), (20, 88), (27, 91), (30, 91), (33, 88), (40, 94), (46, 94), (49, 92), (50, 95), (58, 94), (58, 91), (68, 91), (90, 90), (90, 112)],
     [(3, 112), (3, 85), (16, 85), (24, 88), (33, 94), (40, 88), (47, 91), (50, 94), (58, 94), (60, 88), (70, 88), (90, 88), (90, 112)],
     [(3, 112), (3, 87), (18, 87), (24, 94), (28, 96), (34, 90), (40, 93), (47, 94), (53, 94), (56, 86), (60, 87), (68, 90), (90, 90), (90, 112)]],
]
# (quadro do arqueiro, dx, dy) e polígono das pernas nesse quadro do arqueiro.
PERNAS = [
    [(0, 2, 1), (1, -4, 1), (2, 1, 1), (3, 2, 1)],
    [(0, -4, 1), (1, -5, 1), (2, -3, 1), (3, -4, 1)],
    [(0, 3, 1), (2, 4, 1), (3, 2, 1), (1, 3, 1)],
    [(0, -1, 1), (2, -2, 1), (3, 0, 1), (1, -5, 1)],
]
PERNAS_ARQ = [
    [[(29, 80), (66, 80), (68, 112), (28, 112)], [(34, 78), (58, 78), (60, 112), (34, 112)],
     [(37, 78), (59, 78), (60, 112), (36, 112)], [(36, 78), (60, 78), (62, 112), (34, 112)]],
    [[(35, 84), (63, 84), (64, 96), (70, 97), (70, 112), (27, 112), (27, 97), (35, 96)], [(37, 78), (63, 80), (62, 112), (36, 112)],
     [(36, 78), (61, 80), (62, 112), (36, 112)], [(36, 78), (63, 80), (62, 112), (36, 112)]],
    [[(30, 87), (62, 87), (64, 112), (26, 112)], [(30, 87), (56, 86), (58, 112), (26, 112)],
     [(28, 87), (46, 86), (68, 85), (68, 112), (16, 112)], [(14, 80), (30, 80), (44, 86), (50, 88), (68, 88), (70, 112), (14, 112)]],
    [[(28, 87), (62, 87), (70, 95), (70, 112), (28, 112)], [(26, 84), (45, 84), (66, 87), (72, 112), (26, 112)],
     [(30, 84), (45, 84), (66, 87), (80, 95), (80, 112), (28, 112)], [(28, 88), (45, 84), (62, 84), (76, 82), (76, 112), (26, 112)]],
]
# Sombra por baixo da bainha, para a túnica não abrir um buraco até às pernas.
SOMBRA = [
    [[(36, 86), (68, 86), (66, 95), (37, 95)], [(38, 68), (57, 68), (69, 88), (58, 87), (40, 90)], [(41, 68), (59, 68), (72, 90), (60, 88), (43, 91)], [(43, 68), (59, 68), (72, 90), (62, 88), (45, 91)]],
    [[(30, 88), (60, 88), (56, 97), (32, 97)], [(30, 82), (60, 82), (58, 90), (32, 91)], [(30, 78), (62, 78), (60, 88), (32, 90)], [(32, 80), (62, 80), (58, 91), (33, 92)]],
    [[(36, 86), (64, 86), (62, 94), (38, 94)], [(38, 80), (68, 80), (62, 92), (46, 92)], [(36, 80), (70, 80), (64, 91), (44, 91)], [(36, 80), (62, 80), (60, 92), (44, 93)]],
    [[(34, 86), (58, 86), (56, 94), (34, 94)], [(30, 80), (62, 80), (56, 93), (34, 91)], [(30, 80), (62, 80), (56, 92), (36, 92)], [(32, 80), (62, 80), (56, 93), (36, 92)]],
]
# Forro da capa entre a ponta dela e a túnica, de frente (a haste passava por cima).
FORRO = [[(30, 62), (37, 62), (37, 89), (28, 90), (24.5, 85), (26, 76)], [(31, 62), (39, 62), (38, 90), (28, 90), (24.5, 85), (26, 75)],
         [(32, 62), (41, 62), (36, 89), (30, 91), (25, 86), (28, 74)], [(31, 62), (41, 62), (36, 89), (29, 91), (25, 86), (27, 74)]]
CABECA = [[(2, 0), (2, 0), (4, 0), (3, 0)], [(-3, -1), (-4, -1), (-5, -1), (-4, -1)],
          [(1, -1), (-2, -1), (-2, -1), (-2, -1)], [(0, -1), (2, -1), (2, -1), (1, -1)]]
CORTE_CABECA = 40
# Fundo preto que ficou preso entre o cajado e o corpo.
PRETO_PRESO = {(0, 1): [(27, 24), (36, 22), (42, 37), (36, 42), (32, 47), (31, 57), (26, 57)],
               (1, 0): [(57, 20), (64, 20), (70, 38), (71, 56), (66, 55), (63, 47), (60, 41), (54, 37), (57, 30)],
               (2, 0): [(30, 63), (37, 63), (36, 84), (30, 84)], (2, 2): [(29, 60), (36, 60), (34, 80), (28, 80)],
               (2, 1): [(28, 62), (33, 62), (32, 80), (28, 80)], (2, 3): [(28, 60), (35, 60), (33, 78), (28, 78)],
               (3, 0): [(59, 64), (66, 64), (64, 86), (60, 86)], (3, 1): [(61, 63), (68, 63), (66, 80), (63, 80)],
               (3, 2): [(62, 62), (68, 62), (66, 80), (62, 80)], (3, 3): [(62, 62), (68, 62), (66, 80), (62, 80)]}
MANGAS = [[(63, 54, 77, 72), (63, 50, 79, 66), (63, 54, 81, 70), (64, 52, 83, 70)], [(17, 50, 32, 72)] * 4,
          [(49, 55, 65, 75), (45, 54, 61, 76), (51, 54, 68, 72), (55, 52, 74, 70)],
          [(33, 56, 50, 74), (34, 55, 52, 74), (42, 54, 60, 70), (38, 54, 56, 72)]]
TECIDO = (70, 54, 132)          # roxo médio da arte, para o que se perdeu


def silhueta(cel):
    """Figura dentro do anel do recorte, com o RGB multiplicado pelo alfa. Devolve (imagem, perdidos)."""
    p = cel.load()

    def anel(q):
        return q[3] < 140 and min(q[:3]) >= 95 and max(q[:3]) - min(q[:3]) <= 60
    pilha = [(x, y) for x in range(W) for y in range(H)
             if (x in (0, W - 1) or y in (0, H - 1)) and (p[x, y][3] <= 8 or anel(p[x, y]))]
    fora = set(pilha)
    while pilha:
        x, y = pilha.pop()
        vazio = p[x, y][3] <= 8
        for i, j in VIZ4:
            n = (x + i, y + j)
            if 0 <= n[0] < W and 0 <= n[1] < H and n not in fora and ((vazio and p[n][3] <= 8) or anel(p[n])):
                fora.add(n)
                pilha.append(n)
    out = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    o, perdidos = out.load(), set()
    for y in range(H):
        for x in range(W):
            if (x, y) not in fora:
                r, g, b, a = p[x, y]
                o[x, y] = (r * a // 255, g * a // 255, b * a // 255, 255)
                if a < 60:
                    perdidos.add((x, y))
    return out, perdidos


def hls(p):
    h, l, s = colorsys.rgb_to_hls(p[0] / 255, p[1] / 255, p[2] / 255)
    return h * 360, l, s


def e_tecido(p):
    h, l, s = hls(p)
    return 238 <= h <= 300 and s > 0.18


TUNICA, FORRO_P, PERNAS_P, CABECA_P, MAO, JOIA, OURO = 1, 2, 3, 4, 5, 6, 7
# Mão livre (orbe), por direção e quadro.
MAO_LIVRE = [[(69, 73), (74, 64), (75, 69), (77, 66)], [(21, 69), (20, 67), (19, 66), (20, 66)],
             [(55, 75), (51, 75), (61, 72), (66, 71)], [(43, 76), (44, 76), (56, 69), (49, 72)]]
# Abertura da túnica de frente em marcha (forro) e painel central: (xc, y de baixo).
ABERTA = {1: ([(48, 65), (54.5, 65), (66, 85), (66, 92), (37.5, 92), (38, 88)], 50.5, 89),
          2: ([(49, 65), (56, 65), (70, 87), (69, 92), (39, 92), (39.5, 84)], 52.5, 90),
          3: ([(49.5, 65), (55.5, 65), (69, 86), (68, 92), (39, 92), (38.5, 88)], 52.5, 90)}
# Capa que o recorte separou do ombro, por baixo da mão livre.
CAPA_SOLTA = {(0, 1): [(66, 62), (75, 62), (75, 73), (71, 75), (69, 82), (66, 76)]}
RECORTE = (0, 1, 2, 1, 0, 0, 1, 3, 2, 1, 0, 1)      # borda irregular do forro


def tom_forro(x, y):
    """Forro com pregas: três tons em faixas inclinadas."""
    k = (x * 2 + y // 3) % 11
    return (47, 37, 92) if k in (0, 1) else (24, 18, 46) if k in (5, 6, 7) else (34, 26, 66)


def pintar_forro(px, pt, m):
    for (x, y) in m:
        fundo = max(yy for xx, yy in m if xx == x)
        if y > fundo - RECORTE[x % 12]:
            continue
        borda = (x, y + 1) not in m or y + 1 > fundo - RECORTE[x % 12] or (x - 1, y) not in m or (x + 1, y) not in m
        px[x, y] = (12, 9, 22, 255) if borda else tom_forro(x, y) + (255,)
        pt[x, y] = FORRO_P


def pintar_painel(px, pt, xc, y1):
    """Painel da frente (o do quadro de repouso): roxo, duas tiras douradas, florão e barra."""
    y0 = 66
    for y in range(y0, y1 + 1):
        t = (y - y0) / (y1 - y0)
        meia = 3.6 + 3.4 * t
        xe, xd = int(round(xc - meia)), int(round(xc + meia))
        for x in range(xe - 1, xd + 2):
            topo = y1 - (1 if abs(x - xc) > meia * 0.6 else 0)
            if y > topo:
                continue
            u = abs(x - xc) / meia
            if x in (xe - 1, xd + 1) or y == topo:
                c, p = (30, 16, 14), FORRO_P
            elif x in (xe, xd) or y >= topo - 2:
                c, p = ((246, 200, 96) if y < topo - 1 else (196, 128, 58)), OURO
            else:
                c, p = ((112, 84, 196) if u < 0.35 else (88, 66, 160) if u < 0.75 else (66, 48, 124)), TUNICA
            px[x, y], pt[x, y] = c + (255,), p
    cy = y1 - 9                     # florão
    xm = int(round(xc))
    for dx, dy in ((0, -4), (0, -3), (0, -2), (0, -1), (0, 0), (0, 1), (0, 2), (0, 3), (-1, 0), (1, 0), (-2, 0), (2, 0), (-1, -2), (1, -2)):
        px[xm + dx, cy + dy], pt[xm + dx, cy + dy] = ((250, 212, 110) if dx == 0 else (214, 150, 66)) + (255,), OURO


def refazer_bainha_costas(pf, f):
    """Bainha de costas em marcha: borda alisada, com contorno e debrum contínuo de 2-3 px. Devolve {x: y}."""
    base = {}
    for x in range(W):
        ys = [y for y in range(74, 100) if pf[x, y][3]]
        if ys:
            base[x] = max(ys)
    xs = sorted(base)
    lisa = {}
    for x in xs:
        v = sorted(base[k] for k in range(x - 3, x + 4) if k in base)
        lisa[x] = v[len(v) // 2]
    for x in xs:
        y1 = lisa[x]
        # cor do tecido por cima da bainha, para apagar o debrum desfeito
        ref = next((pf[x, y] for y in range(y1 - 7, 60, -1) if pf[x, y][3] and e_tecido(pf[x, y]) and luz(pf[x, y]) > 30), None)
        for y in range(y1 - 9, 100):
            if y > y1:
                pf[x, y] = (0, 0, 0, 0)
            elif y == y1:
                pf[x, y] = (34, 18, 14, 255)
            elif y >= y1 - 3:
                pf[x, y] = {1: (196, 124, 54, 255), 2: (246, 196, 92, 255), 3: (226, 160, 72, 255)}[y1 - y]
            elif ref and pf[x, y][3] and not e_tecido(pf[x, y]):
                pf[x, y] = ref
            elif ref and pf[x, y][3] == 0:
                pf[x, y] = ref
    return lisa


def tapar_pontos(px, caixa, quente=False):
    """Pontos pretos dentro da jóia: tomam a cor média dos vizinhos azuis."""
    x0, y0, x1, y1 = caixa

    def azul(p):
        h, l, s = hls(p)
        return p[3] and 185 <= h <= 237 and s > 0.45 and l > 0.25
    for y in range(y0, y1):
        cols = [x for x in range(x0, x1) if azul(px[x, y])]
        if len(cols) < 2:
            continue
        for x in range(min(cols) + 1, max(cols)):
            if not azul(px[x, y]) and luz(px[x, y]) < 90:
                v = [px[k, y] for k in cols if abs(k - x) <= 3] or [px[cols[0], y]]
                px[x, y] = tuple(sum(c[i] for c in v) // len(v) for i in range(3)) + (255,)


def celula(cel, d, f, pernas_arq, base):
    """Devolve (corpo, punho, partes) de uma célula; o cajado desenha-se entre o corpo e o punho."""
    fig, _ = silhueta(cel)
    pf = fig.load()
    punho = Image.new('RGBA', (W, H))
    partes = Image.new('L', (W, H), 0)
    pp, pt = punho.load(), partes.load()
    # 1. cristal e encaixe antigos
    for q in mascara([CRISTAL[d][f]]):
        pf[q] = (0, 0, 0, 0)
    # 2. haste antiga e fundo preso saem do corpo
    (x0, y0), (x1, y1) = HASTE_ARTE[d][f]
    caixa = PUNHO[d][f]
    for y in range(int(y0) - 1, [104, int(y1) + 1, 66, 66][d]):
        c = x0 + (x1 - x0) * (y - y0) / (y1 - y0)
        for x in range(int(c - 2.6), int(c + 3.2)):
            if caixa[0] - 1 <= x <= caixa[2] and caixa[1] <= y <= caixa[3]:
                continue
            if 0 <= x < W and pf[x, y][3] and not e_tecido(pf[x, y]):
                pf[x, y] = (0, 0, 0, 0)
    for y in range(43, int(caixa[1])):       # toco da haste antiga sobre o punho, de perfil
        for x in (range(20, 34) if d == 2 else range(62, 78) if d == 3 else ()):
            if pf[x, y][3] and not e_tecido(pf[x, y]):
                pf[x, y] = (0, 0, 0, 0)
    if (d, f) in PRETO_PRESO:
        for q in mascara([PRETO_PRESO[d, f]]):
            if pf[q][3] and not e_tecido(pf[q]) and (luz(pf[q]) < 16 or d >= 2) and not (
                    caixa[0] <= q[0] <= caixa[2] and caixa[1] <= q[1] <= caixa[3]):
                pf[q] = (0, 0, 0, 0)
    # 3. cabeça antiga
    for y in range(H):
        for x in range(W):
            if pf[x, y][3] and y < 46:
                h, l, s = hls(pf[x, y])
                roupa = e_tecido(pf[x, y]) and s > 0.33 or (28 <= h <= 48 and s > 0.42 and y >= 35 and l < 0.80 and
                                                         any(e_tecido(pf[x + i, y + j]) for i in (-2, 0, 2) for j in (0, 2)))
                if y < 35 or (y < 41 and not roupa):
                    pf[x, y] = (0, 0, 0, 0)
    # 4. mangas ocas
    a0, b0, a1, b1 = MANGAS[d][f]
    def escuro(x, y):
        return pf[x, y][3] and max(pf[x, y][:3]) < 34
    for y in range(b0 + (2 if d >= 2 else 0), b1):         # punho da manga cinzento e ruidoso: vira debrum ou tecido
        for x in range(a0 - 2, a1 + 1):
            h, l, s = hls(pf[x, y])
            if pf[x, y][3] and l > 0.13 and (s < 0.26 or 200 < h < 238 or h > 300) and d != 1 or (
                    d == 1 and pf[x, y][3] and l > 0.13 and s < 0.26):
                pf[x, y] = (196, 140, 70, 255) if l > 0.66 else (100, 76, 178, 255) if l > 0.40 else (74, 57, 138, 255)
    ocos = [(x, y) for y in range(b0, b1) for x in range(a0, a1)
            if escuro(x, y) and sum(bool(escuro(x + i, y + j)) for i, j in VIZ4) >= 3]
    for (x, y) in ocos:
        k = 0.62 + 0.10 * ((x + y // 2) % 3)
        pf[x, y] = tuple(int(v * k) for v in TECIDO) + (255,)
    # 5. punho
    for y in range(int(caixa[1]), int(caixa[3])):
        for x in range(int(caixa[0]), int(caixa[2])):
            if pf[x, y][3] and not e_tecido(pf[x, y]):
                h, l, s = hls(pf[x, y])
                if h <= 50 and s > 0.2 and l > 0.14:
                    pp[x, y] = pf[x, y]
    for grupo in grupos(pp, 0, 0, W, H)[1:]:
        for q in grupo:
            pp[q] = (0, 0, 0, 0)
    for y in range(int(caixa[1]), int(caixa[1]) + 5):       # toco da haste antiga no alto da mão
        linha = [x for x in range(W) if pp[x, y][3]]
        if len(linha) >= 4:
            break
        for x in linha:
            pp[x, y] = (0, 0, 0, 0)
    for y in range(int(caixa[1]) - 3, int(caixa[3])):
        for x in range(int(caixa[0]) - 1, int(caixa[2]) + 1):
            if pf[x, y][3] and not e_tecido(pf[x, y]) and d and not pp[x, y][3] and all(
                    pp[x + i, y + j][3] == 0 for i, j in VIZ4) and luz(pf[x, y]) < 90 and (d >= 2 or x > 66):
                pf[x, y] = (0, 0, 0, 0)
    dedos = {(x, y) for y in range(H) for x in range(W) if pp[x, y][3]}
    for y in range(H):
        for x in range(W):
            if (x, y) not in dedos and sum((x + i * k, y + j * k) in dedos for i, j in VIZ4 for k in (1, 2)) >= 5:
                pp[x, y] = (206, 138, 100, 255)     # falhas dentro da mão
                dedos.add((x, y))
    for x, y in dedos:
        for i, j in VIZ4:
            if pp[x + i, y + j][3] == 0:
                pp[x + i, y + j] = (34, 16, 14, 255)
    if d >= 2:                  # risco escuro que sobra por baixo do punho, de perfil
        for y in range(int(caixa[3]) - 3, int(caixa[3]) + 6):
            for x in (range(16, 36) if d == 2 else range(62, 80)):
                if pf[x, y][3] and not e_tecido(pf[x, y]) and luz(pf[x, y]) < 40 and not pp[x, y][3]:
                    pf[x, y] = (0, 0, 0, 0)
    # 6. bainha, pernas, sombra
    for q in mascara([BAINHA[d][f]]):
        pf[q] = (0, 0, 0, 0)
    lisa = refazer_bainha_costas(pf, f) if d == 1 and f else None
    if d != 1:
        tapar_pontos(pf, {0: (38, 43, 62, 58), 2: (32, 42, 48, 56), 3: (48, 42, 64, 56)}[d])
    q_arq, dx, dy = PERNAS[d][f]
    corpo = Image.new('RGBA', (W, H))
    pc = corpo.load()
    sombra = mascara([SOMBRA[d][f]])
    if lisa:
        sombra = {(x, y) for x, y in sombra if y <= lisa.get(x, 0) + 1}
    for q in sombra:
        pc[q], pt[q] = (18, 14, 34, 255), FORRO_P
    perna = pernas_arq.crop((q_arq * W, d * H, q_arq * W + W, d * H + H))
    pr = perna.load()
    mp = mascara([PERNAS_ARQ[d][q_arq]])
    for y in range(H):
        for x in range(W):
            if (x, y) not in mp:
                pr[x, y] = (0, 0, 0, 0)
            elif min(pr[x, y][:3]) > 170:       # salpicos brancos do recorte nas canelas
                pr[x, y] = (150, 140, 132, pr[x, y][3])
    tmp = Image.new('RGBA', (W, H))
    tmp.paste(perna, (dx, dy))
    marcar(tmp, pt, PERNAS_P)
    corpo.alpha_composite(tmp)
    if d == 0:
        pintar_forro(pc, pt, mascara([FORRO[f]]))
    if (d, f) in CAPA_SOLTA:
        for (x, y) in mascara([CAPA_SOLTA[d, f]]):
            pc[x, y], pt[x, y] = tuple(int(v * (0.95 if (x + y // 4) % 5 else 0.7)) for v in TECIDO) + (255,), TUNICA
    if (d, f) in MANGA_FRENTE:
        mm = mascara([MANGA_FRENTE[d, f]])
        for (x, y) in mm:
            borda = any((x + i, y + j) not in mm for i, j in VIZ4)
            pc[x, y] = (16, 12, 26, 255) if borda else tuple(int(v * (0.75 if (x + y) % 4 else 0.62)) for v in TECIDO) + (255,)
            pt[x, y] = TUNICA
    for grupo in grupos(pf, 0, 0, W, H)[1:]:
        if len(grupo) < 26:
            for q in grupo:
                pf[q] = (0, 0, 0, 0)
    if d == 0 and f in ABERTA:
        poli, xc, y1 = ABERTA[f]
        vao = mascara([poli])
        for q in vao:
            pf[q] = (0, 0, 0, 0)
        pintar_forro(pc, pt, vao)
        pintar_painel(pc, pt, xc, y1)
    marcar(fig, pt, TUNICA)
    corpo.alpha_composite(fig)
    jx = {0: (36, 42, 64, 70), 2: (30, 42, 48, 68), 3: (48, 42, 66, 68)}.get(d)
    mx, my = MAO_LIVRE[d][f]
    for y in range(H):
        for x in range(W):
            if pt[x, y] != TUNICA:
                continue
            h, l, s = hls(pc[x, y])
            if jx and jx[0] <= x < jx[2] and jx[1] <= y < jx[3] and 185 <= h <= 237 and s > 0.35:
                pt[x, y] = JOIA
            elif abs(x - mx) <= 8 and abs(y - my) <= 6 and h < 37 and s > 0.25 and l > 0.2:
                pt[x, y] = MAO
    # 7. pescoço e cabeça do corpo base
    cab = base.crop((f * W, d * H, f * W + W, d * H + H)).crop((0, 0, W, CORTE_CABECA))
    hx, hy = CABECA[d][f]
    if d != 1:
        for y in range(35, 44):
            for x in ({0: range(41, 56), 2: range(44, 53), 3: range(44, 53)}[d]):
                x += hx
                if pc[x, y][3] == 0:
                    pc[x, y], pt[x, y] = (40, 24, 22, 255), CABECA_P
    tmp = Image.new('RGBA', (W, H))
    tmp.paste(cab, (hx, hy))
    marcar(tmp, pt, CABECA_P)
    corpo.alpha_composite(tmp)
    antes = {(x, y) for x in range(W) for y in range(H) if pc[x, y][3]}
    contornar(corpo, {(x, y) for x in range(1, W - 1) for y in range(1, H - 1)})
    for y in range(H):
        for x in range(W):
            if pc[x, y][3] and (x, y) not in antes:
                pt[x, y] = CABECA_P if y < 36 else FORRO_P
    return corpo, punho, partes


def marcar(im, pt, codigo):
    p = im.load()
    for y in range(H):
        for x in range(W):
            if p[x, y][3]:
                pt[x, y] = codigo


def repor_rosto(base, original):
    """A limpeza do fundo branco também apaga o branco dos olhos: repõe o que ficou fechado na cabeça."""
    b, o = base.load(), original.load()
    for d in range(4):
        for f in range(4):
            X, Y = f * W, d * H
            pilha = [(x, y) for x in range(W) for y in (0, 41) if b[X + x, Y + y][3] == 0] + [(x, y) for x in (0, W - 1) for y in range(42)]
            fora = set(pilha)
            while pilha:
                x, y = pilha.pop()
                for i, j in VIZ4:
                    n = (x + i, y + j)
                    if 0 <= n[0] < W and 0 <= n[1] < 42 and n not in fora and b[X + n[0], Y + n[1]][3] == 0:
                        fora.add(n)
                        pilha.append(n)
            for y in range(42):
                for x in range(W):
                    if (x, y) not in fora and b[X + x, Y + y][3] < 255:
                        b[X + x, Y + y] = o[X + x, Y + y][:3] + (255,)
    return base


def separar(mago, corpo_arqueiro, base):
    """Folhas (corpo, punho, partes) de 4x4 células."""
    folhas = [Image.new('RGBA', mago.size, (0, 0, 0, 0)) for _ in range(2)] + [Image.new('L', mago.size, 0)]
    for d in range(4):
        for f in range(4):
            cel = mago.crop((f * W, d * H, f * W + W, d * H + H))
            for folha, cam in zip(folhas, celula(cel, d, f, corpo_arqueiro, base)):
                folha.paste(cam, (f * W, d * H))
    return folhas

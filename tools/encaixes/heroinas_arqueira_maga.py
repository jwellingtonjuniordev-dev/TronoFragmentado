"""Arqueira e Maga: as mesmas camadas dos heróis (trajes_arqueiro_mago.py) no corpo da heroína.

Grelha da heroína: 8 colunas x 4 direções; repouso na coluna 0. Corpo, aljava, arco e punho passam pela
mesma deformação de heroina_trajes.py (com o centro do tronco de cada coluna). O cajado não se deforma: é
desenhado de novo entre pontos dela, por trás da cabeça para nunca lhe tapar o rosto.
Sem armadura fica o corpo dela (repouso em HeroRigF.REPOUSO) com a arma no punho que se vê.
"""
from PIL import Image

import cajados
import sem_armadura
from camadas_arqueiro import grupos
from heroina_trajes import (CABECA_H, CABECA_M, CENTRO_M, CORPO_SY, H, HEAD_SY, MAPA, W, centro_h, deformar,
                            e_cabelo_h, esvaziar_capuz, rosto_de_perfil, rosto_no_capuz, sx_em)

COLS = 8
# Punho da maga: afasta-se do corpo para o cajado caber ao lado do cabelo dela.
AFASTA = [(-2, 0), (2, 0), (-3, 0), (3, 0)]
TOPO = [(21.5, 50), (73.5, 48), (19.5, 50), (76.5, 50)]         # colar da cabeça do cajado
PONTA = [94, 80, 88, 88]
# Punhos no corpo dela, sem armadura, por direção e coluna.
MAO_DIR_ECRA = [[(66, 71), (67.7, 71), (67, 67), (67.7, 67.5), (67.2, 67.5), (67.7, 66), (68.2, 71), (67.7, 71)],
                [(66, 69.5), (64.5, 70.5), (66, 69), (66, 69), (66, 69), (66, 69), (64.5, 70), (66, 69.5)],
                None, [(60, 65), (63, 65), (65, 65), (63, 65), (62.7, 65), (65, 66), (65, 65), (62.7, 65)]]
MAO_ESQ_ECRA = [[(30, 71), (31.5, 71), (31, 72.5), (30.7, 70.5), (33.5, 70), (33, 71), (31.5, 72), (29.7, 71)],
                [(28.5, 69), (29.5, 68), (31.5, 65), (31.5, 65), (31, 66), (32, 65), (30, 69), (28.5, 69.5)],
                [(30, 67.5), (34, 67.5), (31.5, 68), (33.5, 66), (35, 67.5), (31.5, 67.5), (31, 70), (30, 67.5)], None]
MAO_ARCO = [MAO_DIR_ECRA[0], MAO_ESQ_ECRA[1], MAO_ESQ_ECRA[2], MAO_DIR_ECRA[3]]
MAO_CAJADO = [MAO_ESQ_ECRA[0], MAO_DIR_ECRA[1], MAO_ESQ_ECRA[2], MAO_DIR_ECRA[3]]
ORBE_SEM = [MAO_DIR_ECRA[0], MAO_ESQ_ECRA[1], [(54, 71), (49, 70.5), (48, 71), (53, 67.5), (50, 70), (53, 70.5), (50, 72), (54, 70.5)], None]      # à direita segue o tronco (ver camadas)
SEM_TOPO = [(21.5, 50), (73.5, 50), (18, 50), (77, 50)]


def cel(folha, d, f):
    return folha.crop((f * W, d * H, f * W + W, d * H + H))


def ponto(p, d, c_h):
    x, y = p
    yh = CABECA_H + (y - CABECA_M) * CORPO_SY if y >= CABECA_M else y * HEAD_SY
    return round(c_h + (x - CENTRO_M[d]) * sx_em(yh), 1), round(yh, 1)


def folha8(fazer):
    out = Image.new('RGBA', (W * COLS, H * 4), (0, 0, 0, 0))
    for d in range(4):
        for f in range(COLS):
            out.paste(fazer(d, f), (f * W, d * H))
    return out


def colar_cabeca(dst, her, d):
    """Cabeça dela com queixo, contorno e cabelo caído; o cachecol verde fica de fora."""
    dp, hp = dst.load(), her.load()
    limite = [44, 43, 46, 46][d]
    for y in range(60):
        for x in range(W):
            c = hp[x, y]
            if c[3] < 128:
                continue
            verde = y > [41, 36, 39, 39][d] and abs(c[0] - c[1]) < 26 and c[1] - c[2] > 14
            if (y <= limite and not verde) or (d == 1 and 34 <= x <= 62 and e_cabelo_h(c)):
                dp[x, y] = c


def pescoco(corpo, d, c_h, gola):
    """De perfil a cabeça dela fica acima do capuz: pescoço e gola cheios, por trás do que já está pintado."""
    fundo = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    p = fundo.load()
    tras = 1 if d == 2 else -1
    for k in range(-3, 14):                 # k cresce para as costas
        x = int(round(c_h)) + tras * k
        topo = 36 if k < 2 else 40 if k < 5 else 41 + (k - 5) * 3 // 8
        for y in range(topo, 53):
            if k < 5:
                c = (92, 50, 44) if k in (-3, 4) or y == topo else (176, 112, 92) if y < 43 or k > 1 else (214, 150, 122)
            else:
                v = 0.16 if y == topo or k == 13 else 0.62 if (k + y // 4) % 4 else 0.44
                c = tuple(int(a * v) for a in gola)
            p[x, y] = c + (255,)
    fundo.alpha_composite(corpo)
    corpo.paste(fundo, (0, 0))


def nariz(her, d):
    """Ponta do rosto dela, de perfil."""
    p = her.load()
    xs = [x for y in range(37, 43) for x in range(W) if p[x, y][3] >= 128 and p[x, y][0] > 215 and 140 < p[x, y][1] < 225 and p[x, y][2] > 130]
    return min(xs) if d == 2 else max(xs)


def fechar_furos(cel_):
    """Píxeis vazios isolados dentro do rosto (o filtro do cachecol apanha um ou outro)."""
    p = cel_.load()
    for y in range(1, 50):
        for x in range(1, W - 1):
            if p[x, y][3] == 0 and all(p[x + i, y + j][3] for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                p[x, y] = p[x, y - 1]


def sem_verde(dst):
    """Restos do cachecol que entram com o rosto dela no capuz, de frente."""
    p = dst.load()
    for y in range(38, 47):
        for x in range(34, 63):
            r, g, b, a = p[x, y]
            if a and g > b + 12 and g >= r - 8 and r < 190:
                p[x, y] = (int(g * 0.42), int(g * 0.26), int(g * 0.24), 255)


def manga_longa(corpo, mao, d, tecido, debrum):
    """Manga entre o peito e o punho afastado, de perfil."""
    p = corpo.load()
    # o que restava da manga e do punho antigos junto à mão sai, para a manga nova ficar limpa
    for y in range(int(mao[1]) - 7, int(mao[1]) + 7):
        for x in (range(0, int(mao[0]) + 10) if d == 2 else range(int(mao[0]) - 9, W)):
            if 0 <= x < W:
                p[x, y] = (0, 0, 0, 0)
    # inclinada: sai de baixo da capa e alarga até à boca, junto ao punho
    s = 1 if d == 2 else -1
    mx, my = int(mao[0]), int(mao[1])
    forma = {}
    for k in range(3, 17):                  # k cresce do punho para o ombro
        cima, baixo = round(my - 6 - (k - 3) * 0.2), round(my + 8 - (k - 3) * 0.95)
        for y in range(cima, baixo + 1):
            forma[mx + s * k, y] = (k, (y - cima) / (baixo - cima))
    for (x, y), (k, v) in forma.items():
        if not 0 <= x < W or p[x, y][3]:
            continue
        if any((x + i, y + j) not in forma for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            c = tuple(int(a * 0.16) for a in tecido)
        elif k in (4, 5, 6):
            c = tuple(int(a * (1.0 if v < 0.6 else 0.72)) for a in debrum)
        else:                               # luz em cima, dobra em diagonal, sombra em baixo
            tom = 1.15 if v < 0.28 else 0.95 if v < 0.55 else 0.7
            if v > 0.3 and (k + int(v * 6)) % 5 == 0:
                tom *= 0.68
            c = tuple(min(255, int(a * tom)) for a in tecido)
        p[x, y] = c + (255,)


def camadas(raiz, m, T):
    heroina = Image.open(raiz / 'assets' / 'visual110' / 'hero_heroina.png').convert('RGBA')
    ela = {(d, f): cel(heroina, d, f) for d in range(4) for f in range(COLS)}
    ch = {k: centro_h(v) for k, v in ela.items()}
    # De perfil a cabeça avança e recua em relação ao tronco; a túnica da maga segue a cabeça.
    recuo = ch[2, 0] - nariz(ela[2, 0], 2)          # distância do rosto ao centro do tronco, igual dos dois lados
    chm = {(d, f): ch[d, f] if d < 2 else nariz(ela[d, f], d) + (recuo if d == 2 else -recuo) for d, f in ch}
    # à direita a mão livre dela não se vê: a orbe vai à anca e acompanha o tronco e o passo
    orbe_sem = ORBE_SEM[:3] + [[(round(44 + ch[3, f] - ch[3, 0], 1), 70 + MAO_DIR_ECRA[3][f][1] - 65) for f in range(COLS)]]
    paleta = T.cores(raiz)

    def torcer(folha, c=ch):
        return folha8(lambda d, f: deformar(cel(folha, d, MAPA[f]), d, c[d, f]))

    def arqueira(folha):
        def uma(d, f):
            c = cel(folha, d, MAPA[f])
            if d >= 2:
                c = esvaziar_capuz(c, d, MAPA[f])
            dst = deformar(c, d, ch[d, f])
            if d >= 2:
                rosto_de_perfil(dst, ela[d, f], d, MAPA[f], ch[d, f])
            else:
                antes = dst.copy()
                rosto_no_capuz(dst, ela[d, f], d, ch[d, f])
                if d == 0:
                    mudou = Image.new('RGBA', (W, H), (0, 0, 0, 0))
                    a, b, c = antes.load(), dst.load(), mudou.load()
                    for y in range(H):
                        for x in range(W):
                            if a[x, y] != b[x, y]:
                                c[x, y] = b[x, y]
                    sem_verde(mudou)
                    dst.alpha_composite(mudou)
            return dst
        return folha8(uma)

    from camadas_mago import PUNHO, MAO_LIVRE

    def mao_maga(d, f):
        x0, y0, x1, y1 = PUNHO[d][MAPA[f]]
        x, y = ponto(((x0 + x1) / 2, (y0 + y1) / 2), d, chm[d, f])
        return x + AFASTA[d][0], y + AFASTA[d][1]

    def maga(folha, tecido, gola, debrum):
        folha = m['corte'](folha)

        def uma(d, f):
            dst = deformar(cel(folha, d, MAPA[f]), d, chm[d, f])
            if d >= 2:
                manga_longa(dst, mao_maga(d, f), d, tecido, debrum)
            colar_cabeca(dst, ela[d, f], d)
            fechar_furos(dst)
            px = dst.load()
            for grupo in grupos(px, 0, 0, W, H)[1:]:        # píxeis soltos do cachecol e do capuz
                if len(grupo) < 8:
                    for q in grupo:
                        px[q] = (0, 0, 0, 0)
            if d >= 2:
                pescoco(dst, d, chm[d, f], gola)
            return dst
        return folha8(uma)

    def afastar(folha):
        def uma(d, f):
            out = Image.new('RGBA', (W, H), (0, 0, 0, 0))
            out.paste(cel(folha, d, f), AFASTA[d])
            return out
        return folha8(uma)

    def haste(topo, mao, y1):
        """Reta que sai do colar, passa pelo punho e acaba em y1."""
        dec = (mao[0] - topo[0]) / (mao[1] - topo[1])
        dec = max(-0.55, min(0.55, dec))
        return (mao[0] - dec * (mao[1] - topo[1]), topo[1]), (mao[0] + dec * (y1 - mao[1]), y1)

    # corpo dela com a mão direita à vista de costas, também quando o cachecol a tapa
    nua = heroina.copy()
    mao_costas = sem_armadura.punho(ela[1, 0], MAO_CAJADO[1][0])
    punho_cajado = folha8(lambda d, f: mao_costas if d == 1 and 2 <= f <= 5 else sem_armadura.punho(ela[d, f], MAO_CAJADO[d][f]))
    g = {'corpos': {}, 'punho': afastar(torcer(m['punho'], chm)), 'aljavas': {k: torcer(v) for k, v in m['aljavas'].items()},
         'arcos': {k: torcer(v) for k, v in m['arcos'].items()}, 'arcos_sem': {}, 'cajados': {}, 'cajados_sem': {},
         'punho_arco_sem': folha8(lambda d, f: sem_armadura.punho(ela[d, f], MAO_ARCO[d][f])), 'punho_cajado_sem': punho_cajado,
         'mao_livre': [[ponto(MAO_LIVRE[d][MAPA[f]], d, chm[d, f]) for f in range(COLS)] for d in range(4)],
         'mao_livre_sem': orbe_sem, 'aljava_sem': [(6, 2), (0, 0), (-4, 1), (4, 1)]}
    for (classe, item), im in m['corpos'].items():
        if not item:
            g['corpos'][classe, item] = nua
        elif classe == 'Arqueiro':
            g['corpos'][classe, item] = arqueira(im)
        else:
            t = T.TECIDO.get(item, paleta[item][0])
            o = T.OMBROS.get((classe, item), T.OMBROS.get(item, t))
            tom = [tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) for c in (t, o, paleta[item][1])]
            g['corpos'][classe, item] = maga(im, tuple(int(v * 0.85) for v in tom[0]), tom[1], tom[2])
    for item, im in m['arcos'].items():
        g['arcos_sem'][item] = folha8(lambda d, f: sem_armadura.arco_na_mao(im, MAO_ARCO[d][f], d, (13.0, 13.0, 30.0, 30.0)))
    for item in m['moldes']:
        mol = cajados.molde(Image.open(raiz / 'assets/icones/itens/cajados' / f'{T.slug(item)}.png').convert('RGBA'), 0.72)
        g['cajados'][item] = folha8(lambda d, f: cajados.desenhar(mol, *haste(TOPO[d], mao_maga(d, f), PONTA[d]), espelho=d in (0, 2), cima=24))
        g['cajados_sem'][item] = folha8(lambda d, f: cajados.desenhar(mol, *haste(SEM_TOPO[d], MAO_CAJADO[d][f], 93), espelho=d in (0, 2), cima=24))
    return g

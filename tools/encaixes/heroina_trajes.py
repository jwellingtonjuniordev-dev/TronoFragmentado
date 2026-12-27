"""Trajes das heroínas a partir dos trajes dos heróis (Sino Partido e restantes).

1. godot --headless --path client --script res://../tests/dump_overlays.gd   (OUT_DIR=<pasta>)
   grava as vestes pintadas por WornOutfits sobre a base masculina.
   (só o traje do Sino do Arqueiro: python heroina_trajes.py <pasta_client> --so-arqueiro-sino)
2. PYTHONPATH=<Pillow> python heroina_trajes.py <pasta_client> <pasta_overlays>

Dois tipos de traje, sempre na grelha da heroína (8 colunas x 4 direções, células 96x112):
- "suit": traje completo pintado (armaduras de placas do Guerreiro e traje do Sino do Arqueiro,
  com arco e aljava). O corpo masculino é deformado para as proporções da heroína (cabeça maior,
  tronco mais curto, ombros mais estreitos), a cabeça masculina é retirada e entra a dela;
  no capuz do arqueiro só o rosto é dela.
- "overlay": vestes e coletes pintados por cima do corpo dela (que mantém pernas e botas).
Grava assets/visual110/heroina/*.png e scripts/heroina_trajes.gd (tabela e encaixes das mãos).
"""
import sys
import unicodedata
from pathlib import Path
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
from camadas_arqueiro import dentro

W, H, COLS = 96, 112, 8
PES = 106.0
CABECA_M, CABECA_H = 36.0, 41.0           # queixo do herói e da heroína
CORPO_SY = (PES - CABECA_H) / (108.0 - CABECA_M)
HEAD_SY = CABECA_H / CABECA_M
SX_CABECA, SX_CORPO = 1.10, 0.84
CENTRO_M = [48.0, 48.0, 46.0, 50.0]
# coluna da heroína -> quadro do herói (marcha 1,1,2,3,3,2,2 e repouso 0)
MAPA = [0, 1, 1, 2, 3, 3, 2, 2]
SUITS = {
    'Armadura do Sino Partido': 'hero_warrior_sino', 'Armadura de ferro': 'hero_warrior_ferro',
    'Armadura de pedra': 'hero_warrior_pedra', 'Armadura de placas reais': 'hero_warrior_reais',
    'Armadura do trono': 'hero_warrior_trono', 'Armadura do Bastião': 'hero_warrior_bastiao',
    'Couraca da Guarda': 'hero_warrior_guarda',
}
# itens de classe única; os outros serviriam a qualquer uma (só a classe natural foi gravada)
PLATE_HANDS_M = {'dir': [(31, 60), (65, 60), (37, 60), (59, 60)], 'esq': [(65, 61), (31, 61), (36, 60), (60, 60)]}


def slug(texto):
    s = unicodedata.normalize('NFKD', texto).encode('ascii', 'ignore').decode().lower()
    return ''.join(c if c.isalnum() else '_' for c in s).strip('_')


def sx_em(yh):
    if yh <= 38:
        return SX_CABECA
    if yh >= 48:
        return SX_CORPO
    t = (yh - 38) / 10.0
    return SX_CABECA + (SX_CORPO - SX_CABECA) * t


def y_para_m(yh):
    return yh * CABECA_M / CABECA_H if yh < CABECA_H else CABECA_M + (yh - CABECA_H) / CORPO_SY


def deformar(cel, dire, c_h, passo=3):
    """Deforma uma célula masculina (96x112) para a silhueta da heroína."""
    cm = CENTRO_M[dire]
    malha = []
    rgba = cel.convert('RGBa')
    for y0 in range(0, H, passo):
        y1 = min(H, y0 + passo)
        ym0, ym1 = y_para_m(y0), y_para_m(y1)
        s = sx_em((y0 + y1) / 2.0)
        xs0 = cm + (0 - c_h) / s
        xs1 = cm + (W - c_h) / s
        malha.append(((0, y0, W, y1), (xs0, ym0, xs0, ym1, xs1, ym1, xs1, ym0)))
    out = rgba.transform((W, H), Image.MESH, malha, Image.BICUBIC).convert('RGBA')
    px = out.load()
    for y in range(H):
        for x in range(W):
            r, g, b, a = px[x, y]
            px[x, y] = (r, g, b, 255) if a >= 110 else (0, 0, 0, 0)
    return out


def centro_h(cel):
    """Centro do tronco da heroína: extremos das linhas 58-66 sem o verde do cachecol."""
    px = cel.load()
    lo, hi = 999, -1
    for y in range(58, 67):
        for x in range(W):
            r, g, b, a = px[x, y]
            if a < 128 or (abs(r - g) < 23 and g - b > 30):
                continue
            lo, hi = min(lo, x), max(hi, x)
    return 48.0 if hi < 0 else (lo + hi) / 2.0


def e_pele_ou_cabelo_m(c):
    r, g, b, a = c
    if a < 128:
        return False
    cabelo = r > g > b and r - b > 35 and r < 175 and b < r * 0.66 and (r + g + b) / 3 < 130
    pele = r > 190 and 130 < g < 200 and 95 < b < 170 and r - b > 40
    return cabelo or pele


def e_cabelo_h(c):
    r, g, b, a = c
    return a >= 128 and r > 150 and r > g > b and g - b > 25 and not (abs(r - g) < 23)


def colar_cabeca(dst, her, dire):
    """Cabeça da heroína por cima: tudo até à linha do queixo, mais o cabelo caído nas costas."""
    dp, hp = dst.load(), her.load()
    limite = 44 if dire >= 2 else 42
    for y in range(H):
        for x in range(W):
            c = hp[x, y]
            if c[3] < 128:
                continue
            if y <= limite or (dire == 1 and y <= 58 and 34 <= x <= 62 and e_cabelo_h(c)):
                dp[x, y] = c


def limpar_cabeca_m(dst, dire, limpar_cor=True):
    px = dst.load()
    for y in range(H):
        for x in range(W):
            if px[x, y][3] and (y < 42 or (limpar_cor and y < 60 and e_pele_ou_cabelo_m(px[x, y]))):
                px[x, y] = (0, 0, 0, 0)


# Abertura do capuz de perfil (rosto e cabelo do herói), por quadro, virado para a esquerda; à direita é o espelho.
ABERTURA = {0: [(23, 16), (33, 16.5), (36, 19), (39, 22), (41.5, 25.5), (43.5, 29), (45, 33), (46, 36.5), (33, 36.5), (27, 35), (27, 28), (22, 28)],
            1: [(20, 16), (31, 16), (34, 18), (37, 21), (40, 25), (42.5, 29), (44, 33), (45, 36.5), (32, 36.5), (26, 35), (26, 28), (20, 28)]}
NARIZ_M = {2: [31, 29, 30, 31], 3: [64, 64, 65, 65]}


def abertura(d, f):
    if d == 2:
        return ABERTURA[0 if f in (0, 3) else 1]
    dx = 95 + (1 if f >= 2 else 0)
    return [(dx - x, y) for x, y in ABERTURA[0]]


def esvaziar_capuz(cel_m, d, f):
    """Tira do perfil do herói o rosto e a franja; ficam só o capuz e o corpo."""
    c = cel_m.copy()
    px = c.load()
    poli = abertura(d, f)
    for y in range(H):
        for x in range(W):
            if dentro(poli, x, y):
                px[x, y] = (0, 0, 0, 0)
    return c


def rosto_de_perfil(dst, her, d, f_m, c_h):
    """Rosto e franja da heroína por trás do capuz vazio, alinhados pelo nariz e pelo queixo."""
    hp = her.load()
    pele = [(x, y) for y in range(37, 43) for x in range(W)
            if hp[x, y][3] >= 128 and hp[x, y][0] > 215 and 140 < hp[x, y][1] < 225 and hp[x, y][2] > 130]
    nariz = min(x for x, _ in pele) if d == 2 else max(x for x, _ in pele)
    alvo = c_h + (NARIZ_M[d][f_m] - CENTRO_M[d]) * SX_CABECA
    dx, dy = int(round(alvo - nariz)), (-4 if d == 2 else -2)
    fundo = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    fp = fundo.load()
    for y in range(H):
        for x in range(W):
            r, g, b, a = hp[x, y]
            verde = y > 41 and abs(r - g) < 23 and g - b > 30
            tras = (x - nariz) if d == 2 else (nariz - x)
            if a < 128 or verde or tras > 20 or not (0 <= x + dx < W) or not (15 <= y + dy <= 43):
                continue
            fp[x + dx, y + dy] = (r, g, b, 255)
    borda = [(x, y) for y in range(1, H - 1) for x in range(1, W - 1) if fp[x, y][3] and any(
        fp[x + i, y + j][3] == 0 for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
    for q in borda:         # contorno escuro como o do traje
        fp[q] = tuple(int(v * 0.45) for v in fp[q][:3]) + (255,)
    fundo.alpha_composite(dst)
    dst.paste(fundo, (0, 0))


def rosto_no_capuz(dst, her, dire, c_h):
    """Capuz do arqueiro, de frente: dentro da abertura entra o rosto da heroína."""
    if dire != 0:
        return
    cx, cy = c_h, 31.0
    rx, ry = 10.5, 11.5
    dp, hp = dst.load(), her.load()
    for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
        for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
            if not (0 <= x < W and 0 <= y < H):
                continue
            if ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2 <= 1.0:
                dp[x, y] = hp[x, y] if hp[x, y][3] >= 128 else (0, 0, 0, 0)


def cel(img, d, f):
    return img.crop((f * W, d * H, f * W + W, d * H + H))


def fazer_suit(masc, heroina, archer=False):
    out = Image.new('RGBA', (W * COLS, H * 4), (0, 0, 0, 0))
    for d in range(4):
        for f in range(COLS):
            her = cel(heroina, d, f)
            c_h = centro_h(her)
            cel_m = cel(masc, d, MAPA[f])
            if archer and d >= 2:
                cel_m = esvaziar_capuz(cel_m, d, MAPA[f])
            dst = deformar(cel_m, d, c_h)
            if archer and d >= 2:
                rosto_de_perfil(dst, her, d, MAPA[f], c_h)
            elif archer:
                rosto_no_capuz(dst, her, d, c_h)
            else:
                limpar_cabeca_m(dst, d)
                colar_cabeca(dst, her, d)
            out.paste(dst, (f * W, d * H))
    return out


def cor_media(overlay):
    """Cor média da veste (quadro 0, de frente), para o cachecol da heroína acompanhar a peça."""
    px = overlay.crop((0, 0, W, H)).load()
    n = [0, 0, 0, 0]
    for y in range(H):
        for x in range(W):
            r, g, b, a = px[x, y]
            if a > 128:
                n = [n[0] + r, n[1] + g, n[2] + b, n[3] + 1]
    return tuple(v / max(n[3], 1) for v in n[:3])


def recolorir_cachecol(her, media):
    px = her.load()
    for y in range(H):
        for x in range(W):
            r, g, b, a = px[x, y]
            if a > 128 and abs(r - g) < 23 and g - b > 30 and (r + g + b) / 3 < 160:
                k = ((r + g + b) / 3) / 115.0
                px[x, y] = tuple(max(0, min(255, int(v * k))) for v in media) + (255,)


def fazer_overlay(overlay, heroina):
    out = heroina.copy()
    media = cor_media(overlay)
    for d in range(4):
        for f in range(COLS):
            her = cel(heroina, d, f)
            c_h = centro_h(her)
            ov = deformar(cel(overlay, d, MAPA[f]), d, c_h)
            base = her.copy()
            recolorir_cachecol(base, media)
            base.alpha_composite(ov)
            out.paste(base, (f * W, d * H))
    return out


def so_arqueiro_sino(raiz):
    """Refaz só o traje completo do Sino do Arqueiro (não precisa dos overlays)."""
    v = Path(raiz) / 'assets' / 'visual110'
    arq = Image.open(v / 'hero_archer_sino.png').convert('RGBA')
    heroina = Image.open(v / 'hero_heroina.png').convert('RGBA')
    fazer_suit(arq, heroina, archer=True).save(v / 'heroina' / 'traje_arqueiro_sino_arco.png')


def main(raiz, pasta_ov):
    raiz, pasta_ov = Path(raiz), Path(pasta_ov)
    v = raiz / 'assets' / 'visual110'
    heroina = Image.open(v / 'hero_heroina.png').convert('RGBA')
    destino = v / 'heroina'
    destino.mkdir(exist_ok=True)
    centros = [centro_h(cel(heroina, d, 0)) for d in range(4)]
    linhas, tabela = [], []
    for item, arquivo in SUITS.items():
        masc = Image.open(v / f'{arquivo}.png').convert('RGBA')
        nome = f'traje_{slug(item)}.png'
        fazer_suit(masc, heroina).save(destino / nome)
        tabela.append((item, nome, 'suit'))
    arq = Image.open(v / 'hero_archer_sino.png').convert('RGBA')
    fazer_suit(arq, heroina, archer=True).save(destino / 'traje_arqueiro_sino_arco.png')
    for linha in (pasta_ov / 'index.txt').read_text(encoding='utf-8').splitlines():
        n, item, classe, corte = linha.split('|')
        if item in SUITS:
            continue
        ov = Image.open(pasta_ov / f'{n}.png').convert('RGBA')
        nome = f'veste_{slug(item)}.png'
        fazer_overlay(ov, heroina).save(destino / nome)
        tabela.append((item, nome, 'overlay:' + classe))
    # encaixes das mãos nos trajes de placas: o ponto do herói passa pela mesma deformação
    def mapa(pt, d):
        x, y = pt
        yh = CABECA_H + (y - CABECA_M) * CORPO_SY
        return (round(centros[d] + (x - CENTRO_M[d]) * sx_em(yh), 1), round(yh, 1))
    dir_h = [mapa(PLATE_HANDS_M['dir'][d], d) for d in range(4)]
    esq_h = [mapa(PLATE_HANDS_M['esq'][d], d) for d in range(4)]
    gd = ['extends RefCounted', '',
          '# Gerado por tools/encaixes/heroina_trajes.py — não editar à mão.',
          '# Trajes das heroínas: "suit" substitui o corpo (armaduras de placas), "overlay" já traz o corpo dela com a veste;',
          '# overlay:<classe> indica a classe natural da peça (as universais foram gravadas como Guerreiro).',
          'const TRAJES := {']
    for item, nome, tipo in tabela:
        gd.append(f'\t"{item}": ["res://assets/visual110/heroina/{nome}", "{tipo}"],')
    gd += ['}',
           'const ARQUEIRO_SINO_ARCO := "res://assets/visual110/heroina/traje_arqueiro_sino_arco.png"',
           '# Mãos de quem veste placas (o traje de placas é mais largo): arma e escudo por direção.',
           'const PLACAS_MAO_DIR := [' + ', '.join(f'Vector2({a}, {b})' for a, b in dir_h) + ']',
           'const PLACAS_MAO_ESQ := [' + ', '.join(f'Vector2({a}, {b})' for a, b in esq_h) + ']', '']
    (raiz / 'scripts' / 'heroina_trajes.gd').write_text('\n'.join(gd), encoding='utf-8')
    print(len(tabela), 'trajes; mãos de placas', dir_h, esq_h)


if __name__ == '__main__':
    if sys.argv[2] == '--so-arqueiro-sino':
        so_arqueiro_sino(sys.argv[1])
    else:
        main(sys.argv[1], sys.argv[2])

"""Trajes das heroínas a partir dos trajes dos heróis (Sino Partido e restantes).

1. godot --headless --path client --script res://../tests/dump_overlays.gd   (OUT_DIR=<pasta>)
   grava as vestes pintadas por WornOutfits sobre a base masculina.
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


def rosto_no_capuz(dst, her, dire, c_h):
    """Capuz do arqueiro: dentro da abertura entra o rosto da heroína."""
    if dire == 1:
        return
    facing = {0: 0.0, 2: -1.0, 3: 1.0}[dire]
    cx, cy = c_h + facing * 7.0, 31.0
    rx, ry = (10.5 if dire == 0 else 7.5), 11.5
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
            dst = deformar(cel(masc, d, MAPA[f]), d, c_h)
            if archer:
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
    main(sys.argv[1], sys.argv[2])

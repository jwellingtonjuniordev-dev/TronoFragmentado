"""Corpos femininos gerados por código a partir dos corpos masculinos.

PYTHONPATH=<pasta com Pillow> python corpos_femininos.py <pasta_client>

Para cada folha de corpo (base desarmada, trajes de placas do Guerreiro, traje do Sino do Arqueiro)
grava <nome>_f.png com a mesma grelha 4x4 de 96x112, para o hero_rig.gd e os encaixes das armas
continuarem válidos. A silhueta é feita por uma deformação horizontal linha a linha
(ombros e cintura mais estreitos, quadril marcado), igual a FemaleShape em worn_outfits.gd.
hero_hair_f.png é uma camada à parte com o cabelo comprido (madeixas à frente, manto de cabelo
atrás, madeixa caída de lado), na cor do cabelo da base.
"""
import sys
from pathlib import Path
from PIL import Image

CELULA = (96, 112)
CENTRO = [48.0, 48.0, 46.0, 50.0]          # frente, costas, esquerda, direita
# (linha, escala): interpolação linear entre pontos
PONTOS = [(0, 1.0), (42, 1.0), (50, 0.90), (62, 0.87), (70, 0.96), (112, 0.96)]


def escala(y):
    for (y0, s0), (y1, s1) in zip(PONTOS, PONTOS[1:]):
        if y0 <= y <= y1:
            return s0 + (s1 - s0) * (y - y0) / (y1 - y0)
    return 1.0


def deformar(src, dst):
    im = Image.open(src).convert('RGBA')
    out = Image.new('RGBA', im.size, (0, 0, 0, 0))
    sp, op = im.load(), out.load()
    for d in range(4):
        for y in range(CELULA[1]):
            s = escala(y)
            c = CENTRO[d]
            for x in range(CELULA[0]):
                sx = c + (x + 0.5 - c) / s - 0.5
                xi = int(round(sx))
                if 0 <= xi < CELULA[0]:
                    for f in range(4):
                        op[f * 96 + x, d * 112 + y] = sp[f * 96 + xi, d * 112 + y]
    out.save(dst)


def cor_cabelo(base):
    px = base.load()
    r = g = b = n = 0
    for d in (0, 1):
        for y in range(6, 20):
            for x in range(38, 58):
                c = px[x, d * 112 + y]
                if c[3] > 200 and c[0] > c[2] + 30 and c[0] < 200:
                    r, g, b, n = r + c[0], g + c[1], b + c[2], n + 1
    return (r // n, g // n, b // n)


def tom(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c) + (255,)


def cabelo(base_path, dst):
    base = Image.open(base_path).convert('RGBA')
    media = cor_cabelo(base)
    out = Image.new('RGBA', base.size, (0, 0, 0, 0))
    op = out.load()

    def p(f, d, x, y, c):
        op[f * 96 + x, d * 112 + y] = c

    def fio(media, x, y, seed):
        """Tom de um fio de cabelo: realce, miolo e sombra em faixas de 3-4 px."""
        k = (0.78, 1.0, 1.22, 0.92)[(x * 7 + seed + y // 6) % 4]
        return tom(media, k)

    for f in range(4):
        # frente: madeixas dos dois lados do rosto, a cair sobre os ombros
        for side in (-1, 1):
            for y in range(25, 57):
                larg = 4 if y < 44 else 3 if y < 52 else 2
                x_in = 48 + side * (10.5 + 0.045 * (y - 25))
                x0 = x_in if side > 0 else x_in - larg
                for dx in range(larg):
                    c = fio(media, int(x0) + dx, y, 1)
                    if dx == (0 if side > 0 else larg - 1):
                        c = tom(media, 0.62)              # contorno junto ao rosto
                    elif dx == (larg - 1 if side > 0 else 0):
                        c = tom(media, 0.70 if y > 30 else 0.9)
                    if y >= 55:
                        c = tom(media, 0.65)
                    p(f, 0, int(x0) + dx, y, c)
        # costas: manto de cabelo dos 28 aos 62, ponta arredondada, fios a brilhar
        for y in range(26, 63):
            meia = 13.0 - (y - 26) * 0.17 if y < 50 else 7.0 - (y - 50) * 0.35
            if y > 58:
                meia -= (y - 58) * 1.3
            for xx in range(int(48 - meia), int(48 + meia) + 1):
                u = (xx - 48) / max(meia, 1.0)
                c = fio(media, xx, y, 3)
                if y < 33 and abs(u) < 0.7:
                    continue                              # o cabelo da base já cobre o alto
                if abs(u) > 0.86 or y >= 61:
                    c = tom(media, 0.58)
                p(f, 1, xx, y, c)
        # perfis: madeixa que cai atrás da orelha, em curva suave
        for d, atras in ((2, 1), (3, -1)):
            cx = 46 if d == 2 else 50
            for y in range(28, 58):
                larg = 7 if y < 46 else 5 if y < 54 else 3
                desloc = int(round(2.0 * ((y - 28) / 30)))
                x0 = cx + atras * (4 + desloc) - (larg - 1 if atras < 0 else 0)
                for dx in range(larg):
                    c = fio(media, x0 + dx, y, 5)
                    if dx in (0, larg - 1) or y >= 56:
                        c = tom(media, 0.6)
                    p(f, d, x0 + dx, y, c)
    out.save(dst)
    return media


if __name__ == '__main__':
    pasta = Path(sys.argv[1]) / 'assets' / 'visual110'
    corpos = ['hero_unarmed_detailed', 'hero_warrior_sino', 'hero_warrior_ferro', 'hero_warrior_pedra',
              'hero_warrior_reais', 'hero_warrior_trono', 'hero_warrior_bastiao', 'hero_warrior_guarda',
              'hero_archer_sino']
    for nome in corpos:
        deformar(pasta / f'{nome}.png', pasta / f'{nome}_f.png')
    print(len(corpos), 'corpos; cabelo', cabelo(pasta / 'hero_unarmed_detailed.png', pasta / 'hero_hair_f.png'))

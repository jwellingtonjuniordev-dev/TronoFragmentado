"""Mede a posição das mãos em cada quadro do atlas do herói e gera client/scripts/hero_rig.gd.

python medir_maos.py <pasta_client> [previa.png]     (requer Pillow)

Procura punhos (píxeis de pele) abaixo do rosto, agrupa-os e escolhe, em cada
direção, o grupo mais próximo do encaixe antigo da mão da arma e da mão do escudo.
Assim a arma acompanha a mão em cada passo da animação, sem mudar a arte.
"""
import sys
from pathlib import Path
from PIL import Image

CW, CH = 96, 112
# encaixes antigos (fixos por direção) — servem de referência para escolher cada mão
ANTIGO_ARMA = [(34, 60), (63, 60), (46, 60), (59, 60)]
ANTIGO_ESCUDO = [(62, 60), (33, 60), (37, 60), (50, 60)]


# Perfis medidos à mão sobre o atlas ampliado: o cinto e a bolsa têm tons de pele e
# enganam o detector. Mão da arma = braço do lado da câmara (desenhado sobre o corpo);
# mão do escudo = braço de trás. O perfil direito é o espelho do esquerdo (x -> 96 - x).
PERFIL_ESQ_ARMA = [(53, 71), (57, 68), (60, 67), (50, 70)]
PERFIL_ESQ_ESCUDO = [(53, 61), (35, 64), (35, 60), (52, 60)]


def pele(r, g, b, a):
    return a > 200 and r > 170 and 105 < g < 200 and 70 < b < 170 and r - b > 55 and r - g > 25


def grupos(cell):
    px = cell.load()
    pts = {(x, y) for y in range(46, 78) for x in range(18, 80) if pele(*px[x, y])}
    out = []
    while pts:
        stack = [pts.pop()]
        comp = []
        while stack:
            x, y = stack.pop()
            comp.append((x, y))
            for d in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)):
                n = (x + d[0], y + d[1])
                if n in pts:
                    pts.remove(n)
                    stack.append(n)
        if len(comp) >= 6:
            cx = sum(p[0] for p in comp) / len(comp)
            cy = sum(p[1] for p in comp) / len(comp)
            out.append((cx, cy, len(comp)))
    return out


def medir(atlas):
    im = Image.open(atlas).convert('RGBA')
    arma, escudo = [], []
    for d in range(4):
        la, le = [], []
        for f in range(4):
            cell = im.crop((f * CW, d * CH, f * CW + CW, d * CH + CH))
            gs = grupos(cell)

            def escolher(ref, excluir=None):
                cand = [g for g in gs if g is not excluir and abs(g[0] - ref[0]) < 14 and abs(g[1] - ref[1]) < 14]
                if not cand:
                    return None
                return min(cand, key=lambda g: (g[0] - ref[0]) ** 2 + (g[1] - ref[1]) ** 2)
            a = escolher(ANTIGO_ARMA[d])
            e = escolher(ANTIGO_ESCUDO[d], a)
            # mão escondida atrás do corpo: mantém o encaixe antigo
            la.append((round(a[0]), round(a[1])) if a else ANTIGO_ARMA[d])
            le.append((round(e[0]), round(e[1])) if e else ANTIGO_ESCUDO[d])
        if d == 2:
            la, le = list(PERFIL_ESQ_ARMA), list(PERFIL_ESQ_ESCUDO)
        elif d == 3:
            la = [(CW - x, y) for x, y in PERFIL_ESQ_ARMA]
            le = [(CW - x, y) for x, y in PERFIL_ESQ_ESCUDO]
        arma.append(la)
        escudo.append(le)
    return im, arma, escudo


def main():
    client = Path(sys.argv[1])
    im, arma, escudo = medir(client / 'assets' / 'visual110' / 'hero_unarmed_detailed.png')
    linhas = ['extends RefCounted', '',
              '# Gerado por tools/encaixes/medir_maos.py a partir de hero_unarmed_detailed.png — não editar à mão.',
              '# Mão da arma e mão do escudo por [direção][quadro] na célula de 96×112.',
              'const MAO_DIR := [']
    for d in arma:
        linhas.append('\t[' + ', '.join(f'Vector2({x}, {y})' for x, y in d) + '],')
    linhas += [']', 'const MAO_ESQ := [']
    for d in escudo:
        linhas.append('\t[' + ', '.join(f'Vector2({x}, {y})' for x, y in d) + '],')
    linhas += [']', '']
    (client / 'scripts' / 'hero_rig.gd').write_text('\n'.join(linhas), encoding='utf-8')
    if len(sys.argv) > 2:
        prev = im.copy()
        for d in range(4):
            for f in range(4):
                for (x, y), cor in ((arma[d][f], (255, 0, 0, 255)), (escudo[d][f], (0, 140, 255, 255))):
                    for dx in range(-2, 3):
                        prev.putpixel((f * CW + x + dx, d * CH + y), cor)
                        prev.putpixel((f * CW + x, d * CH + y + dx), cor)
        bg = Image.new('RGBA', prev.size, (70, 95, 70, 255))
        bg.alpha_composite(prev)
        bg.resize((prev.width * 2, prev.height * 2), Image.NEAREST).save(sys.argv[2])


if __name__ == '__main__':
    main()

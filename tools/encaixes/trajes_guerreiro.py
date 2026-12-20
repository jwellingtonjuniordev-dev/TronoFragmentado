"""Trajes completos do Guerreiro, um por armadura, no mesmo estilo do traje do Sino Partido.

PYTHONPATH=<pasta com Pillow> python trajes_guerreiro.py <pasta_client>

Parte de hero_warrior.png (aço e capa azul) e recolore o aço e a capa com as cores
do ícone de cada armadura (WornOutfits.DESIGNS). Pele, cabelo, couro, ouro e
contornos ficam iguais. Grava assets/visual110/hero_warrior_<armadura>.png.
"""
import colorsys
import sys
from pathlib import Path
from PIL import Image

# ficheiro: (aço: matiz, saturação, brilho) ou None ; (capa: matiz, saturação) ou None
TRAJES = {
    'ferro':   (None, (8, 0.32)),
    'pedra':   ((48, 0.34, 0.92), (66, 0.45)),
    'reais':   ((230, 0.36, 0.95), None),
    'trono':   ((255, 0.30, 0.92), (275, 0.45)),
    'bastiao': ((222, 0.52, 0.95), (36, 0.75)),
    'guarda':  ((235, 0.30, 0.92), (27, 0.38)),
}


def recolor(src, dst, aco, capa):
    im = Image.open(src).convert('RGBA')
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            h, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
            h *= 360
            novo = None
            if 195 <= h <= 250 and s > 0.22:                      # capa e tabardo azuis
                if capa:
                    novo = (capa[0], l, min(1, max(s, capa[1])))
            elif y % 112 > 38 and s < 0.22 and 0.18 < l < 0.92:   # aço das placas, abaixo da cabeça
                if aco:
                    novo = (aco[0], l * aco[2], aco[1])
            if novo:
                r2, g2, b2 = colorsys.hls_to_rgb(novo[0] / 360, max(0, min(1, novo[1])), max(0, min(1, novo[2])))
                px[x, y] = (round(r2 * 255), round(g2 * 255), round(b2 * 255), a)
    im.save(dst)


pasta = Path(sys.argv[1]) / 'assets' / 'visual110'
for nome, (aco, capa) in TRAJES.items():
    recolor(pasta / 'hero_warrior.png', pasta / f'hero_warrior_{nome}.png', aco, capa)
print(len(TRAJES), 'trajes')

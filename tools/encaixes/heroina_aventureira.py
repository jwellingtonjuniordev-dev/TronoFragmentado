"""Heroína = Spritesheet Aventureira (desenhada pelo usuário).

PYTHONPATH=<pasta com Pillow> python heroina_aventureira.py "<Spritesheet Aventureira.png>" <pasta_client>

A folha original tem 8 colunas (quadros de marcha) × 4 linhas (frente, costas, esquerda, direita),
cada célula com ~222 px. Aqui cada célula é limpa (o alfa junto ao contorno trazia restos vermelhos),
reduzida com a mesma escala em todos os quadros e assente numa célula de 96×112 com os pés em y=106,
como os heróis. Grava assets/visual110/hero_heroina.png (768×448: 8 colunas × 4 linhas).
O quadro 0 é o repouso; a marcha usa os 8 quadros.
"""
import sys
from collections import deque
from pathlib import Path
from PIL import Image

W, H, COLUNAS = 96, 112, 8
ALTURA_ALVO = 100.0           # altura do corpo no quadro 0 de frente, em píxeis da célula
PES_Y = 106
CENTRO_X = 48


def limpar(cel):
    """Alfa duro, sem vermelho de matte, e só a maior peça ligada."""
    px = cel.load()
    w, h = cel.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a < 140 or (r > 180 and g < 70 and b < 70):
                px[x, y] = (0, 0, 0, 0)
            else:
                px[x, y] = (r, g, b, 255)
    visto, melhor = set(), []
    for y0 in range(h):
        for x0 in range(w):
            if px[x0, y0][3] and (x0, y0) not in visto:
                peca, fila = [], deque([(x0, y0)])
                visto.add((x0, y0))
                while fila:
                    x, y = fila.popleft()
                    peca.append((x, y))
                    for dx in (-1, 0, 1):
                        for dy in (-1, 0, 1):
                            n = (x + dx, y + dy)
                            if 0 <= n[0] < w and 0 <= n[1] < h and n not in visto and px[n[0], n[1]][3]:
                                visto.add(n)
                                fila.append(n)
                if len(peca) > len(melhor):
                    melhor = peca
    out = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    op = out.load()
    for x, y in melhor:
        op[x, y] = px[x, y]
    return out


def main(origem, raiz):
    im = Image.open(origem).convert('RGBA')
    lado = im.width / COLUNAS
    celulas = {}
    for d in range(4):
        for f in range(COLUNAS):
            box = (round(f * lado), round(d * lado), round((f + 1) * lado), round((d + 1) * lado))
            celulas[d, f] = limpar(im.crop(box))
    caixa0 = celulas[0, 0].getbbox()
    escala = ALTURA_ALVO / (caixa0[3] - caixa0[1])
    saida = Image.new('RGBA', (W * COLUNAS, H * 4), (0, 0, 0, 0))
    for (d, f), cel in celulas.items():
        cx = caixa0[0] + (caixa0[2] - caixa0[0]) / 2          # mesmo eixo em todos os quadros da direção
        c0 = celulas[d, 0].getbbox()
        cx = (c0[0] + c0[2]) / 2
        base = c0[3]
        nw, nh = round(cel.width * escala), round(cel.height * escala)
        pequena = cel.resize((nw, nh), Image.LANCZOS)
        px = pequena.load()
        for y in range(nh):
            for x in range(nw):
                r, g, b, a = px[x, y]
                px[x, y] = (r, g, b, 255) if a >= 128 else (0, 0, 0, 0)
        ox = round(CENTRO_X - cx * escala)
        oy = round(PES_Y - base * escala)
        saida.alpha_composite(pequena, (f * W + ox, d * H + oy)) if False else None
        quadro = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        quadro.alpha_composite(pequena.crop((max(0, -ox), max(0, -oy), min(nw, W - ox), min(nh, H - oy))),
                               (max(0, ox), max(0, oy)))
        saida.paste(quadro, (f * W, d * H))
    destino = Path(raiz) / 'assets' / 'visual110' / 'hero_heroina.png'
    saida.save(destino)
    print('escala', round(escala, 3), '->', destino, saida.size)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])

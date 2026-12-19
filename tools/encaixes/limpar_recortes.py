"""Tira de sprites de cenário os pedaços de vizinhos que ficaram do recorte da folha original.

python limpar_recortes.py <pasta_backup> <png> [<png> ...]     (requer Pillow)

Mantém a peça principal (maior região opaca, vizinhança de 8) e as peças pequenas
dentro da sua caixa. Apaga peças que tocam a borda da imagem ou ficam fora da caixa
(ex.: meio pinheiro nevado à esquerda de tree_pine.png) e píxeis ténues soltos a mais
de 2 px da arte. Copia o original para a pasta de backup antes de gravar.
"""
import shutil
import sys
from pathlib import Path
from PIL import Image

LIMIAR = 40


def regioes(px, W, H):
    vistos, out = set(), []
    for y in range(H):
        for x in range(W):
            if (x, y) in vistos or px[x, y][3] < LIMIAR:
                continue
            pilha, reg = [(x, y)], []
            vistos.add((x, y))
            while pilha:
                a, b = pilha.pop()
                reg.append((a, b))
                for dx in (-1, 0, 1):
                    for dy in (-1, 0, 1):
                        n = (a + dx, b + dy)
                        if 0 <= n[0] < W and 0 <= n[1] < H and n not in vistos and px[n][3] >= LIMIAR:
                            vistos.add(n)
                            pilha.append(n)
            out.append(reg)
    return out


def limpar(im):
    px = im.load()
    W, H = im.size
    regs = sorted(regioes(px, W, H), key=len, reverse=True)
    principal = regs[0]
    x0 = min(a for a, _ in principal) - 2
    x1 = max(a for a, _ in principal) + 2
    y0 = min(b for _, b in principal) - 2
    y1 = max(b for _, b in principal) + 2
    apagados = 0
    for reg in regs[1:]:
        borda = any(a in (0, W - 1) or b in (0, H - 1) for a, b in reg)
        fora = any(not (x0 <= a <= x1 and y0 <= b <= y1) for a, b in reg)
        if borda or fora:
            for q in reg:
                px[q] = (0, 0, 0, 0)
            apagados += len(reg)
    solidos = {(x, y) for y in range(H) for x in range(W) if px[x, y][3] >= LIMIAR}
    for y in range(H):
        for x in range(W):
            if 0 < px[x, y][3] < LIMIAR and not any((x + dx, y + dy) in solidos for dx in range(-2, 3) for dy in range(-2, 3)):
                px[x, y] = (0, 0, 0, 0)
                apagados += 1
    return apagados


if __name__ == '__main__':
    backup = Path(sys.argv[1])
    backup.mkdir(parents=True, exist_ok=True)
    for f in map(Path, sys.argv[2:]):
        if not (backup / f.name).exists():
            shutil.copy2(f, backup / f.name)
        im = Image.open(f).convert('RGBA')
        n = limpar(im)
        im.save(f)
        print(f.name, 'píxeis apagados', n)

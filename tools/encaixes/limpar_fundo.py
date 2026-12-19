"""Remove restos de fundo branco de atlas de personagens (píxeis opacos que deviam ser transparentes).

python limpar_fundo.py <entrada.png> <saida.png>     (requer Pillow)

O fundo deixado pelo recorte é branco/cinzento neutro (R≈G≈B); os brilhos da arte
(aço, penas das flechas, olhos) têm tom quente. Regras:
1. manchas de branco neutro (>= 4 píxeis ligados, rodeadas de tons escuros) passam a
   transparentes, como o espaço entre o arco e a corda ou entre as pernas;
2. píxeis claros e neutros encostados à transparência (o halo do contorno) também,
   em duas passagens.
"""
import sys
from PIL import Image


def neutro(p, minimo):
    r, g, b, a = p
    return a > 0 and min(r, g, b) >= minimo and max(r, g, b) - min(r, g, b) <= 6


def limpar(im):
    px = im.load()
    W, H = im.size
    vizinhos = ((1, 0), (-1, 0), (0, 1), (0, -1))
    removidos = 0
    vistos = set()
    for y in range(H):
        for x in range(W):
            if (x, y) in vistos or not neutro(px[x, y], 225):
                continue
            pilha, mancha = [(x, y)], []
            vistos.add((x, y))
            while pilha:
                a, b = pilha.pop()
                mancha.append((a, b))
                for dx, dy in vizinhos:
                    n = (a + dx, b + dy)
                    if 0 <= n[0] < W and 0 <= n[1] < H and n not in vistos and neutro(px[n], 225):
                        vistos.add(n)
                        pilha.append(n)
            dentro = set(mancha)
            borda = [px[a + dx, b + dy] for a, b in mancha for dx, dy in vizinhos
                     if 0 <= a + dx < W and 0 <= b + dy < H and (a + dx, b + dy) not in dentro and px[a + dx, b + dy][3] > 0]
            luz = sum(sum(q[:3]) / 3 for q in borda) / max(1, len(borda))
            # Brilho do aço fica rodeado de cinzento claro; o fundo esquecido fica entre contornos escuros.
            if len(mancha) >= 4 and luz < 180:
                for q in mancha:
                    px[q] = (0, 0, 0, 0)
                removidos += len(mancha)
    for _ in range(2):
        halo = [(x, y) for y in range(H) for x in range(W)
                if neutro(px[x, y], 170) and any(0 <= x + dx < W and 0 <= y + dy < H and px[x + dx, y + dy][3] == 0
                                                 for dx, dy in vizinhos)]
        for q in halo:
            px[q] = (0, 0, 0, 0)
        removidos += len(halo)
    return removidos


if __name__ == '__main__':
    im = Image.open(sys.argv[1]).convert('RGBA')
    n = limpar(im)
    im.save(sys.argv[2])
    print(sys.argv[1], 'removidos', n)

"""Relva e calçada de Valedouro redesenhadas píxel a píxel por código.

python terreno.py <pasta_client>      (requer Pillow)

Lê as folhas originais de tools/arte_texto/originais_terreno (copiadas de
client/assets/visual110/terrain_0..3.png na primeira execução) e regrava as quatro folhas
960x640. O traçado das estradas não muda: as colisões e a navegação ficam iguais.
Relva: manchas orgânicas em vez de quadrados, tufos de capim com realce, flores e trevos,
margem sombreada junto à calçada. Calçada: pedras com luz em cima e sombra em baixo,
desgaste, rachas e musgo nas juntas. O ruído usa coordenadas do mundo (as folhas emendam).
"""
import math
import shutil
import sys
from pathlib import Path
from PIL import Image

RELVA = [(36, 76, 52), (43, 88, 58), (52, 100, 64), (62, 113, 71), (76, 128, 80), (96, 148, 92)]
FLORES = [(246, 240, 214), (242, 208, 106), (226, 150, 170), (150, 170, 236)]
MUSGO = [(88, 120, 62), (110, 140, 70)]


def h(x, y, s=0):
    n = (x * 374761393 + y * 668265263 + s * 2147483647) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65535.0


def suave(x, y, esc, s):
    """Ruído de valor interpolado (0..1) com escala em píxeis."""
    gx, gy = x / esc, y / esc
    x0, y0 = math.floor(gx), math.floor(gy)
    fx, fy = gx - x0, gy - y0
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a, b = h(x0, y0, s), h(x0 + 1, y0, s)
    c, d = h(x0, y0 + 1, s), h(x0 + 1, y0 + 1, s)
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def eh_relva(p):
    r, g, b = p[:3]
    return g > r + 12 and g > b + 12


def main(client):
    pasta = Path(client) / 'assets' / 'visual110'
    orig = Path(__file__).parent / 'originais_terreno'
    orig.mkdir(exist_ok=True)
    for i in range(4):
        if not (orig / f'terrain_{i}.png').exists():
            shutil.copy(pasta / f'terrain_{i}.png', orig / f'terrain_{i}.png')
    # mosaico 1920x1280 para vizinhança contínua nas costuras
    W, H = 1920, 1280
    src = Image.new('RGBA', (W, H))
    for i in range(4):
        src.paste(Image.open(orig / f'terrain_{i}.png').convert('RGBA'), ((i % 2) * 960, (i // 2) * 640))
    sp = src.load()
    relva = [[eh_relva(sp[x, y]) for x in range(W)] for y in range(H)]
    # filtro de maioria 3x3: flores amarelas isoladas contam como relva, juntas escuras como calçada
    cal = [[False] * W for _ in range(H)]
    for y in range(H):
        for x in range(W):
            n = 0
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    yy, xx = min(H - 1, max(0, y + dy)), min(W - 1, max(0, x + dx))
                    n += 0 if relva[yy][xx] else 1
            cal[y][x] = n >= 5
    out = Image.new('RGBA', (W, H))
    op = out.load()
    for y in range(H):
        for x in range(W):
            if not cal[y][x]:
                # distância à calçada (1..3 px) para margem sombreada
                perto = 9
                for d in (1, 2, 3):
                    if any(0 <= y + dy < H and 0 <= x + dx < W and cal[y + dy][x + dx] for dx, dy in ((d, 0), (-d, 0), (0, d), (0, -d))):
                        perto = d
                        break
                v = 0.55 * suave(x, y, 22, 1) + 0.30 * suave(x, y, 9, 2) + 0.15 * suave(x, y, 3, 3)
                v += (h(x, y, 4) - 0.5) * 0.10
                if (x + y) % 2 == 0 and 0.45 < v < 0.55:
                    v += 0.05                                   # tramado entre tons
                i = max(0, min(len(RELVA) - 1, int(v * len(RELVA))))
                if perto == 1:
                    i = 0
                elif perto == 2:
                    i = min(i, 1)
                elif perto == 3:
                    i = min(i, 2)
                op[x, y] = RELVA[i] + (255,)
            else:
                r, g, b, a = sp[x, y]
                lum = (r + g + b) / 3
                junta = lum < 95
                acima = sp[x, max(0, y - 1)]
                abaixo = sp[x, min(H - 1, y + 1)]
                esq = sp[max(0, x - 1), y]
                dir_ = sp[min(W - 1, x + 1), y]
                dj = lambda q: (q[0] + q[1] + q[2]) / 3 < 95
                if junta:
                    c = (62, 54, 48)
                    if h(x, y, 9) > 0.965 and (suave(x, y, 40, 5) > 0.45):
                        c = MUSGO[int(h(x, y, 10) * 2)]         # musgo nas juntas
                    op[x, y] = c + (255,)
                else:
                    f = 1.0 + (h(x, y, 11) - 0.5) * 0.10 + (suave(x, y, 14, 12) - 0.5) * 0.12
                    if dj(acima):
                        f += 0.16                              # luz na aresta de cima
                    if dj(abaixo):
                        f -= 0.17                              # sombra na aresta de baixo
                    if dj(esq):
                        f += 0.05
                    if dj(dir_):
                        f -= 0.06
                    # pedras gastas mais escuras de vez em quando e pequenas lascas
                    f -= 0.07 * (suave(x, y, 30, 13) > 0.72)
                    if h(x, y, 14) > 0.996:
                        f -= 0.18
                    op[x, y] = (max(0, min(255, int(r * f))), max(0, min(255, int(g * f))), max(0, min(255, int(b * f))), 255)
    # tufos, flores e trevos por cima da relva (nunca sobre a calçada)
    for y in range(2, H - 2):
        for x in range(2, W - 2):
            if cal[y][x]:
                continue
            r = h(x, y, 21)
            if r < 0.030:
                lean = -1 if h(x, y, 22) < 0.5 else 1
                base = op[x, y]
                alvo = [(0, 0, 0), (lean, -1, 1), (lean, -2, 2)] + ([(0, -2, 1)] if h(x, y, 23) > 0.5 else [])
                for k, (dx, dy, t) in enumerate(alvo):
                    xx, yy = x + dx, y + dy
                    if 0 <= xx < W and 0 <= yy < H and not cal[yy][xx]:
                        op[xx, yy] = [RELVA[0], RELVA[3], RELVA[5], RELVA[4]][min(t + (k > 2), 3)] + (255,)
            elif r < 0.0036:
                op[x, y] = FLORES[int(h(x, y, 24) * 4)] + (255,)
                if h(x, y, 25) > 0.5 and not cal[y + 1][x]:
                    op[x, y + 1] = RELVA[0] + (255,)
            elif r < 0.0052:
                for dx, dy in ((0, 0), (1, 0), (0, 1)):
                    if not cal[y + dy][x + dx]:
                        op[x + dx, y + dy] = RELVA[5] + (255,)
    for i in range(4):
        out.crop(((i % 2) * 960, (i // 2) * 640, (i % 2) * 960 + 960, (i // 2) * 640 + 640)).save(pasta / f'terrain_{i}.png')
    print('terreno ok')


if __name__ == '__main__':
    main(sys.argv[1])

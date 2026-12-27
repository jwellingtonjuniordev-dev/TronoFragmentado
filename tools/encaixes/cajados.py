"""Cajados na mão, desenhados a partir do ícone de cada um (assets/icones/itens/cajados).

O ícone está na diagonal: é posto na vertical, reduzido à escala do herói e a haste é prolongada entre o
topo e a ponta pedidos. Assim cada cajado mantém a silhueta própria (lua e sino, garras, orbe...).
"""
from PIL import Image

H, W = 112, 96
ESCALA = 0.80
CIMA = 27          # linhas do cajado acima do ponto 'topo'


def _reduzir(im, larg, alt):
    q = im.convert('RGBa').resize((larg, alt), Image.BOX).convert('RGBA')
    p = q.load()
    for y in range(alt):
        for x in range(larg):
            c = p[x, y]
            p[x, y] = c[:3] + (255,) if c[3] >= 118 else (0, 0, 0, 0)
    return q.crop(q.getbbox())


def _eixo(im, y0, y1):
    p = im.load()
    pontos = []
    for y in range(int(im.height * y0), int(im.height * y1)):
        xs = [x for x in range(im.width) if p[x, y][3]]
        if xs:
            pontos.append((y, (min(xs) + max(xs) + 1) / 2))
    n = len(pontos)
    my, mx = sum(a for a, _ in pontos) / n, sum(b for _, b in pontos) / n
    decl = sum((a - my) * (b - mx) for a, b in pontos) / sum((a - my) ** 2 for a, _ in pontos)
    return decl, mx


def molde(icone, escala=ESCALA):
    """Ícone na vertical e à escala do herói. Devolve (imagem, x da haste)."""
    grande = icone.resize((icone.width * 8, icone.height * 8), 0)
    ang = 28.0
    for _ in range(3):      # endireita pela parte de baixo da haste
        r = grande.rotate(ang, Image.NEAREST, expand=True)
        decl, _ = _eixo(r.crop(r.getbbox()), 0.78, 1.0)
        ang += max(-6.0, min(6.0, -decl * 57.3))
    r = grande.rotate(ang, Image.NEAREST, expand=True)
    m = _reduzir(r, round(r.width / 8 * escala), round(r.height / 8 * escala))
    return m, _eixo(m, 0.78, 1.0)[1]


def desenhar(mol, topo, base, espelho=False, cima=CIMA):
    """Cajado numa célula 96x112: a haste passa por topo e base; a cabeça assenta acima de topo."""
    im, eixo = mol
    if espelho:
        im, eixo = im.transpose(Image.FLIP_LEFT_RIGHT), im.width - eixo
    (x0, y0), (x1, y1) = topo, base
    cel = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    pc, p = cel.load(), im.load()
    h = im.height
    corte, pe = round(h * 0.775), round(h * 0.80)
    y_alto = int(round(y0)) - cima
    fim = int(round(y1)) + 1
    for y in range(max(0, y_alto), min(H, fim)):
        k = y - y_alto
        falta = fim - y                 # linhas até à ponta
        if falta <= h - pe:
            lin = h - falta
        elif k < corte:
            lin = k
        else:
            lin = corte + (k - corte) % 2
        t = (max(y, y_alto + h * 0.36) - y0) / (y1 - y0)       # a cabeça não se inclina
        dx = int(round(x0 + (x1 - x0) * t - eixo))
        escuro = k >= corte and falta > h - pe and (k - corte) % 9 == 0
        for x in range(im.width):
            c = p[x, lin]
            if c[3] and 0 <= x + dx < W:
                pc[x + dx, y] = tuple(int(v * 0.6) for v in c[:3]) + (255,) if escuro else c
    return cel

"""Arqueiro e Mago sem armadura: corpo base com o arco ou o cajado na mão que se vê.

As mãos do corpo base foram medidas em cada célula (o hero_rig.gd não coincide com o punho visível de
frente). O braço que segura a arma é uniformizado entre os quadros para a arma não saltar, e o punho é
recortado para se desenhar por cima dela.
"""
import math

from PIL import Image, ImageDraw

from camadas_arqueiro import H, W

# Punhos do corpo já uniformizado [direção][quadro]: mão do arco e mão do cajado.
MAO_ARCO = [[(62.5, 70), (63.5, 64), (62, 62.5), (63.5, 64)], [(33.5, 71), (34.5, 71), (34, 63), (35, 66)],
            [(34, 63), (34.5, 63), (33.5, 62), (34, 63)], [(62, 62), (62, 63), (61.5, 62), (62, 62)]]
MAO_CAJADO = [[(34, 71), (34, 64), (34, 64), (34, 64)], [(61.5, 71), (63.5, 65), (62.5, 66), (61.5, 71)],
              MAO_ARCO[2], MAO_ARCO[3]]
# Mão livre (orbe): de frente e de costas é a do arco; de perfil, a do lado de cá.
MAO_LIVRE = [MAO_ARCO[0], MAO_ARCO[1], [(54, 70), (57, 68.5), (61.5, 66), (49, 70)], [(44, 70), (38.5, 67.5), (37.5, 64), (43.5, 70)]]
# Haste do cajado sem armadura: topo e ponta, passando pelo punho.
HASTE_SEM = [[((24, 45), (39, 96))] * 4, [((71, 43), (56, 92))] * 4, [((22, 45), (43, 92))] * 4, [((73.5, 45), (53, 92))] * 4]
PEGA = (75.0, 62.5)         # pega do arco no quadro 1 de frente, o único com o arco inteiro à vista


def uniformizar(base):
    """Braços do corpo base: de frente e de perfil, a mão da arma fica igual em todos os quadros."""
    o = base.copy()

    def copiar(d, de, para, caixa, dx=0, dy=0, so_vazio=False):
        x0, y0, x1, y1 = caixa
        peca = base.crop((de * W + x0, d * H + y0, de * W + x1, d * H + y1))
        X, Y = para * W + x0 + dx, d * H + y0 + dy
        if so_vazio:        # entra por trás do que já lá está
            tras = Image.new('RGBA', peca.size, (0, 0, 0, 0))
            tras.paste(peca)
            tras.alpha_composite(o.crop((X, Y, X + peca.width, Y + peca.height)))
            peca = tras
        o.paste(peca, (X, Y))
    for f in (1, 3):
        copiar(0, 2, f, (24, 42, 43, 73))       # braço do cajado
    copiar(0, 1, 3, (57, 42, 76, 73))           # braço do arco
    for f in (0, 3):                            # antebraço da frente, escondido nestes quadros
        copiar(2, 1, f, (28, 48, 44, 72), so_vazio=True)
        copiar(3, 1, f, (52, 48, 68, 72), so_vazio=True)
    return o


def punho(cel, centro, raio=5.2):
    """Só a mão, para tapar a pega."""
    out = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    a, b = cel.load(), out.load()
    cx, cy = centro
    for y in range(max(0, int(cy - raio)), min(H, int(cy + raio) + 2)):
        for x in range(max(0, int(cx - raio)), min(W, int(cx + raio) + 2)):
            if math.hypot(x + 0.5 - cx, y + 0.5 - cy) <= raio and a[x, y][3]:
                r, g, bb = a[x, y][:3]
                if r > 96 and r > g + 18 and r > bb + 30 or max(r, g, bb) < 70:      # pele e contorno
                    b[x, y] = a[x, y]
    return out


def arco_na_mao(arco, mao, d, angulo=(13.0, 13.0, 19.0, 19.0)):
    """Arco inteiro (quadro 1 de frente) rodado para fora e com a pega no punho."""
    cel = arco.crop((W, 0, 2 * W, H))
    pega, angulo = PEGA, angulo[d]
    if d in (1, 2):
        cel, pega = cel.transpose(Image.FLIP_LEFT_RIGHT), (W - PEGA[0], PEGA[1])
        angulo = -angulo
    k = 6
    g = cel.resize((W * k, H * k), 0)
    g = g.rotate(-angulo, Image.NEAREST, center=(pega[0] * k, pega[1] * k),
                 translate=((mao[0] - pega[0]) * k, (mao[1] - pega[1]) * k))
    q = g.convert('RGBa').resize((W, H), Image.BOX).convert('RGBA')
    p = q.load()
    for y in range(H):
        for x in range(W):
            c = p[x, y]
            p[x, y] = c[:3] + (255,) if c[3] >= 110 else (0, 0, 0, 0)
    return q

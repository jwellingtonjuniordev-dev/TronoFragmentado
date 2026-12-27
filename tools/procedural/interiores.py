"""Interiores das casas: 4 salas (480×432) e os móveis de server/interiors.py, em pixel art 2D.

Medidas, posições e colisões vêm de server/interiors.py (lido pelo caminho; aqui não se repete nenhuma).
Estilo (docs/CENARIO_PLANO.md 3.3): vista de cima em 3/4 frontal, bandas duras de 3–6 tons por material,
contorno escuro de 1 px, alfa 0/255, sem luz por normais nem gradientes. O jogo desenha 1:1, por isso
trabalha-se em píxeis inteiros; SDF só para silhuetas curvas, sempre limiarizada.

Móveis: a face da frente ocupa as (altura − profundidade) linhas de baixo e o tampo a profundidade sólida
por cima dela; a silhueta junto ao chão mede 2 × meia-largura e assenta na última linha.
Salas: a luz das janelas/lareira e a sombra de encosto dos móveis são manchas de borda dura no soalho.
"""
import importlib.util
from pathlib import Path

import numpy as np

from . import raster as R
from .arvores import cacho
from .cenario import _viz, h, suave

_spec = importlib.util.spec_from_file_location(
    'interiors_servidor', Path(__file__).resolve().parents[2] / 'server' / 'interiors.py')
MEDIDAS = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(MEDIDAS)
W, H = MEDIDAS.ROOM_W, MEDIDAS.ROOM_H
FX0, FY0, FX1, FY1 = MEDIDAS.FLOOR
SAIDA = MEDIDAS.EXIT[0]

# --------------------------------------------------------------------------- paletas (escuro → claro)
CONTORNO = (38, 24, 30)
CARVALHO = [(58, 34, 30), (88, 52, 36), (122, 74, 44), (156, 100, 56), (188, 130, 74), (216, 164, 100), (238, 200, 136)]
NOGUEIRA = [(40, 24, 28), (62, 38, 34), (88, 54, 42), (114, 72, 50), (142, 94, 62), (172, 122, 80), (202, 156, 106)]
MOGNO = [(52, 22, 28), (84, 34, 38), (118, 48, 44), (150, 66, 52), (178, 90, 64), (206, 122, 84)]
SOALHO = [(92, 58, 42), (122, 80, 52), (146, 99, 62), (162, 113, 71), (176, 126, 80), (196, 146, 96)]
SOALHO_ESC = [(58, 36, 36), (80, 50, 42), (100, 64, 48), (114, 75, 54), (126, 85, 60), (146, 102, 72)]
REBOCO = [(146, 108, 84), (190, 152, 114), (216, 182, 138), (230, 200, 156), (240, 214, 172), (250, 232, 198)]
TIJOLO = [(74, 40, 40), (112, 58, 48), (146, 78, 58), (172, 98, 68), (196, 122, 84), (218, 152, 108)]
PEDRA = [(62, 52, 60), (92, 80, 84), (122, 108, 108), (150, 136, 130), (178, 164, 152), (204, 192, 176), (228, 218, 200)]
LAJE = [(70, 66, 76), (98, 92, 98), (120, 113, 114), (134, 127, 125), (148, 141, 136), (170, 162, 152)]
MARMORE = [(112, 104, 118), (152, 144, 150), (184, 176, 174), (206, 198, 190), (222, 215, 204), (240, 234, 222)]
FERRO = [(34, 36, 46), (56, 60, 72), (84, 90, 104), (118, 126, 140), (160, 170, 180), (208, 216, 220)]
OURO = [(108, 66, 30), (168, 112, 40), (214, 158, 56), (244, 200, 88), (255, 234, 156)]
VERMELHO = [(84, 24, 36), (124, 34, 42), (164, 48, 48), (196, 70, 58), (222, 104, 82)]
AZUL = [(30, 36, 76), (42, 56, 108), (58, 80, 144), (84, 114, 176), (128, 160, 208)]
VERDE = [(26, 52, 44), (38, 78, 54), (58, 106, 62), (92, 140, 72), (142, 180, 90)]
PANO = [(152, 128, 112), (196, 174, 148), (224, 206, 178), (242, 230, 206), (254, 248, 232)]
FOGO = [(120, 30, 28), (196, 58, 30), (240, 118, 36), (254, 186, 62), (255, 240, 160)]
VIDRO = [(206, 128, 62), (236, 170, 84), (252, 206, 116), (255, 230, 160), (255, 248, 212)]
AGUA = [(34, 70, 104), (52, 108, 146), (86, 156, 186), (150, 210, 222)]
PLANTA = [(24, 48, 40), (36, 70, 46), (54, 98, 52), (82, 132, 58), (124, 170, 66), (172, 206, 82), (214, 232, 116)]
ESCURO = (26, 18, 26)
VAO = (50, 32, 34)
LUZ_PEDRA = (1.13, 1.08, 1.02)                    # sobre cinzento, uma luz mais amarela ficava esverdeada


# --------------------------------------------------------------------------- tela e materiais
class Tela:
    """Tela RGBA com primitivas em píxeis inteiros (retângulos semiabertos: x0 ≤ x < x1)."""

    def __init__(self, w, alt):
        self.w, self.h = w, alt
        self.yy, self.xx = np.mgrid[0:alt, 0:w]
        self.X, self.Y = self.xx + 0.5, self.yy + 0.5
        self.img = np.zeros((alt, w, 4), dtype=np.uint8)

    def pintar(self, m, cor):
        self.img[m] = tuple(cor) + (255,)

    def opaco(self):
        return self.img[..., 3] > 0

    def mr(self, x0, y0, x1, y1):
        return (self.xx >= x0) & (self.xx < x1) & (self.yy >= y0) & (self.yy < y1)

    def ret(self, x0, y0, x1, y1, cor):
        self.pintar(self.mr(x0, y0, x1, y1), cor)

    def me(self, cx, cy, rx, ry):
        return ((self.X - cx) / rx) ** 2 + ((self.Y - cy) / ry) ** 2 <= 1

    def elipse(self, cx, cy, rx, ry, cor):
        self.pintar(self.me(cx, cy, rx, ry), cor)

    def mp(self, pts):
        return R.sd_poligono(self.X, self.Y, pts) <= 0

    def poli(self, pts, cor):
        self.pintar(self.mp(pts), cor)

    def traco(self, pts, r, cor, r1=None):
        self.pintar(R.sd_traco(self.X, self.Y, pts, r, r if r1 is None else r1) <= 0, cor)

    def mapa(self, x, y, linhas, cores):
        """Desenho píxel a píxel: cada carácter é uma cor; espaço/ponto = nada."""
        for j, linha in enumerate(linhas):
            for i, ch in enumerate(linha):
                if ch in cores and 0 <= y + j < self.h and 0 <= x + i < self.w:
                    self.img[y + j, x + i] = tuple(cores[ch]) + (255,)

    def bandas(self, m, rampa, nivel):
        """Pinta m com rampa[nivel] (nível inteiro por píxel)."""
        n = np.clip(nivel, 0, len(rampa) - 1).astype(int)
        self.img[m, :3] = np.array(rampa, dtype=np.uint8)[n[m]]
        self.img[m, 3] = 255

    def tinta(self, m, f):
        """Mancha de borda dura: multiplica a cor (sombra de encosto ou luz)."""
        m = m & self.opaco()
        self.img[m, :3] = np.clip(np.round(self.img[m, :3] * np.array(f)), 0, 255).astype(np.uint8)

    def borda(self, m):
        return m & ~(_viz(m, 1, 0) & _viz(m, -1, 0) & _viz(m, 0, 1) & _viz(m, 0, -1))

    def contornar(self, cor=CONTORNO):
        """Contorno exterior de 1 px (vizinhança de 4)."""
        op = self.opaco()
        viz = _viz(op, 1, 0) | _viz(op, -1, 0) | _viz(op, 0, 1) | _viz(op, 0, -1)
        beira = (self.xx == 0) | (self.yy == 0) | (self.xx == self.w - 1) | (self.yy == self.h - 1)
        self.pintar((~op & viz) | (op & beira), cor)       # o que toca a beira da tela fecha com contorno

    # ---- materiais
    def madeira(self, m, rampa, b, sem, larg=8, vert=False, junta=True, x0=0, y0=0):
        """Tábuas com veio alongado, aresta clara e junta escura. m = máscara ou retângulo."""
        if isinstance(m, tuple):
            x0, y0 = m[0], m[1]
            m = self.mr(*m)
        u, v = (self.yy, self.xx - x0) if vert else (self.xx, self.yy - y0)
        t = v // larg
        g = suave(u * 0.22 + t * 31.0, v * 1.0 + t * 7.0, 1.7, sem)
        n = b + (h(t, t * 0 + 3, sem) > 0.72).astype(int) - (h(t, t * 0 + 3, sem) < 0.25) + (g > 0.80) - (g < 0.24)
        if junta:
            n = np.where(v % larg == 0, b + 1, n)
            n = np.where(v % larg == larg - 1, b - 2, n)
        self.bandas(m, rampa, n)

    def blocos(self, m, rampa, b, sem, bw=16, bh=9, varia=1):
        """Alvenaria: fiadas desencontradas, um tom por bloco, luz em cima e junta em baixo/direita."""
        r = self.yy // bh
        x = self.xx + (h(r, r * 0, sem) * bw * 0.45).astype(int) + (r % 2) * (bw // 2)
        c = x // bw
        a, d = x % bw, self.yy % bh
        q = h(c, r, sem + 1)
        n = b + np.where(q > 0.70, varia, 0) - np.where(q < 0.26, varia, 0)
        mancha = suave(self.xx, self.yy, 3.2, sem + 2)
        n = n - (mancha < 0.20) + ((mancha > 0.84) & (q > 0.4))
        n = np.where((d == 0) | ((a == 0) & (d < bh - 2)), n + 1, n)
        n = np.where((d == bh - 2) | (a == bw - 2), n - 1, n)
        n = np.where((d == bh - 1) | (a == bw - 1), b - 3, n)
        canto = ((a == 0) | (a == bw - 2)) & ((d == 0) | (d == bh - 2))
        self.bandas(m, rampa, np.where(canto, b - 2, n))

    def face(self, x0, y0, x1, y1, rampa, b, sem=1, larg=99, vert=False):
        """Peça de madeira com rebordo: contorno rampa[0], aresta de cima clara e de baixo escura."""
        self.ret(x0, y0, x1, y1, rampa[0])
        self.madeira((x0 + 1, y0 + 1, x1 - 1, y1 - 1), rampa, b, sem, larg, vert, larg < 90)
        self.ret(x0 + 1, y0 + 1, x1 - 1, y0 + 2, rampa[min(len(rampa) - 1, b + 1)])
        self.ret(x0 + 1, y1 - 2, x1 - 1, y1 - 1, rampa[max(0, b - 1)])

    def almofada(self, x0, y0, x1, y1, rampa, b, sem=1):
        """Painel recuado: sombra em cima/esquerda, luz em baixo/direita."""
        self.ret(x0, y0, x1, y1, rampa[max(0, b - 2)])
        self.ret(x0 + 1, y0 + 1, x1, y1, rampa[min(len(rampa) - 1, b + 1)])
        self.madeira((x0 + 1, y0 + 1, x1 - 1, y1 - 1), rampa, b, sem, 99, True, False)


# --------------------------------------------------------------------------- miudezas (mapas de píxeis)
def vela(t, x, y, alto=5):
    """Vela com chama; (x, y) = base ao centro."""
    t.ret(x - 3, y - 1, x + 4, y + 1, OURO[1])
    t.ret(x - 2, y - 1, x + 3, y, OURO[3])
    t.ret(x - 1, y - 1 - alto, x + 2, y - 1, PANO[3])
    t.ret(x + 1, y - 1 - alto, x + 2, y - 1, PANO[1])
    t.mapa(x - 1, y - 6 - alto, [' a ', ' b ', 'bcb', 'bcb', ' d '], {'a': FOGO[2], 'b': FOGO[3], 'c': FOGO[4], 'd': ESCURO})


def caneca(t, x, y, r=CARVALHO):
    t.mapa(x, y, ['.ooooo...', 'oeeeeeo..', 'obcccboo.', 'oabccboeo', 'oabccboeo', 'oabbcboo.', '.ooooo...'],
           {'o': r[0], 'e': PANO[3], 'a': r[2], 'b': r[3], 'c': r[5]})


def pao(t, x, y):
    t.mapa(x, y, ['...oooooo...', '.oodcddcdoo.', 'odccbccbccdo', 'occbccbccbbo', 'obbbbbbbbbao', '.oaaaaaaaoo.', '...ooooo....'],
           {'o': (96, 52, 32), 'a': (156, 90, 44), 'b': (190, 122, 60), 'c': (220, 160, 88), 'd': (242, 200, 130)})


def prato(t, cx, cy, comida=None):
    t.elipse(cx, cy, 8, 4.6, PANO[0])
    t.elipse(cx, cy - 0.6, 7.2, 3.9, PANO[4])
    t.elipse(cx, cy - 0.4, 4.8, 2.5, PANO[2])
    if comida:
        t.elipse(cx, cy - 1.4, 3.8, 2.4, comida[0])
        t.elipse(cx - 0.5, cy - 2.0, 2.6, 1.5, comida[1])


def frasco(t, x, y, cor, alto=9):
    """Frasco arrolhado; (x, y) = canto de baixo à esquerda (7 px de largo)."""
    t.ret(x + 2, y - alto, x + 5, y - alto + 2, CARVALHO[4])
    t.ret(x + 2, y - alto + 2, x + 5, y - alto + 4, PANO[1])
    t.ret(x, y - alto + 4, x + 7, y, cor[0])
    t.ret(x + 1, y - alto + 4, x + 6, y - 1, cor[2])
    t.ret(x + 1, y - alto + 4, x + 2, y - 1, cor[3])
    t.ret(x + 2, y - alto + 5, x + 3, y - 3, cor[4])


def pote(t, x, y, r, larg=10, alto=9):
    """Pote de barro bojudo com tampa de pano; (x, y) = base à esquerda."""
    cx = x + larg / 2
    t.elipse(cx, y - alto * 0.45, larg / 2, alto * 0.48, r[0])
    t.elipse(cx, y - alto * 0.45, larg / 2 - 1, alto * 0.48 - 1, r[2])
    t.elipse(cx - 1, y - alto * 0.52, larg / 2 - 2.2, alto * 0.30, r[4])
    t.ret(x + 2, y - alto, x + larg - 2, y - alto + 2, r[1])
    t.ret(x + 2, y - 1, x + larg - 2, y, r[0])


def livro_deitado(t, x, y, larg, cor):
    t.ret(x, y, x + larg, y + 5, cor[0])
    t.ret(x, y, x + larg, y + 2, cor[3])
    t.ret(x + 2, y + 2, x + larg, y + 4, PANO[3])
    t.ret(x + 2, y + 3, x + larg, y + 4, PANO[1])


def livros(t, x0, x1, y, alto, sem):
    """Lombadas em pé numa prateleira (y = linha de baixo)."""
    cores = [VERMELHO, AZUL, VERDE, CARVALHO, NOGUEIRA, OURO, TIJOLO]
    x, i = x0, 0
    while x < x1 - 3:
        q = [float(h(i, k, sem)) for k in range(4)]
        if q[0] > 0.90 and x < x1 - 12:                       # pilha deitada
            for k in range(3):
                livro_deitado(t, x, y - 5 * (k + 1), 10 - (k == 1), cores[int(q[1] * 7 + k) % 7])
            x += 11
        else:
            w = min(3 + int(q[1] * 3), x1 - x)
            a = alto - int(q[2] * 5)
            c = cores[int(q[3] * 6.99)]
            t.ret(x, y - a, x + w, y, c[0])
            t.ret(x, y - a, x + w - 1, y, c[2])
            t.ret(x, y - a, x + 1, y, c[3])
            t.ret(x, y - a + 3, x + w - 1, y - a + 4, OURO[3])
            t.ret(x, y - 4, x + w - 1, y - 3, OURO[2])
            x += w
        i += 1


def chamas(t, cx, base, larg, alto, sem=0):
    """Fogo em línguas: quatro bandas da mesma silhueta, cada uma mais baixa e estreita."""
    n = 5
    for k, cor in enumerate((FOGO[1], FOGO[2], FOGO[3], FOGO[4])):
        f = 1 - 0.23 * k
        for i in range(n):
            u = (i + 0.5) / n * 2 - 1
            a = alto * f * (1 - 0.55 * abs(u)) * (0.72 + 0.5 * float(h(i, 1, sem)))
            x = cx + u * larg / 2 * (0.86 - 0.12 * k)
            r = larg / n * 0.72 * f
            t.poli([(x - r, base), (x - r * 0.95, base - a * 0.38), (x + 1.4 * (float(h(i, 2, sem)) - 0.5), base - a),
                    (x + r * 0.95, base - a * 0.34), (x + r, base)], cor)


def lenha(t, cx, base, larg):
    t.traco([(cx - larg / 2, base - 2), (cx + larg / 2 - 3, base - 5)], 2.6, CARVALHO[0])
    t.traco([(cx - larg / 2, base - 2.6), (cx + larg / 2 - 3, base - 5.6)], 1.4, CARVALHO[2])
    t.traco([(cx + larg / 2, base - 2), (cx - larg / 2 + 3, base - 5)], 2.6, CARVALHO[0])
    t.traco([(cx + larg / 2, base - 2.6), (cx - larg / 2 + 3, base - 5.6)], 1.4, CARVALHO[3])
    for s in (-1, 1):
        t.elipse(cx + s * larg / 2, base - 2.4, 2.4, 2.4, CARVALHO[5])
        t.elipse(cx + s * larg / 2, base - 2.4, 1.1, 1.1, CARVALHO[2])


# =========================================================================== móveis
def _movel(nome):
    w, alt, meia, prof = MEDIDAS.SPRITES[nome]
    t = Tela(w, alt)
    return t, w // 2 - meia + 1, w // 2 + meia - 1, alt - 1, prof       # x0, x1 e base do corpo (sem o contorno)


def _pernas(t, x0, x1, y0, base, rampa, larg=7, fundo=True):
    """Vão escuro por baixo do tampo e pernas nas pontas."""
    if fundo:
        t.ret(x0 + 2, y0, x1 - 2, base - 3, ESCURO)
        t.ret(x0 + larg, base - 6, x1 - larg, base - 3, VAO)
    for x in (x0, x1 - larg):
        t.face(x, y0, x + larg, base, rampa, 3, 5, vert=True)
        t.ret(x + 1, y0 + 1, x + 2, base - 1, rampa[4])


def lareira():
    t, x0, x1, base, _ = _movel('hearth')
    cx = t.w // 2
    t.blocos(t.mp([(cx - 24, 1), (cx + 24, 1), (cx + 32, 28), (cx - 32, 28)]), PEDRA, 4, 11, 15, 8)
    t.blocos(t.mr(x0 + 5, 30, x1 - 5, base - 8), PEDRA, 4, 12, 15, 9)
    # boca em arco com aduelas claras
    ab = t.mr(cx - 23, 62, cx + 23, base - 8) | t.me(cx, 62, 23, 14)
    ar = (t.mr(cx - 29, 62, cx + 29, base - 8) | t.me(cx, 62, 29, 20)) & ~ab
    ang = np.arctan2(t.Y - 62, t.X - cx)
    n = np.where(t.Y < 62, np.floor((ang + np.pi) / (np.pi / 9)), 20 + (t.yy - 62) // 9).astype(int)
    t.bandas(ar, PEDRA, 5 - (n % 2))
    t.pintar(ar & ((n != _viz(n, 1, 0)) | (n != _viz(n, 0, 1))), PEDRA[2])
    t.pintar(ab, ESCURO)
    fundo = ab & (t.yy > 58) & (t.xx > cx - 19) & (t.xx < cx + 19)
    t.blocos(fundo, TIJOLO, 1, 13, 10, 6)
    t.pintar(t.borda(ab), PEDRA[0])
    lenha(t, cx, base - 9, 32)
    chamas(t, cx, base - 11, 30, 34, 3)
    lenha(t, cx, base - 7, 24)
    # soleira da lareira e prateleira de madeira
    t.ret(x0, base - 9, x1, base, PEDRA[1])
    t.blocos(t.mr(x0, base - 9, x1, base - 3), PEDRA, 5, 14, 23, 20)
    t.ret(x0, base - 9, x1, base - 8, PEDRA[6])
    t.ret(x0, base - 3, x1, base - 2, PEDRA[2])
    t.face(x0, 26, x1, 36, CARVALHO, 4, 15, 4)
    t.ret(x0 + 5, 36, x1 - 5, 39, PEDRA[1])
    vela(t, x0 + 9, 25, 6)
    vela(t, x1 - 10, 25, 4)
    pote(t, cx - 20, 26, AZUL, 11, 11)
    t.mapa(cx - 4, 12, ['...ooooo...', '..oggggio..', '.oggpppgio.', 'ogppppkpgio', 'ogpppkppgio', 'ogpkkpppgio',
                        'ogppppppgio', '.oggpppgio.', '..oggggio..', '.ooooooooo.', 'offffffffoo', 'ooooooooooo'],
           {'o': CARVALHO[0], 'g': CARVALHO[4], 'i': CARVALHO[2], 'p': PANO[3], 'k': ESCURO, 'f': CARVALHO[3]})
    pote(t, cx + 13, 26, TIJOLO, 10, 9)
    t.contornar()
    return t.img


def cama():
    t, x0, x1, base, prof = _movel('bed')
    r = CARVALHO
    # cabeceira com almofadas entalhadas e postes
    t.face(x0 + 3, 5, x1 - 3, 34, r, 3, 21)
    t.pintar(t.me(40, 9, 30, 8) & (t.yy < 9), r[0])
    t.pintar(t.me(40, 9.5, 29, 7) & (t.yy < 10), r[4])
    for i in range(3):
        t.almofada(x0 + 9 + i * 20, 11, x0 + 26 + i * 20, 28, r, 3, 22 + i)
    for x in (x0, x1 - 7):
        t.face(x, 4, x + 7, 40, r, 4, 23, vert=True)
        t.elipse(x + 3.5, 4, 4, 3.6, r[0])
        t.elipse(x + 3.5, 3.7, 3, 2.6, r[5])
    # colchão e almofada
    t.ret(x0 + 3, 30, x1 - 3, 98, PANO[1])
    t.ret(x0 + 4, 30, x1 - 4, 98, PANO[3])
    t.ret(x0 + 3, 30, x1 - 3, 32, PANO[0])
    for px in (x0 + 7, x0 + 38):
        m = R.sd_poligono(t.X, t.Y, [(px + 3, 35), (px + 26, 35), (px + 27, 45), (px + 2, 45)]) <= 2.5
        t.pintar(m, PANO[0])
        m2 = m & _viz(m, 0, 1) & _viz(m, 1, 0) & _viz(m, -1, 0)
        t.pintar(m2, PANO[3])
        t.pintar(m2 & (t.yy < 42) & (t.xx < px + 24), PANO[4])
        t.traco([(px + 8, 43), (px + 13, 41)], 0.6, PANO[1])
        t.traco([(px + 18, 44), (px + 22, 42)], 0.6, PANO[1])
    # colcha de retalhos com dobra branca
    cm = t.mr(x0 + 1, 50, x1 - 1, 102)
    pad = [VERMELHO, PANO, AZUL, PANO]
    cx_, cy_ = (t.xx - x0 - 1) // 12, (t.yy - 56) // 12
    k = (cx_ + cy_ * 1) % 4
    a, d = (t.xx - x0 - 1) % 12, (t.yy - 56) % 12
    for i, rr in enumerate(pad):
        mm = cm & (k == i)
        t.pintar(mm, rr[2])
        t.pintar(mm & ((a == 0) | (d == 0)), rr[3])
        t.pintar(mm & ((a == 11) | (d == 11)), rr[1])
        cruz = (np.abs(a - 5.5) + np.abs(d - 5.5))
        t.pintar(mm & (cruz < 4), pad[(i + 1) % 4][3] if i % 2 else OURO[3])
        t.pintar(mm & (cruz < 2), rr[1])
    t.ret(x0 + 1, 50, x1 - 1, 57, PANO[1])
    t.ret(x0 + 1, 50, x1 - 1, 55, PANO[4])
    t.ret(x0 + 1, 53, x1 - 1, 54, VERMELHO[3])
    t.tinta(cm & ((t.xx < x0 + 5) | (t.xx >= x1 - 5)), (0.80, 0.76, 0.82))
    t.tinta(cm & (t.yy >= 92), (0.86, 0.82, 0.86))
    # pés da cama
    t.face(x0 + 2, 94, x1 - 2, base - 1, r, 3, 25)
    t.almofada(x0 + 11, 99, 39, base - 4, r, 3, 26)
    t.almofada(41, 99, x1 - 11, base - 4, r, 3, 27)
    for x in (x0, x1 - 8):
        t.face(x, 90, x + 8, base, r, 4, 28, vert=True)
        t.elipse(x + 4, 90, 4.4, 3.6, r[0])
        t.elipse(x + 4, 89.6, 3.4, 2.6, r[5])
    t.contornar()
    return t.img


def mesa():
    t, x0, x1, base, prof = _movel('table')
    _pernas(t, x0 + 1, x1 - 1, 34, base, CARVALHO)
    t.face(x0 + 3, 34, x1 - 3, 41, CARVALHO, 2, 31)
    tampo = R.sd_poligono(t.X, t.Y, [(x0 + 3, 9), (x1 - 3, 9), (x1 - 3, 33), (x0 + 3, 33)]) <= 3
    t.madeira(tampo, CARVALHO, 5, 32, 7, y0=6)
    t.pintar(tampo & (t.yy >= 34), CARVALHO[1])
    t.pintar(tampo & (t.yy == 33), CARVALHO[3])
    # toalha a meio, com pontas de renda sobre a frente
    t.ret(22, 6, 66, 42, PANO[1])
    t.ret(23, 6, 65, 41, PANO[3])
    t.ret(23, 35, 65, 41, PANO[2])
    for x in range(23, 65, 4):
        t.ret(x, 41, x + 2, 43, PANO[2])
    for x in (25, 62):
        t.ret(x, 6, x + 1, 41, VERMELHO[3])
    t.ret(23, 38, 65, 39, VERMELHO[2])
    pao(t, 37, 15)
    prato(t, 31, 27, (VERDE[3], VERDE[4]))
    prato(t, 56, 27, (TIJOLO[3], OURO[3]))
    caneca(t, 9, 18)
    vela(t, 74, 21, 6)
    t.mapa(56, 9, ['.rr.g', 'rRrrg', 'rrrr.', '.rr..'], {'r': VERMELHO[2], 'R': VERMELHO[4], 'g': VERDE[2]})
    t.contornar()
    return t.img


def banquinho():
    t, x0, x1, base, _ = _movel('stool')
    t.ret(x0 + 3, 13, x1 - 3, base - 3, ESCURO)
    for x in (x0, x1 - 5):
        t.face(x, 12, x + 5, base, CARVALHO, 3, 41, vert=True)
    t.face(x0 + 3, 20, x1 - 3, 24, CARVALHO, 3, 42)
    t.elipse(15, 10.5, 13, 8.5, CARVALHO[1])
    t.elipse(15, 8.5, 13, 7.5, CARVALHO[3])
    t.elipse(15, 8.5, 11.4, 6.2, VERMELHO[1])
    t.elipse(15, 7.8, 10.6, 5.4, VERMELHO[2])
    t.elipse(13, 6.6, 6.5, 2.8, VERMELHO[3])
    t.contornar()
    return t.img


def roupeiro():
    t, x0, x1, base, _ = _movel('wardrobe')
    r = NOGUEIRA
    t.face(x0 + 3, 12, x1 - 3, base - 4, r, 3, 51)
    # cornija arqueada
    t.pintar(t.me(32, 13, 29, 12) & (t.yy < 13), r[0])
    t.pintar(t.me(32, 13, 28, 11) & (t.yy < 13), r[3])
    t.pintar(t.me(32, 13, 28, 11) & ~t.me(32, 15, 27, 11) & (t.yy < 13), r[5])
    t.mapa(26, 5, ['...oyo...', '.oyoyoyo.', 'oyyyYyyyo', '.oyoyoyo.', '...oyo...'], {'o': OURO[0], 'y': OURO[2], 'Y': OURO[4]})
    t.face(x0, 12, x1, 18, r, 4, 52)
    for k, (a, b) in enumerate(((x0 + 5, 31), (33, x1 - 5))):
        t.face(a, 20, b, 76, r, 4, 53 + k)
        t.almofada(a + 4, 25, b - 4, 46, r, 3, 55 + k)
        t.almofada(a + 4, 50, b - 4, 72, r, 3, 57 + k)
        c = (a + b) // 2
        t.mapa(c - 3, 31, ['..a..', '.aba.', 'abcba', '.aba.', '..a..', '..a..', '..a..'], {'a': r[5], 'b': r[4], 'c': OURO[2]})
    for x in (28, 34):
        t.ret(x, 46, x + 2, 52, OURO[0])
        t.ret(x, 46, x + 1, 50, OURO[3])
    t.face(x0 + 5, 78, x1 - 5, 95, r, 4, 59)
    t.almofada(x0 + 9, 81, x1 - 9, 92, r, 3, 60)
    for x in (22, 40):
        t.ret(x, 85, x + 4, 88, OURO[0])
        t.ret(x, 85, x + 4, 86, OURO[3])
    t.face(x0, 95, x1, base, r, 3, 61)
    t.contornar()
    return t.img


def planta():
    t, x0, x1, base, _ = _movel('plant')
    m = t.mp([(x0, 33), (x1, 33), (x1 - 2, base), (x0 + 2, base)])
    t.pintar(m, TIJOLO[3])
    t.pintar(m & (t.xx < 9), TIJOLO[4])
    t.pintar(m & (t.xx > 22), TIJOLO[2])
    t.pintar(m & (t.yy >= base - 2), TIJOLO[1])
    for x in range(x0, x1, 6):
        t.pintar(m & t.mp([(x, 45), (x + 3, 41), (x + 6, 45), (x + 3, 48)]), TIJOLO[5])
        t.pintar(m & t.mp([(x + 1.5, 45), (x + 3, 43), (x + 4.5, 45), (x + 3, 47)]), AZUL[2])
    t.ret(x0 - 1, 32, x1 + 1, 38, TIJOLO[2])
    t.ret(x0 - 1, 32, x1 + 1, 35, TIJOLO[5])
    t.ret(x0 + 2, 32, x1 - 2, 34, NOGUEIRA[0])
    for i, (x, y, rx, ry, b) in enumerate(((10, 24, 6, 5, 2), (24, 24, 6, 5, 2), (17, 10, 7.5, 5, 4), (11, 17, 6, 5, 3), (23.5, 17, 6, 5, 3), (17, 23, 7, 6, 4))):
        cacho(t, x, y, rx, ry, b, 700 + i * 9, PLANTA, comp=7.4, larg=4.6, bico=0.8)
    for x, y in ((13, 14), (22, 20), (17, 6), (9, 23)):
        t.mapa(x - 1, y - 1, ['.a.', 'aba', '.a.'], {'a': PANO[4], 'b': OURO[3]})
    t.contornar()
    return t.img


def arca():
    t, x0, x1, base, _ = _movel('chest')
    r = MOGNO
    tampa = t.mr(x0, 9, x1, 20) | (t.me(24, 10, 21, 9) & (t.yy < 10))
    t.pintar(tampa, r[1])
    t.madeira(tampa, r, 4, 71, 6, True, x0=x0)
    t.ret(x0, 17, x1, 20, r[1])
    t.face(x0, 20, x1, base, r, 3, 72, 6, True)
    for x in (x0, x1 - 5):                 # cintas de ferro
        m = (tampa | t.mr(x0, 20, x1, base)) & (t.xx >= x) & (t.xx < x + 5)
        t.pintar(m, FERRO[2])
        t.pintar(m & (t.xx == x), FERRO[4])
        t.pintar(m & (t.xx == x + 4), FERRO[0])
        for y in (11, 25, 33):
            t.ret(x + 2, y, x + 3, y + 1, FERRO[5])
    for y in (11, 32):                             # cintas de ferro ao comprido
        t.ret(x0, y, x1, y + 4, FERRO[1])
        t.ret(x0, y, x1, y + 1, FERRO[4])
        t.ret(x0, y + 3, x1, y + 4, FERRO[0])
        for x in range(x0 + 2, x1, 8):
            t.ret(x, y + 1, x + 1, y + 2, FERRO[5])
    t.ret(x0, 19, x1, 21, ESCURO)
    t.mapa(19, 15, ['.oooooooo.', 'ogyyyyyygo', 'ogYyyyyygo', 'ogyyooyygo', 'ogyyooyygo', 'ogyyyoyygo', '.oggggggo.', '..oooooo..'],
           {'o': OURO[0], 'g': OURO[1], 'y': OURO[3], 'Y': OURO[4]})
    t.contornar()
    return t.img


def fornalha():
    t, x0, x1, base, _ = _movel('furnace')
    cx = t.w // 2
    # campânula de chapa e corpo de tijolo
    camp = t.mp([(cx - 21, 1), (cx + 21, 1), (cx + 42, 46), (cx - 42, 46)])
    t.bandas(camp, FERRO, np.where(np.abs(t.X - cx + 8) < 6 + (t.Y * 0.25), 3, 2) - (t.X > cx + 10 + t.Y * 0.35))
    for y in (14, 30):
        t.pintar(camp & (t.yy == y), FERRO[0])
        t.pintar(camp & (t.yy == y + 1), FERRO[4])
        t.pintar(camp & (t.yy == y + 3) & (t.xx % 7 == 0), FERRO[5])
    t.face(cx - 44, 44, cx + 44, 51, FERRO, 3)
    t.blocos(t.mr(x0 + 3, 51, x1 - 3, base), TIJOLO, 3, 201, 13, 7)
    ab = t.mr(cx - 25, 74, cx + 25, 104) | (t.me(cx, 74, 25, 15) & (t.yy < 74))
    ar = (t.mr(cx - 31, 74, cx + 31, 104) | (t.me(cx, 74, 31, 21) & (t.yy < 74))) & ~ab
    n = np.where(t.Y < 74, np.floor((np.arctan2(t.Y - 74, t.X - cx) + np.pi) / (np.pi / 10)), 20 + (t.yy - 74) // 8).astype(int)
    t.bandas(ar, PEDRA, 4 - (n % 2))
    t.pintar(ar & ((n != _viz(n, 1, 0)) | (n != _viz(n, 0, 1))), PEDRA[1])
    t.pintar(ab, ESCURO)
    t.blocos(ab & (t.yy > 66) & (t.xx > cx - 21) & (t.xx < cx + 21), TIJOLO, 1, 202, 10, 6)
    chamas(t, cx, 98, 40, 34, 5)
    for i in range(11):                                   # brasas
        x = cx - 22 + i * 4.4
        t.elipse(x, 100 - (i % 3), 3.4, 3.0, FOGO[0])
        t.elipse(x - 0.4, 99.4 - (i % 3), 2.3, 1.8, FOGO[2 + i % 2])
    t.pintar(t.borda(ab), PEDRA[0])
    # bancada de pedra da frente e cinzeiro
    t.ret(x0, 104, x1, base, PEDRA[1])
    t.blocos(t.mr(x0, 104, x1, 110), PEDRA, 5, 203, 25, 30)
    t.ret(x0, 104, x1, 105, PEDRA[6])
    t.ret(x0, 110, x1, 111, PEDRA[0])
    t.blocos(t.mr(x0 + 1, 111, x1 - 1, base), PEDRA, 3, 204, 17, 8)
    t.face(cx - 13, 113, cx + 13, base - 2, FERRO, 2)
    for x in range(cx - 10, cx + 10, 5):
        t.ret(x, 116, x + 3, base - 4, ESCURO)
        t.ret(x, 121, x + 3, base - 4, FOGO[1])
    # tenaz e atiçador pousados
    for x, c in ((x0 + 7, FERRO), (x1 - 9, FERRO)):
        t.ret(x, 68, x + 3, 104, c[0])
        t.ret(x, 68, x + 2, 103, c[4])
        t.elipse(x + 1.5, 68, 3.4, 3.4, c[0])
        t.elipse(x + 1.5, 68, 1.6, 1.6, TIJOLO[2])
    t.contornar()
    return t.img


def bigorna():
    t, x0, x1, base, _ = _movel('anvil')
    # cepo largo com cintas
    t.madeira((x0, 28, x1, base), CARVALHO, 3, 211, 7, True)
    t.elipse(30, 28, 25, 6, CARVALHO[1])
    t.elipse(30, 27, 25, 5.6, CARVALHO[5])
    t.elipse(30, 27, 20, 4, CARVALHO[4])
    t.ret(x0, 36, x1, 40, FERRO[1])
    t.ret(x0, 36, x1, 37, FERRO[4])
    for x in range(x0 + 4, x1, 10):
        t.ret(x, 38, x + 1, 39, FERRO[5])
    t.ret(x0, base - 1, x1, base, CARVALHO[0])
    corpo = t.mp([(3, 8), (18, 5), (56, 5), (56, 13), (42, 15), (38, 21), (44, 28), (16, 28), (22, 21), (19, 15), (9, 13)])
    t.pintar(corpo, FERRO[2])
    t.pintar(corpo & (t.yy >= 14) & (t.xx > 30), FERRO[1])
    t.pintar(corpo & (t.yy >= 24), FERRO[3])
    t.pintar(corpo & (t.yy < 8), FERRO[4])
    t.pintar(corpo & (t.yy < 8) & (t.xx > 18) & (t.xx < 44), FERRO[5])
    t.pintar(t.borda(corpo), FERRO[0])
    t.ret(19, 5, 55, 6, FERRO[5])
    # martelo pousado
    t.traco([(34, 4.5), (52, 3.0)], 1.4, CARVALHO[1])
    t.traco([(34, 4.0), (52, 2.6)], 0.7, CARVALHO[5])
    t.face(28, 1, 36, 8, FERRO, 3)
    t.contornar()
    return t.img


def bancada():
    t, x0, x1, base, prof = _movel('workbench')
    r = CARVALHO
    _pernas(t, x0 + 1, x1 - 1, 44, base, r, 9)
    t.madeira((x0 + 10, 62, x1 - 10, 68), r, 3, 221, 6)          # prateleira de baixo
    t.ret(x0 + 10, 67, x1 - 10, 68, r[0])
    for x, c in ((x0 + 14, 3), (x0 + 30, 4), (x0 + 60, 3)):      # toros e caixa
        t.elipse(x + 5, 57, 5.5, 5.5, r[0])
        t.elipse(x + 5, 57, 4.4, 4.4, r[c + 1])
        t.elipse(x + 5, 57, 2.2, 2.2, r[c - 1])
    t.face(x0 + 74, 52, x0 + 94, 62, NOGUEIRA, 4)
    t.face(x0 + 2, 43, x1 - 2, 51, r, 2, 222)
    for x in (30, 72):
        t.almofada(x, 44, x + 20, 50, r, 3, 223)
        t.ret(x + 8, 46, x + 12, 48, OURO[3])
    t.madeira((x0, 7, x1, 43), r, 5, 224, 9)
    t.ret(x0, 41, x1, 43, r[2])
    t.ret(x0, 43, x1, 44, r[0])
    # torno, serrote, plaina, tábua a meio corte, aparas
    t.face(x0 + 2, 29, x0 + 18, 41, FERRO, 3)
    t.ret(x0 + 9, 24, x0 + 11, 46, FERRO[1])
    t.ret(x0 + 4, 45, x0 + 16, 47, r[1])
    t.ret(x0 + 4, 33, x0 + 16, 34, FERRO[0])
    t.madeira((26, 14, 88, 22), r, 6, 225, 8)
    t.ret(26, 22, 88, 24, r[1])
    t.ret(26, 13, 88, 14, r[1])
    lam = t.mp([(52, 9), (57, 6), (84, 20), (82, 27)])
    t.pintar(lam, FERRO[4])
    t.pintar(lam & t.mp([(52, 9), (54, 7), (83, 24), (82, 27)]), FERRO[2])
    t.pintar(t.borda(lam), FERRO[0])
    t.traco([(82, 20), (90, 22), (89, 29), (82, 27)], 2.3, r[0])
    t.traco([(83, 21), (89, 23), (88, 28), (83, 27)], 1.2, VERMELHO[3])
    t.face(34, 28, 58, 37, NOGUEIRA, 4)
    t.poli([(44, 24), (49, 24), (47, 30), (43, 30)], FERRO[4])
    t.elipse(38, 28, 2.6, 2.6, NOGUEIRA[0])
    t.elipse(38, 27.6, 1.7, 1.7, NOGUEIRA[5])
    for x, y in ((64, 32), (70, 35), (62, 37), (28, 26), (76, 31), (67, 28)):
        t.mapa(x, y, ['.aa.', 'a..b', '.bb.'], {'a': r[6], 'b': PANO[1]})
    caneca(t, 97, 27, NOGUEIRA)
    t.mapa(94, 10, ['.p.p.g.', '.p.p.g.', 'ooooooo', 'obbbbao', 'obbbbao', 'obbbbao', 'ooooooo'], {'p': FERRO[4], 'g': OURO[3], 'o': r[0], 'b': TIJOLO[4], 'a': TIJOLO[2]})
    t.contornar()
    return t.img


def _caixote(t, x0, y0, x1, y1, topo, r, sem):
    t.madeira((x0, y0, x1, y0 + topo), r, 5, sem, 5)
    t.ret(x0, y0, x1, y0 + 1, r[6])
    t.ret(x0, y0 + topo - 1, x1, y0 + topo, r[0])
    a = y0 + topo
    t.madeira((x0, a, x1, y1), r, 3, sem + 1, 6)
    for x in (x0, x1 - 6):
        t.face(x, a, x + 6, y1, r, 4, sem + 2, vert=True)
    m = t.mr(x0 + 6, a + 5, x1 - 6, y1 - 5) & (R.sd_traco(t.X, t.Y, [(x0 + 6, y1 - 5), (x1 - 6, a + 5)], 3, 3) <= 0)
    t.pintar(m, r[0])
    t.pintar(m & _viz(m, 0, 1) & _viz(m, 0, -1), r[4])
    t.face(x0, a, x1, a + 6, r, 4, sem + 3)
    t.face(x0, y1 - 6, x1, y1, r, 4, sem + 4)
    for x in (x0 + 2, x1 - 4):
        for y in (a + 2, y1 - 4):
            t.ret(x, y, x + 2, y + 2, r[0])


def caixotes():
    t, x0, x1, base, prof = _movel('crates')
    _caixote(t, x0, 28, x1, base, 13, CARVALHO, 231)
    _caixote(t, x0 + 4, 3, x0 + 32, 35, 9, NOGUEIRA, 236)
    # saco encostado, em cima do caixote grande
    m = t.me(44, 30, 9, 9) | t.mr(41, 18, 47, 24)
    t.pintar(m, PANO[1])
    t.pintar(m & (t.X < 45) & (t.Y < 34), PANO[2])
    t.pintar(t.borda(m), NOGUEIRA[1])
    t.ret(40, 22, 48, 24, VERMELHO[2])
    t.contornar()
    return t.img


def barril():
    t, x0, x1, base, _ = _movel('barrel')
    v = (t.Y - 26) / 22
    meia = 14.6 + 1.6 * (1 - v ** 2)
    m = (np.abs(t.X - 18) <= meia) & (t.yy >= 8) & (t.yy < base)
    u = np.floor((t.X - 18) / meia * 3.5 + 3.5).astype(int)
    t.bandas(m, CARVALHO, np.array([2, 4, 4, 3, 3, 2, 2, 1])[np.clip(u, 0, 7)] + (suave(t.X * 1.3, t.Y * 0.2, 1.7, 241) > 0.8))
    t.pintar(m & (u != _viz(u, 1, 0)), CARVALHO[1])
    for y in (13, 24, 38):
        c = m & (t.yy >= y) & (t.yy < y + 4)
        t.pintar(c, FERRO[2])
        t.pintar(c & (t.yy == y), FERRO[4])
        t.pintar(c & (t.X > 25), FERRO[1])
        t.pintar(c & (t.yy == y + 3), FERRO[0])
    t.elipse(18, 8.5, 15, 7, CARVALHO[1])
    t.elipse(18, 7.5, 15, 6.5, CARVALHO[5])
    t.elipse(18, 7.8, 12.6, 4.9, CARVALHO[1])
    m = t.me(18, 8.2, 12, 4.5)
    t.madeira(m, CARVALHO, 4, 242, 5, True, x0=1)
    t.elipse(21, 8, 2, 1.4, NOGUEIRA[0])
    t.contornar()
    return t.img


def tina():
    t, x0, x1, base, _ = _movel('trough')
    m = t.mr(x0, 9, x1, base)
    t.madeira(m, CARVALHO, 3, 251, 8, True)
    t.ret(x0, 9, x1, 10, CARVALHO[0])
    b = R.sd_poligono(t.X, t.Y, [(x0 + 4, 6), (x1 - 4, 6), (x1 - 4, 14), (x0 + 4, 14)]) <= 4
    t.pintar(b, CARVALHO[5])
    t.pintar(b & (t.yy > 15), CARVALHO[2])
    a = R.sd_poligono(t.X, t.Y, [(x0 + 7, 7), (x1 - 7, 7), (x1 - 7, 12), (x0 + 7, 12)]) <= 3
    t.pintar(a, AGUA[0])
    t.pintar(a & (t.yy > 5), AGUA[1])
    on = suave(t.X * 0.4, t.Y * 1.6, 2.4, 252)
    t.pintar(a & (t.yy > 6) & (on > 0.60), AGUA[2])
    t.pintar(a & (t.yy > 6) & (on > 0.82), AGUA[3])
    t.ret(x0, 22, x1, 26, FERRO[2])
    t.ret(x0, 22, x1, 23, FERRO[4])
    t.ret(x0, 25, x1, 26, FERRO[0])
    for x in range(x0 + 5, x1, 12):
        t.ret(x, 24, x + 1, 25, FERRO[5])
    t.ret(x0, base - 2, x1, base, CARVALHO[1])
    # pano pendurado
    t.ret(50, 9, 61, 25, PANO[0])
    t.ret(51, 9, 60, 24, PANO[3])
    t.ret(51, 20, 60, 22, AZUL[2])
    t.ret(55, 11, 56, 24, PANO[1])
    t.contornar()
    return t.img


def suporte():
    """Suporte de ferramentas: painel de tábuas com machado, picareta, martelo, serra e pá."""
    t, x0, x1, base, _ = _movel('rack')
    r = NOGUEIRA
    t.madeira((x0 + 5, 10, x1 - 5, base - 4), r, 2, 261, 9, True)
    for y in (18, 66):
        t.face(x0 + 3, y, x1 - 3, y + 6, r, 4, 262)
    for x in (x0, x1 - 7):
        t.face(x, 4, x + 7, base, r, 4, 263, vert=True)
        t.elipse(x + 3.5, 4, 4, 3, r[0])
        t.elipse(x + 3.5, 3.8, 3, 2.1, r[6])

    def cabo(x, y0, y1):
        t.ret(x - 2, y0, x + 2, y1, CARVALHO[0])
        t.ret(x - 1, y0, x + 1, y1 - 1, CARVALHO[4])
        t.ret(x - 1, y0, x, y1 - 1, CARVALHO[6])

    def metal(pts):
        m = t.mp(pts)
        t.pintar(m, FERRO[3])
        t.pintar(m & ~_viz(m, 0, -3), FERRO[5])
        t.pintar(m & ~_viz(m, 0, 2), FERRO[2])
        t.pintar(t.borda(m), FERRO[0])
    cabo(17, 14, 82)                                     # machado
    metal([(14, 16), (20, 16), (27, 11), (28, 31), (20, 26), (14, 26)])
    cabo(37, 12, 84)                                     # picareta
    metal([(26, 25), (31, 14), (37, 10), (44, 13), (50, 23), (43, 18), (37, 17), (31, 19)])
    cabo(55, 24, 78)                                     # martelo
    metal([(47, 13), (63, 13), (63, 25), (47, 25)])
    cabo(66, 14, 60)                                     # pá
    metal([(61, 54), (71, 54), (71, 68), (66, 75), (61, 68)])
    for x in (17, 37, 55, 66):
        t.ret(x - 3, 45, x + 3, 48, NOGUEIRA[0])
        t.ret(x - 3, 45, x + 3, 46, OURO[2])
    t.face(x0 + 2, base - 11, x1 - 2, base, r, 4, 264)
    t.contornar()
    return t.img


def balcao():
    t, x0, x1, base, prof = _movel('counter')
    r = CARVALHO
    t.face(x0 + 3, 32, x1 - 3, base, r, 2, 271)
    n = 5
    larg = (x1 - x0 - 10) // n
    for i in range(n):
        a = x0 + 6 + i * larg
        t.almofada(a, 38, a + larg - 4, base - 7, r, 3, 272 + i)
        if i % 2 == 0:
            c = a + larg // 2 - 2
            t.mapa(c - 4, 41, ['...o...', '..oyo..', '.oyYyo.', '..oyo..', '...o...'], {'o': OURO[0], 'y': OURO[2], 'Y': OURO[4]})
    t.face(x0 + 1, base - 6, x1 - 1, base, r, 2, 278)
    t.madeira((x0, 7, x1, 31), r, 5, 279, 8)
    t.ret(x0, 6, x1, 7, r[6])
    t.ret(x0, 30, x1, 34, r[3])
    t.ret(x0, 30, x1, 31, r[6])
    t.ret(x0, 34, x1, 36, r[0])
    # miudezas: baixas ao centro, para não taparem o morador
    t.ret(68, 13, 98, 28, NOGUEIRA[0])                     # livro de contas aberto
    t.ret(69, 12, 97, 26, PANO[3])
    t.ret(82, 12, 84, 26, PANO[0])
    for y in range(15, 25, 3):
        t.ret(72, y, 80, y + 1, PANO[0])
        t.ret(86, y, 94 - y % 4, y + 1, PANO[0])
    t.traco([(98, 24), (106, 12)], 0.9, PANO[4])
    t.traco([(103, 16), (107, 10)], 1.8, AZUL[3])
    for x, y in ((112, 25), (117, 27), (114, 22), (122, 24), (109, 28)):  # moedas
        t.elipse(x, y, 3.2, 2.2, OURO[0])
        t.elipse(x, y - 0.6, 2.4, 1.5, OURO[3])
    m = t.me(133, 19, 7.5, 7) | t.mr(130, 8, 137, 14)                     # bolsa
    t.pintar(m, NOGUEIRA[4])
    t.pintar(m & (t.X < 132) & (t.Y < 21), NOGUEIRA[6])
    t.pintar(t.borda(m), NOGUEIRA[0])
    t.ret(129, 12, 138, 14, OURO[2])
    vela(t, 153, 25, 8)
    frasco(t, 12, 26, VERDE, 15)
    frasco(t, 21, 28, VERMELHO, 13)
    caneca(t, 32, 19)
    caneca(t, 44, 16)
    t.contornar()
    return t.img


def _estante(nome, r):
    t, x0, x1, base, _ = _movel(nome)
    t.face(x0 + 2, 6, x1 - 2, base - 6, r, 2, 281)
    t.ret(x0 + 6, 13, x1 - 6, base - 10, r[0])
    for x in (x0 + 2, x1 - 8):
        t.face(x, 8, x + 6, base - 4, r, 4, 282, vert=True)
    t.face(x0, 3, x1, 13, r, 4, 283)
    t.ret(x0 + 2, 9, x1 - 2, 10, r[2])
    t.face(x0, base - 11, x1, base, r, 3, 284)
    return t, x0 + 8, x1 - 8, base


def estante():
    """Estante de mercadorias: frascos, potes, sacos e caixas."""
    t, a, b, base = _estante('shelf', CARVALHO)
    linhas = (38, 63, 88)
    for y in linhas:
        t.face(a, y, b, y + 5, CARVALHO, 4, y)
    t.ret(a, 96, b, base - 11, ESCURO)
    x = a + 2
    for cor, alt in ((VERMELHO, 15), (AZUL, 13), (VERDE, 17), (OURO, 13), (AZUL, 16)):
        frasco(t, x, 38, cor, alt)
        x += 10
    pote(t, a + 1, 63, TIJOLO, 15, 15)
    pote(t, a + 18, 63, AZUL, 12, 12)
    for k in range(3):                                    # rolos de tecido
        t.elipse(a + 37 + (k % 2) * 9 - (k == 2) * 5 + (k == 2) * 0, 58 - (k == 2) * 8, 5, 5, (VERMELHO, VERDE, AZUL)[k][0])
        t.elipse(a + 37 + (k % 2) * 9 - (k == 2) * 5, 58 - (k == 2) * 8, 4, 4, (VERMELHO, VERDE, AZUL)[k][3])
        t.elipse(a + 37 + (k % 2) * 9 - (k == 2) * 5, 58 - (k == 2) * 8, 1.6, 1.6, (VERMELHO, VERDE, AZUL)[k][1])
    t.face(a + 1, 74, a + 22, 88, NOGUEIRA, 4, 7, 7)      # caixa com fruta
    for i in range(5):
        t.elipse(a + 4.5 + i * 3.6, 73.5 - (i % 2), 2.6, 2.6, VERMELHO[0])
        t.elipse(a + 4.2 + i * 3.6, 73.0 - (i % 2), 1.7, 1.7, VERMELHO[4 if i % 2 else 3])
    for x in (a + 31, a + 43):                            # saquinhos
        m = t.me(x, 82, 6.5, 6.5) | t.mr(x - 2, 73, x + 2, 78)
        t.pintar(m, PANO[1])
        t.pintar(m & (t.X < x + 1) & (t.Y < 84), PANO[2])
        t.pintar(t.borda(m), NOGUEIRA[1])
        t.ret(x - 3, 76, x + 3, 77, VERMELHO[2])
    t.contornar()
    return t.img


def estante_livros():
    t, a, b, base = _estante('bookcase', NOGUEIRA)
    for i, y in enumerate((32, 53, 74, 95)):
        livros(t, a, b, y, 16, 290 + i)
        t.face(a, y, b, y + 5, NOGUEIRA, 4, y)
    t.mapa(32, 5, ['..oyo..', '.oyYyo.', 'oyyyyyo', '.ooooo.'], {'o': OURO[0], 'y': OURO[2], 'Y': OURO[4]})
    t.contornar()
    return t.img


def mesa_comprida():
    t, x0, x1, base, prof = _movel('longtable')
    r = CARVALHO
    _pernas(t, x0 + 1, x1 - 1, 41, base, r, 10)
    t.face(x0 + 10, 52, x1 - 10, 57, r, 2, 301)
    t.face(x0 + 3, 40, x1 - 3, 46, r, 2, 302)
    t.madeira((x0, 7, x1, 40), r, 5, 303, 8)
    t.ret(x0, 38, x1, 40, r[2])
    t.ret(x0, 40, x1, 41, r[0])
    t.ret(x0, 6, x1, 7, r[6])
    t.ret(x0 + 8, 18, x1 - 8, 29, VERMELHO[1])            # passadeira
    t.ret(x0 + 9, 19, x1 - 9, 28, VERMELHO[2])
    for x in range(x0 + 12, x1 - 10, 8):
        t.mapa(x, 22, ['.y.', 'yYy', '.y.'], {'y': OURO[2], 'Y': OURO[4]})
    # travessa com assado, pratos, canecas, vela
    t.elipse(60, 23, 17, 7.5, FERRO[1])
    t.elipse(60, 22, 16, 6.6, FERRO[4])
    t.elipse(60, 21, 10.5, 6.6, TIJOLO[0])
    t.elipse(60, 20.4, 9.4, 5.6, TIJOLO[3])
    t.elipse(57.5, 18.6, 5.6, 2.8, TIJOLO[5])
    t.traco([(69, 20), (75, 17)], 1.6, PANO[3])
    t.elipse(76, 16.5, 2, 2, PANO[4])
    for x in (47, 72):
        t.elipse(x, 24, 2.8, 2.2, VERDE[3])
    prato(t, 25, 33, (OURO[2], OURO[3]))
    prato(t, 95, 33, (VERDE[3], VERDE[4]))
    prato(t, 25, 13)
    prato(t, 95, 13, (TIJOLO[3], TIJOLO[5]))
    caneca(t, 38, 30)
    caneca(t, 80, 30)
    caneca(t, 36, 8)
    vela(t, 82, 24, 7)
    vela(t, 36, 26, 5)
    pao(t, 54, 31)
    t.contornar()
    return t.img


def secretaria():
    t, x0, x1, base, prof = _movel('desk')
    r = NOGUEIRA
    t.face(x0 + 2, 36, x1 - 2, base, r, 3, 311)
    for a, b in ((x0 + 6, 38), (106, x1 - 6)):            # blocos de gavetas
        for y in (41, 50, 59):
            t.almofada(a, y, b, y + 8, r, 4, 312)
            c = (a + b) // 2
            t.ret(c - 3, y + 3, c + 3, y + 5, OURO[0])
            t.ret(c - 3, y + 3, c + 3, y + 4, OURO[3])
    t.almofada(43, 41, 101, 65, r, 3, 313)
    t.pintar(t.me(72, 53, 11, 10), OURO[0])               # selo dourado
    t.pintar(t.me(72, 53, 10, 9), OURO[2])
    t.pintar(t.me(72, 53, 8, 7.2), AZUL[2])
    t.mapa(67, 49, ['y...y...y', 'yy.yyy.yy', 'yyyyyyyyy', 'yYyYyYyYy', '.yyyyyyy.', '.........', '.yyyyyyy.'], {'y': OURO[3], 'Y': OURO[1]})
    t.face(x0, base - 5, x1, base, r, 2, 314)
    t.madeira((x0, 7, x1, 36), r, 5, 315, 99, junta=False)
    t.ret(x0, 6, x1, 7, r[6])
    t.ret(x0, 34, x1, 37, r[3])
    t.ret(x0, 34, x1, 35, r[6])
    t.ret(x0, 37, x1, 39, r[0])
    t.ret(39, 11, 105, 32, OURO[1])                       # tampo de couro
    t.ret(40, 12, 104, 31, VERDE[1])
    t.ret(40, 12, 104, 13, VERDE[0])
    # pergaminhos, tinteiro, livros, vela, balança
    t.ret(54, 14, 80, 29, PANO[0])
    t.ret(54, 13, 79, 28, PANO[3])
    for y in range(16, 26, 3):
        t.ret(57, y, 75 - y % 5, y + 1, PANO[0])
    t.elipse(75, 25.5, 2.6, 2.4, VERMELHO[2])
    t.ret(84, 17, 98, 27, PANO[1])
    t.ret(84, 16, 97, 26, PANO[4])
    for y in (19, 22):
        t.ret(86, y, 94, y + 1, PANO[0])
    t.ret(44, 21, 50, 28, FERRO[0])
    t.ret(45, 21, 49, 27, FERRO[2])
    t.traco([(47, 21), (52, 9)], 1.7, PANO[1], 1.0)
    t.traco([(47, 20), (51.6, 10)], 1.0, PANO[4], 0.6)
    for k, (c, l) in enumerate(((VERMELHO, 22), (AZUL, 20), (OURO, 17))):
        livro_deitado(t, 9 + k, 23 - 5 * k, l, c)
    vela(t, 120, 27, 8)
    t.elipse(132, 26, 5, 2.4, OURO[0])                    # sineta
    t.poli([(128, 25), (136, 25), (134, 18), (130, 18)], OURO[2])
    t.ret(129, 19, 131, 25, OURO[4])
    t.ret(131, 15, 133, 18, OURO[1])
    t.contornar()
    return t.img


def coluna():
    t, x0, x1, base, _ = _movel('column')
    r = MARMORE
    t.ret(6, 16, 30, 112, r[2])
    for x, n in ((6, 1), (7, 3), (10, 4), (12, 5), (14, 2), (15, 4), (18, 4), (20, 2), (21, 3), (24, 1), (25, 2), (28, 1)):   # caneluras
        t.ret(x, 16, 30, 112, r[n])
    for y, a, b in ((2, x0, x1), (9, x0 + 3, x1 - 3), (104, x0 + 3, x1 - 3), (110, x0 + 1, x1 - 1)):
        t.ret(a, y, b, y + 7, r[1])
        t.ret(a, y, b, y + 5, r[3])
        t.ret(a, y, b, y + 2, r[5])
        t.ret(b - 5, y + 2, b, y + 5, r[2])
    t.ret(x0, 116, x1, base, r[1])
    t.ret(x0, 116, x1, 123, r[4])
    t.ret(x0, 116, x1, 117, r[5])
    t.ret(x1 - 6, 117, x1, 123, r[2])
    t.ret(x0 + 5, 4, x1 - 5, 7, OURO[2])
    t.ret(x0 + 5, 4, x1 - 5, 5, OURO[4])
    # estandarte azul preso à coluna
    m = t.mp([(10, 24), (26, 24), (26, 60), (18, 68), (10, 60)])
    t.pintar(m, AZUL[2])
    t.pintar(m & (t.xx < 13), AZUL[3])
    t.pintar(m & (t.xx > 22), AZUL[1])
    t.pintar(t.borda(m), OURO[2])
    t.ret(7, 22, 29, 25, OURO[1])
    t.ret(7, 22, 29, 23, OURO[4])
    t.mapa(14, 36, ['..y..', '.yYy.', 'yYYYy', '.yYy.', '..y..', '.....', '.yyy.'], {'y': OURO[3], 'Y': OURO[4]})
    # veios
    for pts in ([(9, 78), (13, 84), (12, 90)], [(24, 88), (21, 94), (25, 101)]):
        t.traco(pts, 0.55, r[1])
    t.contornar()
    return t.img


def banco():
    t, x0, x1, base, _ = _movel('bench')
    r = NOGUEIRA
    t.ret(x0 + 5, 24, x1 - 5, base - 2, ESCURO)
    t.face(x0 + 2, 2, x1 - 2, 15, r, 4, 331)               # encosto
    for i in range(5):
        a = x0 + 9 + i * 13
        t.almofada(a, 5, a + 11, 12, r, 3, 332 + i)
    t.ret(x0 + 1, 13, x1 - 1, 25, r[0])                    # assento almofadado
    t.ret(x0 + 5, 13, x1 - 5, 22, AZUL[1])
    t.ret(x0 + 5, 13, x1 - 5, 20, AZUL[2])
    t.ret(x0 + 6, 14, x1 - 6, 15, AZUL[3])
    for x in range(x0 + 14, x1 - 8, 13):
        t.ret(x, 16, x + 2, 18, OURO[3])
    t.face(x0 + 3, 22, x1 - 3, 28, r, 4, 337)
    t.face(x0 + 8, 31, x1 - 8, 35, r, 2, 338)
    for x in (x0, x1 - 7):
        t.face(x, 8, x + 7, base, r, 4, 339, vert=True)
        t.face(x - 0, 8, x + 7, 14, r, 5, 340)
    t.contornar()
    return t.img


# =========================================================================== salas: peças do fundo
class Sala(Tela):
    """Fundo de uma sala: paredes, soalho e luz. Fica 2 px transparente a toda a volta."""
    X0, X1, Y0, Y1 = 3, W - 3, 3, H - 2             # exterior das paredes
    IX0, IX1 = FX0 - 6, FX1 + 6                     # soalho visível (interior das paredes laterais)
    PE = FY0 - 1                                    # 1.ª linha de soalho por baixo da parede de trás
    FR = FY1 + 5                                    # topo da parede da frente
    PORTA = 34                                      # meia abertura da saída

    def __init__(self, tipo):
        super().__init__(W, H)
        self.moveis = MEDIDAS.LAYOUTS[tipo]['furniture']
        self.chao = self.mr(self.IX0, self.PE, self.IX1, self.FR) | self.mr(SAIDA - self.PORTA, self.FR, SAIDA + self.PORTA, self.Y1 - 1)
        self.parede = self.mr(self.IX0, self.Y0 + 9, self.IX1, self.PE)

    def soalho_tabuas(self, rampa, sem, larg=12):
        """Tábuas horizontais com topos desencontrados, veio discreto e três tons próximos."""
        r = (self.yy - self.PE) // larg
        d = (self.yy - self.PE) % larg
        x = self.xx + (h(r, r * 0 + 9, sem) * 110).astype(int)
        c, a = x // 110, x % 110
        q = h(c, r, sem + 1)
        n = 3 + (q > 0.68).astype(int) - (q < 0.30)
        g = suave(self.xx * 0.16 + r * 13.0, d + r * 29.0, 1.5, sem + 2)
        n = n - (g < 0.20) + (g > 0.86)
        n = np.where(d == 0, 4, n)
        n = np.where((d == larg - 1) | (a == 0), 1, n)
        n = np.where(((a == 3) | (a == 107)) & ((d == 3) | (d == larg - 4)), 0, n)
        self.bandas(self.chao, rampa, n)

    def soalho_lajes(self, rampa, sem, bw=40, bh=26, xadrez=None):
        r = (self.yy - self.PE) // bh
        d = (self.yy - self.PE) % bh
        x = self.xx - SAIDA + 20 * bw + bw // 2 + (0 if xadrez else (r % 2) * (bw // 2))
        c, a = x // bw, x % bw
        q = h(c, r, sem)
        mm = suave(self.xx, self.yy, 6.0, sem + 1)
        n = 3 + (q > 0.66).astype(int) - (q < 0.30) + (mm > 0.80) - (mm < 0.18)
        n = np.where((d == 0) | (a == 0), n + 1, n)
        n = np.where((d == bh - 1) | (a == bw - 1), 0, n)
        n = np.where(((d == bh - 2) | (a == bw - 2)) & (n > 0), 2, n)
        self.bandas(self.chao, rampa, n)
        if xadrez:
            self.bandas(self.chao & ((c + r) % 2 == 0), xadrez, n)

    def luz(self, pts, f=(1.11, 1.06, 0.96)):
        self.tinta(self.mp(pts) & self.chao, f)

    def encostos(self):
        """Sombra de borda dura à volta da base dos móveis e ao pé das paredes."""
        m = self.mr(self.IX0, self.PE, self.IX1, self.PE + 6) | self.mr(self.IX0, self.PE, self.IX0 + 4, self.FR)
        for nome, x, y in self.moveis:
            _, _, meia, prof = MEDIDAS.SPRITES[nome]
            m |= R.sd_poligono(self.X, self.Y, [(x - meia + 2, y - prof + 4), (x + meia + 2, y - prof + 4), (x + meia + 2, y), (x - meia + 2, y)]) <= 4.5
        self.tinta(m & self.chao, (0.74, 0.68, 0.74))

    def caixilho(self, rampa, topo, rampa_frente=None):
        """Topo das paredes (visto de cima), faces laterais finas e parede da frente com a abertura."""
        f = rampa_frente or rampa
        p = self.PORTA
        fora = self.mr(self.X0, self.Y0, self.X1, self.Y1)
        frente = self.mr(self.X0, self.FR, SAIDA - p, self.Y1) | self.mr(SAIDA + p, self.FR, self.X1, self.Y1)
        anel = (fora & ~self.mr(self.IX0, self.Y0 + 9, self.IX1, self.FR) & (self.yy < self.FR)) | (frente & (self.yy < self.FR + 9))
        lados = (self.yy > self.Y0 + 9) & (self.yy < self.FR)
        self.madeira(anel & ~lados, topo, 2, 77, 40, False, False)
        self.madeira(anel & lados, topo, 2, 78, 40, True, False)
        self.pintar(anel & ~_viz(anel, 0, -1), topo[4])
        self.pintar(anel & ~_viz(anel, -1, 0), topo[4])
        self.pintar(anel & (~_viz(anel, 0, 1) | ~_viz(anel, 1, 0)), topo[0])
        self.blocos(frente & (self.yy >= self.FR + 9), f, 3, 78, 20, 8)
        self.pintar(frente & (self.yy == self.FR + 9), f[0])
        # ombreiras da saída e soleira
        for x in (SAIDA - p - 7, SAIDA + p):
            self.face(x, self.FR - 4, x + 7, self.Y1, NOGUEIRA, 4, 79, vert=True)
            self.ret(x + 1, self.FR - 3, x + 6, self.FR, NOGUEIRA[6])
        self.ret(SAIDA - p, self.Y1 - 10, SAIDA + p, self.Y1, PEDRA[1])
        self.ret(SAIDA - p, self.Y1 - 10, SAIDA + p, self.Y1 - 4, PEDRA[4])
        self.ret(SAIDA - p, self.Y1 - 10, SAIDA + p, self.Y1 - 9, PEDRA[6])
        for x in (SAIDA - 12, SAIDA + 13):
            self.ret(x, self.Y1 - 9, x + 1, self.Y1 - 1, PEDRA[2])
        self.pintar(self.mr(self.IX0 - 1, self.Y0 + 9, self.IX0, self.FR) | self.mr(self.IX1, self.Y0 + 9, self.IX1 + 1, self.FR), topo[0])

    def reboco(self, rampa, sem):
        a = suave(self.X, self.Y, 15, sem)
        b = suave(self.X, self.Y, 4, sem + 1)
        v = 0.7 * a + 0.3 * b
        n = 3 + (v > 0.60).astype(int) - (v < 0.36)
        self.bandas(self.parede, rampa, n)
        for i in range(26):                        # riscos curtos de trincha
            x, y = 24 + int(430 * float(h(i, 1, sem))), 26 + int(60 * float(h(i, 2, sem)))
            self.pintar(self.mr(x, y, x + 5 + i % 4, y + 1) & self.parede, rampa[2 if i % 2 else 5])

    def viga(self, x0, y0, x1, y1, rampa=NOGUEIRA, b=3, vert=None):
        self.face(x0, y0, x1, y1, rampa, b, x0 + y0, vert=(y1 - y0 > x1 - x0) if vert is None else vert)

    def rodape(self, y, rampa, b, sem, larg=11):
        """Lambrim de tábuas verticais entre y e o soalho, com friso e rodapé."""
        self.madeira((self.IX0, y, self.IX1, self.PE), rampa, b, sem, larg, True)
        self.viga(self.IX0, y - 3, self.IX1, y + 3, rampa, b + 1)
        self.ret(self.IX0, y + 3, self.IX1, y + 5, rampa[max(0, b - 2)])
        self.viga(self.IX0, self.PE - 6, self.IX1, self.PE, rampa, b)

    def sombra_topo(self, alto=4):
        self.tinta(self.mr(self.IX0, self.Y0 + 9, self.IX1, self.Y0 + 9 + alto) & self.parede, (0.70, 0.64, 0.72))
        self.tinta(self.mr(self.IX0, self.Y0 + 9, self.IX0 + 5, self.PE), (0.82, 0.76, 0.82))

    def janela(self, cx, y0, larg, alto, arco=False, cortina=None, rampa=NOGUEIRA, flores=False, losangos=False):
        """Janela com luz quente, caixilho e parapeito; cortina = rampa do tecido."""
        x0, x1 = cx - larg // 2, cx + larg // 2
        r = larg / 2
        v = self.mr(x0, y0, x1, y0 + alto)
        ext = self.mr(x0 - 4, y0 - 4, x1 + 4, y0 + alto + 2)
        if arco:
            v = self.mr(x0, y0 + int(r), x1, y0 + alto) | self.me(cx, y0 + r, r, r) & (self.yy < y0 + alto)
            ext = self.mr(x0 - 4, y0 + int(r), x1 + 4, y0 + alto + 2) | self.me(cx, y0 + r, r + 4, r + 4) & (self.yy < y0 + alto)
        self.pintar(ext, rampa[0])
        dentro = ext & _viz(ext, 1, 0) & _viz(ext, -1, 0) & _viz(ext, 0, 1) & _viz(ext, 0, -1)
        self.pintar(dentro, rampa[4])
        self.pintar(dentro & ((self.xx > cx) | (self.yy > y0 + alto)), rampa[3])
        self.pintar(v, rampa[0])
        vv = v & _viz(v, 1, 0) & _viz(v, -1, 0) & _viz(v, 0, 1) & _viz(v, 0, -1)
        q = self.yy - y0
        n = np.where(q < alto * 0.30, 3, np.where(q < alto * 0.68, 2, 1))
        diag = (self.xx - x0 + q) % 30
        n = np.where((diag > 5) & (diag < 11), n + 1, n)
        self.bandas(vv, VIDRO, n)
        if losangos:
            g = ((self.xx - cx + q) % 10 == 0) | ((self.xx - cx - q) % 10 == 0)
            self.pintar(vv & g, rampa[2])
        else:
            for k in range(1, max(2, alto // 18)):
                y = y0 + k * alto // max(2, alto // 18)
                self.pintar(vv & (self.yy >= y - 1) & (self.yy < y + 1), rampa[2])
        self.pintar(vv & (np.abs(self.X - cx) < 1.6), rampa[3])
        self.pintar(vv & (self.xx == cx + 1), rampa[1])
        if cortina:
            for s in (-1, 1):
                b = x0 - 6 if s < 0 else x1 + 6
                m = self.mp([(b, y0 - 3), (b - s * larg * 0.46, y0 - 3), (b - s * larg * 0.30, y0 + alto * 0.55),
                             (b - s * larg * 0.16, y0 + alto * 0.72), (b - s * larg * 0.24, y0 + alto + 4), (b - s * 1, y0 + alto + 4)])
                self.pintar(m, cortina[2])
                f = (self.xx - b) * s % 6
                self.pintar(m & (f < 2), cortina[1])
                self.pintar(m & (f == 4), cortina[3])
                self.pintar(self.borda(m), cortina[0])
                yy = y0 + int(alto * 0.70)
                self.pintar(m & (self.yy >= yy) & (self.yy < yy + 3), OURO[2])
                self.pintar(m & (self.yy == yy), OURO[4])
            self.ret(x0 - 10, y0 - 7, x1 + 10, y0 - 3, OURO[0])
            self.ret(x0 - 10, y0 - 7, x1 + 10, y0 - 5, OURO[2])
            for x in (x0 - 11, x1 + 8):
                self.ret(x, y0 - 8, x + 3, y0 - 2, OURO[1])
                self.ret(x, y0 - 8, x + 2, y0 - 5, OURO[3])
        self.viga(x0 - 7, y0 + alto + 1, x1 + 7, y0 + alto + 7, rampa, 4)
        if flores:
            for i in range(3):
                x = cx - 14 + i * 12
                pote(self, x - 5, y0 + alto + 1, TIJOLO, 10, 8)
                for k, (dx, dy) in enumerate(((-4, -10), (0, -13), (4, -10), (-2, -8), (3, -8))):
                    c = (VERDE[2], VERDE[3], VERDE[2], VERDE[4], VERDE[3])[k]
                    self.elipse(x + dx, y0 + alto + 1 + dy, 2.8, 2.8, VERDE[0])
                    self.elipse(x + dx, y0 + alto + 0.6 + dy, 2.1, 2.1, c)
                cor = (VERMELHO[4], OURO[4], (236, 170, 200))[i]
                for dx, dy in ((-3, -11), (1, -14), (3, -9)):
                    self.ret(x + dx, y0 + alto + dy, x + dx + 2, y0 + alto + dy + 2, cor)

    def quadro(self, x0, y0, larg, alto, tema=0):
        self.ret(x0, y0, x0 + larg, y0 + alto, OURO[0])
        self.ret(x0 + 1, y0 + 1, x0 + larg - 1, y0 + alto - 1, OURO[2])
        self.ret(x0 + 1, y0 + 1, x0 + larg - 1, y0 + 2, OURO[4])
        self.ret(x0 + 3, y0 + 3, x0 + larg - 3, y0 + alto - 3, OURO[0])
        m = self.mr(x0 + 4, y0 + 4, x0 + larg - 4, y0 + alto - 4)
        q, x = self.yy - y0 - 4, self.xx - x0
        a = alto - 8
        self.pintar(m, (150, 196, 206))
        self.pintar(m & (q < a * 0.3), (190, 220, 214))
        self.pintar(m & (q > a * 0.62 - 3 * np.sin(x / 4.0 + tema)), VERDE[2])
        self.pintar(m & (q > a * 0.78 - 2 * np.sin(x / 5.0 + 2 + tema)), VERDE[3])
        cx = x0 + larg // 2
        if tema % 2 == 0:                           # casinha
            self.pintar(m & (np.abs(self.X - cx) < 4) & (q > a * 0.42) & (q < a * 0.75), PANO[3])
            self.pintar(m & (np.abs(self.X - cx) < (q - a * 0.42 + 5) * 1.1) & (q <= a * 0.42) & (q > a * 0.42 - 5), VERMELHO[2])
        else:
            self.pintar(m & (np.abs(self.X - cx) < (q - 2) * 0.8) & (q < a * 0.7), AZUL[3])
            self.pintar(m & (np.abs(self.X - cx) < (q - 2) * 0.8) & (q < a * 0.35), PANO[4])

    def prateleira(self, x0, x1, y, rampa=CARVALHO):
        self.viga(x0, y, x1, y + 5, rampa, 4)
        self.ret(x0 + 1, y + 5, x1 - 1, y + 7, rampa[0])
        for x in (x0 + 4, x1 - 7):
            self.poli([(x, y + 5), (x + 3, y + 5), (x + 3, y + 11), (x, y + 8)], rampa[1])

    def estandarte(self, cx, y0, larg, alto, r, emblema, bico=8):
        x0, x1 = cx - larg // 2, cx + larg // 2
        m = self.mp([(x0, y0), (x1, y0), (x1, y0 + alto - bico), (cx, y0 + alto), (x0, y0 + alto - bico)])
        self.tinta(_viz(m, -2, -2) & ~m, (0.72, 0.66, 0.74))
        self.pintar(m, r[2])
        f = (self.xx - x0) % (larg // 3)
        self.pintar(m & (f < 2), r[1])
        self.pintar(m & (f == 4), r[3])
        b2 = self.borda(m)
        d = m & ~b2
        self.pintar(self.borda(d) | self.borda(d & ~self.borda(d)), OURO[2])
        self.pintar(b2, r[0])
        self.ret(x0 - 4, y0 - 3, x1 + 4, y0 + 1, NOGUEIRA[0])
        self.ret(x0 - 4, y0 - 3, x1 + 4, y0 - 1, NOGUEIRA[5])
        for x in (x0 - 5, x1 + 3):
            self.ret(x, y0 - 4, x + 3, y0 + 2, OURO[1])
            self.ret(x, y0 - 4, x + 2, y0, OURO[3])
        w = len(emblema[0])
        self.mapa(cx - w // 2, y0 + (alto - bico) // 2 - len(emblema) // 2 + 1, emblema, {'y': OURO[3], 'Y': OURO[4], 'o': OURO[1], 'd': r[0], 'w': PANO[4]})

    def candeeiro(self, cx, y):
        """Lanterna de parede com um halo de duas manchas de borda dura."""
        d = np.hypot(self.X - cx, (self.Y - y) * 1.0)
        self.tinta((d < 17) & self.parede, (1.07, 1.03, 0.95))
        self.tinta((d < 11) & self.parede, (1.07, 1.03, 0.95))
        self.mapa(cx - 4, y - 8, ['....o....', '...oio...', '..oiiio..', '.ooooooo.', '.oabcbao.', '.oabcbao.', '.oabcbao.', '.oaccbao.', '.ooooooo.', '..oiiio..', '...ooo...'],
                  {'o': FERRO[0], 'i': FERRO[3], 'a': FOGO[2], 'b': FOGO[3], 'c': FOGO[4]})

    def tapete_oval(self, cx, cy, rx, ry, cores):
        """Tapete entrançado: três anéis de trança e um campo liso com uma flor ao centro."""
        q = np.sqrt(((self.X - cx) / rx) ** 2 + ((self.Y - cy) / ry) ** 2)
        a = np.arctan2((self.Y - cy) / ry, (self.X - cx) / rx)
        m = (q <= 1) & self.chao
        self.tinta(_viz(m, -1, -3) & ~m & self.chao, (0.76, 0.70, 0.76))
        lim = (1.0, 0.89, 0.78, 0.67)
        for k, r in enumerate(cores):
            mm = m & (q <= lim[k])
            self.pintar(mm, r[1])
            if k < 3:
                mm = mm & (q <= lim[k] - 0.015)
                ponto = np.floor(a * (34 - 4 * k) / np.pi + k * 0.5 + (lim[k] - q) * 9).astype(int) % 2
                self.pintar(mm, r[2])
                self.pintar(mm & (ponto == 1), r[3])
            else:
                self.pintar(mm & (q <= lim[k] - 0.02), r[2])
                self.pintar(mm & (q <= 0.57) & (q > 0.545), OURO[2])
                self.pintar(mm & (q <= 0.52) & ((self.xx + 2 * self.yy) % 12 == 0) & (self.yy % 3 == 0), r[3])
        for k in range(8):                              # flor
            t = k * np.pi / 4
            self.pintar(m & (R.sd_elipse(self.X, self.Y, cx + 0.22 * rx * np.cos(t), cy + 0.22 * ry * np.sin(t), 8, 4, np.arctan2(ry * np.sin(t), rx * np.cos(t))) <= 0),
                        OURO[2] if k % 2 else PANO[2])
        self.elipse(cx, cy, 7, 4.4, cores[3][0])
        self.elipse(cx, cy, 5, 3, OURO[3])
        self.pintar(self.borda(m), cores[0][0])

    def raios(self, x, larg, alto=62, desvio=26, f=(1.11, 1.06, 0.96)):
        """Luz de uma janela no soalho: dois vidros separados pela sombra do caixilho."""
        for a, b in ((x - larg // 2, x - 2), (x + 2, x + larg // 2)):
            self.luz([(a, self.PE + 6), (b, self.PE + 6), (b + desvio, self.PE + 6 + alto), (a + desvio, self.PE + 6 + alto)], f)

    def brasa(self, x, y, vermelho=1.0):
        """Luz do fogo no soalho: duas meias-elipses de borda dura."""
        for rx, ry, f in ((64, 46, (1.08, 1.00, 0.92)), (42, 28, (1.10, 1.01, 0.92))):
            self.tinta(self.me(x, y, rx, ry) & (self.yy >= y) & self.chao, (f[0] * vermelho, f[1], f[2]))

    def tapete(self, x0, y0, x1, y1, r, desenho=0, franja=True):
        """Tapete retangular: franja, cercadura dourada, cercadura de losangos e campo com medalhões."""
        m = self.mr(x0, y0, x1, y1) & self.chao
        self.tinta(self.mr(x0 + 1, y1, x1 + 2, y1 + (6 if franja else 2)) & self.chao, (0.78, 0.72, 0.78))
        if franja:
            for y in (y0 - 4, y1):
                f = self.mr(x0 + 1, y, x1 - 1, y + 4) & self.chao
                self.pintar(f & (self.xx % 3 != 0), PANO[2])
                self.pintar(f & (self.xx % 3 == 2), PANO[1])
        self.pintar(m, r[0])
        dx = np.minimum(self.xx - x0, x1 - 1 - self.xx)
        dy = np.minimum(self.yy - y0, y1 - 1 - self.yy) if franja else self.yy - y0     # passadeira: sai pela porta
        d = np.minimum(dx, dy)
        self.pintar(m & (d >= 1), r[1])
        self.pintar(m & ((d == 2) | (d == 10)), OURO[2])
        self.pintar(m & (d == 3), OURO[1])
        lado = np.where(dx < dy, self.yy - y0, self.xx - x0)
        faixa = m & (d > 3) & (d < 10)
        self.pintar(faixa & (np.abs(lado % 10 - 5) + np.abs(d - 6.5) < 3), PANO[2])
        self.pintar(faixa & (np.abs(lado % 10 - 5) + np.abs(d - 6.5) < 1.6), r[3])
        campo = m & (d > 10)
        t = suave(self.X, self.Y, 5, 88)
        self.pintar(campo, r[2])
        self.pintar(campo & ((self.xx + self.yy) % 2 == 0) & (t > 0.62), r[3])
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        meio, passo = max(x1 - x0, y1 - y0) / 2, 52
        for k in range(-6, 7):
            if abs(k) * passo > meio - 28:
                continue
            py = cy + k * passo if (y1 - y0) >= (x1 - x0) else cy
            px = cx if (y1 - y0) >= (x1 - x0) else cx + k * passo
            z = np.abs(self.X - px) / 1.0 + np.abs(self.Y - py) / 1.0
            self.pintar(campo & (z < 17), OURO[1])
            self.pintar(campo & (z < 15), r[1])
            self.pintar(campo & (z < 11) & (np.minimum(np.abs(self.X - px), np.abs(self.Y - py)) < 2.2), OURO[3])
            self.pintar(campo & (z < 4), PANO[3])

    def acabar(self):
        self.contornar()
        return self.img


# =========================================================================== salas
def sala_casa():
    s = Sala('home')
    s.soalho_tabuas(SOALHO, 101)
    s.tapete_oval(252, 308, 78, 44, [TIJOLO, PANO, VERDE, VERMELHO])
    s.tapete(374, 246, 450, 290, VERDE)
    s.raios(220, 44)
    s.brasa(104, 142)
    s.encostos()
    s.reboco(REBOCO, 102)
    s.rodape(92, CARVALHO, 3, 103)
    # chaminé que continua a lareira
    _chamine(s, 104, 24, PEDRA, 11)
    for x in (150, 282, 352):
        s.viga(x, 12, x + 9, s.PE)
    s.viga(s.IX0, 12, s.IX0 + 6, s.PE)
    s.viga(s.IX1 - 6, 12, s.IX1, s.PE)
    s.viga(s.IX0, 12, s.IX1, 21)
    s.janela(220, 36, 50, 48, cortina=VERMELHO, flores=True)
    s.janela(410, 38, 46, 46, cortina=VERMELHO)
    s.quadro(163, 50, 22, 26, 0)
    s.prateleira(258, 282, 62)
    pote(s, 260, 62, AZUL, 10, 10)
    frasco(s, 272, 62, VERDE, 11)
    s.quadro(364, 52, 14, 20, 1)
    # ervas a secar e frigideira, à esquerda da lareira
    s.ret(26, 36, 54, 38, NOGUEIRA[1])
    for x, c in ((30, VERDE), (38, PLANTA), (47, VERMELHO)):
        s.ret(x, 38, x + 1, 42, PANO[1])
        s.poli([(x - 1, 42), (x + 2, 42), (x + 5, 56), (x, 60), (x - 4, 56)], c[0])
        s.poli([(x - 0.5, 43), (x + 1.5, 43), (x + 3.6, 55), (x, 58), (x - 3, 55)], c[2])
        s.ret(x - 1, 47, x, 55, c[3])
        s.ret(x + 2, 50, x + 3, 55, c[3])
        s.ret(x - 1, 43, x + 2, 45, PANO[2])
    s.sombra_topo(12)
    s.caixilho(TIJOLO, NOGUEIRA, PEDRA)
    return s.acabar()


def _chamine(s, cx, meia, r, sem):
    s.blocos(s.mr(cx - meia, 12, cx + meia, 62), r, 4 if r is PEDRA else 3, sem, 15, 8)
    s.ret(cx - meia - 1, 12, cx - meia, 62, r[0])
    s.ret(cx + meia, 12, cx + meia + 1, 62, r[0])


def _ferramenta(s, x, y, tipo):
    """Ferramenta pendurada num prego; (x, y) = prego."""
    r = CARVALHO
    if tipo == 'serra':
        m = s.mp([(x - 5, y + 13), (x + 6, y + 13), (x + 3, y + 44), (x - 1, y + 44)])
        s.pintar(m, FERRO[4])
        s.pintar(m & (s.xx > x + 1), FERRO[3])
        s.pintar(s.borda(m), FERRO[0])
        s.face(x - 6, y, x + 7, y + 14, r, 4)
        s.ret(x - 2, y + 4, x + 3, y + 10, REBOCO[1])
        s.pintar(s.borda(s.mr(x - 2, y + 4, x + 3, y + 10)), r[0])
    elif tipo == 'martelo':
        s.ret(x - 2, y, x + 2, y + 32, r[0])
        s.ret(x - 1, y, x + 1, y + 31, r[5])
        s.face(x - 8, y + 2, x + 8, y + 11, FERRO, 3)
        s.ret(x - 7, y + 3, x + 7, y + 4, FERRO[5])
    elif tipo == 'esquadro':
        s.ret(x - 2, y, x + 4, y + 30, r[0])
        s.ret(x - 1, y + 1, x + 3, y + 29, r[5])
        s.ret(x - 2, y + 24, x + 20, y + 30, r[0])
        s.ret(x - 1, y + 25, x + 19, y + 29, FERRO[4])
        for i in range(x + 5, x + 19, 3):
            s.ret(i, y + 27, i + 1, y + 29, FERRO[1])
    elif tipo == 'corda':
        for q, c in ((11, r[0]), (10, r[5]), (7.6, r[2]), (7, r[6]), (4.8, r[1])):
            s.elipse(x, y + 13, q, q * 1.15, c)
        s.elipse(x, y + 13, 4, 4.8, PEDRA[2])
        s.ret(x - 3, y, x + 3, y + 5, r[1])
        s.ret(x - 2, y, x + 2, y + 4, r[4])
    s.ret(x - 1, y - 1, x + 1, y + 1, FERRO[5])


def sala_oficina():
    s = Sala('workshop')
    s.soalho_lajes(LAJE, 131, 44, 26)
    # esteira de couro gasta e serradura
    s.tapete(160, 262, 320, 344, TIJOLO)
    s.raios(178, 36, 56, 24, LUZ_PEDRA)
    s.raios(386, 40, 60, -20, LUZ_PEDRA)
    s.brasa(92, 156, 1.05)
    for i in range(64):
        x, y = 300 + int(150 * float(h(i, 1, 132))), 172 + int(36 * float(h(i, 2, 132)))
        s.pintar(s.mr(x, y, x + 2 + i % 2, y + 1) & s.chao, CARVALHO[5 if i % 3 else 4])
    for i in range(60):
        x, y = 34 + int(120 * float(h(i, 3, 132))), 158 + int(40 * float(h(i, 4, 132)))
        s.pintar(s.mr(x, y, x + 1 + i % 2, y + 1) & s.chao, LAJE[0])
    s.encostos()
    s.blocos(s.parede, PEDRA, 3, 133, 22, 11)
    s.rodape(96, NOGUEIRA, 3, 134, 12)
    _chamine(s, 92, 21, TIJOLO, 201)
    for x in (150, 204, 296):
        s.viga(x, 12, x + 9, s.PE)
    s.viga(s.IX0, 12, s.IX0 + 6, s.PE)
    s.viga(s.IX1 - 6, 12, s.IX1, s.PE)
    s.viga(s.IX0, 12, s.IX1, 21)
    s.janela(181, 38, 28, 40, losangos=True)
    s.janela(386, 34, 44, 42)
    s.viga(310, 34, 354, 38, CARVALHO, 4)
    _ferramenta(s, 319, 36, 'serra')
    _ferramenta(s, 341, 36, 'martelo')
    s.viga(418, 34, 456, 38, CARVALHO, 4)
    _ferramenta(s, 428, 36, 'corda')
    _ferramenta(s, 445, 36, 'martelo')
    # ferraduras, à esquerda da fornalha
    for x, y in ((36, 44), (36, 66)):
        s.traco([(x - 5, y + 9), (x - 6, y + 2), (x, y - 4), (x + 6, y + 2), (x + 5, y + 9)], 2.6, FERRO[0])
        s.traco([(x - 5, y + 9), (x - 6, y + 2), (x, y - 4), (x + 6, y + 2), (x + 5, y + 9)], 1.5, FERRO[4])
    s.candeeiro(142, 56)
    s.sombra_topo(12)
    s.caixilho(PEDRA, NOGUEIRA)
    return s.acabar()


ESPADAS = ['y.........y', 'yy.......yy', '.wy.....yw.', '..ww...ww..', '...ww.ww...', '....www....', '...ww.ww...', '..ww...ww..', 'oww.....wwo', '.oo.....oo.', 'yo.o...o.oy']
FOLHA_LIS = ['....y....', '...yYy...', '...yYy...', 'yy.yYy.yy', 'yYyyYyyYy', 'yYYyYyYYy', '.yYYYYYy.', '..ooooo..', '..yYYYy..', '.yy.y.yy.', '....y....']
BALANCA = ['.....y.....', 'yyyyyYyyyyy', 'y....Y....y', 'yy...Y...yy', 'y.y..Y..y.y', 'yyyy.Y.yyyy', '.yy..Y..yy.', '.....Y.....', '....yYy....', '...yyyyy...']


def sala_guilda():
    s = Sala('guild')
    s.soalho_tabuas(SOALHO_ESC, 141, 13)
    s.tapete(204, 206, 276, s.Y1 - 10, VERMELHO, franja=False)
    s.raios(178, 34, 50, 22)
    s.raios(302, 34, 50, -22)
    s.encostos()
    s.reboco(REBOCO, 142)
    s.tinta(s.parede, (0.93, 0.89, 0.86))
    s.rodape(84, NOGUEIRA, 3, 143, 14)
    for x in (108, 148, 205, 266, 324, 364):
        s.viga(x, 12, x + 9, s.PE)
    s.viga(s.IX0, 12, s.IX0 + 6, s.PE)
    s.viga(s.IX1 - 6, 12, s.IX1, s.PE)
    s.viga(s.IX0, 12, s.IX1, 21)
    for x in (181, 299):
        s.janela(x, 34, 32, 40, arco=True, losangos=True)
    s.estandarte(132, 34, 22, 66, VERMELHO, FOLHA_LIS)
    s.estandarte(348, 34, 22, 66, VERMELHO, FOLHA_LIS)
    # escudo com espadas cruzadas, por cima do morador
    for a, b in (((219, 32), (260, 66)), ((261, 32), (220, 66))):
        s.traco([a, b], 2.3, FERRO[0])
        s.traco([a, b], 1.2, FERRO[5])
        s.elipse(a[0], a[1], 2.6, 2.6, OURO[1])
        k = 0.16
        gx, gy = a[0] + k * (b[0] - a[0]), a[1] + k * (b[1] - a[1])
        dx = 4 if b[0] > a[0] else -4
        s.traco([(gx - dx, gy + 4.4), (gx + dx, gy - 4.4)], 1.5, OURO[2])
    m = s.mp([(228, 33), (252, 33), (252, 50), (247, 59), (240, 65), (233, 59), (228, 50)])
    s.pintar(m, VERMELHO[2])
    s.pintar(m & (s.xx >= 240), AZUL[2])
    b1 = s.borda(m)
    s.pintar(m & (s.borda(m & ~b1) | s.borda(m & ~b1 & ~s.borda(m & ~b1))), OURO[3])
    s.pintar(b1, OURO[0])
    s.mapa(236, 43, ['...y...', '..yYy..', 'yyYYYyy', '.yYYYy.', '..yYy..', '.yy.yy.', '.y...y.'], {'y': OURO[2], 'Y': OURO[4]})
    s.candeeiro(210, 56)
    s.candeeiro(271, 56)
    s.sombra_topo(12)
    s.caixilho(PEDRA, NOGUEIRA)
    return s.acabar()


def sala_concelho():
    s = Sala('townhall')
    s.soalho_lajes(LAJE, 151, 36, 28, MARMORE)
    s.tapete(206, 228, 274, s.Y1 - 10, AZUL, franja=False)
    s.raios(190, 34, 60, -20, LUZ_PEDRA)
    s.raios(290, 34, 60, 20, LUZ_PEDRA)
    s.encostos()
    s.blocos(s.parede, MARMORE, 3, 152, 30, 14)
    # lambrim de mármore escuro com cornija dourada
    s.blocos(s.mr(s.IX0, 94, s.IX1, s.PE), LAJE, 2, 153, 36, 40)
    s.ret(s.IX0, 90, s.IX1, 95, OURO[0])
    s.ret(s.IX0, 90, s.IX1, 93, OURO[2])
    s.ret(s.IX0, 90, s.IX1, 91, OURO[4])
    s.viga(s.IX0, s.PE - 6, s.IX1, s.PE, NOGUEIRA, 3)
    for x in (24, 112, 158, 210, 258, 310, 354, 444):            # pilastras
        s.ret(x, 21, x + 12, s.PE - 6, MARMORE[0])
        s.ret(x + 1, 21, x + 11, s.PE - 6, MARMORE[3])
        s.ret(x + 2, 21, x + 4, s.PE - 6, MARMORE[5])
        s.ret(x + 8, 21, x + 10, s.PE - 6, MARMORE[2])
        s.ret(x - 1, 27, x + 13, 29, OURO[1])
        s.ret(x - 1, 27, x + 13, 28, OURO[3])
        s.ret(x - 1, 104, x + 13, s.PE - 6, MARMORE[1])
        s.ret(x - 1, 104, x + 13, 106, MARMORE[5])
    s.viga(s.IX0, 12, s.IX1, 22, NOGUEIRA, 4)
    s.ret(s.IX0, 19, s.IX1, 20, OURO[2])
    for x in (190, 290):
        s.janela(x, 34, 30, 50, arco=True, losangos=True)
    s.estandarte(240, 32, 30, 56, AZUL, BALANCA)
    s.sombra_topo(13)
    s.caixilho(MARMORE, LAJE, LAJE)
    return s.acabar()


SALAS = {'home': sala_casa, 'workshop': sala_oficina, 'guild': sala_guilda, 'townhall': sala_concelho}
MOVEIS = {'hearth': lareira, 'bed': cama, 'table': mesa, 'stool': banquinho, 'wardrobe': roupeiro, 'plant': planta, 'chest': arca,
          'furnace': fornalha, 'anvil': bigorna, 'workbench': bancada, 'crates': caixotes, 'barrel': barril, 'trough': tina,
          'rack': suporte, 'counter': balcao, 'shelf': estante, 'longtable': mesa_comprida, 'desk': secretaria,
          'column': coluna, 'bookcase': estante_livros, 'bench': banco}


def gerar_interiores():
    """{caminho relativo a client/assets/procedural → array RGBA uint8}."""
    out = {'interiores/room_%s.png' % k: f() for k, f in SALAS.items()}
    out.update({'interiores/%s.png' % k: f() for k, f in MOVEIS.items()})
    return out

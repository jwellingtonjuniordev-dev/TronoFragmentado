"""Peças comuns às criaturas da Fase 2 (monstros e NPC).

Os atlas dos monstros (client/assets/characters/<tipo>/move.png e attack.png) medem 1280×640:
8 quadros × 4 linhas (baixo, cima, esquerda, direita) de células 160×160. O jogo desenha cada
célula reduzida (lobo 65×53 px, saqueador e sentinela 57×77 px, com filtro Nearest), por isso
desenhamos numa grelha LÓGICA de 80×80 e ampliamos ×2 por vizinho mais próximo: o píxel lógico
fica perto de 1 píxel de ecrã, a mesma densidade do herói procedural (96×112 desenhado a 72×84).

Tr é a transformação "espaço do modelo -> célula": o modelo é desenhado com os pés em y = 0,
o centro em x = 0 e a frente virada para -x (esquerda). Tr aplica escala, a linha dos pés e o
espelho. A direita NÃO é uma imagem espelhada: a geometria é espelhada antes do render, por isso a
luz continua a vir de cima-esquerda nas duas direções de perfil.
"""
import numpy as np

from . import raster as R

LOGICO = 80          # lado da célula lógica (px)
AMPLIA = 2           # ampliação final -> 160 px
CELULA = LOGICO * AMPLIA

# Linhas dos pés em cada atlas (px da célula de 160) = ATLAS_ATTACK_ALIGNMENT de main.gd.
# O atlas de ataque é desenhado 1/escala mais pequeno, porque o jogo o amplia por "scale".
# alinhar_pes() assenta depois o píxel opaco mais baixo do repouso em move_y/attack_y - 1 (±1), como no original.
ALINHAMENTO = {
    'lobo': {'move_y': [156, 156, 133, 134], 'attack_y': [149, 144, 114, 110], 'scale': 1.04},
    'saqueador': {'move_y': [151, 151, 148, 145], 'attack_y': [145, 148, 144, 142], 'scale': 1.10},
    'sentinela_runica': {'move_y': [152, 150, 147, 147], 'attack_y': [151, 150, 143, 144], 'scale': 1.0},
}


class Tr:
    """Modelo -> célula lógica. m = +1 (virado à esquerda) ou -1 (espelho, virado à direita).
    ax: alongamento horizontal extra (as figuras chibi dos monstros originais são mais largas do
    que altas na célula; o jogo depois comprime-as na horizontal). x()/p() já o incluem (decalques,
    linhas); o Pincel desenha as formas numa grelha comprimida por ax, por isso alonga-as exatamente."""

    def __init__(self, cx, chao, s=1.0, espelho=False, ax=1.0):
        self.cx, self.chao, self.s, self.ax = cx, chao, s, ax
        self.m = -1.0 if espelho else 1.0

    def mx(self, v):
        """x do modelo -> unidades da célula, relativo ao centro (sem ax)."""
        return self.m * self.s * v

    def xu(self, v):
        return self.cx + self.mx(v)

    def x(self, v):
        return self.cx + self.mx(v) * self.ax

    def y(self, v):
        return self.chao + self.s * v

    def p(self, x, y):
        return (self.x(x), self.y(y))

    def pu(self, x, y):
        return (self.xu(x), self.y(y))

    def r(self, v):
        return v * self.s

    def a(self, ang):
        return ang * self.m


class Pincel:
    """Atalhos de primitivas já transformadas por Tr (elipse, cápsula, polígono, traço, curva).
    A grelha X é comprimida por Tr.ax à volta do centro: as formas saem alongadas na horizontal."""

    def __init__(self, cena, tr):
        self.c, self.t = cena, tr
        self.X = tr.cx + (cena.X - tr.cx) / tr.ax
        self.Y = cena.Y

    def elipse(self, cx, cy, rx, ry, ang=0.0):
        x, y = self.t.pu(cx, cy)
        return R.sd_elipse(self.X, self.Y, x, y, self.t.r(rx), self.t.r(ry), self.t.a(ang))

    def capsula(self, a, b, ra, rb=None):
        return R.sd_capsula(self.X, self.Y, self.t.pu(*a), self.t.pu(*b), self.t.r(ra), self.t.r(rb if rb is not None else ra))

    def poligono(self, pts, folga=0.0):
        return R.sd_poligono(self.X, self.Y, [self.t.pu(*q) for q in pts]) - self.t.r(folga)

    def traco(self, pts, r0, r1):
        return R.sd_traco(self.X, self.Y, [self.t.pu(*q) for q in pts], self.t.r(r0), self.t.r(r1))

    def curva(self, p0, p1, p2, r0, r1, n=8):
        return self.traco(R.bezier(p0, p1, p2, n=n), r0, r1)

    def semiplano_y(self, y0, abaixo=True):
        """< 0 abaixo (ou acima) da linha y0 do modelo."""
        yy = self.t.y(y0)
        return (yy - self.Y) if abaixo else (self.Y - yy)

    def semiplano_x(self, x0, para_tras=True):
        """< 0 do lado de trás (+x do modelo) da linha x0."""
        xx = self.t.xu(x0)
        return (xx - self.X) * self.t.m if para_tras else (self.X - xx) * self.t.m


def espelhar_padrao(padrao):
    return [row[::-1] for row in padrao]


def ampliar(img):
    return R.ampliar(img, AMPLIA)


def montar(celulas):
    """celulas[linha][quadro] (arrays 80×80 RGBA) -> atlas 1280×640 ampliado."""
    atlas = np.zeros((CELULA * 4, CELULA * 8, 4), dtype=np.uint8)
    for d in range(4):
        for f in range(8):
            atlas[d * CELULA:(d + 1) * CELULA, f * CELULA:(f + 1) * CELULA] = ampliar(celulas[d][f])
    return atlas


def alinhar_pes(linha, alvo_px, margem=1):
    """Assenta os pés de uma linha do atlas (8 células lógicas da mesma direção) na linha alvo_px
    (move_y/attack_y, px da célula de 160). Nos originais o píxel opaco mais baixo do repouso fica em
    alvo_px - 1; Tr põe a sola do modelo em chao = alvo_px / 2, mas o contorno e o pé arredondado
    descem 1-2 px lógicos abaixo disso. Mede a linha opaca (alfa >= 128) mais baixa do quadro 0 e
    desloca as 8 células o mesmo número inteiro de px lógicos (translação exata: o render depende de
    chao só por translação), para essa linha cobrir as linhas (alvo_px - 1)//2 * 2 .. +1 da célula.
    Falha se o deslocamento cortar a figura: tem de ficar `margem` px lógicos livres em cima e em baixo."""
    opaco = np.nonzero((linha[0][..., 3] >= 128).any(axis=1))[0]
    k = int(opaco.max()) - (alvo_px - 1) // 2          # > 0: sobe
    if k == 0:
        return linha
    out = []
    for c in linha:
        n = np.zeros_like(c)
        if k > 0:
            assert not c[:k + margem, :, 3].any(), 'alinhar_pes cortaria o topo (k=%d)' % k
            n[:-k] = c[k:]
        else:
            assert not c[LOGICO + k - margem:, :, 3].any(), 'alinhar_pes cortaria os pés (k=%d)' % k
            n[-k:] = c[:k]
        out.append(n)
    return out


def renderizar(cena, pal, chao, altura, halo=False):
    """Render com parâmetros à escala da célula lógica (sombra projetada menor, gradiente pela
    altura da criatura) e contorno seletivo sem halo claro (os monstros originais não o têm)."""
    img = cena.render(sombra_proj=(1.0, 1.25), forca_sombra=0.72, gradiente=0.10,
                      grad_y=(chao - altura, altura))
    return cena.contornar(img, halo=halo)

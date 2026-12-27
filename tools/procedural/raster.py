"""Rasterizador procedural: primitivas SDF em supersampling, volume, luz, contorno seletivo.

Fluxo de uma célula (um quadro do atlas):
  1. Cada parte do corpo é uma forma SDF (distância com sinal; < 0 = dentro) com profundidade z,
     material (rampa da paleta) e "raio" de volume.
  2. Rasteriza-se tudo numa grelha SS vezes mais fina (supersampling). Para cada subpíxel fica a
     parte de maior z. A altura da forma (perfil circular a partir da SDF) dá a normal; a luz vem de
     cima-esquerda-frente (Lambert + realce especular opcional + luz refletida do chão no lado de
     sombra + sombra projetada das partes de cima) e um ruído de valor/matiz suave por material.
  3. Cada subpíxel recebe um tom da rampa DENSA do material (9 tons em luz linear, a partir das 5
     âncoras da paleta). A cor final é a MÉDIA do bloco SS×SS: as transições entre tons e entre peças
     ficam suaves, como no original pintado. O rótulo de cada píxel (para contornos e linhas) é a
     MODA do bloco; um píxel é da figura se pelo menos metade dos subpíxeis estiver coberta.
  4. Linhas internas a 85 % nos contornos de oclusão, decalques nítidos (olhos, fivelas), contorno
     exterior seletivo opaco e, por fora, um anel com alfa parcial tirado da cobertura da silhueta
     (halo claro no herói, franja escura esbatida nos monstros). O interior fica sempre opaco.
Tudo determinístico: o ruído usa uma grelha de seed fixa e não há outra aleatoriedade.
"""
import zlib

import numpy as np

BAYER4 = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], dtype=np.float32) + 0.5) / 16.0 - 0.5
VIZ4 = ((1, 0), (-1, 0), (0, 1), (0, -1))


# ---------------------------------------------------------------- primitivas SDF
def sd_elipse(X, Y, cx, cy, rx, ry, ang=0.0):
    """Elipse (aproximação da SDF, boa perto da borda); ang em radianos roda a elipse."""
    if ang:
        c, s = np.cos(ang), np.sin(ang)
        X, Y = cx + (X - cx) * c + (Y - cy) * s, cy - (X - cx) * s + (Y - cy) * c
    dx = (X - cx) / rx
    dy = (Y - cy) / ry
    return (np.sqrt(dx * dx + dy * dy) - 1.0) * min(rx, ry)


def sd_capsula(X, Y, a, b, ra, rb=None):
    """Cápsula (membro) de a até b com raio ra..rb (afunilada)."""
    rb = ra if rb is None else rb
    ax, ay = a
    bx, by = b
    ex, ey = bx - ax, by - ay
    l2 = ex * ex + ey * ey or 1e-6
    wx, wy = X - ax, Y - ay
    t = np.clip((wx * ex + wy * ey) / l2, 0.0, 1.0)
    dx, dy = wx - ex * t, wy - ey * t
    return np.sqrt(dx * dx + dy * dy) - (ra + (rb - ra) * t)


def sd_poligono(X, Y, pts):
    """SDF exata de um polígono simples (Inigo Quilez)."""
    v = np.asarray(pts, dtype=np.float32)
    n = len(v)
    d = (X - v[0, 0]) ** 2 + (Y - v[0, 1]) ** 2
    s = np.ones_like(X)
    j = n - 1
    for i in range(n):
        ex, ey = v[j, 0] - v[i, 0], v[j, 1] - v[i, 1]
        wx, wy = X - v[i, 0], Y - v[i, 1]
        t = np.clip((wx * ex + wy * ey) / (ex * ex + ey * ey + 1e-9), 0.0, 1.0)
        bx, by = wx - ex * t, wy - ey * t
        d = np.minimum(d, bx * bx + by * by)
        c1 = Y >= v[i, 1]
        c2 = Y < v[j, 1]
        c3 = ex * wy > ey * wx
        s = np.where((c1 & c2 & c3) | (~c1 & ~c2 & ~c3), -s, s)
        j = i
    return s * np.sqrt(d)


def bezier(p0, p1, p2, p3=None, n=10):
    """Pontos de uma curva de Bézier quadrática (3 pontos) ou cúbica (4 pontos)."""
    out = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        if p3 is None:
            x = u * u * p0[0] + 2 * u * t * p1[0] + t * t * p2[0]
            y = u * u * p0[1] + 2 * u * t * p1[1] + t * t * p2[1]
        else:
            x = u ** 3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t ** 3 * p3[0]
            y = u ** 3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t ** 3 * p3[1]
        out.append((x, y))
    return out


def sd_traco(X, Y, pts, r0, r1):
    """Traço afunilado ao longo de uma polilinha (madeixas, pregas, caudas)."""
    comp = [0.0]
    for a, b in zip(pts, pts[1:]):
        comp.append(comp[-1] + ((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** 0.5)
    total = comp[-1] or 1.0
    d = None
    for i in range(len(pts) - 1):
        ra = r0 + (r1 - r0) * comp[i] / total
        rb = r0 + (r1 - r0) * comp[i + 1] / total
        di = sd_capsula(X, Y, pts[i], pts[i + 1], ra, rb)
        d = di if d is None else np.minimum(d, di)
    return d


def uniao(*ds):
    out = ds[0]
    for d in ds[1:]:
        out = np.minimum(out, d)
    return out


def uniao_suave(a, b, k=2.0):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0.0, 1.0)
    return b * (1 - h) + a * h - k * h * (1 - h)


def subtrair(a, b):
    return np.maximum(a, -b)


def intersetar(a, b):
    return np.maximum(a, b)


# ---------------------------------------------------------------- textura (ruído de valor com seed fixa)
_RUIDO = np.random.default_rng(9173).random((64, 64)).astype(np.float32) * 2.0 - 1.0


def ruido(X, Y, escala, k=0):
    """Ruído de valor suave (-1..1) amostrado nas coordenadas do MODELO (o espelho da direita
    reutiliza a mesma textura). Determinístico: a grelha vem de uma seed fixa."""
    u = X / escala + 17.31 * k
    v = Y / escala + 5.13 * k
    x0 = np.floor(u)
    y0 = np.floor(v)
    fx = u - x0
    fy = v - y0
    fx = fx * fx * (3 - 2 * fx)
    fy = fy * fy * (3 - 2 * fy)
    i0 = x0.astype(np.int64) % 64
    j0 = y0.astype(np.int64) % 64
    i1 = (i0 + 1) % 64
    j1 = (j0 + 1) % 64
    a = _RUIDO[j0, i0] * (1 - fx) + _RUIDO[j0, i1] * fx
    b = _RUIDO[j1, i0] * (1 - fx) + _RUIDO[j1, i1] * fx
    return a * (1 - fy) + b * fy


def _semente(nome):
    """Índice estável por material (sem hash() do Python, que muda entre execuções)."""
    return zlib.crc32(nome.encode('utf-8')) % 997


def lin_srgb(c):
    """Luz linear 0..1 (array) -> sRGB 0..255."""
    c = np.clip(c, 0.0, 1.0)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * np.power(c, 1 / 2.4) - 0.055) * 255.0


# ---------------------------------------------------------------- cena de uma célula
class Parte:
    __slots__ = ('nome', 'sdf', 'z', 'material', 'raio', 'grupo', 'brilho', 'estrias', 'escuro', 'dither', 'plano', 'nivel_min', 'bias')

    def __init__(self, nome, sdf, z, material, raio, grupo, brilho, estrias, escuro, dither, plano, nivel_min, bias=0.0):
        self.nome, self.sdf, self.z, self.material = nome, sdf, z, material
        self.raio, self.grupo, self.brilho, self.estrias = raio, grupo, brilho, estrias
        self.escuro, self.dither, self.plano, self.nivel_min = escuro, dither, plano, nivel_min
        self.bias = bias


class Cena:
    """Uma célula w×h. As coordenadas das primitivas estão em píxeis finais (floats).

    espelho=True desenha a geometria espelhada (x -> w - x) ANTES do render: as formas são escritas
    viradas à esquerda e saem viradas à direita, mas a normal, a sombra projetada e o contorno são
    calculados no espaço da imagem, por isso a luz continua a vir de cima-esquerda. Decalques e
    linhas de píxel também são espelhados (coluna i -> w - 1 - i)."""

    def __init__(self, paleta, w=96, h=112, ss=4, luz=(-0.45, -0.60, 0.90), espelho=False):
        self.paleta, self.w, self.h, self.ss = paleta, w, h, ss
        ys, xs = np.mgrid[0:h * ss, 0:w * ss].astype(np.float32)
        self.X = (xs + 0.5) / ss
        self.Y = (ys + 0.5) / ss
        self.espelho = espelho
        if espelho:
            self.X = w - self.X
        L = np.array(luz, dtype=np.float32)
        self.L = L / np.linalg.norm(L)
        self.partes = []
        self.decalques = []      # (x, y, padrão, cores) aplicados depois do sombreamento
        self._ruidos = {}        # cache do ruído da grelha por (escala, k): o mesmo material reusa-o

    def ruido(self, escala, k):
        """raster.ruido(X, Y, escala, k) na grelha da cena, calculado uma vez por (escala, k)."""
        chave = (escala, k)
        r = self._ruidos.get(chave)
        if r is None:
            r = self._ruidos[chave] = ruido(self.X, self.Y, escala, k)
        return r

    def add(self, nome, sdf, z, material, raio=3.0, grupo=None, brilho=0.0, estrias=None,
            escuro=0.0, dither=0.0, plano=False, nivel_min=0, bias=0.0):
        """brilho: força do realce especular; estrias: (cx, cy, freq, amp, fase) madeixas radiais;
        escuro: escurecimento extra (partes do lado de trás); plano: sem volume (só luz geral);
        nivel_min: tom mínimo em índice de 5 âncoras (0..4)."""
        self.partes.append(Parte(nome, sdf, z, material, raio, grupo or nome, brilho, estrias, escuro, dither, plano, nivel_min, bias))

    def _px(self, x):
        """Coluna do modelo -> coluna da imagem (espelho)."""
        return self.w - 1 - x if self.espelho else x

    def decalque(self, x, y, padrao, cores):
        """Píxeis desenhados à mão numa grelha de caracteres (olhos, fivela, botões).
        '.' = transparente; cada letra mapeia para uma cor RGB em cores."""
        x0 = int(round(x))
        if self.espelho:
            x0 = self.w - x0 - len(padrao[0])
            padrao = [row[::-1] for row in padrao]
        self.decalques.append((x0, int(round(y)), padrao, cores))

    def linha_px(self, a, b, cor, so_sobre=None):
        """Linha de 1 píxel (Bresenham) como decalque: costuras, debruns, cordões.
        so_sobre: nomes de partes onde a linha pode ser desenhada (o resto é saltado)."""
        x0, y0 = int(round(a[0])), int(round(a[1]))
        x1, y1 = int(round(b[0])), int(round(b[1]))
        dx, dy = abs(x1 - x0), -abs(y1 - y0)
        sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
        err = dx + dy
        pts = []
        while True:
            pts.append((self._px(x0), y0))
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy
        self.decalques.append(('linha', pts, cor, so_sobre))

    # -------------------------------------------------------- render
    def render(self, sombra_proj=(1.6, 2.2), forca_sombra=0.70, gradiente=0.10, grad_y=(20.0, 85.0),
               reflexo=0.16, textura=0.030):
        """grad_y = (y onde o gradiente global começa, altura até ao máximo). Por omissão os valores
        do herói (célula 96×112); as criaturas da Fase 2 passam a sua própria faixa.
        reflexo: luz refletida (do chão) no lado de sombra, junto à borda das formas com volume.
        textura: amplitude do ruído de valor/matiz por material (pintura menos lisa)."""
        ss = self.ss
        H, W = self.X.shape
        zbuf = np.full((H, W), -1e9, dtype=np.float32)
        lab = np.full((H, W), -1, dtype=np.int16)
        inten = np.zeros((H, W), dtype=np.float32)
        sil = np.full((H, W), 1e9, dtype=np.float32)       # SDF da silhueta inteira (para o alfa)
        Lxy = float(np.hypot(self.L[0], self.L[1])) or 1.0
        for idx, p in enumerate(self.partes):
            dentro = p.sdf < 0
            sil = np.minimum(sil, p.sdf)
            if not dentro.any():
                continue
            # só a caixa da peça (+2 subpíxeis: as diferenças centrais de np.gradient dentro da peça
            # só leem vizinhos a 1 subpíxel, por isso o resultado é bit a bit o da grelha inteira)
            ys_, xs_ = np.nonzero(dentro.any(axis=1))[0], np.nonzero(dentro.any(axis=0))[0]
            y0, y1 = max(0, int(ys_[0]) - 2), min(H, int(ys_[-1]) + 3)
            x0, x1 = max(0, int(xs_[0]) - 2), min(W, int(xs_[-1]) + 3)
            cx_ = (slice(y0, y1), slice(x0, x1))
            sdf = p.sdf[cx_]
            if p.plano:
                lum = np.full(sdf.shape, 0.62, dtype=np.float32)
            else:
                t = np.clip(-sdf / p.raio, 0.0, 1.0)
                alt = p.raio * np.sqrt(1.0 - (1.0 - t) ** 2)
                gy, gx = np.gradient(alt, 1.0 / ss)
                norma = np.sqrt(gx * gx + gy * gy + 1.0)
                nx, ny, nz = -gx / norma, -gy / norma, 1.0 / norma
                ndl = nx * self.L[0] + ny * self.L[1] + nz * self.L[2]
                lam = np.clip(ndl, 0.0, 1.0)
                lum = 0.66 * lam + 0.40 * lam ** 8
                if p.brilho:
                    lum = lum + p.brilho * lam ** 10
                if reflexo:
                    # normal rasante virada para baixo-direita (contra a luz): luz refletida do chão
                    contra = np.clip(-(nx * self.L[0] + ny * self.L[1]) / Lxy, 0.0, 1.0)
                    lum = lum + reflexo * contra * (1.0 - nz) ** 1.5
            if p.estrias:
                cx, cy, freq, amp, fase = p.estrias
                ang = np.arctan2(self.Y[cx_] - cy, self.X[cx_] - cx)
                lum = lum + amp * np.sin(ang * freq + fase + 0.35 * np.sin(ang * freq * 0.5 + 1.3))
            if textura:
                lum = lum + textura * self.ruido(3.2, _semente(p.material))[cx_]
            bias = p.bias[cx_] if isinstance(p.bias, np.ndarray) and p.bias.ndim == 2 else p.bias
            lum = lum - p.escuro + bias
            m = dentro[cx_] & (p.z > zbuf[cx_])
            zbuf[cx_][m] = p.z
            lab[cx_][m] = idx
            inten[cx_][m] = lum[m]
        # sombra projetada: as partes mais altas (em z) escurecem o que fica em baixo-direita delas
        dx, dy = int(round(sombra_proj[0] * ss)), int(round(sombra_proj[1] * ss))
        zs = np.full_like(zbuf, -1e9)
        zs[dy:, dx:] = zbuf[:H - dy, :W - dx]
        somb = (lab >= 0) & (zs > zbuf + 0.5)
        inten[somb] *= forca_sombra
        # gradiente global: a cabeça recebe mais luz que os pés (leitura da silhueta)
        inten -= gradiente * np.clip((self.Y - grad_y[0]) / grad_y[1], 0.0, 1.0)

        # ---- cor de cada subpíxel: rampa densa de 9 tons (luz linear), quantizada no subpíxel;
        # a média do bloco SS×SS dá as transições suaves entre tons e entre peças vizinhas.
        col = np.zeros((H, W, 3), dtype=np.float32)
        yy, xx = np.mgrid[0:H, 0:W]
        bay = BAYER4[(yy // ss) % 4, (xx // ss) % 4]
        temp = ruido(self.X, self.Y, 4.5, 311) if textura else None
        for idx in np.unique(lab):
            if idx < 0:
                continue
            p = self.partes[idx]
            dens = np.asarray(self.paleta.densa(p.material), dtype=np.float32)
            n = len(dens)
            m = lab == idx
            v = inten[m] * n + bay[m] * p.dither * 2.0 * (n / 5.0)
            q = np.clip(np.floor(v), p.nivel_min * 2, n - 1).astype(np.int64)
            c = dens[q]
            if temp is not None:
                # temperatura: manchas ligeiramente mais quentes/frias (variação de matiz do pintado)
                tk = temp[m][:, None] * textura * 0.9
                c = c * (1.0 + tk * np.array([1.0, 0.25, -1.0], dtype=np.float32))
            col[m] = c

        # ---- redução: rótulo por MODA (estrutura: contornos, linhas internas) e cor por MÉDIA
        h, w = self.h, self.w
        labB = lab.reshape(h, ss, w, ss).transpose(0, 2, 1, 3).reshape(h, w, ss * ss)
        intB = inten.reshape(h, ss, w, ss).transpose(0, 2, 1, 3).reshape(h, w, ss * ss)
        colB = col.reshape(h, ss, w, ss, 3).transpose(0, 2, 1, 3, 4).reshape(h, w, ss * ss, 3)
        cheio = labB >= 0
        cont = cheio.sum(axis=2)
        media = (colB * cheio[..., None]).sum(axis=2) / np.maximum(1, cont)[..., None]
        melhor = np.full((h, w), -1, dtype=np.int16)
        cont_melhor = np.zeros((h, w), dtype=np.int32)
        for idx in np.unique(lab):
            if idx < 0:
                continue
            c = (labB == idx).sum(axis=2)
            m = c > cont_melhor
            melhor[m] = idx
            cont_melhor[m] = c[m]
        melhor[cont < (ss * ss + 1) // 2] = -1           # o píxel é da figura se metade estiver coberta
        soma = np.zeros((h, w), dtype=np.float32)
        for idx in np.unique(melhor):
            if idx < 0:
                continue
            mm = labB == idx
            s = (intB * mm).sum(axis=2) / np.maximum(1, mm.sum(axis=2))
            soma[melhor == idx] = s[melhor == idx]
        self.rotulo = melhor
        self.intensidade = soma
        self.cor_media = lin_srgb(media)
        self.sil = sil
        return self._colorir()

    def _colorir(self):
        h, w = self.h, self.w
        lab = self.rotulo
        _limpar_orfaos(lab)
        img = np.zeros((h, w, 4), dtype=np.uint8)
        opaco = lab >= 0
        img[opaco, :3] = np.round(self.cor_media[opaco]).astype(np.uint8)
        img[opaco, 3] = 255
        # linhas internas: o píxel da parte de cima que encosta numa parte de outro grupo mais funda
        z = np.full((h, w), -1e9, dtype=np.float32)
        grupo = np.full((h, w), -1, dtype=np.int32)
        nomes = {}
        for idx in np.unique(lab):
            if idx < 0:
                continue
            p = self.partes[idx]
            z[lab == idx] = p.z
            grupo[lab == idx] = nomes.setdefault(p.grupo, len(nomes))
        linha = np.zeros((h, w), dtype=bool)
        for ddx, ddy in VIZ4:
            zv = _deslocar(z, ddx, ddy, -1e9)
            gv = _deslocar(grupo, ddx, ddy, -1)
            linha |= (lab >= 0) & (gv >= 0) & (gv != grupo) & (zv < z - 0.5)
        for idx in np.unique(lab):
            if idx < 0:
                continue
            p = self.partes[idx]
            m = linha & (lab == idx)
            escura = np.array(self.paleta.tom(p.material, 0), dtype=np.float32)
            # linha de oclusão a 85 %: mantém a estrutura sem o recorte duro de "outro jogo"
            img[m, :3] = np.round(img[m, :3] * 0.15 + escura * 0.85).astype(np.uint8)
        # decalques (olhos, botões, fivela...)
        nomes_parte = [p.nome for p in self.partes]
        for dec in self.decalques:
            if dec[0] == 'linha':
                _, pts, cor, so_sobre = dec
                for x, y in pts:
                    if 0 <= x < w and 0 <= y < h and lab[y, x] >= 0:
                        if so_sobre and not any(nomes_parte[lab[y, x]].startswith(s) for s in so_sobre):
                            continue
                        # cor int = tom k da rampa do material que está por baixo (costura "tom sobre tom")
                        img[y, x, :3] = self.paleta.tom(self.partes[lab[y, x]].material, cor) if isinstance(cor, int) else cor
                continue
            x0, y0, padrao, cores = dec
            for j, row in enumerate(padrao):
                for i, ch in enumerate(row):
                    if ch == '.' or ch == ' ':
                        continue
                    x, y = x0 + i, y0 + j
                    if 0 <= x < w and 0 <= y < h:
                        img[y, x, :3] = cores[ch]
                        img[y, x, 3] = 255
        self.imagem_interior = img.copy()
        return img

    def contornar(self, img, halo=True):
        """Atalho: contorno e halo com a cobertura da silhueta desta cena."""
        return contornar(img, self.rotulo, self.partes, self.paleta, halo=halo, sil=self.sil, ss=self.ss)


def _deslocar(a, dx, dy, vazio):
    """b[y, x] = a[y + dy, x + dx] (valor do vizinho), com 'vazio' fora da grelha."""
    h, w = a.shape
    b = np.full_like(a, vazio)
    ys = slice(max(0, -dy), h - max(0, dy))
    xs = slice(max(0, -dx), w - max(0, dx))
    ys2 = slice(max(0, dy), h - max(0, -dy))
    xs2 = slice(max(0, dx), w - max(0, -dx))
    b[ys, xs] = a[ys2, xs2]
    return b


def _limpar_orfaos(lab):
    """Píxel cujo rótulo não aparece em nenhum dos 4 vizinhos passa a ter o rótulo mais comum à volta."""
    viz = [_deslocar(lab, dx, dy, -2) for dx, dy in VIZ4]
    igual = np.zeros(lab.shape, dtype=bool)
    for v in viz:
        igual |= v == lab
    orf = ~igual
    for y, x in zip(*np.nonzero(orf)):
        vs = [int(v[y, x]) for v in viz if v[y, x] != -2]
        if vs:
            lab[y, x] = max(set(vs), key=lambda k: (vs.count(k), k))


def _dilatar(mask, r):
    """Dilatação binária por um disco de raio r (em subpíxeis). Não usa a SDF: as SDF aproximadas
    (elipses achatadas) subestimam a distância e alargariam o halo."""
    out = mask.copy()
    h, w = mask.shape
    ri = int(np.ceil(r))
    for dy in range(-ri, ri + 1):
        for dx in range(-ri, ri + 1):
            if (dx or dy) and dx * dx + dy * dy <= r * r:
                out[max(0, dy):h + min(0, dy), max(0, dx):w + min(0, dx)] |= \
                    mask[max(0, -dy):h + min(0, -dy), max(0, -dx):w + min(0, -dx)]
    return out


def _cobertura(sil, raio, ss, h, w):
    """Fração de cada píxel final a menos de 'raio' px da silhueta (máscara em supersampling)."""
    m = _dilatar(sil < 0, raio * ss).astype(np.float32)
    return m.reshape(h, ss, w, ss).mean(axis=(1, 3))


def contornar(img, rotulo, partes, paleta, halo=True, sil=None, ss=4):
    """Contorno exterior seletivo (1 px fora da silhueta, cor tirada da parte vizinha; mais suave
    do lado da luz) e, por fora, um anel com ALFA PARCIAL tirado da cobertura da silhueta em
    supersampling: halo claro no herói (como os sprites pintados do jogo) ou uma franja escura
    esbatida nos monstros. O interior da figura fica sempre opaco (WornOutfits lê a=1 no tronco)."""
    h, w = rotulo.shape
    opaco = img[:, :, 3] > 0
    out = img.copy()
    borda = np.zeros((h, w), dtype=bool)
    cov1 = _cobertura(sil, 1.0, ss, h, w) if sil is not None else None
    for (dx, dy) in ((1, 0), (0, 1), (-1, 0), (0, -1)):
        vo = _deslocar(opaco, dx, dy, False)
        vl = _deslocar(rotulo, dx, dy, -1)
        cand = ~opaco & ~borda & vo
        ys, xs = np.nonzero(cand)
        for y, x in zip(ys, xs):
            idx = int(vl[y, x])
            mat = partes[idx].material if idx >= 0 else None
            # o vizinho está à direita/abaixo => este píxel é o lado iluminado (cima-esquerda)
            clara = dx > 0 or dy > 0
            cor = paleta.linha(mat, clara=clara) if mat else paleta.contorno
            out[y, x, :3] = cor
            a = 1.0 if cov1 is None else min(1.0, max(0.55, cov1[y, x] * 1.2))
            out[y, x, 3] = int(round(255 * a))
        borda |= cand
    figura = out[:, :, 3] > 0
    anel = np.zeros((h, w), dtype=bool)
    for (dx, dy) in VIZ4:
        anel |= _deslocar(figura, dx, dy, False)
    anel &= ~figura
    if sil is None:
        if halo:
            out[anel] = paleta.halo
        return out
    if halo:
        # como o original pintado: anel claro quase opaco colado ao contorno e, por fora, uma franja
        # branca com alfa parcial (média ~0,35) que suaviza as diagonais e as curvas
        cov2 = _cobertura(sil, 2.0, ss, h, w)
        cov3 = _cobertura(sil, 2.6, ss, h, w)
        a_anel = np.clip(0.50 + 0.45 * cov2, 0.55, 0.92)
        out[anel, :3] = paleta.halo[:3]
        out[anel, 3] = np.round(a_anel[anel] * 255).astype(np.uint8)
        diag = np.zeros((h, w), dtype=bool)
        for (dx, dy) in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
            diag |= _deslocar(figura, dx, dy, False)
        franja = ~figura & ~anel & diag & (cov3 > 0.06)       # só fecha os cantos das diagonais
        out[franja, :3] = (242, 240, 236)
        out[franja, 3] = np.round(np.clip(cov3[franja] * 0.5, 0.05, 0.40) * 255).astype(np.uint8)
    else:
        cov2 = _cobertura(sil, 1.8, ss, h, w)
        alvo = ~figura & (cov2 > 0.12)
        out[alvo, :3] = paleta.contorno
        out[alvo, 3] = np.round(np.clip(cov2[alvo] * 0.45, 0.0, 0.45) * 255).astype(np.uint8)
    return out


def ampliar(img, k):
    return np.repeat(np.repeat(img, k, axis=0), k, axis=1)

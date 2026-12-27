"""Paletas e rampas de cor para a arte procedural.

Cada material tem uma rampa de 5 tons (sombra profunda, sombra, meio, luz, realce).
As rampas usam "hue shifting": as sombras puxam o matiz para o violeta frio e as luzes
para o amarelo quente, como na pixel art pintada à mão — evita sombras "sujas" (só escurecer).
"""
import colorsys


def hex_rgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def rgb_hex(c):
    return '#%02x%02x%02x' % tuple(int(round(v)) for v in c[:3])


def _puxar_matiz(h, alvo, quanto):
    """Desloca o matiz h na direção mais curta do matiz alvo (valores em 0..1)."""
    d = ((alvo - h + 0.5) % 1.0) - 0.5
    return (h + d * quanto) % 1.0


def rampa(base, n=5, sombra=0.50, luz=0.34, desvio=0.30, sat=0.16):
    """Rampa de n tons do mais escuro ao mais claro, com o tom base no meio.

    sombra/luz: quanto o valor (V do HSV) desce/sobe nas pontas.
    desvio: fração do caminho do matiz em direção ao violeta (sombras) / amarelo (luzes).
    sat: as sombras ganham saturação e as luzes perdem (luz "lavada" pelo sol).
    """
    r, g, b = [v / 255.0 for v in hex_rgb(base)]
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    meio = (n - 1) / 2.0
    out = []
    for i in range(n):
        k = (i - meio) / meio            # -1 (sombra) .. +1 (realce)
        if k < 0:
            hh = _puxar_matiz(h, 0.72, desvio * -k * 0.35)
            ss = min(1.0, s + sat * -k)
            vv = v * (1.0 + sombra * k * (0.85 if k > -0.6 else 1.0))
        else:
            hh = _puxar_matiz(h, 0.13, desvio * k * 0.35)
            ss = max(0.0, s - sat * k * 1.1)
            vv = v + (1.0 - v) * luz * k * 1.25 + luz * 0.12 * k
        vv = max(0.0, min(1.0, vv))
        rr, gg, bb = colorsys.hsv_to_rgb(hh, ss, vv)
        out.append((round(rr * 255), round(gg * 255), round(bb * 255)))
    return out


def srgb_lin(v):
    """Canal sRGB 0..255 -> luz linear 0..1."""
    c = v / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def misturar(a, b, t):
    return tuple(round(a[i] * (1 - t) + b[i] * t) for i in range(3))


class Paleta:
    """Conjunto de materiais nomeados -> rampa, mais as cores de contorno."""

    def __init__(self, materiais, contorno='#1e1216', halo=(222, 219, 214, 255)):
        self.rampas = {}
        self.contorno = hex_rgb(contorno)
        self.halo = halo
        for nome, spec in materiais.items():
            if isinstance(spec, dict):
                self.rampas[nome] = rampa(**spec)
            elif isinstance(spec, (list, tuple)) and isinstance(spec[0], str) and len(spec) > 1 and spec[0].startswith('#') and all(isinstance(x, str) for x in spec):
                self.rampas[nome] = [hex_rgb(x) for x in spec]   # rampa escrita à mão
            else:
                self.rampas[nome] = rampa(spec)

    def tom(self, material, i):
        """Tom i (0..4) da rampa de 5 âncoras: decalques, linhas e nivel_min usam sempre este índice."""
        r = self.rampas[material]
        return r[max(0, min(len(r) - 1, i))]

    def densa(self, material):
        """Rampa densa (9 tons para 5 âncoras) em luz LINEAR, para o sombreamento contínuo do raster.
        Entre cada par de âncoras entra o tom médio (em sRGB, perceptualmente regular) com um leve
        desvio de matiz: a meia-sombra puxa para o frio e a meia-luz para o quente, como na pintura."""
        cache = self.__dict__.setdefault('_densa', {})
        if material not in cache:
            r = self.rampas[material]
            out = []
            for i in range(len(r) - 1):
                out.append(r[i])
                a, b = r[i], r[i + 1]
                m = [(a[k] + b[k]) / 2.0 for k in range(3)]
                quente = (i + 0.5) / (len(r) - 1) - 0.5          # -0.5 (sombra) .. +0.5 (luz)
                m = [m[0] + 6.0 * quente, m[1] + 1.5 * quente, m[2] - 6.0 * quente]
                out.append(tuple(max(0.0, min(255.0, v)) for v in m))
            out.append(r[-1])
            cache[material] = [tuple(srgb_lin(v) for v in c) for c in out]
        return cache[material]

    def linha(self, material, clara=False):
        """Cor de contorno seletivo: o tom mais escuro do material misturado com o contorno geral.
        No lado iluminado (clara=True) a linha fica menos dura."""
        base = self.rampas[material][0]
        return misturar(base, self.contorno, 0.38 if clara else 0.70)

    def todas(self):
        cores = set()
        for r in self.rampas.values():
            cores.update(r)
        return sorted(cores)


# Paleta do herói desarmado: tirada do atlas original (castanhos quentes, camisa creme,
# pele pêssego) e harmonizada com as casas e o cenário (luz quente, sombras violáceas).
HEROI = {
    'pele': ['#7a3f36', '#b8694f', '#dc9a76', '#f0c29c', '#fbe2c4'],
    'pele_mao': ['#7a3f36', '#b06048', '#d48c68', '#eeb890', '#f8dcbc'],
    'cabelo': ['#2a171a', '#4e2c24', '#74452f', '#9c623f', '#c48a58'],
    'olho': ['#160c10', '#2a1818', '#4a2c22', '#6e4630', '#f6efe6'],
    'boca': ['#5a2626', '#8a3c34', '#b85a4a', '#d07a62', '#e09a80'],
    'camisa': ['#5e4a50', '#9a8078', '#c9b096', '#e6d4ba', '#f8eedc'],
    'colete': ['#2a1716', '#4a2a22', '#6a3f2e', '#8a573b', '#a8714c'],
    'debrum': ['#5a3a28', '#8a6040', '#b58a5a', '#d6b07a', '#ecd09c'],
    'cinto': ['#1c1012', '#30201c', '#46302a', '#5e443a', '#7a5c4c'],
    'ouro': ['#5a3a1c', '#9a6a2a', '#d0a040', '#f0d070', '#fff4b8'],
    'bracadeira': ['#2c1816', '#5a3024', '#82482e', '#a46440', '#c68456'],
    'saia': ['#3e2620', '#6e4a36', '#9a6c4c', '#bc8e64', '#d8b080'],
    'calca': ['#2e1c1c', '#4e3027', '#6e4733', '#8a5d43', '#a47454'],
    'bota': ['#2a191b', '#5a3824', '#8a5934', '#ae7a4a', '#cc9a66'],
    'sola': ['#140c10', '#22161a', '#342420', '#463228', '#5a4232'],
    'bolsa': ['#2c1a14', '#55331f', '#7f5230', '#a2723f', '#c49456'],
}


def paleta_heroi():
    return Paleta(HEROI)

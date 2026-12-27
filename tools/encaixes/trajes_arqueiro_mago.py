"""Trajes pintados do Arqueiro e do Mago: um corpo por armadura e uma camada por arma e aljava.

PYTHONPATH=<pasta com Pillow> python trajes_arqueiro_mago.py <pasta_client>

Parte da arte pintada (hero_archer.png e hero_mage.png), separada em camadas por camadas_arqueiro.py e
camadas_mago.py, e recolore cada peça. Os heróis têm 4 quadros x 4 direções de 96x112; as heroínas
(heroinas_arqueira_maga.py) têm 8 colunas e recebem as mesmas camadas deformadas para o corpo delas.
Ordem de desenho:
    arqueiro: corpo -> aljava -> arco          mago: corpo -> cajado -> punho
    sem armadura: aljava (de frente) -> corpo base -> aljava -> arma -> punho
As cores do tecido e do debrum vêm de client/scripts/worn_outfits.gd (DESIGNS), a única fonte; aqui só se
juntam a cor dos ombros/capuz, que distingue conjuntos de tom parecido, e as cores dos arcos e aljavas.
Grava assets/visual110/trajes/**.png e scripts/hero_trajes.gd.

Para acrescentar um item: uma linha em DESIGNS (armadura) ou nas tabelas abaixo, e correr de novo. Depois:
    godot --headless --path client --import
"""
import colorsys
import re
import sys
import unicodedata
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
import cajados
import camadas_arqueiro
import camadas_mago
import heroinas_arqueira_maga as heroinas
import sem_armadura
from heroina_trajes import abertura

W, H = 96, 112
UNIVERSAIS = ('Armadura de couro', 'Colete do Salgueiro', 'Couraça do Eco')
ARMADURAS = {
    'Arqueiro': ('Colete do Explorador', 'Colete de cacador', 'Colete do Batedor', 'Colete de couro batido',
                 'Colete da Sombra Verde', 'Colete do Patrulheiro', 'Colete do Sino Partido') + UNIVERSAIS,
    'Mago': ('Veste do Aprendiz', 'Veste de seda', 'Manto do Eco', 'Manto do Conjurador', 'Manto do Arquimago',
             'Manto das Estrelas', 'Manto do Sino Partido') + UNIVERSAIS,
}
# Capuz do arqueiro ou capa dos ombros do mago, quando não é da cor do tecido (como nos ícones).
OMBROS = {
    'Colete do Batedor': 'd8c094', 'Colete de couro batido': 'c07a52', 'Colete do Salgueiro': 'd9cfa6',
    'Couraça do Eco': '4f9cc8', 'Manto do Eco': '7f96e6', 'Manto das Estrelas': '5a68c0',
    'Manto do Sino Partido': 'dccfa0', 'Manto do Conjurador': '2f7a58', 'Colete da Sombra Verde': '7d7a22',
    ('Arqueiro', 'Armadura de couro'): '6d8a58', ('Mago', 'Armadura de couro'): '4f7ea8',
}
# Ajustes só para estas classes (o Guerreiro usa DESIGNS tal como está).
TECIDO = {'Manto do Eco': '3a468c', 'Manto das Estrelas': '2b2f6e', 'Colete da Sombra Verde': '5e4a26',
          'Colete de couro batido': '6d4833'}
# madeira, enfeite (cor, forma) — os arcos de topo têm espinhos ou folhas, como no ícone
ARCOS = {
    'Arco do Aprendiz': ('c08a5a', None), 'Arco de cacador': ('b08a48', None),
    'Arco composto': ('8f4a1c', ('d2691e', 'folha')), 'Arco longo de teixo': ('4f9a3c', ('86e04c', 'espinho')),
    'Arco do Vigia Runico': ('b77438', ('8fa824', 'folha')), 'Arco da Bruma Antiga': ('3f86cc', ('7fd8fa', 'espinho')),
    'Arco do Sino Partido': (None, None),       # a arte pintada, com a conta do traje do Sino
}
CAJADOS = ('Cajado do Aprendiz', 'Cajado de carvalho', 'Cajado de cristal', 'Cajado do Arquimago',
           'Cajado do Eco Runico', 'Cajado do Firmamento', 'Cajado do Sino Partido')
ALJAVAS = {'Aljava de couro': 'a8703e', 'Aljava reforcada': '3f9c60', 'Aljava do Sino Partido': None}
ORBES = {'Orbe de vidro': '56a2c2', 'Orbe do Vidente': '2cae6c', 'Orbe do Sino Partido': '9a34cc'}


def slug(texto):
    s = unicodedata.normalize('NFKD', texto).encode('ascii', 'ignore').decode().lower()
    return ''.join(c if c.isalnum() else '_' for c in s).strip('_')


def hls(cor):
    if isinstance(cor, str):
        cor = tuple(int(cor[i:i + 2], 16) for i in (0, 2, 4))
    h, l, s = colorsys.rgb_to_hls(cor[0] / 255, cor[1] / 255, cor[2] / 255)
    return h * 360, l, s


def rgb(h, l, s):
    r, g, b = colorsys.hls_to_rgb((h % 360) / 360, max(0.0, min(1.0, l)), max(0.0, min(1.0, s)))
    return round(r * 255), round(g * 255), round(b * 255)


def rampa(l, referencia, cor):
    """Tom da cor nova com a mesma luz relativa da arte (referencia = luz média da peça pintada)."""
    h, lc, s = cor
    k = l / referencia
    novo = lc * k if k <= 1 else lc + (0.92 - lc) * min(1.0, (k - 1) * 0.42)
    return rgb(h, novo, s * (1.0 if k <= 1 else 1.0 - 0.12 * (k - 1)))


def pintar(im, regra):
    """regra(h, l, s, x, y, X, Y) -> cor nova ou None; x, y na célula e X, Y na folha."""
    im = im.copy()
    px = im.load()
    for Y in range(im.height):
        for X in range(im.width):
            p = px[X, Y]
            if p[3]:
                n = regra(*hls(p), X % W, Y % H, X, Y)
                if n:
                    px[X, Y] = tuple(n) + (255,)
    return im


def rosto_arqueiro():
    """Píxeis de rosto e cabelo na folha do arqueiro: nunca se recolorem."""
    m = set()
    for f in range(4):
        cx = {0: 48, 1: 48.5, 2: 49, 3: 49}[f]
        m |= {(f * W + x, y) for y in range(17, 41) for x in range(W)
              if ((x + .5 - cx) / 11.5) ** 2 + ((y + .5 - 29) / 11.5) ** 2 <= 1}
        for d in (2, 3):
            m |= {(f * W + x, d * H + y) for x, y in camadas_arqueiro.mascara([abertura(d, f)])}
    return m


def vestir_arqueiro(corpo, tecido, debrum, ombros, rosto):
    t, d, o = hls(tecido), hls(debrum), hls(ombros)
    quente = t[0] <= 45 or t[0] >= 340      # tecido castanho: o couro escurece para não se confundir

    def regra(h, l, s, x, y, X, Y):
        if (X, Y) in rosto and not (y >= 35 and 60 <= h <= 170 and s > 0.2):       # a gola verde sob o queixo é roupa
            return None
        if 60 <= h <= 170 and s > 0.12:
            return rampa(l, 0.27, o if y <= CAPUZ[Y // H] else t)
        if 36 <= h < 60 and s > 0.25 and l > 0.16:
            return rampa(l, 0.52, d)
        if (y <= CAPUZ[Y // H] and 8 <= h < 60 and s > 0.35 and l > 0.24) or (y > 64 and 26 <= h < 60 and s > 0.6 and l > 0.35):
            return rampa(l, 0.52, d)        # laranja do debrum no capuz e na bainha
        if quente and y > 40 and 5 <= h <= 32 and 0.15 < s < 0.62 and l < 0.36:
            return rgb(h - 4, l * 0.70, s * 0.72)
        return None
    return pintar(corpo, regra)


CAPUZ = [43, 46, 44, 44]        # até onde vai o capuz, por direção
CAPA = [53, 55, 57, 57]         # até onde vai a capa dos ombros do mago


def sino_arqueiro(corpo):
    """A mesma conta de recolorir_trajes.py: reproduz hero_archer_sino.png."""
    return pintar(corpo, lambda h, l, s, x, y, X, Y: rgb(298, l * 0.95, min(1, s * 1.1)) if 60 <= h <= 170 and s > 0.15 else None)


def vestir_mago(corpo, partes, tecido, debrum, ombros):
    t, d, o = hls(tecido), hls(debrum), hls(ombros)
    pt = partes.load()
    M = camadas_mago

    def regra(h, l, s, x, y, X, Y):
        p = pt[X, Y]
        if p == M.FORRO_P:
            return rampa(l, 0.46, t) if s > 0.15 and 225 <= h <= 310 else None
        if p == M.OURO:
            return rampa(l, 0.60, d)
        if p != M.TUNICA or l < 0.09:
            return None
        if 225 <= h <= 312 and s > 0.15:
            return rampa(l, 0.46, o if y <= CAPA[Y // H] and l > 0.12 else t)
        if h < 34 and l < 0.30 or s < 0.12 and l < 0.30:        # couro do cinto e contornos
            return None
        return rampa(l, 0.60, d)        # tudo o que resta na túnica é debrum, também o que ficou rosa ou branco
    return pintar(corpo, regra)


def pintar_arco(camada, madeira, enfeite):
    if not madeira:
        return sino_arqueiro(camada)
    c = hls(madeira)
    im = pintar(camada, lambda h, l, s, x, y, X, Y: rampa(l, 0.42, c) if h <= 50 and s > 0.18 and l > 0.10 else None)
    if enfeite:
        enfeitar(im, *enfeite)
    return im


FORMAS = {'espinho': ((0, 1), (0, 2), (0, 3), (0, 4), (0, 2), (0, 1)),
          'folha': ((1, 2), (0, 3), (0, 4), (1, 5), (2, 4))}


def enfeitar(im, cor, forma):
    """Espinhos ou folhas no lado de fora do arco, sempre na mesma altura relativa da peça."""
    c = hls(cor)
    px = im.load()
    for d in range(4):
        fora = [1, -1, -1, 1][d]
        for f in range(4):
            X0, Y0 = f * W, d * H
            cel = im.crop((X0, Y0, X0 + W, Y0 + H))
            y0, y1 = cel.getbbox()[1], cel.getbbox()[3]
            alt = max(y1 - y0, 46)      # de perfil o braço de baixo fica atrás do corpo
            for frac in (0.16, 0.36, 0.72, 0.90):
                topo = int(y0 + alt * frac)
                desenho = {}
                for k, (a, b) in enumerate(FORMAS[forma]):
                    y = topo + k
                    xs = [x for x in range(W) if y < H and px[X0 + x, Y0 + y][3]]
                    if not xs:
                        continue
                    borda = max(xs) if fora > 0 else min(xs)
                    for i in range(a, b + 1):
                        x = borda + fora * i
                        if 0 <= x < W:
                            desenho[x, y] = i == b or k in (0, len(FORMAS[forma]) - 1)
                for (x, y), contorno in desenho.items():
                    px[X0 + x, Y0 + y] = (rgb(c[0], c[1] * 0.28, c[2] * 0.8) if contorno else
                                          rampa(0.42 + 0.14 * ((x + y) % 2), 0.46, c)) + (255,)


def pintar_aljava(camada, cor):
    if not cor:
        return sino_arqueiro(camada)
    c = hls(cor)
    # só o tubo e a correia: as penas (claras) e as hastes das flechas ficam como estão
    return pintar(camada, lambda h, l, s, x, y, X, Y: rampa(l, 0.34, c) if y >= 36 and h <= 45 and 0.2 < s and 0.08 < l < 0.62 else None)


def orbe(cor):
    """Esfera com aro escuro e brilho, da cor do ícone, legível a 10 px. Folha de 24x24."""
    base = hls(cor)
    out = Image.new('RGBA', (24, 24), (0, 0, 0, 0))
    b = out.load()
    for y in range(24):
        for x in range(24):
            dx, dy = x + .5 - 12, y + .5 - 12
            q = (dx * dx + dy * dy) ** 0.5
            if q <= 7.6:
                if q > 6.4:
                    c = rgb(base[0], 0.13, 0.5)
                else:
                    luz = max(0.0, 1.2 - ((dx + 2.2) ** 2 + (dy + 2.6) ** 2) ** 0.5 / 7.5)
                    c = rgb(base[0], base[1] * (0.6 + 0.75 * luz) + (0.10 if q > 5.2 and dy > 2 else 0), base[2])
                b[x, y] = c + (255,)
    for x, y in ((9, 8), (10, 8), (8, 9), (9, 9), (14, 15)):
        b[x, y] = (255, 255, 255, 255)
    return out


def centros(folha, colunas):
    """Centro da camada em cada direção (repouso), para o brilho do encantamento."""
    saida = []
    for d in range(4):
        x0, y0, x1, y1 = folha.crop((0, d * H, W, d * H + H)).getbbox()
        saida.append(((x0 + x1) / 2, (y0 + y1) / 2))
    return saida


def por_celula(fazer, colunas=4):
    folha = Image.new('RGBA', (W * colunas, H * 4), (0, 0, 0, 0))
    for d in range(4):
        for f in range(colunas):
            folha.paste(fazer(d, f), (f * W, d * H))
    return folha


def sem_cabeca_nem_punho(corpo, partes):
    im = corpo.copy()
    a, p = im.load(), partes.load()
    for y in range(im.height):
        for x in range(im.width):
            if p[x, y] == camadas_mago.CABECA_P:
                a[x, y] = (0, 0, 0, 0)
    return im


def cel(folha, d, f):
    return folha.crop((f * W, d * H, f * W + W, d * H + H))


def cores(raiz):
    """DESIGNS de worn_outfits.gd: armadura -> (tecido, debrum)."""
    texto = (raiz / 'scripts' / 'worn_outfits.gd').read_text(encoding='utf-8')
    return {m[0]: (m[1], m[2]) for m in re.findall(r'^\t"([^"]+)": \["\w+", ?"([0-9a-f]{6})", ?"([0-9a-f]{6})"', texto, re.M)}


def camadas(raiz):
    """Todas as camadas masculinas: {nome: folha}, por grupo."""
    v = raiz / 'assets' / 'visual110'

    def abrir(nome):
        return Image.open(v / nome).convert('RGBA')
    arte = camadas_arqueiro.limpar_celulas(abrir('hero_archer.png'))
    a_corpo, a_aljava, a_arco = camadas_arqueiro.separar(arte)
    erro = camadas_arqueiro.conferir(arte, a_corpo, a_aljava, a_arco)
    if erro:
        raise SystemExit(f'As camadas do arqueiro não refazem a arte: {erro} píxeis diferentes')
    original = abrir('hero_unarmed_detailed.png')
    base = camadas_mago.repor_rosto(camadas_arqueiro.limpar_celulas(original.copy()), original)
    m_corpo, m_punho, partes = camadas_mago.separar(abrir('hero_mage.png'), a_corpo, base)
    nu = sem_armadura.uniformizar(base)
    paleta, rosto = cores(raiz), rosto_arqueiro()
    g = {'corpos': {('Arqueiro', ''): nu, ('Mago', ''): nu}, 'arcos': {}, 'arcos_sem': {}, 'cajados': {}, 'cajados_sem': {},
         'aljavas': {}, 'partes': partes, 'punho': m_punho, 'moldes': {}}
    for classe, itens in ARMADURAS.items():
        for item in itens:
            tecido, debrum = paleta[item]
            tecido = TECIDO.get(item, tecido)
            ombros = OMBROS.get((classe, item), OMBROS.get(item, tecido))
            if (classe, item) == ('Arqueiro', 'Colete do Sino Partido'):
                im = sino_arqueiro(a_corpo)
            elif classe == 'Arqueiro':
                im = vestir_arqueiro(a_corpo, tecido, debrum, ombros, rosto)
            else:
                im = vestir_mago(m_corpo, partes, tecido, debrum, ombros)
            g['corpos'][classe, item] = im
    for item, (madeira, enfeite) in ARCOS.items():
        im = pintar_arco(a_arco, madeira, enfeite)
        g['arcos'][item] = im
        g['arcos_sem'][item] = por_celula(lambda d, f: sem_armadura.arco_na_mao(im, sem_armadura.MAO_ARCO[d][f], d))
    for item in CAJADOS:
        m = cajados.molde(Image.open(raiz / 'assets/icones/itens/cajados' / f'{slug(item)}.png').convert('RGBA'))
        g['moldes'][item] = m
        g['cajados'][item] = por_celula(lambda d, f: cajados.desenhar(m, *camadas_mago.HASTE[d][f], espelho=d in (0, 2)))
        g['cajados_sem'][item] = por_celula(lambda d, f: cajados.desenhar(m, *sem_armadura.HASTE_SEM[d][f], espelho=d in (0, 2)))
    for item, cor in ALJAVAS.items():
        g['aljavas'][item] = pintar_aljava(a_aljava, cor)
    g['punho_arco_sem'] = por_celula(lambda d, f: sem_armadura.punho(cel(nu, d, f), sem_armadura.MAO_ARCO[d][f]))
    g['punho_cajado_sem'] = por_celula(lambda d, f: sem_armadura.punho(cel(nu, d, f), sem_armadura.MAO_CAJADO[d][f]))
    g['corte'] = lambda im: sem_cabeca_nem_punho(im, partes)
    g['mao_livre'] = camadas_mago.MAO_LIVRE
    g['mao_livre_sem'] = sem_armadura.MAO_LIVRE
    return g


def vetores(pontos):
    return '[' + ', '.join(f'Vector2({x:g}, {y:g})' for x, y in pontos) + ']'


def gravar_genero(g, destino, colunas):
    """Grava as folhas e devolve o dicionário GDScript de um género."""
    destino.mkdir(parents=True, exist_ok=True)
    res = 'res://assets/visual110/trajes/' + destino.name + '/'
    usados = {}

    def gravar(im, nome):
        assert im.size == (W * colunas, H * 4), nome
        im.save(destino / nome, optimize=True)
        usados[nome] = 1
        return f'"{res}{nome}"'
    s = ['{', '\t"corpos": {']
    nu = gravar(g['corpos']['Arqueiro', ''], 'sem_armadura.png')
    for (classe, item), im in g['corpos'].items():
        s.append(f'\t\t"{classe}|{item}": ' + (nu if not item else gravar(im, f'{classe.lower()}_{slug(item)}.png')) + ',')
    s += ['\t},', '\t# arma: [classe, camada com armadura, camada sem armadura]', '\t"armas": {']
    for classe, com, sem in (('Arqueiro', 'arcos', 'arcos_sem'), ('Mago', 'cajados', 'cajados_sem')):
        for item in g[com]:
            s.append(f'\t\t"{item}": ["{classe}", {gravar(g[com][item], slug(item) + ".png")}, {gravar(g[sem][item], slug(item) + "_sem.png")}],')
    s += ['\t},', '\t"aljavas": {']
    for item, im in g['aljavas'].items():
        s.append(f'\t\t"{item}": {gravar(im, slug(item) + ".png")},')
    s += ['\t},', f'\t"punho": {gravar(g["punho"], "mago_punho.png")},', '\t# mão que segura a arma, sem armadura',
          '\t"punho_sem": {"Arqueiro": ' + gravar(g['punho_arco_sem'], 'sem_punho_arco.png') + ', "Mago": ' + gravar(g['punho_cajado_sem'], 'sem_punho_cajado.png') + '},']
    um = next(iter(g['cajados'].values()))
    s += ['\t# centros do brilho por direção: [com armadura, sem armadura]',
          '\t"centro": {', f'\t\t"Arqueiro": [{vetores(centros(g["arcos"]["Arco do Aprendiz"], colunas))}, {vetores(centros(g["arcos_sem"]["Arco do Aprendiz"], colunas))}],',
          f'\t\t"Mago": [{vetores([(x, 32) for x, _ in centros(um, colunas)])}, {vetores([(x, 32) for x, _ in centros(g["cajados_sem"]["Cajado do Aprendiz"], colunas)])}],',
          f'\t\t"aljava": {vetores([(x, y + 4) for x, y in centros(g["aljavas"]["Aljava de couro"], colunas)])},', '\t},']
    for chave in ('mao_livre', 'mao_livre_sem'):
        s += [f'\t"{chave}": ['] + [f'\t\t{vetores(l)},' for l in g[chave]] + ['\t],']
    s += ['\t# desvio da aljava sem armadura (vai por trás do corpo, menos de costas); cajado por trás do corpo, por direção',
          f'\t"aljava_sem": {vetores(g.get("aljava_sem", [(8, 4), (0, 0), (-6, 2), (6, 2)]))},',
          '\t"cajado_atras": ' + ('[true, false, true, true],' if colunas == 8 else '[false, false, false, false],'), '}']
    for velho in destino.glob('*.png'):
        if velho.name not in usados:
            raise SystemExit(f'Folha que já não é usada: {velho}')
    return s, len(usados)


def main(raiz):
    raiz = Path(raiz)
    destino = raiz / 'assets' / 'visual110' / 'trajes'
    g = camadas(raiz)
    m, nm = gravar_genero(g, destino / 'm', 4)
    f, nf = gravar_genero(heroinas.camadas(raiz, g, sys.modules[__name__]), destino / 'f', heroinas.COLS)
    (destino / 'orbes').mkdir(exist_ok=True)
    gd = ['extends RefCounted', '',
          '# Gerado por tools/encaixes/trajes_arqueiro_mago.py — não editar à mão.',
          '# Trajes pintados do Arqueiro e do Mago, em camadas sobre a mesma célula de 96x112. Corpo por',
          '# "classe|armadura" ("classe|" é sem armadura), arma e aljava na pose pintada, punho por cima da haste.',
          '# As mãos livres ("mao_livre", onde assenta a orbe) são [direção][quadro].']
    gd += ['const MASCULINO := ' + m[0]] + m[1:] + ['const FEMININO := ' + f[0]] + f[1:]
    gd += ['const ORBES := {']
    for item, cor in ORBES.items():
        orbe(cor).save(destino / 'orbes' / f'{slug(item)}.png')
        gd.append(f'\t"{item}": "res://assets/visual110/trajes/orbes/{slug(item)}.png",')
    gd += ['}', '']
    (raiz / 'scripts' / 'hero_trajes.gd').write_text('\n'.join(gd), encoding='utf-8', newline='\n')
    print(nm, 'folhas masculinas,', nf, 'femininas,', len(ORBES), 'orbes')


if __name__ == '__main__':
    main(sys.argv[1])

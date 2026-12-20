"""Gera os ícones da loja de Mago e Arqueiro a partir de ícones existentes.

PYTHONPATH=<pasta com Pillow> python novos_icones.py <pasta_client>

Cada novo ícone é um ícone pintado já existente com matiz, saturação e brilho
alterados, para a loja não repetir a mesma imagem. As cores novas são as que
WornOutfits.DESIGNS usa para desenhar a peça no corpo do herói.
"""
import colorsys
import sys
from pathlib import Path
from PIL import Image

base = Path(sys.argv[1]) / 'assets' / 'icones' / 'itens'


def tom(src, dst, matiz=None, sat=1.0, luz=1.0, so_cor=None):
    """matiz: novo matiz (graus) para píxeis coloridos; metal e contornos (s<0.15) ficam."""
    im = Image.open(base / src).convert('RGBA')
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            h, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
            if matiz is not None and s > 0.15:
                h = matiz / 360
            s = min(1, s * sat)
            l = max(0, min(1, l * luz))
            r2, g2, b2 = colorsys.hls_to_rgb(h, l, s)
            px[x, y] = (round(r2 * 255), round(g2 * 255), round(b2 * 255), a)
    (base / dst).parent.mkdir(parents=True, exist_ok=True)
    im.save(base / dst)


ICONES = [
    # Arqueiro
    ('arcos/arco_do_aprendiz.png', 'arcos/arco_de_cacador.png', 32, 1.0, 0.92),
    ('arcos/arco_do_vigia_runico.png', 'arcos/arco_composto.png', 25, 0.9, 1.0),
    ('arcos/arco_da_bruma_antiga.png', 'arcos/arco_longo_de_teixo.png', 100, 0.8, 0.85),
    ('vestimentas_arqueiro/colete_do_explorador.png', 'vestimentas_arqueiro/colete_de_cacador.png', 95, 0.9, 0.9),
    ('vestimentas_arqueiro/colete_do_batedor.png', 'vestimentas_arqueiro/colete_de_couro_batido.png', 22, 0.8, 0.8),
    ('vestimentas_arqueiro/colete_da_sombra_verde.png', 'vestimentas_arqueiro/colete_do_patrulheiro.png', 165, 0.85, 1.05),
    ('aljavas/aljava_do_sino_partido.png', 'aljavas/aljava_de_couro.png', 28, 0.9, 0.9),
    ('aljavas/aljava_do_sino_partido.png', 'aljavas/aljava_reforcada.png', 140, 0.9, 0.85),
    # Mago
    ('cajados/cajado_do_aprendiz.png', 'cajados/cajado_de_carvalho.png', 35, 1.0, 0.9),
    ('cajados/cajado_do_eco_runico.png', 'cajados/cajado_de_cristal.png', 190, 1.1, 1.0),
    ('cajados/cajado_do_firmamento.png', 'cajados/cajado_do_arquimago.png', 350, 1.0, 1.0),
    ('tunicas/veste_do_aprendiz.png', 'tunicas/veste_de_seda.png', 175, 0.9, 1.05),
    ('tunicas/manto_do_eco.png', 'tunicas/manto_do_conjurador.png', 150, 0.9, 0.95),
    ('tunicas/manto_das_estrelas.png', 'tunicas/manto_do_arquimago.png', 8, 0.85, 0.95),
    ('orbes_grimorios/orbe_do_sino_partido.png', 'orbes_grimorios/orbe_de_vidro.png', 195, 0.6, 1.1),
    ('orbes_grimorios/orbe_do_sino_partido.png', 'orbes_grimorios/orbe_do_vidente.png', 150, 1.1, 1.0),
]
for src, dst, matiz, sat, luz in ICONES:
    tom(src, dst, matiz, sat, luz)
print(len(ICONES), 'icones')

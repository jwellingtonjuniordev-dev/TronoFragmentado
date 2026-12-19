"""Recolore os trajes completos do Sino Partido com as cores dos ícones dos itens.

python recolorir_trajes.py <pasta_client>     (requer Pillow)

hero_warrior.png (aço e capa azul) -> hero_warrior_sino.png (placas magenta, capa roxa, ouro)
hero_archer.png (capuz verde)      -> hero_archer_sino.png (capuz roxo)
Pele, cabelo, couro, ouro e contornos ficam iguais; só os tons do traje mudam de matiz.
"""
import colorsys
import sys
sys.path.insert(0, str(__import__('pathlib').Path(__file__).parent))
from pathlib import Path
from PIL import Image


def recolor(src, dst, regra, limpar_fundo=False):
    im = Image.open(src).convert('RGBA')
    if limpar_fundo:
        # O atlas do arqueiro traz o fundo branco entre o arco e a corda (tools/encaixes/limpar_fundo.py).
        from limpar_fundo import limpar
        limpar(im)
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            h, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
            novo = regra(h * 360, l, s, y % 112)
            if novo:
                h2, l2, s2 = novo
                r2, g2, b2 = colorsys.hls_to_rgb(h2 / 360, max(0, min(1, l2)), max(0, min(1, s2)))
                px[x, y] = (round(r2 * 255), round(g2 * 255), round(b2 * 255), a)
    im.save(dst)


def guerreiro(h, l, s, y):
    # capa e tabardo azuis -> roxo do ícone (913a94 / 542742)
    if 195 <= h <= 250 and s > 0.22:
        return 300, l * 0.92, min(1, s * 1.05)
    # aço (cinza azulado) das placas, abaixo da cabeça -> rosa-magenta (a34080 / 7a3a58)
    if y > 38 and s < 0.22 and 0.18 < l < 0.92:
        return 325, l * 0.88, 0.42
    return None


def arqueiro(h, l, s, y):
    # verdes do capuz e do manto -> roxo do ícone (913a94 / 4b1856)
    if 60 <= h <= 170 and s > 0.15:
        return 298, l * 0.95, min(1, s * 1.1)
    return None


client = Path(sys.argv[1]) / 'assets' / 'visual110'
recolor(client / 'hero_warrior.png', client / 'hero_warrior_sino.png', guerreiro)
recolor(client / 'hero_archer.png', client / 'hero_archer_sino.png', arqueiro, limpar_fundo=True)
print('ok')


# Ícones próprios para as recompensas de expedição, que reaproveitavam ícones de outros itens.
icones = Path(sys.argv[1]) / 'assets' / 'icones' / 'itens'


def salgueiro(h, l, s, y):
    # couro castanho do Colete do Batedor -> verde-musgo do salgueiro (286655 / 99c851); pelo fica claro
    if (h < 45 or h > 340) and s > 0.18 and l < 0.75:
        return 150, l * 0.95, min(1, s * 0.9)
    return None


def eco(h, l, s, y):
    # azul do Bastião -> roxo do Eco (4e388a); ouro -> prata azulada (c3e8ff)
    if 190 <= h <= 250 and s > 0.2:
        return 262, l, s
    if 30 <= h <= 60 and s > 0.35:
        return 200, min(0.92, l * 1.08), 0.55
    return None


recolor(icones / 'vestimentas_arqueiro' / 'colete_do_batedor.png', icones / 'vestimentas_arqueiro' / 'colete_do_salgueiro.png', salgueiro)
recolor(icones / 'armaduras' / 'armadura_do_bastiao.png', icones / 'armaduras' / 'couraca_do_eco.png', eco)
print('icones ok')

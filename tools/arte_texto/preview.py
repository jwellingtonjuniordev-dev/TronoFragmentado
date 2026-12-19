"""Pré-visualização ampliada sobre xadrez: python preview.py saida.png"""
import sys
from PIL import Image
import herois
img, pontos = herois.atlas()
bg = Image.new('RGBA', img.size)
px = bg.load()
for y in range(img.height):
    for x in range(img.width):
        px[x, y] = (70, 90, 70, 255) if (x // 12 + y // 12) % 2 else (90, 110, 90, 255)
bg.alpha_composite(img)
for d, linha in enumerate(pontos):
    for f, p in enumerate(linha):
        for nome, cor in (('mao_dir', (255, 0, 0, 255)), ('mao_esq', (0, 120, 255, 255))):
            x, y = p[nome]
            for dx in (-1, 0, 1):
                bg.putpixel((f * 96 + x + dx, d * 112 + y), cor)
bg.resize((img.width * 2, img.height * 2), Image.NEAREST).save(sys.argv[1])

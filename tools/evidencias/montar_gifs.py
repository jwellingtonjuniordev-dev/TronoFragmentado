"""Monta os GIFs e a página HTML de conferência a partir das capturas de tests/*.gd.

PYTHONPATH=<Pillow> python montar_gifs.py <pasta_capturas> <saida.html>
Espera, em <pasta_capturas>: frames_walk/, frames_attack/, noite_antes.png, noite_depois.png,
criacao_*.png, mundo_*.png, encaixes_f.png, armaduras_f.png, e antes/*.png (imagens antigas).
Cada imagem vai embutida em base64: o HTML funciona sozinho, offline.
"""
import base64, io, sys
from pathlib import Path
from PIL import Image


def gif_de(pasta, destino, ms, crop=None, escala=1.0):
    quadros = sorted(Path(pasta).glob('f_*.png'))
    ims = []
    for q in quadros:
        im = Image.open(q).convert('RGB')
        if crop:
            im = im.crop(crop)
        if escala != 1.0:
            im = im.resize((int(im.width * escala), int(im.height * escala)), Image.LANCZOS)
        ims.append(im.quantize(colors=128, method=Image.MEDIANCUT, dither=Image.NONE))
    ims[0].save(destino, save_all=True, append_images=ims[1:], duration=ms, loop=0, optimize=False)
    return destino


def b64(path, mime):
    return f'data:{mime};base64,' + base64.b64encode(Path(path).read_bytes()).decode()


def recorte(src, box, escala, destino):
    im = Image.open(src).convert('RGBA').crop(box)
    im = im.resize((int(im.width * escala), int(im.height * escala)), Image.NEAREST)
    im.save(destino)
    return destino


if __name__ == '__main__':
    pasta, saida = Path(sys.argv[1]), Path(sys.argv[2])
    gif_de(pasta / 'frames_walk', pasta / 'marcha.gif', 50, crop=(0, 0, 1000, 800), escala=0.8)
    gif_de(pasta / 'frames_attack', pasta / 'golpe.gif', 60, crop=(0, 0, 1000, 800), escala=0.8)
    print('GIFs gravados em', pasta)


def pagina(pasta, saida, resultados):
    """Escreve a página HTML de conferência (tudo embutido)."""
    pasta = Path(pasta)
    tmp = pasta / '_recortes'
    tmp.mkdir(exist_ok=True)
    mundo = {}
    for nome, rotulo in (('f_guerreiro', 'Guerreiro (feminino)'), ('f_arqueiro', 'Arqueiro (feminino)'),
                         ('f_mago', 'Mago (feminino)'), ('m_guerreiro', 'Guerreiro (masculino, para comparar)')):
        mundo[rotulo] = recorte(pasta / f'mundo_{nome}.png', (120, 100, 300, 230), 4, tmp / f'{nome}.png')
    noite = {k: recorte(pasta / f'noite_{k}.png', (60, 80, 460, 340), 2, tmp / f'noite_{k}.png') for k in ('antes', 'depois')}

    def img(path, alt, mime='image/png', largura=None):
        w = f' style="max-width:{largura}px"' if largura else ''
        return f'<img src="{b64(path, mime)}" alt="{alt}"{w}>'

    def tabela(rows):
        return '<table>' + ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>' for r in rows) + '</table>'

    h = ['''<!doctype html><html lang="pt"><head><meta charset="utf-8"><title>Conferir mudanças · Crónicas do Trono Fragmentado</title>
<style>body{background:#16211c;color:#e8e2cc;font:15px/1.5 system-ui,sans-serif;margin:0;padding:24px;max-width:1100px;margin:auto}
h1,h2,h3{color:#eac77e}h2{border-bottom:1px solid #4a5c50;padding-bottom:4px;margin-top:40px}
img{max-width:100%;border:1px solid #3a4a40;background:#223028;image-rendering:pixelated}.par{display:flex;gap:16px;flex-wrap:wrap}.par figure{margin:0;flex:1 1 320px}
figcaption{font-size:13px;color:#b9c4b6;margin-top:4px}table{border-collapse:collapse;margin:10px 0}td{border:1px solid #3a4a40;padding:5px 10px;vertical-align:top}
.ok{color:#8fd68f}.no{color:#e59a8f}.pend{color:#e6c46f}code{background:#223028;padding:1px 5px;border-radius:3px}</style></head><body>''']
    h.append('<h1>Conferir as mudanças</h1><p>Capturas feitas com o Godot 4.7.2 numa janela real, a partir do código local (ainda <b>não publicado</b>). '
             'Os GIFs mostram o jogo a desenhar o herói em tempo real, com as mesmas funções do cliente.</p>')
    h.append('<h2>1. Resultado dos testes</h2>' + tabela([[f'<span class="{c}">{s}</span>', t, d] for c, s, t, d in resultados]))
    h.append('<h2>2. Heroínas com o equipamento do Sino Partido</h2><p>Masculino à esquerda, feminino à direita, de frente e de perfil, nas três classes. As heroínas são o seu Spritesheet Aventureira com os trajes dos heróis adaptados ao corpo dela.</p>')
    h.append('<div class="par"><figure>' + img(pasta / 'marcha.gif', 'marcha', 'image/gif') + '<figcaption>Marcha: os heróis usam 4 quadros; a Aventureira usa 8 nas armaduras de código e 4 nos trajes pintados.</figcaption></figure>'
             '<figure>' + img(pasta / 'golpe.gif', 'golpe', 'image/gif') + '<figcaption>Golpe (as armas giram na mão; o Mago e o Arqueiro levantam a arma).</figcaption></figure></div>')
    h.append('<h2>3. Todas as armaduras nas heroínas</h2><p>Ícone do inventário ao lado do corpo (frente, costas e perfil), 24 armaduras.</p>' + img(pasta / 'armaduras_f.png', 'armaduras'))
    h.append('<h3>Equipamento por classe, 4 quadros de marcha em cada direção</h3>' + img(pasta / 'encaixes_f.png', 'encaixes'))
    h.append('<h2>4. No mundo, de dia</h2><p>Cada heroína em Valedouro com o conjunto do Sino Partido (recorte ampliado 4×).</p><div class="par">' +
             ''.join(f'<figure>{img(p, r)}<figcaption>{r}</figcaption></figure>' for r, p in mundo.items()) + '</div>')
    h.append('<h2>5. Luz do herói à noite</h2><p>Antes: lanterna na mão e halo de 90 px deslocado. Depois: sem lanterna, halo de 112 px de raio centrado no corpo.</p><div class="par">'
             f'<figure>{img(noite["antes"], "antes")}<figcaption>Antes</figcaption></figure><figure>{img(noite["depois"], "depois")}<figcaption>Depois</figcaption></figure></div>')
    h.append('<h2>6. Criação de personagem</h2><p>O género escolhe-se primeiro, depois a classe (no jogo real a janela de entrada fica por trás da lista).</p><div class="par">'
             f'<figure>{img(pasta / "criacao_1_genero.png", "genero")}<figcaption>Passo 1: género</figcaption></figure><figure>{img(pasta / "criacao_2_classe.png", "classe")}<figcaption>Passo 2: classe</figcaption></figure></div>')
    antes = sorted((pasta / 'antes').glob('*.png'))
    if antes:
        h.append('<h2>7. Como a heroína evoluiu nesta sessão</h2><div class="par">' +
                 ''.join(f'<figure>{img(p, p.stem)}<figcaption>{p.stem.replace("_", " ")}</figcaption></figure>' for p in antes) + '</div>')
    h.append('</body></html>')
    Path(saida).write_text('\n'.join(h), encoding='utf-8')
    print('Página gravada:', saida)

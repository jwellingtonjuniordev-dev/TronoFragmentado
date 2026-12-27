"""Gera a arte procedural do jogo — só CENÁRIO (mapas e tiles).

Diretriz (docs/ARTE_PROCEDURAL.md): personagens, NPCs e itens usam a arte 2D original; a arte procedural
fica reservada ao cenário. Os geradores de personagens e itens (herói, lobo, saqueador, sentinela, Tessa,
Guardiões, Velkran, espadas) estão arquivados em _arquivo/arte_procedural_personagens/ — incluindo a versão
completa deste ficheiro e a sha_referencia.json correspondente.

Uso (na raiz do projeto; requer Pillow e numpy):
    python -m tools.procedural.gerar [--so cenario,...] [--previa <pasta>] [--verificar] [--atualizar-referencia]

Escreve em client/assets/procedural/<caminho relativo do original que substitui>.png.
--so limita a geração a alguns grupos.
--previa grava ampliações sobre fundo de relva.
--verificar só verifica (não grava nada): gera tudo duas vezes, confirma que cada PNG é idêntico byte a byte
    (SHA-256) e compara o SHA dos píxeis RGBA crus com tools/procedural/sha_referencia.json.
--atualizar-referencia regrava sha_referencia.json com os píxeis atuais (só depois de rever a arte).
O grupo 'cenario' (tools/procedural/cenario.py) gera visual110/decor_reference_strip.png,
visual063/forest_ground.png e as 4 árvores visual110/tree_*.png (tools/procedural/arvores.py). O chão lê três PNG originais de client/assets: visual063/forest_ground.png
(máscara do trilho), visual110/terrain_1.png e visual110/terrain_2.png (costura com a cidade).
O grupo 'interiores' (tools/procedural/interiores.py) gera interiores/room_*.png (4 salas) e um PNG por móvel, com as
medidas de server/interiors.py; não substitui originais.
Um grupo sem geradores termina com sucesso sem gravar nada.
"""
import argparse
import hashlib
import io
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

RAIZ = Path(__file__).resolve().parents[2]
DESTINO = RAIZ / 'client' / 'assets' / 'procedural'
REFERENCIA = Path(__file__).resolve().parent / 'sha_referencia.json'


def sha_pixeis(arr):
    """SHA-256 dos píxeis RGBA crus (forma + bytes), independente da compressão do PNG."""
    arr = np.ascontiguousarray(arr, dtype=np.uint8)
    h = hashlib.sha256(('%dx%dx%d;' % arr.shape).encode('ascii'))
    h.update(arr.tobytes())
    return h.hexdigest()


def ler_referencia():
    return json.loads(REFERENCIA.read_text(encoding='utf-8')) if REFERENCIA.exists() else {}


def comparar_referencia(arrays):
    """Lista de (ficheiro, estado) com estado OK / DIFERENTE / SEM REFERÊNCIA."""
    ref = ler_referencia()
    out = []
    for k in sorted(arrays):
        atual = sha_pixeis(arrays[k])
        if k not in ref:
            out.append((k, 'SEM REFERÊNCIA'))
        else:
            out.append((k, 'OK' if ref[k] == atual else 'DIFERENTE'))
    return out


def png_bytes(arr):
    buf = io.BytesIO()
    Image.fromarray(arr, 'RGBA').save(buf, format='PNG', optimize=False, compress_level=9)
    return buf.getvalue()


def previa_simples(arr, destino, k=1):
    im = Image.fromarray(arr, 'RGBA')
    bg = Image.new('RGBA', im.size, (70, 95, 70, 255))
    bg.alpha_composite(im)
    bg.resize((im.width * k, im.height * k), Image.NEAREST).save(destino)


# ------------------------------------------------------------------ grupos
def _cenario():
    """Cenário (mapas/tiles), estilo 2D de bandas duras: tools/procedural/cenario.py."""
    from . import cenario
    return cenario.gerar_cenario(), {}


def _interiores():
    """Interiores das casas (salas e móveis): tools/procedural/interiores.py."""
    from . import interiores
    return interiores.gerar_interiores(), {}


GRUPOS = {
    'cenario': _cenario,
    'interiores': _interiores,
}


def gerar(nomes):
    saidas, extra = {}, {}
    for n in nomes:
        s, e = GRUPOS[n]()
        saidas.update(s)
        extra.update(e)
    return {k: png_bytes(v) for k, v in saidas.items()}, saidas, extra


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--so', help='grupos separados por vírgula: ' + ','.join(GRUPOS))
    ap.add_argument('--previa')
    ap.add_argument('--verificar', action='store_true')
    ap.add_argument('--atualizar-referencia', action='store_true')
    a = ap.parse_args(argv)
    nomes = a.so.split(',') if a.so else list(GRUPOS)
    desconhecidos = [n for n in nomes if n not in GRUPOS]
    if desconhecidos:
        ap.error('grupo(s) desconhecido(s): %s (existentes: %s)' % (','.join(desconhecidos), ','.join(GRUPOS)))
    dados, arrays, extra = gerar(nomes)
    if not dados:
        print('nenhum PNG gerado (grupos sem geradores: %s)' % ','.join(nomes))
    if a.verificar:
        dados2, _, _ = gerar(nomes)
        falhou = False
        for k in sorted(dados):
            h1 = hashlib.sha256(dados[k]).hexdigest()
            h2 = hashlib.sha256(dados2.get(k, b'')).hexdigest()
            print('determinismo', k, 'OK' if h1 == h2 else 'FALHOU', h1)
            falhou |= h1 != h2
        for k, estado in comparar_referencia(arrays):
            print('referência', k, estado)
            falhou |= estado != 'OK'
        # só verifica: não grava assets nem a referência
        print('verificação', 'FALHOU' if falhou else 'OK')
        return 1 if falhou else 0
    for k, b in sorted(dados.items()):
        destino = DESTINO / k
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_bytes(b)
        print('gravado', destino.relative_to(RAIZ), hashlib.sha256(b).hexdigest()[:16])
    if a.atualizar_referencia:
        ref = ler_referencia()
        ref.update({k: sha_pixeis(v) for k, v in arrays.items()})
        REFERENCIA.write_text(json.dumps(dict(sorted(ref.items())), indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
        print('referência atualizada', REFERENCIA.relative_to(RAIZ))
    if a.previa:
        p = Path(a.previa)
        p.mkdir(parents=True, exist_ok=True)
        for k, arr in arrays.items():
            previa_simples(arr, str(p / ('previa_' + k.replace('/', '_'))))
    return 0


if __name__ == '__main__':
    sys.exit(main())

"""Trajes pintados do Arqueiro e do Mago (tools/encaixes/trajes_arqueiro_mago.py), sem Godot nem Pillow.

Cruza os itens do servidor com as tabelas de hero_trajes.gd nos dois géneros: nenhuma combinação válida de
Arqueiro ou Mago pode voltar ao desenho antigo.
"""
import os, re, struct, sys, tempfile, unittest
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / 'server'))
os.environ.setdefault('TRONO_DATA_DIR', tempfile.mkdtemp())
import main as game

TABELA = (root / 'client/scripts/hero_trajes.gd').read_text(encoding='utf-8')
MAIN = (root / 'client/scripts/main.gd').read_text(encoding='utf-8')
CLASSES = ('Arqueiro', 'Mago')
M, F = TABELA.index('const MASCULINO'), TABELA.index('const FEMININO')
O = TABELA.index('const ORBES')
GENERO = {'m': (TABELA[M:F], 4), 'f': (TABELA[F:O], 8)}


def seccao(texto, chave, fecho='}'):
    i = texto.index(f'\t"{chave}": ')
    return texto[i:texto.index(f'\n\t{fecho},', i)]


def itens(classe, slot):
    """O que a classe pode equipar nesse espaço: os seus itens e os universais."""
    return {i for i, v in game.ITEMS.items() if v.get('slot') == slot and game.CLASS_EXCLUSIVE_ITEMS.get(i, classe) == classe}


class Trajes(unittest.TestCase):
    def test_o_servidor_tem_os_itens_esperados(self):
        # protege os testes seguintes de passarem por conjuntos vazios
        for classe in CLASSES:
            self.assertEqual(len(itens(classe, 'armor')), 10, classe)
            self.assertEqual(len(itens(classe, 'weapon')), 7, classe)
            self.assertEqual(len(itens(classe, 'offhand')), 3, classe)

    def test_todas_as_armaduras_e_sem_armadura(self):
        for g, (t, _) in GENERO.items():
            corpos = set(re.findall(r'^\t\t"([^"]+)": "res:', seccao(t, 'corpos'), re.M))
            self.assertEqual(corpos, {f'{c}|{a}' for c in CLASSES for a in itens(c, 'armor') | {''}}, g)

    def test_todas_as_armas_na_classe_certa(self):
        for g, (t, _) in GENERO.items():
            armas = re.findall(r'^\t\t"([^"]+)": \["(\w+)", "res://[^"]+", "res://[^"]+"\]', seccao(t, 'armas'), re.M)
            for c in CLASSES:
                self.assertEqual({i for i, dona in armas if dona == c}, itens(c, 'weapon'), (g, c))

    def test_todas_as_aljavas_e_orbes(self):
        for g, (t, _) in GENERO.items():
            self.assertEqual(set(re.findall(r'^\t\t"([^"]+)": "res:', seccao(t, 'aljavas'), re.M)), itens('Arqueiro', 'offhand'), g)
        self.assertEqual(set(re.findall(r'^\t"([^"]+)": "res:', TABELA[O:], re.M)), itens('Mago', 'offhand'))

    def test_folhas_existem_na_grelha_de_cada_genero(self):
        for g, (t, colunas) in GENERO.items():
            caminhos = set(re.findall(r'"res://([^"]+\.png)"', t))
            self.assertEqual(len(caminhos), 55, g)
            for c in caminhos:
                self.assertIn(f'/trajes/{g}/', c)
                self.folha(c, (96 * colunas, 448))
            # nenhuma folha esquecida na pasta
            self.assertEqual({Path(c).name for c in caminhos}, {p.name for p in (root / f'client/assets/visual110/trajes/{g}').glob('*.png')})
        for c in re.findall(r'"res://([^"]+\.png)"', TABELA[O:]):
            self.folha(c, (24, 24))

    def folha(self, c, tamanho):
        with open(root / 'client' / c, 'rb') as f:
            cab = f.read(24)
        self.assertEqual(struct.unpack('>II', cab[16:24]), tamanho, c)
        self.assertTrue((root / 'client' / (c + '.import')).exists(), c)

    def test_pontos_por_direcao_e_quadro(self):
        for g, (t, colunas) in GENERO.items():
            for chave in ('mao_livre', 'mao_livre_sem'):
                self.assertEqual(seccao(t, chave, ']').count('Vector2('), 4 * colunas, (g, chave))
            self.assertEqual(seccao(t, 'centro').count('Vector2('), 4 * 5, g)
            self.assertEqual(len(re.findall(r'true|false', re.search(r'"cajado_atras": \[(.*?)\]', t).group(1))), 4, g)

    def test_cores_dos_trajes_vem_de_worn_outfits(self):
        fonte = (root / 'client/scripts/worn_outfits.gd').read_text(encoding='utf-8')
        for c in CLASSES:
            for a in itens(c, 'armor'):
                self.assertIn(f'\t"{a}": [', fonte)

    def test_o_cliente_decide_o_traje_antes_dos_caminhos_antigos(self):
        corpo = MAIN[MAIN.index('func _draw_equipped_hero('):MAIN.index('func _painted_outfit(')]
        self.assertLess(corpo.index('if not painted.is_empty():'), corpo.index('WARRIOR_SUITS'))
        self.assertNotIn('ARCHER_SUIT', MAIN)


if __name__ == '__main__':
    unittest.main()

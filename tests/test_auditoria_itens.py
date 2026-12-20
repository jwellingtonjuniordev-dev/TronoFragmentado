"""Auditoria cruzada servidor x cliente dos itens equipáveis."""
import os, re, sys, tempfile, unittest
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / 'server'))
os.environ.setdefault('TRONO_DATA_DIR', tempfile.mkdtemp())
import main as game

GD = (root / 'client/scripts/main.gd').read_text(encoding='utf-8')


def client_icons():
    block = GD[GD.index('var official_item_icons := {'):]
    block = block[:block.index('\n}')]
    return set(re.findall(r'^\s*"([^"]+)":\s*preload', block, re.M))


def client_shop():
    block = GD[GD.index('const SHOP_STOCK := ['):]
    block = block[:block.index(']]') + 2]
    return re.findall(r'\["([^"]+)",\s*(\d+),\s*(\d+),\s*(\d+)\]', block)


def client_class(item):
    # espelho de _item_class() em main.gd
    if item in ("Armadura de couro", "Colete do Salgueiro", "Couraça do Eco"):
        return ''
    if any(k in item for k in ('Arco', 'Colete', 'Aljava')):
        return 'Arqueiro'
    if any(k in item for k in ('Cajado', 'Manto', 'Veste', 'Orbe')):
        return 'Mago'
    return 'Guerreiro'


class ItemAudit(unittest.TestCase):
    def test_every_equippable_has_icon(self):
        icons = client_icons()
        for name in game.ITEMS:
            with self.subTest(item=name):
                self.assertIn(name, icons)

    def test_client_class_rule_matches_server(self):
        for name in game.ITEMS:
            with self.subTest(item=name):
                self.assertEqual(client_class(name),
                                 game.CLASS_EXCLUSIVE_ITEMS.get(name, ''))

    def test_client_shop_matches_server(self):
        stock = client_shop()
        self.assertGreaterEqual(len(stock), 16)
        for name, price, atk, dfn in stock:
            info = game.ITEMS[name]
            with self.subTest(item=name):
                self.assertEqual(int(price), info['price'])
                self.assertEqual(int(atk), info.get('attack', 0))
                self.assertEqual(int(dfn), info.get('defense', 0))

    def test_every_class_has_something_to_buy_in_each_slot(self):
        stock = [n for n, *_ in client_shop()]
        for cls in game.COMBAT_CLASSES:
            slots = {game.ITEMS[n]['slot'] for n in stock if client_class(n) in ('', cls)}
            with self.subTest(classe=cls):
                self.assertIn('weapon', slots)
                self.assertIn('armor', slots)


if __name__ == '__main__':
    unittest.main()

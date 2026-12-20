"""Heroínas, trajes e limite de tentativas de login (sem Godot e sem rede)."""
import os, re, struct, sys, tempfile, unittest
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / 'server'))
os.environ.setdefault('TRONO_DATA_DIR', tempfile.mkdtemp())
import main as game

SCRIPTS = root / 'client/scripts'
ASSETS = root / 'client/assets/visual110'


def png_size(path):
    with open(path, 'rb') as f:
        head = f.read(24)
    assert head[:8] == b'\x89PNG\r\n\x1a\n', path
    return struct.unpack('>II', head[16:24])


def traje_table():
    text = (SCRIPTS / 'heroina_trajes.gd').read_text(encoding='utf-8')
    return {m.group(1): (m.group(2), m.group(3))
            for m in re.finditer(r'^\t"([^"]+)": \["res://([^"]+)", "([^"]+)"\],', text, re.M)}


class HeroinaTrajes(unittest.TestCase):
    def test_every_server_armor_has_a_female_outfit(self):
        armors = {k for k, v in game.ITEMS.items() if v.get('slot') == 'armor'}
        self.assertEqual(armors - set(traje_table()), set())

    def test_outfit_sheets_exist_with_the_heroine_grid(self):
        for item, (path, kind) in traje_table().items():
            self.assertTrue((root / 'client' / path).exists(), item)
            self.assertEqual(png_size(root / 'client' / path), (768, 448), item)
            self.assertTrue(kind == 'suit' or kind.startswith('overlay:'), item)
        self.assertEqual(png_size(ASSETS / 'hero_heroina.png'), (768, 448))
        self.assertEqual(png_size(ASSETS / 'heroina/traje_arqueiro_sino_arco.png'), (768, 448))

    def test_warrior_plate_suits_match_the_male_suits(self):
        main_gd = (SCRIPTS / 'main.gd').read_text(encoding='utf-8')
        male = set(re.findall(r'^\t"([^"]+)": (?:preload|WARRIOR_SUIT)', main_gd[main_gd.index('const WARRIOR_SUITS := {'):], re.M))
        female_suits = {k for k, (_, kind) in traje_table().items() if kind == 'suit'}
        self.assertTrue(female_suits and female_suits <= male | {'Armadura do Sino Partido'})

    def test_rig_has_one_anchor_per_direction(self):
        rig = (SCRIPTS / 'hero_rig_f.gd').read_text(encoding='utf-8')
        for name in ('MAO_DIR', 'MAO_ESQ', 'ALJAVA'):
            self.assertEqual(len(re.findall(r'Vector2\(', re.search(name + r' := \[(.*?)\]\n', rig, re.S).group(1))), 4, name)
        self.assertEqual(len(re.search(r'MARCHA := \[(.*?)\]', rig).group(1).split(',')), 8)


class LoginThrottle(unittest.TestCase):
    def setUp(self):
        game.login_failures.clear()

    def test_blocks_after_limit_and_expires(self):
        keys = game.login_keys('Maria', '10.0.0.1')
        for i in range(game.LOGIN_FAIL_LIMIT):
            self.assertEqual(game.login_blocked(keys, now=100.0 + i), 0)
            game.login_failed(keys, now=100.0 + i)
        self.assertGreater(game.login_blocked(keys, now=110.0), 0)
        self.assertEqual(game.login_blocked(keys, now=100.0 + game.LOGIN_FAIL_WINDOW + 10), 0)

    def test_account_name_is_case_insensitive_and_success_forgives_only_the_account(self):
        a, b = game.login_keys('Maria', '10.0.0.1'), game.login_keys('mARIA', '10.0.0.2')
        for _ in range(game.LOGIN_FAIL_LIMIT):
            game.login_failed(a, now=1.0)
        self.assertGreater(game.login_blocked(b, now=2.0), 0)      # mesma conta, outro endereço
        game.login_succeeded(a)
        self.assertGreater(game.login_blocked(a, now=2.0), 0)      # o endereço de a continua marcado
        self.assertEqual(game.login_blocked(b, now=2.0), 0)

    def test_other_account_from_a_clean_address_is_free(self):
        for _ in range(game.LOGIN_FAIL_LIMIT):
            game.login_failed(game.login_keys('ana', '1.1.1.1'), now=1.0)
        self.assertEqual(game.login_blocked(game.login_keys('rui', '2.2.2.2'), now=2.0), 0)


if __name__ == '__main__':
    unittest.main()

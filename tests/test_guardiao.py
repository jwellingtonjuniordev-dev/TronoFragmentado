"""Ajustes de equilíbrio decididos em 20/12/2026: ouro inicial e investida do Guardião da Ruína."""
import os, sys, tempfile, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'server'))
os.environ.setdefault('TRONO_DATA_DIR', tempfile.mkdtemp())
import main as game

ARCHER_BASIC_RANGE = 150   # alcance do ataque básico do Arqueiro (servidor, ação 'attack')


class Equilibrio(unittest.TestCase):
    def test_ouro_inicial_compra_a_arma_de_classe_mais_cara(self):
        self.assertEqual(game.STARTING_GOLD, 200)
        self.assertGreaterEqual(game.STARTING_GOLD, 180)  # arma inicial do Arqueiro e do Mago

    def test_investida_alcanca_quem_ataca_de_longe(self):
        # O Arqueiro atira de 150 px; a investida tem de agir antes disso e depois do alcance do pulso
        self.assertLess(game.GUARDIAN_DASH_MIN, ARCHER_BASIC_RANGE)
        self.assertGreater(game.GUARDIAN_DASH_MAX, ARCHER_BASIC_RANGE)
        self.assertGreater(game.GUARDIAN_DASH_MIN, game.GUARDIAN_DASH_STOP)
        self.assertGreater(game.GUARDIAN_DASH_WARNING, 0.5)   # aviso suficiente para reagir


class Balanceamento(unittest.TestCase):
    def test_a_defesa_reduz_mas_nunca_anula(self):
        self.assertEqual(game.mitigate(22, 15), 7)     # início do jogo: igual à subtração antiga
        self.assertEqual(game.mitigate(7, 15), 2)      # antes o Guerreiro era imune ao lobo
        self.assertEqual(game.mitigate(80, 500), 20)
        for stats in game.MONSTER_STATS.values():
            self.assertGreaterEqual(game.mitigate(stats['damage'], 10_000), 2)

    def test_pulso_do_sino_cresce_com_as_fases(self):
        pulse = game.MONSTER_STATS['guardiao_tempestade']['pulse']
        self.assertEqual(sorted(pulse), list(pulse))
        self.assertGreater(pulse[2], pulse[0])

    def test_o_guardiao_do_sino_nasce_longe_da_cripta(self):
        x, y = next((x, y) for x, y, kind in game.SPAWNS if kind == 'guardiao_tempestade')
        beginner_chest = game.CHEST_POSITIONS[0]
        boss = game.new_monster(0, 'guardiao_tempestade', x, y)
        for i in range(200):                       # primeiro nascimento e renascimentos a partir de casa
            spot = (boss['x'], boss['y']) if i == 0 else game.safe_spawn(boss['home_x'], boss['home_y'], 'guardiao_tempestade')
            self.assertLessEqual(game.math.dist(spot, (x, y)), 45)
            self.assertGreater(game.math.dist(spot, beginner_chest), 145)
            self.assertGreater(game.math.dist(spot, (1500, 1040)), 175 + 135)

    def test_monstros_nascem_com_a_vida_da_tabela(self):
        for i, (x, y, kind) in enumerate(game.SPAWNS):
            self.assertIn(kind, game.MONSTER_STATS)
            self.assertEqual(game.new_monster(i, kind, x, y)['max_hp'], game.MONSTER_STATS[kind]['hp'])


if __name__ == '__main__':
    unittest.main()

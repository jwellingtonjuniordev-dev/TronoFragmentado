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


if __name__ == '__main__':
    unittest.main()

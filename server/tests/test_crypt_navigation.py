"""Regressões das regras de navegação da cripta.

Executar a partir de server/: python -m unittest discover -s tests -p 'test_crypt_navigation.py'
"""
import unittest

from main import CRYPT_BLOCKS, CRYPT_WIDTH, CRYPT_HEIGHT, CRYPT_HERO_START, CRYPT_ENEMY_START, crypt_next_step, crypt_valid


class CryptNavigationTests(unittest.TestCase):
    def test_grid_boundaries(self):
        for cell in [(-1, 3), (CRYPT_WIDTH, 3), (1, -1), (1, CRYPT_HEIGHT)]:
            with self.subTest(cell=cell):
                self.assertFalse(crypt_valid(cell))
        self.assertTrue(crypt_valid((0, 0)))
        self.assertTrue(crypt_valid((CRYPT_WIDTH - 1, CRYPT_HEIGHT - 1)))

    def test_pillars_are_blocked(self):
        for cell in CRYPT_BLOCKS:
            with self.subTest(cell=cell):
                self.assertFalse(crypt_valid(cell))

    def test_path_never_enters_obstacles(self):
        start, goal = CRYPT_HERO_START, CRYPT_ENEMY_START
        current = start
        visited = {current}
        for _ in range(50):
            if current == goal:
                break
            nxt = tuple(crypt_next_step(current, goal))
            self.assertTrue(crypt_valid(nxt))
            self.assertEqual(abs(nxt[0] - current[0]) + abs(nxt[1] - current[1]), 1)
            self.assertNotIn(nxt, visited)
            visited.add(nxt)
            current = nxt
        self.assertEqual(current, goal)


if __name__ == "__main__":
    unittest.main()

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _pairs(text):
    return {(int(a), int(b)) for a, b in re.findall(r'\(\s*(\d+)\s*,\s*(\d+)\s*\)', text)}


class CryptBlocks(unittest.TestCase):
    def test_client_matches_server(self):
        server = (ROOT / 'server' / 'main.py').read_text(encoding='utf-8')
        client = (ROOT / 'client' / 'scripts' / 'main.gd').read_text(encoding='utf-8')
        s = re.search(r'^CRYPT_BLOCKS\s*=\s*\{(.*?)\}', server, re.M)
        c = re.search(r'^const CRYPT_BLOCKS\s*(?::[^=]*)?=\s*\[(.*?)\]', client, re.M | re.S)
        self.assertTrue(s and c)
        s_set = _pairs(s.group(1))
        self.assertEqual(len(s_set), 4)
        self.assertEqual(_pairs(c.group(1).replace('Vector2i', '')), s_set)

    def test_no_literal_blocks_left_in_client(self):
        client = (ROOT / 'client' / 'scripts' / 'main.gd').read_text(encoding='utf-8')
        self.assertEqual(len(re.findall(r'Vector2i\(\s*4\s*,\s*1\s*\)', client)), 1)


if __name__ == '__main__':
    unittest.main()

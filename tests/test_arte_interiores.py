"""Arte dos interiores (tools/procedural/interiores.py) contra as medidas de server/interiors.py."""
import importlib.util
import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

try:
    import numpy as np
    from PIL import Image
    from tools.procedural import gerar, interiores
except ImportError as erro:  # pragma: no cover - depende do ambiente
    gerar = None
    MOTIVO = 'requer numpy e Pillow: %s' % erro
else:
    MOTIVO = ''

_spec = importlib.util.spec_from_file_location('interiors_teste', RAIZ / 'server' / 'interiors.py')
M = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(M)


@unittest.skipIf(gerar is None, MOTIVO)
class Interiores(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.saidas = interiores.gerar_interiores()
        cls.salas = {k: cls.saidas['interiores/room_%s.png' % k] for k in M.LAYOUTS}
        cls.moveis = {k: cls.saidas['interiores/%s.png' % k] for k in M.SPRITES}

    def test_um_png_por_sala_e_por_movel(self):
        esperado = ['interiores/room_%s.png' % k for k in M.LAYOUTS] + ['interiores/%s.png' % k for k in M.SPRITES]
        self.assertEqual(sorted(self.saidas), sorted(esperado))
        self.assertEqual(sorted(gerar.GRUPOS['interiores']()[0]), sorted(esperado))

    def test_tamanhos(self):
        for n, a in self.salas.items():
            self.assertEqual((a.shape, a.dtype), ((M.ROOM_H, M.ROOM_W, 4), np.uint8), n)
        for n, a in self.moveis.items():
            self.assertEqual((a.shape, a.dtype), ((M.SPRITES[n][1], M.SPRITES[n][0], 4), np.uint8), n)

    def test_alfa_duro_e_cores(self):
        for grupo, limite in ((self.moveis, 64), (self.salas, 200)):
            for n, a in grupo.items():
                self.assertTrue(np.isin(a[..., 3], (0, 255)).all(), n)
                self.assertFalse(a[a[..., 3] == 0].any(), 'cor escondida em píxel transparente: ' + n)
                self.assertLessEqual(len(np.unique(a[a[..., 3] > 0][:, :3], axis=0)), limite, n)

    def test_base_do_movel_igual_a_colisao(self):
        for n, a in self.moveis.items():
            w, alt, meia, prof = M.SPRITES[n]
            op = a[..., 3] > 0
            xs = np.nonzero(op[-1])[0]
            self.assertTrue(len(xs), 'nada na última linha: ' + n)
            self.assertLessEqual(abs((xs[0] + xs[-1]) / 2 - (w - 1) / 2), 1.0, 'base descentrada: ' + n)
            pe = np.nonzero(op[-8:].any(axis=0))[0]
            self.assertLessEqual(abs(int(pe[-1] - pe[0]) + 1 - 2 * meia), 3, 'largura junto ao chão: ' + n)
            # a profundidade sólida está coberta: não se fica parado diante de um vazio
            self.assertGreaterEqual(op[alt - prof:, w // 2 - meia + 3:w // 2 + meia - 3].mean(), 0.85, n)

    def test_contorno_escuro_a_toda_a_volta(self):
        for n, a in list(self.moveis.items()) + list(self.salas.items()):
            op = np.pad(a[..., 3] > 0, 1)
            dentro = op[:-2, 1:-1] & op[2:, 1:-1] & op[1:-1, :-2] & op[1:-1, 2:]
            borda = op[1:-1, 1:-1] & ~dentro
            self.assertTrue((a[borda][:, :3] == interiores.CONTORNO).all(), 'contorno cortado: ' + n)

    def test_soalho_cobre_a_zona_dos_pes(self):
        x0, y0, x1, y1 = M.FLOOR
        for n, a in self.salas.items():
            self.assertTrue((a[y0:y1 + 1, x0:x1 + 1, 3] == 255).all(), n)
            sala = interiores.Sala(n)
            self.assertTrue(sala.chao[y0:y1 + 1, x0:x1 + 1].all(), n)
            self.assertFalse(sala.parede[y0:].any(), 'a parede de trás invade a zona dos pés: ' + n)

    def test_fora_da_sala_transparente(self):
        for n, a in self.salas.items():
            for lado in (a[0], a[-1], a[:, 0], a[:, -1]):
                self.assertFalse(lado[:, 3].any(), n)

    def test_saida_aberta_na_parede_da_frente(self):
        for n in self.salas:
            s = interiores.Sala(n)
            ex, ey = M.EXIT
            self.assertTrue(s.chao[ey:s.FR + 4, ex - M.EXIT_HALF_W:ex + M.EXIT_HALF_W + 1].all(), n)

    def test_deterministico_e_igual_a_referencia(self):
        outra, ref = interiores.gerar_interiores(), gerar.ler_referencia()
        for k, a in self.saidas.items():
            sha = gerar.sha_pixeis(a)
            self.assertEqual(sha, gerar.sha_pixeis(outra[k]), k)
            self.assertEqual(sha, ref.get(k), k)
        self.assertEqual({k for k in ref if k.startswith('interiores/')}, set(self.saidas))

    def test_png_gravados_e_import(self):
        for k, a in self.saidas.items():
            with Image.open(gerar.DESTINO / k) as im:
                self.assertEqual(im.mode, 'RGBA', k)
                self.assertTrue(np.array_equal(np.array(im), a), k)
            imp = gerar.DESTINO / (k + '.import')
            self.assertTrue(imp.exists(), 'falta o .import de %s (godot --headless --path client --import)' % k)
            texto = imp.read_text(encoding='utf-8')
            self.assertIn('compress/mode=0', texto)
            self.assertIn('mipmaps/generate=false', texto)


if __name__ == '__main__':
    unittest.main()

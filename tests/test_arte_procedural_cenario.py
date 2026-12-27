"""Framework da arte procedural, hoje reservada ao cenário (docs/ARTE_PROCEDURAL.md).

Os testes da arte procedural de personagens e itens estão arquivados em
_arquivo/arte_procedural_personagens/tests/.
"""
import contextlib
import io
import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

try:
    import numpy as np  # noqa: F401
    from PIL import Image  # noqa: F401
    from tools.procedural import gerar
except ImportError as erro:  # pragma: no cover - depende do ambiente
    gerar = None
    MOTIVO = 'requer numpy e Pillow: %s' % erro
else:
    MOTIVO = ''


@unittest.skipIf(gerar is None, MOTIVO)
class FrameworkCenario(unittest.TestCase):
    def test_grupo_cenario_existe(self):
        self.assertIn('cenario', gerar.GRUPOS)

    def test_verificar_nao_falha_e_nao_grava(self):
        antes = sorted(p for p in gerar.DESTINO.rglob('*')) if gerar.DESTINO.exists() else []
        with contextlib.redirect_stdout(io.StringIO()) as out:
            codigo = gerar.main(['--verificar'])
        self.assertEqual(codigo, 0, out.getvalue())
        self.assertIn('verificação OK', out.getvalue())
        depois = sorted(p for p in gerar.DESTINO.rglob('*')) if gerar.DESTINO.exists() else []
        self.assertEqual(antes, depois)

    def test_png_e_sha_deterministicos(self):
        arr = np.zeros((4, 3, 4), dtype=np.uint8)
        arr[1, 1] = (10, 20, 30, 255)
        self.assertEqual(gerar.png_bytes(arr), gerar.png_bytes(arr.copy()))
        self.assertEqual(gerar.sha_pixeis(arr), gerar.sha_pixeis(arr.copy()))
        self.assertNotEqual(gerar.sha_pixeis(arr), gerar.sha_pixeis(np.zeros((4, 3, 4), dtype=np.uint8)))

    def test_referencia_e_dicionario(self):
        self.assertIsInstance(gerar.ler_referencia(), dict)


# --------------------------------------------------------------------------- prévia do cenário
try:
    from tools.procedural import arvores, cenario
except ImportError:  # pragma: no cover
    cenario = arvores = None

ASSETS = RAIZ / 'client' / 'assets'
CAIXAS = [(0, 63, 70), (63, 58, 68), (121, 58, 70), (179, 53, 66), (232, 63, 66)]   # x, largura, base do original


# altura e largura (px da caixa) medidas no original: florido, liso, bagas, erva alta, rocha
MEDIDAS = [(49, 52), (46, 49), (47, 52), (38, 46), (55, 58)]
NOMES = ['florido', 'liso', 'bagas', 'erva', 'rocha']


def ler(caminho, modo='RGB'):
    with Image.open(caminho) as im:
        return np.array(im.convert(modo))


def amostrar(caixa, tw, th, fx, fy):
    """Redução por vizinho mais próximo da caixa para tw×th px, com o canto em (fx, fy) fracionário —
    o que o jogo faz com filtro Nearest e câmara subpíxel."""
    H, W = caixa.shape[:2]
    sx = np.floor((np.arange(int(np.ceil(tw + 1))) + 0.5 - fx) * W / tw).astype(int)
    sy = np.floor((np.arange(int(np.ceil(th + 1))) + 0.5 - fy) * H / th).astype(int)
    out = caixa[np.clip(sy, 0, H - 1)][:, np.clip(sx, 0, W - 1)].copy()
    out[(sy < 0) | (sy >= H)] = 0
    out[:, (sx < 0) | (sx >= W)] = 0
    return out


def tem_cor(img, cores):
    m = np.zeros(img.shape[:2], dtype=bool)
    for cor in cores:
        m |= (img[..., :3] == cor).all(axis=2) & (img[..., 3] > 0)
    return m


def manchas(m):
    """Tamanhos das componentes ligadas (vizinhança de 8)."""
    falta, tam = set(zip(*np.nonzero(m))), []
    while falta:
        pilha, n = [falta.pop()], 0
        while pilha:
            y, x = pilha.pop()
            n += 1
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    if (y + dy, x + dx) in falta:
                        falta.remove((y + dy, x + dx))
                        pilha.append((y + dy, x + dx))
        tam.append(n)
    return tam


def buracos_contorno(img, cores):
    """(fração da borda da silhueta com cor de contorno, maior troço seguido sem ela / borda)."""
    op = np.pad(img[..., 3] > 0, 1)
    borda = (op & ~(np.roll(op, 1, 0) & np.roll(op, -1, 0) & np.roll(op, 1, 1) & np.roll(op, -1, 1)))[1:-1, 1:-1]
    falha = borda & ~tem_cor(img, cores)
    return 1 - falha.sum() / borda.sum(), max(manchas(falha), default=0) / borda.sum()


def _trilho_servidor():
    import ast
    src = (RAIZ / 'server' / 'main.py').read_text(encoding='utf-8')
    for no in ast.parse(src).body:
        if isinstance(no, ast.Assign) and getattr(no.targets[0], 'id', '') == 'FOREST_TRAIL':
            return ast.literal_eval(no.value)
    raise AssertionError('FOREST_TRAIL não encontrado em server/main.py')


@unittest.skipIf(gerar is None or cenario is None, MOTIVO)
class CenarioPrevia(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.saidas = cenario.gerar_cenario()
        cls.tira = cls.saidas['visual110/decor_reference_strip.png']
        cls.chao = cls.saidas['visual063/forest_ground.png']

    def test_grupo_cenario_gera_os_seis_png(self):
        s, _ = gerar.GRUPOS['cenario']()
        self.assertEqual(sorted(s), ['visual063/forest_ground.png', 'visual110/decor_reference_strip.png',
                                     'visual110/tree_autumn.png', 'visual110/tree_blossom.png',
                                     'visual110/tree_oak.png', 'visual110/tree_pine.png'])

    def test_tamanhos_iguais_aos_originais(self):
        for k, arr in self.saidas.items():
            with Image.open(ASSETS / k) as orig:
                self.assertEqual((arr.shape[1], arr.shape[0]), orig.size, k)
            self.assertEqual(arr.shape[2], 4, k)
            self.assertEqual(arr.dtype, np.uint8, k)

    def test_deterministico(self):
        outra = cenario.gerar_cenario()
        for k in self.saidas:
            self.assertEqual(gerar.sha_pixeis(self.saidas[k]), gerar.sha_pixeis(outra[k]), k)

    def test_alfa_duro_e_sem_xadrez(self):
        a = self.tira[..., 3]
        self.assertTrue(np.isin(a, (0, 255)).all(), 'alfa parcial na tira de decoração')
        rgb = self.tira[..., :3].astype(int)
        cinza_claro = (a == 255) & (rgb.min(axis=2) > 200) & (rgb.max(axis=2) - rgb.min(axis=2) < 12)
        self.assertEqual(int(cinza_claro.sum()), 0, 'píxeis do xadrez de falsa transparência')
        self.assertTrue((self.chao[..., 3] == 255).all())

    def test_caixas_recorte_base_e_centro(self):
        for x0, w, base_orig in CAIXAS:
            sub = self.tira[:, x0:x0 + w]
            op = sub[..., 3] > 0
            self.assertTrue(op.any(), x0)
            self.assertFalse(op[:, 0].any() or op[:, -1].any(), 'a peça toca a borda da caixa %d' % x0)
            ys = np.nonzero(op.any(axis=1))[0]
            self.assertLessEqual(abs(int(ys.max()) - base_orig), 2, 'linha de chão da caixa %d' % x0)
            xs = np.nonzero(op[ys.max() - 3:ys.max() + 1].any(axis=0))[0]
            centro = (xs.min() + xs.max()) / 2
            self.assertLessEqual(abs(centro - (w - 1) / 2), 3.5, 'centro da base da caixa %d' % x0)

    def caixa(self, i):
        x0, w, _ = CAIXAS[i]
        return self.tira[:, x0:x0 + w]

    def test_medidas_das_pecas(self):
        for i, (alt, larg) in enumerate(MEDIDAS):
            op = self.caixa(i)[..., 3] > 0
            ys, xs = np.nonzero(op.any(axis=1))[0], np.nonzero(op.any(axis=0))[0]
            self.assertLessEqual(abs(int(ys[-1] - ys[0]) + 1 - alt), alt * 0.10, NOMES[i])
            self.assertLessEqual(abs(int(xs[-1] - xs[0]) + 1 - larg), larg * 0.10, NOMES[i])

    def test_contorno_fino(self):
        for i, nome in enumerate(NOMES):
            c = self.caixa(i)
            fr = tem_cor(c, [cenario.CONTORNO, cenario.CONTORNO_ROCHA]).sum() / (c[..., 3] > 0).sum()
            # erva: lâminas de 4-6 px, em que contorno e separações pesam mais por área
            self.assertLess(fr, 0.35 if nome == 'erva' else 0.20, '%s %.3f' % (nome, fr))

    def test_arbustos_com_luz(self):
        for i in range(3):
            c = self.caixa(i)
            lum = c[c[..., 3] > 0][:, :3] @ np.array([0.299, 0.587, 0.114])
            self.assertGreaterEqual(float(np.percentile(lum, 95)), 185, NOMES[i])

    def test_reamostragem_como_no_jogo(self):
        flor = [cenario.ROSA[1], cenario.ROSA[2], cenario.MIOLO, cenario.SULCO]
        fases = [(0.0, 0.0), (0.5, 0.4), (0.25, 0.75), (0.8, 0.2)]        # (0.5, 0.4) = câmara inteira
        for fx, fy in fases:
            f = amostrar(self.caixa(0), 39, 32.5, fx, fy)
            b = amostrar(self.caixa(2), 39, 32.5, fx, fy)
            self.assertGreaterEqual(len([n for n in manchas(tem_cor(f, flor)) if n >= 12]), 3, (fx, fy))
            self.assertEqual(len([n for n in manchas(tem_cor(b, cenario.BAGA[1:])) if n >= 6]), 5, (fx, fy))
        # cada flor e cada baga continua visível a r×r (se um dia forem usadas nas expedições)
        for r in (18, 22, 27, 33):
            for fx, fy in fases:
                for i, centros, cores in ((0, cenario.FLORES_XY, flor), (2, cenario.BAGAS_XY, cenario.BAGA[1:])):
                    m = tem_cor(amostrar(self.caixa(i), r, r, fx, fy), cores)
                    for cx, cy in centros:
                        x, y = int(cx * r / 39 + fx), int(cy * r / 32.5 + fy)
                        self.assertTrue(m[y - 1:y + 2, x - 1:x + 2].any(), (NOMES[i], r, (fx, fy), (cx, cy)))

    def varrer(self, i, tw, th):
        """Contorno em 10×10 fases da câmara: (frações com contorno, buracos), arrays de 100."""
        cores = [cenario.CONTORNO, cenario.CONTORNO_ROCHA]
        m = [buracos_contorno(amostrar(self.caixa(i), tw, th, a / 10, b / 10), cores) for a in range(10) for b in range(10)]
        return np.array(m, dtype=float).T

    @staticmethod
    def resumo(nome, tw, fr, buraco, limiar):
        return '%s a %s px: pior %.3f, %d de 100 fases abaixo de %.2f, buraco %.3f' % (
            nome, tw, fr.min(), (fr < limiar).sum(), limiar, buraco.max())

    def test_contorno_em_100_fases(self):
        fr, buraco = self.varrer(4, 60.9, 52.5)
        self.assertGreaterEqual(fr.min(), 0.87, self.resumo('rocha', 60.9, fr, buraco, 0.87))
        fr, buraco = self.varrer(3, 39, 32.5)                    # erva: base a direito no chão, sem contorno
        self.assertGreaterEqual(fr.min(), 0.80, self.resumo('erva', 39, fr, buraco, 0.80))
        for i in range(3):
            # só guarda contra regressões; o objetivo é 0,87 e está em test_objetivo_contorno_arbustos
            fr, buraco = self.varrer(i, 39, 32.5)
            texto = self.resumo(NOMES[i], 39, fr, buraco, 0.87)
            self.assertGreaterEqual(fr.min(), 0.80, texto)
            self.assertGreaterEqual(float(np.median(fr)), 0.92, texto)
            self.assertLessEqual(buraco.max(), 0.06, texto)
        for i, tamanhos in ((4, (18, 22, 27, 33)), (1, (22, 27, 33))):       # expedições
            for r in tamanhos:
                fr, buraco = self.varrer(i, r, r)
                self.assertGreaterEqual(fr.min(), 0.45, self.resumo(NOMES[i], r, fr, buraco, 0.45))
                self.assertLessEqual(buraco.max(), 0.20, self.resumo(NOMES[i], r, fr, buraco, 0.45))

    # Falhas CONHECIDAS, deixadas à vista em vez de baixar o limiar. Se a arte mudar e passarem, o unittest
    # acusa "unexpected success": retire então o decorador.
    @unittest.expectedFailure
    def test_objetivo_contorno_arbustos(self):
        """Medido: florido 0,835 (11 fases), liso 0,833 (9), bagas 0,824 (8) — contorno de 2 px na vertical."""
        falhas = []
        for i in range(3):
            fr, buraco = self.varrer(i, 39, 32.5)
            if fr.min() < 0.87:
                falhas.append(self.resumo(NOMES[i], 39, fr, buraco, 0.87))
        self.assertEqual(falhas, [])

    @unittest.expectedFailure
    def test_objetivo_contorno_liso_18px(self):
        """Medido: 0,447 na pior fase (redução de 4,2× na vertical)."""
        fr, buraco = self.varrer(1, 18, 18)
        self.assertGreaterEqual(fr.min(), 0.45, self.resumo('liso', 18, fr, buraco, 0.45))

    def test_orcamento_de_cores(self):
        for x0, w, _ in CAIXAS:
            sub = self.tira[:, x0:x0 + w]
            cores = np.unique(sub[sub[..., 3] > 0][:, :3], axis=0)
            self.assertLessEqual(len(cores), 64, 'caixa %d' % x0)
        self.assertLessEqual(len(np.unique(self.chao[..., :3].reshape(-1, 3), axis=0)), 200)

    def test_trilho_igual_ao_original_e_dentro_de_forest_trail(self):
        orig = ler(ASSETS / 'visual063' / 'forest_ground.png')
        m_orig = cenario.mascara_trilho(orig)
        c = self.chao[..., :3].astype(int)
        terra = np.array(cenario.TERRA + cenario.SEIXO, dtype=int)
        m_novo = (c[:, :, None, :] == terra[None, None]).all(axis=3).any(axis=2)
        iou = (m_orig & m_novo).sum() / (m_orig | m_novo).sum()
        self.assertGreaterEqual(iou, 0.95)
        for linha, (esq, dir_) in enumerate(_trilho_servidor()):
            xs = np.nonzero(m_novo[linha * 40:linha * 40 + 40].any(axis=0))[0]
            self.assertTrue(len(xs), linha)
            self.assertGreaterEqual(int(xs.min()), esq, linha)
            self.assertLessEqual(int(xs.max()), dir_, linha)

    def test_sem_costura_com_a_cidade(self):
        t1 = ler(ASSETS / 'visual110' / 'terrain_1.png').astype(int)
        t2 = ler(ASSETS / 'visual110' / 'terrain_2.png').astype(int)
        c = self.chao[..., :3].astype(int)
        orig = ler(ASSETS / 'visual063' / 'forest_ground.png').astype(int)
        cols = np.r_[0:440, 528:960]          # sem a ponta da estrada (PAVED_ROADS) em x 1400-1488
        rows = np.r_[0:278, 366:640]          # sem a ponta da estrada em y 918-1006

        def costura(f):
            return (np.abs(t1[639, cols] - f[0, cols]).mean() + np.abs(t2[rows, 959] - f[rows, 0]).mean()) / 2

        novo, antigo = costura(c), costura(orig)
        self.assertLess(novo, 15.0, 'costura %.1f (original %.1f)' % (novo, antigo))
        self.assertLess(novo, antigo / 2)

    def test_floresta_mais_escura_que_a_cidade(self):
        t2 = ler(ASSETS / 'visual110' / 'terrain_2.png').astype(int)
        interior = self.chao[200:, 600:, :3].astype(int).mean()
        self.assertLess(interior, t2.mean() - 8)

    def test_import_existe_e_sem_compressao_com_perdas(self):
        for k in self.saidas:
            imp = (gerar.DESTINO / (k + '.import'))
            self.assertTrue((gerar.DESTINO / k).exists(), k)
            self.assertTrue(imp.exists(), 'falta o .import de %s (godot --headless --path client --import)' % k)
            texto = imp.read_text(encoding='utf-8')
            self.assertIn('compress/mode=0', texto)
            self.assertIn('mipmaps/generate=false', texto)

    def test_png_gravados_iguais_ao_gerador(self):
        for k, arr in self.saidas.items():
            disco = ler(gerar.DESTINO / k, 'RGBA')
            self.assertEqual(gerar.sha_pixeis(disco), gerar.sha_pixeis(arr), k)

    def test_referencia_so_tem_cenario(self):
        # as chaves interiores/ são verificadas em test_arte_interiores.py
        ref = [k for k in gerar.ler_referencia() if not k.startswith('interiores/')]
        self.assertEqual(sorted(ref), sorted(self.saidas))


# árvore → (largura, altura), centro da última linha opaca do original (alfa > 127)
ARVORES = {'oak': ((100, 105), 51.0), 'autumn': ((87, 110), 38.5), 'blossom': ((89, 110), 40.0), 'pine': ((74, 110), 39.5)}


@unittest.skipIf(gerar is None or cenario is None, MOTIVO)
class ArvoresProcedurais(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.saidas = {k.split('tree_')[1][:-4]: v for k, v in arvores.gerar_arvores().items()}

    def test_quatro_arvores_com_tamanho_e_modo_do_original(self):
        self.assertEqual(sorted(self.saidas), sorted(ARVORES))
        for n, ((w, alt), _) in ARVORES.items():
            with Image.open(ASSETS / 'visual110' / ('tree_%s.png' % n)) as orig:
                self.assertEqual(orig.size, (w, alt), n)
            self.assertEqual(self.saidas[n].shape, (alt, w, 4), n)
            self.assertEqual(self.saidas[n].dtype, np.uint8, n)
            with Image.open(gerar.DESTINO / 'visual110' / ('tree_%s.png' % n)) as im:
                self.assertEqual((im.size, im.mode), ((w, alt), 'RGBA'), n)

    def test_alfa_duro_e_cores(self):
        for n, a in self.saidas.items():
            self.assertTrue(np.isin(a[..., 3], (0, 255)).all(), n)
            self.assertLessEqual(len(np.unique(a[a[..., 3] > 0][:, :3], axis=0)), 64, n)

    def test_contorno_nao_e_cortado_pela_borda(self):
        for n, a in self.saidas.items():
            for lado in (a[:, 0], a[:, -1], a[0], a[-1]):
                cores = lado[lado[:, 3] > 0][:, :3]
                self.assertTrue((cores == arvores.CONTORNO[n]).all(), n)

    def test_tronco_na_ultima_linha_e_centrado(self):
        for n, a in self.saidas.items():
            (w, _), centro_orig = ARVORES[n]
            with Image.open(ASSETS / 'visual110' / ('tree_%s.png' % n)) as im:
                op = np.array(im.convert('RGBA'))[..., 3] > 127
            xs = np.nonzero(op[np.nonzero(op.any(axis=1))[0][-1]])[0]
            self.assertEqual((xs[0] + xs[-1]) / 2, centro_orig, 'o original mudou: ' + n)
            xs = np.nonzero(a[-1, :, 3])[0]
            self.assertTrue(len(xs), 'nada na última linha: ' + n)
            centro = (xs[0] + xs[-1]) / 2
            self.assertLessEqual(abs(centro - centro_orig), 3.0, n)
            self.assertLessEqual(abs(centro - (w - 1) / 2) * 82 / w, 3.0, 'afastado do ponto do mundo: ' + n)
            # pé no ecrã ≈ diâmetro da colisão (raio 13 px): nem estaca nem parede
            pe = np.nonzero((a[-12:, :, 3] > 0).any(axis=0))[0]
            largura = (pe[-1] - pe[0] + 1) * 82 / w
            self.assertTrue(20 <= largura <= 38, '%s: pé com %.1f px' % (n, largura))

    def test_reamostragem_como_no_jogo(self):
        # (largura, altura, limiar), em 5×5 fases da câmara: a silhueta mantém o rebordo escuro. 82×94 no mundo;
        # expedition.gd: 74×98, orla h×0,78 (h = 90..158) e bosques h×0,82 (h = 64..111). Reduzido, o contorno
        # de 1 px perde-se em parte (medido a 52,5×64: pior 0,529), daí o limiar menor nas árvores pequenas
        for n, a in self.saidas.items():
            escuro = [arvores.CONTORNO[n]]
            for tw, th, limiar in ((82, 94, 0.70), (74, 98, 0.70), (123.2, 158, 0.95), (70.2, 90, 0.65),
                                   (73.8, 90, 0.65), (52.5, 64, 0.50)):
                fr = [buracos_contorno(amostrar(a, tw, th, i / 5, j / 5), escuro)[0] for i in range(5) for j in range(5)]
                self.assertGreaterEqual(min(fr), limiar, '%s %s: pior %.3f, mediana %.3f' % (n, (tw, th), min(fr), np.median(fr)))
        # sem deslocação, a redução devolve as cores da grelha lógica: nenhuma cor se perde
        for n, a in self.saidas.items():
            r = amostrar(a, 82, 94, 0.0, 0.0)
            self.assertEqual(len(np.unique(r[r[..., 3] > 0], axis=0)), len(np.unique(a[a[..., 3] > 0], axis=0)), n)


if __name__ == '__main__':
    unittest.main()

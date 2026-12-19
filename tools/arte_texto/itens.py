"""Ícones de itens em pixel art definida por texto (16×16 lógicos → 64×64).

Cada família tem um modelo em texto com letras de função:
  o contorno · 1 claro · 2 médio · 3 escuro (material principal)
  g cabo/couro · G cabo escuro · d detalhe · D detalhe escuro · w brilho · e emblema
Cada item escolhe o modelo e as cores. As pegas ficam onde o cliente prende a mão:
espada (3,12), arco (4,8), cajado (5,11); escudos, aljavas e orbes ao centro.
"""
from __future__ import annotations

ESPADA = [
    "................",
    "............ooo.",
    "...........o1wo.",
    "..........o12o..",
    ".........o12o...",
    "........o12o....",
    ".......o12o.....",
    "......o12o......",
    ".....o123o......",
    "..oo.o23o.......",
    ".odDoo3o........",
    "..oDdDo.........",
    "...ogDdo........",
    "..ogGoddo.......",
    ".odGo..oo.......",
    "..oo............",
]

ADAGA = [
    "................",
    "................",
    "................",
    "................",
    "...........ooo..",
    "..........o1wo..",
    ".........o12o...",
    "........o12o....",
    ".......o123o....",
    "....oo.o23o.....",
    "...odDoo3o......",
    "....oDdDo.......",
    ".....ogDdo......",
    "....ogGoddo.....",
    "...odGo..oo.....",
    "....oo..........",
]

ESCUDO_LONGO = [
    "................",
    "..oooooooooooo..",
    ".o111111111112o.",
    ".o1222dd222223o.",
    ".o122deed22223o.",
    ".o12deeeed2223o.",
    ".o122deed22223o.",
    ".o1222dd222223o.",
    ".o1222dd222233o.",
    "..o122dd22233o..",
    "..o122dd22233o..",
    "...o12dd2233o...",
    "....o12d233o....",
    ".....o1233o.....",
    "......o33o......",
    ".......oo.......",
]

ESCUDO_REDONDO = [
    "................",
    ".....oooooo.....",
    "...oo222222oo...",
    "..o2122d22223o..",
    "..o1222d22223o..",
    ".o12222d222223o.",
    ".o1222odo22223o.",
    ".odddddeddddddo.",
    ".o1222odo22233o.",
    ".o12222d222233o.",
    "..o222.d22233o..",
    "..o2222d22333o..",
    "...oo22d233oo...",
    ".....oooooo.....",
    "................",
    "................",
]
ESCUDO_REDONDO = [r.replace('.d', '2d') if i == 10 else r for i, r in enumerate(ESCUDO_REDONDO)]

PEITORAL = [
    "................",
    "...ooo....ooo...",
    "..o111o..o112o..",
    ".o1122oooo1223o.",
    ".o122d1111d223o.",
    ".oo12d1221d23oo.",
    "..o12d1ee1d23o..",
    "..o12d1ee1d23o..",
    "..o12d1221d23o..",
    "..o122dddd223o..",
    "..oGgggggggggo..",
    "..o122122122 3o.",
    "..o12221222233o.",
    "...o122o1223o...",
    "...oooo.oooo....",
    "................",
]

MANTO = [
    "................",
    ".....oooooo.....",
    "....oddddddo....",
    "...o1d2ee2d3o...",
    "..o11d2222d33o..",
    "..o12d2222d23o..",
    ".o112d2222d233o.",
    ".o122d2ee2d223o.",
    ".o122d2222d223o.",
    ".o122d2222d223o.",
    "o1222d2222d2233o",
    "o1222d2222d2233o",
    "o1222d2222d2333o",
    "oddddddddddddddo",
    ".oooooooooooooo.",
    "................",
]

COLETE = [
    "................",
    "....oo....oo....",
    "...o1go..og3o...",
    "..o11gooog23o...",
    ".o112g1111g233o.",
    ".o122g1ee1g223o.",
    ".o122g1111g223o.",
    "..o12gdddgg23o..",
    "..o12g1111g23o..",
    "..o12g1221g23o..",
    "..oGGGGdGGGGGo..",
    "..o12g1111g23o..",
    "..o122g11g223o..",
    "...oooo..oooo...",
    "................",
    "................",
]

ARCO = [
    ".......ooo......",
    ".......o11oo....",
    "........o12o....",
    "........o12do...",
    ".........o2wo...",
    ".........o2.w...",
    ".........o2..w..",
    "........ooggo.w.",
    "...ddd..ogGgo.w.",
    "........ooggo.w.",
    ".........o2..w..",
    ".........o2.w...",
    ".........o2wo...",
    "........o12do...",
    "........o12o....",
    ".......ooooo....",
]

CAJADO = [
    "........oooo....",
    ".......oddddo...",
    "......od1eeDdo..",
    "......odeewDdo..",
    "......oDeeeDDo..",
    ".......oDDDDo...",
    "........o12o....",
    ".......o12o.....",
    ".......o12o.....",
    "......o12o......",
    "......ogGo......",
    ".....ogGo.......",
    ".....o12o.......",
    "....o12o........",
    "....o23o........",
    "....ooo.........",
]

POCAO = [
    "................",
    "......oooo......",
    "......ogGo......",
    ".....oooooo.....",
    "......o11o......",
    "......o11o......",
    ".....o1111o.....",
    "....o1weeeeo....",
    "...o1weeeeeeo...",
    "...o1eeeeeeDo...",
    "...o1eeeeeeDo...",
    "...o2eeeeeDDo...",
    "....o2eeeDDo....",
    ".....oooooo.....",
    "................",
    "................",
]

POCAO_PEQUENA = [
    "................",
    "................",
    "................",
    "......oooo......",
    "......ogGo......",
    ".....oooooo.....",
    "......o11o......",
    ".....o1111o.....",
    "....o1weeeeo....",
    "....o1eeeeDo....",
    "....o1eeeeDo....",
    "....o2eeeDDo....",
    ".....oooooo.....",
    "................",
    "................",
    "................",
]

ALJAVA = [
    "................",
    "....w...w...w...",
    "....d...d...d...",
    "...ooooooooo....",
    "...o1222223o....",
    "...oddddddddo...",
    "...o12222223o...",
    "...o12222223o...",
    "...o12ee2223o...",
    "...o12ee2223o...",
    "...o12222223o...",
    "...oddddddddo...",
    "...o12222223o...",
    "....o122223o....",
    ".....oooooo.....",
    "................",
]

ORBE = [
    "................",
    "................",
    ".....oooooo.....",
    "....o1weeeeo....",
    "...o1weeeeeeo...",
    "...o1eeeeeeDo...",
    "...oeeeeeeeDo...",
    "...oeeeeeeDDo...",
    "....oeeeeDDo....",
    ".....oooooo.....",
    "....oddddddo....",
    "...odDDDDDDdo...",
    "....oooooooo....",
    "................",
    "................",
    "................",
]

MACHADO = [
    "................",
    ".......ooo......",
    "......o112o.....",
    ".....o11223o....",
    "....o1122233o...",
    "....o12ooo23o...",
    ".....oogGo3o....",
    "......ogGoo.....",
    ".....ogGo.......",
    ".....ogGo.......",
    "....ogGo........",
    "....ogGo........",
    "...ogGo.........",
    "...ogGo.........",
    "...ooo..........",
    "................",
]

PICARETA = [
    "................",
    "...ooooo........",
    "..o11222oo......",
    ".o1o...o22oo....",
    ".oo....ogG23o...",
    "......ogGo.o3o..",
    ".....ogGo...o3o.",
    ".....ogGo....oo.",
    "....ogGo........",
    "....ogGo........",
    "...ogGo.........",
    "...ogGo.........",
    "..ogGo..........",
    "..ooo...........",
    "................",
    "................",
]

BOLSA = [
    "................",
    "....eee..ee.....",
    "...eDeeoeDe.....",
    "....oooooooo....",
    "...o11111113o...",
    "..ooggggggggoo..",
    "..o1222dd2223o..",
    ".o12222dd22223o.",
    ".o12222222222 3o",
    ".o122222222223o.",
    ".o122222222233o.",
    ".o122222222233o.",
    "..o1222222233o..",
    "...oooooooooo...",
    "................",
    "................",
]
BOLSA = [r.replace(' ', '2')[:16] if len(r) > 16 else r for r in BOLSA]

TRONCO = [
    "................",
    "................",
    "................",
    "..........ooo...",
    "........oo111o..",
    "......oo2222d1o.",
    "....oo22222dDdo.",
    "..oo222222d1d1o.",
    ".o3222222dDdDo..",
    ".o3322222d1do...",
    "..o3322222oo....",
    "...oo33oo.......",
    ".....oo.........",
    "................",
    "................",
    "................",
]

TABUAS = [
    "................",
    "................",
    "....oooooooo....",
    "...o11111111o...",
    "..o222222222o...",
    "..oooooooooooo..",
    "..o111111111o...",
    "..o2222d22222o..",
    "..oooooooooooo..",
    "...o111111111o..",
    "...o222222d22o..",
    "...ooooooooooo..",
    "................",
    "................",
    "................",
    "................",
]

PEDRAS = [
    "................",
    "................",
    "................",
    "......oooo......",
    ".....o1122o.....",
    "....o112223o....",
    "..oooo2d233ooo..",
    ".o1122o23oo123o.",
    ".o1222do3o1223o.",
    ".o12223oo12d23o.",
    ".o2233oo122233o.",
    "..oooo.o22333o..",
    ".......ooooo....",
    "................",
    "................",
    "................",
]

BLOCO = [
    "................",
    "................",
    "................",
    "......oooooooo..",
    ".....o11111112o.",
    "....o11111112 3o",
    "...oooooooooo33o",
    "...o1222222d233o",
    "...o122222222 3o",
    "...o12222222233o",
    "...o1222d22223o.",
    "...o2222222223o.",
    "...oooooooooooo.",
    "................",
    "................",
    "................",
]
BLOCO = [r.replace(' ', '3') for r in BLOCO]

BARRA = [
    "................",
    "................",
    "................",
    "................",
    "......oooooooo..",
    ".....o1w111112o.",
    "....o11111112 o.",
    "...oooooooooo2o.",
    "...o122222223o..",
    "...o12222222 o..",
    "...oooooooooo...",
    "................",
    "................",
    "................",
    "................",
    "................",
]
BARRA = [r.replace(' ', '3') for r in BARRA]

PELE = [
    "................",
    "................",
    "....o.....o.....",
    "...o1o...o1o....",
    "...o12ooo12o....",
    "..o1122222223o..",
    "..o1e2222e223o..",
    ".o112222222233o.",
    ".o122222222233o.",
    "o12222222222233o",
    "o12322232223233o",
    ".o3o23o2o23o3o..",
    "..o.oo.o.oo.o...",
    "................",
    "................",
    "................",
]

PRESA = [
    "................",
    "................",
    ".........oooo...",
    "........ogGGo...",
    ".......o11ggo...",
    "......o112oo....",
    ".....o1122o.....",
    "....o1122o......",
    "....o122o.......",
    "...o122o........",
    "...o12o.........",
    "..o12o..........",
    "..o2o...........",
    "..oo............",
    "................",
    "................",
]

ROLO = [
    "................",
    "................",
    "................",
    "...oooooooooo...",
    "..o1111111111o..",
    ".o1o22222222 1o.",
    ".o1o2d2222d2 2o.",
    ".o1o22222222 2o.",
    ".o2o22222222 3o.",
    "..o3333333333o..",
    "...oooooooooo...",
    "................",
    "................",
    "................",
    "................",
    "................",
]
ROLO = [r.replace(' ', '2') for r in ROLO]

ERVA = [
    "................",
    ".....oo..oo.....",
    "....o11oo11o....",
    "....o1deed1o....",
    ".....oeDDeo.....",
    "....o1deed1o....",
    "....o11oo11o....",
    ".....oogGo......",
    ".......go.......",
    "...ooo.go.ooo...",
    "..ogGGogoGGgo...",
    "...oogGgGgoo....",
    ".....ooGgo......",
    ".......go.......",
    ".......oo.......",
    "................",
]

CRISTAL = [
    "................",
    "........oo......",
    ".......o1wo.....",
    "......o11w2o....",
    "......o1e122o...",
    ".....o11ee22o...",
    ".....o1e1e23o...",
    "....o11e1e23o...",
    "....o1e1ee23o...",
    "....o11ee223o...",
    "....o1e1e223o...",
    ".....o1e2233o...",
    ".....o12233o....",
    "......o233o.....",
    ".......oo.......",
    "................",
]

GEMA = [
    "................",
    "................",
    "......dddd......",
    "....ddooood d...",
    "...do1weeeeodd..",
    "...do1eeeeeeod..",
    "..ddoeewee eDod.",
    "..ddoeeeeeeeDod.",
    "..ddoeeeeeeDDod.",
    "...doeeeeeDDod..",
    "...dooeeeDDood..",
    "....ddooooodd...",
    "......dddd......",
    "................",
    "................",
    "................",
]
GEMA = [r.replace(' ', 'e') for r in GEMA]

SELO = [
    "................",
    ".....oooooo.....",
    "...oo111111oo...",
    "..o1122222223o..",
    "..o12eeeeee23o..",
    ".o12ee2222ee23o.",
    ".o12e2dddd2e23o.",
    ".o12e2dDDd2e23o.",
    ".o12e2dDDd2e23o.",
    ".o12e2dddd2e23o.",
    ".o12ee2222ee33o.",
    "..o12eeeeee33o..",
    "..o1222222333o..",
    "...oo333333oo...",
    ".....oooooo.....",
    "................",
]

ESTRELA = [
    "................",
    ".......oo.......",
    "......o11o......",
    "......o12o......",
    "..ooooo12ooooo..",
    "..o1112ee21113o.",
    "...o12eeee223o..",
    "....o2ewwe23o...",
    "....o2eeee23o...",
    "...o122ee2233o..",
    "...o12o22o233o..",
    "..o12o.oo.o233o.",
    "..o1o......o3o..",
    "..oo........oo..",
    "................",
    "................",
]
ESTRELA = [r[:16].ljust(16, '.') for r in ESTRELA]


def cores(base, escuro=None, claro=None, cabo='7b5232', detalhe='d8a64a', emblema=None, brilho='ffffff'):
    from colorsys import rgb_to_hls, hls_to_rgb

    def ajustar(hexa, fator):
        r, g, b = (int(hexa[i:i + 2], 16) / 255 for i in (0, 2, 4))
        h, l, s = rgb_to_hls(r, g, b)
        l = max(0, min(1, l * fator))
        return ''.join(f'{round(v * 255):02x}' for v in hls_to_rgb(h, l, s))
    return {'o': '22181a', '1': claro or ajustar(base, 1.35), '2': base, '3': escuro or ajustar(base, 0.62),
            'g': cabo, 'G': ajustar(cabo, 0.65), 'd': detalhe, 'D': ajustar(detalhe, 0.68),
            'e': emblema or detalhe, 'w': brilho}


FERRO, ACO, OURO, BRONZE = '9aa3ad', 'b9c4cf', 'e0b048', 'b0773a'
ROXO, CIANO, RUBI, VERDE = '7d4bb3', '4fc3d9', 'b8333c', '5b8a4a'

# caminho relativo em assets/icones/itens → (modelo, cores)
ITENS = {
    # espadas
    'espadas/espada_de_ferro.png': (ESPADA, cores(FERRO, detalhe='8a6a4a')),
    'espadas/espada_de_cavaleiro.png': (ESPADA, cores(ACO, detalhe=OURO)),
    'espadas/espada_ancestral.png': (ESPADA, cores('a58ad0', detalhe=ROXO, cabo='3c2a55')),
    'espadas/espada_da_guarda_de_valedouro.png': (ESPADA, cores(ACO, detalhe='3b5c9e', cabo='2a3550')),
    'espadas/espada_de_aco_do_guardiao.png': (ESPADA, cores('cfe6ee', detalhe=CIANO, cabo='334a55')),
    'espadas/espada_do_saqueador.png': (ESPADA, cores('8f7d6e', detalhe=RUBI, cabo='4a2c22')),
    'espadas/lamina_de_presas.png': (ESPADA, cores('e8dcc0', detalhe='8a6a4a', cabo='5a3a26')),
    'espadas/lamina_da_vigilia_runica.png': (ESPADA, cores('9fe3f0', detalhe=CIANO, cabo='253a55', brilho='e9fbff')),
    'espadas/lamina_do_sino_partido.png': (ESPADA, cores('b58ee0', detalhe=OURO, cabo='3c2a55')),
    'espadas/lamina_da_aurora_de_valedouro.png': (ESPADA, cores('f3d27a', detalhe='e07a3a', cabo='6a3a20')),
    'espadas/lamina_real_de_valedouro.png': (ESPADA, cores('f0e2b0', detalhe=OURO, cabo='7a2a30')),
    'materiais/adaga_enferrujada.png': (ADAGA, cores('9a6a4a', detalhe='6a5040')),
    # escudos
    'escudos/escudo_de_madeira.png': (ESCUDO_REDONDO, cores('8a5a34', detalhe=FERRO, emblema='5a6470')),
    'escudos/escudo_do_saqueador.png': (ESCUDO_REDONDO, cores('7a2f2a', detalhe='c9b48a', emblema='e8dcc0')),
    'escudos/escudo_de_ferro.png': (ESCUDO_LONGO, cores(FERRO, detalhe='5a6470', emblema='d0d6dc')),
    'escudos/escudo_reforcado.png': (ESCUDO_LONGO, cores('8a5a34', detalhe=FERRO, emblema='c4cbd0')),
    'escudos/escudo_reforcado_de_aco.png': (ESCUDO_LONGO, cores(ACO, detalhe='3b5c9e', emblema=OURO)),
    'escudos/escudo_da_muralha.png': (ESCUDO_LONGO, cores('8f8a7a', detalhe=OURO, emblema='b8333c')),
    'escudos/escudo_do_sino_partido.png': (ESCUDO_LONGO, cores('6a3a8a', detalhe=OURO, emblema='f3d27a')),
    # armaduras
    'armaduras/armadura_de_couro.png': (PEITORAL, cores('8a5232', detalhe='c99a62', emblema='573325')),
    'armaduras/armadura_de_ferro.png': (PEITORAL, cores(FERRO, detalhe='792e32', emblema='c4cbd0')),
    'armaduras/armadura_de_pedra.png': (PEITORAL, cores('8a8366', detalhe='6a7a4a', emblema='b6ae77')),
    'armaduras/armadura_de_placas_reais.png': (PEITORAL, cores('c4cbd0', detalhe='8a4044', emblema=OURO)),
    'armaduras/armadura_do_bastiao.png': (PEITORAL, cores('923842', detalhe='dec18b', emblema='b7dced')),
    'armaduras/armadura_do_sino_partido.png': (PEITORAL, cores('8d3151', detalhe=OURO, emblema='f3d27a')),
    'armaduras/armadura_do_trono.png': (PEITORAL, cores('682a37', detalhe=OURO, emblema='f7e0b1')),
    'armaduras/couraca_da_guarda.png': (PEITORAL, cores('9e5251', detalhe='e3af5b', emblema='c2c7cb')),
    # túnicas do mago
    'tunicas/veste_do_aprendiz.png': (MANTO, cores('375da3', detalhe='e5b254', emblema='76a3d8')),
    'tunicas/manto_do_eco.png': (MANTO, cores('285d8e', detalhe='d9b469', emblema='75bfd4')),
    'tunicas/manto_das_estrelas.png': (MANTO, cores('344582', detalhe='e2bd78', emblema='9fb5ee')),
    'tunicas/manto_do_sino_partido.png': (MANTO, cores('4f4885', detalhe='d6aa67', emblema='f0d7b4')),
    # coletes do arqueiro
    'vestimentas_arqueiro/colete_do_explorador.png': (COLETE, cores('527b53', cabo='956448', detalhe='cc9d65', emblema='cc9d65')),
    'vestimentas_arqueiro/colete_do_batedor.png': (COLETE, cores('468081', cabo='6b4a2a', detalhe='e6d6ad', emblema='c3a887')),
    'vestimentas_arqueiro/colete_da_sombra_verde.png': (COLETE, cores('4f642d', cabo='71512f', detalhe='a7a04e', emblema='a7a04e')),
    'vestimentas_arqueiro/colete_do_sino_partido.png': (COLETE, cores('526d9a', cabo='4a3a2a', detalhe='efc176', emblema='73af9b')),
    # arcos (w = corda)
    'arcos/arco_do_aprendiz.png': (ARCO, cores('9a6a3a', cabo='5a3a20', detalhe='c99a62', brilho='efe7d6')),
    'arcos/arco_do_vigia_runico.png': (ARCO, cores('5a6e8a', cabo='2a3550', detalhe=CIANO, brilho='d9f6ff')),
    'arcos/arco_da_bruma_antiga.png': (ARCO, cores('4f8a6a', cabo='2d4a3a', detalhe='b8e0c0', brilho='e9fff0')),
    'arcos/arco_do_sino_partido.png': (ARCO, cores(OURO, cabo='5a3a20', detalhe='f3d27a', brilho='fff3d0')),
    # cajados
    'cajados/cajado_do_aprendiz.png': (CAJADO, cores('9a6a3a', cabo='5a3a20', detalhe=OURO, emblema='6fd3e8')),
    'cajados/cajado_do_eco_runico.png': (CAJADO, cores('5a6e8a', cabo='2a3550', detalhe=CIANO, emblema='b5f1ff')),
    'cajados/cajado_do_firmamento.png': (CAJADO, cores('3b4a8a', cabo='22284a', detalhe='e2bd78', emblema='9fb5ee')),
    'cajados/cajado_do_sino_partido.png': (CAJADO, cores('6a3a8a', cabo='3c2a55', detalhe=OURO, emblema='d49aff')),
    # consumíveis (e = líquido)
    'consumiveis/pocao_pequena.png': (POCAO_PEQUENA, cores('d9e6ec', cabo='8a5a34', emblema='d23a3a', detalhe='d23a3a')),
    'consumiveis/pocao_media.png': (POCAO, cores('d9e6ec', cabo='8a5a34', emblema='e0443a', detalhe='e0443a')),
    'consumiveis/pocao_completa.png': (POCAO, cores('f3e2a0', cabo=OURO, emblema='ff5a4a', detalhe='ff5a4a')),
    'consumiveis/pocao_de_mana.png': (POCAO, cores('d9e6ec', cabo='8a5a34', emblema='3a7ae0', detalhe='3a7ae0')),
    # aljava e orbe
    'aljavas/aljava_do_sino_partido.png': (ALJAVA, cores('6a3a8a', detalhe=OURO, emblema='f3d27a', brilho='efe7d6')),
    'orbes_grimorios/orbe_do_sino_partido.png': (ORBE, cores('d49aff', detalhe=OURO, emblema='b27ae8')),
    # ferramentas
    'ferramentas/machado_de_lenhador.png': (MACHADO, cores(FERRO)),
    'ferramentas/machado_de_aco.png': (MACHADO, cores(ACO, cabo='4a3a2a')),
    'ferramentas/picareta_de_mineiro.png': (PICARETA, cores(FERRO)),
    'ferramentas/picareta_de_aco.png': (PICARETA, cores(ACO, cabo='4a3a2a')),
    'ferramentas/kit_de_herbalista.png': (BOLSA, cores('b07a42', cabo='6a4a2a', detalhe=OURO, emblema=VERDE)),
    'ferramentas/kit_botanico.png': (BOLSA, cores('8a6a3a', cabo='4a3a2a', detalhe=OURO, emblema='9a5ac0')),
    # materiais
    'materiais/madeira.png': (TRONCO, cores('a8743a', detalhe='e0b878')),
    'materiais/fragmento_de_madeira.png': (TRONCO, cores('c08a4a', detalhe='f0c890')),
    'materiais/tabua_de_madeira.png': (TABUAS, cores('c8904a', detalhe='7a5232')),
    'materiais/fragmento_de_rocha.png': (PEDRAS, cores('9a9a9a', detalhe='7a7a7a')),
    'materiais/minerio_de_ferro.png': (PEDRAS, cores('8a8a8a', detalhe='c97a4a')),
    'materiais/bloco_de_pedra.png': (BLOCO, cores('b8b8b0', detalhe='8a8a80')),
    'materiais/barra_de_ferro.png': (BARRA, cores(FERRO)),
    'materiais/fragmento_de_metal_antigo.png': (CRISTAL, cores('8a9aa0', emblema='c9a85a')),
    'materiais/pele_de_lobo.png': (PELE, cores('7a6a5a', emblema='2a2a2a')),
    'materiais/presa_de_lobo.png': (PRESA, cores('ece2c8', cabo='8a3a2a')),
    'materiais/retalho_de_tecido.png': (ROLO, cores('e8dcc0', detalhe='b8a888')),
    'materiais/erva_rara.png': (ERVA, cores('d8b0f0', cabo='4f8a3a', detalhe='f3d27a', emblema='9a4ac0')),
    'materiais/lasca_de_runa.png': (CRISTAL, cores('a8e8f8', emblema='3a8ac0')),
    'materiais/nucleo_runico.png': (GEMA, cores('4fc3d9', detalhe='5a6e8a', emblema='4fa8f0')),
    # especiais
    'itens_especiais/selo_das_ruinas.png': (SELO, cores('8a8a7a', detalhe='4fc3d9', emblema='5a6470')),
    'itens_especiais/marca_da_tempestade.png': (ESTRELA, cores(OURO, emblema='6ab0f0')),
}

# modelos têm de ter 16×16
for _nome, _m in list(globals().items()):
    if _nome.isupper() and isinstance(_m, list) and _m and isinstance(_m[0], str):
        assert len(_m) == 16 and all(len(r) == 16 for r in _m), (_nome, [len(r) for r in _m])


def desenhar(modelo, paleta, escala=4):
    from PIL import Image
    img = Image.new('RGBA', (16 * escala, 16 * escala), (0, 0, 0, 0))
    for y, row in enumerate(modelo):
        for x, ch in enumerate(row):
            if ch == '.':
                continue
            ch = '2' if ch == ' ' else ch
            cor = tuple(int(paleta[ch][i:i + 2], 16) for i in (0, 2, 4)) + (255,)
            for dy in range(escala):
                for dx in range(escala):
                    img.putpixel((x * escala + dx, y * escala + dy), cor)
    return img

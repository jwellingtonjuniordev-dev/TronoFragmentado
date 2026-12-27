"""Interiores das casas: portas, colisões, entrada e saída no servidor."""
import asyncio, json, math, os, sys, tempfile, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'server'))
os.environ.setdefault('TRONO_DATA_DIR', tempfile.mkdtemp())
import interiors
import main as game


def hero(pid='h', x=480., y=360.):
    return {'id': pid, 'name': 'Teste', 'x': x, 'y': y, 'hp': 100, 'max_hp': 100, 'level': 1, 'facing': 'down',
            'walking': False, 'equipment': {}, 'combat_class': 'Guerreiro', 'chronicle': {}}


def reachable(index, start, goal_test, step=4.):
    """Procura em grelha, com o mesmo raio de herói que o servidor usa."""
    ox, oy = interiors.origin(index)
    first = (round((start[0] - ox) / step), round((start[1] - oy) / step))
    seen, todo = {first}, [first]
    while todo:
        cx, cy = todo.pop()
        x, y = ox + cx * step, oy + cy * step
        if goal_test(x, y):
            return True
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            node = (cx + dx, cy + dy)
            if node not in seen and not interiors.blocked(index, ox + node[0] * step, oy + node[1] * step, game.RADIUS):
                seen.add(node)
                todo.append(node)
    return False


class Casas(unittest.TestCase):
    def setUp(self):
        self.sent, self.players_before, self.nodes_before = [], dict(game.players), dict(game.RESOURCE_WORLD)
        game.players.clear()
        game.RESOURCE_WORLD.clear()
        self.originals = (game.send, game.broadcast, game.save_character)

        async def send(pid, message):
            self.sent.append(message)

        async def broadcast(message):
            self.sent.append(message)
        game.send, game.broadcast, game.save_character = send, broadcast, lambda p: None

    def tearDown(self):
        game.send, game.broadcast, game.save_character = self.originals
        game.players.clear()
        game.players.update(self.players_before)
        game.RESOURCE_WORLD.clear()
        game.RESOURCE_WORLD.update(self.nodes_before)

    def test_uma_casa_por_fachada(self):
        self.assertEqual(len(interiors.HOUSES), len(game.OBSTACLES))
        for kind, name, resident, face, tint, line in interiors.HOUSES:
            self.assertIn(kind, interiors.LAYOUTS)
            self.assertIn(face, ('Ferreiro', 'Bento', 'Mira', 'Halen', 'Elira', 'Tessa'))
            self.assertTrue(name and resident and line)

    def test_portas_livres_e_longe_umas_das_outras(self):
        doors = [interiors.door(r) for r in game.OBSTACLES]
        for i, (x, y) in enumerate(doors):
            with self.subTest(casa=i):
                self.assertFalse(game.blocked(x, y, include_entities=False))
                self.assertLessEqual(y, game.HEIGHT - game.RADIUS)
        for i, a in enumerate(doors):
            for b in doors[i + 1:]:
                self.assertGreater(math.dist(a, b), 2 * interiors.DOOR_RANGE)

    def test_recursos_nao_tapam_portas(self):
        game.init_resources()
        for i, rect in enumerate(game.OBSTACLES):
            with self.subTest(casa=i):
                self.assertFalse(game.blocked(*interiors.door(rect), include_entities=False))

    def test_saida_e_morador_alcancaveis(self):
        for i in range(len(interiors.HOUSES)):
            npc = interiors.npc_position(i)
            with self.subTest(casa=i):
                self.assertFalse(game.blocked(*interiors.spawn(i), include_entities=False))
                self.assertFalse(interiors.in_exit(i, *interiors.spawn(i)))
                self.assertTrue(reachable(i, interiors.spawn(i), lambda x, y: interiors.in_exit(i, x, y)))
                self.assertTrue(reachable(i, interiors.spawn(i), lambda x, y: math.dist((x, y), npc) <= interiors.TALK_RANGE - 20))

    def test_paredes_moveis_e_divisoes(self):
        ox, oy = interiors.origin(0)
        self.assertTrue(game.blocked(ox + 5, oy + 200))                 # parede
        self.assertTrue(game.blocked(ox + 240, oy + 60))                # parede de trás
        self.assertTrue(game.blocked(ox + 412, oy + 200))               # cama
        self.assertFalse(game.blocked(*interiors.spawn(0)))
        self.assertEqual(interiors.house_at(interiors.spawn(7)[0]), 7)
        self.assertGreater(interiors.origin(0)[0] - game.WIDTH, 1500)   # nada do mundo alcança lá dentro

    def test_entrar_e_sair(self):
        p = hero()
        game.players['h'] = p
        asyncio.run(game.enter_house('h', p, 0))
        self.assertNotIn('_house', p)                                   # longe da porta
        p['x'], p['y'] = interiors.door(game.OBSTACLES[0])
        asyncio.run(game.enter_house('h', p, 0))
        self.assertEqual(p['_house'], 0)
        self.assertEqual((p['x'], p['y']), interiors.spawn(0))
        self.assertEqual(game.public_player(p)['house'], 0)
        room = next(m for m in self.sent if m['type'] == 'house_entered')
        self.assertEqual(room['room']['name'], interiors.HOUSES[0][1])
        json.dumps(room)
        asyncio.run(game.leave_house('h', p))
        self.assertEqual((p['x'], p['y']), interiors.door(game.OBSTACLES[0]))
        self.assertEqual(game.public_player(p)['house'], -1)

    def test_nao_entra_morto_nem_na_cripta(self):
        for change in ({'hp': 0}, {'dungeon_active': True}, {'_field': {'free': True, 'region': 'vale', 'cell': [0, 0], 'pos': (0, 0), 'inside': False}}):
            p = hero()
            p['x'], p['y'] = interiors.door(game.OBSTACLES[0])
            p.update(change)
            game.players['h'] = p
            asyncio.run(game.enter_house('h', p, 0))
            self.assertNotIn('_house', p, change)

    def test_porta_ocupada_ao_voltar_fica_ao_lado(self):
        door = interiors.door(game.OBSTACLES[0])
        game.players['outro'] = hero('outro', *door)
        x, y = game.saved_position({'last_pos': list(door)}, 'h', (480., 360.))
        self.assertNotEqual((x, y), (480., 360.))
        self.assertLessEqual(math.dist((x, y), door), 60)
        self.assertFalse(game.blocked(x, y, ignore_id='h'))

    def test_gravar_dentro_de_casa_guarda_a_porta(self):
        p = {k: 0 for k in game.SAVE_FIELDS}
        p.update(id='h', name='Teste', x=interiors.spawn(3)[0], y=interiors.spawn(3)[1], _house=3, level=1,
                 max_hp=100, hp=100, attributes={k: 5 for k in game.ATTRIBUTES}, inventory={})
        original = game.journey.update
        game.journey.update = lambda *a: None
        try:
            _, data = game.character_row(p)
        finally:
            game.journey.update = original
        saved = json.loads(data)
        self.assertEqual(tuple(saved['last_pos']), interiors.door(game.OBSTACLES[3]))
        self.assertEqual(game.saved_position(saved, 'h', (1., 1.)), interiors.door(game.OBSTACLES[3]))


if __name__ == '__main__':
    unittest.main()

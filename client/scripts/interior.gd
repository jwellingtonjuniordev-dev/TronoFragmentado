extends RefCounted
# Interiores das casas: porta, câmara, desenho e navegação. A divisão vem do servidor
# (server/interiors.py): o cliente não tem tabelas próprias de móveis, portas ou moradores.

const ART := "res://assets/procedural/interiores/"
const SCREEN_AT := Vector2(240, 53)   # canto da divisão no ecrã, entre a janela de informações e a barra
const DOOR_RANGE := 46.0
const TALK_RANGE := 90.0
const EXIT_RANGE := 50.0
const VOID := Color("0d0b10")

var active := false
var room: Dictionary = {}
var doors: Array = []   # [x, y] à frente de cada casa, enviado pelo servidor na entrada
var _textures: Dictionary = {}

func reset(g) -> void:
	if active:
		_change(g, {})

func enter(g, data: Dictionary) -> void:
	_change(g, data.get("room", {}))
	_place(g, data)

func leave(g, data: Dictionary) -> void:
	_change(g, {})
	_place(g, data)

# A posição chega na própria mensagem, para a câmara não passar por sítios errados num quadro.
func _place(g, data: Dictionary) -> void:
	if g.players.has(g.player_id) and data.has("x"):
		var me: Dictionary = g.players[g.player_id]
		me["x"] = data.x
		me["y"] = data.y
		me["house"] = int(room.get("house", -1)) if active else -1

func _change(g, data: Dictionary) -> void:
	room = data
	active = not room.is_empty()
	g.actor_motion.clear()
	g.camera_ready = false
	g.nav_active = false
	g.nav_path.clear()
	g.manual_click_route = false
	g.click_attack_target_id = ""
	g.auto_target_id = ""
	g.show_shop = false
	g.show_bank = false
	g.show_dialog = false
	if active:
		g.nav_origin = origin()
		g.nav_size = Vector2i(int(ceil(float(room.size[0]) / g.NAV_CELL)), int(ceil(float(room.size[1]) / g.NAV_CELL)))
	else:
		g.nav_origin = Vector2.ZERO
		g.nav_size = Vector2i(120, 80)
	g._build_navigation()

func origin() -> Vector2:
	return Vector2(float(room.origin[0]), float(room.origin[1]))

func camera() -> Vector2:
	return origin() - SCREEN_AT

# Porta ao alcance, a não ser que um morador da praça esteja mais perto: aí o E é para ele.
func door_near(pos: Vector2, people: Array = []) -> int:
	for i in doors.size():
		var gap := pos.distance_to(Vector2(float(doors[i][0]), float(doors[i][1])))
		if gap <= DOOR_RANGE:
			for person in people:
				if pos.distance_to(person) < gap:
					return -1
			return i
	return -1

func _npc_at() -> Vector2:
	return origin() + Vector2(float(room.npc.x), float(room.npc.y))

func _exit_at() -> Vector2:
	return origin() + Vector2(float(room.exit[0]), float(room.exit[1]))

# Tecla E lá dentro: falar com o morador, ou sair junto ao portal.
func interact_message(pos: Vector2) -> Dictionary:
	if pos.distance_to(_npc_at()) > TALK_RANGE and pos.distance_to(_exit_at()) <= EXIT_RANGE:
		return {"type":"leave_house"}
	return {"type":"interact"}

func nav_blocked(pos: Vector2) -> bool:
	const RADIUS := 12.0
	var at := pos - origin()
	var floor_area: Array = room.floor
	if at.x < float(floor_area[0]) + RADIUS or at.x > float(floor_area[2]) - RADIUS or at.y < float(floor_area[1]) or at.y > float(floor_area[3]):
		return true
	for c in room.colliders:
		var closest := at.clamp(Vector2(float(c[0]), float(c[1])), Vector2(float(c[2]), float(c[3])))
		if at.distance_squared_to(closest) < RADIUS * RADIUS:
			return true
	return at.distance_squared_to(Vector2(float(room.npc.x), float(room.npc.y))) < pow(RADIUS + 12.0, 2)

func texture(name: String) -> Texture2D:
	if not _textures.has(name):
		var path := ART + name + ".png"
		_textures[name] = load(path) if ResourceLoader.exists(path) else null
	return _textures[name]

func _label(g, at: Vector2, content: String, color := Color("ffe1a0"), size := 13) -> void:
	var width := ThemeDB.fallback_font.get_string_size(content, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x + 14
	g.draw_rect(Rect2(at - Vector2(width / 2, 14), Vector2(width, 19)), Color("15252ce0"))
	g.draw_string(ThemeDB.fallback_font, at - Vector2(width / 2, 0), content, HORIZONTAL_ALIGNMENT_CENTER, width, size, color)

# Lá fora, junto a uma porta.
func draw_door_hint(g) -> void:
	if not g.players.has(g.player_id):
		return
	var me: Dictionary = g.players[g.player_id]
	var i := door_near(Vector2(float(me.get("x", 0)), float(me.get("y", 0))), [g.TESSA, g.BLACKSMITH, g.BANK_KEEPER])
	if i >= 0:
		_label(g, Vector2(float(doors[i][0]), float(doors[i][1]) - 82.0), "[E] Entrar")

func draw(g) -> void:
	var o := origin()
	g.draw_set_transform(-g.camera_offset)
	g.draw_rect(Rect2(g.camera_offset, Vector2(960, 640)), VOID)
	var background := texture("room_" + str(room.kind))
	if background:
		g.draw_texture(background, o)
	else:
		g.draw_rect(Rect2(o, Vector2(float(room.size[0]), 122)), Color("7a5c48"))
		g.draw_rect(Rect2(o + Vector2(0, 122), Vector2(float(room.size[0]), 290)), Color("8c6a45"))
	_draw_portal(g, _exit_at())
	if g.nav_active and g.manual_click_route:
		g.draw_arc(g.nav_destination, 9.0, 0.0, TAU, 24, Color(0.98, 0.80, 0.36, 0.85), 2.0)
	var drawables: Array = []
	for item in room.furniture:
		drawables.append({"y":float(item.y), "item":item})
	drawables.append({"y":float(room.npc.y), "npc":true})
	for id in g.players:
		var p: Dictionary = g.players[id]
		if int(p.get("house", -1)) == int(room.house):
			drawables.append({"y":float(p.get("y", 0)) - o.y, "id":id, "player":p})
	drawables.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a.y < b.y)
	for entry in drawables:
		if entry.has("item"):
			_draw_furniture(g, o, entry.item)
		elif entry.has("npc"):
			_draw_npc(g)
		else:
			var p: Dictionary = entry.player
			var pos: Vector2 = g.actor_motion.get("p:" + str(entry.id), {}).get("draw", Vector2(float(p.get("x", 0)), float(p.get("y", 0))))
			g._draw_character(pos, str(p.get("facing", "down")), bool(p.get("walking", false)), "Tu" if entry.id == g.player_id else "Viajante", false, p)
	_label(g, o + Vector2(float(room.size[0]) / 2, 22), str(room.name), Color("f8e5bc"), 14)
	if g.players.has(g.player_id):
		var me: Dictionary = g.players[g.player_id]
		var at := Vector2(float(me.get("x", 0)), float(me.get("y", 0)))
		if at.distance_to(_npc_at()) <= TALK_RANGE:
			_label(g, _npc_at() + Vector2(0, -96), "[E] Falar")
		g.hud.draw_feet_bars(g, g.actor_motion.get("p:" + g.player_id, {}).get("draw", at))
	g._draw_combat_effects()

func _draw_furniture(g, o: Vector2, item: Dictionary) -> void:
	var size := Vector2(float(item.w), float(item.h))
	var area := Rect2(o + Vector2(float(item.x) - size.x / 2, float(item.y) - size.y), size)
	var art := texture(str(item.sprite))
	if art:
		g.draw_texture_rect(art, area, false)
	else:
		g.draw_rect(area, Color("5a3d2b"))

func _draw_npc(g) -> void:
	var feet := _npc_at()
	var face := str(room.npc.face)
	var tint := Color(float(room.npc.tint[0]), float(room.npc.tint[1]), float(room.npc.tint[2]))
	var tick := fposmod(g.animation_time + float(str(room.npc.name).hash() % 100) * 0.041, 4.2)
	var frame := mini(3, int(tick * 22.0) + 1) if tick < 0.13 else 0
	g.draw_ellipse_shadow(feet, 15)
	g.draw_texture_rect_region(g.residents[face], Rect2(feet - Vector2(36, 69), Vector2(72, 72)), Rect2(frame * 96, 0, 96, 96), tint)
	_label(g, feet - Vector2(0, 76), str(room.npc.name))

# Portal de saída: anéis no chão a pulsar.
func _draw_portal(g, at: Vector2) -> void:
	g.draw_set_transform(at - g.camera_offset, 0.0, Vector2(1.0, 0.42))
	var time: float = g.animation_time
	g.draw_circle(Vector2.ZERO, 30.0, Color(0.30, 0.75, 1.0, 0.22))
	for i in 3:
		var phase := fposmod(time * 0.6 + i / 3.0, 1.0)
		g.draw_arc(Vector2.ZERO, 8.0 + phase * 24.0, 0.0, TAU, 32, Color(0.75, 0.95, 1.0, 1.0 - phase), 3.0)
	g.draw_arc(Vector2.ZERO, 31.0, 0.0, TAU, 40, Color("8fe0ff"), 2.0)
	g.draw_set_transform(-g.camera_offset)

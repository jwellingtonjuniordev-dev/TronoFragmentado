extends RefCounted
# Janelas flutuantes ao estilo dos MMORPG clássicos: informações básicas (HP, SP, XP),
# itens, equipamento, armazém, habilidades e barra de atalhos. Arte própria, desenhada por código.
# O desenho enche `hits` e o rato só consulta essa lista: as medidas nunca divergem.
# `g` é sempre o nó principal (main.gd).

const SkillIcons := preload("res://scripts/skill_icons.gd")

const SCREEN := Vector2(960, 640)
const TOP := 45.0
const BOTTOM := 538.0
const TITLE_H := 20.0
const CELL := 36.0
const ITEM_COLUMNS := 8
const ITEM_ROWS := 5
const ITEMS_PER_PAGE := ITEM_COLUMNS * ITEM_ROWS
const BANK_COLUMNS := 6
const BANK_ROWS := 6
const BANK_PER_PAGE := BANK_COLUMNS * BANK_ROWS
const HOTBAR_KEYS := ["1", "2", "3", "4", "5", "H", "J"]

const SIZES := {
	"status": Vector2(232, 172), "items": Vector2(356, 262), "equip": Vector2(356, 196),
	"bank": Vector2(466, 312), "skills": Vector2(330, 236), "hotbar": Vector2(268, 42),
}
const STATUS_MIN_HEIGHT := 58.0
const STATUS_PLAIN_HEIGHT := 129.0  # expedições: sem botões
const DEFAULTS := {
	"status": Vector2(6, 49), "equip": Vector2(598, 52), "items": Vector2(598, 254),
	"bank": Vector2(247, 70), "skills": Vector2(250, 52), "hotbar": Vector2(322, 492),
}

# Cores da moldura clara.
const BODY := Color("eef1f7")
const BORDER := Color("52628a")
const TITLE_TOP := Color("d3def3")
const TITLE_BOTTOM := Color("8aa0cb")
const INK := Color("1c2540")
const MUTED := Color("55627c")
const CELL_FILL := Color("dde3ee")
const CELL_EDGE := Color("9aa7c2")
const HOVER := Color("ffefb0")
const RARITY := {"Comum": Color("7d8799"), "Incomum": Color("2c8f49"), "Raro": Color("2563c9"), "Epico": Color("8236c4"), "Lendario": Color("c9740a")}
const EQUIP_SLOTS := ["weapon", "offhand", "armor"]
const EQUIP_LABELS := ["Arma", "Secundário", "Armadura"]
const SINO_SETS := {
	"Guerreiro": ["Lamina do Sino Partido", "Escudo do Sino Partido", "Armadura do Sino Partido"],
	"Arqueiro": ["Arco do Sino Partido", "Aljava do Sino Partido", "Colete do Sino Partido"],
	"Mago": ["Cajado do Sino Partido", "Orbe do Sino Partido", "Manto do Sino Partido"],
}

var save_path := "user://janelas.cfg"
var positions := DEFAULTS.duplicate()
var equip_open := false
var skills_open := false
var status_min := false
var status_buttons := true
var panel_order: Array = ["skills", "equip", "items", "bank"]
var hits: Array = []
var drag := ""
var drag_offset := Vector2.ZERO
var mouse := Vector2(-999, -999)
var _inventory_was_open := false

func load_layout() -> void:
	var config := ConfigFile.new()
	if save_path == "" or config.load(save_path) != OK:
		return
	var minimized = config.get_value("janelas", "status_min", false)
	status_min = minimized if minimized is bool else false
	for id in DEFAULTS:
		var saved = config.get_value("janelas", id, DEFAULTS[id])
		if saved is Vector2 and saved.is_finite():
			positions[id] = _clamped(id, saved)

func save_layout() -> void:
	if save_path == "":
		return
	var config := ConfigFile.new()
	for id in positions:
		config.set_value("janelas", id, positions[id])
	config.set_value("janelas", "status_min", status_min)
	config.save(save_path)

func window_size(id: String) -> Vector2:
	if id == "status" and status_min:
		return Vector2(SIZES.status.x, STATUS_MIN_HEIGHT)
	if id == "status" and not status_buttons:
		return Vector2(SIZES.status.x, STATUS_PLAIN_HEIGHT)
	return SIZES[id]

func rect(id: String) -> Rect2:
	return Rect2(positions[id], window_size(id))

func _clamped(id: String, at: Vector2) -> Vector2:
	var size := window_size(id)
	return Vector2(clampf(at.x, 0.0, SCREEN.x - size.x), clampf(at.y, TOP, BOTTOM - size.y)).round()

# Onde a caixa de missões começa: abaixo da janela de informações, se esta estiver no canto.
func tracker_top() -> float:
	var r := rect("status")
	return r.end.y + 6.0 if r.position.x < 222.0 and r.position.y < 200.0 else 54.0

func close_all() -> void:
	equip_open = false
	skills_open = false

func begin_frame() -> void:
	hits.clear()

# ---------------------------------------------------------------- desenho

func _text(g, at: Vector2, content: String, color := INK, size := 11, width := -1.0, align := HORIZONTAL_ALIGNMENT_LEFT) -> void:
	g.draw_string(ThemeDB.fallback_font, at, content, align, width, size, color)

# Branco com contorno escuro: lê-se sobre qualquer ícone.
func _number(g, at: Vector2, content: String, size := 11, width := -1.0, align := HORIZONTAL_ALIGNMENT_LEFT, color := Color.WHITE) -> void:
	g.draw_string_outline(ThemeDB.fallback_font, at, content, align, width, size, 4, Color("141c33"))
	_text(g, at, content, color, size, width, align)

func _gradient(g, r: Rect2, top: Color, bottom: Color) -> void:
	g.draw_polygon(PackedVector2Array([r.position, Vector2(r.end.x, r.position.y), r.end, Vector2(r.position.x, r.end.y)]),
		PackedColorArray([top, top, bottom, bottom]))

func _hit(win: String, r: Rect2, kind: String, data: Dictionary = {}) -> void:
	var entry := data.duplicate()
	entry["win"] = win
	entry["rect"] = r
	entry["kind"] = kind
	hits.append(entry)

func _button(g, win: String, r: Rect2, label: String, kind: String, data: Dictionary = {}, active := false, size := 10) -> void:
	var over := r.has_point(mouse)
	_gradient(g, r, HOVER if over else (Color("b9c9ea") if active else Color("fbfcfe")), Color("f0d989") if over else (Color("93a9d6") if active else Color("c6cfe2")))
	g.draw_rect(r, BORDER, false, 1.0)
	_text(g, r.position + Vector2(2, r.size.y - (r.size.y - size) * 0.5 - 1), label, INK, size, r.size.x - 4, HORIZONTAL_ALIGNMENT_CENTER)
	_hit(win, r, kind, data)

func _window(g, id: String, title: String, button := "close") -> Rect2:
	var r := rect(id)
	g.draw_rect(Rect2(r.position + Vector2(3, 3), r.size), Color(0, 0, 0, 0.32))
	g.draw_rect(r, BODY)
	_hit(id, r, "body")
	var bar := Rect2(r.position, Vector2(r.size.x, TITLE_H))
	_gradient(g, bar, TITLE_TOP, TITLE_BOTTOM)
	g.draw_line(Vector2(r.position.x, bar.end.y), Vector2(r.end.x, bar.end.y), BORDER, 1.0)
	_hit(id, bar, "title")
	g.draw_circle(r.position + Vector2(10, 10), 4.0, Color("f4b53f"))
	g.draw_arc(r.position + Vector2(10, 10), 4.0, 0.0, TAU, 16, BORDER, 1.0)
	_text(g, r.position + Vector2(19, 14), title, INK, 12, r.size.x - 40)
	g.draw_rect(r, BORDER, false, 1.5)
	if button != "":
		_button(g, id, Rect2(Vector2(r.end.x - 18, r.position.y + 3), Vector2(14, 14)), "x" if button == "close" else ("+" if status_min else "-"), button, {}, false, 11)
	return r

func _gauge(g, r: Rect2, value: float, color: Color) -> void:
	g.draw_rect(r, Color("c3cbdc"))
	var width := (r.size.x - 2.0) * clampf(value, 0.0, 1.0)
	if width > 0.0:
		_gradient(g, Rect2(r.position + Vector2.ONE, Vector2(width, r.size.y - 2.0)), color.lightened(0.35), color.darkened(0.1))
	g.draw_rect(r, BORDER, false, 1.0)

func _ratio(g, key: String, max_key: String, fallback := 1.0) -> float:
	return float(g.profile.get(key, 0)) / maxf(1.0, float(g.profile.get(max_key, fallback)))

func _hp_color(ratio: float) -> Color:
	return Color("d9443f") if ratio < 0.25 else Color("37b04a")

func draw_status(g, with_buttons := true) -> void:
	var p: Dictionary = g.profile
	if status_buttons != with_buttons:
		status_buttons = with_buttons
		positions.status = _clamped("status", positions.status)
	var r := _window(g, "status", "Informações básicas", "minimize")
	var at := r.position
	var hp_ratio := _ratio(g, "hp", "max_hp")
	var sp_ratio := _ratio(g, "mana", "max_mana", 100.0)
	var xp_ratio := _ratio(g, "xp", "xp_next", 100.0)
	var level := str(p.get("level", 1))
	if status_min:
		_text(g, at + Vector2(8, 34), "%s · Nv %s" % [str(p.get("name", "")), level], INK, 11, 216)
		_text(g, at + Vector2(8, 49), "HP %d/%d   SP %d/%d" % [int(p.get("hp", 0)), int(p.get("max_hp", 1)), int(p.get("mana", 100)), int(p.get("max_mana", 100))], MUTED, 11, 216)
		return
	_text(g, at + Vector2(8, 35), str(p.get("name", "")), INK, 13, 216)
	_text(g, at + Vector2(8, 49), "%s · Nível base %s" % [str(p.get("combat_class", "Guerreiro")), level], MUTED, 11, 216)
	var rows := [["HP", hp_ratio, _hp_color(hp_ratio), "%d / %d" % [int(p.get("hp", 0)), int(p.get("max_hp", 1))]],
		["SP", sp_ratio, Color("3b7be0"), "%d / %d" % [int(p.get("mana", 100)), int(p.get("max_mana", 100))]]]
	for i in rows.size():
		var y := 56.0 + i * 21.0
		_text(g, at + Vector2(8, y + 9), rows[i][0], INK, 11)
		_gauge(g, Rect2(at + Vector2(28, y), Vector2(196, 9)), rows[i][1], rows[i][2])
		_text(g, at + Vector2(28, y + 19), rows[i][3], INK, 10, 196, HORIZONTAL_ALIGNMENT_CENTER)
	_text(g, at + Vector2(8, 105), "XP", INK, 11)
	_gauge(g, Rect2(at + Vector2(28, 99), Vector2(152, 6)), xp_ratio, Color("e8a21c"))
	_text(g, at + Vector2(184, 106), "%.1f%%" % (clampf(xp_ratio, 0.0, 1.0) * 100.0), INK, 10, 42, HORIZONTAL_ALIGNMENT_RIGHT)
	_text(g, at + Vector2(8, 121), "Ouro: %s" % str(p.get("gold", 0)), INK, 11, 150)
	_text(g, at + Vector2(130, 121), "XP %d/%d" % [int(p.get("xp", 0)), int(p.get("xp_next", 100))], MUTED, 10, 96, HORIZONTAL_ALIGNMENT_RIGHT)
	if not with_buttons:
		return
	var buttons := [["Itens (I)", "items", g.show_inventory], ["Equip.", "equip", equip_open], ["Habil.", "skills", skills_open],
		["Missões (Q)", "quests", g.show_quests], ["Atrib. (O)", "attributes", g.show_attributes], ["Talentos (L)", "talents", g.show_skill_tree]]
	for i in buttons.size():
		var cell := Rect2(at + Vector2(6 + (i % 3) * 74, 129 + int(i / 3.0) * 20), Vector2(72, 17))
		_button(g, "status", cell, buttons[i][0], "open", {"target": buttons[i][1]}, buttons[i][2])

# HP e SP debaixo dos pés do próprio herói (coordenadas do mundo).
func draw_feet_bars(g, feet: Vector2) -> void:
	if g.profile.is_empty():
		return
	var hp_ratio := _ratio(g, "hp", "max_hp")
	var values := [[hp_ratio, _hp_color(hp_ratio)], [_ratio(g, "mana", "max_mana", 100.0), Color("3b7be0")]]
	for i in 2:
		var r := Rect2(feet + Vector2(-21, 13 + i * 5), Vector2(42, 5))
		g.draw_rect(r, Color("141c33"))
		g.draw_rect(Rect2(r.position + Vector2.ONE, Vector2(40 * clampf(values[i][0], 0.0, 1.0), 3)), values[i][1])

# A Cripta cobre o ecrã: HP e SP ficam numa faixa própria por cima da grelha.
func draw_crypt_vitals(g) -> void:
	var values := [["HP", "hp", "max_hp", _hp_color(_ratio(g, "hp", "max_hp"))], ["SP", "mana", "max_mana", Color("3b7be0")]]
	for i in 2:
		var r := Rect2(228 + i * 256, 129, 248, 13)
		g.draw_rect(r, Color("1b232d"))
		var ratio := _ratio(g, values[i][1], values[i][2], 100.0)
		g.draw_rect(Rect2(r.position, Vector2(r.size.x * clampf(ratio, 0.0, 1.0), r.size.y)), values[i][3])
		g.draw_rect(r, Color("b79b64"), false, 1.0)
		_text(g, r.position + Vector2(0, 11), "%s %d / %d" % [values[i][0], int(g.profile.get(values[i][1], 0)), int(g.profile.get(values[i][2], 100))], Color.WHITE, 11, r.size.x, HORIZONTAL_ALIGNMENT_CENTER)

func _skill_keys() -> Array:
	return ["1", "2", "3", "5"]

func skill_id(g, key: String) -> String:
	var cls := str(g.profile.get("combat_class", "Guerreiro"))
	var table := {
		"Guerreiro": {"2": "corte_heroico", "3": "giro", "5": "brado"},
		"Mago": {"2": "explosao_arcana", "3": "raio_gelido", "5": "nova_arcana"},
		"Arqueiro": {"2": "flecha_precisa", "3": "chuva_flechas", "5": "disparo_mortal"},
	}
	if key == "4":
		return "especializacao"
	return str(table.get(cls, table.Guerreiro).get(key, "arcano"))

func _skill_info(g, key: String) -> Dictionary:
	var entry: Dictionary = g._book_entry(int(key))
	var names := {"1": "Golpe Arcano", "2": {"Mago": "Explosao Arcana", "Arqueiro": "Flecha Precisa"}.get(str(g.profile.get("combat_class", "")), "Corte Heroico")}
	var label := str(entry.get("label", names.get(key, g._skill_label(int(key)))))
	var left: float = {"1": g.skill_cooldown_left, "2": g.class_skill_cooldown_left, "3": g.extra_cd[3], "5": g.extra_cd[5]}[key]
	return {"label": label, "sp": int(entry.get("mana", 0)), "cd": float(entry.get("cd", 4.5 if key in ["2", "5"] else 3.0)), "left": left}

# A arte é 24x24; amplia-se sem suavizar e o motor reduz para o quadrado.
var _icons: Dictionary = {}
func _draw_skill_icon(g, id: String, r: Rect2) -> void:
	if not _icons.has(id):
		var image := SkillIcons.texture(id).get_image()
		image.resize(96, 96, Image.INTERPOLATE_NEAREST)
		_icons[id] = ImageTexture.create_from_image(image)
	g.draw_texture_rect(_icons[id], r, false)

func _cooldown(g, r: Rect2, info: Dictionary) -> void:
	if info.left <= 0.0:
		return
	var part := clampf(info.left / maxf(0.1, info.cd), 0.0, 1.0)
	g.draw_rect(Rect2(r.position, Vector2(r.size.x, r.size.y * part)), Color(0.05, 0.07, 0.16, 0.72))
	_number(g, r.position + Vector2(0, r.size.y * 0.5 + 5), "%.1f" % info.left, 13, r.size.x, HORIZONTAL_ALIGNMENT_CENTER)

func draw_hotbar(g) -> void:
	var r := rect("hotbar")
	g.draw_rect(Rect2(r.position + Vector2(3, 3), r.size), Color(0, 0, 0, 0.32))
	g.draw_rect(r, BODY)
	g.draw_rect(r, BORDER, false, 1.5)
	_hit("hotbar", r, "body")
	var grip := Rect2(r.position, Vector2(14, r.size.y))
	_gradient(g, grip, TITLE_TOP, TITLE_BOTTOM)
	for i in 4:
		g.draw_circle(grip.position + Vector2(7, 11 + i * 7), 1.5, BORDER)
	_hit("hotbar", grip, "title")
	for i in HOTBAR_KEYS.size():
		var key: String = HOTBAR_KEYS[i]
		var cell := Rect2(r.position + Vector2(16 + i * CELL, 4), Vector2(34, 34))
		g.draw_rect(cell, HOVER if cell.has_point(mouse) else CELL_FILL)
		g.draw_rect(cell, CELL_EDGE, false, 1.0)
		var icon := cell.grow(-2)
		var tip := ""
		if key == "H" or key == "J":
			var item := "Pocao pequena" if key == "H" else "Pocao de mana"
			var amount := int(g.profile.get("inventory", {}).get(item, 0))
			g._draw_item_icon(item, icon)
			if amount <= 0:
				g.draw_rect(icon, Color(0.85, 0.87, 0.92, 0.72))
			_number(g, cell.position + Vector2(0, 32), str(amount), 10, 32, HORIZONTAL_ALIGNMENT_RIGHT)
			tip = "%s x%d" % [item, amount]
		elif key == "4":
			var advanced := str(g.profile.get("advanced", ""))
			if advanced != "":
				_draw_skill_icon(g, "especializacao", icon)
				g.draw_rect(icon, Color(0.85, 0.87, 0.92, 0.55))
				tip = advanced + " · só na Cripta"
			else:
				tip = "Especialização (só na Cripta)"
		else:
			var info := _skill_info(g, key)
			_draw_skill_icon(g, skill_id(g, key), icon)
			_cooldown(g, icon, info)
			tip = "%s · SP %d" % [info.label, info.sp]
		g.draw_rect(Rect2(cell.position, Vector2(10, 11)), Color(1, 1, 1, 0.9))
		_text(g, cell.position + Vector2(2, 9), key, INK, 9)
		_hit("hotbar", cell, "hotbar", {"key": key, "tip": tip})

const SKILL_TEXT := {
	"arcano": "Golpe mágico no inimigo mais próximo.",
	"corte_heroico": "Até 3 inimigos; atordoa 1,3 s.",
	"explosao_arcana": "Até 6 inimigos, com queimadura.",
	"flecha_precisa": "Flecha certeira; abranda o alvo.",
	"giro": "Atinge até 5 inimigos à tua volta.",
	"brado": "Cura 15% da vida e +25% de dano por 6 s.",
	"raio_gelido": "Dano e lentidão no alvo por 3,5 s.",
	"nova_arcana": "Atinge até 6 inimigos à tua volta.",
	"chuva_flechas": "Atinge até 4 inimigos à volta do alvo.",
	"disparo_mortal": "+35% em alvos com 30% de vida ou menos.",
}

func draw_skills(g) -> void:
	var r := _window(g, "skills", "Habilidades")
	var keys := _skill_keys()
	for i in keys.size():
		var key: String = keys[i]
		var info := _skill_info(g, key)
		var row := Rect2(r.position + Vector2(6, 26 + i * 48), Vector2(r.size.x - 12, 46))
		g.draw_rect(row, HOVER if row.has_point(mouse) else Color("ffffff"))
		g.draw_rect(row, CELL_EDGE, false, 1.0)
		var icon := Rect2(row.position + Vector2(5, 6), Vector2(34, 34))
		_draw_skill_icon(g, skill_id(g, key), icon)
		_cooldown(g, icon, info)
		_text(g, row.position + Vector2(46, 15), info.label, INK, 12, 180)
		_text(g, row.position + Vector2(row.size.x - 46, 15), "Tecla " + key, MUTED, 10, 42, HORIZONTAL_ALIGNMENT_RIGHT)
		_text(g, row.position + Vector2(46, 28), "SP %d · recarga %.1f s" % [info.sp, info.cd], MUTED, 10, 260)
		_text(g, row.position + Vector2(46, 40), str(SKILL_TEXT.get(skill_id(g, key), "")), INK, 10, row.size.x - 50)
		_hit("skills", row, "hotbar", {"key": key})
	_text(g, r.position + Vector2(8, r.size.y - 7), "Clica para usar. Recarga e SP vêm do servidor.", MUTED, 9, r.size.x - 16)

func _cell(g, win: String, r: Rect2, entry: Dictionary, kind: String, data: Dictionary = {}) -> void:
	var item := str(entry.get("name", ""))
	var over := r.has_point(mouse)
	g.draw_rect(r.grow(-1), HOVER if over and item != "" else CELL_FILL)
	g.draw_line(r.position + Vector2(1, 1), Vector2(r.end.x - 1, r.position.y + 1), CELL_EDGE, 1.0)
	g.draw_line(r.position + Vector2(1, 1), Vector2(r.position.x + 1, r.end.y - 1), CELL_EDGE, 1.0)
	g.draw_line(Vector2(r.position.x + 1, r.end.y - 1), r.end - Vector2(1, 1), Color.WHITE, 1.0)
	g.draw_line(Vector2(r.end.x - 1, r.position.y + 1), r.end - Vector2(1, 1), Color.WHITE, 1.0)
	if item == "":
		return
	g._draw_item_icon(item, Rect2(r.position + Vector2(2, 2), r.size - Vector2(4, 4)))
	var rarity := str(g.EQUIPMENT_RARITY.get(item, ""))
	if RARITY.has(rarity):
		g.draw_rect(r.grow(-1.5), RARITY[rarity], false, 1.5)
	var level := int(entry.get("level", 0))
	if level > 0:
		_number(g, r.position + Vector2(3, 12), "+%d" % level, 10, -1.0, HORIZONTAL_ALIGNMENT_LEFT, Color("ffd66b"))
	if str(entry.get("enchant", "")) != "":
		var gem := r.position + Vector2(r.size.x - 7, 7)
		g.draw_circle(gem, 3.5, Color.WHITE)
		g.draw_circle(gem, 2.5, Color("9b3fe0"))
	var amount := int(entry.get("amount", 1))
	if amount > 1 or str(entry.get("id", "")) == "" and bool(data.get("count", false)):
		var label := str(amount)
		_number(g, r.position + Vector2(0, r.size.y - 4), label, 11, r.size.x - 3, HORIZONTAL_ALIGNMENT_RIGHT)
	var extra := data.duplicate()
	extra["item"] = item
	extra["gear_id"] = str(entry.get("id", ""))
	extra["level"] = level
	extra["enchant"] = str(entry.get("enchant", ""))
	extra["amount"] = amount
	_hit(win, r, kind, extra)

func _action_for(item: String, gear_id: String) -> String:
	if gear_id != "":
		return "equip"
	if item in ["Pocao pequena", "Pocao media", "Pocao completa"]:
		return "use"
	if item == "Pocao de mana":
		return "use_mana"
	if item in ["Machado de lenhador", "Picareta de mineiro", "Kit de herbalista", "Machado de aco", "Picareta de aco", "Kit botanico"]:
		return "equip_tool"
	return "inspect"

func draw_items(g) -> void:
	var r := _window(g, "items", "Itens")
	var at := r.position
	var tabs := ["Todos", "Equip.", "Etc.", "Uso", "Missão"]
	for i in tabs.size():
		_button(g, "items", Rect2(at + Vector2(5, 26 + i * 36), Vector2(42, 34)), tabs[i], "tab", {"index": i}, i == g.inventory_category_index)
	var entries: Array = g._inventory_visible_entries(g._inventory_entries())
	var pages := maxi(1, int(ceili(float(entries.size()) / ITEMS_PER_PAGE)))
	g.inventory_page = clampi(g.inventory_page, 0, pages - 1)
	var origin := at + Vector2(51, 26)
	for i in ITEMS_PER_PAGE:
		var cell := Rect2(origin + Vector2((i % ITEM_COLUMNS) * CELL, int(i / float(ITEM_COLUMNS)) * CELL), Vector2(CELL, CELL))
		var index: int = g.inventory_page * ITEMS_PER_PAGE + i
		var entry: Dictionary = entries[index] if index < entries.size() else {}
		var action := _action_for(str(entry.get("name", "")), str(entry.get("id", "")))
		_cell(g, "items", cell, entry, "item", {"action": action, "count": true})
	_scrollbar(g, "items", Rect2(at + Vector2(341, 26), Vector2(11, 180)), g.inventory_page, pages)
	if entries.is_empty():
		_text(g, origin + Vector2(0, 92), "Nenhum item corresponde aos filtros.", MUTED, 11, 288, HORIZONTAL_ALIGNMENT_CENTER)
	var y := 210.0
	_button(g, "items", Rect2(at + Vector2(5, y), Vector2(96, 18)), "Rar.: " + g.INVENTORY_RARITIES[g.inventory_rarity_index], "rarity", {}, false, 9)
	_button(g, "items", Rect2(at + Vector2(104, y), Vector2(96, 18)), "Ord.: " + g.INVENTORY_SORTS[g.inventory_sort_index], "sort", {}, false, 9)
	var search := Rect2(at + Vector2(203, y), Vector2(148, 18))
	g.draw_rect(search, Color.WHITE)
	g.draw_rect(search, Color("2563c9") if g.inventory_search_active else CELL_EDGE, false, 1.0)
	var query: String = g.inventory_search + ("_" if g.inventory_search_active else "")
	_text(g, search.position + Vector2(5, 13), query if query != "" else "Buscar...", INK if query != "" else MUTED, 10, 138)
	_hit("items", search, "search")
	_text(g, at + Vector2(7, 243), "Esq.: usar/equipar · Dir.: vender · Shift+clique: soltar", MUTED, 9, 342)
	_text(g, at + Vector2(7, 256), "Página %d/%d · roda do rato" % [g.inventory_page + 1, pages], MUTED, 9, 342)

func _scrollbar(g, win: String, track: Rect2, page: int, pages: int) -> void:
	g.draw_rect(track, Color("cbd3e4"))
	g.draw_rect(track, CELL_EDGE, false, 1.0)
	var up := Rect2(track.position, Vector2(track.size.x, 12))
	var down := Rect2(Vector2(track.position.x, track.end.y - 12), Vector2(track.size.x, 12))
	_button(g, win, up, "^", "page", {"step": -1}, false, 9)
	_button(g, win, down, "v", "page", {"step": 1}, false, 9)
	var room := track.size.y - 24.0
	g.draw_rect(Rect2(track.position + Vector2(1, 12 + room * page / pages), Vector2(track.size.x - 2, room / pages)), TITLE_BOTTOM)

func draw_equip(g) -> void:
	var r := _window(g, "equip", "Equipamento")
	var at := r.position
	var equipment: Dictionary = g.profile.get("equipment", {})
	var gears: Dictionary = g.profile.get("gear_equipped", {})
	var portrait := Rect2(at + Vector2(132, 26), Vector2(92, 112))
	g.draw_rect(portrait, Color("ffffff"))
	g.draw_rect(portrait, CELL_EDGE, false, 1.0)
	g.draw_circle(portrait.position + Vector2(46, 98), 24.0, Color("e1e6f1"))
	g._draw_equipped_hero(portrait.position + Vector2(46, 100), "down", false, 0.0, Vector2(74, 88), 0.0, Vector2.ZERO, g.profile)
	g.draw_set_transform(Vector2.ZERO)
	var places := [Vector2(8, 34), Vector2(312, 34), Vector2(8, 92)]
	for i in 3:
		var slot: String = EQUIP_SLOTS[i]
		var worn := str(equipment.get(slot, ""))
		if worn == "<null>" or worn == "Nao equipado":
			worn = ""
		var gear: Dictionary = gears.get(slot, {}) if gears.get(slot) is Dictionary else {}
		var cell := Rect2(at + places[i], Vector2(CELL, CELL))
		_cell(g, "equip", cell, {"name": worn, "level": int(gear.get("level", 0)), "enchant": str(gear.get("enchant", ""))}, "equipped", {"action": "unequip"})
		var right := i == 1
		var label_at := cell.position + (Vector2(-84, 12) if right else Vector2(42, 12))
		var align := HORIZONTAL_ALIGNMENT_RIGHT if right else HORIZONTAL_ALIGNMENT_LEFT
		_text(g, label_at, EQUIP_LABELS[i], MUTED, 9, 78, align)
		g.draw_multiline_string(ThemeDB.fallback_font, label_at + Vector2(0, 13), worn if worn != "" else "Vazio", align, 78, 10, 3, INK if worn != "" else MUTED)
	var tool := str(g.profile.get("subclass_tool", ""))
	if tool == "<null>":
		tool = ""
	var tool_cell := Rect2(at + Vector2(312, 92), Vector2(CELL, CELL))
	_cell(g, "equip", tool_cell, {"name": tool}, "equipped", {"action": "unequip_tool"})
	_text(g, tool_cell.position + Vector2(-84, 12), "Subclasse", MUTED, 9, 78, HORIZONTAL_ALIGNMENT_RIGHT)
	g.draw_multiline_string(ThemeDB.fallback_font, tool_cell.position + Vector2(-84, 25), tool if tool != "" else "Nenhuma", HORIZONTAL_ALIGNMENT_RIGHT, 78, 10, 3, INK if tool != "" else MUTED)
	var pieces: Array = SINO_SETS.get(str(g.profile.get("combat_class", "Guerreiro")), SINO_SETS.Guerreiro)
	var count := 0
	for slot in EQUIP_SLOTS:
		if str(equipment.get(slot, "")) in pieces:
			count += 1
	var status := "Conjunto do Sino: %d/3" % count
	status += "  +8 DEF  +12 ATQ" if count >= 3 else ("  +8 DEF" if count >= 2 else "  (2 peças: +8 DEF · 3: +12 ATQ)")
	_text(g, at + Vector2(8, 155), status, Color("2563c9") if count >= 2 else MUTED, 10, 340, HORIZONTAL_ALIGNMENT_CENTER)
	_text(g, at + Vector2(8, 171), "ATQ %s    DEF %s" % [str(g.profile.get("attack", "-")), str(g.profile.get("defense", "-"))], INK, 11, 340, HORIZONTAL_ALIGNMENT_CENTER)
	_text(g, at + Vector2(8, 188), "Clica numa peça para a retirar.", MUTED, 9, 340, HORIZONTAL_ALIGNMENT_CENTER)

# Conteúdo do armazém: [mochila, baú], cada entrada {name, amount, id, level, enchant}.
func bank_sides(g) -> Array:
	var sides: Array = [[], []]
	var sources := [["inventory", "gear_bag"], ["bank_items", "bank_gear"]]
	for side in 2:
		var stacks: Dictionary = g.profile.get(sources[side][0], {})
		for item in stacks:
			var loose: int = g._loose_amount(str(item), int(stacks[item]), g.profile.get(sources[side][1], []))
			if not g.EQUIPMENT_RARITY.has(str(item)) and loose > 0 and not (side == 0 and str(item) == "Selo das Ruinas"):
				sides[side].append({"name": str(item), "amount": loose, "id": ""})
		for gear in g.profile.get(sources[side][1], []):
			if gear is Dictionary:
				sides[side].append({"name": str(gear.get("name", "")), "amount": 1, "id": str(gear.get("id", "")), "level": int(gear.get("level", 0)), "enchant": str(gear.get("enchant", ""))})
		sides[side].sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return str(a["name"]) < str(b["name"]))
	return sides

func bank_pages(g) -> int:
	var sides := bank_sides(g)
	return maxi(1, int(ceili(float(maxi(sides[0].size(), sides[1].size())) / BANK_PER_PAGE)))

func draw_bank(g) -> void:
	var r := _window(g, "bank", "Armazém pessoal")
	var at := r.position
	var line := "Guardiã: Guarda um item e recebe 75 ouro e 2 pocoes."
	if bool(g.profile.get("bank_intro_done", false)):
		var supply: Dictionary = g.profile.get("bank_supply_progress", {})
		line = "Reserva: Madeira %d/5 | Rocha %d/3. Premio: 180 ouro + 120 XP." % [int(supply.get("Fragmento de madeira", 0)), int(supply.get("Fragmento de rocha", 0))]
		if bool(g.profile.get("bank_supply_done", false)):
			line = "Guardiã: Reserva de Valedouro concluida. Obrigada!"
	_text(g, at + Vector2(10, 35), line, Color("2563c9"), 10, r.size.x - 20)
	var sides := bank_sides(g)
	var pages := bank_pages(g)
	g.bank_page = clampi(g.bank_page, 0, pages - 1)
	for side in 2:
		var origin := at + Vector2(10 + side * 230, 56)
		_text(g, origin + Vector2(0, -6), "Mochila (clica: guardar 1)" if side == 0 else "Baú (clica: retirar 1)", INK, 11, 216)
		for i in BANK_PER_PAGE:
			var cell := Rect2(origin + Vector2((i % BANK_COLUMNS) * CELL, int(i / float(BANK_COLUMNS)) * CELL), Vector2(CELL, CELL))
			var index: int = g.bank_page * BANK_PER_PAGE + i
			var entry: Dictionary = sides[side][index] if index < sides[side].size() else {}
			_cell(g, "bank", cell, entry, "bank", {"direction": "deposit" if side == 0 else "withdraw", "count": true})
	_scrollbar(g, "bank", Rect2(at + Vector2(228, 56), Vector2(10, 216)), g.bank_page, pages)
	_text(g, at + Vector2(10, 293), "Página %d/%d · roda do rato ou setas · B: fechar" % [g.bank_page + 1, pages], MUTED, 10, 440)
	_text(g, at + Vector2(10, 306), "Passa o rato sobre um quadrado para ver o nome.", MUTED, 9, 440)

func _visible_panel(g, id: String) -> bool:
	match id:
		"items": return g.show_inventory
		"equip": return equip_open
		"bank": return g.show_bank
		"skills": return skills_open
	return false

# Janelas que ficam por cima dos painéis do jogo, na ordem em que foram tocadas.
func draw_panels(g) -> void:
	if g.show_inventory != _inventory_was_open:
		_inventory_was_open = g.show_inventory
		equip_open = g.show_inventory
		if not g.show_inventory:
			g.inventory_search_active = false
	if g.dungeon_active:
		return
	for id in panel_order:
		if not _visible_panel(g, id):
			continue
		match id:
			"items": draw_items(g)
			"equip": draw_equip(g)
			"bank": draw_bank(g)
			"skills": draw_skills(g)

func _stats_line(g, item: String) -> String:
	var data: Dictionary = g.EQUIPMENT_COMPARE.get(item, {})
	if data.is_empty():
		for row in g.SHOP_STOCK:
			if row[0] == item:
				data = {"attack": row[2], "defense": row[3]}
	if data.is_empty():
		return ""
	if int(data.get("attack", 0)) > 0:
		return "+%d ATQ" % int(data.attack)
	return "+%d DEF" % int(data.get("defense", 0))

func _tip_box(g, lines: Array, colors: Array) -> void:
	var width := 0.0
	for line in lines:
		width = maxf(width, ThemeDB.fallback_font.get_string_size(line, HORIZONTAL_ALIGNMENT_LEFT, -1, 11).x)
	var size := Vector2(minf(width + 14, 430), lines.size() * 15 + 8)
	var at := mouse + Vector2(14, 16)
	if at.x + size.x > SCREEN.x - 4:
		at.x = mouse.x - size.x - 8
	if at.y + size.y > SCREEN.y - 4:
		at.y = mouse.y - size.y - 8
	g.draw_rect(Rect2(at, size), Color("fffef4"))
	g.draw_rect(Rect2(at, size), BORDER, false, 1.0)
	for i in lines.size():
		_text(g, at + Vector2(7, 16 + i * 15), lines[i], colors[i], 11, size.x - 14)

# Canto da comparação: ao lado da janela, para não a tapar; se não couber, ao lado do rato.
func _beside(win: String, size: Vector2) -> Vector2:
	var window := rect(win)
	var x := window.position.x - size.x - 6.0
	if x < 4.0:
		x = window.end.x + 6.0
	if x + size.x > SCREEN.x - 4.0:
		# Janela a meio do ecrã: fica de um lado do rato, nunca por cima dele.
		x = mouse.x - size.x - 18.0
		if x < 4.0:
			x = minf(mouse.x + 18.0, SCREEN.x - size.x - 4.0)
	return Vector2(x, clampf(mouse.y - size.y * 0.5, TOP + 3.0, BOTTOM - size.y - 2.0)).round()

func draw_tooltip(g) -> void:
	if drag != "" or _blocked(g):
		return
	var hit := find(mouse)
	if hit.is_empty() or covered(g, str(hit.win), mouse):
		return
	if str(hit.kind) == "hotbar" and str(hit.get("tip", "")) != "":
		_tip_box(g, [hit.tip], [INK])
		return
	if str(hit.kind) not in ["item", "equipped", "bank"]:
		return
	var item := str(hit.item)
	if str(hit.kind) == "item":
		if str(hit.gear_id) != "" and g.EQUIPMENT_COMPARE.has(item):
			g._draw_individual_gear_comparison(str(hit.gear_id), _beside(str(hit.win), Vector2(447, 174)))
			return
		if g._draw_equipment_comparison(item, _beside(str(hit.win), Vector2(447, 134))):
			return
	var title := item
	if int(hit.get("level", 0)) > 0:
		title += " +%d" % int(hit.level)
	if str(hit.get("enchant", "")) != "":
		title += " (%s)" % hit.enchant
	if int(hit.get("amount", 1)) > 1:
		title += " x%d" % int(hit.amount)
	var lines := [title]
	var colors := [RARITY.get(str(g.EQUIPMENT_RARITY.get(item, "")), INK)]
	var description: String = g._item_description(item)
	if description == item or description == "":
		description = _stats_line(g, item)
	if description != "":
		lines.append(description)
		colors.append(MUTED)
	_tip_box(g, lines, colors)

# ---------------------------------------------------------------- rato

# O último desenhado está por cima.
func find(point: Vector2) -> Dictionary:
	for i in range(hits.size() - 1, -1, -1):
		if hits[i].rect.has_point(point):
			return hits[i]
	return {}

# Caixas que pedem resposta: enquanto abertas, o rato é delas.
func _blocked(g) -> bool:
	return g.name_input.visible or g.class_picker.visible or g.gender_picker.visible or g.saved_hero_picker.visible \
		or g.sell_confirm_open

# Um painel do jogo desenhado por cima só tira o clique na área que ocupa.
# Diário e diálogo ficam acima de todas as janelas; os outros, só acima de informações e atalhos.
func covered(g, id: String, point: Vector2) -> bool:
	var panels: Array = []
	if g.show_quests:
		panels.append(Rect2(155, 55, 650, 465))
	if g.show_dialog:
		panels.append(Rect2(205, 382, 550, 147) if g.smith_dialog else Rect2(205, 405, 550, 124))
	if id in ["status", "hotbar"]:
		for entry in [[g.show_shop, Rect2(16, 62, 435, 520)], [g.show_attributes, Rect2(265, 90, 430, 435)],
				[g.show_classes, Rect2(265, 95, 430, 285)], [g.show_skill_tree, Rect2(265, 95, 430, 425)],
				[g.show_professions, Rect2(530, 68, 395, 318)], [g.crypt_victory_time > 0.0, Rect2(178, 162, 604, 240)]]:
			if entry[0]:
				panels.append(entry[1])
	for panel in panels:
		if panel.has_point(point):
			return true
	return false

func _raise(id: String) -> void:
	if id in panel_order:
		panel_order.erase(id)
		panel_order.append(id)

func _end_drag() -> void:
	drag = ""
	save_layout()

func handle(g, event: InputEvent) -> bool:
	if event is InputEventMouseMotion:
		mouse = event.position
		if drag == "":
			return false
		if not event.button_mask & MOUSE_BUTTON_MASK_LEFT:
			_end_drag()
			return false
		positions[drag] = _clamped(drag, event.position - drag_offset)
		g.queue_redraw()
		return true
	if not event is InputEventMouseButton:
		return false
	if not event.pressed:
		if event.button_index == MOUSE_BUTTON_LEFT and drag != "":
			_end_drag()
			return true
		return false
	mouse = event.position
	if _blocked(g):
		return false
	var hit := find(event.position)
	if g.inventory_search_active and str(hit.get("kind", "")) != "search" and event.button_index in [MOUSE_BUTTON_LEFT, MOUSE_BUTTON_RIGHT]:
		g.inventory_search_active = false
	if hit.is_empty() or covered(g, str(hit.win), event.position):
		return false
	var win := str(hit.win)
	_raise(win)
	if event.button_index == MOUSE_BUTTON_WHEEL_UP or event.button_index == MOUSE_BUTTON_WHEEL_DOWN:
		_turn(g, win, -1 if event.button_index == MOUSE_BUTTON_WHEEL_UP else 1)
	elif event.button_index == MOUSE_BUTTON_RIGHT:
		g.click_attack_target_id = ""
		if str(hit.kind) == "item":
			g._ask_sell(str(hit.item), str(hit.gear_id))
		elif str(hit.kind) == "search":
			g.inventory_search = ""
			g.inventory_search_active = false
			g.inventory_page = 0
	elif event.button_index == MOUSE_BUTTON_LEFT:
		_click(g, hit, event)
	g.get_viewport().set_input_as_handled()
	g.queue_redraw()
	return true

func _turn(g, win: String, step: int) -> void:
	# O desenho volta a limitar a página ao número de páginas.
	if win == "items":
		g.inventory_page = maxi(0, g.inventory_page + step)
	elif win == "bank":
		g.bank_page = maxi(0, g.bank_page + step)

func _close(g, win: String) -> void:
	match win:
		"items": g.show_inventory = false
		"equip": equip_open = false
		"bank": g.show_bank = false
		"skills": skills_open = false

func _open(g, target: String) -> void:
	match target:
		"items":
			g.show_inventory = not g.show_inventory
			g._play_feedback("panel")
		"equip": equip_open = not equip_open
		"skills": skills_open = not skills_open
		"quests": g.show_quests = not g.show_quests
		"attributes":
			g.show_attributes = not g.show_attributes
			if g.show_attributes:
				g.show_classes = false
				g.show_skill_tree = false
		"talents":
			g.show_skill_tree = not g.show_skill_tree
			g.show_classes = false
			g.show_attributes = false
	if target in ["items", "equip", "skills"]:
		_raise(target)

func _click(g, hit: Dictionary, event: InputEventMouseButton) -> void:
	var win := str(hit.win)
	match str(hit.kind):
		"title":
			drag = win
			drag_offset = event.position - positions[win]
		"close":
			_close(g, win)
		"minimize":
			status_min = not status_min
			positions.status = _clamped("status", positions.status)
			save_layout()
		"open":
			_open(g, str(hit.target))
		"tab":
			g.inventory_category_index = int(hit.index)
			g.inventory_page = 0
		"rarity":
			g.inventory_rarity_index = (g.inventory_rarity_index + 1) % g.INVENTORY_RARITIES.size()
			g.inventory_page = 0
		"sort":
			g.inventory_sort_index = (g.inventory_sort_index + 1) % g.INVENTORY_SORTS.size()
			g.inventory_page = 0
		"search":
			g.inventory_search_active = true
		"page":
			_turn(g, win, int(hit.step))
		"item":
			if event.shift_pressed:
				g._confirm_packet({"type": "drop", "item": hit.item, "gear_id": hit.gear_id}, "Soltar 1 × " + str(hit.item) + " no chão?\nQualquer jogador próximo poderá recolher.")
			elif str(hit.action) == "inspect":
				g.notice = g._item_description(str(hit.item))
			elif str(hit.action) == "use_mana":
				g._send_packet({"type": "use_mana_potion"})
			elif str(hit.action) == "equip":
				# O 2.º toque de um duplo clique cairia na peça que ocupou o quadrado.
				if not event.double_click:
					g._send_packet({"type": "equip", "item": hit.item, "gear_id": hit.gear_id})
			else:
				g._send_action(str(hit.action), str(hit.item))
		"equipped":
			if not event.double_click:
				g._send_action(str(hit.action), str(hit.item))
		"bank":
			g._send_packet({"type": "bank_transfer", "direction": hit.direction, "item": hit.item, "gear_id": hit.gear_id})
		"hotbar":
			if g.dungeon_active:
				return
			match str(hit.key):
				"1": g._hotbar_action(0)
				"2": g._hotbar_action(1)
				"3": g._hotbar_action(2)
				"5": g._hotbar_action(4)
				"H": g._send_action("use", "Pocao pequena")
				"J": g._send_packet({"type": "use_mana_potion"})

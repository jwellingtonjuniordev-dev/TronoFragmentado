# Galeria de encaixes: cada classe com equipamento, 4 direções × 4 quadros.
# Executar com janela (não headless): godot --path client --script res://../tests/equip_gallery.gd
# Grava REVIEW_DIR/encaixes.png (ou user://encaixes.png). GENDER=feminino troca para as heroínas (sufixo _f).
# GALLERY: encaixes (omissão), corpo, armaduras, conjuntos (todas as armaduras de Arqueiro e Mago, com e sem
# arma, orbe e aljava), guerreiro, armas (todos os arcos, cajados, aljavas e orbes; encantados; a atacar) e piloto (62x74).
extends SceneTree

class Studio:
	extends "res://scripts/main.gd"
	var gallery_mode := false
	var loadouts := []
	var swing := 0.0
	var armor_mode := false
	var pilot_mode := false
	var sheet_mode := false
	func _draw():
		if not gallery_mode:
			super._draw()
			return
		draw_set_transform(Vector2.ZERO)
		draw_rect(Rect2(0, 0, 1640, 4000), Color("2b3d33"))
		var font = ThemeDB.fallback_font
		if armor_mode:
			_draw_armor_sheet(font)
			return
		if sheet_mode:
			_draw_sheet(font)
			return
		if pilot_mode:
			_draw_game_size(font)
			return
		var dirs := ["down", "up", "left", "right"]
		for r in loadouts.size():
			var look: Dictionary = loadouts[r]
			draw_string(font, Vector2(6, 22 + r * 140), str(look.title), HORIZONTAL_ALIGNMENT_LEFT, -1, 13, Color("eac77e"))
			for d in 4:
				for f in 4:
					var col := d * 4 + f
					var x := 14 + col * 101
					var y := 28 + r * 140
					draw_rect(Rect2(x, y, 98, 114), Color("355246") if (d % 2 == 0) else Color("30493f"))
					var t := (f - 1) / 8.0 + 0.01
					_draw_equipped_hero(Vector2(x + 49, y + 113), dirs[d], f > 0, swing, Vector2(96, 112), t, Vector2.ZERO, look)

	# GALLERY=piloto: tamanho real do jogo (62x74), 16 células por conjunto; "swing" mostra o ataque.
	func _draw_game_size(font) -> void:
		draw_rect(Rect2(0, 0, 1640, 4000), Color("5f8f4a"))
		for r in loadouts.size():
			var look: Dictionary = loadouts[r]
			var y := 16 + r * 92
			draw_string(font, Vector2(6, y - 3), str(look.title), HORIZONTAL_ALIGNMENT_LEFT, -1, 11, Color.WHITE)
			for col in 16:
				var f := col % 4
				_draw_equipped_hero(Vector2(40 + col * 66, y + 74), ["down", "up", "left", "right"][col / 4], f > 0,
					0.21 if look.get("swing", false) else 0.0, Vector2(62, 74), (f - 1) / 8.0 + 0.01, Vector2.ZERO, look)

	# Dois conjuntos por linha; cada um parado e em marcha nas quatro direções.
	func _draw_sheet(font) -> void:
		draw_rect(Rect2(0, 0, 1640, 4000), Color("5f8f4a"))
		for i in loadouts.size():
			var look: Dictionary = loadouts[i]
			var x := 8 + (i % 2) * 816
			var y := 6 + (i / 2) * 134
			draw_string(font, Vector2(x, y + 11), str(look.title), HORIZONTAL_ALIGNMENT_LEFT, 800, 12, Color.WHITE)
			for col in 8:
				var step := col % 2
				_draw_equipped_hero(Vector2(x + 50 + col * 100, y + 128), ["down", "up", "left", "right"][col / 2], step > 0,
					0.21 if look.get("swing", false) else 0.0, Vector2(96, 112), (1 + (i + col / 2) % 3) / 8.0 + 0.01, Vector2.ZERO, look)

	func _draw_armor_sheet(font) -> void:
		# Cada armadura: ícone do inventário ao lado do corpo de frente, costas e perfil.
		for i in loadouts.size():
			var look: Dictionary = loadouts[i]
			var x := 8 + (i % 4) * 408
			var y := 4 + (i / 4) * 178
			draw_string(font, Vector2(x, y + 14), str(look.title), HORIZONTAL_ALIGNMENT_LEFT, 400, 12, Color("eac77e"))
			var icon: Texture2D = official_item_icons.get(look.equipment.armor)
			if icon:
				draw_texture_rect(icon, Rect2(x, y + 40, 84, 84), false)
			for d in 3:
				var px := x + 92 + d * 102
				draw_rect(Rect2(px, y + 20, 98, 152), Color("355246"))
				_draw_equipped_hero(Vector2(px + 49, y + 170), ["down", "up", "left"][d], false, 0.0, Vector2(124, 145), 0.0, Vector2.ZERO, look)

func _initialize():
	run.call_deferred()

func run():
	var g = Studio.new()
	var mode := OS.get_environment("GALLERY")
	var view := SubViewport.new()
	view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	view.canvas_item_default_texture_filter = root.canvas_item_default_texture_filter      # o mesmo filtro da janela do jogo
	view.snap_2d_transforms_to_pixel = root.snap_2d_transforms_to_pixel
	root.add_child(view)
	view.add_child(g)
	g.set_process(false)
	for child in g.get_children():
		if child is CanvasItem or child is CanvasLayer:
			child.hide()
	g.loadouts = [
		{"title": "Guerreiro · Espada de ferro + Escudo de madeira + Armadura de ferro", "combat_class": "Guerreiro",
			"equipment": {"weapon": "Espada de ferro", "offhand": "Escudo de madeira", "armor": "Armadura de ferro"}},
		{"title": "Guerreiro · conjunto do Sino Partido (placas)", "combat_class": "Guerreiro",
			"equipment": {"weapon": "Lamina do Sino Partido", "offhand": "Escudo do Sino Partido", "armor": "Armadura do Sino Partido"}},
		{"title": "Arqueiro · Arco do Aprendiz + Colete do Explorador", "combat_class": "Arqueiro",
			"equipment": {"weapon": "Arco do Aprendiz", "offhand": null, "armor": "Colete do Explorador"}},
		{"title": "Arqueiro · traje do Sino Partido + aljava", "combat_class": "Arqueiro",
			"equipment": {"weapon": "Arco do Sino Partido", "offhand": "Aljava do Sino Partido", "armor": "Colete do Sino Partido"}},
		{"title": "Mago · Cajado do Aprendiz + Veste do Aprendiz", "combat_class": "Mago",
			"equipment": {"weapon": "Cajado do Aprendiz", "offhand": "Orbe do Sino Partido", "armor": "Veste do Aprendiz"}},
	]
	if OS.get_environment("GALLERY") == "corpo":
		# Linhas que desenham o corpo base desarmado (a versão procedural do corpo está arquivada em _arquivo/arte_procedural_personagens/).
		# A Armadura de ferro do Guerreiro é um traje pintado completo: não usa o corpo base.
		g.loadouts = [
			{"title": "Corpo base desarmado (sem equipamento)", "combat_class": "Guerreiro", "equipment": {}},
			{"title": "Guerreiro · Espada de ferro + Escudo de madeira + Armadura de ferro (traje pintado)", "combat_class": "Guerreiro",
				"equipment": {"weapon": "Espada de ferro", "offhand": "Escudo de madeira", "armor": "Armadura de ferro"}},
			{"title": "Guerreiro · Espada de ferro + Escudo de madeira + Armadura de couro (corpo base)", "combat_class": "Guerreiro",
				"equipment": {"weapon": "Espada de ferro", "offhand": "Escudo de madeira", "armor": "Armadura de couro"}},
			{"title": "Arqueiro · Arco do Aprendiz + Colete do Explorador (corpo base)", "combat_class": "Arqueiro",
				"equipment": {"weapon": "Arco do Aprendiz", "offhand": null, "armor": "Colete do Explorador"}},
			{"title": "Mago · Cajado do Aprendiz + Orbe + Veste do Aprendiz (corpo base)", "combat_class": "Mago",
				"equipment": {"weapon": "Cajado do Aprendiz", "offhand": "Orbe do Sino Partido", "armor": "Veste do Aprendiz"}},
		]
	if OS.get_environment("GALLERY") == "armaduras":
		g.armor_mode = true
		var classes := {"Colete": "Arqueiro", "Veste": "Mago", "Manto": "Mago"}
		g.loadouts = []
		for item in g.official_item_icons:
			var name := str(item)
			if name.begins_with("Armadura") or name.begins_with("Coura") or name.begins_with("Colete") or name.begins_with("Veste") or name.begins_with("Manto"):
				g.loadouts.append({"title": name, "combat_class": classes.get(name.split(" ")[0], "Guerreiro"),
					"equipment": {"weapon": null, "offhand": null, "armor": name}})
	if mode == "guerreiro":        # todas as armaduras que o Guerreiro pode vestir (para comparar antes/depois)
		g.sheet_mode = true
		g.loadouts = []
		for item in g.official_item_icons:
			if g._item_class(str(item)) in ["Guerreiro", ""] and (str(item).begins_with("Armadura") or str(item).begins_with("Coura") or str(item) == "Colete do Salgueiro"):
				for swing in [false, true]:
					var look := _look("Guerreiro", "Espada de ferro", "Escudo de madeira", str(item))
					look["swing"] = swing
					g.loadouts.append(look)
	if mode in ["piloto", "conjuntos", "armas"]:
		g.pilot_mode = mode == "piloto"
		g.sheet_mode = mode != "piloto"
		g.loadouts = _weapons() if mode == "armas" else _outfits(mode == "piloto")
	if OS.get_environment("GENDER") == "feminino":
		for look in g.loadouts:
			look["gender"] = "feminino"
	g.gallery_mode = true
	var rows: int = g.loadouts.size()
	view.size = Vector2i(1100, 20 + rows * 92) if g.pilot_mode else Vector2i(1640,
		ceili(rows / 2.0) * 134 + 12 if g.sheet_mode else ceili(rows / 4.0) * 178 + 8 if g.armor_mode else rows * 140 + 20)
	g.queue_redraw()
	for i in 6:
		await process_frame
	await RenderingServer.frame_post_draw
	var img := view.get_texture().get_image()
	var dir := OS.get_environment("REVIEW_DIR")
	var file := (mode if mode != "" else "encaixes") + ("_f" if OS.get_environment("GENDER") == "feminino" else "") + ".png"
	var out := (dir + "/" + file) if dir != "" else "user://" + file
	img.save_png(out)
	print("Galeria gravada em ", out)
	quit(0)


# Todas as armaduras de Arqueiro e Mago (e sem armadura), a rodar armas, aljavas e orbes.
func _outfits(short: bool) -> Array:
	var out := []
	var sheets: Dictionary = load("res://scripts/hero_trajes.gd").MASCULINO
	for combat_class in ["Arqueiro", "Mago"]:
		var weapons: Array = sheets.armas.keys().filter(func(w): return sheets.armas[w][0] == combat_class)
		var offs: Array = sheets.aljavas.keys() if combat_class == "Arqueiro" else load("res://scripts/hero_trajes.gd").ORBES.keys()
		var n := 0
		for key in sheets.corpos:
			if not str(key).begins_with(combat_class + "|"):
				continue
			var armor := str(key).get_slice("|", 1)
			var off: Variant = offs[n % offs.size()] if n % 4 != 3 else null
			out.append(_look(combat_class, weapons[n % weapons.size()], off, armor))
			if not short and armor == "":
				out.append(_look(combat_class, null, off, armor))
				out.append(_look(combat_class, weapons[2], null, armor))
			n += 1
		out.append(_look(combat_class, null, offs[0], str(sheets.corpos.keys().filter(func(k): return str(k).begins_with(combat_class))[1]).get_slice("|", 1)))
	return out


func _weapons() -> Array:
	var out := []
	var trajes = load("res://scripts/hero_trajes.gd")
	var enchants := ["", "Runico", "Furia", "Protecao"]
	var n := 0
	for item in trajes.MASCULINO.armas:
		var combat_class: String = trajes.MASCULINO.armas[item][0]
		for armor in ["Colete do Salgueiro", ""]:
			var off: Variant = null if n % 2 else (trajes.MASCULINO.aljavas if combat_class == "Arqueiro" else trajes.ORBES).keys()[(n / 2) % 3]
			var look := _look(combat_class, item, off, armor)
			var enchant: String = enchants[(n / 2) % 4]
			if enchant != "":
				look["gear_equipped"] = {"weapon": {"name": item, "enchant": enchant}, "offhand": {"name": off, "enchant": enchant}}
				look.title += " · encantado: " + enchant
			if n % 6 >= 4:
				look["swing"] = true
				look.title += " · a atacar"
			out.append(look)
			n += 1
	return out


func _look(combat_class: String, weapon: Variant, off: Variant, armor: String) -> Dictionary:
	return {"title": "%s · %s · %s · %s" % [combat_class, armor if armor != "" else "sem armadura", weapon if weapon else "sem arma", off if off else "sem mão secundária"],
		"combat_class": combat_class, "equipment": {"weapon": weapon, "offhand": off, "armor": armor if armor != "" else null}}

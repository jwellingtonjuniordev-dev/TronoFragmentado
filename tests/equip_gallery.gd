# Galeria de encaixes: cada classe com equipamento, 4 direções × 4 quadros.
# Executar com janela (não headless): godot --path client --script res://../tests/equip_gallery.gd
# Grava REVIEW_DIR/encaixes.png (ou user://encaixes.png).
extends SceneTree

class Studio:
	extends "res://scripts/main.gd"
	var gallery_mode := false
	var loadouts := []
	var swing := 0.0
	var armor_mode := false
	func _draw():
		if not gallery_mode:
			super._draw()
			return
		draw_set_transform(Vector2.ZERO)
		draw_rect(Rect2(0, 0, 1640, 900), Color("2b3d33"))
		var font = ThemeDB.fallback_font
		if armor_mode:
			_draw_armor_sheet(font)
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
	root.add_child(g)
	g.set_process(false)
	for child in g.get_children():
		if child is CanvasItem or child is CanvasLayer:
			child.hide()
	root.size = Vector2i(1640, 900 if OS.get_environment("GALLERY") == "armaduras" else 720)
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
	if OS.get_environment("GALLERY") == "armaduras":
		g.armor_mode = true
		var classes := {"Colete": "Arqueiro", "Veste": "Mago", "Manto": "Mago"}
		g.loadouts = []
		for item in g.official_item_icons:
			var name := str(item)
			if name.begins_with("Armadura") or name.begins_with("Coura") or name.begins_with("Colete") or name.begins_with("Veste") or name.begins_with("Manto"):
				g.loadouts.append({"title": name, "combat_class": classes.get(name.split(" ")[0], "Guerreiro"),
					"equipment": {"weapon": null, "offhand": null, "armor": name}})
	if OS.get_environment("GENDER") == "feminino":
		for look in g.loadouts:
			look["gender"] = "feminino"
	g.gallery_mode = true
	g.queue_redraw()
	for i in 6:
		await process_frame
	await RenderingServer.frame_post_draw
	var img := root.get_texture().get_image()
	var dir := OS.get_environment("REVIEW_DIR")
	var file := ("armaduras" if g.armor_mode else "encaixes") + ("_f" if OS.get_environment("GENDER") == "feminino" else "") + ".png"
	var out := (dir + "/" + file) if dir != "" else "user://" + file
	img.save_png(out)
	print("Galeria gravada em ", out)
	quit(0)

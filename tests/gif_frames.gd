# Quadros para GIFs de comparação masculino x feminino com o equipamento do Sino Partido.
# MODE=walk (marcha) ou MODE=attack (golpe); FRAMES=n; REVIEW_DIR=<pasta>. Com janela:
# godot --path client --script res://../tests/gif_frames.gd
# Grava REVIEW_DIR/frames_<modo>/f_NN.png (a montagem do GIF fica em tools/evidencias/montar_gifs.py).
extends SceneTree

class Studio:
	extends "res://scripts/main.gd"
	var gallery_mode := false
	var rows := []
	var t := 0.0
	var attack := 0.0
	var mode := "walk"
	const CELL := Vector2(200, 232)
	const DIRS := ["down", "left", "up", "right"]
	func _draw():
		if not gallery_mode:
			super._draw()
			return
		draw_set_transform(Vector2.ZERO)
		draw_rect(Rect2(0, 0, 1000, 800), Color("2b3d33"))
		var font = ThemeDB.fallback_font
		for g in 2:
			draw_string(font, Vector2(24 + g * 480, 22), "Masculino" if g == 0 else "Feminino", HORIZONTAL_ALIGNMENT_LEFT, -1, 16, Color("eac77e"))
		for r in rows.size():
			for g in 2:
				var look: Dictionary = rows[r].duplicate()
				look["gender"] = "feminino" if g == 1 else "masculino"
				for d in 2:
					var x := 20 + (g * 2 + d) * 240
					var y := 34 + r * 250
					draw_rect(Rect2(x, y, 230, 240), Color("355246") if d == 0 else Color("30493f"))
					_draw_equipped_hero(Vector2(x + 115, y + 230), DIRS[d], mode == "walk", attack, Vector2(192, 224), t, Vector2.ZERO, look)
			draw_string(font, Vector2(24, 34 + r * 250 + 14), str(rows[r].title), HORIZONTAL_ALIGNMENT_LEFT, -1, 13, Color("f5e3aa"))

func _initialize():
	run.call_deferred()

func run():
	var g = Studio.new()
	root.add_child(g)
	g.set_process(false)
	for child in g.get_children():
		if child is CanvasItem or child is CanvasLayer:
			child.hide()
	root.size = Vector2i(1000, 800)
	g.rows = [
		{"title": "Guerreiro · conjunto do Sino Partido", "combat_class": "Guerreiro",
			"equipment": {"weapon": "Lamina do Sino Partido", "offhand": "Escudo do Sino Partido", "armor": "Armadura do Sino Partido"}},
		{"title": "Arqueiro · traje do Sino Partido", "combat_class": "Arqueiro",
			"equipment": {"weapon": "Arco do Sino Partido", "offhand": "Aljava do Sino Partido", "armor": "Colete do Sino Partido"}},
		{"title": "Mago · Manto do Sino Partido", "combat_class": "Mago",
			"equipment": {"weapon": "Cajado do Aprendiz", "offhand": "Orbe do Sino Partido", "armor": "Manto do Sino Partido"}},
	]
	g.mode = OS.get_environment("MODE") if OS.get_environment("MODE") != "" else "walk"
	g.gallery_mode = true
	var frames := int(OS.get_environment("FRAMES")) if OS.get_environment("FRAMES") != "" else 20
	var dir: String = (OS.get_environment("REVIEW_DIR") if OS.get_environment("REVIEW_DIR") != "" else "user://") + "/frames_" + g.mode
	DirAccess.make_dir_recursive_absolute(dir)
	for k in frames:
		if g.mode == "walk":
			g.t = k * 0.05
		else:
			g.attack = 0.42 * (1.0 - float(k) / float(frames - 1)) + 0.001
			g.t = 0.0
		g.queue_redraw()
		for i in 3:
			await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("%s/f_%02d.png" % [dir, k])
	print("Quadros gravados em ", dir)
	quit(0)

# Capta a barra de habilidades e o HUD inferior com dados de exemplo. Executar com janela:
# REVIEW_DIR=... godot --path client --resolution 960x640 --script res://../tests/hotbar_capture.gd
extends SceneTree

class Studio:
	extends "res://scripts/main.gd"
	var on := false
	func _draw():
		if not on:
			super._draw()
			return
		draw_rect(Rect2(0, 0, 960, 640), Color("2b3d33"))
		hud.begin_frame()
		_draw_hud()
		hud.draw_status(self)
		hud.draw_hotbar(self)
		_draw_quest_tracker()

func _initialize():
	run.call_deferred()

func run():
	var g = Studio.new()
	root.add_child(g)
	g.set_process(false)
	for child in g.get_children():
		if child is CanvasItem or child is CanvasLayer:
			child.hide()
	root.size = Vector2i(960, 640)
	g.player_id = "x"
	g.profile = {"combat_class": "Mago", "level": 12, "hp": 120, "max_hp": 150, "mana": 70, "max_mana": 100, "xp": 20, "xp_next": 100,
		"quest": "active", "kills": 1,
		"skill_book": [{"key":1,"label":"Golpe Arcano","cd":3.0,"mana":10},{"key":2,"label":"Explosao Arcana","cd":4.5,"mana":16},
			{"key":3,"label":"Raio Gelido","cd":3.0,"mana":10},{"key":5,"label":"Nova Arcana","cd":4.5,"mana":20}]}
	g.skill_cooldown_left = 1.5
	g.extra_cd[5] = 3.2
	g.on = true
	g.queue_redraw()
	for i in 6:
		await process_frame
	await RenderingServer.frame_post_draw
	var dir := OS.get_environment("REVIEW_DIR")
	root.get_texture().get_image().save_png((dir if dir != "" else "user:/") + "/hotbar.png")
	quit(0)

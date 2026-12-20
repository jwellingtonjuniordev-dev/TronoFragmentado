# Captura os passos da criação de personagem (género e classe), sem servidor.
# godot --path client --resolution 960x640 --script res://../tests/creation_capture.gd   (REVIEW_DIR=<pasta>)
extends SceneTree

func _initialize():
	run.call_deferred()

func _shot(name: String) -> void:
	for i in 6:
		await process_frame
	await RenderingServer.frame_post_draw
	var dir := OS.get_environment("REVIEW_DIR")
	root.get_texture().get_image().save_png((dir if dir != "" else "user:/") + "/" + name + ".png")

func run():
	var g = load("res://scripts/main.gd").new()
	root.add_child(g)
	root.size = Vector2i(960, 640)
	g.set_process(false)
	await process_frame
	g.pending_new_hero_name = "Aria"
	g.gender_picker.show()
	g.gender_picker.select(-1)
	g.gender_picker.show_popup()
	await _shot("criacao_1_genero")
	g.gender_picker.get_popup().hide()
	g._on_creation_gender_selected(1)
	g.class_picker.show_popup()
	await _shot("criacao_2_classe")
	print("Criação capturada")
	quit(0)

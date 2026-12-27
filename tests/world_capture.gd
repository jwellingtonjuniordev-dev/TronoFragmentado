# Captura o mapa de Valedouro inteiro (1920×1280) em 4 quadros para rever cenários.
# Executar com janela: godot --path client --resolution 960x640 --script <este ficheiro>
# Grava REVIEW_DIR/mundo.png.
# CENARIO_AMOSTRA=1: injeta nós de recurso fixos (uma de cada variante de árvore, arbusto/erva e
# rocha, na cidade e na floresta) e esconde os marcadores de recolha, para rever a arte do cenário
# sem servidor. Ex.: SPOT=100,330 (cidade) ou SPOT=1100,600 (floresta). Sem a variável, nada muda.
extends SceneTree

class Amostra:
	extends "res://scripts/main.gd"
	func _draw_gather_markers() -> void:
		pass

# [tipo, x, y]; variantes calculadas com as fórmulas de _draw_tree/_draw_bush de main.gd.
const NOS_AMOSTRA := [
	["wood", 152, 620], ["wood", 251, 620], ["wood", 350, 620], ["wood", 853, 620],
	["herb", 600, 600], ["herb", 651, 600], ["herb", 702, 600], ["herb", 753, 600],
	["ore", 180, 760], ["ore", 300, 760],
	["herb", 1480, 760], ["herb", 1531, 760], ["herb", 1582, 760], ["herb", 1633, 760],
	["ore", 1450, 880], ["ore", 1700, 900], ["wood", 1150, 1000], ["wood", 1750, 820],
]

func _initialize():
	run.call_deferred()

func run():
	var amostra := OS.get_environment("CENARIO_AMOSTRA") == "1"
	var g = Amostra.new() if amostra else load("res://scripts/main.gd").new()
	root.add_child(g)
	g.set_process(false)
	for child in g.get_children():
		if child is CanvasItem or child is CanvasLayer:
			child.hide()
	root.size = Vector2i(960, 640)
	if amostra:
		var nos := []
		for n in NOS_AMOSTRA:
			var raio: float = {"wood": 43.0, "ore": 21.0, "herb": 13.0}[n[0]]
			nos.append({"kind": n[0], "x": float(n[1]), "y": float(n[2]), "radius": raio, "chance": 0})
		g.profile["resource_nodes"] = nos
	var hero_at := OS.get_environment("HERO")
	if hero_at != "":
		# HERO=x,y: põe o herói do jogador nesse ponto (para ver a luz da noite com TRONO_FORCE_NIGHT=1).
		var hxy := hero_at.split(",")
		g.player_id = "teste"
		var look := OS.get_environment("HERO_LOOK").split("|")   # género|classe|armadura|arma|mão (opcional)
		var who := {"x": float(hxy[0]), "y": float(hxy[1]), "name": "Teste", "combat_class": "Guerreiro", "gender": "masculino", "equipment": {}}
		if look.size() >= 4:
			who["gender"] = look[0]
			who["combat_class"] = look[1]
			who["equipment"] = {"armor": look[2], "weapon": look[3], "offhand": look[4] if look.size() > 4 and look[4] != "" else null}
		g.players["teste"] = who
		g.profile = who
	var whole := Image.create_empty(1920, 1280, false, Image.FORMAT_RGBA8)
	for ty in 2:
		for tx in 2:
			g.camera_offset = Vector2(tx * 960, ty * 640)
			g.queue_redraw()
			for i in 4:
				await process_frame
			await RenderingServer.frame_post_draw
			var shot := root.get_texture().get_image()
			shot.convert(Image.FORMAT_RGBA8)
			whole.blit_rect(shot, Rect2i(0, 0, 960, 640), Vector2i(tx * 960, ty * 640))
	var dir := OS.get_environment("REVIEW_DIR")
	var spot := OS.get_environment("SPOT")
	if spot != "":
		# SPOT=x,y: um só quadro com o canto superior esquerdo nesse ponto do mundo.
		var xy := spot.split(",")
		g.camera_offset = Vector2(float(xy[0]), float(xy[1]))
		if OS.get_environment("DMG") != "":
			# DMG=1: números de dano de exemplo à volta do herói (fase da animação em DMG_T segundos).
			var t := float(OS.get_environment("DMG_T")) if OS.get_environment("DMG_T") != "" else 0.12
			var base: Vector2 = Vector2(float(hero_at.split(",")[0]), float(hero_at.split(",")[1])) if hero_at != "" else Vector2(float(xy[0]) + 480, float(xy[1]) + 320)
			var samples := [["dmg", "137", Vector2(-120, 0)], ["crit", "842", Vector2(0, 0)], ["hurt", "56", Vector2(120, 0)], ["heal", "+40", Vector2(-120, 90)], ["miss", "Miss", Vector2(0, 90)], ["dmg", "9", Vector2(120, 90)]]
			for item in samples:
				g._add_damage_number(base + item[2], item[1], item[0])
				g.combat_effects[g.combat_effects.size() - 1]["time"] = float(g.combat_effects[g.combat_effects.size() - 1]["duration"]) - t
		g.queue_redraw()
		for i in 4:
			await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png((dir if dir != "" else "user:/") + "/spot.png")
	whole.save_png((dir if dir != "" else "user:/") + "/mundo.png")
	print("Mundo gravado")
	quit(0)

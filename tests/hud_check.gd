# Janelas flutuantes (client/scripts/hud.gd): cliques, arrastar, atalhos e passagem para o mundo.
# godot --headless --path client --script res://../tests/hud_check.gd
# Capturas (com janela): REVIEW_DIR=... godot --path client --resolution 960x640 --script res://../tests/hud_check.gd
extends SceneTree

class Studio:
	extends "res://scripts/main.gd"
	var sent: Array = []
	# probe: item cuja comparação por nome é desenhada; texts: tudo o que os cartões escreveram.
	var probe := ""
	var texts: Array = []
	func _draw() -> void:
		super()
		if probe != "":
			_draw_equipment_comparison(probe, Vector2(10, 60))
	func _draw_panel_text(pos: Vector2, content: String, color: Color, size: int, width: float = -1.0) -> void:
		texts.append(content)
		super(pos, content, color, size, width)
	func _send_packet(packet: Dictionary) -> void:
		sent.append(packet)
	func _send_action(kind: String, item: String = "") -> void:
		sent.append({"type":kind, "item":item})
	func _hotbar_action(slot: int) -> void:
		sent.append({"type":"hotbar", "slot":slot})
	func _confirm_packet(packet: Dictionary, _description: String) -> void:
		sent.append({"type":"confirm", "packet":packet})
	func _ask_sell(item: String, gear_id: String = "") -> void:
		sent.append({"type":"ask_sell", "item":item, "gear_id":gear_id})

var g
var failures: Array = []
var checks := 0

func _initialize():
	run.call_deferred()

func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		failures.append(what)

func frames(n := 3) -> void:
	for i in n:
		g.queue_redraw()
		await process_frame

func click(at: Vector2, button := MOUSE_BUTTON_LEFT, shift := false, double := false) -> bool:
	var event := InputEventMouseButton.new()
	event.button_index = button
	event.pressed = true
	event.shift_pressed = shift
	event.double_click = double
	event.position = at
	g.sent.clear()
	var used: bool = g.hud.handle(g, event)
	event = event.duplicate()
	event.pressed = false
	g.hud.handle(g, event)
	await frames()
	return used

func move(at: Vector2, mask := 0) -> void:
	var event := InputEventMouseMotion.new()
	event.position = at
	event.button_mask = mask
	g.hud.handle(g, event)
	await frames()

func drag(from: Vector2, to: Vector2) -> void:
	var event := InputEventMouseButton.new()
	event.button_index = MOUSE_BUTTON_LEFT
	event.pressed = true
	event.position = from
	g.hud.handle(g, event)
	await move(to, MOUSE_BUTTON_MASK_LEFT)
	event = event.duplicate()
	event.pressed = false
	event.position = to
	g.hud.handle(g, event)
	await frames()

func hits(kind: String, win := "") -> Array:
	return g.hud.hits.filter(func(h): return h.kind == kind and (win == "" or h.win == win))

func center(list: Array, index := 0) -> Vector2:
	check(list.size() > index, "faltam áreas clicáveis (%d de %d)" % [list.size(), index + 1])
	return list[index].rect.get_center() if list.size() > index else Vector2(-99, -99)

func shot(name: String) -> void:
	var dir := OS.get_environment("REVIEW_DIR")
	if dir == "" or DisplayServer.get_name() == "headless":
		return
	await frames(6)
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(dir + "/" + name + ".png")

func sample() -> Dictionary:
	var gear_names := ["Arco do Aprendiz", "Arco de cacador", "Arco composto", "Colete de cacador", "Aljava de couro", "Arco do Sino Partido", "Colete do Explorador"]
	var bag: Array = []
	for i in gear_names.size():
		bag.append({"id":"g%d" % i, "name":gear_names[i], "level":i % 4, "enchant":"Furia" if i % 3 == 0 else ""})
	var inventory := {"Pocao pequena":7, "Pocao de mana":3, "Pocao media":1, "Pele de lobo":12, "Fragmento de madeira":40,
		"Fragmento de rocha":6, "Fragmento de metal antigo":2, "Erva rara":5, "Selo das Ruinas":1, "Item sem arte":2, "Arco de cacador":1}
	return {"name":"Lyra", "combat_class":"Arqueiro", "gender":"feminino", "level":12, "hp":96, "max_hp":150, "mana":70, "max_mana":100,
		"xp":430, "xp_next":1200, "gold":1234, "kills":1, "attack":68, "defense":34, "quest":"active", "advanced":"Patrulheiro", "special_cd":0.0,
		"inventory":inventory, "gear_bag":bag,
		"equipment":{"weapon":"Arco do Sino Partido", "offhand":"Aljava do Sino Partido", "armor":"Colete do Sino Partido"},
		"gear_equipped":{"weapon":{"level":3, "enchant":"Runico"}, "offhand":{"level":0}, "armor":{"level":1}},
		"bank_items":{"Fragmento de madeira":9, "Pele de lobo":4}, "bank_gear":[{"id":"b1", "name":"Arco composto", "level":2, "enchant":""}],
		"skill_book":[{"key":1,"label":"Golpe Arcano","cd":3.0,"mana":10},{"key":2,"label":"Flecha Precisa","cd":4.5,"mana":16},
			{"key":3,"label":"Chuva de Flechas","cd":3.0,"mana":12},{"key":5,"label":"Disparo Mortal","cd":4.5,"mana":18}]}

func run():
	g = Studio.new()
	g.hud.save_path = ""
	root.add_child(g)
	g.set_process(false)
	for child in g.get_children():
		if child is CanvasItem or child is CanvasLayer:
			child.hide()
	for picker in [g.name_input, g.class_picker, g.gender_picker, g.saved_hero_picker]:
		picker.visible = false
	root.size = Vector2i(960, 640)
	g.player_id = "x"
	g.players = {"x":{"id":"x", "x":480.0, "y":360.0, "facing":"down", "name":"Lyra", "combat_class":"Arqueiro", "gender":"feminino"}}
	g.profile = sample()
	g.skill_cooldown_left = 1.5
	g.extra_cd[5] = 3.2
	await frames()

	# Mundo livre fora das janelas; janela apanha o que é dela.
	g.show_inventory = true
	await frames()
	check(g.hud.equip_open, "abrir a mochila abre o equipamento")
	check(not await click(Vector2(300, 320)), "clique fora das janelas passa para o mundo")
	check(await click(g.hud.rect("items").position + Vector2(348, 250)), "clique no corpo da janela não passa")
	check(hits("item").size() == g._inventory_entries().size(), "um quadrado clicável por entrada da mochila")

	# Usar, equipar, vender e soltar.
	var gear: Array = hits("item").filter(func(h): return h.gear_id != "")
	var potion: Array = hits("item").filter(func(h): return h.item == "Pocao pequena")
	var mana: Array = hits("item").filter(func(h): return h.item == "Pocao de mana")
	check(gear.size() == 7, "sete peças na mochila")
	var gear_id: String = gear[2].gear_id
	await click(center(gear, 2))
	check(g.sent == [{"type":"equip", "item":gear[2].item, "gear_id":gear_id}], "equipar envia o gear_id do quadrado: %s" % [g.sent])
	await click(center(potion))
	check(g.sent == [{"type":"use", "item":"Pocao pequena"}], "usar poção: %s" % [g.sent])
	await click(center(mana))
	check(g.sent == [{"type":"use_mana_potion"}], "usar poção de mana: %s" % [g.sent])
	await click(center(gear, 1), MOUSE_BUTTON_RIGHT)
	check(g.sent.size() == 1 and g.sent[0].type == "ask_sell" and g.sent[0].gear_id == gear[1].gear_id, "botão direito vende: %s" % [g.sent])
	await click(center(potion), MOUSE_BUTTON_LEFT, true)
	check(g.sent.size() == 1 and g.sent[0].type == "confirm" and g.sent[0].packet.type == "drop", "shift+clique solta: %s" % [g.sent])
	await click(center(hits("equipped", "equip")))
	check(g.sent == [{"type":"unequip", "item":"Arco do Sino Partido"}], "retirar arma: %s" % [g.sent])

	# Separadores, filtros e busca.
	await click(center(hits("tab"), 3))
	check(g.inventory_category_index == 3 and hits("item").size() == 3, "separador Uso mostra as 3 poções: %d" % hits("item").size())
	await click(center(hits("tab"), 0))
	await click(center(hits("search")))
	check(g.inventory_search_active and g._typing(), "busca ativa bloqueia atalhos")
	await click(center(hits("title", "equip")))
	check(not g.inventory_search_active, "clicar fora da busca desativa-a")
	g.inventory_category_index = 0
	await frames()

	# Dicas.
	await move(center(hits("item").filter(func(h): return h.item == "Colete do Explorador")))
	await shot("1_janelas_e_comparacao")
	await move(center(hits("item").filter(func(h): return h.item == "Pele de lobo")))
	await shot("2_dica_de_item")

	# Arrastar e limites.
	var start: Vector2 = g.hud.positions.items
	await drag(start + Vector2(120, 10), Vector2(200, 300))
	check(g.hud.positions.items != start, "arrastar move a janela")
	await drag(g.hud.positions.items + Vector2(120, 10), Vector2(-500, 2000))
	var r: Rect2 = g.hud.rect("items")
	check(r.position.x >= 0.0 and r.end.y <= 538.0 and r.position.y >= 45.0, "janela fica dentro do ecrã: %s" % r)
	check(g.hud.drag == "", "largar termina o arrasto")
	await move(center(hits("item"), 0))
	await shot("3_arrastada_para_o_canto")
	await click(center(hits("close", "items")))
	check(not g.show_inventory and not g.hud.equip_open, "fechar a mochila fecha o equipamento")

	# Atalhos.
	var expected := {"1":[{"type":"hotbar","slot":0}], "2":[{"type":"hotbar","slot":1}], "3":[{"type":"hotbar","slot":2}], "4":[],
		"5":[{"type":"hotbar","slot":4}], "H":[{"type":"use","item":"Pocao pequena"}], "J":[{"type":"use_mana_potion"}]}
	for key in expected:
		var slot: Array = hits("hotbar", "hotbar").filter(func(h): return h.key == key)
		check(await click(center(slot)), "atalho %s apanha o clique" % key)
		check(g.sent == expected[key], "atalho %s: %s" % [key, g.sent])

	# Botões da janela de informações, habilidades e minimizar.
	for target in ["items", "equip", "skills"]:
		g.show_inventory = false
		g.hud.close_all()
		await frames()
		await click(center(hits("open").filter(func(h): return h.target == target)))
		check(not hits("title", target).is_empty(), "o botão abre " + target)
	g.show_inventory = false
	g.hud.close_all()
	g.hud.skills_open = true
	await frames()
	await click(center(hits("hotbar", "skills"), 2))
	check(g.sent == [{"type":"hotbar","slot":2}], "habilidade da lista: %s" % [g.sent])
	await click(center(hits("minimize")))
	check(g.hud.rect("status").size.y == g.hud.STATUS_MIN_HEIGHT, "minimizar")
	await move(center(hits("hotbar", "hotbar"), 6))
	await shot("4_habilidades_e_minimizada")
	await click(center(hits("minimize")))

	# Painéis do jogo por cima.
	g.show_dialog = true
	await frames()
	check(not await click(g.hud.positions.hotbar + Vector2(30, 20)), "o diálogo fica com o clique sobre os atalhos")
	check(await click(g.hud.positions.status + Vector2(40, 40)), "fora do diálogo as janelas respondem")
	g.show_dialog = false
	g.show_shop = true
	await frames()
	check(not await click(g.hud.positions.status + Vector2(40, 140)), "loja cobre a janela de informações")
	g.show_shop = false

	# Peça comprada não aparece também como pilha.
	g.show_inventory = true
	await frames()
	check(hits("item").filter(func(h): return h.item == "Arco de cacador").size() == 1, "peça comprada aparece uma só vez")
	await click(center(hits("item").filter(func(h): return h.gear_id != "")), MOUSE_BUTTON_LEFT, false, true)
	check(g.sent.is_empty(), "duplo clique não repete o equipar: %s" % [g.sent])
	# Roda não desliga a busca; botão direito limpa-a.
	await click(center(hits("search")))
	g.inventory_search = "arco"
	await click(center(hits("item")), MOUSE_BUTTON_WHEEL_DOWN)
	check(g.inventory_search_active, "a roda mantém a busca")
	await click(center(hits("search")), MOUSE_BUTTON_RIGHT)
	check(g.inventory_search == "" and not g.inventory_search_active, "botão direito limpa a busca")
	# Com um diálogo aberto a mochila continua a responder fora da caixa do diálogo.
	g.show_dialog = true
	await frames()
	check(await click(center(hits("close", "items"))) and not g.show_inventory, "fechar a mochila com diálogo aberto")
	g.show_dialog = false
	# Janela arrastada para debaixo de um painel não lhe rouba o clique.
	var home: Vector2 = g.hud.positions.status
	g.hud.positions.status = Vector2(560, 150)
	g.show_attributes = true
	await frames()
	check(not await click(Vector2(659, 183)), "o painel de atributos fica com o clique")
	g.show_attributes = false
	g.hud.positions.status = home
	g.show_attributes = true
	await frames()
	g.hud.positions.hotbar = Vector2(10, 492)
	await frames()
	check(await click(center(hits("hotbar", "hotbar"), 5)), "atalhos fora do painel continuam a responder")
	g.show_attributes = false
	g.hud.positions.hotbar = g.hud.DEFAULTS.hotbar
	# Diário: o botão que o abre também o fecha.
	await frames()
	await click(center(hits("open").filter(func(h): return h.target == "quests")))
	check(g.show_quests, "o botão abre o diário")
	await click(center(hits("open").filter(func(h): return h.target == "quests")))
	check(not g.show_quests, "o botão fecha o diário")

	# Comparação: nunca por cima do rato, esteja a janela onde estiver.
	for x in [0.0, 150.0, 300.0, 450.0, 604.0]:
		for at in [Vector2(x + 70, 220), Vector2(x + 340, 220)]:
			g.hud.positions.items = Vector2(x, 200)
			g.hud.mouse = at
			for height in [134.0, 174.0]:
				var card := Rect2(g.hud._beside("items", Vector2(447, height)), Vector2(447, height))
				check(not card.has_point(at) and card.position.x >= 0 and card.end.x <= 960, "cartão tapa o rato: janela %d, rato %s, %s" % [x, at, card])
	g.show_inventory = true
	g.hud.positions.items = Vector2(300, 200)
	await frames()
	await move(center(hits("item").filter(func(h): return h.item == "Colete do Explorador")))
	await shot("10_comparacao_a_meio")
	g.hud.positions.items = g.hud.DEFAULTS.items
	g.show_inventory = false

	# Armazém.
	g.hud.close_all()
	g.players.x.x = 640.0
	g.players.x.y = 330.0
	g.show_bank = true
	await frames()
	var deposit: Array = hits("bank").filter(func(h): return h.direction == "deposit")
	var withdraw: Array = hits("bank").filter(func(h): return h.direction == "withdraw")
	check(deposit.size() == 16 and withdraw.size() == 3, "armazém: %d a guardar, %d no baú" % [deposit.size(), withdraw.size()])
	await click(center(deposit, 0))
	check(g.sent.size() == 1 and g.sent[0].type == "bank_transfer" and g.sent[0].direction == "deposit", "guardar: %s" % [g.sent])
	await click(center(withdraw, 0))
	check(g.sent.size() == 1 and g.sent[0].direction == "withdraw", "retirar: %s" % [g.sent])
	await move(center(withdraw, 0))
	await shot("5_armazem")
	g.show_bank = false

	# Muitos itens: segunda página pela roda.
	var many: Array = []
	for i in 45:
		many.append({"id":"m%d" % i, "name":"Arco de cacador", "level":0, "enchant":""})
	g.profile.gear_bag = many
	g.show_inventory = true
	await frames()
	check(hits("item").size() == g.hud.ITEMS_PER_PAGE, "página cheia")
	await click(center(hits("item"), 0), MOUSE_BUTTON_WHEEL_DOWN)
	check(g.inventory_page == 1 and hits("item").size() > 0, "roda muda de página")
	check(g._paged_panel_page_count() == 2, "setas e roda contam as mesmas páginas")
	g.profile.gear_bag = sample().gear_bag

	# Ganho falso: um item da loja equipado conta na comparação, com o +N e o encanto.
	var backup: Dictionary = g.profile.duplicate(true)
	g.show_inventory = false
	g.profile.equipment = {"weapon":"Arco composto", "armor":"Colete do Patrulheiro"}
	g.profile.gear_equipped = {"weapon":{"level":2, "enchant":"Furia"}, "armor":{"level":0}}
	for case in [["Arco longo de teixo", "Equipado: Arco composto +2", "ATQ atual: 31     Novo: 33", "Variacao: +2 ATQ"],
			["Colete do Explorador", "Equipado: Colete do Patrulheiro", "DEF atual: 26     Novo: 9", "Variacao: -17 DEF"]]:
		g.probe = case[0]
		g.texts.clear()
		g.queue_redraw()
		await frames()
		for wanted in case.slice(1):
			check(wanted in g.texts, "comparação de %s sem '%s': %s" % [case[0], wanted, g.texts.slice(0, 12)])
	# Nível exigido à vista, encanto perdido e Conjunto do Sino (o que o servidor vai mesmo somar).
	for case in [["Arco longo de teixo", {"weapon":"Arco composto"}, "Runico", ["Nivel 20", "Variacao: +4 ATQ   -5 DEF"]],
			["Arco longo de teixo", {"weapon":"Arco do Sino Partido", "offhand":"Aljava do Sino Partido", "armor":"Colete do Sino Partido"}, "", ["Variacao: -14 ATQ", "Conjunto do Sino: 3/3 -> 2/3  (+8 DEF)"]],
			["Colete de cacador", {"armor":"Colete do Sino Partido", "weapon":"Arco do Sino Partido"}, "", ["Variacao: -25 DEF", "Conjunto do Sino: 2/3 -> 1/3"]]]:
		g.profile.equipment = case[1]
		g.profile.gear_equipped = {"weapon":{"level":0, "enchant":case[2]}}
		g.probe = case[0]
		g.texts.clear()
		g.queue_redraw()
		await frames()
		for wanted in case[3]:
			check(wanted in g.texts, "cartão de %s sem '%s': %s" % [case[0], wanted, g.texts])
	g.profile.equipment = {"weapon":"Arco composto", "armor":"Colete do Patrulheiro"}
	g.profile.gear_equipped = {"weapon":{"level":2, "enchant":"Furia"}, "armor":{"level":0}}
	g.probe = ""
	g.show_inventory = true
	g.inventory_page = 0
	g.profile.gear_bag = [{"id":"n1", "name":"Arco longo de teixo", "level":0, "enchant":""}]
	await frames()
	g.texts.clear()
	await move(center(hits("item").filter(func(h): return h.gear_id == "n1")))
	for wanted in ["INSPECIONAR: Arco longo de teixo +0", "Equipado: Arco composto +2", "Variacao: +2 ATQ"]:
		check(wanted in g.texts, "peça nova da loja sem '%s'" % wanted)
	await shot("11_comparacao_item_da_loja")
	g.show_inventory = false
	# Unidade sem peça (save antigo): continua visível na mochila e no baú.
	g.profile.inventory = {"Cajado de cristal":1}
	g.profile.gear_bag = []
	g.profile.bank_items = {"Orbe de vidro":1}
	g.profile.bank_gear = []
	check(g._inventory_entries().size() == 1, "unidade sem peça visível na mochila")
	var sides: Array = g.hud.bank_sides(g)
	check(sides[0].size() == 1 and sides[1].size() == 1, "unidade sem peça visível no armazém: %s" % [sides])
	g.profile = backup
	g.show_inventory = true

	# Outras classes.
	for cls in ["Guerreiro", "Mago"]:
		g.profile.combat_class = cls
		g.players.x.combat_class = cls
		g.show_inventory = false
		g.hud.skills_open = true
		g.profile.skill_book = []
		await frames()
		await shot("6_habilidades_" + cls)
	g.hud.close_all()

	# Cripta: sem atalhos, HP e SP visíveis.
	g.profile = sample()
	g.dungeon_active = true
	await frames()
	check(hits("hotbar").is_empty() and hits("title").is_empty(), "na Cripta não há janelas")
	await shot("7_cripta")

	# Expedições: só a janela de informações, sem botões.
	g.dungeon_active = false
	var rows := [".......", ".#.....", ".......", ".....#.", "......."]
	g.trail.sync(g, {"expedition":{"region":"brumas", "cell":[0,2]}, "field":{}, "board":rows})
	await frames()
	check(not hits("title", "status").is_empty() and hits("open").is_empty(), "expedição: informações sem botões")
	check(await click(g.hud.positions.status + Vector2(40, 40)), "expedição: a janela apanha o clique")
	await shot("8_expedicao")
	g.field.sync({"field":{"region":"brumas", "inside":false, "stage":1, "pos":[240, 918], "rows":rows, "life":[60, 90, 200], "duo":false, "tip":""}})
	await frames()
	check(not hits("title", "status").is_empty(), "vale: informações visíveis")
	await shot("9_vale")

	print("hud_check: %d verificações, %d falhas" % [checks, failures.size()])
	for failure in failures:
		print("  FALHA: " + failure)
	quit(1 if failures.size() > 0 else 0)

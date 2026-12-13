extends SceneTree

var game
var entered := false
var initial_pid := ""
var invited := false
var login := false
var selected := false
var validated_names := false
var phases := {}
var rooms := {}
var last_state := ""
var route := ["Vale das Brumas","Leste","Leste","Norte","Norte","Norte","Leste","Norte","Leste","Leste","Leste","Entregar a expedição","Alquimia","Entregar Elixir","Especializar","Missão de facção","Histórico de aventura"]


func _initialize():
	game = load("res://main.tscn").instantiate()
	root.add_child(game)
	game.remembered_hero = OS.get_environment("TEST_CLASS")

func _process(_delta):
	if Time.get_ticks_msec() > 65000:
		print("Timeout ", rooms, phases, game.notice)
		quit(1)
	if not login and game.login_required and game.socket.get_ready_state() == WebSocketPeer.STATE_OPEN:
		login = true
		game.login_user.text = OS.get_environment("TEST_CLASS")
		game.login_password.text = "teste-local-123"
		game._login_submit()
	if game.login_authorized and not selected and game.saved_hero_picker.item_count > 1:
		assert(game.saved_hero_picker.visible)
		selected = true
		game.saved_hero_picker.select(1)
		game.saved_hero_picker.item_selected.emit(1)
	if game.profile.get("name", "") != OS.get_environment("TEST_CLASS"):
		return false
	if not validated_names:
		var names := {}
		for boss in game.monsters.values():
			if boss.kind in ["guardiao", "guardiao_tempestade"]:
				names[boss.kind] = game._guardian_title(boss)
		if names != {"guardiao":"GUARDIÃO DA RUÍNA","guardiao_tempestade":"GUARDIÃO DO SINO PARTIDO"}:
			push_error("Nomes incorretos " + str(names))
			quit(1)
			return false
		validated_names = true
		print("Guardiões verificados ", names)
	if OS.has_environment("TEST_PLAZA"):
		plaza_test()
		return false
	if OS.has_environment("TEST_BOARD"):
		game.ledger.show()
		game._refresh_journal()
		var state := str([game.profile.board,game.profile.options,game.profile.gold])
		if state == last_state:
			return false
		last_state = state
		if route.is_empty():
			print(game.profile.advanced, " ",game.profile.gold)
			quit(0 if game.profile.advanced == "Paladino" and game.profile.gold == 165 and "Missão de facção" in game.chapter_text.text and "contratos: 65" in game.chapter_text.text else 1)
			return false
		var step = route.pop_front()
		for button in game.chapters.get_children():
			if button is Button and step in button.text:
				button.pressed.emit()
				return false
		print("Ação ausente ",step,state)
		quit(1)
		return false
	if OS.has_environment("TEST_DUO") and game.profile.get("ally",{}).is_empty() and not entered:
		game.ledger.show()
		game._refresh_journal()
		if not invited:
			for button in game.chapters.get_children():
				if button is Button and (button.text == "Aceitar convite de Guerreiro" or (game.profile.name == "Guerreiro" and button.text == "Convidar Mago")):
					button.pressed.emit()
					invited = true
		return false
	if OS.has_environment("TEST_RECONNECT"):
		if initial_pid.is_empty():
			initial_pid = game.player_id
		elif game.player_id != initial_pid:
			print("Retomada ",game.profile.name," sala ",game.dungeon_stage+1)
			quit(0 if game.dungeon_stage == 1 and not game.dungeon_active and not game.auto_combat and not game.profile.dungeon_claimed else 1)
			return false
	if not entered:
		game.ledger.hide()
		entered = true
		game.auto_combat = true
		game.socket.send_text(JSON.stringify({"type":"dungeon_action","action":"enter"}))
	if game.dungeon_active:
		rooms[game.dungeon_stage] = true
		if game.dungeon_stage == 3:
			phases[game.dungeon_boss_phase] = true
	elif game.dungeon_stage == 4:
		if OS.has_environment("TEST_RECONNECT"):
			quit(1)
			return false
		print("Cripta ",game.profile.get("combat_class"),rooms,phases)
		quit(0 if rooms.size() == 4 and phases.has(1) and phases.has(2) and phases.has(3) else 1)
	return false

var plaza_stage := 0

func press_key(key):
	var event := InputEventKey.new()
	event.keycode = key
	event.pressed = true
	game._input(event)

func plaza_test():
	match plaza_stage:
		0:
			for recipe in game.SMITH_RECIPES:
				assert(game.official_item_icons[recipe.name] is Texture2D)
			assert(game.residents.size()==6)
			for sheet in game.residents.values():
				assert(sheet.get_size()==Vector2(384,96))
			press_key(KEY_F5)
			assert(game.plaza.visible)
			game.plaza.entry.text_submitted.emit("Olá praça")
		1:
			if not game.plaza.lines.text.contains("Olá praça"): return
			game.plaza.tabs.current_tab = 1
			game.plaza.entry.text_submitted.emit("Onde?")
			game.plaza.hide()
			press_key(KEY_F6)
			assert(game.plaza.guild and game.plaza.visible)
			game.plaza.entry.text_submitted.emit("Aurora")
		2:
			if game.profile.get("guild","") != "Aurora": return
			press_key(KEY_O)
			assert(game.show_attributes)
			var event := InputEventMouseButton.new()
			event.pressed = true
			event.button_index = MOUSE_BUTTON_LEFT
			event.position = Vector2(320,480)
			game._input(event)
			assert(game.confirm_action.visible)
			game.confirm_action.confirmed.emit()
			game.confirm_action.hide()
			press_key(KEY_O)
		3:
			if game.profile.attribute_points != 0: return
			game.show_inventory = true
			game.queue_redraw()
		4:
			for t in game.inventory_click_targets:
				if t.item == "Pele de lobo":
					var event := InputEventMouseButton.new()
					event.pressed = true
					event.button_index = MOUSE_BUTTON_LEFT
					event.shift_pressed = true
					event.position = t.rect.get_center()
					game._input(event)
					assert(game.confirm_action.visible)
					game.confirm_action.confirmed.emit()
					game.confirm_action.hide()
					plaza_stage += 1
					return
			return
		5:
			if game.ground_items.is_empty(): return
			assert(game.ground_items[0].item=="Pele de lobo")
			game.show_inventory=false
			press_key(KEY_Y)
		6:
			if not game.ground_items.is_empty() or game.profile.inventory.get("Pele de lobo",0)!=1: return
			print("Praça aprovada · ",game.SMITH_RECIPES.size()," receitas · chat · guilda · atributos · chão")
			quit(0)
	plaza_stage += 1

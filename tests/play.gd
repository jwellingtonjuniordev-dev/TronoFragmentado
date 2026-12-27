extends SceneTree

var game
var entered := false
var chat_sent := false
var chat_checked := false
var initial_pid := ""
var invited := false
var login := false
var selected := false
var validated_names := false
var phases := {}
var rooms := {}
var last_state := ""
var house_stage := 0
var house_wait := 0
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
	if OS.has_environment("TEST_HOUSES"):
		houses_test()
		return false
	if OS.has_environment("TEST_FIELD_NAV"):
		# Clique no Moinho a partir do portal: a rota tem de contornar casas e usar a ponte.
		if not entered:
			entered=true
			press_key(KEY_V)
		elif game.trail.region=="vale" and not chat_sent and not game.field.data.is_empty():
			chat_sent=true
			game.field.route = game.field.plan(Vector2(680,318))
			print("Rota com ", game.field.route.size(), " pontos")
			if game.field.route.is_empty():
				quit(1)
		if chat_sent and game.field.target.distance_to(Vector2(680,318)) < 30:
			print("Chegou ao Moinho em ", Time.get_ticks_msec(), " ms: ", game.field.target)
			quit(0)
		return false
	if OS.has_environment("TEST_FIELD"):
		if not entered:
			entered=true
			press_key(KEY_V)
		elif game.trail.region=="vale" and not chat_sent:
			chat_sent=true
			game._plaza_send({"type":"adventure","action":"move","dx":1,"dy":0})
		elif chat_sent and game.field.feet.x>241 and not chat_checked:
			chat_checked=true
			press_key(KEY_E)
		elif chat_checked and game.trail.region=="":
			print("Portal, deslocamento e regresso OK")
			quit(0)
		return false
	if OS.has_environment("TEST_MAPS"):
		map_test()
		return false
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
		if OS.has_environment("TEST_DUO") and not chat_checked:
			if not chat_sent:
				press_key(KEY_F5)
				assert(game.plaza.visible)
				game.plaza.tabs.current_tab = 2
				game.plaza.entry.text_submitted.emit("Pronto "+game.profile.name)
				chat_sent = true
			var mate = "Mago" if game.profile.name=="Guerreiro" else "Guerreiro"
			if ("Pronto "+mate) in game.plaza.lines.text:
				press_key(KEY_F5)
				assert(not game.plaza.visible and game.auto_combat)
				chat_checked = true
				print("Grupo na Cripta verificado ",game.profile.name)
		rooms[game.dungeon_stage] = true
		if game.dungeon_stage == 3:
			phases[game.dungeon_boss_phase] = true
	elif game.dungeon_stage == 4:
		if OS.has_environment("TEST_RECONNECT"):
			quit(1)
			return false
		print("Cripta ",game.profile.get("combat_class"),rooms,phases)
		quit(0 if (not OS.has_environment("TEST_DUO") or chat_checked) and rooms.size() == 4 and phases.has(1) and phases.has(2) and phases.has(3) else 1)
	return false

var plaza_stage := 0

# E é lido com Input.is_physical_key_pressed: a tecla tem de ficar premida alguns quadros.
func hold_e(pressed: bool):
	var event := InputEventKey.new()
	event.keycode = KEY_E
	event.physical_keycode = KEY_E
	event.pressed = pressed
	Input.parse_input_event(event)

func houses_step(next: int):
	print("Casas: passo ", next)
	house_stage = next
	house_wait = 0

func houses_test():
	house_wait += 1
	if not game.players.has(game.player_id):
		return
	var me: Dictionary = game.players[game.player_id]
	var at := Vector2(float(me.x), float(me.y))
	var interior = game.interior
	match house_stage:
		0:
			if interior.doors.size() == 12 and interior.door_near(at) == 0 and house_wait > 20:
				hold_e(true)
				houses_step(1)
		1:
			if interior.active and house_wait > 20:
				hold_e(false)
				assert(interior.room.kind == "home" and interior.room.name == "Casa da Rosa")
				assert(int(me.house) == 0 and game.camera_offset == interior.camera())
				assert(game.nav_origin == interior.origin() and game.nav_size == Vector2i(30, 27))
				game.socket.send_text(JSON.stringify({"type":"gather", "node_id":"nenhum"}))
				houses_step(2)
		2:
			if game.notice == "Sai da casa para fazer isso.":
				game._nav_route(at, interior._npc_at() + Vector2(0, 46))
				game.manual_click_route = true
				assert(game.nav_active)
				houses_step(3)
		3:
			if at.distance_to(interior._npc_at()) <= 80.0:
				game.nav_active = false
				hold_e(true)
				houses_step(4)
		4:
			if game.dialog_speaker == "Dona Rosa" and game.show_dialog and house_wait > 5:
				hold_e(false)
				game.show_dialog = false
				game._nav_route(at, interior._exit_at() + Vector2(0, 5))
				game.manual_click_route = true
				houses_step(5)
		5:
			if not interior.active and house_wait > 10:
				assert(int(me.get("house", -1)) == -1 and interior.door_near(at) == 0)
				assert(game.nav_size == Vector2i(120, 80) and not game.nav_active)
				hold_e(true)
				houses_step(6)
		6:
			if interior.active and house_wait > 20:
				hold_e(false)
				houses_step(7)
		7:
			if house_wait > 10:
				hold_e(true)
				houses_step(8)
		8:
			if not interior.active and interior.door_near(at) == 0:
				hold_e(false)
				print("Casas: entrou, falou, saiu pelo portal e com E")
				quit(0)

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
			for t in game.hud.hits:
				if t.kind == "item" and t.item == "Pele de lobo":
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
			press_key(KEY_F9)
			assert(game.social.visible)
		7:
			if game.social.details.get("role","") != "Fundador": return
			assert(not game.social.buttons.invite.disabled and game.social.buttons.leave.disabled)
			assert(game.social.size.x + game.social.position.x <= 960)
			assert(game.social.size.y + game.social.position.y <= 640)
			press_key(KEY_F9)
			assert(not game.social.visible)
			print("F9 verificado")
			print("Praça aprovada · ",game.SMITH_RECIPES.size()," receitas · chat · guilda · atributos · chão")
			quit(0)
	plaza_stage += 1

var map_stage := 0

func map_test():
	var trail = game.trail
	match map_stage:
		0,3:
			var key = "travel:vale" if map_stage==0 else "travel:serra"
			if not game.profile.options.has(key): return
			game.ledger.show()
			game._refresh_journal()
			for button in game.chapters.get_children():
				if button is Button and button.text==game.profile.options[key]:
					button.pressed.emit()
					map_stage+=1
					return
		1,4:
			if trail.region=="": return
			assert(not game.ledger.visible)
			assert(trail.at==Vector2i(0,4))
			assert(not trail.path_to(trail.GOAL).is_empty())
			if map_stage==1:
				press_key(KEY_E)
			else:
				var click := InputEventMouseButton.new()
				click.pressed=true
				click.button_index=MOUSE_BUTTON_LEFT
				click.position=trail.MINI+Vector2(123,9)
				game._input(click)
			map_stage+=1
		2,5:
			if trail.at!=trail.GOAL or trail.feet!=trail.target: return
			print("Destino ",trail.region," ",trail.at)
			press_key(KEY_E)
			map_stage+=1
		6:
			if trail.region!="": return
			print("Regresso ",game.profile.journal)
			quit(0 if game.profile.inventory.get("Resina lunar")==1 and game.profile.inventory.get("Cristal sonoro")==1 and "Reputação 25" in game.profile.journal else 1)

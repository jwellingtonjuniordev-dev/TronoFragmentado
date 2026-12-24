extends RefCounted

# Extraido de main.gd: calcula a lista de missoes a partir do perfil (apenas dados).
static func collect(profile: Dictionary) -> Array[Dictionary]:
	var missions: Array[Dictionary] = []
	var quest_stage: String = str(profile.get("quest", "not_started"))
	var wolves: int = mini(3, int(profile.get("kills", 0)))
	var first_goal: String = "Fala com Tessa para iniciar."
	if quest_stage == "active":
		first_goal = "Derrota lobos nas proximidades: %d/3" % wolves
	elif quest_stage == "completed":
		first_goal = "A vila esta segura."
	missions.append({"title":"A protecao de Valedouro", "state":quest_stage, "goal":first_goal, "reward":"100 XP | 50 ouro | 2 pocoes", "progress":[wolves,3] if quest_stage == "active" else []})
	var forest_stage: String = str(profile.get("forest_quest", "locked"))
	if quest_stage == "completed":
		var forest_goal: String = "Fala com Tessa para iniciar."
		if forest_stage == "active":
			forest_goal = "Explora baus diferentes: %d/2" % int(profile.get("forest_quest_chests", []).size())
		elif forest_stage == "ready":
			forest_goal = "Regressa a Tessa para receber a recompensa."
		elif forest_stage == "completed":
			forest_goal = "Exploracao concluida."
		missions.append({"title":"Exploracao da Floresta", "state":forest_stage, "goal":forest_goal, "reward":"200 XP | 150 ouro | 3 pocoes", "progress":[mini(2, int(profile.get("forest_quest_chests", []).size())),2] if forest_stage == "active" else []})
	if forest_stage == "completed":
		var guardian_stage: String = str(profile.get("guardian_quest", "locked"))
		var guardian_goal: String = "Fala com Tessa para iniciar."
		if guardian_stage == "active":
			guardian_goal = "Guardião da Ruína: %d/1 | Selo: %d/1" % [mini(1, int(profile.get("guardian_quest_kills", 0))), mini(1, int(profile.get("inventory", {}).get("Selo das Ruinas", 0)))]
		elif guardian_stage == "ready":
			guardian_goal = "Regressa a Tessa com o Selo."
		elif guardian_stage == "completed":
			guardian_goal = "O Selo foi entregue."
		missions.append({"title":"O Selo das Ruinas", "state":guardian_stage, "goal":guardian_goal, "reward":"450 XP | 500 ouro | 5 pocoes", "progress":[mini(1, int(profile.get("inventory", {}).get("Selo das Ruinas", 0))),1] if guardian_stage == "active" else []})
	if str(profile.get("guardian_quest", "locked")) == "completed":
		var crypt_stage: String = str(profile.get("crypt_quest", "locked"))
		var crypt_goal: String = "Fala com Tessa para investigar a Cripta."
		if crypt_stage == "active":
			crypt_goal = "Vai ao portal a sudeste das ruinas e usa E."
		elif crypt_stage == "investigated":
			crypt_goal = "Derrota saqueadores: %d/3" % int(profile.get("crypt_raiders", 0))
		elif crypt_stage == "ready":
			crypt_goal = "Regressa a Tessa para concluir."
		elif crypt_stage == "completed":
			crypt_goal = "Pista do Sino Partido encontrada."
		missions.append({"title":"Ecos da Cripta do Sino Partido", "state":crypt_stage, "goal":crypt_goal, "reward":"Pista da historia do Sino Partido", "progress":[mini(3, int(profile.get("crypt_raiders", 0))),3] if crypt_stage == "investigated" else []})
	var intro_done: bool = bool(profile.get("bank_intro_done", false))
	missions.append({"title":"A Primeira Entrega", "state":"completed" if intro_done else "active", "goal":"Primeiro deposito no armazem realizado." if intro_done else "Guarda um item com a Guardiã do Armazem.", "reward":"75 ouro | 2 pocoes"})
	if intro_done:
		var reserve: Dictionary = profile.get("bank_supply_progress", {})
		var reserve_done: bool = bool(profile.get("bank_supply_done", false))
		var reserve_goal: String = "Deposita madeira %d/5 e rocha %d/3." % [int(reserve.get("Fragmento de madeira", 0)), int(reserve.get("Fragmento de rocha", 0))]
		if reserve_done:
			reserve_goal = "Reservas de Valedouro abastecidas."
		missions.append({"title":"A Reserva de Valedouro", "state":"completed" if reserve_done else "active", "goal":reserve_goal, "reward":"180 ouro | 120 XP", "progress":[mini(5, int(reserve.get("Fragmento de madeira", 0)))+mini(3, int(reserve.get("Fragmento de rocha", 0))),8] if not reserve_done else []})
	if bool(profile.get("dungeon_claimed", false)) and str(profile.get("crypt_quest", "")) == "completed":
		var echo_stage: String = str(profile.get("bell_echo_quest", "locked"))
		var echo_goal: String = "Fala com Tessa para iniciar a investigacao."
		if echo_stage == "active":
			echo_goal = "Entrega a Tessa metal antigo: %d/3 na mochila." % mini(3, int(profile.get("inventory", {}).get("Fragmento de metal antigo", 0)))
		elif echo_stage == "completed":
			echo_goal = "As runas do Sino Partido foram decifradas."
		missions.append({"title":"O Eco do Sino Partido", "state":echo_stage, "goal":echo_goal, "reward":"180 XP | 240 ouro | 2 pocoes", "progress":[mini(3, int(profile.get("inventory", {}).get("Fragmento de metal antigo", 0))),3] if echo_stage == "active" else []})
	if str(profile.get("bell_echo_quest", "locked")) == "completed":
		var rune_stage: String = str(profile.get("rune_ruins_quest", "locked"))
		var rune_goal: String = "Fala com Tessa para iniciar."
		if rune_stage == "active":
			rune_goal = "Examina a pedra no portal das ruinas (E)."
		elif rune_stage == "ready":
			rune_goal = "Regressa a Tessa com a inscricao."
		elif rune_stage == "completed":
			rune_goal = "Inscricao runica entregue a Tessa."
		missions.append({"title":"As Pedras que Cantam", "state":rune_stage, "goal":rune_goal, "reward":"250 XP | 300 ouro"})
	if str(profile.get("rune_ruins_quest", "locked")) == "completed":
		var watch_stage: String = str(profile.get("rune_watch_quest", "locked"))
		var watch_goal: String = "Fala com Tessa para iniciar a vigilia."
		if watch_stage == "active":
			watch_goal = "Derrota saqueadores: %d/5." % mini(5, int(profile.get("rune_watch_kills", 0)))
		elif watch_stage == "ready":
			watch_goal = "Regressa a Tessa para receber a recompensa."
		elif watch_stage == "completed":
			watch_goal = "A inscricao runica foi protegida."
		missions.append({"title":"Vigilia das Runas", "state":watch_stage, "goal":watch_goal, "reward":"300 XP | 350 ouro", "progress":[mini(5, int(profile.get("rune_watch_kills", 0))),5] if watch_stage == "active" else []})
	var marks: Dictionary = profile.get("valedouro_marks", {})
	if str(marks.get("state", "")) == "completed":
		var sentinel_stage: String = str(profile.get("sentinel_quest", "locked"))
		var sentinel_goal: String = "Fala com Tessa para iniciar."
		if sentinel_stage == "active":
			sentinel_goal = "Derrota Sentinelas Runicas: %d/5." % mini(5, int(profile.get("sentinel_kills", 0)))
		elif sentinel_stage == "ready":
			sentinel_goal = "Regressa a Tessa para receber a recompensa."
		elif sentinel_stage == "completed":
			sentinel_goal = "As Sentinelas Runicas foram vencidas."
		missions.append({"title":"Sentinelas Runicas", "state":sentinel_stage, "goal":sentinel_goal, "reward":"280 XP | 320 ouro", "progress":[mini(5, int(profile.get("sentinel_kills", 0))),5] if sentinel_stage == "active" else []})
	if str(profile.get("sentinel_quest", "locked")) == "completed":
		var storm_stage: String = str(profile.get("storm_quest", "locked"))
		var storm_goal: String = "Fala com Tessa para iniciar."
		if storm_stage == "active":
			storm_goal = "Derrota o Guardiao do Sino Partido no Planalto da Tempestade."
		elif storm_stage == "ready":
			storm_goal = "Regressa a Tessa para receber a recompensa."
		elif storm_stage == "completed":
			storm_goal = "O Guardiao do Sino Partido foi derrotado."
		missions.append({"title":"O Guardiao do Sino Partido", "state":storm_stage, "goal":storm_goal, "reward":"500 XP | 600 ouro", "progress":[]})
	if not marks.is_empty():
		missions.append({"title":"Marcas de Valedouro", "state":marks["state"], "goal":marks["goal"], "reward":marks["reward"]})
	# MVP 1.0.7.6: active objectives first, ready-to-turn-in next, completed last.
	# Stable ordering within each state retains the original story progression.
	var ordered_missions: Array[Dictionary] = []
	for stage_group in [["active", "investigated"], ["ready"], ["locked", "not_started"], ["completed"]]:
		for mission_entry in missions:
			if str(mission_entry.get("state", "")) in stage_group:
				ordered_missions.append(mission_entry)
	missions = ordered_missions
	return missions

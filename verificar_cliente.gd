extends SceneTree

# Conta e carrega todos os PNG/WAV de client/assets (inclui assets/procedural, onde fica a arte
# procedural do cenario gerada por tools/procedural: chao da floresta, arbustos/rocha, arvores e interiores das casas). Minimo exigido: 180. Esperado: 383.
# Os 26 recursos procedurais de personagens/itens (Fases 1-4) foram arquivados em
# _arquivo/arte_procedural_personagens/ e ja nao contam. Ver docs/ARTE_PROCEDURAL.md.

func check_assets(folder: String) -> int:
	var count := 0
	for file in DirAccess.get_files_at(folder):
		if file.get_extension().to_lower() in ["png", "wav"]:
			if load(folder.path_join(file)) == null:
				return -1
			count += 1
	for sub in DirAccess.get_directories_at(folder):
		var n := check_assets(folder.path_join(sub))
		if n < 0:
			return -1
		count += n
	return count

func _initialize():
	var count := check_assets("res://assets")
	print("Recursos carregados: ", count)
	var arte = load("res://scripts/procedural_art.gd")
	print("Arte procedural: ", "ligada" if arte != null and arte.ativa() else "desligada")
	if count < 180:
		quit(1)
		return
	var scene = load("res://main.tscn")
	if scene == null:
		quit(1)
		return
	var script = load("res://scripts/main.gd")
	if scene.can_instantiate() and script != null and script.can_instantiate():
		print("TRONO_CENA_OK")
		quit(0)
	else:
		quit(1)

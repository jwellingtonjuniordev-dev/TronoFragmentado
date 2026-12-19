extends SceneTree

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

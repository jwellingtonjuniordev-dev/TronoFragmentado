# Grava as vestes dos heróis (WornOutfits.build sobre a base masculina desarmada) em PNG,
# para tools/encaixes/heroina_trajes.py as adaptar às heroínas.
# godot --headless --path client --script res://../tests/dump_overlays.gd   (OUT_DIR=<pasta>)
extends SceneTree

const WornOutfits := preload("res://scripts/worn_outfits.gd")


func _initialize() -> void:
	var out_dir := OS.get_environment("OUT_DIR")
	if out_dir == "":
		out_dir = "user://overlays"
	DirAccess.make_dir_recursive_absolute(out_dir)
	var body: Texture2D = load("res://assets/visual110/hero_unarmed_detailed.png")
	var index := ""
	var n := 0
	for item: String in WornOutfits.DESIGNS:
		var design: Array = WornOutfits.DESIGNS[item]
		var combat_class := "Guerreiro"
		if item.begins_with("Colete") and item != "Colete do Salgueiro":
			combat_class = "Arqueiro"
		elif item.begins_with("Manto") or item.begins_with("Veste"):
			combat_class = "Mago"
		var tex: Texture2D = WornOutfits.build(body, item, combat_class)
		if tex == null:
			continue
		tex.get_image().save_png("%s/%02d.png" % [out_dir, n])
		index += "%02d|%s|%s|%s\n" % [n, item, combat_class, design[0]]
		n += 1
	var f := FileAccess.open(out_dir.path_join("index.txt"), FileAccess.WRITE)
	f.store_string(index)
	f.close()
	print("Vestes gravadas: ", n, " em ", out_dir)
	quit()

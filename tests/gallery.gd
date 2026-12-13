# Use a graphical Godot session with REVIEW_DIR pointing to a temporary directory.
extends SceneTree

class Studio:
	extends "res://scripts/main.gd"
	var gallery_mode := false
	func _draw():
		if not gallery_mode:
			super._draw()

func _initialize():
	run.call_deferred()

func run():
	var g = Studio.new()
	root.add_child(g)
	g.set_process(false)
	for child in g.get_children():
		if child is CanvasItem or child is CanvasLayer:
			child.hide()
	g.login_authorized = true
	g.player_id = "me"
	g.profile = {"name":"Nara","level":12,"attribute_points":55,"combat_class":"Arqueiro","inventory":{"Pele de lobo":2}}
	g.players["me"]={"x":480,"y":500}
	var i = 0
	for c in [["Guerreiro","Lamina","Escudo","Armadura"],["Arqueiro","Arco","Aljava","Colete"],["Mago","Cajado","Orbe","Manto"]]:
		for d in ["down","up","left","right"]:
			i+=1
			g.players[str(i)]={"id":str(i),"x":380+((i-1)%4)*100,"y":630+floor((i-1)/4.0)*105,"facing":d,"combat_class":c[0],"equipment":{"weapon":c[1]+" do Sino Partido","offhand":c[2]+" do Sino Partido","armor":c[3]+" do Sino Partido"}}
	var gallery := func():
		g.draw_set_transform(Vector2.ZERO)
		g.draw_rect(Rect2(0,0,960,640),Color("142327"))
		var font = ThemeDB.fallback_font
		for j in 4:
			g.draw_string(font,Vector2(190+j*185,49),["Frente","Costas","Esquerda","Direita"][j],HORIZONTAL_ALIGNMENT_CENTER,180,22,Color("eac77e"))
		for j in 12:
			var actor = g.players[str(j+1)]
			var x = 190+(j%4)*185
			var y = 75+int(j/4)*185
			g.draw_rect(Rect2(x,y,180,180),Color("294144") if j%2==0 else Color("263c41"))
			if j%4==0:
				g.draw_string(font,Vector2(26,y+100),actor.combat_class,HORIZONTAL_ALIGNMENT_LEFT,155,25,Color("f6ecd1"))
			g._draw_equipped_hero(Vector2(x+90,y+162),actor.facing,false,0.0,Vector2(124,148),0.0,Vector2.ZERO,actor)
	var updated = g.has_method("_open_chat")
	var dest = OS.get_environment("REVIEW_DIR") + ("/new" if updated else "/old")
	for mode in ["classes","city","stats","forge","forest","npc","history","guild","chat","drop","bag"]:
		g.gallery_mode = mode=="classes"
		if g.gallery_mode: g.draw.connect(gallery)
		if mode=="city":
			g.draw.disconnect(gallery)
			g.players={"me":{"x":490,"y":440}}
		g.show_inventory=mode=="bag"
		g.show_attributes=mode=="stats"
		g.show_shop=mode=="forge"
		g.camera_offset=Vector2.ZERO
		match mode:
			"classes": g.camera_offset=Vector2(50,440)
			"forest": g.camera_offset=Vector2(960,640)
			"npc": g.camera_offset=Vector2(270,195)
		g.profile.chest_cooldowns={"forest_ancient_02":Time.get_unix_time_from_system()+200}
		g.ledger.visible=mode=="history"
		if mode=="history":
			g.profile.journal=OS.get_environment("REVIEW_LOG")
			g.profile.options={"history":"Voltar à campanha"}
			g._refresh_journal()
		if updated:
			g.plaza.hide()
			if mode in ["chat","guild"]:
				g._open_chat(mode=="guild")
				if mode=="chat":
					g.plaza.receive("Mundial","Aldor","Quem vai à Cripta?")
					g.plaza.receive("Mundial","Nara","Encontro na praça!")
			g.ground_items=[{"x":433,"y":441,"item":"Pele de lobo"}] if mode=="drop" else []
		for frame in 3:
			g.queue_redraw()
			await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png(dest+mode+".png")
	quit()

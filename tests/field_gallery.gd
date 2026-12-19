extends SceneTree
class Studio:
	extends "res://scripts/main.gd"
	var overview := false
	func _draw():
		if overview:
			trail.paint(self,true)
		else:
			super._draw()

func _initialize():
	run.call_deferred()
func run():
	var g = Studio.new()
	root.add_child(g)
	g.set_process(false)
	for child in g.get_children():
		if child is CanvasItem or child is CanvasLayer: child.hide()
	g.login_authorized = true
	g.player_id = "me"
	g.profile = {"name":"Nara","level":12,"combat_class":"Arqueiro","equipment":{"weapon":"Arco do Sino Partido","armor":"Colete do Sino Partido","offhand":"Aljava do Sino Partido"}}
	var folder = OS.get_environment("REVIEW_DIR")
	for region in ["vale","serra"]:
		g.overview=false
		root.size=Vector2i(960,640)
		var rows = ["..#...X",".#..##.","...#...","##...#.","....#.."] if region=="vale" else [".#....X","...##.#","##.#...","...##.#",".#....#"]
		g.profile.merge({"hp":300,"max_hp":300})
		for stage in [0,1,3]:
			var pos = [[566,432],[517,635],[],[1300,325]][stage]
			var data={"inside":stage==0,"stage":stage,"life":[110,125,300] if region=="serra" else [85,100,240],"region":region,"cell":[0,4],"pos":pos,"rows":rows,"tip":"","duo":false}
			var packet={"expedition":data,"field":data,"board":[]}
			g.trail.sync(g,packet)
			g.field.sync(packet)
			g.field.feet=g.field.target
			g.field.tick(g,0.01)
			for j in 3:
				g.queue_redraw()
				await RenderingServer.frame_post_draw
			root.get_texture().get_image().save_png(folder+"/"+region+"-campo"+str(stage)+".png")
	quit()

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
		var start = Time.get_ticks_msec()
		for coord in [[0,4],[2,2],[4,2],[6,0],[3,4],[2,1],[4,0]]:
			if rows[coord[1]][coord[0]]=="#": continue
			g.trail.sync(g,{"expedition":{"region":region,"cell":coord},"board":rows})
			g.trail.feet=g.trail.target
			g.trail.tick(g,0.01)
			if coord==[0,4]: print(region," init ",Time.get_ticks_msec()-start)
			for j in 3:
				g.queue_redraw()
				await RenderingServer.frame_post_draw
			root.get_texture().get_image().save_png(folder+"/"+region+str(coord[0])+str(coord[1])+".png")
		g.overview=true
		root.size=Vector2i(1800,1160)
		g.trail.camera=Vector2.ZERO
		for j in 3:
			g.queue_redraw()
			await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png(folder+"/"+region+".png")
	quit()

extends RefCounted

const ART := preload("res://assets/expeditions/hamlets.png")
const STEP := Vector2(220,172)
const START := Vector2(240,230)
const WORLD := Vector2(1800,1160)
const GOAL := Vector2i(6,0)
const DIR := {Vector2i.RIGHT:"Leste",Vector2i.UP:"Norte",Vector2i.LEFT:"Oeste",Vector2i.DOWN:"Sul"}
const FACE := {Vector2i.RIGHT:"right",Vector2i.UP:"up",Vector2i.LEFT:"left",Vector2i.DOWN:"down"}
const MINI := Vector2(805,69)
var region := ""
var rows := []
var at := Vector2i.ZERO
var feet := Vector2.ZERO
var camera := Vector2.ZERO
var facing := "right"
var route := []
var waiting := false
var walking := false
var ground: Texture2D
var props := []
var bridges := []
var lights := []
var clock := 0.0
var cache := {}
var target := Vector2.ZERO
var snow := false

func pos(c: Vector2i) -> Vector2:
	return START+Vector2(c)*STEP

func valid(c: Vector2i) -> bool:
	return c.y>=0 and c.y<rows.size() and c.x>=0 and c.x<7 and rows[c.y][c.x]!="#"

func sync(g, data: Dictionary) -> void:
	var trip: Dictionary = data.get("expedition",{})
	var key := str(trip.get("region",""))
	if key.is_empty():
		region = ""
		route.clear()
		waiting = false
		return
	var coord: Array = trip.cell
	var next := Vector2i(coord[0],coord[1])
	if key!=region:
		region = key
		snow = key=="serra"
		at = next
		feet = pos(at)
		route.clear()
		waiting = false
		facing = "right"
		rows = data.get("field",{}).get("rows",data.board).duplicate()
		g.ledger.hide()
		g.auto_combat = false
		g.nav_active = false
		g.manual_click_route = false
		g.auto_target_id = ""
		g.show_inventory = false
		g.show_shop = false
		g.show_dialog = false
		g.show_attributes = false
		g.show_quests = false
		build(g)
	elif next!=at:
		facing = FACE.get(next-at,facing)
		at = next
		waiting = false
	target = pos(at)
	camera = (feet-Vector2(480,350)).clamp(Vector2.ZERO,WORLD-Vector2(960,640))

func path_to(dest: Vector2i) -> Array:
	if not valid(dest): return []
	var queue := [at]
	var prev := {at:at}
	while not queue.is_empty():
		var c: Vector2i = queue.pop_front()
		if c==dest:
			var result := []
			while c!=at:
				result.push_front(c)
				c = prev[c]
			return result
		for d in DIR:
			var n: Vector2i = c+d
			if valid(n) and not prev.has(n):
				prev[n] = c
				queue.append(n)
	return []

func interact(g) -> void:
	if waiting or feet!=target: return
	if at==GOAL:
		waiting = true
		g._journal_action("collect")
	else:
		route = path_to(GOAL)

func input(g, event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo:
		if event.keycode==KEY_E:
			interact(g)
		elif event.keycode==KEY_ESCAPE:
			route.clear()
		elif event.keycode==KEY_F5:
			g._open_chat()
		else:
			var keys := {KEY_W:Vector2i.UP,KEY_S:Vector2i.DOWN,KEY_A:Vector2i.LEFT,KEY_D:Vector2i.RIGHT,KEY_UP:Vector2i.UP,KEY_DOWN:Vector2i.DOWN,KEY_LEFT:Vector2i.LEFT,KEY_RIGHT:Vector2i.RIGHT}
			if keys.has(event.keycode):
				route.clear()
				var dest: Vector2i = at+keys[event.keycode]
				if valid(dest): route.append(dest)
	elif event is InputEventMouseButton and event.pressed and event.button_index==MOUSE_BUTTON_LEFT:
		var mouse: Vector2 = event.position
		if mouse.y>=568:
			if mouse.x>760: interact(g)
			return
		if waiting: return
		var cell := Vector2i(((mouse+camera-START)/STEP).round())
		if Rect2(MINI,Vector2(133,95)).has_point(mouse):
			cell = Vector2i(((mouse-MINI)/19).floor())
		if cell==GOAL and at==GOAL: interact(g)
		else: route = path_to(cell)

func tick(g,delta: float) -> void:
	clock += delta
	feet = feet.move_toward(target,delta*216)
	walking = feet!=target
	camera = (feet-Vector2(480,350)).clamp(Vector2.ZERO,WORLD-Vector2(960,640))
	if walking or waiting: return
	var vector := Vector2i(int(Input.is_physical_key_pressed(KEY_D) or Input.is_key_pressed(KEY_RIGHT))-int(Input.is_physical_key_pressed(KEY_A) or Input.is_key_pressed(KEY_LEFT)),int(Input.is_physical_key_pressed(KEY_S) or Input.is_key_pressed(KEY_DOWN))-int(Input.is_physical_key_pressed(KEY_W) or Input.is_key_pressed(KEY_UP)))
	if vector.x!=0: vector.y=0
	if vector!=Vector2i.ZERO:
		route.clear()
		if valid(at+vector): route.append(at+vector)
	if not route.is_empty():
		var n: Vector2i = route.pop_front()
		if DIR.has(n-at) and valid(n):
			waiting = true
			g._journal_action("step:"+str(DIR[n-at]))
		else: route.clear()

func sprite(tex: Texture2D,p: Vector2,w: float,h: float,idx := -1) -> void:
	props.append([p,tex,w,h,idx])

func building(idx: int,p: Vector2,w: float) -> void:
	sprite(ART,p,w,w,idx)

func build(g) -> void:
	props.clear()
	bridges.clear()
	lights.clear()
	if cache.has(region):
		ground=cache[region][0]
		props=cache[region][1].duplicate()
		bridges=cache[region][2].duplicate()
		lights=cache[region][3].duplicate()
		return
	var rng := RandomNumberGenerator.new()
	rng.seed = 1811 if snow else 411
	var noise := FastNoiseLite.new()
	noise.seed = rng.randi_range(0,10000)
	noise.frequency = 0.048
	var tile := Image.create_empty(900,580,false,Image.FORMAT_RGB8)
	var grass := Color("93a9af") if snow else Color("46734f")
	var dirt := Color("9b9083") if snow else Color("bb935f")
	var stream := Color("386584") if snow else Color("206b72")
	for y in 580:
		var bank := 395.0+sin(y*0.037)*5+sin(y*0.014)*5
		for x in 900:
			var v := noise.get_noise_2d(x,y)
			var col := grass
			if snow: col=grass.lerp(Color("dbe7ee"),clampf(0.65+v*1.5,0,1))
			elif v< -0.25: col=grass.darkened(0.13)
			var edge := absf(x-bank)+v*5
			if edge<35:
				col=stream.lerp(Color("79c3ba"),clampf(edge/32.0-0.42,0,1))
				if edge>31: col=Color("51635f")
			elif edge<38: col=Color("bdbaa0")
			else:
				var c := Vector2i(roundi((x-120.0)/110.0),roundi((y-115.0)/86.0))
				if valid(c):
					var dx := x-120-c.x*110
					var dy := y-115-c.y*86
					var dist := sqrt(float(dx*dx+dy*dy))
					if valid(c+Vector2i(signi(dx),0)) and dx!=0: dist=minf(dist,absf(dy))
					if valid(c+Vector2i(0,signi(dy))) and dy!=0: dist=minf(dist,absf(dx))
					var margin := dist+v*5+rng.randf_range(-1,1)
					if margin<17: col=dirt if margin<14 else dirt.darkened(0.16)
					elif margin<20: col=grass.darkened(0.23)
			var shade := floorf((v*0.13+rng.randf_range(-0.035,0.035))*28)/28.0
			tile.set_pixel(x,y,col.lightened(shade) if shade>0 else col.darkened(-shade))
	for i in 1800:
		var x := rng.randi_range(1,896)
		var y := rng.randi_range(2,577)
		var col := tile.get_pixel(x,y)
		if col.g>col.r or col.b>col.r:
			if abs(x-395)<54: continue
			tile.fill_rect(Rect2i(x,y,1,2),col.darkened(0.24))
			tile.set_pixel(x+1,y-1,col.lightened(0.17))
			if i%6==0: tile.set_pixel(x,y-1,Color("eedaa6") if i%12 else Color("bd9be0"))
		else: tile.fill_rect(Rect2i(x,y,3,1),col.darkened(0.14))
	ground=ImageTexture.create_from_image(tile)
	for y in 5:
		if valid(Vector2i(2,y)) and valid(Vector2i(3,y)):
			bridges.append(pos(Vector2i(2,y))+Vector2(110,0))
	var trees := [g.visual_tree_pine,g.visual_tree_pine,g.visual_tree_autumn] if snow else [g.visual_tree_oak,g.visual_tree_blossom,g.visual_tree_autumn,g.visual_tree_oak]
	for i in 315:
		var p := Vector2(rng.randf_range(0,1800),rng.randf_range(28,1180))
		if p.x>135 and p.x<1660 and p.y>140 and p.y<1050: continue
		if absf(p.x-790)<58: continue
		var h := rng.randf_range(90,158)
		sprite(trees[rng.randi()%trees.size()],p,h*0.78,h)
	for y in 5:
		for x in 7:
			var c := Vector2i(x,y)
			var p := pos(c)
			if not valid(c):
				if snow:
					if c==Vector2i(1,0): building(4,p+Vector2(0,75),205)
					elif c==Vector2i(4,1): sprite(g.visual_house_townhall,p+Vector2(0,56),191,139)
					elif c in [Vector2i(0,2),Vector2i(4,3)]:
						building(5,p+Vector2(-20,46),120)
						sprite(g.visual_tree_pine,p+Vector2(50,66),74,98)
					elif c==Vector2i(3,2): sprite(g.visual_house_guild,p+Vector2(0,65),176,127)
					elif c==Vector2i(1,4): sprite(g.visual_house_workshop,p+Vector2(0,63),157,146)
					else: building(3,p+Vector2(0,72),190)
				else:
					if c==Vector2i(2,0): building(1,p+Vector2(0,72),195)
					elif c in [Vector2i(1,1),Vector2i(5,3)]: sprite(g.visual_house_guild,p+Vector2(0,65),192,142)
					elif c==Vector2i(1,3): sprite(g.visual_house_cottage,p+Vector2(0,74),156,153)
					elif c==Vector2i(3,3): sprite(g.visual_house_workshop,p+Vector2(0,68),161,147)
					else: building(0,p+Vector2(0,75),188)
			if x<6 and y<4 and x!=2:
				var grove := p+STEP*0.5
				for k in rng.randi_range(1,3):
					var h := rng.randf_range(64,111)
					sprite(trees[rng.randi()%trees.size()],grove+Vector2(k*24-24,rng.randf_range(6,30)),h*0.82,h)
			if valid(c) and (x+y)%3==0:
				lights.append(p+Vector2(-45,46))
	# Landmarks along the two approaches. Their roots stay outside the roads.
	building(5 if snow else 2,pos(GOAL)+Vector2(0,-29),177)
	for i in 145:
		var c := Vector2i(rng.randi_range(0,6),rng.randi_range(0,4))
		if not valid(c): continue
		var p := pos(c)+Vector2(rng.randf_range(-81,81),rng.randf_range(60,77)*(1 if i%2 else -1))
		if absf(p.x-790)<90 or absf(p.x-pos(c).x)<53 or p.distance_to(pos(GOAL))<138: continue
		var r := rng.randf_range(18,33)
		sprite(g.visual_decor_reference,p,r,r,-2)
	props.sort_custom(func(a,b): return a[0].y<b[0].y)
	cache[region]=[ground,props.duplicate(),bridges.duplicate(),lights.duplicate()]

func bridge(g,b: Vector2) -> void:
	g.draw_rect(Rect2(b-Vector2(85,31),Vector2(170,69)),Color("282535"))
	for i in 15:
		var p := b+Vector2(-83+i*11,-29+sin(i)*2)
		g.draw_rect(Rect2(p,Vector2(10,58)),Color("a97248") if i%2 else Color("be8653"))
		g.draw_line(p,p+Vector2(0,55),Color("e0ac6d"),2)
		g.draw_line(p+Vector2(6,10),p+Vector2(6,42),Color("805437"),1)
	for side in [-1,1]:
		var a := b+Vector2(-84,side*27-8)
		g.draw_line(a,a+Vector2(167,0),Color("553a33"),7)
		g.draw_line(a-Vector2(0,2),a+Vector2(167,-2),Color("d89b64"),2)
		for j in 5:
			var p := a+Vector2(j*41,-7)
			g.draw_rect(Rect2(p,Vector2(7,18)),Color("55342a"))
			g.draw_rect(Rect2(p,Vector2(7,5)),Color("e6b369"))

func label(g,p: Vector2,s: String,size: int,col: Color,width: int) -> void:
	g.draw_string(ThemeDB.fallback_font,p,s,HORIZONTAL_ALIGNMENT_LEFT,width,size,col)

func shadow(g,p: Vector2,r: float) -> void:
	g.draw_set_transform(p-camera,0.0,Vector2(1,0.28))
	g.draw_circle(Vector2.ZERO,r,Color(0,0,0,0.21))
	g.draw_set_transform(-camera)

func paint(g,overview := false) -> void:
	g.draw_set_transform(-camera)
	g.draw_texture_rect(ground,Rect2(Vector2.ZERO,WORLD),false)
	for i in 160:
		var y := fposmod(i*71+clock*17,1160)
		var x := 790+10*sin(y*0.0185)+10*sin(y*0.007)+sin(15*i+clock)*49
		g.draw_line(Vector2(x,y),Vector2(x+8+i%12,y),Color("c4ffff65"),2)
	for b in bridges: bridge(g,b)
	for p in lights:
		g.draw_rect(Rect2(p-Vector2(2,34),Vector2(5,34)),Color("493329"))
		g.draw_rect(Rect2(p-Vector2(6,41),Vector2(13,15)),Color("48312c"))
		g.draw_rect(Rect2(p-Vector2(4,39),Vector2(9,10)),Color("ffe5a0"))
		g.draw_circle(p-Vector2(0,34),16,Color("ffb44822"))
	for c in route:
		g.draw_circle(pos(c),6,Color("533822"))
		g.draw_circle(pos(c),4,Color("f5db88"))
	for entry in props:
		var p: Vector2 = entry[0]
		var size := Vector2(entry[2],entry[3])
		var box := Rect2(p-Vector2(size.x/2,size.y),size)
		if not overview and not box.intersects(Rect2(camera,Vector2(960,640))): continue
		var idx: int = entry[4]
		shadow(g,p-Vector2(0,size.y*0.14 if idx>=0 else 4),size.x*0.36)
		if idx==-2:
			var src := Rect2(232,0,63,75) if snow else Rect2(63,0,58,75)
			g.draw_texture_rect_region(entry[1],box,src)
		elif idx<0:
			g.draw_texture_rect(entry[1],box,false,Color("c4d6e5") if snow else Color.WHITE)
		else:
			var crop := Rect2((idx%3)*512,512 if idx>=3 else 0,512,512)
			if idx==4: crop=Rect2(512,501,512,523)
			if idx==1: crop.size.y=500
			g.draw_texture_rect_region(ART,box,crop)
	if overview:
		g.draw_set_transform(Vector2.ZERO)
		return
	var end := pos(GOAL)
	g.draw_arc(end,25+sin(clock*3)*3,0,TAU,32,Color("ffe184"),3)
	for j in 8:
		var a := clock+j*TAU/8
		g.draw_circle(end+Vector2(cos(a)*24,sin(a)*12-24),2,Color("ffedb5"))
	for id in g.players:
		var actor: Dictionary = g.players[id]
		var info: Dictionary = actor.get("expedition",{})
		if id!=g.player_id and info.get("region","")==region and not info.get("free",false):
			var other := pos(Vector2i(info.cell[0],info.cell[1]))+Vector2(28,0)
			g._draw_equipped_hero(other+Vector2(0,8),"down",false,0,Vector2(62,74),clock,-camera,actor)
	shadow(g,feet,13)
	g._draw_equipped_hero(feet+Vector2(0,8),facing,walking,0,Vector2(62,74),clock,-camera,g.profile)
	g.draw_set_transform(Vector2.ZERO)
	if not snow:
		for i in 11:
			var wisp := Vector2(fposmod(i*395.1+clock*7-camera.x*0.25,1430)-220,fposmod(i*193.0-camera.y*0.15,700))
			g.draw_set_transform(wisp,0.0,Vector2(1,0.15))
			for j in 6:
				g.draw_circle(Vector2.ZERO,210-j*27,Color("cbe9df06"))
		g.draw_set_transform(Vector2.ZERO)
	for i in 70:
		var x := fposmod(i*137.1+clock*(9 if snow else 3),960)
		var y := fposmod(i*233.7+clock*(23 if snow else -6),640)
		g.draw_circle(Vector2(x,y),1+i%2,Color("edf7ff95") if snow else Color("f5f79983"))
	var gold := Color("f9d590")
	var ink := Color("10222bf5")
	g.draw_rect(Rect2(0,0,960,49),ink)
	g.draw_line(Vector2(0,49),Vector2(960,49),Color("af905d"),2)
	label(g,Vector2(18,31),"SERRA DO ECO" if snow else "VALE DAS BRUMAS",20,gold,250)
	label(g,Vector2(265,30),"Cristal sonoro  ·  Lapidação" if snow else "Resina lunar  ·  Alquimia",15,Color("d4ede1"),358)
	label(g,Vector2(621,30),"F4  Diário     F5  Chat",14,gold,175)
	g.draw_rect(Rect2(MINI-Vector2(6,6),Vector2(145,107)),ink)
	for y in 5:
		for x in 7:
			var c := Vector2i(x,y)
			var p := MINI+Vector2(x,y)*19
			g.draw_rect(Rect2(p,Vector2(18,18)),Color("58796f") if valid(c) else Color("28393e"))
			if c==GOAL: g.draw_circle(p+Vector2(9,9),7,gold)
			if c==at: g.draw_circle(p+Vector2(9,9),5,Color("82ffea"))
	g.draw_rect(Rect2(0,568,960,72),ink)
	g.draw_line(Vector2(0,568),Vector2(960,568),Color("be9b63"),2)
	var hint := "Halen precisa da resina do salgueiro para selar a ponte antes da chuva."
	if snow: hint = "Elira ouviu o sino sob a serra. Procura o cristal entre as rochas."
	if at.x<=3 and at.y<=2 and not snow: hint = "O moinho ainda gira. A água leva folhas do salgueiro para sul."
	if at.y<2 and snow: hint = "O bronze vibra na torre. O eco mais forte vem de leste."
	if at==GOAL: hint = "Entrega a expedição para receber o recurso e 5 de reputação."
	label(g,Vector2(18,596),hint,16,gold,730)
	label(g,Vector2(18,623),"WASD / setas ou clique para andar    ·    Esc cancela a rota    ·    F4 para abandonar",14,Color("d6e6e1"),732)
	g.draw_rect(Rect2(762,581,180,46),Color("356257"))
	g.draw_rect(Rect2(762,581,180,46),gold,false,1)
	label(g,Vector2(782,610),"E   Entregar" if at==GOAL else "E   Seguir trilho",16,gold,157)

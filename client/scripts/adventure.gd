extends RefCounted

const ART := preload("res://assets/expeditions/wardens.png")
const ROOMS := preload("res://assets/expeditions/rooms.png")
const CUTS := [Rect2(85,110,359,345),Rect2(444,3,580,505),Rect2(1100,5,362,470),
	Rect2(54,594,366,412),Rect2(420,516,609,504),Rect2(1029,518,457,503)]
const FOES := [Vector2(650,565), Vector2(1060,625), Vector2(1420,245)]
const HOME := Vector2(240,918)
const LINK := Vector2(1450,828)
const NPC := Vector2(480,345)
const EXIT := Vector2(480,545)
const GOLD := Color("ffda86")
const PANEL := Color("101d26ed")
var data := {}
var feet := Vector2.ZERO
var target := Vector2.ZERO
var elapsed := 0.0
var swing := 0.0
var face := "up"
# Navegação por clique: A* numa grelha de 20 px que espelha adventure.walkable() do servidor.
const NAV := 20.0
var nav: AStarGrid2D
var nav_key := ""
var route: Array[Vector2] = []
var stall := 0.0
var last_feet := Vector2.ZERO
var arrow_key := ""
var arrow_aim := Vector2.ZERO

func walkable(x: float, y: float) -> bool:
	if data.get("inside", false):
		return x >= 185 and x <= 775 and y >= 315 and y <= 550
	var rows: Array = data.get("rows", [])
	if x < 150 or x > 1650 or y < 175 or y > 995:
		return false
	if absf(x-790) < 68:
		for i in rows.size():
			if str(rows[i]).substr(2,2) == ".." and absf(y-230-i*172) <= 23:
				return true
		return false
	for i in rows.size():
		var row := str(rows[i])
		for j in row.length():
			if row[j] == "#" and absf(y-230-i*172) <= 63 and absf(x-240-j*220) <= 84:
				return false
	return true

func build_nav() -> void:
	var key := "%s|%s" % [data.get("region",""), data.get("inside",false)]
	if key == nav_key and nav != null:
		return
	nav_key = key
	nav = AStarGrid2D.new()
	nav.region = Rect2i(0, 0, 90, 56)
	nav.cell_size = Vector2(NAV, NAV)
	nav.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
	nav.update()
	for cy in 56:
		for cx in 90:
			var c := Vector2(cx*NAV, cy*NAV)
			# Margem de 6 px: o corpo não raspa nas casas nem na margem do rio.
			var open := walkable(c.x, c.y)
			for o in [Vector2(6,0), Vector2(-6,0), Vector2(0,6), Vector2(0,-6)]:
				open = open and walkable(c.x+o.x, c.y+o.y)
			nav.set_point_solid(Vector2i(cx, cy), not open)

func nearest_open(c: Vector2i) -> Vector2i:
	var best := Vector2i(-1, -1)
	var dist := INF
	for y in range(maxi(0, c.y-6), mini(56, c.y+7)):
		for x in range(maxi(0, c.x-6), mini(90, c.x+7)):
			if not nav.is_point_solid(Vector2i(x, y)) and Vector2(x-c.x, y-c.y).length_squared() < dist:
				dist = Vector2(x-c.x, y-c.y).length_squared()
				best = Vector2i(x, y)
	return best

func plan(to: Vector2) -> Array[Vector2]:
	build_nav()
	var out: Array[Vector2] = []
	var a := nearest_open(Vector2i(roundi(target.x/NAV), roundi(target.y/NAV)))
	var b := nearest_open(Vector2i(roundi(to.x/NAV), roundi(to.y/NAV)))
	if a.x < 0 or b.x < 0:
		return out
	for point in nav.get_point_path(a, b):
		out.append(point)
	if not out.is_empty() and walkable(to.x, to.y):
		out[out.size()-1] = to
	return out

func point(pair) -> Vector2:
	return Vector2(pair[0],pair[1])

func sync(packet):
	var fresh = packet.get("field",{})
	if not fresh.is_empty():
		target = point(fresh.pos)
		if fresh.region!=data.get("region") or fresh.inside!=data.get("inside"):
			feet = target
			route.clear()
	data = fresh

func input(g,event):
	if event is InputEventKey and event.pressed and not event.echo:
		if event.keycode==KEY_F5: g._open_chat()
		if event.keycode in [KEY_E,KEY_R]:
			g._plaza_send({"type":"adventure","action":"use" if event.keycode==KEY_E else "ritual"})
		if event.keycode==KEY_ESCAPE:
			route.clear()
	elif event is InputEventMouseButton and event.pressed and event.button_index==MOUSE_BUTTON_LEFT and not data.is_empty():
		var camera: Vector2 = g.trail.camera
		route = plan(event.position + camera)
		stall = 0.0

func tick(g,delta):
	elapsed += delta
	swing -= delta
	g.trail.clock += delta
	var x := int(Input.is_key_pressed(KEY_D))-int(Input.is_key_pressed(KEY_A))
	var y := int(Input.is_key_pressed(KEY_S))-int(Input.is_key_pressed(KEY_W))
	if x or y:
		route.clear()  # WASD cancela a rota, como em Valedouro
	elif not route.is_empty():
		while not route.is_empty() and target.distance_to(route[0]) < 9.0:
			route.pop_front()
		if not route.is_empty():
			var d := target.direction_to(route[0])
			# O servidor só aceita -1, 0 ou 1 por eixo; ignora o eixo quase parado.
			x = int(signf(d.x)) if absf(d.x) > 0.38 else 0
			y = int(signf(d.y)) if absf(d.y) > 0.38 else 0
			stall = stall + delta if target.distance_to(last_feet) < 0.5 else 0.0
			last_feet = target
			if stall > 0.8:
				route = plan(route[route.size()-1])
				stall = 0.0
	if elapsed>=0.045 and (x or y):
		elapsed=0
		face = ("left" if x<0 else "right") if x else ("up" if y<0 else "down")
		g._plaza_send({"type":"adventure","action":"move","dx":x,"dy":y})
		data.tip=""
	if swing<=0 and Input.is_key_pressed(KEY_SPACE):
		swing=0.39
		g._plaza_send({"type":"adventure","action":"attack"})
	feet=feet.move_toward(target,delta*275)
	g.trail.camera=Vector2.ZERO if data.inside else (feet-Vector2(480,350)).clamp(Vector2.ZERO,Vector2(840,520))

func label(g,p:Vector2,s:String):
	var width := ThemeDB.fallback_font.get_string_size(s,HORIZONTAL_ALIGNMENT_LEFT,-1,14).x+18
	g.draw_rect(Rect2(p-Vector2(width/2,17),Vector2(width,23)),PANEL)
	g.draw_string(ThemeDB.fallback_font,p-Vector2(width/2-9,0),s,HORIZONTAL_ALIGNMENT_LEFT,-1,14,GOLD)

func portal(g,p,s):
	for i in 3:
		g.draw_arc(p,21+i*4,0,TAU,36,Color(0.35,0.93,1,1-i*.28),2)
	for i in 7:
		g.draw_circle(p+Vector2.from_angle(i*TAU/7+Time.get_ticks_msec()*.002)*26,2,GOLD)
	label(g,p+Vector2(0,51),s)

func gates(g):
	portal(g,Vector2(410,410),"V · Brumas")
	portal(g,Vector2(580,410),"V · Serra")

func actor(g,p:Vector2,index:int,h:float,title:String):
	var cut:Rect2=CUTS[index]
	var size:=Vector2(h*cut.size.aspect(),h)
	g.trail.shadow(g,p,22)
	g.draw_texture_rect_region(ART,Rect2(p-Vector2(size.x/2,h),size),cut)
	label(g,p-Vector2(0,h+12),title)

func paint(g):
	var snow:bool=data.region=="serra"
	var door:=Vector2(460 if snow else 680,318)
	var house:="Campanário" if snow else "Moinho"
	var who:="Irmão Oren" if snow else "Lina"
	var names:=["Golem de geada","Golem de quartzo","Cavaleiro do Badalo"] if snow else ["Lobo de musgo","Lobo da cheia","Salgueiro Voraz"]
	var stage:=int(data.stage)
	var camera:Vector2=g.trail.camera
	var goal:=door
	var objective:=house+" · Fala com "+who
	if data.inside:
		g.draw_texture_rect_region(ROOMS,Rect2(0,0,960,640),Rect2(0,724 if snow else 0,1086,724))
		actor(g,NPC,5 if snow else 2,93,who+" · E")
		label(g,EXIT,"E · Sair")
		goal=NPC
	else:
		g.trail.paint(g,true)
		g.draw_set_transform(-camera)
		portal(g,HOME,"E · Valedouro")
		portal(g,LINK,"E · Brumas" if snow else "E · Serra")
		label(g,door,"E · "+house)
	if stage in [1,2,3]:
		objective="Caça %d/3 · %s" % [stage,names[stage-1]]
		goal=EXIT if data.inside else FOES[stage-1]
		if not data.inside:
			actor(g,goal,(3 if snow else 0)+int(stage==3),129 if stage==3 else 78,names[stage-1]+" · "+str(int(data.life[stage-1]))+" PV")
	elif stage==4:
		objective="Recolhe a armadura com "+who
	elif stage==5:
		objective="Sinos em uníssono · R em dupla junto a "+who
		if data.duo:
			objective="Ritual concluído · Regresso"
			goal=EXIT if data.inside else HOME
	for id in g.players:
		var player=g.players[id]
		var info=player.get("expedition",{})
		if id!=g.player_id and info.get("free",false) and info.region==data.region and info.inside==data.inside:
			g._draw_equipped_hero(point(info.pos)+Vector2(16,8),"down",false,0,Vector2(62,74),g.trail.clock,-camera,player)
	g.trail.shadow(g,feet,14)
	g._draw_equipped_hero(feet+Vector2(0,8),face,feet!=target,maxf(0,swing-.16),Vector2(62,74),g.trail.clock,-camera,g.profile)
	if not data.inside and (feet.x-790)*(goal.x-790)<0 and absf(feet.x-790)>68:
		var bridge:Vector2=g.trail.bridges[0]
		for b in g.trail.bridges:
			if feet.distance_to(b)+goal.distance_to(b)<feet.distance_to(bridge)+goal.distance_to(bridge): bridge=b
		goal=bridge
		objective+=" · Ponte"
	for c in route:
		g.draw_circle(c, 3, Color(1, 0.85, 0.5, 0.55))
	if goal.distance_to(feet)>85:
		# A seta segue o caminho real (contorna casas); recalcula só quando a célula muda.
		var key := "%s|%d|%d" % [goal, int(feet.x/NAV), int(feet.y/NAV)]
		if key != arrow_key:
			arrow_key = key
			arrow_aim = goal
			for c in plan(goal):
				if c.distance_to(feet) > 60:
					arrow_aim = c
					break
		var d:=feet.direction_to(arrow_aim)
		var center:=feet+d*53
		g.draw_colored_polygon(PackedVector2Array([center+d*10,center-d*6+d.orthogonal()*7,center-d*6-d.orthogonal()*7]),GOLD)
	g.draw_set_transform(Vector2.ZERO)
	g.draw_rect(Rect2(0,0,960,54),PANEL)
	g.draw_rect(Rect2(0,574,960,66),PANEL)
	var title:="SERRA DO ECO" if snow else "VALE DAS BRUMAS"
	g.trail.label(g,Vector2(18,33),title+"    /    "+objective,16,GOLD,755)
	g.trail.label(g,Vector2(18,598),data.tip if data.tip else "Posição %d, %d    ·    Objetivo %d, %d    ·    Regresso 240, 918    ·    Passagem 1450, 828" % [feet.x,feet.y,goal.x,goal.y],15,GOLD,925)
	g.trail.label(g,Vector2(18,625),"Vida %d/%d    ·    WASD ou clique mover    ·    E interagir    ·    Espaço atacar    ·    R ritual    ·    F5 chat" % [g.profile.hp,g.profile.max_hp],15,Color.WHITE,925)

extends RefCounted

# Luzes da noite de Valedouro, fora do main.gd: ciclo dia/noite, brilho das lâmpadas e luz do herói.
# Cada função recebe o CanvasItem onde desenhar (o Node2D principal).

const HERO_LIGHT_RADIUS := 112.0
const HERO_CLEAR_RADIUS := 90.0     # dentro disto a noite não escurece nada
const HERO_FADE_RADIUS := 160.0     # a partir daqui a noite tem a opacidade total
const NIGHT_COLOR := Color(0.04, 0.09, 0.20, 0.53)
const CYCLE_SECONDS := 12600        # 3 h de dia + 30 min de noite, partilhados e determinísticos
const NIGHT_START := 10800


static func is_night() -> bool:
	# TRONO_FORCE_NIGHT=1 força a noite, =0 força o dia (capturas de teste).
	var forced := OS.get_environment("TRONO_FORCE_NIGHT")
	if forced == "1":
		return true
	if forced == "0":
		return false
	return int(Time.get_unix_time_from_system()) % CYCLE_SECONDS >= NIGHT_START


static func lamp_glow(canvas: CanvasItem, pos: Vector2, radius: float) -> void:
	for step in range(6, 0, -1):
		var fraction := float(step) / 6.0
		canvas.draw_circle(pos, radius * fraction, Color(1.0, 0.78, 0.35, 0.015))
		canvas.draw_circle(pos, radius * fraction * 0.65, Color(1.0, 0.87, 0.55, 0.017))


# Luz própria do herói: halo suave de 112 px de raio à volta dele, sem lanterna desenhada.
static func hero_light(canvas: CanvasItem, center: Vector2) -> void:
	var rings := 14
	for step in range(rings, 0, -1):
		var fraction := float(step) / float(rings)
		canvas.draw_circle(center, HERO_LIGHT_RADIUS * fraction, Color(1.0, 0.86, 0.52, 0.008))


# Escuridão da noite com uma abertura à volta do herói: totalmente clara até HERO_CLEAR_RADIUS
# e a desvanecer até HERO_FADE_RADIUS. Uma textura radial criada uma vez (sem polígonos por quadro).
static var _hole_texture: GradientTexture2D = null

static func _hole() -> GradientTexture2D:
	if _hole_texture == null:
		var gradient := Gradient.new()
		var clear := HERO_CLEAR_RADIUS / HERO_FADE_RADIUS
		gradient.offsets = PackedFloat32Array([0.0, clear, 0.75, 1.0])
		gradient.colors = PackedColorArray([
			Color(NIGHT_COLOR, 0.0), Color(NIGHT_COLOR, 0.0),
			Color(NIGHT_COLOR, NIGHT_COLOR.a * 0.35), NIGHT_COLOR])
		_hole_texture = GradientTexture2D.new()
		_hole_texture.gradient = gradient
		_hole_texture.fill = GradientTexture2D.FILL_RADIAL
		_hole_texture.fill_from = Vector2(0.5, 0.5)
		_hole_texture.fill_to = Vector2(1.0, 0.5)
		_hole_texture.width = 256
		_hole_texture.height = 256
	return _hole_texture


static func night_overlay(canvas: CanvasItem, world: Rect2, hero_center: Variant) -> void:
	if hero_center == null:
		canvas.draw_rect(world, NIGHT_COLOR)
		return
	var c: Vector2 = hero_center
	var r := HERO_FADE_RADIUS
	var square := Rect2(c - Vector2(r, r), Vector2(r, r) * 2.0)
	# Quatro faixas à volta do quadrado do herói e a textura radial dentro dele.
	canvas.draw_rect(Rect2(world.position, Vector2(world.size.x, maxf(0.0, square.position.y - world.position.y))), NIGHT_COLOR)
	canvas.draw_rect(Rect2(Vector2(world.position.x, square.end.y), Vector2(world.size.x, maxf(0.0, world.end.y - square.end.y))), NIGHT_COLOR)
	canvas.draw_rect(Rect2(Vector2(world.position.x, square.position.y), Vector2(maxf(0.0, square.position.x - world.position.x), square.size.y)), NIGHT_COLOR)
	canvas.draw_rect(Rect2(Vector2(square.end.x, square.position.y), Vector2(maxf(0.0, world.end.x - square.end.x), square.size.y)), NIGHT_COLOR)
	canvas.draw_texture_rect(_hole(), square, false)

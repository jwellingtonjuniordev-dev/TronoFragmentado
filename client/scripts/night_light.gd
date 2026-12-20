extends RefCounted

# Luzes da noite de Valedouro, fora do main.gd: ciclo dia/noite, brilho das lâmpadas e luz do herói.
# Cada função recebe o CanvasItem onde desenhar (o Node2D principal).

const HERO_LIGHT_RADIUS := 112.0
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
		canvas.draw_circle(center, HERO_LIGHT_RADIUS * fraction, Color(1.0, 0.86, 0.52, 0.045))

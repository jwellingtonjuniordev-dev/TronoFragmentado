extends RefCounted

# Vestimentas da heroína (Spritesheet Aventureira), pintadas por código sobre as células de 96×112:
# 8 quadros × 4 direções (frente, costas, esquerda, direita). Cada família de armadura acrescenta
# o que o herói tem: placas com ombreiras, peitoral, escarcelas, grevas e capa; coletes de couro com
# ombreiras e correias; capuz de arqueiro; vestes e mantos de mago. O centro do corpo é medido em
# cada quadro, por isso as peças acompanham a marcha. Cores e emblemas vêm da tabela DESIGNS
# (cores tiradas dos ícones), a mesma que veste os heróis.

const COLUMNS := 8
const CHEST_TOP := 54
const CHEST_BOTTOM := 69


# emblem_test(emblem, u, y, back, side) -> bool vem de WornOutfits (evita preload circular).
static func paint(out: Image, source: Image, design: Array, item: String, emblem_test: Callable) -> void:
	var cell := Vector2i(source.get_width() / COLUMNS, source.get_height() / 4)
	var material := Color(design[1])
	var trim := Color(design[2])
	var detail := Color(design[3])
	var cut: String = design[0]
	var emblem: String = design[4]
	var plate := cut in ["plate", "royal", "stone"]
	var robe := cut in ["robe", "cloak", "fur_cloak"]
	var mantle := cut in ["cloak", "fur_cloak"]
	var leather := cut in ["jerkin", "scout"]
	var hooded := cut == "hood"
	var caped := cut in ["plate", "royal", "stone"]
	for direction in range(4):
		for frame in range(COLUMNS):
			var origin := Vector2i(frame * cell.x, direction * cell.y)
			var c := _center(source, origin)
			var shape := {}
			var behind := {}
			if plate:
				_plate(shape, behind, source, origin, direction, frame, c, material, trim, detail, cut, caped)
			elif robe:
				_robe(shape, direction, frame, c, material, trim, detail, mantle)
			elif hooded:
				_hood(shape, direction, c, material, trim, detail)
				_pauldrons(shape, direction, c, material, trim, 3.5, 3.0)
			elif leather:
				_pauldrons(shape, direction, c, material, trim, 4.0, 3.2)
				_belt(shape, direction, c, material, trim, detail)
			_flush(out, source, origin, shape, behind, material.darkened(0.62))
			_emblem(out, source, origin, direction, c, emblem, trim, detail, emblem_test)


# Centro horizontal do tronco: média dos extremos das linhas 58-66, sem o verde do cachecol.
static func _center(source: Image, origin: Vector2i) -> float:
	var lo := 999
	var hi := -1
	for y in range(58, 67):
		for x in range(96):
			var p := source.get_pixel(origin.x + x, origin.y + y)
			if p.a < 0.5:
				continue
			if absf(p.r - p.g) < 0.09 and p.g - p.b > 0.12:
				continue
			lo = mini(lo, x)
			hi = maxi(hi, x)
	if hi < 0:
		return 48.0
	return (lo + hi) * 0.5


static func _tone(material: Color, light: float) -> Color:
	# light 0 = sombra, 1 = realce
	return material.darkened(0.38 - 0.42 * light) if light < 0.9 else material.lightened((light - 0.9) * 1.6)


static func _put(shape: Dictionary, x: int, y: int, color: Color) -> void:
	if x >= 0 and x < 96 and y >= 0 and y < 112:
		shape[Vector2i(x, y)] = color


static func _ellipse(shape: Dictionary, cx: float, cy: float, rx: float, ry: float, material: Color, trim: Color) -> void:
	for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
		for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
			var dx := (x + 0.5 - cx) / rx
			var dy := (y + 0.5 - cy) / ry
			var r := dx * dx + dy * dy
			if r > 1.0:
				continue
			var light := clampf(0.55 - dx * 0.35 - dy * 0.55, 0.0, 1.0)
			var tone := _tone(material, light)
			if dy < -0.55 and r > 0.45:
				tone = trim.darkened(0.12)                 # debrum no alto
			_put(shape, x, y, tone)


# Ombreiras: duas de frente e de costas, uma de perfil (no braço mais próximo).
static func _pauldrons(shape: Dictionary, direction: int, c: float, material: Color, trim: Color, rx: float, ry: float) -> void:
	if direction < 2:
		_ellipse(shape, c - 15.0, 56.0, rx + 1.5, ry + 1.5, material, trim)
		_ellipse(shape, c + 15.0, 56.0, rx + 1.5, ry + 1.5, material, trim)
	else:
		_ellipse(shape, c + (1.0 if direction == 3 else -1.0), 57.0, rx + 1.0, ry + 1.5, material, trim)


static func _belt(shape: Dictionary, direction: int, c: float, material: Color, trim: Color, detail: Color) -> void:
	var hw := 9 if direction < 2 else 6
	for x in range(int(c) - hw, int(c) + hw + 1):
		_put(shape, x, 65, trim.darkened(0.35))
		_put(shape, x, 66, detail.darkened(0.2))
	if direction == 0:
		for x in range(int(c) - 1, int(c) + 2):
			_put(shape, x, 65, trim)
			_put(shape, x, 66, trim.darkened(0.15))


static func _plate(shape: Dictionary, behind: Dictionary, source: Image, origin: Vector2i, direction: int, frame: int, c: float, material: Color, trim: Color, detail: Color, cut: String, caped: bool) -> void:
	var side := direction >= 2
	var hw := 10.0 if not side else 6.0
	# Capa atrás do corpo (de costas cobre-o; de lado só aparece onde não há corpo).
	if caped:
		var cape_color := detail if cut == "plate" else material.darkened(0.18)
		var sway := sin(frame / float(COLUMNS) * TAU) * 1.5
		for y in range(53, 93):
			var half := 11.5 + (y - 53) * 0.08
			if direction == 1:
				for x in range(int(c - half), int(c + half) + 1):
					var u := (x - c) / half
					var tone := _tone(cape_color, clampf(0.55 - u * 0.3 - (y - 53) * 0.004, 0.0, 1.0))
					if (x + 1) % 6 == 0:
						tone = tone.darkened(0.18)                  # prega
					if y >= 90:
						tone = trim.darkened(0.2)
					_put(shape, x, y, tone)
			elif side:
				var dir_back := 1.0 if direction == 2 else -1.0   # atrás do corpo
				var width := 7.0 + (y - 53) * 0.16
				for k in range(0, int(width) + 1):
					var x := int(c + dir_back * (4.0 + k) + sway * (y - 53) / 40.0)
					var tone := _tone(cape_color, clampf(0.35 + k / width * 0.3, 0.0, 1.0))
					if y >= 90:
						tone = trim.darkened(0.2)
					_put(behind, x, y, tone)
	# Greavas: pernas descobertas viram metal.
	for y in range(78, 94):
		for x in range(96):
			var p := source.get_pixel(origin.x + x, origin.y + y)
			if p.a < 0.5:
				continue
			if p.r >= p.g and p.g >= p.b and p.r - p.b > 0.10 and p.get_luminance() > 0.52:
				_put(shape, x, y, _tone(material.lightened(0.12), clampf(p.get_luminance() * 0.9, 0.0, 1.0)))
	# Peitoral.
	for y in range(CHEST_TOP, CHEST_BOTTOM + 1):
		var half := hw - (y - CHEST_TOP) * 0.06
		for x in range(int(c - half), int(c + half) + 1):
			var u := (x - c) / half
			var tone := _tone(material, clampf(0.62 - u * 0.4 - (y - CHEST_TOP) * 0.012, 0.0, 1.0))
			if y == CHEST_TOP or y == CHEST_TOP + 1:
				tone = trim.darkened(0.1)
			elif absf(u) < 0.08 and direction != 1 and not side:
				tone = tone.lightened(0.18)                           # nervura central
			elif y >= 66 and y <= 67:
				tone = detail.darkened(0.15)                          # cinto
			_put(shape, x, y, tone)
	# Escarcelas: três placas sobrepostas por baixo do peitoral.
	for y in range(CHEST_BOTTOM + 1, 80):
		var half := (hw + 2.0 + (y - CHEST_BOTTOM) * 0.25)
		for x in range(int(c - half), int(c + half) + 1):
			var u := (x - c) / half
			var plate_idx := 0 if side else int(floor((u + 1.0) * 1.5))
			var bottom := 79 - (1 if plate_idx == 1 else 0)
			if y > bottom:
				continue
			var tone := _tone(material, clampf(0.5 - u * 0.3 + (plate_idx % 2) * 0.1, 0.0, 1.0))
			if y == bottom:
				tone = trim.darkened(0.15)
			_put(shape, x, y, tone)
	# Ombreiras sobre o resto.
	_pauldrons(shape, direction, c, material, trim, 4.0, 3.6)


static func _robe(shape: Dictionary, direction: int, frame: int, c: float, material: Color, trim: Color, detail: Color, mantle: bool) -> void:
	var side := direction >= 2
	var sway := 1.0 if frame in [1, 2, 3] else (-1.0 if frame in [5, 6, 7] else 0.0)
	var hem := 96
	for y in range(64, hem + 1):
		var half := (9.0 if not side else 6.5) + (y - 64) * (0.2 if not side else 0.1)
		var shift := sway * clampf((y - 76) / 20.0, 0.0, 1.0)
		for x in range(int(c - half + shift), int(c + half + shift) + 1):
			var u := (x - shift - c) / half
			var tone := _tone(material, clampf(0.55 - u * 0.4, 0.0, 1.0))
			if (x * 3 + y) % 11 == 0:
				tone = tone.darkened(0.1)
			if y >= hem - 1:
				tone = trim.darkened(0.12)
			elif direction == 0 and absf(x - shift - c) < 1.0 and y > 70:
				tone = trim.darkened(0.3)                             # abertura da frente
			_put(shape, x, y, tone)
	# Gola larga sobre os ombros; os mantos têm uma jóia no centro.
	for y in range(48, 58):
		var half := (14.0 if not side else 9.0) - (y - 48) * 0.2
		if not mantle:
			half -= 3.0
		for x in range(int(c - half), int(c + half) + 1):
			if direction == 0 and y <= 52 and absf(x - c) < 3.0:
				continue
			var u := (x - c) / half
			var tone := _tone(material, clampf(0.6 - u * 0.4 - (y - 48) * 0.02, 0.0, 1.0))
			if y >= 56 or absf(absf(x - c) - half) < 1.0:
				tone = trim.darkened(0.12 + 0.2 * (1.0 - clampf(0.6 - u * 0.4, 0.0, 1.0)))
			_put(shape, x, y, tone)
	if direction == 0 and mantle:
		for pt in [Vector2i(int(c), 53), Vector2i(int(c) - 1, 54), Vector2i(int(c), 54), Vector2i(int(c) + 1, 54), Vector2i(int(c), 55)]:
			_put(shape, pt.x, pt.y, detail.lightened(0.15) if pt.y != 54 or pt.x != int(c) else detail.darkened(0.15))


# Capuz sobre a cabeça: cúpula com abertura para o rosto, cachecol e ponta nas costas.
static func _hood(shape: Dictionary, direction: int, c: float, material: Color, trim: Color, detail: Color) -> void:
	var facing := 0.0
	if direction == 2: facing = -1.0
	elif direction == 3: facing = 1.0
	var dome_c := Vector2(c - facing * 1.0, 22.0)
	var dome_rx := 21.0 if direction < 2 else 19.5
	var dome_ry := 19.0
	var open_c := Vector2(c + facing * 8.0, 30.0)
	var open_rx := 11.5 if direction == 0 else 8.0
	var open_ry := 11.0
	for y in range(2, 53):
		for x in range(int(c) - 26, int(c) + 27):
			var dx := (x + 0.5 - dome_c.x) / dome_rx
			var dy := (y + 0.5 - dome_c.y) / dome_ry
			var r := dx * dx + dy * dy
			var in_dome := r <= 1.0 and y <= 41
			var sx := absf(x + 0.5 - c)
			var scarf := y >= 43 and y <= 50 and sx <= 13.0 - (y - 43) * 0.35 and not (direction == 0 and y <= 45 and sx < 4.0)
			var tail := direction >= 1 and y >= 36 and y <= 54 and sx <= 15.0 - (y - 36) * 0.5 and (direction == 1 or (x + 0.5 - c) * facing < 0.0)
			if not (in_dome or scarf or tail):
				continue
			if in_dome and direction != 1:
				var ox := (x + 0.5 - open_c.x) / open_rx
				var oy := (y + 0.5 - open_c.y) / open_ry
				var o := ox * ox + oy * oy
				if o < 1.0 and (direction >= 2 or y > 13):
					continue
				if o < 1.25 and (direction >= 2 or y > 13):
					_put(shape, x, y, trim.darkened(0.10 + 0.10 * clampf(dx + dy, -1.0, 1.0)))
					continue
			var light := clampf(0.5 - (dx * 0.55 + dy * 0.75) * 0.5, 0.0, 1.0)
			var tone := material.darkened(0.42 - 0.40 * light)
			if scarf and not in_dome:
				tone = material.lightened(0.10 * light).darkened(0.18 - 0.2 * light)
				if y == 50 or y == 43:
					tone = trim.darkened(0.30)
			elif tail and not in_dome:
				tone = material.darkened(0.30 - 0.25 * light)
			if in_dome and r > 0.86:
				tone = material.darkened(0.62)
			elif in_dome and (x + y * 2) % 9 == 0 and r > 0.25:
				tone = tone.darkened(0.14)
			elif in_dome and r > 0.70 and r <= 0.80 and dy < -0.1:
				tone = tone.lightened(0.16)
			_put(shape, x, y, tone)


static func _flush(out: Image, source: Image, origin: Vector2i, shape: Dictionary, behind: Dictionary, outline: Color) -> void:
	# O que fica atrás do corpo só aparece onde a base é transparente.
	for key: Vector2i in behind:
		if source.get_pixel(origin.x + key.x, origin.y + key.y).a < 0.5 and not shape.has(key):
			out.set_pixel(origin.x + key.x, origin.y + key.y, behind[key])
	for key: Vector2i in shape:
		var edge := false
		for n in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
			if not shape.has(key + n):
				edge = true
				break
		out.set_pixel(origin.x + key.x, origin.y + key.y, outline if edge else shape[key])


static func _emblem(out: Image, source: Image, origin: Vector2i, direction: int, c: float, emblem: String, trim: Color, detail: Color, emblem_test: Callable) -> void:
	for y in range(CHEST_TOP, 66):
		for x in range(int(c) - 10, int(c) + 11):
			if source.get_pixel(origin.x + x, origin.y + y).a < 0.5:
				continue
			if emblem_test.call(emblem, x + 0.5 - c, y - 6, direction == 1, direction >= 2):
				out.set_pixel(origin.x + x, origin.y + y, detail if emblem in ["moss", "diamond", "moon", "shield"] else trim)

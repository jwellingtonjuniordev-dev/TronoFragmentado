extends RefCounted

# Corte, tecido/metal, debrum, detalhe e distintivo. Cores tiradas dos ícones
# em assets/icones/itens (quantização dos píxeis), para o corpo igualar o inventário. A ordem das linhas
# acompanha o atlas do corpo: frente, costas, esquerda e direita.
const DESIGNS := {
	"Colete do Salgueiro": ["scout","2f7a52","f4ead0","c9e0b0","leaf"],
	"Couraça do Eco": ["plate","4e388a","c3e8ff","8fb8d8","diamond"],
	"Armadura de couro": ["jerkin", "9a5636", "e8bb84", "553128", "laces"],
	"Armadura de ferro": ["plate", "8c8f97", "e9e6e2", "6d5756", "rivets"],
	"Armadura de pedra": ["stone", "8a7f55", "dfd397", "aab338", "moss"],
	"Armadura de placas reais": ["royal", "4b528f", "edbc67", "fbeeb5", "sun"],
	"Armadura do trono": ["royal", "5f5585", "f8dd9d", "e0a861", "crown"],
	"Armadura do Sino Partido": ["royal", "8a3a68", "f5ca68", "dc8c56", "bell"],
	"Armadura do Bastião": ["plate", "3d5fae", "fcc63a", "e49428", "diamond"],
	"Couraca da Guarda": ["plate", "515485", "f8d479", "b07f59", "shield"],
	"Colete do Explorador": ["jerkin", "a9542f", "f4c27a", "69392a", "straps"],
	"Colete do Batedor": ["scout", "8a4e36", "fbe6b8", "e8aa6f", "buckle"],
	"Colete da Sombra Verde": ["hood", "6a6a1c", "d1ba45", "69472d", "leaf"],
	"Colete do Sino Partido": ["hood", "913a94", "efbd60", "bd647e", "bell"],
	"Veste do Aprendiz": ["robe", "5363ad", "f7dd78", "f1ac3e", "knot"],
	"Manto do Eco": ["robe", "445299", "fcc74a", "f5e183", "echo"],
	"Manto das Estrelas": ["cloak", "4a56a3", "edb157", "fad67e", "moon"],
	"Manto do Sino Partido": ["fur_cloak", "733d62", "f0c178", "fceeb9", "bell"],
	"Colete de cacador": ["jerkin", "4c7a34", "d9e8b0", "3c5424", "straps"],
	"Colete de couro batido": ["scout", "8a6446", "f0d2a0", "6c543c", "buckle"],
	"Colete do Patrulheiro": ["hood", "2a8a70", "b8f0d0", "24846c", "leaf"],
	"Veste de seda": ["robe", "58b8b8", "f4f0e0", "e0c070", "knot"],
	"Manto do Conjurador": ["robe", "3fa878", "e8f4c0", "f0d878", "echo"],
	"Manto do Arquimago": ["cloak", "c4574a", "f4d29a", "f0b470", "moon"],
}

# Inclinação das pernas e do quadril nos três fotogramas de marcha de cada lado.
const HEM_SWAY := [
	[0.0, -1.0, 0.0, 1.0], [0.0, 1.0, 0.0, -1.0],
	[0.0, 1.0, 0.0, -1.0], [0.0, -1.0, 0.0, 1.0],
]


# Escala horizontal da silhueta feminina por linha (igual a PONTOS em tools/encaixes/corpos_femininos.py).
const FEMALE_POINTS := [[0.0, 1.0], [42.0, 1.0], [50.0, 0.90], [62.0, 0.87], [70.0, 0.96], [112.0, 0.96]]

static func female_scale(y: float) -> float:
	for i in range(FEMALE_POINTS.size() - 1):
		var a: Array = FEMALE_POINTS[i]
		var b: Array = FEMALE_POINTS[i + 1]
		if y >= a[0] and y <= b[0]:
			return float(a[1]) + (float(b[1]) - float(a[1])) * (y - float(a[0])) / (float(b[0]) - float(a[0]))
	return 1.0


# Armadura da heroína (Spritesheet Aventureira): recolore o gibão de couro, o cachecol e as mangas
# com as cores do ícone da peça (tabela DESIGNS). Cabelo, pele, luvas e botas ficam como estão.
# Couro castanho -> tecido/metal, cachecol verde -> detalhe, mangas creme -> debrum.
static func _shade(base: Color, lum: float, ref: float) -> Color:
	var tone := base.darkened(clampf((ref - lum) * 1.7, 0.0, 0.6)) if lum < ref else base.lightened(clampf((lum - ref) * 1.5, 0.0, 0.5))
	tone.a = 1.0
	return tone


static func build_heroina(body: Texture2D, item: String) -> Texture2D:
	if not DESIGNS.has(item):
		return null
	var source := body.get_image()
	if source.is_compressed() and source.decompress() != OK:
		return null
	var design: Array = DESIGNS[item]
	var material := Color(design[1])
	var trim := Color(design[2])
	var detail := Color(design[3])
	var plate: bool = design[0] in ["plate", "royal", "stone"]
	var out := Image.create_empty(source.get_width(), source.get_height(), false, Image.FORMAT_RGBA8)
	var cell_h := source.get_height() / 4
	for y in range(source.get_height()):
		var cy := y % cell_h
		var direction := y / cell_h
		var top := 50 if direction == 1 else 40          # o cachecol começa no pescoço
		if cy < top or cy > 92:
			continue
		for x in range(source.get_width()):
			var c := source.get_pixel(x, y)
			if c.a < 0.5:
				continue
			var lum := c.get_luminance()
			var tone := Color.TRANSPARENT
			if absf(c.r - c.g) < 0.09 and c.g - c.b > 0.12 and lum < 0.62:
				# verde-oliva: cachecol (em cima) e saia (em baixo)
				tone = _shade(detail, lum, 0.45) if cy <= 60 else _shade(material, lum, 0.40)
			elif c.b > 0.70 and c.r > 0.82 and cy >= 55:
				tone = _shade(material.lightened(0.3) if plate else trim, lum, 0.9)   # mangas creme
			elif c.r >= c.g and c.g >= c.b - 0.02 and lum < 0.60 and cy >= 55 and cy <= 88:
				tone = _shade(material, lum, 0.36)           # gibão de couro e luvas
			if tone.a > 0.0:
				out.set_pixel(x, y, tone)
	var emblem_test := Callable(load("res://scripts/worn_outfits.gd"), "_emblem_pixel")
	load("res://scripts/heroine_outfits.gd").paint(out, source, design, item, emblem_test)
	return ImageTexture.create_from_image(out)


static func build(body: Texture2D, item: String, combat_class: String, female: bool = false) -> Texture2D:
	if not DESIGNS.has(item):
		return null
	var source := body.get_image()
	if source.is_compressed() and source.decompress() != OK:
		return null
	var outfit := Image.create_empty(source.get_width(), source.get_height(), false, Image.FORMAT_RGBA8)
	var cell := source.get_size() / 4
	var design: Array = DESIGNS[item]
	var material := Color(design[1])
	var trim := Color(design[2])
	var detail := Color(design[3])
	if item == "Armadura de couro":
		match combat_class:
			"Mago": detail = Color("649cd0")
			"Arqueiro": detail = Color("84ad70")
			_: detail = Color("c76457")
	var cut: String = design[0]
	var emblem: String = design[4]
	var plate := cut in ["plate", "royal", "stone"]
	var robe := cut in ["robe", "cloak", "fur_cloak"]
	var mantle := cut in ["cloak", "fur_cloak", "hood", "royal"]
	var hem_y := 92 if robe else (76 if mantle else 71)
	var hooded: bool = item.begins_with("Colete") and combat_class == "Arqueiro"
	var caped: bool = combat_class == "Mago" and robe and item != "Manto do Sino Partido"
	for direction in range(4):
		var side := direction >= 2
		var back := direction == 1
		var front := direction == 0
		if hooded:
			for frame in range(4):
				_paint_hood(outfit, source, Vector2i(frame, direction) * cell, direction, material, trim, detail)
		if caped:
			for frame in range(4):
				_paint_mantle(outfit, Vector2i(frame, direction) * cell, direction, material, trim, detail)
		var center: float = [48.0, 48.0, 46.0, 50.0][direction]
		for frame in range(4):
			var origin := Vector2i(frame, direction) * cell
			for y in range(39, hem_y):
				var sway := float(HEM_SWAY[direction][frame]) * clampf((y - 59.0) / 18.0, 0.0, 1.0)
				for x in range(23, 74):
					var pixel := origin + Vector2i(x, y)
					var body_pixel := source.get_pixelv(pixel)
					var u := (x + 0.5 - center - sway) * (1.45 if side else 1.0)
					if female:
						u /= female_scale(float(y))
					if direction == 3:
						u = -u
					var width := absf(u)
					var shoulder := width >= 10.0 and y <= 53
					var collar := 42.0 + maxf(0.0, 7.0 - width) * (0.75 if front else 0.32)
					var cut_width := 16.0 if plate or robe else 14.0
					if robe and y >= 62:
						cut_width += minf(7.0,(y-62)*0.27)
					elif y >= 59:
						cut_width += clampf((y - 62.0) * (0.25 if robe else 0.13), -1.0, 4.0)
					if y <= 54 and (plate or mantle or cut == "scout"):
						cut_width += 3.0
					if y + 0.5 < collar or width > cut_width:
						continue
					var edge_y := hem_y
					if robe or mantle:
						# As bordas sobem nas laterais e a abertura da frente acompanha o passo.
						edge_y -= int(maxf(0.0, width - 8.0) * (0.32 if robe else 0.45))
					if y >= edge_y:
						continue
					# Pontas abertas da veste e do casaco deixam as pernas mover-se.
					if front and y >= 70 and width < (y - 68) * 0.18:
						continue
					if y < 62 and body_pixel.a < 0.5:
						continue
					if side and y > 51 and y < 65 and absf(u) < 6.0 and body_pixel.a > 0.5:
						continue # Braço e mão à frente da peça de perfil.
					var shade := clampf(body_pixel.get_luminance() * 1.4 + 0.40, 0.45, 1.05) if y < 65 else clampf(0.91 - width * 0.023, 0.55, 0.88)
					if y >= 63 and (robe or mantle):
						shade += cos(u * 0.68 + y * 0.13) * 0.07
					var tone := material.darkened(1.0 - shade) if shade <= 1.0 else material.lightened(shade - 1.0)
					if width >= cut_width - 1.0 or y >= edge_y - 1:
						tone = material.darkened(0.55)
					elif y + 0.5 - collar < 1.4 or (robe and y == edge_y - 3):
						tone = trim
					elif (robe or mantle) and y >= 47 and y < hem_y - 2 and (absf(width - 6.0) < 0.75 if back else absf(u + (5.0 if side else 3.0)) < 0.75):
						tone = trim.darkened(0.24)
					elif y in [59, 60]:
						tone = Color("44312b") if y == 59 else trim.darkened(0.37)
					elif plate and shoulder:
						tone = trim.darkened(0.2) if y in [45, 49, 52] else material.lightened(0.18)
					elif cut == "stone" and y in [50, 55, 57, 64] and (x + y * 2) % 7 < 5:
						tone = detail.darkened(0.12)
					elif plate and not back and y in [54, 57, 63, 66] and width > 4.0:
						tone = material.darkened(0.26)
					if cut in ["plate", "stone"] and y > 61 and width > 6.0 and width < cut_width - 1.0:
						tone = material.darkened(0.30 + width * 0.014)
					if cut == "royal" and y > 61 and width > 4.0 and width < cut_width - 1.0:
						var panel_edge := (y - 61.0) * 0.30 + (4.0 if emblem == "bell" else 7.0)
						if absf(width - panel_edge) < 0.85:
							tone = trim.darkened(0.22)
						elif emblem == "crown" and width > panel_edge:
							tone = material.darkened(0.32)
					var scout_fur := cut == "scout" and (front and u < 0.0 or back and u > 0.0 or direction == 2)
					if shoulder and (cut == "fur_cloak" or scout_fur) and y < 50 + int(width) % 3:
						tone = detail.darkened(float((x * 3 + y) % 5) * 0.07)
					if (cut == "hood" or cut == "fur_cloak" or cut == "cloak") and y in [47, 48, 49] and width > 6.0:
						tone = trim.darkened(0.22) if y == 49 else material.lightened(0.18)
					var mark_x := u + (10.0 if side else 0.0)
					if _emblem_pixel(emblem, mark_x, y, back, side):
						tone = detail if emblem in ["moss", "diamond", "moon", "shield"] else trim
					if not plate and not robe and y == 60 and width <= 2.0 and not back:
						tone = detail
					outfit.set_pixelv(pixel, tone)
	return ImageTexture.create_from_image(outfit)


# Capuz pintado por código sobre a cabeça da base desarmada (frente, costas e perfis).
# Cúpula com luz de cima à esquerda, contorno escuro, debrum dourado na abertura do rosto e gola.
static func _paint_hood(outfit: Image, source: Image, origin: Vector2i, direction: int, material: Color, trim: Color, detail: Color) -> void:
	var facing := 0.0   # -1 olha para a esquerda, +1 para a direita, 0 de frente
	if direction == 2: facing = -1.0
	elif direction == 3: facing = 1.0
	var dome_rx := 20.0 if direction < 2 else 19.5
	var dome_c := Vector2(48.5 - facing * 0.5, 22.0)
	var dome_ry := 18.0
	var open_c := Vector2(48.5 + facing * 8.0, 27.5)
	var open_rx := 10.0 if direction == 0 else 7.5
	var open_ry := 11.0
	for y in range(3, 47):
		for x in range(26, 72):
			var dx := (x + 0.5 - dome_c.x) / dome_rx
			var dy := (y + 0.5 - dome_c.y) / dome_ry
			var r := dx * dx + dy * dy
			var in_dome := r <= 1.0 and y <= 39
			# Gola/lenço sobre os ombros.
			var sx := absf(x + 0.5 - 48.5)
			var scarf := y >= 37 and y <= 43 and sx <= 12.5 - (y - 37) * 0.35 and not (direction == 0 and y <= 39 and sx < 4.0)
			# Ponta do capuz caída nas costas.
			var tail := direction >= 1 and y >= 30 and y <= 46 and sx <= 15.0 - (y - 30) * 0.55 and (direction == 1 or (x + 0.5 - 48.5) * facing < 0.0)
			if not (in_dome or scarf or tail):
				continue
			if in_dome and direction != 1:
				var ox := (x + 0.5 - open_c.x) / open_rx
				var oy := (y + 0.5 - open_c.y) / open_ry
				var o := ox * ox + oy * oy
				if o < 1.0 and (direction >= 2 or y > 11):
					continue
				if o < 1.28 and (direction >= 2 or y > 11):
					outfit.set_pixel(origin.x + x, origin.y + y, trim.darkened(0.10 + 0.10 * clampf(dx + dy, -1.0, 1.0)))
					continue
			var light := clampf(0.5 - (dx * 0.55 + dy * 0.75) * 0.5, 0.0, 1.0)
			var tone := material.darkened(0.42 - 0.40 * light)
			if scarf and not in_dome:
				tone = material.lightened(0.10 * light).darkened(0.18 - 0.2 * light)
				if y == 43 or y == 37:
					tone = trim.darkened(0.30)
			elif tail and not in_dome:
				tone = material.darkened(0.30 - 0.25 * light)
			if in_dome and r > 0.86:
				tone = material.darkened(0.62)                     # contorno
			elif in_dome and (x + y * 2) % 9 == 0 and r > 0.25:
				tone = tone.darkened(0.14)                         # pregas do tecido
			elif in_dome and r > 0.70 and r <= 0.80 and dy < -0.1:
				tone = tone.lightened(0.16)                        # brilho do topo
			outfit.set_pixel(origin.x + x, origin.y + y, tone)


# Gola larga de mago com debrum e jóia, pintada por cima dos ombros da base desarmada.
static func _paint_mantle(outfit: Image, origin: Vector2i, direction: int, material: Color, trim: Color, detail: Color) -> void:
	var side := direction >= 2
	for y in range(36, 51):
		var half := 14.0 - (y - 36) * 0.18 if not side else 10.0 - (y - 36) * 0.12
		var drop := (y - 36)
		for x in range(30, 68):
			var dx := x + 0.5 - 48.5
			if absf(dx) > half or (direction == 0 and y <= 41 and absf(dx) < 3.5):
				continue
			var edge := y >= 49 or absf(absf(dx) - half) < 1.0
			var light := clampf(0.5 - dx / (half * 2.0) * 0.8 - drop * 0.012, 0.0, 1.0)
			var tone := material.darkened(0.38 - 0.34 * light)
			if edge:
				tone = trim.darkened(0.10 + 0.25 * (1.0 - light))
			elif y == 36 or y == 37:
				tone = material.darkened(0.55)
			elif (x + y * 3) % 8 == 0:
				tone = tone.darkened(0.12)
			outfit.set_pixel(origin.x + x, origin.y + y, tone)
	if direction == 0:
		for pt in [Vector2i(48, 44), Vector2i(47, 45), Vector2i(48, 45), Vector2i(49, 45), Vector2i(48, 46)]:
			outfit.set_pixel(origin.x + pt.x, origin.y + pt.y, detail.lightened(0.15) if pt != Vector2i(48, 45) else detail.darkened(0.15))


static func _emblem_pixel(emblem: String, u: float, y: int, back: bool, side: bool) -> bool:
	var w := absf(u)
	if side:
		# Perfil mostra o fecho lateral; o emblema do peito não aparece de lado.
		return y in [51, 52] and w < 1.6
	if back and emblem in ["laces", "straps", "buckle", "knot", "rivets"]:
		return y == 50 and w < 1.5
	match emblem:
		"laces": return y in [49, 51, 53, 55] and w < 2.0
		"straps": return y >= 46 and y < 59 and absf(w - absf(y - 52.0) * 0.65) < 1.1
		"buckle": return (y == 52 or y == 56) and w < 3.2 or y in [53, 54, 55] and w >= 2.0 and w < 3.2
		"rivets": return y in [49, 54] and w >= 5.0 and w < 6.6
		"moss": return y in [48, 49, 53, 57] and w >= 4.0 and w < 8.0 and int(u + y) % 3 != 0
		"sun": return (w < 4.6 and y in [51, 55]) or (w < 2.4 and y >= 49 and y <= 57)
		"crown": return (w < 4.6 and y == 55) or (y in [51, 52, 53, 54] and (w < 1.0 or absf(w - 3.4) < 0.8))
		"bell": return (y == 49 and w < 1.1) or (y >= 50 and y <= 55 and w < 1.5 + (y - 50) * 0.55) or (y == 56 and w < 1.2)
		"diamond": return absf(y - 53.0) + w < 4.0 and absf(y - 53.0) + w > 1.5
		"shield": return y >= 49 and y <= 56 and (y == 49 and w < 4.0 or absf(w - (4.0 - maxf(0.0, y - 52.0))) < 0.8)
		"leaf": return y >= 49 and y <= 56 and absf(u - (53.0 - y) * 0.8) < (3.4 - absf(y - 53.0) * 0.53)
		"knot": return y in [48, 49, 50, 51] and w < 1.2 + absf(y - 49.5) * 1.9
		"echo": return y in [51, 54, 57] and w < 5.0 - absf(y - 54.0) * 0.65
		"moon":
			var point := Vector2(u, y - 54.0)
			return point.length_squared() < 23.0 and (point - Vector2(2.2, -1.1)).length_squared() >= 12.0
	return false

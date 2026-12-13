extends RefCounted

# Portrait positions and eye centers on the six-cell source atlas.
const SOURCE := preload("res://assets/plaza/townsfolk.png")
const PEOPLE := {
	"Ferreiro":[0,227,280,112], "Bento":[1,224,274,127], "Mira":[2,204,253,144],
	"Halen":[3,213,266,141], "Elira":[4,213,279,139], "Tessa":[5,214,278,141]
}

# Each stationary NPC has an independent idle strip with a short eyelid cycle.
static func sheets() -> Dictionary:
	var source := SOURCE.get_image()
	if source.is_compressed():
		source.decompress()
	source.convert(Image.FORMAT_RGBA8)
	var result := {}
	for person in PEOPLE:
		var data: Array = PEOPLE[person]
		var origin := Vector2i(data[0]%3,int(data[0]/3.0))*512
		var cell := source.get_region(Rect2i(origin,Vector2i(512,512)))
		cell.resize(96,96,Image.INTERPOLATE_LANCZOS)
		var strip := Image.create_empty(384,96,false,Image.FORMAT_RGBA8)
		for frame in 4:
			strip.blit_rect(cell,Rect2i(0,0,96,96),Vector2i(frame*96,0))
			if frame == 0:
				continue
			for i in [1,2]:
				var eye := Vector2i(roundi(data[i]*0.1875)+frame*96,roundi(data[3]*0.1875))
				var lid := 5 if frame == 2 else 3
				strip.fill_rect(Rect2i(eye-Vector2i(2,2),Vector2i(5,lid)),Color("e7a477"))
				strip.fill_rect(Rect2i(eye+Vector2i(-2,lid-3),Vector2i(5,1)),Color("492721"))
		result[person] = ImageTexture.create_from_image(strip)
	return result

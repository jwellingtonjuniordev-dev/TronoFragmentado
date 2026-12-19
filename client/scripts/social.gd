extends PanelContainer

signal submit(packet: Dictionary)
var target := LineEdit.new()
var info := Label.new()
var feedback := Label.new()
var list := ItemList.new()
var buttons := {}
var confirm := ConfirmationDialog.new()
var details := {}

func _ready() -> void:
	position = Vector2(189,61)
	size = Vector2(582,464)
	var style := StyleBoxFlat.new()
	style.bg_color = Color("12252bfa")
	style.border_color = Color("cfaa66")
	style.set_border_width_all(1)
	style.set_content_margin_all(15)
	add_theme_stylebox_override("panel",style)
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation",8)
	add_child(box)
	var header := HBoxContainer.new()
	box.add_child(header)
	info.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	info.modulate = Color("ffe1a0")
	info.clip_text = true
	header.add_child(info)
	var close := Button.new()
	close.text = "Fechar · F9"
	close.pressed.connect(hide)
	header.add_child(close)
	list.size_flags_vertical = Control.SIZE_EXPAND_FILL
	list.custom_minimum_size.y = 96
	list.item_selected.connect(func(i): target.text = list.get_item_metadata(i))
	box.add_child(list)
	target.placeholder_text = "Nome do herói online ou selecione um contacto"
	target.max_length = 20
	box.add_child(target)
	var actions := GridContainer.new()
	actions.columns = 4
	box.add_child(actions)
	var labels := {"add":"Adicionar","remove":"Remover","block":"Bloquear","unblock":"Desbloquear","invite":"Convidar","promote":"Promover","demote":"Rebaixar","leave":"Sair da guilda","accept":"Aceitar","decline":"Recusar","view":"Atualizar"}
	for key in labels:
		var b := Button.new()
		b.text = labels[key]
		b.custom_minimum_size.x = 133
		b.pressed.connect(request.bind(key))
		actions.add_child(b)
		buttons[key] = b
	feedback.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	feedback.custom_minimum_size.y = 48
	feedback.modulate = Color("b4e8d1")
	box.add_child(feedback)
	add_child(confirm)
	confirm.dialog_text = "Sair da guilda? Para voltar vais precisar de um convite."
	confirm.confirmed.connect(func(): submit.emit({"type":"social","action":"leave"}))
	hide()

func request(action: String) -> void:
	if action == "leave":
		confirm.popup_centered()
		return
	submit.emit({"type":"social","action":action,"target":target.text.strip_edges()})

func open() -> void:
	show()
	update_data({})
	request("view")

func clear_session() -> void:
	confirm.hide()
	hide()
	target.clear()
	update_data({})

func update_data(data: Dictionary) -> void:
	details = data
	var role := str(data.get("role",""))
	var invite := str(data.get("invite",""))
	info.text = "Contactos   /   "+("Sem guilda · F6" if role.is_empty() else str(data.guild)+" · "+role)
	list.clear()
	for key in ["contacts","blocked"]:
		for person in data.get(key,[]):
			var status := "Bloqueado" if key=="blocked" else ("Online" if person in data.online else "Offline")
			var i := list.add_item(str(person)+"   ·   "+status)
			list.set_item_metadata(i,person)
	for key in ["accept","decline"]:
		buttons[key].disabled = invite.is_empty()
	for key in ["promote","demote"]:
		buttons[key].disabled = role!="Fundador"
	buttons.invite.disabled = role not in ["Fundador","Oficial"]
	buttons.leave.disabled = role not in ["Membro","Oficial"]
	feedback.text = "Convite de "+invite if not invite.is_empty() else str(data.get("text",""))
	if feedback.text.is_empty():
		feedback.text = "F5 para conversar. Bloquear silencia mensagens nos dois sentidos."

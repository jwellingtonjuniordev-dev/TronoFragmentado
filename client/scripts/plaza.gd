extends PanelContainer

signal submit(packet: Dictionary)
const CHANNELS := ["Mundial", "NPC", "Grupo", "Amigo"]
var tabs := TabBar.new()
var lines := RichTextLabel.new()
var recipient := LineEdit.new()
var entry := LineEdit.new()
var history := {}
var unread := {}
var guild := false
var caption := Label.new()
var send_button := Button.new()

func _ready() -> void:
	position = Vector2(14, 267)
	size = Vector2(390, 220)
	var skin := StyleBoxFlat.new()
	skin.bg_color = Color("12252bf7")
	skin.border_color = Color("c29c60")
	skin.set_border_width_all(1)
	skin.set_content_margin_all(9)
	add_theme_stylebox_override("panel", skin)
	var box := VBoxContainer.new()
	add_child(box)
	var header := HBoxContainer.new()
	box.add_child(header)
	header.add_child(caption)
	caption.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	caption.modulate = Color("ffe0a2")
	var close := Button.new()
	close.text = " × "
	close.pressed.connect(hide)
	header.add_child(close)
	box.add_child(tabs)
	for c in CHANNELS:
		tabs.add_tab(c)
	tabs.tab_changed.connect(_refresh)
	box.add_child(lines)
	lines.size_flags_vertical = Control.SIZE_EXPAND_FILL
	lines.scroll_following = true
	lines.add_theme_font_size_override("normal_font_size",14)
	lines.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	box.add_child(recipient)
	recipient.placeholder_text = "Nome do herói online"
	recipient.max_length = 20
	recipient.text_submitted.connect(func(_value): entry.grab_focus())
	var row := HBoxContainer.new()
	box.add_child(row)
	row.add_child(entry)
	entry.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	entry.text_submitted.connect(_send)
	row.add_child(send_button)
	send_button.pressed.connect(func(): _send(entry.text))
	hide()

func open(register: bool, current: String) -> void:
	guild = register
	tabs.visible = not guild
	caption.text = "Mira  /  Registo de guildas" if guild else "Conversas   ·   F5 para fechar"
	entry.clear()
	entry.max_length = 24 if guild else 160
	send_button.text = "Fundar" if guild else "Enviar"
	show()
	_refresh(tabs.current_tab)
	if guild:
		lines.text = "Guilda atual · "+current if current != "" else "Fala com Mira junto à casa azul (780, 290).\nEscolhe um nome único com 3 a 24 caracteres. Só podes fundar uma guilda."
		entry.placeholder_text = "Nome da guilda"
	entry.grab_focus()

func _refresh(index: int) -> void:
	recipient.visible = not guild and index == 3
	if guild or index < 0:
		return
	var c: String = CHANNELS[index]
	unread.erase(c)
	tabs.set_tab_title(index,c)
	entry.placeholder_text = "Pedir orientação ao NPC próximo" if index == 1 else "Mensagem · Enter para enviar"
	lines.text = "\n".join(history.get(c,[]))
	if lines.text.is_empty():
		lines.text = ["Todos os heróis online.","Aqui aparecem os diálogos e as orientações locais.","Só a tua dupla recebe estas mensagens.","Mensagem privada para um herói online."][index]
	lines.scroll_to_line(maxi(0,lines.get_line_count()-1))

func receive(c: String, author: String, text: String) -> void:
	var index := CHANNELS.find(c)
	if index < 0:
		return
	if not history.has(c):
		history[c] = []
	history[c].append(author+"  ›  "+text)
	if history[c].size() > 60:
		history[c].pop_front()
	if visible and not guild and index == tabs.current_tab:
		_refresh(index)
	else:
		unread[c] = true
		tabs.set_tab_title(index,c+" •")

func clear_session() -> void:
	hide()
	history.clear()
	unread.clear()
	recipient.clear()
	entry.clear()
	lines.clear()
	for i in CHANNELS.size():
		tabs.set_tab_title(i,CHANNELS[i])

func _send(value: String) -> void:
	var text := value.strip_edges()
	if text.is_empty():
		return
	if guild:
		submit.emit({"type":"guild","name":text})
		hide()
	else:
		submit.emit({"type":"chat","channel":CHANNELS[tabs.current_tab],"target":recipient.text,"text":text})
		entry.clear()
		entry.grab_focus()

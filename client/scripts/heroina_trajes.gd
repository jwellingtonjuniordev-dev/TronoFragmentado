extends RefCounted

# Gerado por tools/encaixes/heroina_trajes.py — não editar à mão.
# Trajes das heroínas: "suit" substitui o corpo (armaduras de placas), "overlay" já traz o corpo dela com a veste;
# overlay:<classe> indica a classe natural da peça (as universais foram gravadas como Guerreiro).
const TRAJES := {
	"Armadura do Sino Partido": ["res://assets/visual110/heroina/traje_armadura_do_sino_partido.png", "suit"],
	"Armadura de ferro": ["res://assets/visual110/heroina/traje_armadura_de_ferro.png", "suit"],
	"Armadura de pedra": ["res://assets/visual110/heroina/traje_armadura_de_pedra.png", "suit"],
	"Armadura de placas reais": ["res://assets/visual110/heroina/traje_armadura_de_placas_reais.png", "suit"],
	"Armadura do trono": ["res://assets/visual110/heroina/traje_armadura_do_trono.png", "suit"],
	"Armadura do Bastião": ["res://assets/visual110/heroina/traje_armadura_do_bastiao.png", "suit"],
	"Couraca da Guarda": ["res://assets/visual110/heroina/traje_couraca_da_guarda.png", "suit"],
	"Colete do Salgueiro": ["res://assets/visual110/heroina/veste_colete_do_salgueiro.png", "overlay:Guerreiro"],
	"Couraça do Eco": ["res://assets/visual110/heroina/veste_couraca_do_eco.png", "overlay:Guerreiro"],
	"Armadura de couro": ["res://assets/visual110/heroina/veste_armadura_de_couro.png", "overlay:Guerreiro"],
	"Colete do Explorador": ["res://assets/visual110/heroina/veste_colete_do_explorador.png", "overlay:Arqueiro"],
	"Colete do Batedor": ["res://assets/visual110/heroina/veste_colete_do_batedor.png", "overlay:Arqueiro"],
	"Colete da Sombra Verde": ["res://assets/visual110/heroina/veste_colete_da_sombra_verde.png", "overlay:Arqueiro"],
	"Colete do Sino Partido": ["res://assets/visual110/heroina/veste_colete_do_sino_partido.png", "overlay:Arqueiro"],
	"Veste do Aprendiz": ["res://assets/visual110/heroina/veste_veste_do_aprendiz.png", "overlay:Mago"],
	"Manto do Eco": ["res://assets/visual110/heroina/veste_manto_do_eco.png", "overlay:Mago"],
	"Manto das Estrelas": ["res://assets/visual110/heroina/veste_manto_das_estrelas.png", "overlay:Mago"],
	"Manto do Sino Partido": ["res://assets/visual110/heroina/veste_manto_do_sino_partido.png", "overlay:Mago"],
	"Colete de cacador": ["res://assets/visual110/heroina/veste_colete_de_cacador.png", "overlay:Arqueiro"],
	"Colete de couro batido": ["res://assets/visual110/heroina/veste_colete_de_couro_batido.png", "overlay:Arqueiro"],
	"Colete do Patrulheiro": ["res://assets/visual110/heroina/veste_colete_do_patrulheiro.png", "overlay:Arqueiro"],
	"Veste de seda": ["res://assets/visual110/heroina/veste_veste_de_seda.png", "overlay:Mago"],
	"Manto do Conjurador": ["res://assets/visual110/heroina/veste_manto_do_conjurador.png", "overlay:Mago"],
	"Manto do Arquimago": ["res://assets/visual110/heroina/veste_manto_do_arquimago.png", "overlay:Mago"],
}
const ARQUEIRO_SINO_ARCO := "res://assets/visual110/heroina/traje_arqueiro_sino_arco.png"
# Mãos de quem veste placas (o traje de placas é mais largo): arma e escudo por direção.
const PLACAS_MAO_DIR := [Vector2(33.2, 62.7), Vector2(61.3, 62.7), Vector2(40.4, 62.7), Vector2(52.1, 62.7)]
const PLACAS_MAO_ESQ := [Vector2(61.8, 63.6), Vector2(32.7, 63.6), Vector2(39.6, 62.7), Vector2(52.9, 62.7)]

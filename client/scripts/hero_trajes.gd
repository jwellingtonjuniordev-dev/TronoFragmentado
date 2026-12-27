extends RefCounted

# Gerado por tools/encaixes/trajes_arqueiro_mago.py — não editar à mão.
# Trajes pintados do Arqueiro e do Mago, em camadas sobre a mesma célula de 96x112. Corpo por
# "classe|armadura" ("classe|" é sem armadura), arma e aljava na pose pintada, punho por cima da haste.
# As mãos livres ("mao_livre", onde assenta a orbe) são [direção][quadro].
const MASCULINO := {
	"corpos": {
		"Arqueiro|": "res://assets/visual110/trajes/m/sem_armadura.png",
		"Mago|": "res://assets/visual110/trajes/m/sem_armadura.png",
		"Arqueiro|Colete do Explorador": "res://assets/visual110/trajes/m/arqueiro_colete_do_explorador.png",
		"Arqueiro|Colete de cacador": "res://assets/visual110/trajes/m/arqueiro_colete_de_cacador.png",
		"Arqueiro|Colete do Batedor": "res://assets/visual110/trajes/m/arqueiro_colete_do_batedor.png",
		"Arqueiro|Colete de couro batido": "res://assets/visual110/trajes/m/arqueiro_colete_de_couro_batido.png",
		"Arqueiro|Colete da Sombra Verde": "res://assets/visual110/trajes/m/arqueiro_colete_da_sombra_verde.png",
		"Arqueiro|Colete do Patrulheiro": "res://assets/visual110/trajes/m/arqueiro_colete_do_patrulheiro.png",
		"Arqueiro|Colete do Sino Partido": "res://assets/visual110/trajes/m/arqueiro_colete_do_sino_partido.png",
		"Arqueiro|Armadura de couro": "res://assets/visual110/trajes/m/arqueiro_armadura_de_couro.png",
		"Arqueiro|Colete do Salgueiro": "res://assets/visual110/trajes/m/arqueiro_colete_do_salgueiro.png",
		"Arqueiro|Couraça do Eco": "res://assets/visual110/trajes/m/arqueiro_couraca_do_eco.png",
		"Mago|Veste do Aprendiz": "res://assets/visual110/trajes/m/mago_veste_do_aprendiz.png",
		"Mago|Veste de seda": "res://assets/visual110/trajes/m/mago_veste_de_seda.png",
		"Mago|Manto do Eco": "res://assets/visual110/trajes/m/mago_manto_do_eco.png",
		"Mago|Manto do Conjurador": "res://assets/visual110/trajes/m/mago_manto_do_conjurador.png",
		"Mago|Manto do Arquimago": "res://assets/visual110/trajes/m/mago_manto_do_arquimago.png",
		"Mago|Manto das Estrelas": "res://assets/visual110/trajes/m/mago_manto_das_estrelas.png",
		"Mago|Manto do Sino Partido": "res://assets/visual110/trajes/m/mago_manto_do_sino_partido.png",
		"Mago|Armadura de couro": "res://assets/visual110/trajes/m/mago_armadura_de_couro.png",
		"Mago|Colete do Salgueiro": "res://assets/visual110/trajes/m/mago_colete_do_salgueiro.png",
		"Mago|Couraça do Eco": "res://assets/visual110/trajes/m/mago_couraca_do_eco.png",
	},
	# arma: [classe, camada com armadura, camada sem armadura]
	"armas": {
		"Arco do Aprendiz": ["Arqueiro", "res://assets/visual110/trajes/m/arco_do_aprendiz.png", "res://assets/visual110/trajes/m/arco_do_aprendiz_sem.png"],
		"Arco de cacador": ["Arqueiro", "res://assets/visual110/trajes/m/arco_de_cacador.png", "res://assets/visual110/trajes/m/arco_de_cacador_sem.png"],
		"Arco composto": ["Arqueiro", "res://assets/visual110/trajes/m/arco_composto.png", "res://assets/visual110/trajes/m/arco_composto_sem.png"],
		"Arco longo de teixo": ["Arqueiro", "res://assets/visual110/trajes/m/arco_longo_de_teixo.png", "res://assets/visual110/trajes/m/arco_longo_de_teixo_sem.png"],
		"Arco do Vigia Runico": ["Arqueiro", "res://assets/visual110/trajes/m/arco_do_vigia_runico.png", "res://assets/visual110/trajes/m/arco_do_vigia_runico_sem.png"],
		"Arco da Bruma Antiga": ["Arqueiro", "res://assets/visual110/trajes/m/arco_da_bruma_antiga.png", "res://assets/visual110/trajes/m/arco_da_bruma_antiga_sem.png"],
		"Arco do Sino Partido": ["Arqueiro", "res://assets/visual110/trajes/m/arco_do_sino_partido.png", "res://assets/visual110/trajes/m/arco_do_sino_partido_sem.png"],
		"Cajado do Aprendiz": ["Mago", "res://assets/visual110/trajes/m/cajado_do_aprendiz.png", "res://assets/visual110/trajes/m/cajado_do_aprendiz_sem.png"],
		"Cajado de carvalho": ["Mago", "res://assets/visual110/trajes/m/cajado_de_carvalho.png", "res://assets/visual110/trajes/m/cajado_de_carvalho_sem.png"],
		"Cajado de cristal": ["Mago", "res://assets/visual110/trajes/m/cajado_de_cristal.png", "res://assets/visual110/trajes/m/cajado_de_cristal_sem.png"],
		"Cajado do Arquimago": ["Mago", "res://assets/visual110/trajes/m/cajado_do_arquimago.png", "res://assets/visual110/trajes/m/cajado_do_arquimago_sem.png"],
		"Cajado do Eco Runico": ["Mago", "res://assets/visual110/trajes/m/cajado_do_eco_runico.png", "res://assets/visual110/trajes/m/cajado_do_eco_runico_sem.png"],
		"Cajado do Firmamento": ["Mago", "res://assets/visual110/trajes/m/cajado_do_firmamento.png", "res://assets/visual110/trajes/m/cajado_do_firmamento_sem.png"],
		"Cajado do Sino Partido": ["Mago", "res://assets/visual110/trajes/m/cajado_do_sino_partido.png", "res://assets/visual110/trajes/m/cajado_do_sino_partido_sem.png"],
	},
	"aljavas": {
		"Aljava de couro": "res://assets/visual110/trajes/m/aljava_de_couro.png",
		"Aljava reforcada": "res://assets/visual110/trajes/m/aljava_reforcada.png",
		"Aljava do Sino Partido": "res://assets/visual110/trajes/m/aljava_do_sino_partido.png",
	},
	"punho": "res://assets/visual110/trajes/m/mago_punho.png",
	# mão que segura a arma, sem armadura
	"punho_sem": {"Arqueiro": "res://assets/visual110/trajes/m/sem_punho_arco.png", "Mago": "res://assets/visual110/trajes/m/sem_punho_cajado.png"},
	# centros do brilho por direção: [com armadura, sem armadura]
	"centro": {
		"Arqueiro": [[Vector2(72.5, 61.5), Vector2(22, 53.5), Vector2(24.5, 54), Vector2(71.5, 54)], [Vector2(55.5, 61.5), Vector2(40.5, 62.5), Vector2(40, 54), Vector2(56, 53)]],
		"Mago": [[Vector2(28.5, 32), Vector2(66.5, 32), Vector2(26.5, 32), Vector2(68, 32)], [Vector2(28, 32), Vector2(67, 32), Vector2(28, 32), Vector2(67.5, 32)]],
		"aljava": [Vector2(23.5, 40), Vector2(62.5, 50.5), Vector2(66, 43), Vector2(26, 43)],
	},
	"mao_livre": [
		[Vector2(69, 73), Vector2(74, 64), Vector2(75, 69), Vector2(77, 66)],
		[Vector2(21, 69), Vector2(20, 67), Vector2(19, 66), Vector2(20, 66)],
		[Vector2(55, 75), Vector2(51, 75), Vector2(61, 72), Vector2(66, 71)],
		[Vector2(43, 76), Vector2(44, 76), Vector2(56, 69), Vector2(49, 72)],
	],
	"mao_livre_sem": [
		[Vector2(62.5, 70), Vector2(63.5, 64), Vector2(62, 62.5), Vector2(63.5, 64)],
		[Vector2(33.5, 71), Vector2(34.5, 71), Vector2(34, 63), Vector2(35, 66)],
		[Vector2(54, 70), Vector2(57, 68.5), Vector2(61.5, 66), Vector2(49, 70)],
		[Vector2(44, 70), Vector2(38.5, 67.5), Vector2(37.5, 64), Vector2(43.5, 70)],
	],
	# desvio da aljava sem armadura (vai por trás do corpo, menos de costas); cajado por trás do corpo, por direção
	"aljava_sem": [Vector2(8, 4), Vector2(0, 0), Vector2(-6, 2), Vector2(6, 2)],
	"cajado_atras": [false, false, false, false],
}
const FEMININO := {
	"corpos": {
		"Arqueiro|": "res://assets/visual110/trajes/f/sem_armadura.png",
		"Mago|": "res://assets/visual110/trajes/f/sem_armadura.png",
		"Arqueiro|Colete do Explorador": "res://assets/visual110/trajes/f/arqueiro_colete_do_explorador.png",
		"Arqueiro|Colete de cacador": "res://assets/visual110/trajes/f/arqueiro_colete_de_cacador.png",
		"Arqueiro|Colete do Batedor": "res://assets/visual110/trajes/f/arqueiro_colete_do_batedor.png",
		"Arqueiro|Colete de couro batido": "res://assets/visual110/trajes/f/arqueiro_colete_de_couro_batido.png",
		"Arqueiro|Colete da Sombra Verde": "res://assets/visual110/trajes/f/arqueiro_colete_da_sombra_verde.png",
		"Arqueiro|Colete do Patrulheiro": "res://assets/visual110/trajes/f/arqueiro_colete_do_patrulheiro.png",
		"Arqueiro|Colete do Sino Partido": "res://assets/visual110/trajes/f/arqueiro_colete_do_sino_partido.png",
		"Arqueiro|Armadura de couro": "res://assets/visual110/trajes/f/arqueiro_armadura_de_couro.png",
		"Arqueiro|Colete do Salgueiro": "res://assets/visual110/trajes/f/arqueiro_colete_do_salgueiro.png",
		"Arqueiro|Couraça do Eco": "res://assets/visual110/trajes/f/arqueiro_couraca_do_eco.png",
		"Mago|Veste do Aprendiz": "res://assets/visual110/trajes/f/mago_veste_do_aprendiz.png",
		"Mago|Veste de seda": "res://assets/visual110/trajes/f/mago_veste_de_seda.png",
		"Mago|Manto do Eco": "res://assets/visual110/trajes/f/mago_manto_do_eco.png",
		"Mago|Manto do Conjurador": "res://assets/visual110/trajes/f/mago_manto_do_conjurador.png",
		"Mago|Manto do Arquimago": "res://assets/visual110/trajes/f/mago_manto_do_arquimago.png",
		"Mago|Manto das Estrelas": "res://assets/visual110/trajes/f/mago_manto_das_estrelas.png",
		"Mago|Manto do Sino Partido": "res://assets/visual110/trajes/f/mago_manto_do_sino_partido.png",
		"Mago|Armadura de couro": "res://assets/visual110/trajes/f/mago_armadura_de_couro.png",
		"Mago|Colete do Salgueiro": "res://assets/visual110/trajes/f/mago_colete_do_salgueiro.png",
		"Mago|Couraça do Eco": "res://assets/visual110/trajes/f/mago_couraca_do_eco.png",
	},
	# arma: [classe, camada com armadura, camada sem armadura]
	"armas": {
		"Arco do Aprendiz": ["Arqueiro", "res://assets/visual110/trajes/f/arco_do_aprendiz.png", "res://assets/visual110/trajes/f/arco_do_aprendiz_sem.png"],
		"Arco de cacador": ["Arqueiro", "res://assets/visual110/trajes/f/arco_de_cacador.png", "res://assets/visual110/trajes/f/arco_de_cacador_sem.png"],
		"Arco composto": ["Arqueiro", "res://assets/visual110/trajes/f/arco_composto.png", "res://assets/visual110/trajes/f/arco_composto_sem.png"],
		"Arco longo de teixo": ["Arqueiro", "res://assets/visual110/trajes/f/arco_longo_de_teixo.png", "res://assets/visual110/trajes/f/arco_longo_de_teixo_sem.png"],
		"Arco do Vigia Runico": ["Arqueiro", "res://assets/visual110/trajes/f/arco_do_vigia_runico.png", "res://assets/visual110/trajes/f/arco_do_vigia_runico_sem.png"],
		"Arco da Bruma Antiga": ["Arqueiro", "res://assets/visual110/trajes/f/arco_da_bruma_antiga.png", "res://assets/visual110/trajes/f/arco_da_bruma_antiga_sem.png"],
		"Arco do Sino Partido": ["Arqueiro", "res://assets/visual110/trajes/f/arco_do_sino_partido.png", "res://assets/visual110/trajes/f/arco_do_sino_partido_sem.png"],
		"Cajado do Aprendiz": ["Mago", "res://assets/visual110/trajes/f/cajado_do_aprendiz.png", "res://assets/visual110/trajes/f/cajado_do_aprendiz_sem.png"],
		"Cajado de carvalho": ["Mago", "res://assets/visual110/trajes/f/cajado_de_carvalho.png", "res://assets/visual110/trajes/f/cajado_de_carvalho_sem.png"],
		"Cajado de cristal": ["Mago", "res://assets/visual110/trajes/f/cajado_de_cristal.png", "res://assets/visual110/trajes/f/cajado_de_cristal_sem.png"],
		"Cajado do Arquimago": ["Mago", "res://assets/visual110/trajes/f/cajado_do_arquimago.png", "res://assets/visual110/trajes/f/cajado_do_arquimago_sem.png"],
		"Cajado do Eco Runico": ["Mago", "res://assets/visual110/trajes/f/cajado_do_eco_runico.png", "res://assets/visual110/trajes/f/cajado_do_eco_runico_sem.png"],
		"Cajado do Firmamento": ["Mago", "res://assets/visual110/trajes/f/cajado_do_firmamento.png", "res://assets/visual110/trajes/f/cajado_do_firmamento_sem.png"],
		"Cajado do Sino Partido": ["Mago", "res://assets/visual110/trajes/f/cajado_do_sino_partido.png", "res://assets/visual110/trajes/f/cajado_do_sino_partido_sem.png"],
	},
	"aljavas": {
		"Aljava de couro": "res://assets/visual110/trajes/f/aljava_de_couro.png",
		"Aljava reforcada": "res://assets/visual110/trajes/f/aljava_reforcada.png",
		"Aljava do Sino Partido": "res://assets/visual110/trajes/f/aljava_do_sino_partido.png",
	},
	"punho": "res://assets/visual110/trajes/f/mago_punho.png",
	# mão que segura a arma, sem armadura
	"punho_sem": {"Arqueiro": "res://assets/visual110/trajes/f/sem_punho_arco.png", "Mago": "res://assets/visual110/trajes/f/sem_punho_cajado.png"},
	# centros do brilho por direção: [com armadura, sem armadura]
	"centro": {
		"Arqueiro": [[Vector2(71, 62.5), Vector2(22.5, 55.5), Vector2(28, 57.5), Vector2(64, 57.5)], [Vector2(59, 62.5), Vector2(35.5, 60.5), Vector2(34, 57.5), Vector2(56, 55.5)]],
		"Mago": [[Vector2(27.5, 32), Vector2(71, 32), Vector2(32.5, 32), Vector2(61, 32)], [Vector2(26, 32), Vector2(69.5, 32), Vector2(27.5, 32), Vector2(61.5, 32)]],
		"aljava": [Vector2(20.5, 43.5), Vector2(63.5, 53), Vector2(68.5, 46), Vector2(20, 46)],
	},
	"mao_livre": [
		[Vector2(65.1, 74.4), Vector2(71.3, 66.3), Vector2(71.3, 66.3), Vector2(71.7, 70.8), Vector2(74.4, 68.1), Vector2(74.4, 68.1), Vector2(73.2, 70.8), Vector2(71.2, 70.8)],
		[Vector2(24.3, 70.8), Vector2(23.5, 69), Vector2(26, 69), Vector2(26.1, 68.1), Vector2(26.5, 68.1), Vector2(27, 68.1), Vector2(24.1, 68.1), Vector2(23.1, 68.1)],
		[Vector2(55.6, 76.2), Vector2(53.2, 76.2), Vector2(53.2, 76.2), Vector2(61.6, 73.5), Vector2(63.8, 72.6), Vector2(64.8, 72.6), Vector2(60.6, 73.5), Vector2(61.6, 73.5)],
		[Vector2(40.1, 77.1), Vector2(40, 77.1), Vector2(41, 77.1), Vector2(52, 70.8), Vector2(46.2, 73.5), Vector2(46.2, 73.5), Vector2(52, 70.8), Vector2(51, 70.8)],
	],
	"mao_livre_sem": [
		[Vector2(66, 71), Vector2(67.7, 71), Vector2(67, 67), Vector2(67.7, 67.5), Vector2(67.2, 67.5), Vector2(67.7, 66), Vector2(68.2, 71), Vector2(67.7, 71)],
		[Vector2(28.5, 69), Vector2(29.5, 68), Vector2(31.5, 65), Vector2(31.5, 65), Vector2(31, 66), Vector2(32, 65), Vector2(30, 69), Vector2(28.5, 69.5)],
		[Vector2(54, 71), Vector2(49, 70.5), Vector2(48, 71), Vector2(53, 67.5), Vector2(50, 70), Vector2(53, 70.5), Vector2(50, 72), Vector2(54, 70.5)],
		[Vector2(44, 70), Vector2(44, 70), Vector2(44.5, 70), Vector2(42.5, 70), Vector2(40.5, 70), Vector2(43, 71), Vector2(45.5, 70), Vector2(45.5, 70)],
	],
	# desvio da aljava sem armadura (vai por trás do corpo, menos de costas); cajado por trás do corpo, por direção
	"aljava_sem": [Vector2(6, 2), Vector2(0, 0), Vector2(-4, 1), Vector2(4, 1)],
	"cajado_atras": [true, false, true, true],
}
const ORBES := {
	"Orbe de vidro": "res://assets/visual110/trajes/orbes/orbe_de_vidro.png",
	"Orbe do Vidente": "res://assets/visual110/trajes/orbes/orbe_do_vidente.png",
	"Orbe do Sino Partido": "res://assets/visual110/trajes/orbes/orbe_do_sino_partido.png",
}

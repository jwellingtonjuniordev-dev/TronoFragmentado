extends RefCounted

# Interruptor da arte procedural (docs/ARTE_PROCEDURAL.md).
# O cenário novo é o PADRÃO desde 27/12/2026. Só o valor "original" o desliga, por esta ordem de prioridade:
#   1. variável de ambiente TRONO_ARTE (procedural / original) — ganha sempre, nos dois sentidos;
#   2. argumento de linha de comando do utilizador: godot ... -- --arte=original;
#   3. user://opcoes.cfg com arte=original (secção [opcoes] ou sem secção).
# Ligada (padrão), tex() devolve res://assets/procedural/<nome>.png quando existe e tem o tamanho do original;
# desligada, devolve sempre o original — o jogo fica igual ao de antes.
# Diretriz: só o CENÁRIO (mapas/tiles) usa arte procedural; personagens, NPCs e itens ficam na arte 2D
# original. As funções rig(), trocar() e icones() da fase de personagens estão arquivadas em
# _arquivo/arte_procedural_personagens/client/scripts/procedural_art.gd.

const PASTA := "res://assets/procedural/"
const OPCOES := "user://opcoes.cfg"
static var _cache: Dictionary = {}
static var _ativa: int = -1   # -1 = ainda por decidir; 0/1 depois da primeira consulta


static func ativa() -> bool:
	if _ativa < 0:
		_ativa = 0 if _modo() == "original" else 1
	return _ativa == 1


static func _modo() -> String:
	var env := OS.get_environment("TRONO_ARTE").strip_edges().to_lower()
	if env != "":
		return env
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--arte="):
			return arg.substr(7).strip_edges().to_lower()
	var cfg := ConfigFile.new()
	if cfg.load(OPCOES) == OK:
		for secao in ["opcoes", ""]:
			if cfg.has_section_key(secao, "arte"):
				return str(cfg.get_value(secao, "arte", "")).strip_edges().to_lower()
	return ""


static func tex(nome: String, original: Texture2D) -> Texture2D:
	if not ativa():
		return original
	if _cache.has(nome):
		return _cache[nome]
	var caminho := PASTA + nome + ".png"
	var escolhida: Texture2D = original
	# ResourceLoader (e não FileAccess): num jogo exportado só existe o recurso importado.
	if ResourceLoader.exists(caminho):
		var recurso = load(caminho)
		if recurso is Texture2D:
			# O jogo recorta as células pelo tamanho do original: outro tamanho partiria a animação.
			if original != null and recurso.get_size() != original.get_size():
				push_warning("ProceduralArt: %s mede %s e o original %s; fica o original." % [caminho, recurso.get_size(), original.get_size()])
			else:
				escolhida = recurso
	_cache[nome] = escolhida
	return escolhida


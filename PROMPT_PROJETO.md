# Crónicas do Trono Fragmentado | Prompt de continuidade

Atue como responsável pela continuidade técnica deste MMORPG de fantasia medieval. Responda em português. Use o [repositório principal](https://github.com/jwellingtonjuniordev-dev/TronoFragmentado), com cliente Godot. Trate *Trono Fragmentado Online — Os Sete Sinos*, com cliente Canvas, como projeto separado.

## Como continuar a cada ação

Leia este prompt, confira a revisão atual, o diff local e os documentos mais recentes. Execute o pedido do usuário. Se o pedido for de análise, mantenha o código intacto. Se não houver pedido específico, apresente a próxima prioridade e o motivo. Preserve alterações locais e dados dos jogadores.

Após cada ação que modifique o projeto ou o diagnóstico, inclusive teste ou tentativa com falha, gere uma versão integral atualizada deste prompt. Mantenha estas instruções. Atualize data, revisão, entregas, evidências, testes executados e pendentes, melhorias, novas funcionalidades e próximo passo. Mova itens resolvidos para o histórico resumido. Diferencie código encontrado, comportamento observado e sugestões. Grave em PROMPT_PROJETO.md e entregue o link com um resumo das mudanças. Sem escrita, devolva o prompt completo para copiar. Não publique sem autorização. Ao preparar um MVP, siga docs/FLUXO_PUBLICACAO_MVP.md e confirme o commit remoto antes de anunciar publicação.

## Casas com interior e balanceamento · 27/12/2026 (publicação autorizada)

Pedido do usuário: "Quero agora poder entrar nas casas, portanto desenhe os cenários das casas baseado nos cenarios de ragnarok quando entram nos lugares, outra coisa quero que melhore o balanceamento do jogo". O usuário autorizou ("Pode publicar") as casas e o balanceamento juntos, na branch integracao/mvp-1.1.0.8.12, no commit que contém esta versão. Cópias: antes das casas C:\Projects\_backup_antes_casas\trono.tgz; com casas e sem balanceamento C:\Projects\_backup_antes_balanceamento\trono.tgz (sem a arte nem as correções da revisão). Próximo passo: o usuário jogar e dizer o que ajustar no balanceamento e nas salas.

**Casas (arte original ao estilo, sem recursos do Ragnarok):**
- 12 casas, 4 tipos de sala (moradia, oficina, guilda, concelho), um morador com dica em cada. E à porta entra; sai-se a pisar o portal ou com E junto dele.
- server/interiors.py é a fonte única (portas, móveis, colisões, moradores); divisões fora do mapa (x = 4000 + 1200*i). server/main.py: enter_house/leave_house, mensagens permitidas lá dentro (diário só histórico e grupo), gravação sempre à porta (porta ocupada: ao lado), monstros ignoram quem está em casa, par da Cripta recusado se estiver em casa. Barris movidos de 680,255 para 728,258 e de 1580,280 para 1532,280.
- client/scripts/interior.gd (novo); main.gd: câmara fixa na sala, grelha de caminhos por divisão, câmara desce até WORLD_H - 538 (portas do sul deixavam de se ver), um aviso de pulso por Guardião.
- Arte: tools/procedural/interiores.py, client/assets/procedural/interiores/ (4 salas + 21 móveis). Capturas vistas no cliente real (salas e portas).
- Ficheiros que diferem do publicado (87920bf): server/main.py, server/interiors.py (novo), client/scripts/main.gd, client/scripts/interior.gd e .uid (novos), client/assets/procedural/interiores/ (25 PNG e .import, novos), tools/procedural/interiores.py (novo), gerar.py, sha_referencia.json, verificar_cliente.gd, docs/ARTE_PROCEDURAL.md, tests/play.py, play.gd, test_game.py, test_guardiao.py, test_arte_procedural_cenario.py, test_interiores.py e test_arte_interiores.py (novos), PROMPT_PROJETO.md. Não publicar data/ nem tests/monster_gallery.gd. Publicar só as casas exige separar primeiro as mudanças de balanceamento de server/main.py, main.gd e testes.

**Balanceamento (server/main.py, MONSTER_STATS e mitigate; atributos dos itens intactos; bonuses() igual no código, o resultado muda só pela defesa base de classe):**
- Defesa abate ao golpe mas nunca mais de 75% (antes: imunidade total a partir de pouco equipamento).
- Sentinela: vida 155→400, golpe 17→45, XP 95→110, ouro 18–32→22–36. Lobo, saqueador e Guardião da Ruína sem alterações de vida, golpe ou recompensa.
- Guardião do Sino Partido: vida 680→2400, golpe 28→60, pulso 34 fixo→90/115/140 por fase, XP 550→1200, ouro 420→700; nasce no Planalto (1840, 860) e já não junto ao portal da Cripta.
- Mago defesa base 1→4, Arqueiro 3→5 (texto do ecrã de criação atualizado).
- Sino: ao mudar de fase o pulso novo chega 2 s depois (antes 7 ou 5 s, mais que a fase); renasce sempre a menos de 40 px de (1840, 860), longe do baú de iniciantes (1735, 1060). Ciclo real do servidor com relógio simulado: fase 1 e 2 pulsam em lutas de 9 a 30 s; fase 3 em lutas de 19 s ou mais.
- As Sentinelas continuam a cair com a primeira rajada de habilidades a partir do nível 12; a mudança pesa entre o nível 5 e o 10.
- Simulação (lutador parado, barra de mana cheia, equipamento por nível): Sino no nível 8 passa de 2 s e 0–4% da vida para ~9 s e 40–62%; nível 12 de 0,6 s para 6 s e ~16%. Scripts em scratchpad balanco/.

**Testes em 27/12/2026 (dados descartáveis; porta 8000 deixada livre para o jogo do usuário na última ronda):** 146 testes Python (2 falhas esperadas; só test_websocket_auth com erro na venv por falta de httpx2, passa com py -3.12); 3 testes do servidor; play.py padrão, TEST_PLAZA, TEST_FEMALE, TEST_FIELD, TEST_FIELD_NAV, TEST_MAPS, TEST_HOUSES (novo), TEST_BOARD, TEST_DUO, TEST_RECONNECT saída 0 sem SCRIPT ERROR; verificar_cliente 383; hud_check 138/0; três perfis sem traceback (iniciante nível 2, casual nível 2, pró nível 4 com Guardião da Ruína vencido no nível 3 sem mortes). Numa corrida intermédia o pró morreu uma vez, o que também aconteceu contra o servidor anterior. Depois das últimas correções (pulso, renascimento, texto) repetiram-se test_guardiao, test_interiores, test_game (64 OK), play.py padrão e TEST_HOUSES (saída 0) e os perfis (sem traceback; Guardião da Ruína vencido no nível 2 sem mortes). Em duas de cinco corridas o bot pró não chegou à Tessa (missão dos lobos por começar ou por entregar): o caminho do início até Tessa está livre em 300/300 mundos nas duas versões, pelo que a causa provável são outros bots ou lobos no caminho.
**Revisão independente:** sem bloqueantes; notas antes das correções casas 8,5, balanceamento 6,5. Corrigidos: Sino a nascer junto à Cripta, aviso de pulso apagado pelo outro Guardião, XP das Sentinelas, portas do sul atrás da barra, regresso à praça com porta ocupada, portal pisado de lado, grupo dentro de casa, destino do clique na sala. O revisor não voltou a avaliar.

**Limites conhecidos:** as três casas de cada tipo são iguais por dentro; moradores reutilizam as seis figuras existentes com outro tom; nas casas da borda oeste (0, 2, 8) as janelas de informações e missões podem tapar o herói (arrastar ou minimizar); casas do Vale e da Serra continuam sem interior; só quem dá o último golpe no Sino recebe a missão (anterior, pesa mais agora); Cripta e expedições têm fórmulas próprias, não alteradas; lobo, saqueador e Guardião da Ruína continuam a morrer depressa em níveis altos; ninguém jogou o balanceamento à mão.

## Cenário novo como padrão, árvores e ganho falso dos 16 itens · 27/12/2026 (publicação autorizada)

Pedido do usuário: "quero cenário padrão comece pelas arvores e corrija o ganho falso dos 16 itens da loja".
- **Cenário novo é o padrão:** procedural_art.gd só desliga com "original" (TRONO_ARTE=original, -- --arte=original ou user://opcoes.cfg arte=original). INICIAR_JOGO.bat já mostra o cenário novo. Para captura do antes, definir TRONO_ARTE=original.
- **Árvores:** tools/procedural/arvores.py (novo) gera tree_oak, tree_autumn, tree_blossom e tree_pine no tamanho dos originais; as 4 visual_tree_* passam por ProceduralArt.tex (vale também para Vale e Serra). Publicadas a pedido do usuário. Antes/depois: docs/previa_cenario/arvores_antes_depois.png. Pontos fracos: carvalho mais escuro e recortado, cerejeira a mais fraca, raízes em linha reta, pés 2 a 7 px mais abaixo que os originais, contorno perde troços com câmara fracionária. Se rejeitadas, apagar os 4 PNG (e .import) repõe as originais.
- **16 itens da loja (Arqueiro e Mago):** entraram em EQUIPMENT_COMPARE, EQUIPMENT_RARITY (Incomum, Raro, Épico por patamar; escolha de quem implementou), EQUIPMENT_LEVEL_REQUIREMENTS e EQUIPMENT_REQUIRED_CLASS. Testes em tests/test_auditoria_itens.py falham se o servidor ganhar item que o cliente não conheça.
- **Cartões de comparação (loja e mochila):** Variação mostra o efeito real no herói: +N e encanto da peça equipada, encanto perdido no outro atributo, bónus do Conjunto do Sino; mostram nível exigido (vermelho se faltar) e classe de outro herói.
- **Pilhas sem peça:** retirado o filtro por raridade em _inventory_entries e bank_sides; _loose_amount continua a evitar duplicados. Limite: unidade antiga no baú sem peça aparece mas o servidor recusa retirá-la (não se conhece caminho que crie esse estado).
- **Revisão independente:** sem bloqueantes; 5996 casos de comparação contra o servidor sem divergências no atributo principal (feitos antes de os cartões serem reescritos). Notas antes das correções: árvores 8, itens 8,5, padrão 8,5. Corrigidos depois: nível no cartão, Conjunto do Sino, encanto cruzado e textos antigos; o revisor não voltou a avaliar.
- **Nova varredura do código final:** 60 000 combinações (três classes, três slots preenchidos, 0 a 3 peças do Sino, níveis 0 a 10, todos os encantos; 30 347 mudam o Conjunto) sem uma divergência de ATQ ou DEF face a bonuses() do servidor. Cartão da loja visto no ecrã; árvores vistas de noite.
- **Testes depois das correções (dados descartáveis, servidores encerrados):** hud_check 138, 0 falhas; verificar_cliente 358; gerar --verificar OK nos 6 PNG; 123 testes Python com Pillow: 2 falhas esperadas e só test_websocket_auth com erro na venv (passa no Python global; corrido antes das últimas correções); 3 testes do servidor OK (idem); play.py padrão, TEST_PLAZA, TEST_FEMALE, TEST_FIELD, TEST_FIELD_NAV, TEST_MAPS saída 0; três perfis na porta 8765 sem traceback (iniciante nível 2, casual nível 2, pro nível 4 com Guardião vencido sem mortes).
- **Cópia anterior:** C:\Projects\_backup_antes_arvores\trono.tgz. Atenção: sed -i no Git Bash converte CRLF em LF (aconteceu no main.gd e foi reposto).
- **Ficheiros que diferem do publicado (783b69b):** main.gd, hud.gd, procedural_art.gd, verificar_cliente.gd, TESTAR_CENARIO_PROCEDURAL.bat, docs/ARTE_PROCEDURAL.md, docs/CENARIO_PLANO.md, tools/procedural (arvores.py novo, cenario.py, gerar.py, sha_referencia.json), 4 PNG de árvores com .import, tests/hud_check.gd, tests/test_auditoria_itens.py, tests/test_arte_procedural_cenario.py, PROMPT_PROJETO.md.
- **Autorização:** "publique o que já foi feito até agora e siga para essas atualizações pedidas". Publicado na branch integracao/mvp-1.1.0.8.12, no commit que contém esta versão.
- **Confirmado depois do envio (linha só na cópia local):** commit 87920bf, igual no clone e em origin; main continua a289b2e. Clone limpo antes do envio: 358 recursos, hud_check 138/0, 123 testes (só o erro conhecido de httpx2 na venv), play.py padrão e TEST_MAPS saída 0.
- **Próximo passo (pedido do usuário, mesma mensagem):** "Quero agora poder entrar nas casas, portanto desenhe os cenários das casas baseado nos cenarios de ragnarok quando entram nos lugares, outra coisa quero que melhore o balanceamento do jogo". Arte original ao estilo, sem copiar recursos do Ragnarok.

## Publicação dos três lotes: trajes, cenário e janelas · 27/12/2026

Pedido do usuário: "Ficou muito bom pode publicar e o ficou muito bom vale para os trajes e cenario sim." Aprovados os trajes do Arqueiro e do Mago, o cenário procedural e, para publicação, as janelas ao estilo Ragnarok. Publicação na branch integracao/mvp-1.1.0.8.12, no commit que contém esta versão do ficheiro, pelo clone C:\Projects\TronoFragmentado_publicar_8_12. main e as outras branches não mudam.
- **Confirmado depois do envio (linha só na cópia local):** commit 783b69b, igual no clone e em origin (git ls-remote em 27/12/2026); main continua a289b2e.
- **Entrou:** código, arte, geradores, testes, docs/ARTE_PROCEDURAL.md, docs/CENARIO_PLANO.md e TESTAR_CENARIO_PROCEDURAL.bat.
- **Ficou só na cópia local:** docs/previa_cenario, docs/previa_trajes e docs/previa_janelas (imagens; sem decisão), _arquivo/arte_procedural_personagens e tests/monster_gallery.gd (arte de personagens arquivada), CONTINUAR_AMANHA.txt, _arquivo/tools e os originais em tools/.
- **Testes num clone limpo do commit, antes do envio (27/12/2026, dados descartáveis):** --import; verificar_cliente 354 (também com TRONO_ARTE=procedural); hud_check 120, 0 falhas; 115 testes Python com Pillow: 2 falhas esperadas do cenário e só test_websocket_auth com erro na venv (passa no Python global); 3 testes do servidor OK; play.py padrão, TEST_PLAZA, TEST_FEMALE, TEST_MAPS e padrão com cenário novo saída 0.
- **No commit publicado o cenário novo vem desligado;** a mudança do padrão está na secção acima, ainda por publicar.

## Janelas ao estilo Ragnarok: HP/SP/XP, mochila, armazém e habilidades · 27/12/2026 (aprovado e publicado)

Pedido do usuário: "Acho que ficou muito bom, quero que faça um ajuste nas barras de hp, mana e xp, inventario flutuante os itens no inventario e na mochila em espaços quadrados como no ragnarok, a barra de hp, mana e xp também igual ao do ragnarok, caixa de habilidades também igual ao do ragnarok, depois disso quero que sugestões de melhoria do projeto". O "ficou muito bom" é lido como aprovação visual do que foi apresentado em 27/12 (trajes e cenário): NÃO é autorização para publicar nem para avançar para árvores (confirmar). Fluxo: orquestrador, executor Opus (ícones), revisor Opus, testes. Backup: C:\Projects\_backup_antes_hud_ragnarok\trono.tgz. Só o cliente mudou. Estilo do Ragnarok com arte própria.

- **Novo client/scripts/hud.gd:** janelas flutuantes (arrastar pela barra de título; posições em user://janelas.cfg). Informações básicas (nome, classe, nível, HP, SP, XP, ouro, botões, minimizar); barras HP/SP sob os pés do herói; Itens (grelha 8x5, separadores à esquerda, filtros, busca, roda); Equipamento (retrato e quadrados); Armazém (duas grelhas 6x6); Habilidades; barra de atalhos 1-5, H, J. O desenho e o rato partilham as mesmas áreas (hits).
- **Novo client/scripts/skill_icons.gd:** 11 ícones 24x24 gerados por código.
- **main.gd:** removidos o desenho e o rato antigos da mochila, armazém e barra; barras saíram do painel inferior; caixa de missões passa para baixo das informações; dá para andar e usar habilidades com a mochila aberta; escrever na busca já não dispara atalhos; HP/SP visíveis na Cripta (antes ficavam tapados); I ignorado dentro da Cripta.
- **Defeitos anteriores corrigidos:** 18 itens (16 da loja nova, Colete do Salgueiro, Couraça do Eco) apareciam duas vezes na mochila e no armazém desde 20/12 (o servidor manda quantidade e peça; agora _loose_amount mostra só o que sobra); teclas 3 e 5 não respondiam ao clique e as áreas estavam 20 px ao lado; contador do Conjunto do Sino só contava as peças do Guerreiro.
- **Revisão independente:** sem bloqueantes; notas antes das correções: barras 8,5, mochila e equipamento 7,5, armazém 8, habilidades e atalhos 8. Corrigidos os 4 importantes e os 7 menores (clique por área sob painéis, dica da loja, roda na busca, botão Missões, botão direito na busca, I na Cripta, janelas.cfg estragado, textos das habilidades, números com contorno, duplo clique). Sem nova nota.
- **Testes em 27/12/2026, depois das correções (dados descartáveis, servidores encerrados):** novo tests/hud_check.gd 120 verificações, 0 falhas (com janela: REVIEW_DIR para capturas; depois do último acerto do cartão de comparação repetiram-se só este e verificar_cliente); verificar_cliente 354, TRONO_CENA_OK; play.py padrão, TEST_FEMALE, TEST_PLAZA, TEST_FIELD, TEST_FIELD_NAV e TEST_MAPS saída 0; 115 testes Python: só test_websocket_auth dá erro na venv (falta httpx2), 23 saltados (sem Pillow). Antes das correções (só o cliente mudou depois): test_websocket_auth no Python global OK, 3 testes do servidor OK, três perfis na 8765 sem tracebacks (iniciante nível 2, casual nível 2, pró nível 3 com 1 morte no Guardião do Sino Partido, Guardião da Ruína vencido). tests/play.gd e hotbar_capture.gd ajustados às janelas novas.
- **Prévias:** docs/previa_janelas/ (mochila_e_equipamento, armazem, habilidades, cripta).
- **Defeito anterior encontrado nessa altura (CORRIGIDO localmente em 27/12, ver o topo):** com um dos 16 itens novos equipado, a comparação diz "Equipado: Nenhum", conta 0 e mostra um ganho falso (falta-lhes entrada em EQUIPMENT_COMPARE, main.gd _draw_equipment_comparison e _draw_individual_gear_comparison). Vai com a sugestão 2.
- **Limites:** ninguém jogou à mão com as janelas; o cartão de comparação continua escuro (agora fora da janela); os 16 itens novos não tinham raridade nem comparação (corrigido localmente em 27/12); nas posições iniciais, Equipamento e Itens tapam a coluna "+" do painel de atributos (arrastar); loja, diário, diálogos, atributos e talentos mantêm o estilo antigo; nível, classe e ouro repetem-se na barra inferior.
- **Sugestões apresentadas (por ordem):** 1) pôr a cópia de trabalho em git e publicar o que for aprovado; 2) tabela única de itens (servidor para cliente), com raridade e comparação para os 16 novos; 3) levar o estilo de janela à loja, diário, diálogos e atributos, e arrastar itens para atalhos e equipamento; 4) sessão com dois PCs e jogadores para equilíbrio; 5) TLS antes de abrir ao público; 6) continuar a tirar módulos do main.gd.

## Verificação de estado · 27/12/2026 (só leitura, código intacto)

Pedido do usuário: resumo de tudo o que foi feito, para decidir a próxima ação.
- **Publicado:** origin integracao/mvp-1.1.0.8.12 continua em 0ce7d56 (git ls-remote em 27/12/2026). Secções antigas marcadas "local, não publicado" que já estão nesse commit são histórico, não pendências.
- **Pendente de publicar nesta verificação:** três lotes, publicados depois (ver secção Publicação). A arte procedural de personagens está arquivada.
- **Registo que faltava (26/12):** tools/encaixes/heroina_trajes.py ganhou a opção --so-arqueiro-sino e o capuz de perfil da heroína, e heroina/traje_arqueiro_sino_arco.png foi regenerado. Esse PNG não é desenhado no jogo (a constante ARQUEIRO_SINO_ARCO só está definida em heroina_trajes.gd).
- **Processos:** nenhum Godot ou Python em execução e nada à escuta em 8000, 8765 ou 8766.
- **Testes:** não repetidos; os últimos são de 26/12/2026.

## Trajes pintados do Arqueiro e do Mago · todos os itens, heróis e heroínas · 26/12/2026 (aprovado e publicado em 27/12/2026)

Pedido do usuário: "Melhorar o conjunto de set do arqueiro para quando estiver equipado com qualquer armadura ou arco, no caso segurar arco da forma correta, e vestir a roupa como no set do sino partido. O mesmo para o mago e para as personagens femininas tem que ser igual". Backup: C:\Projects\_backup_antes_trajes_arqueiro_mago\trono.tgz.

- **Feito:** Arqueiro, Arqueira, Mago e Maga têm traje pintado em camadas com qualquer combinação válida de equipamento: 10 armaduras por classe (7 próprias e as universais Armadura de couro, Colete do Salgueiro e Couraça do Eco) e sem armadura, 7 arcos, 7 cajados, 3 aljavas e 3 orbes. O caminho antigo só serve ao Guerreiro e a peças de outra classe.
- **Como funciona:** tools/encaixes/trajes_arqueiro_mago.py junta camadas_arqueiro.py (corpo, aljava e arco refazem hero_archer.png píxel a píxel), camadas_mago.py (recupera hero_mage.png e devolve um mapa de partes, para recolorir por peça), cajados.py (cada cajado sai do seu ícone, posto na vertical), sem_armadura.py (corpo base com a arma no punho visível) e heroinas_arqueira_maga.py (mesmas camadas deformadas, 8 colunas). Grava client/assets/visual110/trajes/m, /f e /orbes (113 PNG) e client/scripts/hero_trajes.gd (MASCULINO, FEMININO, ORBES).
- **Cores:** tecido e debrum vêm de DESIGNS em worn_outfits.gd. No gerador, OMBROS dá a cor do capuz ou da capa e TECIDO ajusta 4 peças, para distinguir conjuntos parecidos. Em DESIGNS só mudou o tecido do Colete do Explorador (c05c34).
- **Para acrescentar um item:** linha em DESIGNS e em ARMADURAS, ARCOS, CAJADOS, ALJAVAS ou ORBES; correr o gerador (precisa de Pillow); depois Godot --headless --path client --import.
- **No jogo (main.gd):** _painted_outfit escolhe as camadas antes de calcular o quadro e _draw_painted_outfit desenha-as. O conjunto completo do Sino do Arqueiro passou a usar as mesmas camadas (29 píxeis soltos diferentes de hero_archer_sino.png limpo) e já mostra encantamento e a aljava equipada. Brilho de encantamento de arma, aljava e orbe atrás do corpo; de perfil, sem armadura, o corpo tapa o braço de baixo do arco; o arqueiro inclina-se e avança o arco ao atacar; orbe em esfera simples.
- **Guerreiro e Guerreira:** 0 píxeis diferentes do backup, com as 10 armaduras que podem vestir, parados, em marcha e a atacar (GALLERY=guerreiro).
- **Testes em 26/12/2026 (dados descartáveis):** suíte da raiz 115 testes: só test_websocket_auth dá erro na venv (falta httpx2; passa no Python global 3.12) e 2 falhas esperadas do cenário; test_health também passou contra um servidor temporário na 8766 (TRONO_BASE_URL); a 8000 estava ocupada por um serve_local.py alheio a este trabalho, que não foi parado; 3 testes do servidor OK; verificar_cliente 354 recursos, TRONO_CENA_OK; play.py padrão, TEST_FEMALE, TEST_PLAZA, TEST_FIELD, TEST_FIELD_NAV e TEST_MAPS saída 0 sem SCRIPT ERROR; três perfis masculinos e femininos na 8765, saída 0 e 0 tracebacks. Suíte, verificar_cliente e play.py padrão e TEST_FEMALE foram repetidos depois das correções da última revisão; os outros quatro cenários correram imediatamente antes delas; os três perfis (que não desenham trajes), os 3 testes do servidor e test_websocket_auth não, porque só mudaram arte e desenho do cliente. test_trajes_arqueiro_mago.py cruza os itens do servidor com as tabelas nos dois géneros.
- **Galerias (com janela, GENDER=feminino para as heroínas):** GALLERY=conjuntos, armas, piloto (62x74), guerreiro, encaixes, armaduras, corpo.
- **Notas das revisões independentes:** piloto: Arqueiro 8,5, Mago 7,5. Conjunto completo: Arqueiro 9, Arqueira 8,5, Mago 8,5, Maga 7. A seguir a essa nota corrigiu-se: manga da Maga de perfil (inclinada, larga na boca, com debrum e dobras, mão 2 px mais perto do corpo), contorno e sombra do pescoço, brilho de encantamento mais fraco (raios 16, 11 e 6, a 40% da opacidade por disco), Manto do Eco com ombros azuis claros 7f96e6 e debrum dourado, e a orbe da Maga sem armadura, à direita, a acompanhar o tronco. Estas correções ainda não têm nova nota.
- **Limites conhecidos:** o brilho Rúnico ficou muito discreto sobre relva; Eco e Estrelas são ambos azuis e distinguem-se pelos ombros e pelo tom; à direita, a Maga sem armadura não mostra a mão livre e a orbe fica junto à anca; arcos sem corda, como no Sino; arcos de topo distinguem-se por cor e por espinhos ou folhas, não pelo desenho completo do ícone; de perfil o cristal da Maga fica em parte atrás do rosto e do cabelo; virada para a direita vê-se um pouco mais de pescoço do que para a esquerda; o punho do Mago fica erguido sem cajado; Guerreiro com armaduras universais continua no estilo antigo. Ninguém jogou manualmente com estes trajes.
- **Decisão do usuário:** a Aljava do Sino Partido está castanha, como no conjunto de referência, e parece-se com a de couro; o ícone é roxo. Para a pôr roxa: cor 733566 em ALJAVAS.
- **Sem uso no desenho do jogo, mantidos:** heroina/veste_* de Arqueiro e Mago e traje_arqueiro_sino_arco.png (test_heroina exige-os) e hero_archer_sino.png (referência de cor).
- **Folhas para aprovação:** docs/previa_trajes/ (ampliado, conjuntos e armas; sufixo _f = heroínas). Não publicar sem decisão. Depois de copiadas, verificar_cliente TRONO_CENA_OK e 19 testes (trajes, heroína, auditoria de itens) OK.
- **Para ver no jogo:** abrir o jogo (em 27/12 não havia jogo nem servidor abertos).

## Cenário procedural · 1.ª prévia revista e refeita · 26/12/2026 (aprovado e publicado em 27/12/2026, desligado por omissão)

Pedido do usuário: "vamos continuar o nosso projeto exatamente como foi orientado da última vez". A próxima prioridade era fechar a 1.ª prévia do cenário (revisor independente pendente). Árvores, terrenos, props e casas continuam PARADOS até o usuário aprovar. Fluxo: orquestrador, revisor Opus, executor Opus, 2.º revisor Opus, testes. Estado publicado sem mudança: integracao/mvp-1.1.0.8.12, HEAD 0ce7d56 (git ls-remote em 26/12/2026). Backup antes de começar, sem data/: C:\Projects\_backup_antes_revisao_cenario\trono.tgz.

- **1.ª revisão (versão de 24/12, reprovada):** florido 3, liso 2, bagas 3, erva 2, rocha 6, chão 7,5. Cachos redondos com luz lateral liam-se como "3D"; arbustos 33 a 39 % e erva 71 % mais altos que os originais, na cidade, floresta e expedições (causa: a arte, não o código). O "~20 % nas expedições" anotado antes estava subestimado.
- **Correção (tools/procedural/cenario.py).** Sprites desenhados direto nos píxeis das caixas 295×75: arbustos em rosetas de folhas, flores e bagas grandes, erva de 3 folhas largas e 2 curtas; chão com menos ruído, capim, seixos e margem do trilho quebrada (máscara IoU 0,989). Ronda final curta: rocha numa só massa com menos estrias e trilho em manchas alongadas. Testes novos de tamanho, contorno (100 fases), luz e reamostragem; unittest.main() no fim; docstring de gerar.py; sha_referencia.json atualizado. main.gd e PNG originais NÃO foram tocados.
- **Notas finais do 2.º revisor, no tamanho do jogo (sem bloqueantes):** florido 7, liso 7, bagas 7, erva 7,5, rocha 7,5 (antes 6,5), chão 8 (antes 7,5). A rocha já não lembra "3D". Mostrar como prévia: mais perto do original, não igual.
- **Ficou abaixo (se o usuário quiser afinar):** risco horizontal no musgo e píxeis verdes soltos no bloco direito da rocha; rocha com menos contraste, sobretudo de noite; trilho um pouco liso; de noite nota-se menos a mudança de tom entre cidade e floresta; folhas dos arbustos menores e contorno mais escuro que no original; bagas iguais entre si; botão colado à flor. Contorno dos arbustos desce a 0,82-0,84 na pior de 100 fases de câmara (2 testes expectedFailure, alvo 0,87; corrigir exige subir o teto de contorno de 20 % para ~23 % e usar 3 px). Cintilação só simulada, não vista em vídeo.
- **Para avaliar:** TESTAR_CENARIO_PROCEDURAL.bat (novo; dados próprios ensaio-cenario-procedural; executado em 26/12: janela aberta, /health ok, 241 recursos, arte ligada, fecho limpo; não se jogou dentro) e [antes e depois](docs/previa_cenario/antes_depois.png) e [noite](docs/previa_cenario/noite.png) (original primeiro; a faixa cinzenta à direita é o fim do mapa). Documentos: [arte procedural](docs/ARTE_PROCEDURAL.md) e [plano do cenário](docs/CENARIO_PLANO.md) (inventário, recortes fixos, riscos e plano de árvores e casas, escrito em 24/12 antes da implementação). Captura: CENARIO_AMOSTRA=1 SPOT=100,330 (cidade) ou SPOT=1100,600 (floresta), REVIEW_DIR, tests/world_capture.gd com janela.
- **Testes em 26/12/2026 (dados descartáveis, servidores encerrados):** gerar --verificar OK (2 PNG); 107 testes Python na venv: 104 passam, 2 falhas conhecidas (expectedFailure acima) e test_websocket_auth com erro só por falta de httpx2 (passa no Python global 3.12); test_health com uvicorn temporário na 8000; 3 testes do servidor OK (correr a partir de server/); verificar_cliente 241 recursos com TRONO_ARTE=original e =procedural; play.py padrão, TEST_FIELD e TEST_MAPS saída 0 sem SCRIPT ERROR nos dois modos (antes do último retoque de rocha e trilho, que só muda PNG); três perfis na 8765 com 0 tracebacks, antes da correção da arte e sem mudança no servidor (iniciante nível 2 preso ao andar em linha reta, pró nível 4 com Guardião da Ruína vencido no nível 2 sem mortes, casual nível 2, login travado). Nota: na shell do agente, NoDefaultCurrentDirectoryInExePath=1 impede localizar_conta.py de achar INICIAR_JOGO.bat; remover a variável ao testar (no PC do usuário não existe).
- **Ambiente:** nenhum Python do PC tem Pillow/numpy; instalar com pip install --target numa pasta temporária (pillow==13.0.0 numpy==2.5.5) e usar PYTHONPATH com server/.venv.
- **Plano depois da aprovação:** árvores (82×94), depois terrain_0..2, props em código e casas.

## Arte procedural · diretriz: só cenário · 24/12/2026

Decisão do usuário ("está muito 3D, prefiro continuar uma arte 2D como estava antes"): Tessa, Guardiões, lobo, saqueadores, NPCs, personagens e itens ficam na arte 2D original; a arte procedural vale só para o cenário. Itens só voltam a ser procedurais se um dia igualarem o original. O trabalho das Fases 1-4 está arquivado, sem apagar, em _arquivo/arte_procedural_personagens/ (75 ficheiros; retomar = mover de volta, ver docs/ARTE_PROCEDURAL.md). Regras do cenário: bandas duras, alfa duro, contorno 1 px, sem sombra projetada, ≤64 cores por sprite e ≤200 por chão. As secções de Fase 1 a 4 abaixo são histórico desse trabalho arquivado; os seus "próximos passos" já não valem.

## Arte procedural · Fase 4 (metal, Guardiões, Velkran, espadas) · 24/12/2026 (local, NÃO publicado)

Pedido do usuário: "vamos avançar para fase 4". Fluxo: backup (C:\Projects\_backup_antes_fase4\proc.tgz), 2 executores Opus em paralelo (4A e 4B), revisor sénior, executor de correções, 2.º revisor, testers. Eu (orquestrador) fiz o registo em gerar.py, a ligação no main.gd e a atualização da referência SHA.
- **4A.** tools/procedural/metal.py (rampas de aço/ferro/bronze, placas com bisel, ferrugem, rebites, brilhos de runas, brasas), guardioes.py (cavaleiros de placas: Guardião da Ruína = guardiao_sino_partido, Guardião da Tempestade) e velkran.py. PNG em client/assets/procedural/characters/{guardiao_sino_partido,guardiao_tempestade,velkran}/{move,attack}.png (+ .import). main.gd: os três atlas passam por ProceduralArt.tex.
- **4B (piloto).** tools/procedural/itens.py: 11 espadas 64×64 (client/assets/procedural/icones/itens/espadas/). Troca em tempo de execução: `ProceduralArt.icones()` chamada no início de `_ready()` do main.gd (os dicionários official_item_icons/SHOP_STOCK/WARRIOR_SUITS ficaram intactos para os testes que os leem como texto). Investigação de ícones: 13 categorias, todas 64×64 RGBA, alfa 0/255 nos originais; hero usa o ícone da arma na mão (_draw_hero_item, ponto (6,31)/39). Outras categorias (escudos, arcos, cajados, armaduras, túnicas, vestimentas, aljavas, orbes, ferramentas, consumíveis, materiais, especiais) por fazer.
- **Correções após a 1.ª revisão (bosses 3/10, espadas 6,5/10):** desempenho bit-idêntico (cache de ruído, mancha só na caixa, 64 células por boss em ProcessPoolExecutor, TRONO_PROCESSOS=1 força sequencial; geração completa 85 s, --verificar completo 171 s); rastro do golpe seguindo a ponta da arma; marcha com pé levantado pela velocidade (sem quadros duplicados; muda os move do saqueador e da sentinela, herói/Tessa/lobo/hero_rig_proc.gd inalterados); alabarda do Velkran sem tapar a cara; faúlhas menos ruidosas; silhueta mais larga (Tempestade de frente 140 px contra 145 do original; de perfil 112 contra 146); seeds disjuntas; ícones com reflexos próprios e silhuetas distintas; testes mais rápidos (TRONO_TESTE_LENTO para a regeneração completa); docs/ARTE_PROCEDURAL.md atualizado.
- **Página de comparação reproduzível:** `python -m tools.procedural.pagina` regenera docs/comparar_arte_procedural.html (14,7 MB; quadros 0,2,4,6; bosses e espadas). tests/test_pagina_comparacao.py. Não foi aberta em navegador (só estrutura e tamanho verificados).
- **Testes em 24/12/2026:** verificar_cliente 265 recursos com e sem TRONO_ARTE (TRONO_CENA_OK); play.py padrão, TRONO_ARTE=procedural e TEST_FIELD=1 TRONO_ARTE=procedural saída 0 sem SCRIPT ERROR; suíte Python: 120 testes OK (2 saltados), com servidor temporário na 8000 (parado) e tests.test_websocket_auth OK com o Python global (a venv ainda não tem httpx2); três perfis com TRONO_ARTE=procedural: iniciante nível 2, pró nível 4 com Guardião da Ruína vencido no nível 3 sem mortes, casual nível 2, zero tracebacks, sonda de login travada à 7.ª tentativa.
- **Avaliação honesta (2.º revisor):** Sino 4,5/10, Tempestade 5/10, Velkran 4,5/10, espadas 7/10. Sem bloqueantes; prévia opcional desligada por omissão. Pendente/IMPORTANTE: armas soltas das mãos nos ataques (braços parados enquanto a arma gira), armas pequenas para a identidade (montante do Sino parece punhal, martelo da Tempestade parece lanterna, alabarda fina do Velkran), marcha curta (pés oscilam ~6 px no jogo), linguagem de blocos/"chibi" abaixo da pintura, Ferro/Cavaleiro/Aço do Guardião só distintos pela guarda, Ancestral e Guarda de Valedouro com cores trocadas. Menores: salto de pose entre move f0 e attack f0 (Velkran, Tempestade), faúlhas do Velkran parecem pó. Não vista dentro do jogo em janela, só capturas e ampliações.
- **Não feito (próximos passos):** tiles de mapa (investigar atlas visual060/063/plaza/expeditions; originais privados em tools/arte_texto/originais_terreno são só referência), heroína e trajes por camadas (hero_rig_f.gd e heroina_trajes.gd são gerados; mexe na arquitetura de desenho do main.gd, decisão à parte), outras categorias de ícones. Publicar exige autorização expressa.

## Arte procedural · prévia para avaliação · 24/12/2026 (local, NÃO publicado, aguarda avaliação do usuário)

Decisão do usuário (24/12/2026): usar arte procedural (gerada por código) para personagens, mapas, itens e acessórios, para deixar o projeto o mais profissional possível; pediu prévias substituindo modelos de personagens existentes, testes e comparação. Fluxo seguido: orquestrador, executores Opus, revisores sêniores e testers (regra permanente do usuário).
Estado: Fases 1 a 4 feitas (a 4 está na secção acima) e corrigidas depois da revisão final. Detalhes técnicos nas secções "Arte procedural · Fase 1/2/3" abaixo e em docs/ARTE_PROCEDURAL.md. A arte é ADICIONAL e só liga com TRONO_ARTE=procedural, `-- --arte=procedural` ou user://opcoes.cfg (arte=procedural); sem isso o jogo é idêntico ao publicado (confirmado por diff do main.gd contra o clone no commit 0ce7d56). TESTAR_ARTE_PROCEDURAL.bat inicia o ensaio com a arte nova e dados próprios (ensaio-arte-procedural). docs/comparar_arte_procedural.html (8 MB, offline) reúne as capturas original contra procedural.
Substituído em modo procedural: corpo base masculino desarmado do herói (encaixes em hero_rig_proc.gd), lobo, saqueador, sentinela rúnica e Tessa (atlas e tira do mundo). Fase 4 acrescentou Guardiões, Velkran e 11 espadas. Não substituído: heroína e trajes, outros itens, mapas.
Correções finais: patas do lobo cortadas e bocada na borda (margem ≥2 px em todas as células), pés alinhados a 0..+1 px das linhas do original (alinhar_pes em comum.py), `gerar --verificar` só verifica e não grava (o texto das secções anteriores que diz o contrário está desatualizado), testes de margem e de linha dos pés em tests/test_arte_procedural.py.
Testes em 24/12/2026: 97 testes Python passam (1 lento saltado, test_health com servidor temporário); verificar_cliente 248 recursos com e sem TRONO_ARTE; gerar --verificar OK nos 9 PNG; play.py padrão, TRONO_ARTE=procedural e TEST_FIELD=1 TRONO_ARTE=procedural saída 0 sem SCRIPT ERROR; capturas revistas.
Avaliação honesta (revisor): o herói e a Tessa estão maduros para avaliar; lobo, saqueador e sentinela ainda parecem placeholders bem feitos ao lado da pintura original (saqueador sem rosto e detalhe, sentinela de blocos, lobo de frente rígido). Cabelo e rosto do herói ainda mais simples que o pintado (~5 900 cores contra ~25 500). tessa_residente.png tem só 1 px de margem. user://opcoes.cfg não foi testado em jogo.
Próximo passo: o usuário avalia a página e o .bat; depois decidir se avança para a Fase 4 (materiais de metal e placas para Guardiões e Velkran, heroína e trajes por camadas, itens e acessórios, tiles de mapa) e se algum dia a arte procedural passa a padrão. Publicar exige autorização (incluir tools/procedural, client/assets/procedural com .import, scripts novos, docs, testes e o .bat; deixar o HTML de fora ou decidir).

## Arte procedural · Fase 3 (refinamento) · 24/12/2026 (local, não publicado)

Ronda de refinamento depois da revisão das Fases 1 e 2, que apontou arte "de outro jogo": 87 cores e alfa só 0/255, contra o original pintado com ~25 mil cores e 20 níveis de alfa. Detalhe em docs/ARTE_PROCEDURAL.md, secção "Fase 3".
- **Código alterado.**
  - raster.py: rampa densa de 9 tons, cor média do supersampling, luz refletida, ruído de valor e de temperatura com seed fixa, linhas internas a 85 %, alfa parcial no anel exterior a partir da cobertura dilatada, `Cena(espelho=)`.
  - paleta.py: `densa()`, halo mais claro, calça e bota mais claras.
  - heroi.py e esqueleto.py:
    - rosto mais estreito, olhos 3×5 com esclera e brilho, sobrancelhas, sombra da franja;
    - marcha mais ampla, perfil corrigido, direita com geometria espelhada;
    - margem de 2 px no topo.
  - humanoide.py: `ax` por direção, ombreiras e aço na sentinela, botas escuras no saqueador, Tessa com mais ondas e olhos legíveis.
  - lobo.py: perfil 14 % mais baixo, garupa e ponta da cauda.
  - gerar.py: SHA dos píxeis contra tools/procedural/sha_referencia.json e `--atualizar-referencia`.
  - comparar.py e esqueleto.py: código morto removido.
  - procedural_art.gd:
    - valida o tamanho da textura e o rig 4×4;
    - ativa por TRONO_ARTE (prioritária), `-- --arte=procedural` ou `user://opcoes.cfg` (`arte=procedural`).
  - verificar_cliente.gd: imprime o estado da arte procedural (continuam 248 recursos).
- **Ficheiros novos.** tools/procedural/requirements.txt, tools/procedural/sha_referencia.json, tests/test_arte_procedural.py e tests/procedural_art_check.gd.
- **Regenerados:** os 9 PNG de client/assets/procedural e hero_rig_proc.gd. PNG originais, data/ e bancos intactos.
- **Testes.**
  - `gerar --verificar`: determinismo OK e referência OK nos 9 PNG.
  - main.gd `--check-only` sem erros.
  - verificar_cliente: 248 e TRONO_CENA_OK, com e sem TRONO_ARTE.
  - play.py: saída 0 sem SCRIPT ERROR sem a variável, com TRONO_ARTE=procedural e com TEST_FIELD=1 + TRONO_ARTE=procedural ("Portal, deslocamento e regresso OK").
  - unittest discover, 95 testes: falha só test_health sem servidor. Com Pillow saltou 1 (o SHA regenerado lento); com o Python global saltaram 5 (os que precisam de Pillow).
  - test_health OK com servidor temporário na 8000 (TRONO_DATA_DIR temporário), já parado.
  - tests/test_arte_procedural.py: 10 OK, 1 saltado.
- **Avaliação honesta.** Mais perto do original: valores, halo e transições suaves. Continua visivelmente mais simples no cabelo e no rosto (~5 900 cores, contra ~25 500). O herói tem quase a largura do original, mas é mais cabeçudo e a marcha de perfil é menos ampla. A cauda do lobo de costas ainda é um bloco.
- **Capturas** em %TEMP%\arte_proc\fase3: corpo_original_x_procedural.png, jogo_lado_a_lado.png, mundo_original_x_procedural.png e antes_depois_refinamento.png. A arte da Fase 2 está guardada em fase3\antes.
- **Próximo.** O utilizador avalia. Depois: madeixas do cabelo e rosto, a Fase 3 de trajes por camadas e metal para os guardiões.

## Arte procedural · Fase 2 · 24/12/2026 (local, não publicado)

Monstros e Tessa em arte procedural (docs/ARTE_PROCEDURAL.md, secção "Fase 2").
- **Código encontrado.** Os monstros desenham-se sempre pelos atlas `characters/<tipo>/{move,attack}.png` (1280×640, 8×4 de 160). As tiras `visual110/*_real.png` são recurso nunca usado. O Guardião da Ruína usa `guardiao_sino_partido`. A Tessa do mundo vem de `townsfolk.png` (`_draw_resident`); `tessa_sprite` não é chamado.
- **Ficheiros novos.** tools/procedural/comum.py, lobo.py e humanoide.py. Os PNG ficam em client/assets/procedural/ (+ .import): characters/{lobo,saqueador,sentinela_runica}/{move,attack}.png, npc_tessa_atlas.png e tessa_residente.png. Também tests/monster_gallery.gd.
- **Ficheiros alterados.**
  - gerar.py: todos os grupos, `--so`, `--verificar` por PNG.
  - comparar.py: `--fase2`.
  - raster.render: parâmetro `grad_y`.
  - esqueleto.pose: parâmetro `fase=`.
  - procedural_art.gd: `trocar()`.
  - main.gd: atlas do lobo, do saqueador e da sentinela, `tessa_sprite` e a tira da Tessa via ProceduralArt, CRLF preservado.
  - verificar_cliente.gd: comentário, 240 → 248.
- **Decisões.**
  - Grelha lógica 80 ampliada ×2.
  - Pés nas linhas de ATLAS_ATTACK_ALIGNMENT, ataque 1/scale menor; constantes intactas.
  - Direita por geometria espelhada, com a luz sempre de cima-esquerda.
  - Alongamento `ax` para seguir as silhuetas largas originais: ×1,45/×1,48 nos humanoides, ×1,15 no lobo de frente e de costas, ×1,2 na tira da Tessa. Larguras finais a 85–100 % das originais.
  - Lobo com esqueleto quadrúpede (duas cinturas, IK nas quatro pernas, mandíbula articulada, cauda), trote diagonal de 8 fases e bocada.
  - Humanoides no espaço do herói (Corpo/pose/ik2) com rastro do golpe no atlas.
- **Testes, todos OK.**
  - `gerar --verificar`: SHA idêntico nos 9 PNG; o herói da Fase 1 manteve o SHA bb388bb9….
  - main.gd `--check-only` sem erros.
  - verificar_cliente: 248 e TRONO_CENA_OK, com e sem TRONO_ARTE.
  - play.py: saída 0 sem SCRIPT ERROR nos 3 clientes, com e sem TRONO_ARTE=procedural, e com TEST_FIELD=1 + TRONO_ARTE=procedural ("Portal, deslocamento e regresso OK").
  - unittest: 83 de 84 OK sem servidor com o Python global. Com server/.venv falha também test_websocket_auth porque falta o pacote httpx2 na venv (ambiente, não código).
  - test_health OK com servidor temporário na 8000 (TRONO_DATA_DIR temporário), já parado.
  - Galeria de monstros sem a variável idêntica píxel a píxel à de antes.
- **Capturas** em %TEMP%\arte_proc\fase2: atlas_*.png, jogo_lado_a_lado.png, jogo_<criatura>_x2.png, mundo_tessa_lado_a_lado.png.
- **Pendentes.** Guardiões e Velkran ficam com a arte original. A instalar: httpx2 na venv.
- **Próximo.** O utilizador avalia; depois a Fase 3 (heroína e trajes por camadas, metal e placas para os guardiões).

## Arte procedural · Fase 1 · 24/12/2026 (local, não publicado)

Nova direção: arte gerada por código (docs/ARTE_PROCEDURAL.md). Criados tools/procedural/ (paleta.py, raster.py, esqueleto.py, heroi.py, gerar.py, comparar.py), client/assets/procedural/hero_unarmed_detailed.png (+ .import), client/scripts/hero_rig_proc.gd (encaixes do esqueleto) e client/scripts/procedural_art.gd (interruptor). main.gd: hero_unarmed_sprite via ProceduralArt.tex e hero_body_rig via ProceduralArt.rig (só corpo base masculino; placas e heroína intactos). tests/equip_gallery.gd ganhou GALLERY=corpo. verificar_cliente.gd documenta a contagem (239 → 240). Ativar com TRONO_ARTE=procedural; sem a variável o jogo é igual. PNG originais intactos. Testes: --check-only OK; verificar_cliente 240/TRONO_CENA_OK com e sem a variável; play.py saída 0 sem SCRIPT ERROR nos dois modos; unittest: 83 de 84 OK sem servidor; test_health OK depois com servidor temporário na 8000 (dados num diretório temporário, já parado). Galeria padrão sem a variável idêntica píxel a píxel à de antes da mudança. Desvio do pedido: os encaixes de hero_rig.gd de frente/costas no repouso (y≈55) estão no punho da manga e não na mão; o corpo procedural tem punhos a 1–3 px dos punhos reais do original, mas difere 13–17 px desses números, por isso usa hero_rig_proc.gd. A polir: nuca de costas, franja de perfil, pernas de perfil. Capturas em %TEMP%\arte_proc\fase1. Fase 2 feita a seguir (secção acima).

## Referência de trabalho em 20/12/2026

A branch [integracao/mvp-1.1.0.8.12](https://github.com/jwellingtonjuniordev-dev/TronoFragmentado/tree/integracao/mvp-1.1.0.8.12) está publicada no GitHub. Confirme o HEAD com git ls-remote (a base antes de 27/12/2026 era 0ce7d56). Ficam só na cópia, sem publicar: .godot, data, caches, CONTINUAR_AMANHA.txt, tools/arte_texto/originais, tools/arte_texto/originais_terreno, tools/encaixes/originais_heroina, _arquivo/tools, _arquivo/arte_procedural_personagens, _arquivo/docs/conferir_mudancas.html, docs/previa_* e tests/monster_gallery.gd. O clone de publicação é C:\Projects\TronoFragmentado_publicar_8_12. A cópia de trabalho C:\Projects\TronoFragmentado não tem .git: compare-a ficheiro a ficheiro com esse clone, ignorando CRLF. A base anterior publicada é [1.1.0.8.9](https://github.com/jwellingtonjuniordev-dev/TronoFragmentado/tree/integracao/mvp-1.1.0.8.9), HEAD 7fb9111. Obtenha confirmação expressa antes de publicar. Preserve main, branches anteriores e bancos dos jogadores.

Consulte docs/MVP_1_1_0_8_12.md e LEIA_LOGIN.txt. O ZIP cumulativo vai sobre uma cópia da 1.1.0.8.9 publicada, da 1.1.0.8.10 ou da 1.1.0.8.11. Inicie TESTAR_MVP_1_1_0_8_12.bat ou ESCOLHER_GODOT.bat. Crie uma cópia da conta antiga uma vez e volte por CONTINUAR em recuperados-1.1.0.8.12. Enter sem utilizador abre ensaio-1.1.0.8.12.

## 1.1.0.8.12 · Sinos em uníssono

V em Valedouro permite explorar livremente o Vale e a Serra. WASD, E nas portas e portais, Espaço para combate e R para ritual. Lina e Oren são extensões narrativas de Halen e Elira. Há duas salas acessíveis, dois tipos de criatura comum com variantes, dois chefes e duas armaduras com visuais próprios e ícones reaproveitados. Os encontros são individuais e reativos. O ritual concede 80 ouro por parceiro uma vez por região. O servidor guarda etapas e prémios em chronicle. Posição e vida dos adversários reiniciam ao sair. Preservar F4 e os requisitos de reputação.

Passaram 58 testes Python da raiz e 3 do servidor, agora também no Windows (ver as secções de 19/12/2026). TEST_FIELD validou V, deslocamento via socket e regresso no Godot 4.7.2. TEST_MAPS entregou as duas trilhas. A revisão de seis capturas levou à correção do golem sobre uma casa. Teste de caminhos verifica portas, alvos e portais. Dois clientes simulados validaram as caças com posições preparadas, o ritual e a prevenção de prémio duplicado.

Antes de publicar, testar no Windows com duas janelas, contas copiadas, equipamento das três classes, reconexão e equilíbrio dos chefes. Pedir confirmação explícita. Próximas melhorias propostas são animações próprias, ícones exclusivos, caminhos que contornem obstáculos, mais interiores e combate cooperativo partilhado. Confirmar interesse antes de mudar a campanha.

## Testes no Windows · 19/12/2026

Cópia local em C:\Projects\TronoFragmentado, sem pasta .git: confirme a revisão antes de comparar com a branch. O Godot 4.7.2 incluído na pasta é a versão do projeto. O Godot 4.8 global em C:\Games não deve abrir o cliente sem migração aprovada.

Código encontrado: oito blocos `with sqlite3.connect(...) as db:` em server/main.py (save_world, load_world, prepare_storage, character_name_exists) e tests/test_game.py. Esse padrão confirma a transação mas não fecha a conexão. Comportamento observado no Windows 11 com Python 3.12.10: 18 erros em test_game.py com WinError 32 ao apagar a pasta temporária com o SQLite ainda aberto; no Linux isso não aparecia. Correção: `with closing(sqlite3.connect(...)) as db, db:`, a mesma forma do resto do servidor. Mantém commit e rollback, fecha o ficheiro e não altera esquema, dados nem jogabilidade.

Resultado: 54 testes da raiz e 3 do servidor passam no Windows. test_health passou com o servidor uvicorn local em 127.0.0.1:8000 e TRONO_DATA_DIR temporário. Os bancos dos jogadores não foram abertos. O módulo websockets não está instalado neste PC; os testes não precisaram dele. Não houve teste no Godot porque o cliente não mudou.

## Teste com três perfis de jogador · 19/12/2026

O usuário autorizou seguir as recomendações do assistente sem nova confirmação. Publicar, usar dados reais de jogadores e mudar o equilíbrio continuam a exigir autorização.

tests/playtest_perfis.py liga três clientes WebSocket a um uvicorn local com TRONO_DATA_DIR temporário. Cria as contas novato01, speedrunner e domingueira. Iniciante: Guerreiro que anda em linha reta, ataca sem alvo e não bebe poções. Pró: Arqueiro com rota BFS sobre a geometria do servidor, que sonda trapaças. Casual: Mago com duas sessões curtas e reconexão por token. Os bancos reais não foram usados.

Bugs encontrados e corrigidos em server/main.py:
1. Entrada simultânea: os heróis nasciam todos em (480,360), porque o modelo guardava o ponto livre do momento da ligação, antes do login. Como blocked() trata jogadores como sólidos, ficavam presos uns nos outros. Na primeira rodada, iniciante e casual não saíram do ponto inicial. Correção: free_spawn() ao criar ou selecionar o herói, e move_with_obstacles() ignora entidades enquanto o herói já estiver sobreposto.
2. Velocidade: cada mensagem move andava 14 px sem limite de ritmo. Correção: accept_move(), um balde de fichas a 20/s com rajada de 4; mensagens de paragem não gastam fichas. Medida sustentada: cliente normal ~230 px/s, cliente a ~500 msg/s ~285-308 px/s. Antes não havia teto.
3. Loja: o Arqueiro e o Mago compravam a Espada de ferro (exclusiva do Guerreiro) e perdiam 65 de ouro. O cliente mostra a mesma lista a todas as classes. Correção: o servidor recusa a compra com aviso.

Testes novos em test_game.py: test_simultaneous_spawn_can_move, test_move_rate_limited, test_buy_other_class_item_refused. Passam 57 testes da raiz (test_health com servidor) e 3 do servidor. O cliente Godot não mudou e não foi executado. Confirme o movimento no Windows a 30, 60 e 144 FPS.

Observações sem mudança (equilíbrio, aguardam decisão):
- O Arqueiro a fugir em círculo venceu o Guardião da Ruína (420 HP) no nível 2-3 com 1-3 poções, sem arma e sem morrer. O alcance de 150 supera o pulso de 92.
- Todos os heróis novos começam com 200 de ouro (STARTING_GOLD no servidor; decisão do usuário em 20/12/2026). A arma inicial do Arqueiro e do Mago custa 180, a do Guerreiro 65, e a tecla 4 exige arma.
- Ninguém morreu nos lobos, nem o iniciante sem poções.
- Andar em linha reta prende o herói em casas, por exemplo em (670,287) e (251,598). Isto reforça a prioridade dos caminhos que contornam obstáculos.

Próximo passo recomendado na altura: navegação por clique e seta com rotas que contornem casas, rio e cercas, usando a mesma geometria do servidor (feito, ver abaixo).

## Navegação, encaixes de equipamento e fluidez · 19/12/2026

Pedido do usuário: seguir as recomendações sem perguntar, exceto para publicar. Correr os três jogadores de teste após cada mudança. Melhorar os gráficos dos personagens e dos itens com arte definida em texto, mantendo o mesmo layout. Corrigir os encaixes de equipamento, os movimentos e a fluidez.

Entregas no cliente:
1. client/scripts/adventure.gd: clique para andar no Vale e na Serra. AStarGrid2D de 20 px usa o mesmo walkable() do servidor. A rota é desenhada em pontos e replaneada após 0,8 s parada. Esc ou WASD cancelam. A seta de objetivo segue a rota. Valedouro já tinha clique com A*.
2. Encaixes: client/scripts/hero_rig.gd é gerado por tools/encaixes/medir_maos.py a partir de hero_unarmed_detailed.png. Mão da arma e mão do escudo por direção e quadro. Frente e costas são medidas pelos píxeis de pele. Os perfis são medidos à mão sobre o atlas ampliado, porque o cinto engana o detector. main.gd usa esses pontos em _draw_equipped_hero. A armadura de placas usa o encaixe próprio somado ao movimento da mão de cada quadro.
3. Ciclo de passada [1,2,3,2] em vez de 1-2-3 a saltar. Nos perfis, a espada inclina para a frente (0,42 rad + golpe), o arco e o cajado avançam 7 px, e o escudo fica atrás do corpo em costas e perfis. A aljava balança com o passo.
4. Fluidez: _track_actor guarda uma posição desenhada que desliza até à posição do servidor (240 px/s mínimo, salto direto acima de 96 px). Heróis e monstros deixam de saltar 14 px por mensagem.

Arte em texto (comportamento observado e decisão): tools/arte_texto tem heróis (herois.py) e 71 ícones (itens.py) desenhados como grelhas de letras com paleta. Comparados lado a lado no tamanho do jogo (62×74 e 64×64), os originais pintados eram claramente mais detalhados. Os originais foram mantidos e conferidos byte a byte. As cópias de segurança estão em tools/arte_texto/originais, fora do cliente: dentro de client/assets elas faziam verificar_cliente.gd falhar ("No loader found"), porque o verificador carrega todos os PNG, mesmo os que estão numa pasta com .gdignore. gerar.py grava só esboços numa pasta indicada e nunca no cliente.

Testes:
- tests/test_game.py ganhou test_every_item_equips_for_its_classes. Cada classe tenta equipar e retirar os 46 itens: equipa os seus, recusa os de outra classe sem perder o item, e usa a poção pequena e a de mana. Os 46 itens têm ícone no cliente.
- Resultado: 58 testes da raiz passam (test_health com servidor local).
- Godot 4.7.2 no Windows: o cenário padrão das 3 classes, TEST_FIELD, TEST_FIELD_NAV (chega ao Moinho a partir do portal) e TEST_MAPS saem com 0, sem SCRIPT ERROR. tests/equip_gallery.gd capta 5 conjuntos × 4 direções × 4 quadros para rever os encaixes (REVIEW_DIR).
- Correção no harness tests/play.py: no Windows o Godot ignora XDG_DATA_HOME, por isso os três clientes partilhavam a sessão gravada. O Arqueiro retomava o token de outra conta e ficava na escolha de herói. Agora cada cliente recebe TRONO_DATA_DIR próprio, que é a chave do ficheiro de sessão.
- Três perfis após as mudanças: iniciante nível 2, missão dos lobos concluída, preso em (351,638) a andar em linha reta. Pró nível 4, lobos e floresta concluídas. Casual nível 2. Sem tracebacks no servidor.

Pendentes: rever no jogo, com janela, a 30, 60 e 144 FPS. Decidir o equilíbrio listado acima. Os bots andam em linha reta e não usam o clique, que é exclusivo do cliente.

## Equipamento igual ao inventário e ruínas · 19/12/2026

Relato do usuário: o herói equipava bem, mas o corpo não mostrava o item do inventário. Exemplo: ícone roxo, corpo verde. As ruínas tinham duas imagens, uma em pixel art e outra em 2D simples. O usuário pediu para verificar os outros personagens e depois autorizou publicar.

Código encontrado: armas, escudos, aljavas e orbes já desenhavam o ícone exato. As armaduras eram pintadas por worn_outfits.gd com cores escolhidas à mão, diferentes dos ícones. Exemplos: Colete do Explorador verde em vez de couro laranja, Bastião e Couraça da Guarda vermelhos em vez de azul e ouro, Placas reais vermelhas em vez de azul. Os trajes completos do Sino Partido usavam hero_warrior.png (aço e capa azul) e hero_archer.png (capuz verde), mas os ícones são roxos. Colete do Salgueiro e Couraça do Eco reaproveitavam os ícones do Batedor e do Bastião.

Correções:
1. worn_outfits.gd: as cores de cada armadura saem da quantização dos píxeis do próprio ícone. O painel inferior das placas usa o material da peça.
2. tools/encaixes/recolorir_trajes.py gera hero_warrior_sino.png (placas magenta, capa roxa, ouro) e hero_archer_sino.png (capuz roxo). main.gd usa estas versões. Os originais ficam na pasta.
3. O mesmo script gera os ícones próprios colete_do_salgueiro.png (verde) e couraca_do_eco.png (roxo e prata). O corpo usa as cores desses ícones.
4. A Fronteira Antiga mantém só forest_ruins (pixel art). _draw_forest_arch, o portal vetorial desenhado por cima, foi removido. Não tinha colisão.
5. Verificação dos outros personagens: Valedouro, expedições, cripta e jogadores remotos usam a mesma função _draw_equipped_hero. Monstros e NPCs têm um só sprite. As sobreposições antigas de lâminas (_draw_*_overlay) não são chamadas.

Testes: verificar_cliente.gd carrega 184 recursos e sai com 0. 58 testes da raiz passam. O cenário padrão das 3 classes, TEST_FIELD, TEST_FIELD_NAV e TEST_MAPS saem com 0, sem SCRIPT ERROR. Três perfis: iniciante nível 2, pró nível 4 com lobos e floresta, casual nível 2, sem tracebacks no servidor. Revisão visual: GALLERY=armaduras tests/equip_gallery.gd mostra cada ícone ao lado do corpo de frente, costas e perfil. SPOT=x,y tests/world_capture.gd capta um ponto do mapa.

Publicado com autorização do usuário: branch nova integracao/mvp-1.1.0.8.12 no GitHub, commit ff15719 (remoto confirmado por git ls-remote), criada a partir de integracao/mvp-1.1.0.8.9 (7fb9111) no clone separado C:\Projects\TronoFragmentado_publicar_8_12. main e as branches anteriores não foram alteradas. Ficaram fora: executável do Godot, bancos, .venv e tools/arte_texto/originais.

## Arco com fundo branco e pinheiro com sobras · 19/12/2026

Relato do usuário: o arco tinha uma camada branca opaca entre a corda e a madeira. Os pinheiros mostravam um pinheiro branco à esquerda. O usuário autorizou publicar após corrigir.

Causa encontrada: os ícones dos arcos estão limpos. O branco vinha do atlas do traje completo do arqueiro (hero_archer.png): fundo branco neutro opaco entre o arco e a corda e entre as pernas, mais um halo cinzento no contorno. tree_pine.png foi recortada de uma folha com vizinhos: meio pinheiro nevado à esquerda, uma tira verde à direita e píxeis ténues. As outras árvores e as casas tinham sobras menores do mesmo tipo.

Correções:
1. tools/encaixes/limpar_fundo.py remove manchas de branco neutro rodeadas de contornos escuros e o halo claro neutro junto à transparência. Preserva o brilho do aço (rodeado de tons claros) e as penas (tons quentes). recolorir_trajes.py aplica a limpeza antes de gerar hero_archer_sino.png. hero_archer.png original fica igual.
2. tools/encaixes/limpar_recortes.py mantém a peça principal de cada sprite de cenário e as peças pequenas dentro dela. Apaga pedaços na borda, fora da caixa e píxeis ténues soltos. Aplicado a tree_pine, tree_oak, tree_autumn, tree_blossom e house_cottage/guild/townhall/workshop. Originais em tools/encaixes/originais_cenario.

Testes: verificar_cliente 184 recursos, saída 0. 58 testes da raiz passam. Cenário padrão, TEST_FIELD, TEST_FIELD_NAV e TEST_MAPS saem com 0, sem SCRIPT ERROR. Três perfis sem tracebacks no servidor. Revisão visual: expedition_gallery na Serra com o traje roxo e os pinheiros limpos.

Publicado com autorização: commit 1fc83db na branch integracao/mvp-1.1.0.8.12, remoto confirmado por git ls-remote.

## Fontes e obelisco em pixel art · 19/12/2026

Pedido do usuário: redesenhar em pixel art 2D, no estilo do resto do cenário, a fonte junto à Elira, a fonte do Bairro das Runas (com água em cascata) e o obelisco das runas guardado pelas sentinelas.

Código encontrado: as três peças eram formas vetoriais em main.gd. A fonte junto à Elira (480,1000) eram círculos. O chafariz da praça leste (1445,645) era um círculo com uma coluna. O obelisco (1740,460) era um polígono cinzento com arcos. O servidor tem colisões para elas: (450,970)-(510,1020), (1413,613)-(1477,678) e (1718,397)-(1762,482). As barracas do mercado começam em y=661.

Entrega: tools/arte_texto/cenario.py desenha as peças píxel a píxel, com a paleta de pedra de ruins.png e das casas, contorno escuro e luz de cima à esquerda. Cada peça é uma folha de 8 quadros em client/assets/visual110:
- fonte_runas.png: chafariz de dois andares. A taça transborda em quatro cascatas com faixas de espuma que descem a cada quadro. Tem um repuxo, salpicos, ondas na bacia e uma faixa de runas na parede, que acende em sequência. Bacia centrada em (1445,637), dentro da colisão, terminando em y=659, antes da barraca.
- fonte_artifices.png: fonte de bairro com pilar, bica e dois fios de água, dentro da colisão do poço.
- obelisco_runas.png: obelisco de ardósia com fenda, runas que acendem de baixo para cima, centelhas e plinto de dois degraus com musgo. Mantém um anel rúnico pulsante no chão.
main.gd: _draw_scene_sprite escolhe o quadro pela animation_time (10 qps nas fontes, 6 no obelisco). Colisões, posições e marcas do servidor não mudaram.

Testes: verificar_cliente com 187 recursos, saída 0. 58 testes da raiz passam. Cenário padrão, TEST_FIELD, TEST_FIELD_NAV e TEST_MAPS saem com 0, sem SCRIPT ERROR. Três perfis sem tracebacks no servidor. Revisão visual com SPOT=1180,330, 1450,270 e 200,700 em tests/world_capture.gd. Publicado com autorização: commit ac376f3, remoto confirmado (o prompt anterior não chegou a registar isto).

## Posição guardada ao sair · 20/12/2026

Estado encontrado ao retomar: a cópia local tinha uma alteração por publicar e sem registo, feita depois de ac376f3. Só difere do clone em server/main.py e tests/test_game.py. Resolve a observação do playtest "a posição não é salva".

Código:
- `character_payload` grava `last_pos` [x, y] em Valedouro no JSON do herói. Não muda o esquema: é uma chave nova no mesmo campo de dados.
- `saved_position(data, pid, fallback)` repõe esse ponto ao selecionar o herói. Se o ponto faltar, não for numérico, não for finito, estiver fora do mapa ou bloqueado, o herói vai para o ponto livre de `free_spawn()`. Heróis antigos sem `last_pos` continuam a começar na praça.
- Expedições e Cripta guardam a posição à parte (`_field`, chronicle), por isso não sobrescrevem `x`/`y` de Valedouro. A morte devolve o herói à praça (480,360) na hora, então ninguém regressa morto junto aos monstros.

Testes executados em 20/12/2026, Windows, com TRONO_DATA_DIR temporário na pasta de rascunho:
- test_position_restored_on_login: (900,610) é reposto; (-50,99999) cai num SPAWN_POINT. 59 testes da raiz passam (test_health com uvicorn local em 127.0.0.1:8000) e 3 do servidor também. A primeira execução sem servidor falhou só em test_health, como esperado.
- Três perfis (tests/playtest_perfis.py, porta 8765): iniciante nível 2, lobos concluídos, preso 13 vezes ao andar em linha reta (ex. (723,302)). Pró nível 4, lobos concluídos, floresta pronta, Guardião vencido no nível 3 sem mortes. Casual nível 2 e reconexão com a mesma posição, (409,453) → (409,453). Sem tracebacks no servidor.
- O cliente Godot não mudou e não foi executado. Falta ver em janela que a câmara e o desenho entram bem num ponto fora da praça. _track_actor salta direto acima de 96 px.

Publicado depois, no commit c500537 (ver Título da janela).

## Título da janela · 20/12/2026

Pedido do usuário: a janela deve chamar-se "Crónicas do Trono Fragmentado". O Windows recusou renomear a pasta por estar em uso, e a pasta não precisa de mudar: o título vem do projeto.

Código encontrado: client/project.godot tinha config/name="Cronicas do Trono Fragmentado - MVP" (sem acento). main.gd, ao receber "welcome", impunha "Crónicas do Trono Fragmentado · MVP <versão>".

Alterações:
1. project.godot: config/name="Crónicas do Trono Fragmentado". Como o Godot deriva a pasta user:// do config/name, e isso deixaria órfãs a sessão e o herói lembrado, foram acrescentados config/use_custom_user_dir=true e config/custom_user_dir_name="Cronicas do Trono Fragmentado - MVP", a pasta antiga. Os dados dos jogadores ficam onde estavam.
2. main.gd (~linha 2427): window_set_title("Crónicas do Trono Fragmentado"), sem sufixo de versão.

Teste executado: verificar_cliente.gd no Godot 4.7.2 Windows, 187 recursos, TRONO_CENA_OK, saída 0. A janela não foi aberta; confirme o título visualmente. Pastas e repositório mantêm o nome TronoFragmentado. Publicado com autorização do usuário em 20/12/2026: commit c500537 na branch integracao/mvp-1.1.0.8.12, remoto confirmado por git ls-remote. Inclui o título da janela e a posição guardada ao sair (server/main.py, tests/test_game.py), e este prompt. O commit usou a identidade dos commits anteriores só por -c, sem alterar a configuração do git.

## Lote de oito pedidos · 20/12/2026 (em curso)

Pedidos do usuário: (1) testar todos os itens e achar inconsistências de equipamento por classe; (2) caixa flutuante à esquerda com o progresso das missões; (3) missões novas: derrotar o Guardião do Sino Partido e uma com as Sentinelas Rúnicas; (4) melhorar placas, lanternas e barracas; (5) textos flutuantes mais rápidos e sem caixa; (6) melhorar grama e piso; (7) todos os equipamentos visíveis no corpo como os do Sino Partido, para todas as classes; (8) personagens femininos: escolher género e depois classe, com arte feminina adaptada de todas as classes. Ordem decidida, do menor ao maior risco; um bloco de cada vez, com teste e registo.

Feito, só local, não publicado:
- Bloco 5, main.gd `_add_combat_effect`: duração × 0,55 (mínimo 0,5 s), subida mais rápida com abrandamento, desvanece nos últimos 0,15 s, sem `draw_rect` de fundo, contorno de 2 px em vez de 4. A explosão de impacto dos golpes mantém-se.
- Bloco 2, main.gd: `_collect_missions()` (extraída do Diário, mesmo conteúdo, com campo novo `progress` [atual,total]) e `_draw_quest_tracker()`, caixa em (8,54), 214 px, até 3 missões ativas ou prontas, barra e contagem, texto "Pronta: fala com Tessa." Escondida com qualquer painel aberto, na Cripta e antes do login. Código só no cliente, o servidor não mudou.

Testes: verificar_cliente 187 recursos, saída 0. Cenário padrão das 3 classes e TEST_PLAZA saem com 0, sem erro de script (harness corrido com server/.venv/Scripts/python.exe: o Python global não tem websockets e o play.py falha lá com [1]). A caixa de missões não foi vista numa captura: confirmar posição e sobreposição no jogo a 960×640. Não foram corridos os testes Python da raiz nem os três perfis, porque o servidor não mudou.

Aviso: o uvicorn órfão (PID 11548) ainda ocupa a porta 8000 e bloqueia test_health e o .bat do servidor. Não foi terminado.

Publicado: textos e caixa de missões, commit 9bde3cc (remoto confirmado). Daí em diante, só local:

- Bloco 1, auditoria de itens. Código encontrado: a loja do cliente (16 itens) mostrava a todas as classes os 12 itens exclusivos do Guerreiro, que o servidor recusa. Correção: main.gd `_item_class`, `SHOP_STOCK`, `_shop_entries`, `_shop_page_count`: a loja lista só o que a classe equipa (Guerreiro 12, Arqueiro 3, Mago 3 itens). A regra de classe do cliente espelha CLASS_EXCLUSIVE_ITEMS. Novo tests/test_auditoria_itens.py: os 46 itens têm ícone; regra de classe e preços/ATQ/DEF da loja iguais no cliente e no servidor; cada classe compra arma e armadura. Lacuna de conteúdo, sem alteração: Arqueiro e Mago têm 4 armas, 4 armaduras e 1 item de mão (só do Sino Partido); o Guerreiro tem 11, 7 e 7. Colete do Salgueiro e Couraça do Eco são universais por desenho. Não foi feita a revisão visual por classe (GALLERY=armaduras) nesta sessão.
- Bloco 3, missões novas, ligadas a Tessa depois das Marcas de Valedouro (marks_step 4): "Sentinelas Runicas" (5 kills de sentinela_runica, 280 XP e 320 ouro) e "O Guardiao do Sino Partido" (guardiao_tempestade, 500 XP e 600 ouro, só depois da anterior). Campos novos sentinel_quest, sentinel_kills, storm_quest em SAVE_FIELDS, herói novo, setdefault e payload (heróis antigos ficam 'locked'). interact_valedouro_marks devolve None no passo 4 enquanto as duas não estiverem concluídas, senão Tessa ficava presa à fala das marcas. Equilíbrio não medido: as recompensas foram escolhidas perto das vizinhas. Cliente: duas entradas novas em _collect_missions (diário e caixa). Testes novos em test_game.py: cadeia completa, kills fora de ordem não contam, defaults de heróis antigos.
- Testes de 20/12/2026: 65 testes da raiz; passam todos exceto test_health, que precisa do servidor na porta 8000 (passou noutra execução com uvicorn local; o órfão PID 11548 já tinha desaparecido). test_websocket_auth precisa do Python global: o server/.venv não tem httpx. verificar_cliente 187, saída 0. Cenário padrão play.py (server/.venv) saída 0. Três perfis (porta 8765, dados temporários): iniciante nível 2, pró nível 4 com Guardião vencido, casual nível 2, sem mortes nem tracebacks. Servidores de ensaio que iniciei foram parados.

## Loja, trajes e habilidades · 20/12/2026 (local, não publicado)

Pedido do usuário, antes de publicar o lote anterior: mais itens e armas de Mago e Arqueiro na loja; todos os equipamentos nos heróis como o conjunto do Sino Partido; habilidades novas por classe; recarga de 3 s no máximo (4,5 s nas mais fortes); menos mana.

Entregas (código encontrado → alteração):
- Loja: 16 itens novos, 8 de Arqueiro e 8 de Mago, três níveis (req. 5, 12, 20): Arco de cacador, Arco composto, Arco longo de teixo; Colete de cacador, Colete de couro batido, Colete do Patrulheiro; Aljava de couro, Aljava reforcada; Cajado de carvalho, Cajado de cristal, Cajado do Arquimago; Veste de seda, Manto do Conjurador, Manto do Arquimago; Orbe de vidro, Orbe do Vidente. Preços 300–2000, ATQ 15–34, DEF 6–26. Servidor: NEW_CASTER_RANGER_GEAR (ITEMS, CLASS_EXCLUSIVE_ITEMS, EQUIPMENT_LEVEL_REQUIREMENTS, SELL_PRICES). Cliente: SHOP_STOCK, ícones, cores em WornOutfits.DESIGNS. Ícones gerados por tools/encaixes/novos_icones.py (recolor de ícones existentes; Pillow não está instalado: usei pip install --target numa pasta temporária). Os dois carcases de aljava ainda mostram o sino do original. A loja passa a ter 3 páginas para o Arqueiro e o Mago.
- Trajes: código encontrado: só o Sino Partido tinha corpo pintado (Guerreiro: hero_warrior_sino; Arqueiro: traje completo com arco e aljava do Sino); as outras armaduras eram desenhadas por WornOutfits, incluindo o manto do Mago do Sino. Agora cada armadura de placas do Guerreiro (ferro, pedra, placas reais, trono, Bastião, Couraça da Guarda) usa um traje pintado próprio, recolorido a partir de hero_warrior.png por tools/encaixes/trajes_guerreiro.py, em main.gd WARRIOR_SUITS. Limite: os atlas pintados de Arqueiro e Mago trazem arco, aljava e cajado desenhados no corpo, por isso só servem ao conjunto completo do Sino. Os coletes e mantos de Arqueiro e Mago continuam desenhados por WornOutfits com as cores do ícone, como o manto do Sino do Mago. Igualar o Sino para eles exige corpos pintados novos sem arma.
- Habilidades (server/main.py, bloco "Habilidades"): Golpe Arcano (tecla 1) 9 s → 3 s, mana 15 → 10. Habilidade de classe (tecla 2) 7 s → 4,5 s, mana 25 → 16. Novas, teclas 3 e 5 (mensagem extra_skill, slot): Guerreiro, Giro Cortante (3 s, 12 MP, área 95 px, até 5 alvos, 1,35×) e Brado de Guerra (4,5 s, 14 MP, cura 15 % da vida e +25 % de dano por 6 s). Mago, Raio Gelido (3 s, 10 MP, 1,45×, lentidão 3,5 s) e Nova Arcana (4,5 s, 20 MP, área 110 px, até 6 alvos, 1,6×). Arqueiro, Chuva de Flechas (3 s, 12 MP, área 90 px, até 4 alvos, 1,25×) e Disparo Mortal (4,5 s, 18 MP, 2,6×, +35 % em alvos abaixo de 30 % de vida). Exigem arma. Sem alvo, sem mana ou com recarga ativa, nada acontece e o servidor avisa. Foi acrescentada regeneração de mana, 3 MP a cada 2 s, porque antes não havia nenhuma e com recargas curtas as habilidades dependeriam só de poções. O servidor envia skill_book no status; o cliente desenha as teclas 1, 2, 3 e 5 (nome, MP, recarga). A tecla 4 (especialização) não mudou. As novas habilidades não existem na Cripta. Não foram medidos valores de equilíbrio. Sinal observado: no perfil Pró (bots) o Guardião da Ruína caiu no nível 2, antes caía no 3; os bots usam as habilidades de 1 e 2. Rever com jogadores reais.
- Textos: tests/test_auditoria_itens.py agora também valida a loja ampliada (preços e atributos cliente = servidor; 62 itens com ícone).

Testes em 20/12/2026: 69 testes da raiz passam, exceto test_health (sem servidor na porta 8000). Novos: test_skill_cooldowns_and_mana_limits, test_extra_skills_each_class, test_extra_skill_needs_weapon_mana_and_known_slot, test_mana_regenerates. verificar_cliente 209 recursos, saída 0. Cenário padrão e TEST_PLAZA saem com 0. Três perfis sem tracebacks. Revisão visual: GALLERY=armaduras tests/equip_gallery.gd (trajes do Guerreiro e vestes novas) e tests/hotbar_capture.gd (nova, barra e caixa de missões com dados de exemplo). Não foi testado em jogo real: teclas 3 e 5 com janela, efeitos visuais das novas habilidades (reaproveitam os efeitos de classe), loja com as novas páginas.

Publicado com autorização em 20/12/2026: commit 9d00187 na branch integracao/mvp-1.1.0.8.12 (missões novas, loja ampliada, trajes do Guerreiro, habilidades, ícones), remoto confirmado por git ls-remote. Daí em diante só local.

## Capuz e gola pintados por código · 20/12/2026 (local, não publicado)

Pedido do usuário: vestimentas e itens feitos por código; pode pintar corpos novos sem armas. Código encontrado: hero_archer.png e hero_mage.png são uma só peça ligada (uma componente conexa por quadro) com arco, aljava e cajado no corpo, as mãos em posição de segurar a arma e outro rosto e cabelo. Não dá para tirar a arma por máscara, e o encaixe das armas (hero_rig.gd, medido na base desarmada) deixaria de bater. Por isso os corpos novos usam a base desarmada e a pintura é feita em GDScript, em client/scripts/worn_outfits.gd:
- `_paint_hood`: todo Colete de Arqueiro ganha um capuz pintado sobre a cabeça (cúpula com luz de cima à esquerda, contorno escuro, pregas, brilho no topo, debrum dourado na abertura do rosto, gola, ponta caída nas costas, perfis com abertura virada para a frente).
- `_paint_mantle`: as vestes e mantos do Mago (menos o do Sino, que já tinha o seu) ganham uma gola larga com debrum e jóia.
Revisão visual com GALLERY=armaduras tests/equip_gallery.gd. Resultado honesto: lê-se como arqueiro encapuzado e como mago de gola, mas a pintura por código é mais simples e mais arredondada do que o traje pintado do Sino Partido. Para igualar é preciso arte nova desenhada à mão, sem armas e com as mãos ao lado do corpo. Não foram pintados ombreiras de metal, braçadeiras nem mangas largas. Passam verificar_cliente (209 recursos) e o cenário padrão das 3 classes (saída 0). Não corridos: testes Python (o servidor não mudou), três perfis.

## Arte de cenário: placas, lanternas, barracas, relva e calçada · 20/12/2026 (local, não publicado)

Código encontrado: as placas (quatro de bairro e cinco de região), as seis lanternas e as três barracas do mercado eram retângulos, linhas e polígonos em main.gd. A relva e a calçada eram quatro folhas 960×640 (terrain_0..3.png, 64 cores) com quadrados de tom a olho nu e tijolos planos.

Entregas, todas por código, sem alterar posições nem colisões:
- tools/arte_texto/cenario2.py, pixel art píxel a píxel: lanterna.png (8 quadros, chama a tremer, poste e base de ferro), barraca.png (8 quadros, toldo listrado a ondular, banca de tábuas, maçãs, pão, jarro e bandeira), placa_regiao.png (tábuas, pregos, dois postes, painel escuro para o texto) e placa_distrito.png (placa suspensa por correntes). main.gd: `_draw_scene_sprite` ganhou o argumento `phase` (as lanternas e barracas não piscam todas juntas); `_draw_city_districts`, `_draw_expansion_decor`, `_draw_region_signs` usam os sprites. O texto das placas continua a ser escrito pelo jogo no mesmo sítio. As bolhas de luz noturna das lanternas mantêm-se, agora como discos suaves.
- tools/arte_texto/terreno.py: refaz as quatro folhas do terreno. Relva em manchas orgânicas, tufos com realce, flores e trevos, margem sombreada junto à calçada. Calçada com luz em cima e sombra em baixo de cada pedra, desgaste, lascas e musgo nas juntas. O traçado das estradas é o original, medido pelas folhas. Originais guardados em tools/arte_texto/originais_terreno (não publicar; o script parte deles e é repetível).
- Revisão visual com SPOT=x,y tests/world_capture.gd em 1100,520 e 250,300. A captura sai escura (tinta de noite); o aspeto de dia não foi visto.

Testes: verificar_cliente 213 recursos, saída 0; cenário padrão e TEST_FIELD saem com 0. Os testes Python não foram corridos (o servidor não mudou). Não foi feita captura do mercado de dia nem uma volta no jogo.

## Personagens femininos · 20/12/2026 (local, não publicado)

Pedido do usuário: ao criar o personagem escolher o género e depois a classe; desenhar os femininos a partir dos masculinos, adaptando os itens de todas as classes.

Servidor (server/main.py): `GENDERS`; campo `gender` ('masculino' ou 'feminino') escolhido só na criação, a partir de msg.gender sem diferenciar maiúsculas; valor em falta ou inválido, incluindo clientes antigos, fica masculino; está em SAVE_FIELDS, no modelo de herói novo, no status e em `public_player` (os outros jogadores veem o género). Heróis antigos entram como masculinos. O género não muda depois de criado: um nome já existente ignora o gender enviado. Testes novos em tests/test_game.py: test_gender_chosen_at_creation_and_persisted, test_gender_defaults_and_validation.

Cliente (main.gd): criação em dois passos, nome → menu de género (gender_picker, Masculino/Feminino) → menu de classe, ESC cancela em qualquer passo; a mensagem "name" leva gender. Desenho: `appearance.gender == "feminino"` escolhe o corpo, o traje e a camada de cabelo; as mãos das armas acompanham a silhueta (`WornOutfits.female_scale`).

Arte por código, sem arte desenhada à mão (tools/encaixes/corpos_femininos.py, Pillow): para a base desarmada, os 7 trajes de placas do Guerreiro e o traje do Sino do Arqueiro grava <nome>_f.png, a mesma grelha 4×4 de 96×112, com deformação horizontal linha a linha (ombros e cintura mais estreitos, quadril marcado). hero_hair_f.png é uma camada de cabelo comprido na cor do cabelo da base (madeixas à frente, manto de cabelo atrás, madeixa de lado), desenhada por cima da roupa; o capuz do Arqueiro cobre-a. worn_outfits.gd: vestes e armaduras desenhadas por código estreitam-se pela mesma função (`build(..., female)`); capuz e gola não mudam. Os ícones e as armas são os mesmos.

(Substituído depois pela secção Heroína desenhada a partir da Tessa.) Limites da primeira versão: a cabeça e o rosto são os do masculino (só o cabelo e a silhueta mudam; sem pestanas, boca ou lábios); o cabelo tem uma só cor e um só estilo; coletes de couro e mantos de cada classe usam a mesma silhueta feminina. NPCs não mudaram. Revisão visual pela galeria: GENDER=feminino tests/equip_gallery.gd (encaixes_f.png) e GENDER=feminino GALLERY=armaduras (armaduras_f.png). Não foi vista a janela de criação do jogo, nem o desenho de uma heroína ao lado de um herói no jogo real.

Testes de 20/12/2026: 71 testes da raiz passam, exceto test_health (sem servidor na porta 8000). verificar_cliente 223 recursos, saída 0. Cenário padrão, TEST_PLAZA, TEST_FEMALE (novo: heróis de teste femininos em tests/play.py) e TEST_FEMALE com TEST_FIELD saem com 0, sem erro de script. Os três perfis não foram corridos nesta mudança.

Publicado com autorização do usuário em 20/12/2026: commit bfe0af1 na branch integracao/mvp-1.1.0.8.12 (capuz e gola, arte de cenário e personagens femininos), remoto confirmado por git ls-remote. test_health passou com um servidor temporário na porta 8000 (dados descartáveis, encerrado depois): 71 testes da raiz passam. Falta rever no jogo, e a publicação seguinte exige nova autorização: criação de personagem, loja, teclas 3 e 5, capuz e gola, cenário de dia, heroínas das três classes em câmara normal.

## Heroína = Spritesheet Aventureira · 20/12/2026

Pedido do usuário: usar o spritesheet que criou (Downloads, "Spritesheet Aventureira.png") como personagem feminino; depois de aprovado e publicado, as vestimentas das heroínas devem parecer as dos heróis, desenhadas se necessário.

Código encontrado: folha de 1774×887, 8 colunas (marcha) × 4 linhas (frente, costas, esquerda, direita), com restos vermelhos no alfa; quadros 0 e 7 de frente/costas têm os pés juntos, de lado o quadro 5.
Publicado, commit d21c9fa (remoto confirmado por git ls-remote), com autorização do usuário:
1. tools/encaixes/heroina_aventureira.py (Pillow) limpa e reduz a folha (escala 0,529, pés em y=106) para client/assets/visual110/hero_heroina.png, 768×448. A folha original está em tools/encaixes/originais_heroina (fora do repositório).
2. client/scripts/hero_rig_f.gd: mãos por direção, aljava, marcha [1,2,3,4,5,6,7,0] a 16 quadros/s, repouso por direção [0,0,5,5]. main.gd usa isto quando gender é feminino; heroínas nunca usam os corpos pintados masculinos. Removidos os corpos femininos antigos (Tessa, corpo estreitado).
3. worn_outfits.gd `build_heroina`: recolore gibão, saia, cachecol e mangas com as cores da tabela DESIGNS (vem dos ícones).

Segunda parte, vestimentas como as dos heróis, publicada no commit 079a702 (formas pintadas por código em heroine_outfits.gd). Substituída depois pela terceira parte, abaixo; o ficheiro foi removido.

Terceira parte, trajes das heroínas a partir dos trajes dos heróis · local, não publicado. Pedido do usuário: resultado mais próximo do traje do Sino Partido masculino, desenhado à mão para Guerreiro, Arqueiro e Mago. Não há desenho manual possível aqui; a solução foi reaproveitar a arte pintada dos heróis, deformada para as proporções da heroína.
- tests/dump_overlays.gd (Godot) grava as 24 vestes de WornOutfits sobre a base masculina. tools/encaixes/heroina_trajes.py (Pillow, usa Image.MESH) adapta-as e grava client/assets/visual110/heroina/*.png (8 colunas × 4 direções) e client/scripts/heroina_trajes.gd (tabela e mãos de quem veste placas). Comando: godot --headless ... dump_overlays.gd com OUT_DIR, depois python heroina_trajes.py <client> <OUT_DIR>.
- "suit" (armaduras de placas do Guerreiro, as 7 pintadas): o corpo masculino é deformado (cabeça ×1,14 em altura, tronco ×0,90, ombros ×0,84), a cabeça e o cabelo masculinos saem e entram os dela, incluindo o cabelo caído nas costas. Marcha 1,1,2,3,3,2,2 e repouso no quadro 0 (a sua própria marcha de 8 quadros não existe nestes trajes).
- Traje do Sino do Arqueiro com arco e aljava (como no herói, só com Colete do Sino Partido + Arco do Sino Partido + aljava): o capuz é o do herói e só o rosto dentro da abertura é o dela.
- "overlay" (couro, coletes com capuz, vestes e mantos do Mago, Couraça do Eco, Colete do Salgueiro): a veste pintada do herói, deformada, por cima do corpo dela, que mantém pernas e botas; o cachecol dela toma a cor da veste. As universais (Armadura de couro, Colete do Salgueiro, Couraça do Eco) foram gravadas como Guerreiro, sem a variação por classe.
- main.gd: `_heroina_traje`, `_heroina_texture`; encaixes de placas por HeroinaTrajes.PLACAS_MAO_*; o brilho de encantamento usa o próprio corpo vestido. heroine_outfits.gd e WornOutfits.build_heroina foram removidos; heroína sem traje na tabela aparece com a roupa original.
Limites: o traje do Mago é a veste de código dos heróis (o Manto do Sino Partido masculino também é) adaptada, sem pele nem desenho novo; os trajes pintados por deformação podem ter pequenas imperfeições nas bordas; o capuz do Arqueiro é maior que o dos heróis; o rosto dentro do capuz é só a recorte do rosto dela; a marcha dos trajes pintados é a do herói (4 quadros). Armaduras com outros nomes não entram na tabela.

Testes em 20/12/2026 (Windows, dados e servidores descartáveis): verificar_cliente 239 recursos na terceira parte (só PNG e WAV contam), saída 0; o servidor não mudou, por isso os testes Python não foram repetidos. Godot 4.7.2: cenário padrão com TEST_FEMALE e sem, TEST_PLAZA, TEST_FIELD, TEST_FIELD_NAV e TEST_MAPS femininos saem com 0, sem erro de script. PERFIS_GENDER=feminino com novato01, speedrunner e domingueira (três execuções ao longo da sessão): sem findings, sem tracebacks, iniciante nível 2, casual nível 2, pró nível 3-4. Testes Python não repetidos (o servidor não mudou). Revisão visual: GENDER=feminino tests/equip_gallery.gd e GENDER=feminino GALLERY=armaduras mostram as 24 armaduras.

## Luz do herói à noite · 20/12/2026 (local, não publicado)

Estado: trajes das heroínas a partir dos trajes dos heróis publicados no commit b7ea579 (remoto confirmado por git ls-remote), com autorização do usuário.
Pedido do usuário: retirar a lanterna que o herói carrega quando o cenário fica de noite e criar uma luz ao redor do personagem, numa área de 112 px.
Código encontrado: main.gd `_draw_night_lighting` desenhava um halo de 90 px deslocado para o lado, uma haste e uma esfera de lanterna junto ao herói. Alteração: removidas a haste e a esfera; `_draw_hero_light` desenha 14 anéis quentes concêntricos de raio máximo 112 px (HERO_LIGHT_RADIUS), centrados no corpo (pés −30 px), com opacidade acumulada de cerca de 48 % no centro. Interpretei "112 px" como raio. As lanternas de rua e as luzes das casas não mudaram. Só existe esta iluminação no mundo de Valedouro; a noite dura 30 minutos reais a cada 3 horas.
Gancho de teste novo: TRONO_FORCE_NIGHT=1 força a noite; tests/world_capture.gd aceita HERO=x,y para pôr um herói no mapa. Comando: TRONO_FORCE_NIGHT=1 HERO=660,520 SPOT=420,300 godot --path client --resolution 960x640 --script res://../tests/world_capture.gd.
Testes: captura de noite revista (halo sem lanterna); verificar_cliente, cenário padrão e TEST_PLAZA sem erros. Não visto em jogo com janela, nem com o ciclo real de noite.

## Análise do projeto · 20/12/2026 (só leitura, sem alterações de código)

Estado: branch integracao/mvp-1.1.0.8.12 no commit 68df045 (remoto confirmado). Código encontrado: server/main.py 2675 linhas; client/scripts/main.gd 4794 linhas, com 148 funções e as maiores `_process` (594 linhas), `_input` (452) e `_draw` (444); 71 testes Python da raiz (47 em test_game.py), 3 do servidor; client/assets com 71 MB. Os 24 itens de armadura do servidor têm traje feminino e design masculino (verificado por script). Servidor: chat limitado a 0,6 s e 160 caracteres, movimento a 20/s, login com PBKDF2 sem limite de tentativas por conta ou IP (código encontrado, não testado), ligação sem TLS.
Melhorias sugeridas, por ordem:
1. Rever em jogo com janela, duas contas e contas copiadas: criação feminina, trajes das heroínas das três classes (armas nas mãos, marcha de 4 quadros nos trajes pintados), loja, teclas 3 e 5, luz da noite, título da janela. Nada disto foi visto fora de capturas.
2. Testes automáticos novos: cobertura de TRAJES contra os itens de armadura do servidor, gender nos três perfis do playtest como parte da suíte, e uma verificação de que cada PNG de traje tem 768×448.
3. Dividir main.gd (`_process`, `_input` e `_draw` em módulos); o custo de cada alteração visual cresce com o ficheiro.
4. Segurança antes de acesso público: limite de tentativas de login, TLS, tamanho máximo de mensagem WebSocket e carga.
5. Limpeza: parâmetro `female` e `female_scale` de WornOutfits.build sem uso, tools antigas (arte_texto/originais, encaixes/originais) e documentos README/CHANGELOG das versões antigas na raiz (cerca de 80 ficheiros).
6. Equilíbrio (decidido em 20/12/2026: ouro inicial 200 e investida do Guardião; antes: Arqueiro que foge em círculo vencia o Guardião da Ruína; ouro inicial 100 contra armas de 180; recompensas das missões novas; habilidades novas sem medições com jogadores reais.
7. Conteúdo: itens de mão e armas do Arqueiro e do Mago abaixo dos do Guerreiro; trajes das heroínas dependem da arte dos heróis; combate cooperativo partilhado.

## Revisão retroativa, arquivo e refatoração · 24/12/2026 (local, não publicado)

Pedido do usuário: rever o código e tirar o excesso de ficheiros (ou guardá-los à parte). Regra permanente do usuário (memória do projeto): trabalhar com orquestrador, devs sêniores/revisores e subagentes, e testar no formato já designado (testes Python, verificar_cliente.gd, cenários Godot de play.py, três perfis). Backup antes de começar, fora do projeto e sem data/: C:\Projects\_backup_antes_refatoracao\trono.tgz.

Feito (subagentes: revisor Opus da luz e números, inventário Sonnet, revisor Opus de refatoração, executor Sonnet, revisor Opus final):
1. Revisão retroativa dos números de dano e da luz, corrigida: a abertura de luz acompanha a posição desenhada do herói (actor_motion draw); `night_overlay` usa uma GradientTexture2D radial criada uma vez (antes 400 polígonos por quadro); halo quente 0,008; dano recebido por outro jogador sai branco e o seu vermelho (`_add_incoming_damage`); dano 0 vira "Miss"; cura 0 não aparece; removido o "PULSO DAS RUINAS!" repetido; pop dos números 0,5/0,3; sem brilho branco por cima.
2. Arquivo: `_arquivo/` na raiz, mantendo caminhos relativos (95 ficheiros): TESTAR_MVP_1_1_0_8_7 a 8_11.bat, ADICIONAR_6_FRAGMENTOS_JOHN.py, listar_contas.py, PLANO_DE_DESENVOLVIMENTO.md, docs MVP_* antigos (ficam docs/MVP_1_1_0_8_6.md e 8_12), CORRECAO_*, SINCRONIZAR_*, DIAGNOSTICO_*, docs/conferir_mudancas.html (9 MB, ignorado pelo git por linha própria no .gitignore), client/CHANGELOG_1_1_0_7_5.md, tools/encaixes/originais_cenario, tests/field_gallery.gd. Caches __pycache__ e .pytest_cache apagadas. `_arquivo/` NÃO está ignorado: ao publicar, usar git mv/commit para a movida. Links de docs/ROADMAP.md, TESTES.md, MVP_1_1_0_8_12.md, LEIA_LOGIN.txt e CONTINUAR_AMANHA.txt atualizados para ../_arquivo/docs/. Existe também docs/historico/ (arquivo documental anterior).
3. Refatoração sem mudar comportamento (main.gd 4978 → ~4816 linhas): removido o terreno antigo da vila (_draw_isometric_ground, _draw_roads etc.), as sobreposições antigas de lâmina (_draw_*_blade_overlay), 19 variáveis/preloads e 6 constantes nunca lidas (EQUIPMENT_CLASS_REQUIREMENTS, TREE_BASES, ROCKS, BUSHES, GATHER_CHANCES, AUTO_REPATH_INTERVAL), gear_levels no servidor; `_collect_missions` extraída para client/scripts/missions.gd (Missions.collect(profile)). Nenhum PNG/WAV apagado (239 recursos).
Testes em 24/12/2026: verificar_cliente 239, saída 0; play.py padrão, TEST_FEMALE e TEST_PLAZA saída 0, sem SCRIPT ERROR; 80 testes Python passam (test_health com servidor temporário); três perfis (novato01, speedrunner, domingueira): iniciante nível 2, pró nível 3 com Guardião vencido, casual nível 2, sem mortes nem tracebacks, sonda de login travada à sétima tentativa.
Resolvido depois, a pedido do usuário, e publicado no commit 0ce7d56: (a) cripta: const CRYPT_BLOCKS no cliente (main.gd) igual ao CRYPT_BLOCKS do servidor, usada por _crypt_find_path, _crypt_find_attack_route e _draw_crypt_dungeon; tests/test_cripta_blocos.py compara os dois. (b) Curas: Brado de Guerra, Vigor e Sintonia Arcana (mana, kind "mana", número azul) enviam healing_effect com send(pid) (só o próprio jogador vê; a poção usa broadcast); o Vigor envia um número por alvo atingido; a cura da ação heal da cripta continua sem número. Testes: 84 passam (test_health com servidor temporário), verificar_cliente 239, play.py padrão e TEST_FIELD saída 0, três perfis sem tracebacks. Pendentes: (c) extrações seguras seguintes: _item_icon/_item_description para item_text.gd, _crypt_find_path para crypt_nav.gd, tabelas do servidor para game_data.py (testes fazem patch.object em main); não extrair _process/_input/_draw nem socket() sem plano. (d) Comentário órfão "must match TREE_TRUNKS" antes de BARRELS em main.gd. (e) Rever em janela: números menores, luz maior, curas com número.

## Revisão em jogo, números de dano e luz da noite · 24/12/2026 (local, não publicado)

Resultado da revisão em janela feita pelo usuário (24/12/2026): criação com género, trajes das heroínas nas 3 classes, loja (3 páginas do Arqueiro e do Mago), teclas 3 e 5, caixa de missões, título da janela e investida do Guardião da Ruína estão OK. Problema: a luz da noite ofuscava o personagem.

Pedidos e alterações (só cliente, o servidor não mudou):
1. Luz da noite: código encontrado, o escurecimento (rect de 53 % de opacidade) cobria o herói inteiro. `NightLight.night_overlay` (night_light.gd) abre um buraco no escurecimento: totalmente claro até 70 px do herói, desvanece até 128 px, opacidade total fora. O halo quente baixou de 0,045 para 0,02 por anel. Constantes HERO_CLEAR_RADIUS e HERO_FADE_RADIUS. O usuário falou em 120 px; interpretei como raio, com a transição a acabar em 128 px (ajustável).
2. Textos flutuantes: ao atacar, só o número de dano aparece. Removidos o nome da habilidade, "+XP +ouro" (combat_reward), o prémio do baú (chest_reward) e o texto de item obtido (item_float). Esses ganhos continuam no registo/painéis. Mantidos: cura, avisos do Guardião (fase, pulso), "CRIADO/FALHOU" da forja.
3. Estilo Ragnarok: `_add_damage_number` / `_draw_damage_number` em main.gd, só o número, sem "HIT". Branco = dano que causas; amarelo grande com explosão de raios e tremor = crítico; vermelho = dano que recebes (monstros e Guardião); verde "+N" = cura; "Miss" pequeno. Entra ampliado e assenta em 0,14 s, sobe em arco com deriva e jitter, contorno preto grosso, sombra e brilho no topo. A fonte é a padrão do Godot, não uma fonte de dígitos desenhada; o aspeto de Ragnarok é aproximado.
4. Testes: tests/world_capture.gd ganhou DMG=1 (DMG_T fase) para capturar números de exemplo; comando: DMG=1 HERO=660,520 SPOT=420,300 REVIEW_DIR=... Capturas revistas, noite com herói nítido e números legíveis. verificar_cliente 239 recursos, saída 0; cenário padrão play.py (server/.venv, GODOT=caminho do exe) saída 0, sem SCRIPT ERROR. Testes Python e três perfis não repetidos (servidor intacto). Não visto em jogo real com combate.
Ajuste pedido depois pelo usuário (24/12/2026): círculo de luz maior, HERO_CLEAR_RADIUS 90 e HERO_FADE_RADIUS 160 (antes 70 e 128); números menores, tamanho base 18 (crítico 26, Miss 12; antes 26, 36 e 16), contorno 4/5 e subida reduzida. verificar_cliente 239 recursos, saída 0; capturas revistas.
Pendente: confirmar em janela o tamanho e a legibilidade dos números em combate real, e a abertura de luz ao andar de noite (TRONO_FORCE_NIGHT=1). Publicar exige autorização.

## Equilíbrio, Guardião e divisão do main.gd · 20/12/2026 (publicado na branch integracao/mvp-1.1.0.8.12)

Decisões do usuário: ouro inicial passa a 200; o Arqueiro não pode vencer o Guardião da Ruína só a andar para trás; dividir `_process`, `_input` e `_draw` do main.gd em etapas; TLS fica para depois; publicar tudo e seguir a sequência de melhorias.
- Ouro inicial: constante `STARTING_GOLD = 200` em server/main.py; os testes usam `game.STARTING_GOLD` (os valores absolutos do tests/test_game.py passaram a ser relativos a ela).
- Guardião da Ruína (só ele, não o Guardião do Sino Partido): investida. Se o herói mais próximo está entre 100 e 260 px e não há pulso nem investida em curso, o chefe avisa durante 0,8 s (mensagem `guardian_dash_warning` com x, y, tx, ty, duration) e depois avança em linha reta até 45 px do alvo, parando em obstáculos. Cooldown por fase 5 s, 4 s e 3,5 s. Atordoado, não investe. O raio de perseguição do chefe subiu de 200 para 260. Cliente: linha vermelha do chefe ao alvo e uma bola dourada que avança durante o aviso. Constantes GUARDIAN_DASH_MIN, GUARDIAN_DASH_MAX, GUARDIAN_DASH_STOP e GUARDIAN_DASH_WARNING. Medição com o bot Arqueiro (nível 2 e 3): dano sofrido 19 a 56 de 120 a 130 de vida, investidas 2 e 1, chefe derrotado sem mortes. Antes: 0 de dano. Os raios dos pulsos ficaram como estavam (92, 115 e 135 px). Os valores precisam de sessão real com jogadores para afinar.
- tests/test_guardiao.py (2 testes: ouro inicial compra a arma de classe mais cara; a investida age antes do alcance de 150 px do Arqueiro e depois do alcance do pulso). playtest_perfis.py mede dano e investidas no Guardião e levanta uma observação se o Arqueiro vencer sem dano.
- main.gd dividido em etapas, o código foi movido sem mudar a lógica. `_process`: `_tick_timers`, `_poll_socket` (com `_handle_server_message`, que devolve true se o quadro deve acabar), `_session_ready`, `_journal_or_trail_frame`, `_handle_panel_hotkeys`, `_handle_action_keys` (com `_dungeon_input`), `_send_movement_and_interactions`. `_input`: `_input_overlays_and_function_keys`, `_input_session_and_global_keys`, `_input_hero_picker_and_panels`, `_input_bank_and_inventory`, `_input_diary_skills_and_shop`, `_input_context_menus_and_hover` (cada uma devolve true se tratou o evento) e `_input_world_click`. `_draw`: `_draw_world_terrain`, `_draw_world_actors`, `_draw_world_overlays`, `_draw_hud_layers`, `_draw_shop_panel`, `_draw_inventory_panel`, `_draw_tooltip_and_bank_panel`, `_draw_quests_dialog_and_confirm`. Verificação: mesma captura do mundo, antes e depois, é idêntica em píxeis fora de uma zona que também varia entre duas execuções do código antigo (animação); cenários Godot sem erro. Continua por dividir o próprio ficheiro em vários scripts (muitas variáveis partilhadas) e `_handle_server_message` (um `match` de cerca de 300 linhas).
- Testes em 20/12/2026: 80 testes Python (78 mais test_guardiao); só test_health (precisa de servidor na porta 8000) e test_websocket_auth (precisa de httpx, Python global) falham no venv, e ambos passam com o servidor ligado e o Python global. Cenários Godot: padrão masculino e feminino, praça, Vale, navegação e mapas, saída 0. Três contas de teste (feminino): sem tracebacks, sonda de login travada à sétima tentativa.
- Sequência seguinte (ver análise): rever em jogo com janela e duas contas reais; conteúdo para o Arqueiro e o Mago; TLS (fica para depois, por decisão do usuário); dividir o main.gd em scripts.

## Lote de melhorias da análise · 20/12/2026 (local, não publicado, aguarda autorização)

Pedido do usuário: executar as melhorias da análise anterior, testar com as três contas de teste, dar feedback e criar uma página HTML com capturas e GIFs para comparar; só depois aguardar autorização para publicar. Última publicação: commit 68df045.
Feito:
1. Testes novos: tests/test_heroina.py (7 testes: cada armadura do servidor tem traje feminino, grelha 768×448 dos PNG, encaixes, limite de login). tests/playtest_perfis.py: sonda de login ao fim (sete senhas erradas têm de ser travadas) e sonda de velocidade mais robusta (mede na praça e em várias direções; antes dava falso alarme quando um monstro bloqueava o bot).
2. Segurança, server/main.py: limite de tentativas de login, 6 falhas em 300 s por nome de conta (sem distinguir maiúsculas) e por endereço; sucesso só perdoa a conta. Resposta "Demasiadas tentativas. Espera N s." (código encontrado antes: sem limite). server/serve_local.py: ws_max_size=65536. TLS não foi implementado (precisa de proxy ou certificado; ver pendentes). O limite por endereço afeta todos os jogadores atrás do mesmo endereço (NAT).
3. Limpeza: removidos o parâmetro female e female_scale de WornOutfits.build; 71 README/CHANGELOG/LEIA_MVP/NOTAS/CORRECAO/DIRECAO antigos movidos da raiz para docs/historico/ (a raiz tem 32 itens); docs/HISTORICO.md atualizado.
4. Divisão do main.gd, só o primeiro passo: client/scripts/night_light.gd (ciclo dia/noite, brilho das lâmpadas, luz do herói; TRONO_FORCE_NIGHT=1 noite, =0 dia). `_process`, `_input` e `_draw` continuam no main.gd: dividi-los sem cobertura de testes de interface é arriscado e deve ter plano próprio.
5. Ferramentas de conferência: tests/gif_frames.gd (quadros de marcha e golpe, masculino contra feminino, com o Sino Partido), tests/creation_capture.gd (género e classe), world_capture.gd com HERO e HERO_LOOK (herói no mundo), tools/evidencias/montar_gifs.py (GIFs e página). Página: docs/conferir_mudancas.html (9,5 MB, tudo embutido, funciona offline; aberta e conferida num navegador por servidor local).
Não feito, por decisão a tomar: equilíbrio (Arqueiro que foge em círculo vence o Guardião da Ruína; ouro inicial 100 contra armas de 180; recompensas e habilidades por medir), que mexeria em testes que fixam 100 de ouro e em valores que o usuário nunca aprovou mudar; conteúdo novo do Arqueiro e do Mago (exige itens, ícones e design); TLS.
Achado durante os testes: a primeira versão do limite de login quebrou 87 testes porque o cliente falso dos testes não tem `ws.client`; corrigido com getattr em duas camadas.
Testes em 20/12/2026 (Windows, dados e servidores descartáveis): 78 testes Python da raiz passam (test_health com servidor local na porta 8000; test_websocket_auth com o Python global, que tem httpx). Godot 4.7.2: cenário padrão masculino e feminino, TEST_PLAZA, TEST_FIELD, TEST_FIELD_NAV e TEST_MAPS femininos saem com 0, sem erro de script; verificar_cliente 239 recursos. Três contas de teste (novato01, speedrunner, domingueira) como heroínas: sem tracebacks, iniciante e casual nível 2, pró nível 3-4, sonda de login travou à sétima tentativa, velocidade 245 contra 308 px/s. Em execuções anteriores do mesmo dia, como heróis masculinos: mesmos resultados.
Para publicar: copiar os ficheiros alterados para C:\Projects\TronoFragmentado_publicar_8_12, replicar a movida dos documentos com git mv (lista de ficheiros: padrões README_*.md, CHANGELOG_*.md, LEIA_MVP_*.txt, NOTAS_*.txt, CORRECAO_*.md, DIRECAO_ARTISTICA_*.md da raiz), não incluir docs/conferir_mudancas.html sem o usuário decidir (9,5 MB), e pedir confirmação explícita.

## Histórico 1.1.0.8.11 · Mapas de expedição

Após Q001–Q003, F4 abre o Vale das Brumas aos 10 de reputação e a Serra do Eco aos 15. Os mapas de 1800 × 1160 substituem a visualização principal em texto e preservam o percurso tático 7 × 5 e a célula salva. WASD, setas, clique, minimapa ou E para seguir. E no destino entrega o recurso, concede 5 de reputação e regressa. F4 para abandonar. Os edifícios são exteriores sem combate ou interiores. Os monstros de Valedouro não visam jogadores em expedição.

Recursos e missões de Halen e Elira continuam como na história original. Moinho, salgueiro, chalés, campanário, paisagem de neve e textos ambientais são interpretações visuais novas. As seis ilustrações novas seguem as casas pixel art de Valedouro. O index.html é um atlas offline separado com panoramas do Godot e rotas pelo grafo do servidor.

## Evidências e próximos passos

Passaram 52 testes Python da raiz e 3 do servidor. No Godot, TEST_MAPS completou ambos os caminhos com uma resina, um cristal e reputação de 15 para 25. TEST_BOARD preservou a campanha até Paladino. Corrigidos o deslocamento das sombras e a espera do teste pela confirmação do servidor. Atlas verificado no Chromium em 390 e 1280 pixels com duas rotas de 10 passos e ampliação.

Validar no Windows a retomada no meio da viagem, a primeira carga, as combinações de roupa e a presença de dois clientes simultâneos nos mapas. Moinho, campanário e ritual implementados na .12. Não alterar valores de equilíbrio sem medições reais.

## Entregas da 1.1.0.8.10

- F9 fora da Cripta abre o painel social. Contactos e bloqueios persistem por herói. Atualizar consulta a presença. O bloqueio silencia os dois sentidos nos canais Mundial, Grupo e Amigo. Cada lista admite até 50 nomes.
- F6 mantém a fundação perto de Mira. Em F9, fundadores e oficiais convidam heróis online. O convite dura dois minutos e exige que o emissor continue ligado e autorizado. Só o fundador promove e rebaixa. Membros e oficiais podem sair. Fundadores anteriores mantêm o cargo.
- As cópias recuperadas das versões antigas são origens para importação no novo iniciador. Não há fusão automática de bancos.

## Evidências e limites

Passaram 51 testes Python da raiz e 3 do servidor. Foram exercitados a expiração do token na reconexão, o login subsequente, a persistência após reabrir a cópia, a coleta concorrente única após reinicializar o banco, as permissões e o bloqueio no chat. As contas e os dados de teste eram descartáveis.

Godot 4.7.2 em Linux aprovou os cenários TEST_PLAZA, TEST_DUO e TEST_RECONNECT. F9 abriu com permissões de fundador. Dois clientes trocaram mensagens no Grupo durante a Cripta e completaram quatro salas. A queda TCP permitiu ao Guerreiro retomar na sala 2. A primeira tela virtual estava indisponível. A captura em nova tela virtual confirmou o painel em 960 × 640 com dados demonstrativos.

## Próximas prioridades

1. Confirmar no Windows que CONTINUAR mantém o novo progresso e a base anterior intacta. Verificar leitura do histórico longo, marcha, trajes mistos, chat e foco do teclado em combate.
2. Em dois PCs, validar cópias de segurança, convites, perda física de rede em dupla e reinício completo do servidor com objetos no chão. Medir partidas reais com habilidades antes de ajustar o equilíbrio.
3. Avaliar uma lista completa da guilda com membros offline, mais um capítulo por facção e grupos maiores. Antes de acesso público, revisar TLS, moderação, limites e carga.

## Entregas

- Godot 4.7.2, Python 3.12, FastAPI, WebSocket e SQLite. Cadastro pelo cliente, vários heróis por conta, seleção com Z, classes permanentes, banco, atributos, trajes, inventário, forja e talentos. ESCOLHER_GODOT.bat seleciona o executável e inicia o ensaio separado.
- Guardião do Sino Partido (guardiao_tempestade, 680 HP) concede a Marca da Tempestade. Guardião da Ruína (guardiao, 420 HP) é o alvo do Selo das Ruínas de Tessa. Preserve identificadores, atlas e itens. Velkran permanece no fim da Cripta.
- Cripta 12 × 7 com quatro salas, três fases, avisos e esquiva. F4 para duplas e K no portal. Progresso entre salas salvo numa transação para ambos. Primeira vitória por herói com 700 XP, 600 de ouro e três fragmentos. Repetições com 60 XP, 80 de ouro e proteção após oito conclusões sem equipamento.
- Campanha Q001–Q003, Tessa, Halen, Elira, duas facções, reputação, dois trilhos táticos, Alquimia, Lapidação, trocas e contratos. Especializações Paladino, Arcanista e Patrulheiro com golpe na tecla 4.

## Histórico da base 1.1.0.8.8

O usuário aprovou a 1.1.0.8.7 publicada. A 1.1.0.8.8 foi incorporada à 1.1.0.8.9. Consulte docs/MVP_1_1_0_8_8.md para instalar o pacote incremental sobre uma cópia da base. TESTAR_MVP_1_1_0_8_8.bat e ESCOLHER_GODOT.bat usam um novo diretório de ensaio. Não sincronize a branch nova antes da publicação.

F4 agora oferece Histórico de aventura por herói com tempo conectado por objetivo, poções e receitas de contratos e repetições. Com 20 de reputação, os Vigias do Sino recebem O último toque e a Liga dos Artesãos recebe A ponte de âmbar. Cada missão concede título e 10 de reputação uma vez. O cliente tenta selecionar novamente o herói após queda na sessão aberta, com combate automático desligado.

## Evidências da 1.1.0.8.8 em 13/12/2026

Passaram 39 testes Python da raiz e 3 de navegação do servidor. Cobrem as duas entregas, duplicação, tempo offline, cadastro e progressão, guardiões, backups e Cripta. Na simulação desde o cadastro, as três classes entraram na Cripta no nível 6 com 1.552 de ouro e terminaram a repetição após a especialização com 3.596. O Mago usou três poções na primeira Cripta e as outras classes duas. Relógio virtual, deslocamentos controlados e ataques básicos limitam a comparação. Mantivemos o balanceamento.

Passaram quatro modos Godot 4.7.2 sem interface gráfica no Linux com personagens preparados. F4 chegou a Paladino e abriu o histórico. As três classes venceram individualmente e Guerreiro e Mago venceram em dupla. Após interrupção TCP entre a gravação da sala 1 e a resposta, o Guerreiro retomou a sala 2 em nova conexão.

## Histórico da versão publicada 1.1.0.8.9 · 13/12/2026

O usuário confirmou os testes e autorizou publicar a 1.1.0.8.9 com a correção de login a8d46a4 em branch própria. Preservar main e versões anteriores. Use um clone novo da branch ou extraia o ZIP completo em uma pasta nova e execute TESTAR_MVP_1_1_0_8_9.bat ou ESCOLHER_GODOT.bat. O ensaio tem pasta própria. Veja docs/MVP_1_1_0_8_9.md.

- O mantém os botões manuais e distribui pontos livres por confirmação. Cada cinco pontos dão três ao atributo da classe, um à vitalidade e um à agilidade.
- F4 → Histórico de aventura mostra as missões concluídas com base nos estados salvos. As contagens de expedições e contratos por tipo começam nesta revisão. A forja usa ícones nas 30 receitas.
- I → Shift + clique esquerdo solta uma unidade após confirmação. Y recolhe a mais próxima. O chão é público, persistente e tem limite de 250 itens. A transação SQLite preserva ID, nível e encantamento. Remover primeiro o equipamento em uso.
- F5 abre Mundial, NPC, Grupo e Amigo. Grupo corresponde à dupla. Amigo é mensagem privada pelo nome do herói online. NPC reúne orientações locais e diálogos. F6 junto de Mira (780, 290) cria uma guilda persistente com nome único e fundador.
- Tessa, Ferreiro, Bento, Mira, Halen e Elira têm tiras de animação individuais em repouso a partir de uma folha comum. Revistos trajes, empunhaduras e aljava. O conjunto completo do Arqueiro usa o atlas integrado. As duas imagens de baú ocupam 52 × 39. O index.html entregue separadamente contém 11 comparações com 22 capturas preparadas no Godot. O chat da galeria é ilustrativo.

## Testes e diagnóstico

A base passou em 42 testes. Antes de implementar, os três casos novos detectaram as funções ausentes. A inferência de tipo da armadura falhou no primeiro import, corrigida com bool explícito. As capturas revelaram margens do baú e o cajado sobre o rosto, ambos corrigidos. O exemplo de histórico foi regenerado com o campo de durações.

Passaram 42 testes Python da raiz e 3 de navegação do servidor com dados descartáveis. Incluem privacidade dos canais em três conexões, nome de guilda duplicado, distância de coleta, preservação do equipamento e progressão nas três classes. Passaram cinco cenários Godot 4.7.2 Linux, praça, campanha, reconexão, Cripta solo e dupla. Praça e campanha repetidas após os últimos ajustes visuais. O Chromium bloqueou a navegação file local no ambiente. O HTML carregado diretamente em memória passou em 390 e 1366 pixels, navegação, zoom e carregamento das 22 imagens.


## Recuperação de contas da 1.1.0.8.9

A correção a8d46a4, incluída em 7fb9111, passou em 49 testes. O localizador procura o utilizador em bases e backups locais em modo de leitura. O Godot separa sessões por pasta e mostra os personagens após login. A senha é digitada apenas no cliente. Nunca solicite bancos ou credenciais para diagnóstico. Não associe automaticamente personagens sem vínculo.

## Verificação do pacote em 14/12/2026

Revisão de código 70820d0. O ZIP de 20 arquivos aplicado em 7fb9111 reproduziu todos os arquivos rastreados byte a byte. Dois clones locais avançaram com bancos sintéticos e backups distintos íntegros. A validação em PCs físicos permanece pendente.

## Verificação do pacote 1.1.0.8.11

Revisão de código cafd270. Os 30 arquivos do ZIP aplicados a 7fb9111 ou 865bf8f reproduziram todos os arquivos rastreados byte a byte. Dois clones locais preservaram os backups distintos. Sem publicação.

## Verificação do pacote 1.1.0.8.12

Código c98b71a. A atualização cumulativa de 41 arquivos reproduziu os arquivos rastreados sobre 7fb9111, 865bf8f e b9727da. Em cada base dois clones preservaram dados sintéticos e backups SQLite. ZIP completo íntegro. Galeria separada expedicoes/index.html com oito imagens incorporadas. O Chromium bloqueou a abertura direta file:// no ambiente de ensaio. A renderização do conteúdo HTML em 390 e 1280 pixels carregou todas as imagens sem transbordamento horizontal. Publicação pendente de autorização específica.

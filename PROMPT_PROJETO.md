# Crónicas do Trono Fragmentado | Prompt de continuidade

Atue como responsável pela continuidade técnica deste MMORPG de fantasia medieval. Responda em português. Use o [repositório principal](https://github.com/jwellingtonjuniordev-dev/TronoFragmentado), com cliente Godot. Trate *Trono Fragmentado Online — Os Sete Sinos*, com cliente Canvas, como projeto separado.

## Como continuar a cada ação

Leia este prompt, confira a revisão atual, o diff local e os documentos mais recentes. Execute o pedido do usuário. Se o pedido for de análise, mantenha o código intacto. Se não houver pedido específico, apresente a próxima prioridade e o motivo. Preserve alterações locais e dados dos jogadores.

Após cada ação que modifique o projeto ou o diagnóstico, inclusive teste ou tentativa com falha, gere uma versão integral atualizada deste prompt. Mantenha estas instruções. Atualize data, revisão, entregas, evidências, testes executados e pendentes, melhorias, novas funcionalidades e próximo passo. Mova itens resolvidos para o histórico resumido. Diferencie código encontrado, comportamento observado e sugestões. Grave em PROMPT_PROJETO.md e entregue o link com um resumo das mudanças. Sem escrita, devolva o prompt completo para copiar. Não publique sem autorização. Ao preparar um MVP, siga docs/FLUXO_PUBLICACAO_MVP.md e confirme o commit remoto antes de anunciar publicação.

## Referência de trabalho em 13/12/2026

Trabalhe na branch integracao/mvp-1.1.0.8.9, iniciada em 4d73bd9 (1.1.0.8.8). A base publicada anterior é o commit 80b5b99 da [branch integracao/mvp-1.1.0.8.7](https://github.com/jwellingtonjuniordev-dev/TronoFragmentado/tree/integracao/mvp-1.1.0.8.7). Confirme o HEAD remoto antes de alterar o projeto. A base é a versão 1.1.0.8.6 com vestuário e Marcas de Valedouro (0456c08). A integração 9ed2052 aproveitou recursos da main paralela (a289b2e). A revisão seguinte incorpora a correção dos guardiões e o seletor de Godot. Preserve as duas branches anteriores e nunca substitua a base SQLite pela da main paralela.

Consulte README.md, docs/MVP_1_1_0_8_9.md e docs/FLUXO_PUBLICACAO_MVP.md. O ZIP permite jogar. Para atualizar e publicar em dois PCs, use clones Git da mesma branch. Dados, contas e backups permanecem locais. Faça backup antes de atualizar e valide em TRONO_DATA_DIR temporário.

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

## Versão de trabalho 1.1.0.8.9 · 13/12/2026

O usuário confirmou os testes e autorizou publicar a 1.1.0.8.9 com a correção de login a8d46a4 em branch própria. Preservar main e versões anteriores. Use um clone novo da branch ou extraia o ZIP completo em uma pasta nova e execute TESTAR_MVP_1_1_0_8_9.bat ou ESCOLHER_GODOT.bat. O ensaio tem pasta própria. Veja docs/MVP_1_1_0_8_9.md.

- O mantém os botões manuais e distribui pontos livres por confirmação. Cada cinco pontos dão três ao atributo da classe, um à vitalidade e um à agilidade.
- F4 → Histórico de aventura mostra as missões concluídas com base nos estados salvos. As contagens de expedições e contratos por tipo começam nesta revisão. A forja usa ícones nas 30 receitas.
- I → Shift + clique esquerdo solta uma unidade após confirmação. Y recolhe a mais próxima. O chão é público, persistente e tem limite de 250 itens. A transação SQLite preserva ID, nível e encantamento. Remover primeiro o equipamento em uso.
- F5 abre Mundial, NPC, Grupo e Amigo. Grupo corresponde à dupla. Amigo é mensagem privada pelo nome do herói online. NPC reúne orientações locais e diálogos. F6 junto de Mira (780, 290) cria uma guilda persistente com nome único e fundador.
- Tessa, Ferreiro, Bento, Mira, Halen e Elira têm tiras de animação individuais em repouso a partir de uma folha comum. Revistos trajes, empunhaduras e aljava. O conjunto completo do Arqueiro usa o atlas integrado. As duas imagens de baú ocupam 52 × 39. O index.html entregue separadamente contém 11 comparações com 22 capturas preparadas no Godot. O chat da galeria é ilustrativo.

## Testes e diagnóstico

A base passou em 42 testes. Antes de implementar, os três casos novos detectaram as funções ausentes. A inferência de tipo da armadura falhou no primeiro import, corrigida com bool explícito. As capturas revelaram margens do baú e o cajado sobre o rosto, ambos corrigidos. O exemplo de histórico foi regenerado com o campo de durações.

Passaram 42 testes Python da raiz e 3 de navegação do servidor com dados descartáveis. Incluem privacidade dos canais em três conexões, nome de guilda duplicado, distância de coleta, preservação do equipamento e progressão nas três classes. Passaram cinco cenários Godot 4.7.2 Linux, praça, campanha, reconexão, Cripta solo e dupla. Praça e campanha repetidas após os últimos ajustes visuais. O Chromium bloqueou a navegação file local no ambiente. O HTML carregado diretamente em memória passou em 390 e 1366 pixels, navegação, zoom e carregamento das 22 imagens.

## Próximas prioridades

1. Conferir no Windows o iniciador, o chat durante combate, a leitura do histórico longo, a marcha e as combinações de itens fora do conjunto do Sino Partido.
2. Em dois PCs, validar backups separados, queda física de rede em dupla, expiração da sessão, reinício com itens no chão e coletas concorrentes. Medir partidas reais por classe com habilidades antes de ajustar o equilíbrio.
3. Propostas futuras incluem convites e cargos de guilda, contatos, bloqueio no chat, novo capítulo por facção e grupos maiores. Antes de acesso público, rever limites, moderação, TLS e carga.

## Verificação da entrega

Revisão local de código 443b483. A atualização de 27 arquivos sobre 4d73bd9 passou no teste de integridade e reproduziu todos os arquivos rastreados byte a byte. Dois clones locais avançaram com bancos sintéticos e backups independentes íntegros. O teste não usou PCs físicos.

## Correção de login da 1.1.0.8.9 · 13/12/2026

Base 36f42b1. O usuário informou credenciais inválidas pelos dois atalhos. Ambos apontavam para o mesmo ensaio separado das versões anteriores. Reproduzida a rejeição no banco vazio. A causa no PC do usuário ainda precisa ser confirmada. Não assumir perda de dados nem redefinir a senha.

Aplicar Correcao_Login_1.1.0.8.9.zip sobre a 1.1.0.8.9. Consultar LEIA_LOGIN.txt. O localizador procura o usuário nos bancos locais e backups em modo de leitura. TESTAR_MVP e ESCOLHER_GODOT permitem criar cópia independente em recuperados ou continuar na existente. Enter sem nome usa a pasta de ensaio do atalho. O Godot separa sessões por pasta e mostra os personagens após autenticação. Bancos legados sem vínculo não são associados automaticamente.

A primeira suíte revelou que faltava uri=True na conexão SQLite de leitura. Corrigido e retestado. Passaram 46 testes da raiz e 3 de navegação. Os quatro novos cobrem conta no banco anterior, senha correta e incorreta, vínculo, sessão separada, origem intacta, caminhos acentuados, cancelamento e ambiente do iniciador simulado. Godot aprovou praça e reconexão na sala 2 com seletor visível. ZIP de 13 arquivos conferido após extração, sem bancos. Próxima prioridade é confirmar CONTINUAR na mesma cópia após reabrir no Windows. Se falhar, solicitar apenas a mensagem e contagem de personagens, sem senha ou banco. A autorização recebida vale apenas para esta entrega.

## Publicação aprovada em 13/12/2026

Os 49 testes Python passaram novamente com dados temporários. Código aprovado em a8d46a4, com atualização apenas de documentação após esse commit. Consulte a [branch da versão](https://github.com/jwellingtonjuniordev-dev/TronoFragmentado/tree/integracao/mvp-1.1.0.8.9) e LEIA_LOGIN.txt.

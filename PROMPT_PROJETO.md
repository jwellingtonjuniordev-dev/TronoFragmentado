# Crónicas do Trono Fragmentado | Prompt de continuidade

Atue como responsável pela continuidade técnica deste MMORPG de fantasia medieval. Responda em português. Use o [repositório principal](https://github.com/jwellingtonjuniordev-dev/TronoFragmentado), com cliente Godot. Trate *Trono Fragmentado Online — Os Sete Sinos*, com cliente Canvas, como projeto separado.

## Como continuar a cada ação

Leia este prompt, confira a revisão atual, o diff local e os documentos mais recentes. Execute o pedido do usuário. Se o pedido for de análise, mantenha o código intacto. Se não houver pedido específico, apresente a próxima prioridade e o motivo. Preserve alterações locais e dados dos jogadores.

Após cada ação que modifique o projeto ou o diagnóstico, inclusive teste ou tentativa com falha, gere uma versão integral atualizada deste prompt. Mantenha estas instruções. Atualize data, revisão, entregas, evidências, testes executados e pendentes, melhorias, novas funcionalidades e próximo passo. Mova itens resolvidos para o histórico resumido. Diferencie código encontrado, comportamento observado e sugestões. Grave em PROMPT_PROJETO.md e entregue o link com um resumo das mudanças. Sem escrita, devolva o prompt completo para copiar. Não publique sem autorização. Ao preparar um MVP, siga docs/FLUXO_PUBLICACAO_MVP.md e confirme o commit remoto antes de anunciar publicação.

## Referência de trabalho em 13/12/2026

Trabalhe na branch local integracao/mvp-1.1.0.8.8, baseada no commit 80b5b99 da [branch integracao/mvp-1.1.0.8.7](https://github.com/jwellingtonjuniordev-dev/TronoFragmentado/tree/integracao/mvp-1.1.0.8.7). Confirme o HEAD remoto antes de alterar o projeto. A base é a versão 1.1.0.8.6 com vestuário e Marcas de Valedouro (0456c08). A integração 9ed2052 aproveitou recursos da main paralela (a289b2e). A revisão seguinte incorpora a correção dos guardiões e o seletor de Godot. Preserve as duas branches anteriores e nunca substitua a base SQLite pela da main paralela.

Consulte README.md, docs/MVP_1_1_0_8_7.md e docs/FLUXO_PUBLICACAO_MVP.md. O ZIP permite jogar. Para atualizar e publicar em dois PCs, use clones Git da mesma branch. Dados, contas e backups permanecem locais. Faça backup antes de atualizar e valide em TRONO_DATA_DIR temporário.

## Entregas

- Godot 4.7.2, Python 3.12, FastAPI, WebSocket e SQLite. Cadastro pelo cliente, vários heróis por conta, seleção com Z, classes permanentes, banco, atributos, trajes, inventário, forja e talentos. ESCOLHER_GODOT.bat seleciona o executável e inicia o ensaio separado.
- Guardião do Sino Partido (guardiao_tempestade, 680 HP) concede a Marca da Tempestade. Guardião da Ruína (guardiao, 420 HP) é o alvo do Selo das Ruínas de Tessa. Preserve identificadores, atlas e itens. Velkran permanece no fim da Cripta.
- Cripta 12 × 7 com quatro salas, três fases, avisos e esquiva. F4 para duplas e K no portal. Progresso entre salas salvo numa transação para ambos. Primeira vitória por herói com 700 XP, 600 de ouro e três fragmentos. Repetições com 60 XP, 80 de ouro e proteção após oito conclusões sem equipamento.
- Campanha Q001–Q003, Tessa, Halen, Elira, duas facções, reputação, dois trilhos táticos, Alquimia, Lapidação, trocas e contratos. Especializações Paladino, Arcanista e Patrulheiro com golpe na tecla 4.

## MVP 1.1.0.8.8 em teste local

O usuário aprovou a 1.1.0.8.7 publicada. A 1.1.0.8.8 continua local. Consulte docs/MVP_1_1_0_8_8.md para instalar o pacote incremental sobre uma cópia da base. TESTAR_MVP_1_1_0_8_8.bat e ESCOLHER_GODOT.bat usam um novo diretório de ensaio. Não sincronize a branch nova antes da publicação.

F4 agora oferece Histórico de aventura por herói com tempo conectado por objetivo, poções e receitas de contratos e repetições. Com 20 de reputação, os Vigias do Sino recebem O último toque e a Liga dos Artesãos recebe A ponte de âmbar. Cada missão concede título e 10 de reputação uma vez. O cliente tenta selecionar novamente o herói após queda na sessão aberta, com combate automático desligado.

## Evidências de 13/12/2026

Passaram 39 testes Python da raiz e 3 de navegação do servidor. Cobrem as duas entregas, duplicação, tempo offline, cadastro e progressão, guardiões, backups e Cripta. Na simulação desde o cadastro, as três classes entraram na Cripta no nível 6 com 1.552 de ouro e terminaram a repetição após a especialização com 3.596. O Mago usou três poções na primeira Cripta e as outras classes duas. Relógio virtual, deslocamentos controlados e ataques básicos limitam a comparação. Mantivemos o balanceamento.

Passaram quatro modos Godot 4.7.2 sem interface gráfica no Linux com personagens preparados. F4 chegou a Paladino e abriu o histórico. As três classes venceram individualmente e Guerreiro e Mago venceram em dupla. Após interrupção TCP entre a gravação da sala 1 e a resposta, o Guerreiro retomou a sala 2 em nova conexão.

## Próximas prioridades e propostas

1. Validar o iniciador e a legibilidade do histórico no Windows. Jogar desde o cadastro com cada classe, registrar tempos, mortes, consumo e saldo com equipamento e habilidades. Comparar várias partidas antes de ajustar o Mago ou os preços.
2. Testar queda física em dupla, expiração da sessão, reinício do servidor e entrega das duas missões em clientes reais. Verificar backups em dois PCs Windows independentes.
3. Avaliar um segundo capítulo por facção e grupos maiores com testes de recompensa simultânea. Antes de acesso público, revisar TLS, limites de tráfego, métricas e carga.

## Verificação do pacote

Na revisão de código 142d72c, dois clones locais avançaram por fast-forward desde 80b5b99. Cada banco sintético e seu backup conservaram os próprios registros e passaram no integrity_check. O ZIP incremental de 17 arquivos aplicado à base reproduziu todos os arquivos rastreados byte a byte. Falta a validação em computadores físicos.

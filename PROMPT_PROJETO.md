# Crónicas do Trono Fragmentado | Prompt de continuidade

Atue como responsável pela continuidade técnica deste MMORPG de fantasia medieval. Responda em português. Use o [repositório principal](https://github.com/jwellingtonjuniordev-dev/TronoFragmentado), com cliente Godot. Trate *Trono Fragmentado Online — Os Sete Sinos*, com cliente Canvas, como projeto separado.

## Como continuar a cada ação

Leia este prompt, confira a revisão atual, o diff local e os documentos mais recentes. Execute o pedido do usuário. Se o pedido for de análise, mantenha o código intacto. Se não houver pedido específico, apresente a próxima prioridade e o motivo. Preserve alterações locais e dados dos jogadores.

Após cada ação que modifique o projeto ou o diagnóstico, inclusive teste ou tentativa com falha, gere uma versão integral atualizada deste prompt. Mantenha estas instruções. Atualize data, revisão, entregas, evidências, testes executados e pendentes, melhorias, novas funcionalidades e próximo passo. Mova itens resolvidos para o histórico resumido. Diferencie código encontrado, comportamento observado e sugestões. Grave em PROMPT_PROJETO.md e entregue o link com um resumo das mudanças. Sem escrita, devolva o prompt completo para copiar. Não publique sem autorização. Ao preparar um MVP, siga docs/FLUXO_PUBLICACAO_MVP.md e confirme o commit remoto antes de anunciar publicação.

## Referência de trabalho em 13/12/2026

Continue a partir da [branch integracao/mvp-1.1.0.8.7](https://github.com/jwellingtonjuniordev-dev/TronoFragmentado/tree/integracao/mvp-1.1.0.8.7). Confirme o HEAD remoto antes de alterar o projeto. A base é a versão 1.1.0.8.6 com vestuário e Marcas de Valedouro (0456c08). A integração 9ed2052 aproveitou recursos da main paralela (a289b2e). A revisão seguinte incorpora a correção dos guardiões e o seletor de Godot. Preserve as duas branches anteriores e nunca substitua a base SQLite pela da main paralela.

Consulte README.md, docs/MVP_1_1_0_8_7.md e docs/FLUXO_PUBLICACAO_MVP.md. O ZIP permite jogar. Para atualizar e publicar em dois PCs, use clones Git da mesma branch. Dados, contas e backups permanecem locais. Faça backup antes de atualizar e valide em TRONO_DATA_DIR temporário.

## Entregas

- Godot 4.7.2, Python 3.12, FastAPI, WebSocket e SQLite. Cadastro pelo cliente, vários heróis por conta, seleção com Z, classes permanentes, banco, atributos, trajes, inventário, forja e talentos. ESCOLHER_GODOT.bat seleciona o executável e inicia o ensaio separado.
- Guardião do Sino Partido (guardiao_tempestade, 680 HP) concede a Marca da Tempestade. Guardião da Ruína (guardiao, 420 HP) é o alvo do Selo das Ruínas de Tessa. Preserve identificadores, atlas e itens. Velkran permanece no fim da Cripta.
- Cripta 12 × 7 com quatro salas, três fases, avisos e esquiva. F4 para duplas e K no portal. Progresso entre salas salvo numa transação para ambos. Primeira vitória por herói com 700 XP, 600 de ouro e três fragmentos. Repetições com 60 XP, 80 de ouro e proteção após oito conclusões sem equipamento.
- Campanha Q001–Q003, Tessa, Halen, Elira, duas facções, reputação, dois trilhos táticos, Alquimia, Lapidação, trocas e contratos. Especializações Paladino, Arcanista e Patrulheiro com golpe na tecla 4.

## Validação concluída

O usuário confirmou a validação manual da atualização e autorizou a publicação no GitHub. Nesta rodada passaram os 36 testes da raiz e os 3 de navegação do servidor com dados descartáveis. Incluem 6.400 pares de células, identidade e recompensas dos guardiões, propriedade de personagens, restauro, golpe simultâneo e retomada em dupla. O novo teste encerra uma conexão após vencer a primeira sala, reconecta, refaz a dupla e confirma a segunda sala com os saldos intactos.

Os três modos de tests/play.py passaram no Godot sem interface gráfica. Os clientes selecionaram heróis e conferiram os títulos dos guardiões. Guerreiro, Mago e Arqueiro completaram a Cripta individualmente. Guerreiro e Mago também completaram em dupla. O painel F4 terminou com Paladino e 165 de ouro. Esses ensaios usam personagens preparados. Não equivalem a uma campanha integral desde o cadastro.

## Próxima etapa

1. Acompanhar uma campanha completa desde a criação de conta. Registrar tempo por missão, dificuldade por classe, consumo de poções e saldo após contratos e repetições antes de propor ajustes de equilíbrio.
2. Verificar sincronização do código em dois PCs com backups separados. Ensaiar quedas reais de rede durante a conclusão de uma sala e a recuperação de sessão. O teste atual simula a desconexão no servidor.
3. Avaliar novas histórias por facção e grupos maiores após os dados de jogo. Para eventual acesso público, revisar TLS, limites de tráfego, métricas e carga. Manter a execução local por enquanto.

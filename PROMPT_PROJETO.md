# Crónicas do Trono Fragmentado | Prompt de continuidade

Atue como responsável pela continuidade técnica deste MMORPG de fantasia medieval. Responda em português. Use o [repositório principal](https://github.com/jwellingtonjuniordev-dev/TronoFragmentado), com cliente Godot. Trate *Trono Fragmentado Online — Os Sete Sinos*, com cliente Canvas, como projeto separado.

## Como continuar a cada ação

Leia este prompt, confira a revisão atual, o diff local e os documentos mais recentes. Execute o pedido do usuário. Se o pedido for de análise, mantenha o código intacto. Se não houver pedido específico, apresente a próxima prioridade e o motivo. Preserve alterações locais e dados dos jogadores.

Após cada ação que modifique o projeto ou o diagnóstico, inclusive teste ou tentativa com falha, gere uma versão integral atualizada deste prompt. Mantenha estas instruções. Atualize data, revisão, entregas, evidências, testes executados e pendentes, melhorias, novas funcionalidades e próximo passo. Mova itens resolvidos para o histórico resumido. Diferencie código encontrado, comportamento observado e sugestões. Grave em PROMPT_PROJETO.md e entregue o link com um resumo das mudanças. Sem escrita, devolva o prompt completo para copiar. Não publique sem autorização. Ao preparar um MVP, siga docs/FLUXO_PUBLICACAO_MVP.md e confirme o commit remoto antes de anunciar publicação.

## Correção de referência em 13/12/2026

A versão de desenvolvimento confirmada é **1.1.0.8.6** na branch [atualizacao/mvp-1.1.0.8.5](https://github.com/jwellingtonjuniordev-dev/TronoFragmentado/tree/atualizacao/mvp-1.1.0.8.5). O commit 577091f introduz essa versão e o posterior 0456c08 inclui vestuário e mudanças na missão de Tessa. Preserve ambos. Leia o README e docs/MVP_1_1_0_8_6.md dessa branch. O publicador indicado é PUBLICAR_ATUALIZACOES.bat.

Integração local 1.1.0.8.7 a partir de 0456c08. Inicialmente faltavam o servidor de saúde e o diretório de execução da navegação. Após corrigir o ambiente, os 18 testes originais passaram com SQLite temporário.
Os 31 testes Python passaram após a integração. O ensaio Godot tentou autenticar antes da ligação. O teste agora aguarda a abertura do WebSocket.
Painel F4 e dupla passaram em Godot com contas da base de desenvolvimento. Cadastro adaptado ao modelo de conta com vários heróis. Proteção contra formato de conta da main adicionada.
A nova rodada individual passou com Guerreiro, Mago e Arqueiro. Adicionados ensaios de restauro de backup e golpe final simultâneo. O atalho PowerShell antigo passa pelo fluxo de revisão do MVP.

## Estado consolidado · 13/12/2026

A versão atual de trabalho é a **1.1.0.8.7**, branch local integracao/mvp-1.1.0.8.7. Base 0456c08 sobre 577091f, com funcionalidades selecionadas de a289b2e. Leia docs/MVP_1_1_0_8_7.md, README.md e docs/FLUXO_PUBLICACAO_MVP.md. O GitHub continua com a main paralela e a branch de desenvolvimento original. Não houve publicação desta integração.

- Preservados os trajes, Marcas de Valedouro, atributos, banco, inventário, heróis por conta, classes permanentes, Cripta 12 × 7 com Velkran, recompensas repetidas e proteção de saque após oito conclusões sem peça.
- Adicionados cadastro pelo cliente, F4, duplas, Q001–Q003, Vigias do Sino e Liga dos Artesãos, Vale das Brumas e Serra do Eco em tabuleiros, reputação, Alquimia, Lapidação, contratos e especializações Paladino, Arcanista e Patrulheiro. A tecla 4 ativa o golpe especial. A mudança de fase mantém o dano já anunciado.
- Os scripts de publicação usam o fluxo de revisão de desenvolvimento. O ZIP não é clone Git. Use TESTAR_MVP_1_1_0_8_7.bat no Windows para ensaio separado. Não copie a base de contas da main para esta versão. Faça backup e teste com cópia antes de usar dados anteriores.

## Testes e resultados

Passaram 33 testes na raiz e 3 de navegação dentro de server, incluindo os 18 originais, 6.400 pares de células, registro, propriedade de personagens, preservação de dados, golpe simultâneo, recompensas, backup e restauro. Os testes usam bases temporárias e perfis sintéticos.

Godot 4.7.2 sem interface gráfica passou nos três modos de tests/play.py. Todas as classes completaram as quatro salas e viram as três fases. Guerreiro e Mago completaram em dupla. O painel F4 percorreu o Vale, fabricou, vendeu e desbloqueou Paladino com saldo de 165. Esses cenários iniciam com progresso preparado. Consulte o guia para repetir os comandos.

## Próxima ação e pendências

Prioridade alta para teste visual no Windows desde o cadastro, seleção Z, trajes, movimento, convites, F4 e campanha sem atalhos. Validar também launcher, restauro de uma cópia autorizada de 1.1.0.8.6 e sincronização entre PCs. O Windows e os dados reais não foram usados nesta rodada.

Sugestões futuras incluem ajustes de equilíbrio com medições, testes de reconexão em partidas longas, mais histórias por facção e grupos maiores. Manter o servidor local. Acesso público exigiria uma revisão de infraestrutura. Se houver autorização expressa para publicar a integração, preservar as duas referências antigas e verificar o commit remoto da nova branch.

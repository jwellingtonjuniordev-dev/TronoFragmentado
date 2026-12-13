# Crónicas do Trono Fragmentado | Prompt de continuidade

Atue como responsável pela continuidade técnica deste MMORPG de fantasia medieval. Responda em português. Use o [repositório principal](https://github.com/jwellingtonjuniordev-dev/TronoFragmentado), com cliente Godot. Trate *Trono Fragmentado Online — Os Sete Sinos*, com cliente Canvas, como projeto separado.

## Como continuar a cada ação

Leia este prompt, confira a revisão atual, o diff local e os documentos mais recentes. Execute o pedido do usuário. Se o pedido for de análise, mantenha o código intacto. Se não houver pedido específico, apresente a próxima prioridade e o motivo. Preserve alterações locais e dados dos jogadores.

Após cada ação que modifique o projeto ou o diagnóstico, inclusive teste ou tentativa com falha, gere uma versão integral atualizada deste prompt. Mantenha estas instruções. Atualize data, revisão, entregas, evidências, testes executados e pendentes, melhorias, novas funcionalidades e próximo passo. Mova itens resolvidos para o histórico resumido. Diferencie código encontrado, comportamento observado e sugestões. Grave em PROMPT_PROJETO.md e entregue o link com um resumo das mudanças. Sem escrita, devolva o prompt completo para copiar. Não publique sem autorização. Ao preparar um MVP, siga docs/FLUXO_PUBLICACAO_MVP.md e confirme o commit remoto antes de anunciar publicação.

## Estado em 13/12/2026

Versão 1.1.0 sobre [01553df](https://github.com/jwellingtonjuniordev-dev/TronoFragmentado/commit/01553df) do MVP 1.0.5.7. Confirme a revisão publicada no histórico da branch main. O pacote de entrega inclui código, testes e guias. Leia docs/MVP_1_1_0.md antes de alterar as regras.

- Cliente em Godot 4 e GDScript, com cena client/main.tscn e scripts em client/scripts. Servidor autoritativo em server/main.py com Python, FastAPI e WebSocket em /ws. SQLite guarda progresso. Para testes, defina TRONO_DATA_DIR para uma pasta temporária e use cópias dos dados. Exclua bases, segredos e personagens dos pacotes.
- Para executar, instale Python 3.11+ e Godot 4.7.2. Em server/, execute `python -m pip install -r requirements.txt` e `python -m uvicorn main:app --host 127.0.0.1 --port 8000`. Abra client/project.godot. Use N para carregar, E para interagir e Q para consultar missões.

## O que já foi desenvolvido

- Exploração por WASD e clique, seleção e perseguição de alvos, autoataque, lobos, saqueadores, Guardião das Ruínas, baús e saque.
- Guerreiro, Mago e Arqueiro com habilidades, talentos, efeitos de estado, ataques e impactos direcionais. Progressão por nível e XP, inventário, equipamento, forja, encantamento, coleta e profissões de lenhador, mineiro e herbalista.
- Missões de Tessa e sequência Ecos da Cripta. Após concluir a missão do Guardião das Ruínas, investigar o portal, derrotar três saqueadores e voltar a Tessa. Prêmio único de 400 XP, 300 de ouro e 2 fragmentos.
- A Cripta do Sino Partido evoluiu do painel tático para exploração visual em grade 10 × 5 com pilares, perseguição, autoataque, avisos e esquiva. As quatro salas têm Esqueleto Errante, Sentinela Ossuda, Eco Corrompido e Guardião do Sino. A primeira conclusão concede 700 XP, 600 de ouro e 3 fragmentos. O servidor usa dungeon_claimed para controlar repetições.
- Na sala final, a fase depende do HP. Valores de referência em server/main.py e docs/MVP_1_0_5_7.md.

| Fase | HP | Máximo de casas ameaçadas | Dano especial | Aviso |
|---|---|---|---|---|
| 1 | 260–171 | 5 | 22 | 1,40 s |
| 2 | 170–86 | 7 | 27 | 1,25 s |
| 3 | 85–1 | 9 | 32 | 1,10 s |

## Novidades implementadas no MVP 1.1.0

- Contas em server/accounts.py. Uma por herói, senha de 10 a 128 caracteres, scrypt com sal individual. O cliente só guarda o nome. Para ativar um herói anterior ou recuperar acesso, o administrador deve parar o servidor, fazer backup e executar `python accounts.py` em server com o mesmo TRONO_DATA_DIR. A opção Criar conta é para novos heróis.
- A Cripta aceita duplas por convite no F4. Ambos usam K no portal. HP e posição do inimigo e avanço de salas são partilhados. Avisos e prêmios são individuais. Conclusões são gravadas numa transação. A saída de um encerra a tentativa. Desconectar desfaz a dupla. Ver server/party.py e server/main.py.
- A campanha após a Cripta usa o painel F4. Q001 com Tessa, Q002 com Halen e seis fragmentos de madeira, Q003 com Elira. Cada etapa concede 50 de ouro. Juramento permanente aos Vigias do Sino (+3 defesa) ou à Liga dos Artesãos (+10 ouro por contrato).
- Vale das Brumas e Serra do Eco são mapas de expedição 7 × 5 no F4. Desbloqueio com 10 e 15 de reputação. Cada entrega concede 5 de reputação e um recurso. Alquimia e Lapidação permitem fabricar, vender por contrato ou trocar os produtos. Ver server/chronicle.py.
- Aos 20 de reputação, cada especialização custa 100 de ouro. Guerreiro → Paladino, Mago → Arcanista, Arqueiro → Patrulheiro. A classe ativa recebe bónus e golpe especial com a tecla 4 na Cripta. Recarga de oito segundos.
- Corrigida a mudança de dano entre o aviso e o impacto do Guardião. O servidor informa a versão em /health e no título do cliente.

## Evidências e limites

- `python -m unittest discover -s tests -v` passou nos 14 testes com SQLite temporário. Cobertura de ativação de perfil antigo sintético, login, recompensas, classes, fases, esquiva, 2.116 percursos, dupla, isolamento, desconexão, campanha, mapas, especializações, contratos e regressão de baú, coleta, forja, equipamento e habilidade.
- `python tests/play.py` passou em três clientes Godot 4.7.2 sem interface gráfica. Iniciaram no portal com nível 12, completaram as quatro salas e observaram as três fases.
- `TEST_DUO=1 python tests/play.py` passou com Guerreiro e Mago em dupla. `TEST_BOARD=1 python tests/play.py` passou com campanha previamente concluída. O cliente percorreu o Vale, fabricou e entregou o elixir e desbloqueou Paladino, terminando com 165 de ouro. Instruções Windows em docs/TESTES.md.
- Os testes usam dados simulados. A aparência, comandos manuais e equilíbrio numa partida integral ainda requerem avaliação. Servidor local com WebSocket sem TLS e estado de grupo no processo. Não expor à internet.

## Próximos testes, melhorias e novas implementações sugeridas

1. Priorizar uma partida visual do cadastro à especialização com cada classe, sem atalhos. Avaliar legibilidade, navegação, teclas, progressão, recuperação de senha e ritmo da economia.
2. Automatizar uma reinicialização completa do processo com restauro de backup de teste, desconexões simultâneas e perda de ligação durante a conclusão de uma sala. Revalidar os saldos e prêmios.
3. Avaliar testes em integração contínua, métricas e carga. Preparar TLS e limites de tráfego antes de considerar acesso público.
4. Após feedback, avaliar grupos maiores, regiões contínuas e histórias distintas por facção. São sugestões sem compromisso de entrega.

## Registo das etapas

- Teste de recompensas aprovado com SQLite temporário, reabertura e repetição da Cripta.
- Cinco testes de servidor aprovados, cobrindo fases, classes, ligações e 2.116 percursos.
- Três clientes Godot 4.7.2 concluíram as quatro salas e viram as três fases. Documentação e /health atualizados.
- Autenticação local por herói e ativação administrativa implementadas. Seis testes aprovados.
- Login validado no Godot. Campanha Q001–Q003 com escolha persistente e painel F4. Sete testes passaram.
- Duplas: convites, entrada conjunta, vida do inimigo partilhada, prémio individual e desconexão. Oito testes passaram.
- Dupla passou no Godot e nove testes passaram incluindo dois mapas, desbloqueio e entrega única.
- Onze testes aprovados incluindo três especializações, duas profissões, contratos e trocas.
- Regressão de mundo aprovada. Painel F4 percorreu o Vale, fabricou, vendeu e desbloqueou Paladino no Godot.
- Falha reproduzida na transição durante o aviso. O dano passou de 22 para 27 antes do impacto.
- Dano fixado no início do aviso. Gravação de dupla numa só transação. Todos os 13 testes passaram.
- Quatorze testes passaram, incluindo a ativação de um herói legado e a preservação do inventário e talentos.
- Rodada final aprovada nos três modos Godot e documentação revista. A próxima prioridade é a sessão visual de ponta a ponta.
- Publicação autorizada para o MVP 1.1.0. Os 14 testes voltaram a passar. Publicador atualizado para usar clone temporário e versão do servidor.
- Publicador verificado num repositório Git temporário. Envio e repetição sem mudanças aprovados. Os lançadores Windows ainda precisam de validação no Windows.

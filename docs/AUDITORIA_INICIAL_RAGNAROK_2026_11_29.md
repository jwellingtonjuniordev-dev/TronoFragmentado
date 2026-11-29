# Auditoria inicial — evolução visual e funcional estilo Ragnarok

Data: 2026-11-29
Base: `atualizacao/mvp-1.1.0.8.5` (commit `d8ee01a`).
Estado: **auditoria documental preliminar — não é inventário completo nem validação visual em execução**.

## Fontes efetivamente consultadas
- `README.md`, `PLANO_DE_DESENVOLVIMENTO.md`
- `docs/ARQUITETURA.md`, `docs/ROADMAP.md`, `docs/INSTALACAO.md`, `docs/TESTES.md`, `docs/AUDITORIA_MVP_1_1_0_8_5.md`
- `client/project.godot`, `server/requirements.txt`
- Especificação fornecida pelo autor: *Prompt de modificação do jogo MMORPG estilo Ragnarok*, 6 páginas.

## Inventário documental confirmado
| Área | Encontrado na documentação | Ainda por verificar |
| --- | --- | --- |
| Stack | Godot 4.7/GDScript, FastAPI/WebSocket, SQLite | Dependências e execução em todas as plataformas |
| Classes | Guerreiro, Mago, Arqueiro | Variantes de sprites e equipamento por classe |
| Mundo | Valedouro, ruínas, Cripta do Sino Partido | Quantidade e escala efetivas de mapas, interiores, spawns e portais |
| NPCs | Tessa; documentação menciona Halen e Elira | Lista real, diálogos, nomes de bosses em quests |
| Inimigos | Lobos, saqueadores, Guardiões da Tempestade e do Sino Partido, Velkran | Stats, sprites, bosses e spots existentes |
| Sistemas | Inventário, equipamento, forja, banco, crafting, profissões, quests | Catálogo real de itens, IDs e nomes exibidos |
| Configuração gráfica | Viewport base 960×640; `default_texture_filter=0` | Qualidade visual, escalas, pivôs, transparência e y-sort |
| Testes | Utilizador reportou 15/15 testes pytest aprovados após rebase | Godot em execução, multiplayer com dois clientes e várias resoluções |

## Riscos e inconsistências documentais
1. `README.md` ainda refere testes de regressão pendentes, embora tenham sido executados 15 testes pelo utilizador.
2. `docs/ARQUITETURA.md` descreve autenticação como ausente/insuficiente; requer revisão à luz dos commits de autenticação recentes, sem presumir segurança de produção.
3. `docs/ROADMAP.md` descreve a cripta como ainda não instanciada; confirmar o estado real antes de alterar escala.
4. `docs/TESTES.md` descreve fluxo antigo de seleção de heróis com N; o README descreve Z para selecionar e N para criar.
5. A auditoria anterior alertou sobre autorização de propriedade de personagens. Verificar testes negativos de autorização antes de exposição pública.
6. Os assets e o lore integral ainda não foram inventariados; não criar cidades, diálogos ou arte assumindo lacunas.

## Ordem de execução (especificação aprovada)
1. **Auditoria completa**: ler dados do cliente/servidor, listar assets, dimensões RGBA, atlas, animações, NPCs, quests, bosses, itens, mapas, colisões e dependências; matriz de evidências e lacunas.
2. **Inicialização de testes**: `iniciar_servidor.bat`, `parar_servidor.bat`, `iniciar_servidor.sh`; confirmar pasta de trabalho, porta 8000, logs, dependências, parada segura e cliente Godot (não browser).
3. **Correções técnicas**: nomes de bosses, escala da cripta, pivôs/y-sort/flutuação, movimentação, animações direcionais, nomes `???`, renderização.
4. **Equipamento em camadas**: inventário e visual sincronizados em todas as direções e estados.
5. **Arte original e cenário**: propor 2–3 conceitos para aprovação; registar escolhas em `ART_SPEC.md` antes de gerar assets.
6. **UI 2.5D**: inventário, equipamentos, HUD, menus, tooltips e minimapa.
7. **Interiores e dungeons**: portas, transições, NPCs e sincronização multiplayer.
8. **Expansão**: apresentar temas narrativos de seis cidades antes da implementação; desenvolver cidade a cidade, com monstros, quests e itens.

## Critérios por tarefa
- Branch própria, commits pequenos, PR para `atualizacao/mvp-1.1.0.8.5`.
- Não modificar saves SQLite sem backup e migração.
- Testes automatizados + validação Godot em execução, em várias resoluções.
- Relatório de ficheiros, decisões, falhas e evidências antes/depois.
- Aprovação visual obrigatória antes de produzir novos sprites, ícones, tiles ou efeitos.
- Não usar assets protegidos de Ragnarok; criar identidade original.

## Próxima ação
Inspecionar o código e os recursos reais para concluir a auditoria. Este relatório não afirma que bugs visuais foram reproduzidos nem que a contagem de assets foi determinada.

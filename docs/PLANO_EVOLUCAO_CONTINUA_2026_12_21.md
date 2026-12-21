# Plano de evolução contínua — 2026-12-21

## Governança
- Orquestração: ordenar prioridades, dependências, critérios de aceitação e riscos.
- Engenharia sénior: revisão de arquitetura Godot 4.x / FastAPI / SQLite e compatibilidade.
- Implementação: alterações pequenas, reversíveis e isoladas por branch/PR.
- QA: testes automatizados, execução local no Windows e capturas comparativas.
- Direção artística: aprovar artes antes de substituir spritesheets existentes.

Os nomes de modelos sugeridos pelo utilizador são **papéis pretendidos**, não uma garantia de execução por modelos distintos. A revisão humana e o teste real continuam obrigatórios.

## Estado confirmado
- Inicializador Windows e abertura do Godot testados pelo utilizador no PR #2.
- Cripta 12x7 e navegação: 3 testes de regressão passaram no computador do utilizador.
- Quatro salas: capturas verificadas.
- Alinhamento dos personagens em Valedouro: melhoria aprovada.
- Equipamentos: discrepância visual entre ícones de inventário e camadas do herói; pendente validação.

## Backlog por prioridade
| Ordem | Tema | Aceitação | Risco |
| --- | --- | --- | --- |
| P0 | Equipamento visível | Arma apenas na mão correta, escudo sem sobreposição, armadura compatível com slot, 4 direções | Médio |
| P0 | Regressão da cripta | 3 testes + entrada/saída + 4 salas e boss | Baixo |
| P1 | Pipeline spritesheets | Alinhamento por pivôs, 160x160, 8x4, transparência RGBA e ações | Médio |
| P1 | Testes de UI | Inventário, loja, crafting, HUD e resoluções | Médio |
| P1 | Persistência | Login/logout, seleção de herói, troca de sala, save e restore | Alto |
| P2 | Interiores e mapas | Colisões, portais, NPCs, narrativa aprovada | Alto |
| P2 | Cidades temáticas | Entregas incrementais com quests e biomas | Alto |
| P3 | Multiplayer e desempenho | Sincronização, profiling, estabilidade e logs | Alto |

## Correção experimental atual
Commit 525e862 reduz a dimensão de projeção dos **ícones** de arma, escudo e armadura no herói, sem alterar dados de equipamentos, atributos ou spritesheets. É mitigação visual, **não solução definitiva** para o uso de ícones quadrados como camadas de vestuário. Requer validação nas quatro direções, durante ataque e movimento, com e sem equipamento.

## Próxima melhoria arquitetural
Separar ícones de inventário (UI) de sprites de equipamento (camadas), com atlas por item/direção e pivôs explícitos. Na ausência de sprite de equipamento, não inventar textura ou mudar estatísticas. Implementar apenas após inventário dos assets e aprovação artística.

## Gates obrigatórios
1. Inspeção estática e revisão de alterações.
2. Testes automatizados sem falhas.
3. Teste no Godot e captura comparativa.
4. Revisão e merge do PR somente após aprovação.
5. Iniciar o próximo item sem modificar a branch estável antes do gate anterior.

# Diagnóstico técnico — movimento, cripta e nomes (2026-11-29)

Base: `atualizacao/mvp-1.1.0.8.5`. Inspeção estática de `client/scripts/main.gd` e `server/main.py`; sem execução visual nesta rodada.

## Achados verificáveis

1. **Cripta em grelha 10 × 5 no servidor.** `server/main.py` define `CRYPT_BLOCKS` e `crypt_walkable` (aprox. linhas 851–856), com limites `0 <= x < 10` e `0 <= y < 5`. O cliente desenha o herói e inimigos a partir de `dungeon_hero_visual`, `dungeon_enemy_visual` e `cell_size` (aprox. linhas 4036–4037). Aumentar apenas a escala gráfica sem alterar o modelo de colisão não amplia a área navegável.
2. **Nomes da cripta concentrados parcialmente.** `server/main.py` contém `CRYPT_NAMES` (aprox. linha 853): Esqueleto Errante, Sentinela Ossuda, Eco Corrompido, Velkran O Guardião da Cripta. Os avisos de combate consultam esta tabela. Falta confrontar cada nome com os diálogos de NPC, UI e lore para evitar alterações narrativas não aprovadas.
3. **Posições visuais da cripta suavizadas no cliente.** `client/scripts/main.gd` interpola posições `dungeon_hero_visual` e `dungeon_enemy_visual` (aprox. linhas 2020–2021). Isto exige inspecionar pivôs e animações antes de atribuir a sensação de flutuação ao sistema de movimento.
4. **Movimento exterior validado no servidor.** `server/main.py` usa `move_with_obstacles` e `SPEED_PER_TICK` (aprox. linha 1555). A normalização diagonal e as direções de animação ainda requerem inspeção da função e do input do cliente.
5. **Mapa exterior distinto da cripta.** Constantes de mundo `WIDTH, HEIGHT = 1920, 1280` no servidor e `WORLD_W, WORLD_H` no cliente. Não confundir zoom da câmara exterior com escala do mapa interior.

## Intervenção proposta (sem alterar saves)
- Testes de regressão para `crypt_walkable`, obstáculos e limites antes de expandir grelha.
- Levantar dependências de todas as coordenadas, portais, HUD e minimapa da cripta.
- Conferir nomes canónicos com quests e diálogos; uma única fonte de nomes por boss.
- Validar direção × ação × quadro de sprites antes de mexer nos pivôs.
- Testes manuais em Godot a 960×640 e resolução superior, com capturas antes/depois.

## Estado
Diagnóstico estático iniciado; **não foram corrigidos bugs nem testadas alterações gráficas**. Próximo commit deve ser uma correção pequena e acompanhada de testes. A branch está isolada da versão estável.

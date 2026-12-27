# Cenário procedural — análise e plano da 1.ª prévia

Data: 24/12/2026. Análise só de leitura: nada foi alterado no projeto.

**Nota de 27/12/2026:** documento histórico. O cenário procedural é hoje o padrão (TRONO_ARTE=original volta ao antigo) e as árvores já foram desenhadas (tools/procedural/arvores.py). Ver docs/ARTE_PROCEDURAL.md.
Diretriz do utilizador: a arte procedural fica **só no cenário** (mapas, tiles, árvores, rochas, casas, estradas, props). Personagens, NPCs e itens ficam na arte 2D original. A arte procedural dos personagens foi rejeitada por parecer "muito 3D".
Material de apoio, todo nesta pasta:
- `medir.py`, `previas.py`, `alpha.py`, `oak.py` (scripts de medição);
- `mundo_terreno_meia.png`, `terreno_zoom3.png`, `terreno_orig_zoom3.png`, `floresta_zoom3.png`, `props_arvores.png`, `props_casas.png`, `props_pixel.png`, `decor_magenta_x4.png`, `ruins_magenta.png`, `hamlets.png`, `rooms.png`, `oak_zoom8.png`.

---

## 0. Estado atual que condiciona o plano

1. **Hoje nada chama `ProceduralArt.tex()`.**
   - O `Grep` por `procedural_art|ProceduralArt` em `client/` só encontra o próprio `client/scripts/procedural_art.gd`.
   - `main.gd` não tem `preload("res://scripts/procedural_art.gd")`, e o script não tem `class_name`.
   - Os pontos de troca dos personagens foram arquivados em `_arquivo/arte_procedural_personagens/`, junto com `rig/trocar/icones`.
   - Consequência: enquanto não houver ligação nova, qualquer captura com `TRONO_ARTE=procedural` sai **igual** à original.
2. **O framework está vazio e pronto.**
   - `tools/procedural/gerar.py` tem `GRUPOS = {'cenario': _cenario}`, e `_cenario()` devolve `{}, {}`.
   - `sha_referencia.json` está como `{}`.
   - `client/assets/procedural/` está vazio.
   - `tests/test_arte_procedural_cenario.py` já exige o grupo `cenario` e que `--verificar` passe sem gravar nada.
   - `gerar.py` grava em `client/assets/procedural/<caminho relativo do original>.png`. A convenção de nomes fica então: `tex("visual110/tree_oak", visual_tree_oak)` → `res://assets/procedural/visual110/tree_oak.png`.
3. **As colisões não dependem da arte.** São geometria do servidor, em `server/main.py`:
   - `OBSTACLES` (casas), `BARRELS`, `FENCES`;
   - o raio dos `RESOURCE_WORLD`;
   - `RESOURCE_TYPES = {'wood': (43, 13.), 'ore': (22, 21.), 'herb': (11, 13.)}`.

   O cliente só desenha. Trocar um PNG não mexe em colisões nem na navegação.

   **Há, porém, um acoplamento visual do servidor com os píxeis do chão.** Em `server/main.py`, `PAVED_ROADS` lista as faixas das estradas de `terrain_0/1/2` e `FOREST_TRAIL` lista o trilho de `forest_ground.png` em faixas de 40 px. `safe_resource` usa as duas listas para não pôr árvores, rochas ou ervas em cima de estrada ou trilho. Por isso, quem regenerar o chão **tem de manter o traçado de estradas e trilho**.
4. **`terrain_3.png` nunca se vê.** `_draw_forest()` pinta `visual063/forest_ground.png` por cima do quadrante (960,640)-(1920,1280) logo a seguir aos quatro tiles. O servidor confirma-o no comentário "A floresta cobre terrain_3".
5. **O terreno atual da cidade já é gerado por código.**
   - `tools/arte_texto/terreno.py` regravou `visual110/terrain_0..3.png` no próprio lugar.
   - Os PNG anteriores estão em `tools/arte_texto/originais_terreno/` (~64 cores cada). Os atuais têm ~1 500 cores.
   - O mesmo vale para `fonte_runas`, `fonte_artifices`, `obelisco_runas` (`cenario.py`), `lanterna`, `barraca`, `placa_*` (`cenario2.py`).
   - O gerador novo deve gravar **sempre** em `assets/procedural/` e nunca de volta em `visual110`.

---

## 1. Inventário do cenário

Legenda da origem: **PNG-IA** = pintura em pixel art feita por IA (milhares de cores, alfa suave); **PNG-código** = gerado por `tools/arte_texto/*.py`; **código** = desenhado em `_draw` com primitivas.

### 1.1 Mundo de Valedouro (`main.gd`, `WORLD_W×WORLD_H = 1920×1280`, ecrã 960×640, filtro Nearest)

| Elemento | Origem / ficheiro | Tamanho real (medido) | Onde é carregado / desenhado | Como se trocaria |
|---|---|---|---|---|
| Chão da cidade, 3 quadrantes (relva + calçada em grelha) | PNG-código: `visual110/terrain_0..2.png` (`terreno.py`) | 960×640 RGBA, opaco, ~1 550 cores | `district_terrain` (l. 1111-1116); `_draw_world_terrain` desenha 2×2 tiles em `Rect2(tile_pos, 960×640)` | `district_terrain[i] = tex("visual110/terrain_i", …)`. O tamanho tem de ser igual, as estradas ficam nas mesmas faixas (`PAVED_ROADS`) e a costura entre folhas tem de emendar |
| `terrain_3` | PNG-código | 960×640 | tapado pela floresta | **não vale a pena** |
| Chão da floresta (quadrante SE) com trilho de terra | PNG-IA de paleta curta: `visual063/forest_ground.png` | 960×640 RGBA opaco, 53 cores, "píxeis" de ~6-8 px | `forest_ground` (l. 138); `_draw_forest`: `draw_texture_rect(…, Rect2(960,640,960,640))` | `forest_ground = tex("visual063/forest_ground", …)`. O trilho tem de ficar dentro de `FOREST_TRAIL`. Hoje a **costura com a cidade é dura**: escala, textura e verde são diferentes (ver `mundo_terreno_meia.png`) |
| Ruínas da Fronteira Antiga | PNG-IA: `visual063/ruins.png` | 1448×1086, alfa suave (só 0,2 % com a=255) | `_draw_forest`: textura inteira reduzida a `Rect2(1450,1015,220,165)` | Inteira e sem recorte: qualquer tamanho com a mesma proporção resultaria, mas `tex()` exige o mesmo tamanho. Gerar a 1448×1086 é desperdício |
| Baús da floresta | PNG-IA: `visual063/forest_chest.png` (1374×1145) e `forest_chest_open.png` (90×75) | idem | `_draw_forest`: `draw_texture_rect_region` com recortes fixos `Rect2(287,322,800,589)` e `Rect2(9,3,72,72)`, destino 52×39 | Recorte fixo: só com o mesmo tamanho e a mesma caixa. É um prop interativo, fica para o fim |
| Árvores (nós de recurso `wood`, 43 no total, repartidos pelos 4 distritos) | PNG-IA: `visual110/tree_oak` 100×105, `tree_autumn` 87×110, `tree_blossom` 89×110, `tree_pine` 74×110 | ~3 500-5 800 cores, ~20 % do alfa não nulo é parcial (halo claro de redução) | l. 1141-1144; `_draw_tree`: variante `abs(int(x*7+y*3))%4`; `_draw_visual_actor(tree, base+(0,3), 82, 94)` (sempre **esticada para 82×94**, os pés no centro da última linha); ordenação Y em `_draw_world_actors`; sem sombra elíptica | `visual_tree_* = tex("visual110/tree_*", …)`. Mesmo tamanho; o tronco tem de assentar na última linha e no centro horizontal |
| Arbustos/ervas (nós `herb`, r=13) e rochas (nós `ore`, r=21) | PNG-IA: `visual110/decor_reference_strip.png` | **295×75**, ~9 800 cores; **xadrez de "transparência falsa" cozido no PNG** (alfa em degraus de 11, 21 % dos píxeis parciais; ver `decor_magenta_x4.png`) | l. 1133; `_draw_bush`: recortes **fixos** x = 0/63/121/179, larguras 63/58/58/53, altura 75, destino `(3r × 2,5r)`; `_draw_rock`: recorte `(232,0,63,75)`, destino `(2,9r × 2,5r)`; os dois com `draw_ellipse_shadow` | `visual_decor_reference = tex("visual110/decor_reference_strip", …)`. Tem de manter **exatamente** as 5 caixas e a linha de chão no fundo de cada caixa |
| Casas (12 `OBSTACLES`) | PNG-IA: `visual110/house_cottage` 189×185, `house_workshop` 208×195, `house_guild` 240×167, `house_townhall` 260×181 | 18 600-31 000 cores | l. 1137-1140; `_draw_house`: variante `abs(int(x*3+y))%4`, destino `max(118,w+26) × max(105,h+52)`, assente no fundo do retângulo de colisão; desenhadas na etapa do terreno (não ordenadas por Y) | `tex("visual110/house_*", …)`. É o mais difícil de igualar (é o detalhe mais rico do jogo) |
| Barris (5) | **código**: `_draw_barrel` (`draw_rect` castanho + 2 aros) | — | `BARRELS` (l. 191) + ordenação Y | Não há PNG original. Exigiria um PNG novo e código novo (`tex(nome, null)` devolve o procedural se existir, senão `null` → cair no desenho atual) |
| Cercas (5) | **código**: `_draw_fence` (travessa + postes em `draw_rect`) | — | `FENCES` (l. 192) | Idem |
| Arcos de entrada e bandeiras (3 portões) | **código** em `_draw_city_districts` | — | — | Idem |
| Chafariz das Runas, Fonte dos Artífices, obelisco, lanternas, barracas, placas | PNG-código (`cenario.py`, `cenario2.py`): `fonte_runas` 672×98, `fonte_artifices` 640×82, `obelisco_runas` 512×140, `lanterna` 272×74, `barraca` 992×98 (8 quadros horizontais cada), `placa_regiao` 231×66, `placa_distrito` 188×58 | **17-80 cores**, contorno de 1 px, alfa duro | `_draw_scene_sprite` (largura do quadro = largura/8, tamanho nativo) | Já estão no estilo 2D certo. **Servem de referência de estilo**; não há razão para os refazer agora |
| Marcadores, runa da missão, rota | código | — | — | fora do âmbito |
| Luz noturna | código (`night_light.gd`, `_draw_night_lighting`) | — | — | fora do âmbito |

### 1.2 Cripta (`_draw_crypt_dungeon`)
Toda em **código**:
- grelha 12×7 de células de 42 px com origem (228,151);
- chão em xadrez `343b42/3b454c`, com tinta por sala, juntas e motivos;
- blocos (`CRYPT_BLOCKS`) em `draw_rect`;
- 4 tochas em círculos.

Não há PNG para trocar. Um tile de pedra procedural de 40×40, com 4 variantes por sala, seria um PNG **novo** e pediria código novo. Fica para uma fase posterior.

### 1.3 Expedições e aventura
- **`expedition.gd` (vale/serra, mundo 1800×1160).**
  - O chão é gerado **em runtime** com `FastNoiseLite`: `Image` 900×580 esticada ×2, com relva, ribeiro, margens, caminhos e tufos.
  - Usa `g.visual_tree_*`, `g.visual_house_*` e `g.visual_decor_reference`, este com o recorte (63,0,58,75), ou (232,0,63,75) com neve, espalhado ~145×.
  - Usa também recortes 512×512 de `expeditions/hamlets.png` (1536×1024, PNG-IA, alfa ≤ 253).
  - Ponte e lanternas são código.
  - **Trocar as variáveis em `main.gd` muda também as expedições**: é preciso capturá-las.
- **`adventure.gd`.**
  - `expeditions/rooms.png` (1086×1448 RGB, PNG-IA): interior do moinho e salão do sino, metades de 724 px.
  - `expeditions/wardens.png` (1536×1024), com `CUTS` fixos.
  - São cenas pintadas grandes, para o fim (ou nunca).
- **`plaza/townsfolk.png`** é de personagens: fora do âmbito.

---

## 2. Ranking de candidatos à 1.ª prévia (impacto visual × risco)

| # | Candidato | Tipo | Impacto | Risco | Porquê |
|---|---|---|---|---|---|
| **1** | `visual110/decor_reference_strip.png` (4 arbustos + rocha) | folha de sprites com recortes fixos; sem colisão própria (raio no servidor); profundidade por Y | Médio-alto. Desenhado 33 vezes no mundo (22 rochas + 11 ervas) e ~145× por expedição; **corrige um defeito real**: o xadrez cozido no alfa | **Baixo**. 1 ficheiro de 295×75; layout conhecido ao píxel | É o melhor **teste de estilo**: pequeno, orgânico, sem perspetiva difícil. Se o utilizador aprovar o "não-3D" aqui, o resto segue a mesma receita |
| **2** | `visual063/forest_ground.png` | textura de chão inteira, 960×640, não repetível (tem o trilho) | **Alto**. Um quadrante inteiro, e acaba com a costura dura cidade/floresta | Baixo-médio. O trilho tem de caber em `FOREST_TRAIL`: extrair a máscara do original (não verde = trilho) e só re-texturizar, como `terreno.py` fez com as estradas | Dá o maior ganho visível por ficheiro. Ruído em coordenadas do mundo (x+960, y+640) com o mesmo `h()`/`suave()` de `terreno.py` faz a margem emendar com `terrain_1`/`terrain_2` |
| 3 | `visual110/tree_*.png` (4) | sprites inteiros esticados a 82×94; pés = centro da última linha | Alto (43 no mundo + centenas nas expedições) | Médio. É onde o "3D" mais apareceria (copa = volume). Proporções nativas diferentes de 82×94: desenhar já a pensar no esticão | Fazer depois de o estilo estar aprovado em #1 |
| 4 | `visual110/terrain_0..2.png` | texturas de chão 960×640 | Médio: já são boas e geradas por código | Médio: estradas em `PAVED_ROADS`, costuras | Só para uniformizar com a floresta nova (mesma linguagem de relva). Ganho pequeno |
| 5 | `visual110/house_*.png` (4) | sprites inteiros; a colisão é o retângulo do servidor | Alto | **Alto**: 18-31 mil cores, telhados, janelas; o risco de ficar pior que o original é grande | Fase própria, com uma casa de cada vez |
| 6 | Barris, cercas, arcos, cripta, ponte e lanternas das expedições | hoje em **código** | Médio | Médio: precisa de PNG novo + código novo (sem original para `tex()`) | Fase "props em código → sprites" |
| 7 | `ruins.png`, `forest_chest*.png`, `hamlets.png`, `rooms.png`, `wardens.png` | PNG-IA enormes com recortes ou reduções fixos | Médio | Alto: `tex()` exige o mesmo tamanho (1448×1086, 1374×1145, 1536×1024…) | Só com uma variante de `tex()` que aceite outro tamanho quando a textura é desenhada inteira (`draw_texture_rect`), ou com código a mudar os recortes |

**Recomendação para a 1.ª prévia: #1 + #2 juntos.**
- O #1 (faixa de decoração) prova o estilo do objeto.
- O #2 (chão da floresta) prova o estilo do chão e a continuidade com a cidade.
- São 2 ficheiros, ambos com um ponto de troca único em `main.gd`, e nenhum toca em colisão.

Se for preciso escolher só um, é o #1: é o mais barato, corrige um defeito e responde à pergunta "isto parece 3D?".

---

## 3. Estilo visual dos originais, em termos que um gerador possa imitar

### 3.1 O que há hoje
- **Perspetiva.**
  - O chão é **ortográfico de cima** (top-down puro).
  - Props e casas são **3/4 frontal-oblíquo** (estilo JRPG 16-bit): vê-se o topo e a face da frente, sem fuga.
  - **Não** é isométrico 2:1: as estradas são retas, horizontais e verticais.
- **Luz.** Vem de cima-esquerda nos PNG-código (`cenario.py`: "luz de cima à esquerda"), com realce na aresta de cima e sombra na de baixo (calçada de `terreno.py`). A sombra no chão é desenhada **pelo jogo** (`draw_ellipse_shadow`, elipse preta a=0,26, achatada a 0,35 e deslocada (4,4)), por isso **os sprites não devem trazer sombra projetada**. A exceção são as árvores, que não recebem elipse.
- **Contorno.** 1 px escuro: `CONTORNO = (46,38,43)` em `cenario.py`. Os PNG-IA têm um contorno escuro e, por fora, um halo claro semitransparente, que é artefacto de redução (ver `oak_zoom8.png`).
- **Paletas de referência (já no jogo):**
  - relva `RELVA = (36,76,52) (43,88,58) (52,100,64) (62,113,71) (76,128,80) (96,148,92)`;
  - flores `(246,240,214) (242,208,106) (226,150,170) (150,170,236)`;
  - musgo `(88,120,62) (110,140,70)`;
  - pedra `ecdcc0 … 534840` (8 tons quentes), ardósia `c9d6d6 … 2b333b`, madeira `d3a868 … 35241b`, ferro, água, runa (`cenario.py`/`cenario2.py`);
  - floresta atual: verdes ~`1f4a35`-`2e6a48` com traços de capim mais claros e terra `8a6a4c`-`a08060`.
- **Detalhe.** "Píxel lógico" de 1 px no mundo (a cidade). A floresta usa blocos de ~6-8 px, e é isso que a faz destoar. Tufos de capim de 2-4 px, flores de 1 px, juntas da calçada de 2 px.
- **Cor.** Os PNG-código ficam entre 17 e 80 cores por folha, e é este o estilo 2D coerente que o utilizador quer. Os PNG-IA têm milhares, por serem pintura reduzida.

### 3.2 Porque é que os personagens procedurais pareciam "3D/plástico"
O render da Fase 3 (`raster.Cena.render`) faz a forma parecer um objeto modelado e não pixel art. Cinco coisas contribuem:
- **normais tiradas da SDF** com luz Lambert por píxel;
- **realce especular** (`brilho`);
- **luz refletida** do chão no lado de sombra (`reflexo=0.16`);
- **média 4×4 em luz linear** sobre a rampa **densa** de 9 tons, que dá gradientes contínuos;
- gradiente global e sombra projetada interna.

### 3.3 Regras para o cenário (o gerador deve cumprir)
1. **Sem luz por normais.** Nada de Lambert, especular ou `reflexo`. O tom de um píxel sai de:
   - a **banda** do material (2-4 tons + 1 realce, das 5 âncoras `Paleta.tom()`, **nunca** `densa()`);
   - um termo direcional **por posição**: mais claro no topo-esquerda da forma, mais escuro na base-direita, aplicado por aglomerados (tufos ou folhas) e não por píxel;
   - ruído de **aglomerado** (manchas de 3-8 px), quantizado.
2. **Transições duras** entre tons. Dithering, se houver, só num padrão de xadrez de 1 px numa única fronteira de bandas (como faz `terreno.py`: `(x+y)%2` entre 0,45 e 0,55).
3. **SDF só para silhuetas e máscaras.** Pode usar-se `raster.sd_elipse/sd_poligono/sd_traco` com supersampling, mas o resultado é **limiarizado** (cobertura ≥ 50 % → opaco) e o **alfa é duro**: 0 ou 255. Não se usa `Cena.render`.
4. **Contorno exterior de 1 px** com `CONTORNO` ou o tom mais escuro do material vizinho. Sem halo claro e sem franja semitransparente.
5. **Folhagem e arbustos** feitos de "cachos": círculos ou gotas de 4-7 px, cada um com um píxel de realce no canto superior esquerdo e uma meia-lua escura em baixo à direita. Nunca uma esfera sombreada.
6. **Rocha** feita de 2-4 facetas poligonais planas (topo claro, frente média, lado escuro), com musgo da paleta `MUSGO` no topo e juntas escuras de 1 px. Sem gradiente contínuo.
7. **Chão.** Ruído de valor em **coordenadas do mundo** (`h()`/`suave()` de `terreno.py`), quantizado na rampa `RELVA` (6 tons). Por cima: tufos de 2-4 px, flores de 1 px e uma margem escura de 1-3 px junto à terra ou calçada, para as folhas emendarem.
8. **Orçamento de cores** de referência para aceitar: ≤ 64 cores por sprite pequeno e ≤ 200 por folha de chão. É a ordem de grandeza dos PNG-código, que já combinam com o jogo.
9. **Sem sombra projetada** em arbustos e rochas: o jogo já a desenha.

---

## 4. Plano de execução (passos e testes)

**Passo 0 — linha de base** (sem alterar arte). Capturar o estado original:
- `REVIEW_DIR=<tmp>/cen/orig`, `Godot --path client --resolution 960x640 --script res://../tests/world_capture.gd`, que grava `mundo.png` (1920×1280);
- com `SPOT=480,320`, um quadro centrado na costura cidade/floresta;
- com `SPOT=960,640`, a floresta e o trilho.

Problema: sem servidor, `profile.resource_nodes` vem vazio e **não aparecem árvores, arbustos nem rochas**. A solução é a variável de ambiente `CENARIO_AMOSTRA=1`, num `tests/cenario_capture.gd` novo ou no próprio `world_capture.gd`, que injeta nós fixos que cobrem todas as variantes. As posições abaixo foram calculadas com as fórmulas de `main.gd`; o variante 0-3 aparece entre parênteses:
- **árvores** em y=620, com x = 152 (0), 251 (1), 350 (2) e 853 (3);
- **ervas** (r=13) em y=600, com x = 600 (0), 651 (1), 702 (2) e 753 (3);
- **rochas** (r=21) em (180,760) e (300,760);
- um quadro `SPOT=100,330` enquadra todas.

Também na linha de base:
- `tests/expedition_gallery.gd` com `REVIEW_DIR=<tmp>/cen/orig_exp` (vale e serra, mais as vistas gerais);
- confirmar no SPOT dos arbustos se o xadrez da faixa de decoração **se vê no jogo**: o alfa em degraus vai até ~230, por isso deve ver-se. Se se vir, regista-se como defeito do original.

**Passo 1 — ligação** (`main.gd`, mínima e reversível):
- `const ProceduralArt := preload("res://scripts/procedural_art.gd")`;
- no `_ready()`, por exemplo:
  - `visual_decor_reference = ProceduralArt.tex("visual110/decor_reference_strip", visual_decor_reference)`;
  - `forest_ground = ProceduralArt.tex("visual063/forest_ground", forest_ground)`;
  - para futuro: `district_terrain[i]`, `visual_tree_*`, `visual_house_*`, já ligados e inofensivos enquanto o PNG não existir.

Com o interruptor desligado, `tex()` devolve o original: o jogo fica idêntico. Para o confirmar, a captura `TRONO_ARTE=original` tem de ser igual **ao píxel** à do passo 0.

**Passo 2 — gerador.**
- Módulo `tools/procedural/cenario.py` (ou o pacote `tools/procedural/cenario/`), com funções puras em numpy e seeds fixas. O nome pode colidir com `tools/arte_texto/cenario.py`, mas são pastas diferentes.
- Pode reaproveitar `paleta.Paleta.tom`, as SDF de `raster.py` (só máscaras) e o ruído de `terreno.py`. As paletas podem ser copiadas ou importadas de `tools/arte_texto`.
- `_cenario()` em `gerar.py` devolve `{'visual110/decor_reference_strip.png': arr, 'visual063/forest_ground.png': arr}`.
- **Faixa de decoração**: um canvas 295×75 transparente, com cada peça dentro da sua caixa: x 0-62, 63-120, 121-178, 179-231, rocha 232-294. Base de cada peça a 1-3 px do fundo, centrada na caixa. As peças mantêm o papel atual: arbusto florido rosa, arbusto liso, arbusto de bagas, erva alta e rocha com musgo. O jogo estica as caixas para `3r × 2,5r` (39×33 nos arbustos, 61×53 na rocha), o que achata ~30 % na vertical. Desenhar com as proporções do original para o resultado no ecrã ser comparável.
- **Chão da floresta**: ler a máscara do trilho de `visual063/forest_ground.png` (píxeis não verdes, com filtro de maioria como `terreno.py`) e re-texturizar:
  - relva com a rampa `RELVA` escurecida ~10-15 % ("floresta");
  - trilho com a rampa de terra, seixos de 1-2 px e margem escura de 1-2 px;
  - ruído em coordenadas do mundo (+960, +640), para emendar com `terrain_1` (cima) e `terrain_2` (esquerda).
- `python -m tools.procedural.gerar --previa <tmp>/cen/previa`, depois `--verificar` duas vezes, depois `--atualizar-referencia` (só as duas chaves de cenário entram em `sha_referencia.json`).
- `Godot --headless --path client --import`, para criar os `.import` dos PNG novos.

**Passo 3 — testes automáticos** (alargar `tests/test_arte_procedural_cenario.py`):
- tamanho e modo iguais aos do original (RGBA 295×75; RGBA 960×640 opaco);
- faixa de decoração:
  - cada caixa fixa tem conteúdo;
  - as colunas de fronteira entre caixas têm alfa 0, para o recorte não apanhar vizinhos;
  - a linha de chão (último y opaco) de cada caixa fica a ±2 px da do original;
  - o centro horizontal da base fica a ±3 px;
- alfa duro: fração de alfa parcial = 0 (ou < 1 %);
- nenhum píxel do padrão de xadrez: nada com a=255 e cinzento claro no fundo;
- orçamento de cores: ≤ 64 por caixa e ≤ 200 no chão;
- chão da floresta:
  - IoU da máscara do trilho com a original ≥ 0,95;
  - o trilho continua dentro das faixas de `FOREST_TRAIL` (importar a constante do servidor);
  - diferença média de cor na costura (coluna x=0 contra a coluna 959 de `terrain_2`, linha y=0 contra a linha 639 de `terrain_1`) abaixo de um limiar;
- determinismo: `gerar --verificar` = 0 e o SHA dos píxeis igual à referência;
- `gerar.py` e `sha_referencia.json` **não** voltam a ter chaves de personagens ou itens.

**Passo 4 — capturas A/B (a prova para o utilizador):**
- as mesmas capturas do passo 0, agora com `TRONO_ARTE=procedural` → `<tmp>/cen/proc`;
- `tests/expedition_gallery.gd` com `TRONO_ARTE=procedural`;
- uma página ou imagem lado a lado (ORIGINAL × PROCEDURAL) a 1:1 e ampliada ×3 (Nearest).

Opcional, com servidor e cliente reais:
- `TEST_MAPS` e `TEST_FIELD` com `tests/play.py` e `play.gd` (exigem o servidor), com `TRONO_ARTE=procedural`, para confirmar que o jogo corre e que as expedições abrem;
- a suíte `pytest`/`unittest` inteira.

**Critérios de aceitação da 1.ª prévia:**
1. Com o interruptor desligado, as capturas são idênticas às do passo 0. Com ele ligado, só mudam arbustos, rochas e quadrante da floresta: as regiões de cidade, casas, árvores e personagens ficam idênticas ao píxel.
2. Nenhum arbusto ou rocha mostra xadrez ou halo. Os pés assentam na elipse de sombra.
3. A costura cidade/floresta deixa de ser visível como "outra textura". A floresta continua mais escura e densa, mas na mesma escala de píxel.
4. Os testes do passo 3 passam e `gerar --verificar` dá OK.
5. **O utilizador aprova visualmente que é 2D/pixel art e não "3D".** Sem esta aprovação não se avança para árvores e casas.

**Fases seguintes** (depois da aprovação): árvores (#3), uniformizar `terrain_0..2` (#4), props em código → sprites (barris, cercas, cripta, #6), casas (#5), e por fim as cenas grandes (#7), com uma variante `tex_livre()` que aceite outro tamanho nas texturas desenhadas inteiras.

---

## 5. Riscos

| Risco | Onde | Mitigação |
|---|---|---|
| **Colisões "baseadas em sprites"** | Não existem: as colisões são do servidor (`OBSTACLES`, `BARRELS`, `FENCES`, raios dos recursos) | O risco real é **visual**: um sprite com outra base ou outra largura parece atravessável ou bloqueante. Testar a linha dos pés (±2 px) e o centro |
| Acoplamento do chão ao servidor | `PAVED_ROADS` e `FOREST_TRAIL` em `server/main.py` | Re-texturizar dentro da máscara existente; teste de IoU e de faixas. Nunca mudar o traçado |
| Recortes fixos | `_draw_bush`/`_draw_rock` (x 0/63/121/179/232), `expedition.gd` (63,0,58,75) e (232,0,63,75), baús, `hamlets`, `wardens` | Testes por caixa e colunas de separação transparentes |
| Esticamento e aspeto | Árvores sempre a 82×94; arbustos a 3r×2,5r; casas a `max(118,w+26)×max(105,h+52)` | Desenhar com as proporções do original e rever a 1:1 no jogo, não só na prévia |
| Ordenação e profundidade | Árvores, arbustos e rochas são ordenados por Y; as casas são desenhadas na etapa do terreno, por baixo de todos os atores | Manter a base no fundo do sprite; não meter "copa" abaixo da linha dos pés |
| Efeito colateral nas expedições | `expedition.gd` lê `g.visual_*` | Capturar sempre `expedition_gallery.gd` (vale e serra; neve usa a caixa da rocha) |
| Desvio do SHA | numpy e Pillow diferentes de `requirements.txt`; ruído em float | Ruído inteiro (`h()` de `terreno.py` é inteiro e exato); fixar versões; `--verificar` no CI; só as chaves de cenário na referência |
| Tamanho dos assets | 960×640 opaco: os PNG-código de ~1 500 cores ocupam ~400 KB cada; o original da floresta tem 124 KB | Orçamento de cores (≤ 200) → PNG de ~50-150 KB. Os gigantes PNG-IA (`ruins`, `forest_chest`, `hamlets`…) **não** devem ser regenerados ao mesmo tamanho |
| `.import` em falta | PNG novo sem `.import` → `ResourceLoader.exists` falha e cai no original sem aviso | `Godot --headless --path client --import` depois de gerar; teste que confirma o `.import` |
| Sobrescrever originais | `terreno.py` já sobrescreveu `visual110/terrain_*` | O gerador novo só grava em `client/assets/procedural/`; teste que compara o SHA dos originais antes e depois |
| Interruptor confuso | `user://opcoes.cfg` ou `TRONO_ARTE` esquecidos ligados | As capturas registam o modo; `TRONO_ARTE=original` força a desligar |
| Estilo ainda "3D" | Reutilizar `Cena.render` por comodidade | Regra 3.3: proibir `Cena.render` no cenário; teste de alfa duro e orçamento de cores (o render 3D produz milhares de tons e alfa parcial) |

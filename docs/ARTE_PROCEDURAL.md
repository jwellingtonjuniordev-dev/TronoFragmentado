# Arte procedural — Trono Fragmentado

## Diretriz atual (decisão do utilizador, 24/12/2026)

- **Personagens, NPCs e itens usam a arte 2D original** (herói/heroína e trajes, Tessa, Guardiões, Velkran, lobo, saqueadores, sentinela rúnica, ícones de itens). A versão procedural deles ficou "muito 3D" e foi retirada do jogo.
- **A arte procedural fica reservada ao CENÁRIO** (mapas e tiles). O objetivo é que o cenário procedural combine com a arte 2D dos personagens.
- **O cenário procedural é o PADRÃO desde 27/12/2026.** `forest_ground`, `visual_decor_reference` e as quatro `visual_tree_*` passam por `ProceduralArt.tex` (tools/procedural/cenario.py; PNG em client/assets/procedural/visual063 e visual110).

## O que continua ativo

| Ficheiro | Papel |
|---|---|
| `tools/procedural/paleta.py`, `raster.py`, `comum.py` | Framework genérico: rampas de cor, primitivas SDF e utilitários. Ficam disponíveis para os geradores do cenário. |
| `tools/procedural/gerar.py` | Ponto de entrada (`python -m tools.procedural.gerar [--so cenario] [--previa <pasta>] [--verificar] [--atualizar-referencia]`). Hoje tem um único grupo, `cenario`, que gera `visual110/decor_reference_strip.png` (arbustos, erva alta e rocha), `visual063/forest_ground.png` (chão da floresta) e `visual110/tree_{oak,autumn,blossom,pine}.png` (árvores). Mantém `png_bytes`, `sha_pixeis`, `comparar_referencia` e `previa_simples`. |
| `tools/procedural/sha_referencia.json` | Referência dos SHA dos píxeis. Tem os 6 PNG do cenário. Arbustos, rocha e chão foram aprovados em 27/12/2026; as árvores aguardam aprovação. O chão depende de `forest_ground`, `terrain_1` e `terrain_2` originais: mudar um deles muda o SHA. |
| `tools/procedural/requirements.txt` | Pillow e numpy (versões da geração de referência). |
| `client/scripts/procedural_art.gd` | Interruptor `ativa()` e `tex(nome, original)`. Vem ligado. Só o valor `original` o desliga: `TRONO_ARTE=original` (prioridade máxima), `-- --arte=original` ou `user://opcoes.cfg` com `arte=original`. Ligado, `tex()` devolve `res://assets/procedural/<nome>.png` quando existe e tem o tamanho do original. Desligado, devolve sempre o original. |
| `verificar_cliente.gd` | Conta os PNG/WAV de `client/assets` (esperado: **358**) e imprime `Arte procedural: ligada/desligada`. |

O cenário procedural está em `tools/procedural/cenario.py` (árvores em `tools/procedural/arvores.py`), com as suas próprias paletas (o `metal.py` dos personagens está arquivado). Sem luz por normais nem gradientes; alfa 0/255. Os PNG gerados vão para `client/assets/procedural/<caminho relativo do original>.png`.

## 1.ª prévia do cenário (26/12/2026, aprovada em 27/12/2026)

- Abrir: `TESTAR_CENARIO_PROCEDURAL.bat` (dados próprios). Imagens: `docs/previa_cenario/antes_depois.png` e `noite.png` (original primeiro, procedural depois). Não publicar estas imagens sem decisão do utilizador.
- Os sprites são desenhados diretamente nos píxeis de cada caixa fixa (295×75), com detalhes de pelo menos 2 px para resistir à câmara fracionária e às expedições.
- Notas finais do 2.º revisor: florido 7, liso 7, bagas 7, erva 7,5, rocha 7,5, chão 8. Ficou por afinar: píxeis soltos no musgo da rocha, contraste da rocha à noite, trilho liso, contorno dos arbustos em algumas fases da câmara (2 testes `expectedFailure`), folhas maiores e bagas variadas.
- Plano das fases seguintes: `docs/CENARIO_PLANO.md`.

## Interiores das casas (27/12/2026, ainda não publicado)

`tools/procedural/interiores.py` desenha as quatro salas (moradia, oficina, guilda, concelho) e os 21 móveis em `client/assets/procedural/interiores/`. Tamanhos, posições e colisões vêm de `server/interiors.py`: ao mudá-los, voltar a gerar (`python -m tools.procedural.gerar --so interiores`, `--atualizar-referencia`), importar no Godot e rever a decoração da parede, que tem coordenadas próprias no gerador. Estes PNG são carregados diretamente por `client/scripts/interior.gd`, não passam por `ProceduralArt.tex`.

## Arquivo do trabalho de personagens e itens

Tudo está em `_arquivo/arte_procedural_personagens/`, com os caminhos relativos preservados. Nada foi apagado.

- `client/assets/procedural/**`: os 26 PNG e os `.import`. São o corpo do herói, lobo, saqueador, sentinela rúnica, Tessa (atlas e tira), Guardião da Ruína, Guardião da Tempestade, Velkran e 11 espadas.
- `client/scripts/hero_rig_proc.gd` (+ `.uid`) e `client/scripts/procedural_art.gd`. Este último é a versão completa, com `rig()`, `trocar()` e `icones()`.
- `tools/procedural/{heroi,humanoide,lobo,guardioes,velkran,itens,metal,esqueleto,comparar,pagina}.py`, com cópias de `gerar.py` (versão completa, com todos os GRUPOS) e de `sha_referencia.json`.
- `tests/test_arte_procedural.py`, `test_arte_procedural_metal.py`, `test_arte_procedural_itens.py`, `test_pagina_comparacao.py` e `procedural_art_check.gd`.
- `docs/ARTE_PROCEDURAL.md`: documentação técnica completa das Fases 1–4 (princípios, render, esqueleto, metal, itens).
- `docs/comparar_arte_procedural.html` (cerca de 15 MB, no `.gitignore`).
- `TESTAR_ARTE_PROCEDURAL.bat`.

O backup lógico anterior à Fase 4 continua em `C:\Projects\_backup_antes_fase4` (não foi mexido).

### Como retomar o trabalho arquivado (se um dia for decidido)

1. Mova cada ficheiro de `_arquivo/arte_procedural_personagens/<caminho>` de volta para `<caminho>` na raiz. Substitua `tools/procedural/gerar.py`, `tools/procedural/sha_referencia.json` e `client/scripts/procedural_art.gd` pelas cópias arquivadas, juntando o grupo `cenario` se já existir.
2. Volte a ligar em `main.gd` as chamadas `ProceduralArt.tex/rig/trocar/icones`. O `main.gd` publicado não as tem.
3. Corra `godot --headless --path client --import`, `python -m tools.procedural.gerar --verificar` e a suíte `tests/`.
4. Atualize a contagem esperada em `verificar_cliente.gd` para 265.

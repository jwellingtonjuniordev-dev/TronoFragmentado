# Crónicas do Trono Fragmentado

**MMORPG de fantasia medieval em desenvolvimento**, com um mundo original marcado por reinos fragmentados, alianças instáveis, ruínas ancestrais e a ameaça da Fenda. O projeto combina exploração, combate em tempo real, progressão de personagens, profissões, crafting, missões e batalhas contra chefes, numa apresentação 2.5D de pixel art detalhado inspirada na legibilidade dos RPGs clássicos.

> Estado: protótipo jogável **MVP 1.1.0.8.12** na branch `integracao/mvp-1.1.0.8.12`; não é um MMORPG completo nem um lançamento de produção.

## Trabalhar em dois PCs

Comece pelo [guia de instalação e jogo](docs/MVP_1_1_0_8_12.md). Para sincronização, consulte o [fluxo de publicação](docs/FLUXO_PUBLICACAO_MVP.md).

## Tecnologias

- **Cliente:** Godot 4.7 / GDScript.
- **Servidor:** Python / FastAPI / WebSocket.
- **Persistência:** SQLite para personagens e estado local do mundo.
- **Arquitetura:** servidor autoritativo para combate, movimento e recompensas.

## Funcionalidades atuais

- Movimento WASD, navegação por clique, seleção de alvos, perseguição e combate automático.
- Três classes jogáveis: Guerreiro, Mago e Arqueiro, com habilidades, talentos e efeitos de estado.
- Lobos, saqueadores, Guardião do Sino Partido e Guardião da Ruína, além de Velkran na cripta, com fases, resistências e ataques telegrafados.
- Missões com Tessa, exploração, baús, loot, experiência e progressão persistente.
- Inventário, equipamento, forja, encantamentos, recolha de recursos e profissões.
- F4 para duplas, campanha, facções, expedições, contratos e especialização. A tecla 4 ativa o novo golpe na Cripta.

## Executar localmente

1. Instala **Python 3.12** e **Godot 4.7**.
2. Execute `TESTAR_MVP_1_1_0_8_12.bat` na pasta extraída para usar dados separados. Se o Godot não for localizado, execute `ESCOLHER_GODOT.bat` e selecione o executável extraído. O servidor local exige autenticação.
3. Para localizar uma conta anterior, siga [as instruções de login](LEIA_LOGIN.txt). Use CONTINUAR para reabrir a mesma cópia recuperada.
4. Entre com a sua conta ou marque Criar conta. O [guia do MVP](docs/MVP_1_1_0_8_6.md) explica como criar uma conta numa base vazia ou consultar a migração de heróis legados.
5. Dentro do jogo, usa **Z** para abrir a seleção de heróis existentes, **N** para criar um novo herói, **E** para interagir e **Q** para abrir o diário de missões.

> **Dados pessoais:** a pasta de dados e ficheiros SQLite são excluídos do Git. Faz backup antes de atualizar.

## Documentação

- [`docs/INSTALACAO.md`](docs/INSTALACAO.md): preparação e execução local.
- [`docs/ARQUITETURA.md`](docs/ARQUITETURA.md): responsabilidades do cliente, servidor e persistência.
- [`docs/HISTORICO.md`](docs/HISTORICO.md): evolução e alterações.
- [`docs/ROADMAP.md`](docs/ROADMAP.md): etapas futuras alinhadas com a Bíblia do Mundo.
- [`docs/TESTES.md`](docs/TESTES.md): roteiro de validação.

## Universo e visão

A campanha completa e as regiões futuras estão descritas nos documentos originais de conceção. O objetivo é evoluir o protótipo de Valedouro até um mundo persistente com dungeons, facções, classes avançadas e uma narrativa sobre os fragmentos do trono.

**Desenvolvimento:** projeto original de Wellington Júnior. Código em evolução; funcionalidades podem mudar.

## Verificação mínima

Com o servidor local iniciado, executa na raiz do repositório:

```powershell
python -m unittest discover -s tests -p 'test_health.py' -v
```

Este teste verifica apenas `GET /health`; **não valida combate, seleção de heróis ou multiplayer**. Consulta [a auditoria da MVP 1.1.0.8.5](docs/AUDITORIA_MVP_1_1_0_8_5.md) antes de disponibilizar o servidor publicamente.

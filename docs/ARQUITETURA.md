# Arquitetura do protótipo

```text
Godot 4 (cliente) <-- WebSocket JSON --> FastAPI (servidor)
                                            |
                                            +--> simulação do mundo e combate
                                            +--> validação de missões e recompensas
                                            +--> SQLite (personagens e mundo)
```

## Cliente
`client/scripts/main.gd` implementa apresentação do mundo, HUD, efeitos, input e envio de intenções. Não deve atribuir ouro, XP ou loot localmente.

## Servidor
`server/main.py` mantém entidades, valida movimento, combate, interações, drops, fases de chefe e persistência. A implementação atual concentra funcionalidades num ficheiro e será modularizada progressivamente.

## Persistência e sessões

account_security.py mantém sessões e propriedade de vários heróis por conta. A configuração padrão exige autenticação. O progresso é serializado em characters. Os campos anteriores e chronicle são salvos em conjunto. O banco da main paralela não é convertido.

party.py trata de convites e pares de conexões. O servidor grava o avanço de sala dos dois jogadores na mesma transação e mantém a luta em memória. chronicle.py valida as opções do painel F4, objetivos, expedições e trocas.

A simulação é local em um único processo. O WebSocket não usa TLS. Não exponha a porta diretamente na internet.

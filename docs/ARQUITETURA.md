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

O servidor opera num único processo. O módulo accounts.py cria a tabela accounts com sal individual e derivação scrypt. A tabela characters mantém o progresso JSON e aceita perfis antigos sem chronicle. A ativação e recuperação são administrativas. Não há senha em claro na base. O WebSocket local não cifra o tráfego.

party.py associa duas ligações por identificadores temporários. O servidor valida convites, entrada, dano e transições antes de enviar as notificações. A conclusão de uma sala grava ambos os personagens na mesma transação. A tentativa em curso e os convites são transitórios.

chronicle.py valida objetivos, posição, facção, mapas, especializações e contratos. O painel F4 envia uma ação e recebe do servidor as opções válidas. A versão VERSION de main.py alimenta a API e o título da janela.

Consulte [os testes](TESTES.md) e [o guia do MVP](MVP_1_1_0.md).

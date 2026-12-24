# Testes 1.1.0.8.11

[Mapas e atlas](../_arquivo/docs/MVP_1_1_0_8_11.md). Execute TEST_MAPS=1 python tests/play.py e TEST_BOARD=1 python tests/play.py com servidor descartável.

# Testes 1.1.0.8.10

Consulte [o roteiro social](../_arquivo/docs/MVP_1_1_0_8_10.md). TEST_PLAZA=1 verifica o painel F9. TEST_DUO=1 verifica também as mensagens da dupla na Cripta. Use python tests/play.py em cada modo com Godot no PATH.

# Testes 1.1.0.8.9

Use TEST_PLAZA=1 python tests/play.py e confira o [roteiro da praça](../_arquivo/docs/MVP_1_1_0_8_9.md). As verificações anteriores continuam válidas.

Use a suíte abaixo com banco temporário e servidor local. Execute também TEST_RECONNECT=1 python tests/play.py para interromper a conexão entre a gravação da primeira sala e a resposta do servidor. Confira a [referência de progressão](../_arquivo/docs/MVP_1_1_0_8_8.md).

Consulte [a suíte atual](../_arquivo/docs/MVP_1_1_0_8_7.md#validação).

## Roteiro manual de Ecos da Cripta

1. Abrir servidor e cliente sem erros.
2. Carregar personagem antigo com **Z**; confirmar inventário, ouro, XP e talentos.
3. Com `guardian_quest = completed`, falar com Tessa (**E**) para aceitar *Ecos da Cripta*.
4. Viajar para a região do portal antigo a sudeste das ruínas, perto de `(1500,1040)`, e usar **E**.
5. Confirmar mudança do objetivo no diário (**Q**) para eliminar três saqueadores.
6. Derrotar três saqueadores; confirmar contagem e aviso de conclusão.
7. Voltar a Tessa e receber 400 XP, 300 ouro e 2 fragmentos antigos.
8. Falar novamente com Tessa e confirmar que não é possível repetir a recompensa.
9. Reiniciar servidor e cliente; confirmar estado `completed` persistente.
10. Confirmar ataque por clique, efeitos de estado e pulso do Guardião.

Verificações automáticas realizadas nesta entrega: `py_compile` no servidor e teste de integridade do ZIP. A execução Godot depende de validação local.

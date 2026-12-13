# Roteiro de testes — Cripta

1. Abrir servidor e cliente sem erros.
2. Ativar o personagem antigo com accounts.py e entrar com nome e senha; confirmar inventário, ouro, XP e talentos.
3. Com `guardian_quest = completed`, falar com Tessa (**E**) para aceitar *Ecos da Cripta*.
4. Viajar para a região do portal antigo a sudeste das ruínas, perto de `(1500,1040)`, e usar **E**.
5. Confirmar mudança do objetivo no diário (**Q**) para eliminar três saqueadores.
6. Derrotar três saqueadores; confirmar contagem e aviso de conclusão.
7. Voltar a Tessa e receber 400 XP, 300 ouro e 2 fragmentos antigos.
8. Falar novamente com Tessa e confirmar que não é possível repetir a recompensa.
9. Reiniciar servidor e cliente; confirmar estado `completed` persistente.
10. Confirmar ataque por clique, efeitos de estado e pulso do Guardião.

## Regressão automatizada

Na raiz, com dependências do servidor e Godot 4.7.2 no PATH, execute
`python -m unittest discover -s tests -v` e `python tests/play.py`.
O primeiro comando usa SQLite descartável, mensagens de jogo e relógios controlados.
O segundo inicia o servidor local e três clientes Godot sem interface gráfica.
Os heróis começam no portal com a missão concluída e nível 12.
Em cada classe, valide também visualmente os avisos de 171→170 e 86→85 HP,
a barra do chefe, esquiva, pilares, WASD, clique, cura, saída e reentrada.

## Modos adicionais do Godot

Em PowerShell, na raiz, execute cada variante separadamente.

```powershell
$env:TEST_DUO="1"
python tests/play.py
Remove-Item Env:TEST_DUO
$env:TEST_BOARD="1"
python tests/play.py
Remove-Item Env:TEST_BOARD
```

Em Linux, use `TEST_DUO=1 python tests/play.py` e `TEST_BOARD=1 python tests/play.py`.

O modo dupla usa o painel de convites de dois clientes e verifica quatro salas e três fases. O modo tabuleiro parte de uma campanha concluída com reputação 15. Percorre o Vale, fabrica e entrega um elixir e desbloqueia Paladino. O saldo final esperado é 165.

A suíte Python cobre autenticação, perfil antigo sintético, recompensas, reentrada, isolamento, desconexão, mudanças de fase durante o aviso, rotas, as três classes, campanha, mapas, especializações, economia e regressão do mundo. Os testes usam dados temporários e não certificam a experiência visual ou a segurança para acesso público.

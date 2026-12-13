# Roteiro de desenvolvimento

## Implementado no MVP local 1.1.0

O [guia do MVP](MVP_1_1_0.md) descreve as contas, a campanha, a Cripta em dupla, as duas regiões de exploração, as facções, as especializações e a economia. A progressão é guardada em SQLite.

## Próximas validações sugeridas

1. Realizar uma sessão visual a partir de uma conta nova, sem atalhos de teste. Medir a duração da campanha, a legibilidade e o equilíbrio dos prémios e habilidades.
2. Validar o restauro de uma cópia autorizada de dados antigos e a recuperação de contas em ambiente de ensaio.
3. Antes de acesso público, implementar TLS, controlo de tráfego, monitorização e testes de carga. Avaliar o custo da autenticação e das gravações por jogador.
4. Considerar áreas contínuas para os trilhos, grupos maiores e novas ramificações narrativas após recolher feedback.

## Critérios de qualidade
- Não perder progresso do jogador durante atualizações.
- Recompensas concedidas pelo servidor, no máximo uma vez por objetivo.
- Cliente e servidor testados em conjunto antes de marcar uma versão como aprovada.
- Documentar limitações e funcionalidades ainda não implementadas.

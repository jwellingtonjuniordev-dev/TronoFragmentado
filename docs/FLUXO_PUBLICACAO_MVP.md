# Publicação da integração

O ZIP permite jogar e testar. Para sincronizar é necessário um clone Git. A versão 1.1.0.8.7 está numa branch de integração local, ainda sem publicação confirmada. A primeira publicação desta branch é uma operação separada, mediante autorização. Não aponte o publicador para a main paralela.

Depois de existir a branch correspondente no GitHub, use VERIFICAR_SINCRONIZACAO.bat no clone. Faça backup dos dados e confirme a árvore de trabalho antes de ATUALIZAR_JOGO.bat. Para novas alterações, selecione os caminhos explicitamente com git add. Use PUBLICAR_ATUALIZACOES.bat, reveja o diff e os testes e confirme o identificador remoto depois do envio. PUBLICAR_GITHUB.ps1 encaminha para o mesmo fluxo. Nunca inclua segredos, saves ou backups.

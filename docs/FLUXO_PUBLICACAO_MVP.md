# Publicação da integração

A versão 1.1.0.8.8 está em teste local. Até publicar a branch correspondente, use apenas o iniciador de ensaio. As instruções abaixo referem-se à base publicada.

O ZIP permite jogar e testar. Para sincronizar é necessário um clone Git. Use a branch de integração da versão 1.1.0.8.7. Para criar um clone novo numa pasta separada, execute

```powershell
git clone --branch integracao/mvp-1.1.0.8.7 https://github.com/jwellingtonjuniordev-dev/TronoFragmentado.git TronoFragmentado-87
```

No clone, use VERIFICAR_SINCRONIZACAO.bat. Faça backup dos dados e confirme a árvore de trabalho antes de ATUALIZAR_JOGO.bat. Para novas alterações, selecione os caminhos explicitamente com git add. Use PUBLICAR_ATUALIZACOES.bat, reveja o diff e os testes e confirme o identificador remoto depois do envio. PUBLICAR_GITHUB.ps1 encaminha para o mesmo fluxo. Nunca inclua segredos, saves ou backups.

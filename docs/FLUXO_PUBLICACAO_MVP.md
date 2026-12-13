# Publicar uma atualização no GitHub

O destino é a branch pública main de jwellingtonjuniordev-dev/TronoFragmentado.
Para jogar, basta seguir INSTALACAO.md. O publicador serve para enviar alterações.

1. Instale Git e Python 3.11+. Configure o nome, o email e a autenticação do GitHub no Git. A cópia temporária usa a configuração global do Git.
2. Use um pacote com BASE_GITHUB.txt ou um clone atualizado. Guarde uma cópia dos dados e execute os testes de TESTES.md.
3. No Windows, extraia o pacote e abra PUBLICAR_GITHUB.bat. Também pode executar `python publicar.py` na raiz ou usar PUBLICAR_GITHUB.ps1.
4. Confira a lista de ficheiros e o conteúdo local antes de digitar PUBLICAR. Qualquer outra resposta cancela. Não inclua credenciais ou dados em ficheiros de código.
5. Confira o identificador do commit confirmado pelo Git. Num clone original, sincronize a cópia de trabalho antes de outra publicação.

O programa usa uma pasta temporária nova, copia código, documentação, testes e recursos permitidos e preserva ficheiros remotos ausentes no pacote. Exclusões e renomeações exigem revisão manual no Git. A lista de extensões não deteta segredos dentro dos ficheiros. SQLite, ambientes locais e caches não são distribuídos. Se a base divergir, integre as alterações numa cópia atualizada antes de publicar. Nunca force o envio para resolver divergências.

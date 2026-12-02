# Inicialização do servidor de testes

## Windows
1. Instalar Python 3.11+ e as dependências: `cd server; python -m pip install -r requirements.txt`.
2. Na raiz do projeto, fazer duplo clique em `iniciar_servidor.bat`.
3. O script inicia o servidor em `127.0.0.1:8000`, verifica `/health` e tenta abrir Godot se o executável `godot` estiver no PATH.
4. Para encerrar o servidor iniciado pelo script, executar `parar_servidor.bat`.
5. Logs: `.trono-testes/server.log` e `.trono-testes/server.err.log`.

## Linux/macOS
Instalar Python 3.11+ e dependências. Na raiz:
```bash
chmod +x iniciar_servidor.sh parar_servidor.sh
./iniciar_servidor.sh
./parar_servidor.sh
```
O Godot só abre automaticamente se o comando `godot` estiver no PATH.

## Segurança e limitações
- Exclusivamente testes locais; autenticação obrigatória (`TRONO_REQUIRE_AUTH=1`), bind em `127.0.0.1`.
- Não expor a porta 8000 à Internet.
- O script não instala dependências automaticamente nem modifica o banco SQLite.
- Se a porta estiver ocupada, não tenta encerrar outro serviço.
- O cliente é um projeto Godot, não uma aplicação web; não se abre no navegador.
- A validação real em Windows/Godot e Linux/macOS ainda está pendente.
- Adicionar `.trono-testes/` ao `.gitignore` antes de utilizar para evitar commits de logs e PIDs.

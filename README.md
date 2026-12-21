# Portal de Chamados de Suporte

## Sobre o projeto

O Portal de Chamados de Suporte centraliza as solicitações internas. Os funcionários podem registrar problemas ou pedidos e acompanhar o andamento de cada chamado. A equipe de suporte acompanha os chamados em um quadro Kanban e atualiza o status à medida que avança no atendimento.

## Perfis de usuário

| Perfil                  | O que pode fazer                                                                                                         |
| ----------------------- | ------------------------------------------------------------------------------------------------------------------------ |
| Funcionário(`EMPLOYEE`) | Abrir chamados e consultar seus próprios chamados, incluindo os detalhes e o histórico de alterações de status.          |
| Suporte (`SUPPORT`)     | Consultar os chamados de todos os funcionários, ver seus detalhes e históricos e atualizar o status de qualquer chamado. |

Os dois perfis podem filtrar os chamados por status, categoria e prioridade e ordenar os resultados por data de criação ou prioridade.

## Categorias, prioridades e status

- **Categorias** — TI, Infraestrutura e RH.
- **Prioridades** — Baixa, Média, Alta e Urgente.
- **Status** — Aberto, Em andamento, Resolvido e Fechado.

Todo chamado começa como **Aberto**. A equipe de suporte avança o chamado na ordem **Aberto → Em andamento → Resolvido → Fechado**. O histórico registra a abertura e cada mudança de status.

## Tecnologias

- **Backend** — Python e FastAPI para a API.
- **Frontend** — React e TypeScript para a interface e Vite para desenvolvimento e build.
- **Banco de dados** — SQLite para armazenamento, SQLAlchemy para acesso aos dados e Alembic para migrações.
- **Autenticação** — JWT com PyJWT e hash de senhas com Argon2, via pwdlib.
- **Testes** — pytest para os testes automatizados do backend.

## Configuração local

Você pode executar o portal com Docker ou configurar o backend e o frontend manualmente. Para usar Docker, instale o Docker Desktop ou o Docker Engine com o plugin Docker Compose. Python e Node.js são necessários apenas na configuração manual.

### Pré-requisitos

- **Git** para clonar o repositório.
- **Python 3.12** com `pip` e `venv` para o backend. A versão usada no desenvolvimento foi a **3.12.10**.
- **Node.js 22.12 ou superior** com **npm** para o frontend. O projeto foi desenvolvido com **Node.js 22.16.0** e **npm 10.9.2**.

O backend usa o módulo `sqlite3` incluído no Python, então o SQLite dispensa uma instalação separada.

### Clonar o repositório

Use os comandos abaixo para clonar o repositório e entrar na pasta do projeto.

```powershell
git clone https://github.com/planattife/support-ticket-portal.git
cd support-ticket-portal
```

### Executar com Docker

Execute os comandos na raiz do repositório. Na primeira vez, copie o arquivo de exemplo para `backend/.env`. Se o arquivo já existir, mantenha os valores que você configurou.

**PowerShell (Windows)**

```powershell
Copy-Item backend/.env.example backend/.env
```

**Bash (Linux ou macOS)**

```bash
cp backend/.env.example backend/.env
```

Se ainda precisar de um valor para `JWT_SECRET`, gere um segredo com o comando abaixo, que funciona nos dois terminais. Cole o resultado em `backend/.env` e defina também `DEMO_PASSWORD` para as contas de demonstração.

```bash
docker run --rm python:3.12-slim python -c "import secrets; print(secrets.token_hex(32))"
```

Use os mesmos comandos no PowerShell ou no Bash para subir os serviços e, se quiser usar as contas de demonstração, popular o banco.

```bash
docker compose up --build --wait
docker compose exec backend python -m app.users.seed
docker compose exec backend python -m app.tickets.seed
```

O Compose constrói as imagens com as dependências e o backend aplica as migrações antes de iniciar a API. Abra o [portal](http://localhost:8080/login) e entre com uma conta criada pelo seed. O Nginx serve a interface e encaminha `/api` para o backend no mesmo endereço, então pode manter o valor padrão de `FRONTEND_ORIGIN` e dispensar o `frontend/.env` nesta configuração.

Se a porta `8080` estiver ocupada, defina `PORTAL_PORT` com outra porta antes de subir os serviços e use essa porta para abrir o portal.

O SQLite do Docker fica em um volume próprio, separado do banco usado na execução manual. O comando abaixo para os contêineres e mantém os dados para a próxima execução.

```bash
docker compose down
```

### Backend

Execute os comandos a partir da raiz do repositório. Depois de entrar em `backend`, mantenha essa pasta como diretório de trabalho para que a aplicação encontre o `.env` e abra o arquivo SQLite correto.

#### Ambiente virtual e dependências

**PowerShell (Windows)**

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
.\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_hex(32))"
```

**Bash (Linux ou macOS)**

```bash
cd backend
python3.12 -m venv .venv
./.venv/bin/python -m pip install -r requirements.txt
cp .env.example .env
./.venv/bin/python -c "import secrets; print(secrets.token_hex(32))"
```

Na primeira configuração, use o comando de cópia acima para criar `backend/.env`. Se você já tiver esse arquivo, edite-o diretamente para preservar os valores existentes.

| Variável          | Valor para o ambiente local                                                                                                                                               |
| ----------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `JWT_SECRET`      | Cole o segredo aleatório gerado pelo último comando. Ele é usado para assinar os tokens JWT.                                                                              |
| `DEMO_PASSWORD`   | Escolha uma senha para as contas de demonstração.                                                                                                                         |
| `FRONTEND_ORIGIN` | Mantenha `http://localhost:5173` se usar o endereço padrão do frontend. O valor deve corresponder à origem aberta no navegador para que o CORS permita as chamadas à API. |

#### Migrações

O Alembic cria ou atualiza as tabelas no arquivo `backend/support_ticket_portal.db`. Aplique as migrações antes de executar os seeds.

**PowerShell**

```powershell
.\.venv\Scripts\python.exe -m alembic upgrade head
```

**Bash**

```bash
./.venv/bin/python -m alembic upgrade head
```

#### Seeds

Os seeds preenchem o banco local com contas e chamados de demonstração. Execute primeiro o seed de usuários, depois o de chamados.

**PowerShell**

```powershell
.\.venv\Scripts\python.exe -m app.users.seed
.\.venv\Scripts\python.exe -m app.tickets.seed
```

**Bash**

```bash
./.venv/bin/python -m app.users.seed
./.venv/bin/python -m app.tickets.seed
```

| Usuário           | Perfil                   |
| ----------------- | ------------------------ |
| `demo_employee`   | Funcionário (`EMPLOYEE`) |
| `demo_employee02` | Funcionário (`EMPLOYEE`) |
| `demo_support`    | Suporte (`SUPPORT`)      |

As três contas usam a senha configurada em `DEMO_PASSWORD` no momento da criação. O seed de chamados cria `TicketExample01` a `TicketExample10` para o usuário de ID `1`, que é `demo_employee` em um banco novo. Os chamados têm descrições, categorias e prioridades variadas e começam como **Aberto**, com uma entrada inicial no histórico. O seed exige que o usuário de ID `1` exista.

Você pode executar os seeds novamente. Eles pulam as contas e os chamados que já existem. Alterar `DEMO_PASSWORD` e executar o seed novamente não redefine as senhas das contas já criadas.

#### Iniciar a API

**PowerShell**

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

**Bash**

```bash
./.venv/bin/python -m uvicorn app.main:app --reload
```

A API fica disponível em `http://127.0.0.1:8000`. Use a [documentação interativa](http://127.0.0.1:8000/docs) para explorar os endpoints ou consulte [`GET /api/health`](http://127.0.0.1:8000/api/health) para verificar se a API está respondendo.

#### Executar os testes

**PowerShell**

```powershell
.\.venv\Scripts\python.exe -m pytest
```

**Bash**

```bash
./.venv/bin/python -m pytest
```

### Frontend

Com a API em execução, abra outro terminal na raiz do repositório.

#### Instalar as dependências e configurar a API

**PowerShell (Windows)**

```powershell
cd frontend
npm.cmd ci
Copy-Item .env.example .env
```

**Bash (Linux ou macOS)**

```bash
cd frontend
npm ci
cp .env.example .env
```

Copie o arquivo .env de exemplo apenas na primeira configuração. Se `frontend/.env` já existir, edite-o diretamente. A variável `VITE_API_URL` aponta para o endereço base da API. Para a configuração local padrão, use o valor abaixo.

```dotenv
VITE_API_URL=http://127.0.0.1:8000
```

#### Iniciar o frontend

Execute o comando dentro de `frontend`.

**PowerShell**

```powershell
npm.cmd run dev
```

**Bash**

```bash
npm run dev
```

Abra a [página de login](http://localhost:5173/login) e entre com uma das contas criadas pelo seed de usuários. Se abrir o frontend em outro endereço ou porta, ajuste `FRONTEND_ORIGIN` no `backend/.env` para corresponder ao endereço usado no navegador. Reinicie o servidor correspondente depois de alterar um arquivo `.env`.

## Decisões técnicas

### Backend e persistência

- **Python e FastAPI.** O FastAPI foi uma escolha pessoal entre os frameworks disponíveis para este projeto.
- **Organização por funcionalidade.** O backend agrupa o código em módulos como `auth`, `users` e `tickets`, com a configuração compartilhada em `core`. Para um projeto pequeno, manter essas responsabilidades em uma única aplicação facilita encontrar o código de cada funcionalidade e executar o sistema localmente. O custo é passar por mais de um arquivo ao acompanhar o fluxo de um endpoint.
- **SQLite.** Os dados ficam no arquivo local `support_ticket_portal.db`. Isso elimina a dependência de um servidor de banco de dados externo e simplifica a configuração e a execução do projeto. O SQLite executa uma gravação por vez, o que é suficiente para o volume esperado de chamados e de alterações simultâneas neste projeto, em projetos maiores com maior escalabilidade pode ser um problema.

### Frontend

- **Vite.** Foi escolhido para simplificar a configuração de projetos frontend, ele oferece inicialização rápida, atualização instantânea do código durante o desenvolvimento e builds otimizados para produção.

#### Uma requisição por coluna do Kanban

Cada coluna do quadro de suporte consulta `GET /api/tickets` com seu próprio filtro de status. Assim, cada coluna tem sua própria paginação. Ao clicar em **Load more**, o frontend busca apenas a próxima página daquela coluna. Na abertura do quadro, as quatro requisições são feitas em paralelo. Se um status for selecionado no filtro, apenas a coluna correspondente é consultada.

- **Comparação com uma lista única.** Buscar todos os chamados de uma vez facilita agrupá-los no frontend, mas aumenta a quantidade de dados transferidos conforme a lista cresce. Uma lista com paginação global limita o volume, mas uma página pode ficar concentrada em um único status e deixar outras colunas vazias mesmo quando há chamados nessas etapas.
- **Comparação com um endpoint agrupado.** Um endpoint dedicado ao Kanban poderia retornar a primeira página de todas as colunas em uma única resposta. Para manter a paginação independente, a API teria de devolver os itens e o total de cada coluna e definir como carregar as páginas seguintes. A abordagem atual reaproveita o endpoint de listagem que já atende a tela do funcionário.
- **Custo da abordagem.** A abertura do quadro faz até quatro requisições, cada uma com autenticação, consulta e contagem. O carregamento inicial aguarda todas as respostas, então uma coluna mais lenta ou com falha pode atrasar ou impedir a exibição inicial do quadro. Em contrapartida, as chamadas começam em paralelo e já trazem uma página de cada status.

### Autenticação e autorização

- **Argon2id para senhas.** O backend usa `pwdlib` para gerar e verificar hashes com Argon2id, recomendado pela OWASP para armazenar senhas. O algoritmo exige mais memória e processamento por tentativa, o que dificulta a adivinhação de senhas caso alguém obtenha uma cópia do banco. Esse custo também se aplica à verificação durante o login. [OWASP Password Storage Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html#argon2id)
- **JWT para identificar o usuário e banco para consultar o perfil.** O PyJWT assina tokens que identificam o usuário e expiram em 30 minutos. A OWASP alerta que informações gravadas em um JWT podem ficar desatualizadas antes de ele expirar. Se um perfil mudar nesse intervalo, a próxima requisição já usará as novas permissões. Cada requisição autenticada consulta o banco para carregar o usuário, e essa mesma consulta já traz o perfil atual. [OWASP REST Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/REST_Security_Cheat_Sheet.html#jwt)

## O que eu melhoraria com mais tempo

- **Refresh Token.** Criaria um endpoint de renovação de acesso que usa um refresh token para emitir um novo token. Assim, o usuário poderia continuar usando o portal após os 30 minutos de validade do token de acesso sem precisar fazer login novamente.
- **Arrastar e soltar no Kanban.** Permitiria que o suporte arrastasse os tickets entre as colunas para atualizar o status. A movimentação usaria o endpoint de atualizacão e seguiria a ordem do fluxo de atendimento.
- **Carregamento independente das colunas do Kanban.** Exibiria cada coluna assim que sua resposta chegasse. Se uma requisição falhasse, o usuário poderia tentar carregar novamente apenas aquela coluna enquanto as demais continuariam disponíveis.
- **Testes de ponta a ponta.** Automatizaria o fluxo em que um funcionário abre um chamado e a equipe de suporte avança seu status. O teste verificaria as permissões dos dois perfis e se a mudança aparece no histórico do chamado.

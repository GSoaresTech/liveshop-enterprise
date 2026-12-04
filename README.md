# LiveShop B2B

Plataforma de live commerce da LiveShop Turbo para o mercado B2B. A indústria apresenta os produtos em combos numa transmissão ao vivo, e o varejista assiste, monta o carrinho e registra o interesse de compra, que o representante da indústria leva adiante.

O projeto reescreve o LiveShop Enterprise original ([`GSoaresTech/liveshop-enterprise-v1`](https://github.com/GSoaresTech/liveshop-enterprise-v1)) com API e banco próprios, sem o Supabase. As mudanças em relação ao original estão em [`docs/notes.md`](docs/notes.md).

O repositório deste projeto é o [`GSoaresTech/liveshop-enterprise`](https://github.com/GSoaresTech/liveshop-enterprise): conta `GSoaresTech`, repositório `liveshop-enterprise`. Como a mudança chega à `main` está em [`docs/fluxo-de-git.md`](docs/fluxo-de-git.md).

**Estado atual:** fundação do projeto. O repositório contém a documentação do produto e da stack, a estrutura base da API (`apps/api`) e da web (`apps/web`), cada uma com a sua verificação automática, e o ambiente local com Docker Compose (`compose.yaml`). Ainda não há código de produto. As histórias abertas estão em [`docs/backlog.md`](docs/backlog.md).

## Documentos

Todo documento do repositório está nesta lista. Quem cria um documento acrescenta a linha aqui.

| Documento | Para que serve |
| --- | --- |
| [`docs/backlog.md`](docs/backlog.md) | As regras de escrita de história e de ClickUp, as pendências com terceiros, as decisões em aberto, os defeitos e os épicos |
| [`docs/registro-de-codigos-de-historia.md`](docs/registro-de-codigos-de-historia.md) | Todo código de história já usado, com o estado de cada um, para nenhum código ser reaproveitado |
| [`docs/adr/README.md`](docs/adr/README.md) | Quando uma decisão vira registro de decisão (ADR) e em que formato |
| [`docs/stack.md`](docs/stack.md) | Os requisitos que guiam a stack, com valor e origem, a escolha de cada camada com a justificativa, as respostas de P12 a P15 e o que fica fora desta versão |
| [`docs/inventario-do-sistema-original.md`](docs/inventario-do-sistema-original.md) | As funções do LiveShop Enterprise original, cada uma com a decisão de manter, mudar ou retirar aprovada pelo Tech Lead em 27/11/2026, as respostas de P1 a P4 (26/11/2026) e o que foi feito só para a campanha Appel Home |
| [`CLAUDE.md`](CLAUDE.md) | O objetivo, as pessoas, o escopo, as regras inegociáveis do domínio, os dados pessoais gravados e o vocabulário do produto, aprovados pelo Tech Lead em 01/12/2026 e atualizados com as decisões do modelo de domínio (`docs/modelo-de-dominio.md`) |
| [`docs/fluxo-de-git.md`](docs/fluxo-de-git.md) | Como a mudança chega à `main`: branch, commit, PR, merge por rebase, proteção da `main` e autoria |
| [`docs/diretrizes-de-desenvolvimento.md`](docs/diretrizes-de-desenvolvimento.md) | A regra de escrita e de nomes e a tabela com o que o teste de cada regra inegociável prova |
| [`docs/modelo-de-dominio.md`](docs/modelo-de-dominio.md) | As entidades, as relações com a quantidade de cada lado, os estados de live, carrinho, pedido e comentário, a definição de carrinho abandonado e as decisões em aberto do modelo |
| [`docs/notes.md`](docs/notes.md) | O objetivo do projeto, a stack pedida e as mudanças em relação ao LiveShop Enterprise original |
| [`docs/Enterprise B2B-.pdf`](docs/Enterprise%20B2B-.pdf) | O documento de regras de negócio recebido. Só as seções 1 a 3 têm conteúdo |

Os documentos seguintes são criados pelas histórias do É1: `docs/integracoes/panda-video.md` (E1-05).

## Ambiente local com Docker Compose

O `compose.yaml` da raiz sobe o PostgreSQL, a API e a web com o mesmo comando em qualquer máquina do time. O que ele sobe:

| Serviço | O que é | Porta na máquina |
| --- | --- | --- |
| `postgres` | PostgreSQL 18, imagem `postgres:18.7`, com verificação de saúde. Os dados ficam no volume `postgres-data` | `5432` |
| `migrate` | Tarefa de uma execução só, com a imagem da API: roda `alembic upgrade head` e termina | nenhuma |
| `api` | A API, com a imagem de `apps/api/Dockerfile`. Só sobe depois de o banco ficar saudável e de o `migrate` terminar com sucesso | `8000` |
| `web` | A web, com a imagem de `apps/web/Dockerfile`, gerada com `output: "standalone"` | `3000` |

As imagens são de produção: o código não é montado e não há recarga ao editar. Não há Redis nem processo de trabalho no compose, porque o processo de trabalho ainda não tem código. As duas imagens instalam pelo arquivo de trava congelado, rodam com um usuário sem privilégio de administrador e têm verificação de saúde própria. As portas só abrem em `127.0.0.1`.

**O que precisa estar instalado:** o Docker com o Compose v2 (`docker compose`). Para rodar a API e o teste fora do contêiner, o [`uv`](https://docs.astral.sh/uv/). Para a web fora do contêiner, o Node e o `pnpm` (ver a seção Web).

**Como subir:**

```bash
cp .env.example .env            # só na primeira vez; o .env não é versionado
docker compose up -d --wait --build   # reconstrói as imagens, sobe os três serviços e espera ficarem saudáveis
docker compose ps               # postgres, api e web saudáveis
curl -s localhost:8000/health   # {"status":"ok"}
```

O `--build` faz o Compose reconstruir a imagem depois que o código ou um Dockerfile muda. Sem ele, o Compose reaproveita a imagem que já existe. A web abre em <http://localhost:3000>. Para ver os logs: `docker compose logs -f api`.

**Como derrubar:**

```bash
docker compose down        # derruba os contêineres e mantém o banco
docker compose down -v     # derruba tudo e apaga o volume do banco
```

**Como rodar o teste com banco:** o teste de `apps/api/tests/test_database.py` usa o `core/database.py` e a `DATABASE_URL`, confere que o banco responde e que a tabela `alembic_version` guarda a última revisão de `apps/api/migrations`. Ele sempre exige o banco e falha, com a mensagem do que fazer, quando o banco está parado. Ele leva o marcador `database`.

```bash
docker compose up -d --wait postgres          # só o banco
cd apps/api
uv run alembic upgrade head                   # aplica as migrations no banco da máquina
uv run pytest                                 # todos os testes, inclusive o do banco
uv run pytest -m "not database"               # só os que não precisam de banco
```

**Como desenvolver com recarga:** o compose não recarrega. Suba só o banco (`docker compose up -d --wait postgres`) e rode a API e a web na máquina: `uv run fastapi dev main.py` em `apps/api` e `pnpm exec next dev` em `apps/web`. A API lê a `DATABASE_URL` do `.env` da raiz.

**O `.env`:** o `.env.example` da raiz lista todas as variáveis que o compose e os serviços leem. A senha de exemplo (`liveshop_local`) é só da máquina de quem desenvolve, porque a porta do banco só abre em `127.0.0.1`. Nunca grave uma credencial real nesse arquivo nem no `.env.example`, e use na senha só caracteres que cabem numa URL.

**Versões:** o Python vem de `apps/api/.python-version`, que o `uv` instala sozinho no Dockerfile da API. O Node vem de `apps/web/.nvmrc`, baixado de nodejs.org e conferido pelo `SHASUMS256.txt`, e o `pnpm` vem do campo `packageManager`. O número de nenhum deles se repete no Dockerfile nem no compose. Só a versão do `uv` (`0.13.10`) aparece em dois lugares, no `api.yml` e em `apps/api/Dockerfile`, e muda nos dois juntos.

## API (`apps/api`)

Requer o [`uv`](https://docs.astral.sh/uv/). O `uv` lê o Python 3.13 de `apps/api/.python-version` e baixa essa versão se ela não estiver instalada. Todos os comandos rodam de dentro de `apps/api`.

```bash
cd apps/api
```

A `DATABASE_URL`, no formato `postgresql+asyncpg://...`, vem do `.env` da raiz (ver o ambiente local acima).

| Para quê | Comando |
| --- | --- |
| Instalar as dependências do `uv.lock` | `uv sync --frozen` |
| Conferir se o `uv.lock` está em dia com o `pyproject.toml` | `uv lock --check` |
| Rodar a API | `uv run fastapi dev main.py` |
| Testar (o teste com banco exige o PostgreSQL do compose) | `uv run pytest` |
| Testar só o que não precisa de banco | `uv run pytest -m "not database"` |
| Lint | `uv run ruff check .` |
| Formatação | `uv run ruff format --check .` |
| Tipos | `uv run mypy .` |
| Build (importa o app e gera o esquema OpenAPI) | `uv run python -c "from main import app; app.openapi()"` |
| Aplicar as migrations | `uv run alembic upgrade head` |

A verificação automática (`.github/workflows/api.yml`) roda em todo PR e em todo push na `main`, de dentro de `apps/api`: `uv lock --check`, `uv sync --frozen`, lint, formatação, tipos, o PostgreSQL do `compose.yaml` (`docker compose up -d --wait postgres`, com o `.env` copiado do `.env.example`), as migrations, teste e build, nessa ordem. O teste com banco roda, então, contra o mesmo PostgreSQL do ambiente local. O job se chama `api-checks` e é verificação obrigatória na proteção da `main` desde 03/12/2026. O Python vem de `apps/api/.python-version` e as dependências vêm do `uv.lock` congelado. As dependências diretas ficam em versão exata (`==`) no `pyproject.toml`.

O `.env` não é versionado. O `alembic.ini` não tem URL: o Alembic e a API leem `DATABASE_URL` pelo mesmo `core/settings.py`.

## Web (`apps/web`)

Requer o Node na versão do `apps/web/.nvmrc` e o [`pnpm`](https://pnpm.io/). Um gerenciador de versões que lê esse arquivo instala a versão certa (`fnm use` ou `nvm use`, de dentro de `apps/web`). O `pnpm` troca sozinho para a versão do campo `packageManager` do `package.json`. Todos os comandos rodam de dentro de `apps/web`.

```bash
cd apps/web
```

| Para quê | Comando |
| --- | --- |
| Instalar as dependências do `pnpm-lock.yaml` | `pnpm install --frozen-lockfile` |
| Rodar a web | `pnpm exec next dev` |
| Testar | `pnpm test` |
| Lint | `pnpm lint` |
| Tipos | `pnpm typecheck` |
| Build | `pnpm build` |

A verificação automática (`.github/workflows/web.yml`) roda em todo PR e em todo push na `main`, de dentro de `apps/web`: `pnpm install --frozen-lockfile`, lint, tipos, teste e build, nessa ordem. O job se chama `web-checks` e é verificação obrigatória na proteção da `main` desde 03/12/2026. O Node vem de `apps/web/.nvmrc`, o `pnpm` vem do `packageManager` e as dependências vêm do `pnpm-lock.yaml` congelado. As dependências diretas ficam em versão exata, sem `^` nem `~`, no `package.json`.

## Pastas que não são versionadas

| Pasta | Para que serve |
| --- | --- |
| `local/` | Rascunhos e propostas de trabalho de cada pessoa |
| `reports/` | Arquivos gerados para uso único, como o CSV de importação do ClickUp, apagados depois do uso |

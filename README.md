# LiveShop B2B

Plataforma de live commerce da LiveShop Turbo para o mercado B2B. A indústria apresenta os produtos em combos numa transmissão ao vivo, e o varejista assiste, monta o carrinho e registra o interesse de compra, que o representante da indústria leva adiante.

O projeto reescreve o LiveShop Enterprise original ([`GSoaresTech/liveshop-enterprise-v1`](https://github.com/GSoaresTech/liveshop-enterprise-v1)) com API e banco próprios, sem o Supabase. As mudanças em relação ao original estão em [`docs/notes.md`](docs/notes.md).

O repositório deste projeto é o [`GSoaresTech/liveshop-enterprise`](https://github.com/GSoaresTech/liveshop-enterprise): conta `GSoaresTech`, repositório `liveshop-enterprise`. Como a mudança chega à `main` está em [`docs/fluxo-de-git.md`](docs/fluxo-de-git.md).

**Estado atual:** fundação do projeto. O repositório contém a documentação do produto e da stack, e a estrutura base da API (`apps/api`) e da web (`apps/web`), cada uma com a sua verificação automática. Ainda não há código de produto. As histórias abertas estão em [`docs/backlog.md`](docs/backlog.md).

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

## API (`apps/api`)

Requer o [`uv`](https://docs.astral.sh/uv/). O `uv` lê o Python 3.13 de `apps/api/.python-version` e baixa essa versão se ela não estiver instalada. Todos os comandos rodam de dentro de `apps/api`.

```bash
cd apps/api
cp .env.example .env   # ajuste DATABASE_URL, no formato postgresql+asyncpg://...
```

| Para quê | Comando |
| --- | --- |
| Instalar as dependências do `uv.lock` | `uv sync --frozen` |
| Conferir se o `uv.lock` está em dia com o `pyproject.toml` | `uv lock --check` |
| Rodar a API | `uv run fastapi dev main.py` |
| Testar | `uv run pytest` |
| Lint | `uv run ruff check .` |
| Formatação | `uv run ruff format --check .` |
| Tipos | `uv run mypy .` |
| Build (importa o app e gera o esquema OpenAPI) | `uv run python -c "from main import app; app.openapi()"` |
| Aplicar as migrations | `uv run alembic upgrade head` |

A verificação automática (`.github/workflows/api.yml`) roda em todo PR e em todo push na `main`, de dentro de `apps/api`: `uv lock --check`, `uv sync --frozen`, lint, formatação, tipos, teste e build, nessa ordem. O job se chama `api-checks` e é verificação obrigatória na proteção da `main` desde 03/12/2026. O Python vem de `apps/api/.python-version` e as dependências vêm do `uv.lock` congelado. As dependências diretas ficam em versão exata (`==`) no `pyproject.toml`.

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

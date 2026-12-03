# Stack

> Os requisitos que guiam a escolha de cada peça do LiveShop B2B, a escolha de cada camada com a justificativa ligada a um requisito ou a uma regra do `CLAUDE.md` §3, e o que fica fora desta versão. A decisão de arquitetura que esta escolha toma está no [ADR-0001](adr/0001-api-propria-no-lugar-do-supabase.md).
>
> **Como ler a coluna Origem.** *Confirmado*: resposta ou aprovação com data. *Mesclado*: já está no código da `main`, e a linha diz o arquivo que prova. *Decisão do Pedro de 01/12/2026, confirmada pelo Tech Lead em 02/12/2026*: resposta que o Pedro deu e o Tech Lead aprovou. *Proposta aprovada pelo Pedro em 01/12/2026, confirmada pelo Tech Lead em 02/12/2026*: proposta deste documento que os dois aprovaram. *Proposta confirmada pelo Tech Lead em 02/12/2026*: proposta deste documento que o Tech Lead aprovou. *Decisão do Pedro de 02/12/2026, confirmada pelo Tech Lead em 02/12/2026*: o acesso do varejista é de uma live só, que `docs/modelo-de-dominio.md` descreve. *Decisão do Pedro de 02/12/2026, confirmada pelo Tech Lead em 03/12/2026*: o varejista entra com o CNPJ no painel da empresa varejista (a tela, em inglês *dashboard*, que a empresa vê ao entrar com o CNPJ), e a API cria o acesso quando ele abre uma live. O painel também mostra e edita os carrinhos da empresa e atualiza o contato dela, e o token dele vale 24 horas, sem renovação (`docs/modelo-de-dominio.md`, seção "O painel da empresa varejista e a criação do acesso", e §2.2 deste documento). *A medir*: número ou limite que ninguém mediu, com a história ou o teste que o mede dito no texto. O Tech Lead aprovou o ADR-0001 em 02/12/2026, e o status dele é "Vigente".

## 1. Requisitos que guiam as escolhas

Nenhum documento do repositório nem o original dá o valor real de lives simultâneas, de espectadores por live e do tempo de entrega do comentário. Os valores abaixo são **valores de partida**, escolhidos para dimensionar a stack, e o Tech Lead os troca por números reais quando houver. A troca de um valor reabre só a linha da §2 que depende dele.

### 1.1 Carga e tempo

| # | Requisito | Valor | Origem |
| --- | --- | --- | --- |
| 1 | Lives ao mesmo tempo | 4 | Proposta aprovada pelo Pedro em 01/12/2026, confirmada pelo Tech Lead em 02/12/2026. A resposta da P10 (26/11/2026) diz que são várias lives ao mesmo tempo, de indústrias diferentes, sem dizer quantas. O original tem uma live por vez |
| 2 | Espectadores por live | De 1.000 a 2.000. Dimensiona-se por 2.000 | Proposta aprovada pelo Pedro em 01/12/2026, confirmada pelo Tech Lead em 02/12/2026. O maior número do original é 1.199 varejistas vinculados à live de 15/09/2026 (`docs/inventario-do-sistema-original.md`, seção "Perguntas que o código do original não resolve"). É número de vinculados, e não de presentes ao mesmo tempo |
| 3 | Conexões abertas ao mesmo tempo | 8.000 (4 lives × 2.000 espectadores) | Derivado dos requisitos 1 e 2. Cada espectador tem um acesso e uma conexão, e o acesso é de uma live só (decisão do Pedro de 02/12/2026, confirmada pelo Tech Lead em 02/12/2026). A empresa em duas lives ao mesmo tempo usa dois acessos e duas conexões, uma em cada live, e por isso o número não muda. O painel da empresa não abre conexão: usa chamada comum |
| 4 | Tempo de entrega do comentário | Até 2 segundos no percentil 95, contados do momento em que a API recebe o comentário até a chegada ao navegador de outro espectador da mesma live. Percentil 95 é o tempo que 95 de cada 100 comentários não ultrapassam | Proposta aprovada pelo Pedro em 01/12/2026, confirmada pelo Tech Lead em 02/12/2026. Não existe comentário no original, e o número é proposto |
| 5 | Comentários por minuto por live | 100 (cerca de 1,7 por segundo) | Proposta aprovada pelo Pedro em 01/12/2026, confirmada pelo Tech Lead em 02/12/2026. O `livequevende-ecommerce` dimensiona por 1.000 por minuto, outro produto, e o mesmo cálculo daria 10 vezes mais tráfego |
| 6 | Tráfego de saída por live com 2.000 espectadores | Cerca de 1 MB por segundo de comentários (100 por minuto ÷ 60 × 300 bytes por comentário × 2.000 conexões). Com 4 lives, cerca de 4 MB por segundo | Derivado dos requisitos 2 e 5. Os 300 bytes por comentário são proposta confirmada pelo Tech Lead em 02/12/2026, com os requisitos |
| 7 | Gravações de presença por segundo | 320 (8.000 conexões ÷ um sinal a cada 25 segundos) | Derivado do requisito 3 e do sinal a cada 25 segundos que o original usa (ADR 0009 do original). O intervalo do sinal é decidido na história da presença (ADR-0001, Consequências) |
| 8 | Início automático da live (R22) e fechamento da presença (R25) | Até 10 segundos depois do horário ou da última presença | Proposta confirmada pelo Tech Lead em 02/12/2026. O original atrasa até 60 segundos (ADR 0002 e ADR 0009 do original) |
| 9 | Mudança na vitrine chegando ao varejista (a vitrine é a lista de combos ao lado do player) | Com o aviso de versão, o alvo é o do requisito 4. Se o aviso falhar, no máximo 3 minutos | A releitura a cada 3 minutos: proposta aprovada pelo Pedro em 01/12/2026, confirmada pelo Tech Lead em 02/12/2026 (vem do ADR 0027 do original). O alvo do aviso: proposta confirmada pelo Tech Lead em 02/12/2026 |

### 1.2 Regras do `CLAUDE.md` §3 que limitam a escolha

| Regra | O que ela obriga na stack |
| --- | --- |
| R07 | A identidade e o tipo de pessoa vêm só do JWT (*JSON Web Token*, o token assinado que a API emite). Toda consulta e gravação recebe a identidade do JWT. No varejista, a live vem do acesso que o JWT identifica, porque cada acesso é de uma live só (decisão do Pedro de 02/12/2026, confirmada pelo Tech Lead em 02/12/2026). Duas famílias de rota recebem um recurso que o varejista escolhe, e nenhuma recebe a identidade. A que abre uma live, a partir do painel ou do endereço dela: ali a live é a escolha, e a API confere a inscrição da empresa e o estado da live antes de criar o acesso. E as do painel que leem ou editam um carrinho: o carrinho vem na chamada, e a API confere que ele pertence à empresa do token do painel (§2.2). O recurso escolhido não é quem chama nem o tipo de pessoa, que continuam vindo só do JWT. Todas as outras rotas do varejista leem a live do JWT |
| R09, R10, R34 | O isolamento por indústria e por varejista é feito em um lugar só, que a escolha da stack precisa nomear (ADR-0001, Decisão 1) |
| R12, R32 | A restrição também vale no banco, sem passar pela API. O banco precisa de chave estrangeira composta e de gatilho (regra que o PostgreSQL aplica a cada gravação) |
| R19 | A gravação em mais de uma tabela é uma transação do banco |
| R22, R25, R17 | Tarefas que rodam sozinhas, sem `pg_cron` (o agendador que roda dentro do PostgreSQL e que o original usa): iniciar a live, fechar a presença e marcar o carrinho abandonado |
| R26, R10 | O comentário anônimo não leva o autor aos outros varejistas, e a presença chega ao varejista só como número. O tempo real não pode vazar nenhum dos dois |
| R28 | A notificação nunca sai dentro da chamada que a originou, e a mesma chave de envio nunca envia duas vezes |
| R31 | A senha é gravada só como hash, e dado pessoal nunca entra em log |

## 2. A stack

| Camada | Escolha | Justificativa | Origem |
| --- | --- | --- | --- |
| Web | Next.js, React, TypeScript e Tailwind CSS. Node.js 26.14.0 (versão de suporte longo), gravada só em `apps/web/.nvmrc` pela E1-07. Gerenciador de pacotes pnpm, com `packageManager` no `package.json` e instalação pelo arquivo de trava congelado. Imagem com `output: standalone` | O Next.js serve a página do link de exibição com o cabeçalho `X-Robots-Tag: noindex` (R24) no mesmo lugar da API. O Node 26.14.0 é a versão de suporte longo mais recente e estável na página de versões do Node.js, conferida em 02/12/2026. A versão do Next.js e as demais ficam para a E1-07 conferir e gravar exatas | Next.js, React, TypeScript e Tailwind: `docs/notes.md`. Node, pnpm e `standalone`: proposta aprovada pelo Pedro em 01/12/2026, confirmada pelo Tech Lead em 02/12/2026 |
| API | Python 3.13 (`apps/api/.python-version`). `uv` como gerenciador de pacotes e de versão do Python. FastAPI 0.165.0. SQLAlchemy 2.1.9 assíncrono, com o driver asyncpg 0.32.0. Alembic 1.20.1 para as migrations. pydantic-settings 2.16.3 para a configuração. Verificação com ruff 0.17.6, mypy 2.4.1 no modo estrito e pytest 9.2.0 com pytest-asyncio 1.5.0. Dependências diretas em versão exata (`==`) no `pyproject.toml` | O FastAPI e o SQLAlchemy assíncrono mantêm uma conexão de leitura aberta por espectador sem uma linha de execução por conexão (requisitos 3 e 6). O Alembic versiona o banco (R12, R32). As versões exatas e o arquivo de trava dão a mesma instalação em toda máquina | Mesclado na `main` (PR #7). Conferência com `apps/api/pyproject.toml`, `apps/api/.python-version` e `.github/workflows/api.yml` na §2.1 |
| Banco | PostgreSQL no Amazon RDS (o serviço de PostgreSQL gerenciado da AWS), na região de São Paulo. A versão maior é fixada na E1-08 | R12 e R32 exigem chave estrangeira composta e gatilho no banco. R19 exige transação. O `LISTEN` e o `NOTIFY` (aviso entre processos que o PostgreSQL traz) e o `FOR UPDATE SKIP LOCKED` (cada linha vai a um só leitor) existem em toda versão em suporte, então a escolha da versão não muda o ADR-0001 | PostgreSQL: confirmado em 27/11/2026 (inventário aprovado pelo Tech Lead). RDS e São Paulo: proposta confirmada pelo Tech Lead em 02/12/2026 (`docs/notes.md` cita o RDS) |
| Cache e fila | Sem Redis nesta versão. A fila do motor de notificação é uma tabela do PostgreSQL, lida por um processo de trabalho com `FOR UPDATE SKIP LOCKED`. O aviso de comentário e de vitrine entre as instâncias da API vai por `LISTEN` e `NOTIFY` | Com o Redis fora, o estado fica em um lugar só. A notificação é gravada na mesma transação da chamada que a originou (R19, R28), o que uma fila fora do banco não garante. O carrinho salvo é gravado no banco (R15), e por isso não precisa de cache | Sem Redis: resposta P15 (§3). Fila e aviso no PostgreSQL: proposta aprovada pelo Pedro em 01/12/2026, confirmada pelo Tech Lead em 02/12/2026 |
| Tarefas periódicas | Um processo de trabalho (mesma imagem da API, segundo serviço no Fargate, sempre ligado), com agendador interno que roda a cada 10 segundos e uma trava por `pg_try_advisory_lock` (trava do PostgreSQL que só um processo ganha), para duas réplicas nunca rodarem a mesma tarefa | R22, R25 e R17 precisam rodar sozinhas, no intervalo do requisito 8, que o EventBridge Scheduler (intervalo mínimo de 1 minuto) não atende. O processo separado isola o envio da carga do tempo real (requisitos 3 e 6). O custo está no ADR-0001, Decisão 3 | Proposta aprovada pelo Pedro em 01/12/2026, confirmada pelo Tech Lead em 02/12/2026 |
| Tempo real | SSE (*server-sent events*: o servidor empurra eventos numa conexão HTTP aberta pelo navegador). Uma conexão é de um acesso e, por ele, de uma live só. O painel da empresa não abre conexão. Janelas de até 500 ms por live. Vitrine por aviso de versão, com releitura a cada 3 minutos | Atende o requisito 4 sem consulta periódica (ADR-0001, Decisão 2) | Proposta aprovada pelo Pedro em 01/12/2026, confirmada pelo Tech Lead em 02/12/2026. A conexão de um acesso, de uma live só: decisão do Pedro de 02/12/2026, confirmada pelo Tech Lead em 02/12/2026 |
| Autenticação | E-mail e senha, com JWT emitido pela API. PyJWT para o token e `pwdlib` com Argon2id para o hash da senha. Token de acesso de 15 minutos e token de renovação opaco de 7 dias, guardado como hash e revogado no logout. O varejista tem dois tokens, um para cada momento da entrada com o CNPJ. O token do painel identifica só a empresa e serve para listar e abrir as lives dela, ver e editar os carrinhos da empresa e atualizar o contato. Vale 24 horas, sem renovação (§2.2). Ao abrir uma live, a API cria o acesso e emite o token do acesso, que vale 24 horas, sem renovação, e leva o código do acesso e a live dele (R07): o token de um acesso não abre outra live. O estado do usuário (bloqueado e excluído) é consultado a cada chamada. O JWT fica em cookie `HttpOnly`, `Secure` e `SameSite=Lax`, com web e API no mesmo site, e as rotas que gravam têm proteção contra CSRF (envio de formulário forjado por outro site) | R04 e R05 (e-mail e senha, convite). R08 (o bloqueio vale na hora, mesmo com um token de 15 minutos ainda válido). R31 (senha só como hash). O `EventSource` do navegador não envia o cabeçalho `Authorization`, só cookie, o que exige o cookie. A mesma pessoa pode abrir as lives A, B e C ao mesmo tempo no mesmo navegador, e o token de um acesso não pode substituir o de outro: o desenho dos cookies é da história da autenticação | E-mail e senha, JWT da API, convite do Admin: resposta P12 (§3). Bibliotecas, prazos e cookie: proposta aprovada pelo Pedro em 01/12/2026, confirmada pelo Tech Lead em 02/12/2026. A live no token do varejista: decisão do Pedro de 02/12/2026, confirmada pelo Tech Lead em 02/12/2026. O token do painel, a duração de 24 horas sem renovação e a criação do acesso ao abrir a live: decisão do Pedro de 02/12/2026, confirmada pelo Tech Lead em 03/12/2026 (§2.2) |
| Arquivos | Amazon S3 (armazenamento de arquivos da AWS), em bucket privado. A API emite uma URL pré-assinada (endereço temporário de envio) só depois de validar tipo e tamanho (banner de 5 MB). A leitura é pelo CloudFront (rede de distribuição de conteúdo da AWS), por chave com identificador aleatório | O original grava banner de live e imagem de combo no Supabase Storage (linha 13.6 do inventário), que sai com o Supabase. A imagem não é dado restrito e já aparece no link de exibição aberto (R24). O identificador aleatório impede listar as imagens de outra indústria (R09) | Proposta aprovada pelo Pedro em 01/12/2026, confirmada pelo Tech Lead em 02/12/2026 (`docs/notes.md` cita o S3) |
| E-mail | Resend, atrás de um adaptador do motor de notificação (a peça que isola o provedor, de modo que trocar o provedor só muda o adaptador e o tratamento do retorno de entrega) | R28: o e-mail sai pelo motor de notificação, e não dentro da chamada que o originou, e a chave de envio é única. O adaptador mantém essa regra igual se o provedor mudar. O provedor é o Resend porque o original já o usa e pelo prazo e pela facilidade. O Amazon SES fica como troca possível (§3) | Decisão do Pedro de 01/12/2026, confirmada pelo Tech Lead em 02/12/2026 (resposta da P13) |
| WhatsApp | Unnichat, atrás do mesmo adaptador do motor de notificação. A entrega é conferida por consulta periódica, porque o original registra que a Unnichat não avisa a entrega (ADR 0024 do original) | R28: a mensagem sai pelo motor, e a chave de envio é única. A conferência periódica é uma das tarefas do processo de trabalho | Confirmado em 27/11/2026 (linhas 9.3 e 9.9 do inventário aprovado pelo Tech Lead) |
| Player | Panda Video, com uma conta só, da LiveShop Turbo | O requisito 1 pede várias lives ao mesmo tempo. O teste da API do Panda Video é a E1-05, e o resultado entra no ADR-0001 por emenda de status ou por ADR novo | Resposta P10 (26/11/2026). A criação da live pela API depende da E1-05 |
| Hospedagem e infraestrutura | AWS, na região de São Paulo, com Amazon ECS no Fargate (serviço da AWS que roda contêineres sem gerenciar servidor), descrita em Terraform (ferramenta que descreve a infraestrutura em arquivos). Três serviços, cada um com a própria imagem: a API, o processo de trabalho e a web | O Terraform deixa homologação e produção saírem dos mesmos arquivos, sem nada criado à mão. Serviços separados escalam em separado: as conexões abertas (requisito 3) pesam na API, e o envio pesa no processo de trabalho | Resposta P14 (§3): Fargate descrito em Terraform, igual ao `livequevende-ecommerce`. Os três serviços: proposta aprovada pelo Pedro em 01/12/2026, confirmada pelo Tech Lead em 02/12/2026 |
| Verificação automática | GitHub Actions. Os jobs `api-checks` e `web-checks` rodam em todo PR e em todo push na `main`, sem filtro de caminho, e são verificação obrigatória na proteção da `main` desde 03/12/2026 | O job obrigatório nunca fica pendente num PR que não toca a API ou a web (`docs/fluxo-de-git.md`) | Mesclado na `main` (PRs #7 e #12). Conferência da API na §2.1 |

### 2.1 Conferência com o código mesclado da API

Cada decisão da API abaixo vem do código da `main` (PR #7), e não de proposta deste documento.

| Decisão | Onde está no código |
| --- | --- |
| Pasta `apps/` (monorepo) | `apps/api` existe, e `.github/workflows/api.yml` usa `working-directory: apps/api` |
| Python 3.13 | `apps/api/.python-version` contém `3.13`. O `pyproject.toml` tem `requires-python = ">=3.13"` e `target-version = "py313"` |
| `uv` como gerenciador de pacotes e de versão do Python | `apps/api/uv.lock`, e o fluxo usa `astral-sh/setup-uv@v10.4.0` com a versão 0.13.10 do `uv` |
| FastAPI | `fastapi[standard]==0.165.0` |
| SQLAlchemy 2 assíncrono com asyncpg | `sqlalchemy[asyncio]==2.1.9` e `asyncpg==0.32.0` |
| Alembic | `alembic==1.20.1`, `apps/api/alembic.ini` e `apps/api/migrations` |
| pydantic-settings | `pydantic-settings==2.16.3` |
| ruff, mypy estrito e pytest com pytest-asyncio | `ruff==0.17.6`, `mypy==2.4.1` com `strict = true`, `pytest==9.2.0` e `pytest-asyncio==1.5.0` com `asyncio_mode = "auto"` |
| Dependências diretas em versão exata | Todas as dependências do `pyproject.toml` usam `==` |
| `uv lock --check` antes de `uv sync --frozen` | O fluxo roda `Check lock file` (`uv lock --check`) antes de `Install dependencies` (`uv sync --frozen`), porque o `--frozen` não percebe o `pyproject.toml` fora de sincronia com o arquivo de trava |
| Job `api-checks` em todo PR e em todo push na `main`, sem filtro de caminho | O fluxo tem `on: pull_request:` e `push: branches: [main]`, sem `paths`, e o job tem `name: api-checks` |

### 2.2 O token do painel da empresa varejista

**Decisão do Pedro de 02/12/2026, confirmada pelo Tech Lead em 03/12/2026.** O token do painel identifica só a empresa (o CNPJ que o varejista digitou). Serve para listar e abrir as lives dela, ver e editar os carrinhos da empresa e atualizar o contato. Vale **24 horas, sem renovação**: vencido o token, o varejista digita o CNPJ de novo, e a API não ganha rota de renovação. Como o CNPJ é a única credencial do varejista (R01), quem tem o token tem o que o CNPJ dá, e por isso o token não faz mais que isso.

- **Toda rota do painel confere o dono do recurso.** O carrinho ou a live que a chamada traz tem de pertencer à empresa do token, e a API recusa o que não pertence (R07, R10). O carrinho pertence à empresa pelo acesso dele, e a live, pela inscrição da empresa nela. O contato que se atualiza é o da empresa do token, nunca o de uma empresa que a chamada indique.
- **O token do painel nunca abre uma live sozinho.** Cada abertura passa pela conferência da inscrição e do estado da live, e é ela que cria o acesso. Entrar no painel não grava nada.
- **O painel não cria carrinho.** Ele edita e finaliza o carrinho aberto até o prazo (R16), e o carrinho novo só nasce com o acesso, ao abrir a live. O preço da região e o total são calculados no servidor a cada leitura, e o do pedido fica congelado na finalização (R11, R18). Quem finaliza pelo painel segue as mesmas conferências da finalização pela live (R19, R33).
- **O painel não abre conexão SSE.** Usa chamada comum, e os requisitos 3 e 7 e o número de conexões não mudam.

## 3. Respostas registradas e o que fica fora desta versão

### 3.1 Respostas da Parte 2 do `docs/backlog.md`

| Pergunta | Resposta | Onde vale |
| --- | --- | --- |
| P12: a entrada do Admin e da indústria é por e-mail e senha, ou por um provedor externo? | E-mail e senha, com o JWT emitido pela API própria, é o obrigatório. Os novos usuários da indústria são cadastrados e convidados pelo Admin, como no original (linhas 1.5, 2.2 e 2.3 do inventário). A verificação em duas etapas e a entrada pela conta do Google (OAuth) entram se for possível, sem ser obrigatórias. Decisão desta versão, aprovada pelo Pedro em 01/12/2026 e confirmada pelo Tech Lead em 02/12/2026: as duas ficam fora da primeira versão e entram depois como história futura, sem mudar o JWT | Linha Autenticação da §2 e ADR-0001, Decisão 4 |
| P13: o e-mail sai pelo Resend ou pelo Amazon SES? | Resend, atrás do adaptador do motor de notificação, por prazo e facilidade. O Amazon SES fica para depois, como troca possível. Decisão do Pedro de 01/12/2026, confirmada pelo Tech Lead em 02/12/2026 | Linha E-mail da §2 e §3.3 |
| P14: o servidor na AWS roda em EC2 ou em Fargate, descrito em Terraform? | Igual ao `livequevende-ecommerce`: Fargate, descrito em Terraform. O `docs/notes.md` cita o EC2, e a resposta prevalece sobre ele | Linha Hospedagem e infraestrutura da §2 e ADR-0001, Decisão 4 |
| P15: o Redis entra como serviço da AWS (ElastiCache)? | Não nesta versão. O Redis foi uma sugestão de `docs/notes.md` e volta a ser avaliado quando houver necessidade | §3.2 e ADR-0001, Decisão 4 |

O `docs/notes.md` também cita OAuth 2.0 como autenticação. A resposta P12 prevalece: o OAuth entra só como opção futura. O `docs/notes.md` não muda.

### 3.2 Fora desta versão

| O que fica fora | Por quê | Quando reavaliar (proposta confirmada pelo Tech Lead em 02/12/2026) |
| --- | --- | --- |
| Redis (ElastiCache) | Resposta P15. O estado e a fila ficam no PostgreSQL, e o aviso entre instâncias vai por `LISTEN` e `NOTIFY` | Se o teste de carga medir o tempo de entrega do comentário acima de 2 segundos no percentil 95, ou o PostgreSQL limitando o aviso ou a fila, o Redis volta como candidato, com o estado dele conciliado com o do banco num ADR novo |
| Verificação em duas etapas e entrada pela conta do Google | Resposta P12: "se for possível". Não mudam o JWT e entram depois | História futura |
| Amazon SES | Decisão sobre a P13 | Se o Resend deixar de atender em custo, em limite de envio ou em entrega, a troca é só no adaptador (§3.3) |
| Amazon SQS e EventBridge Scheduler | Ficam fora pelos motivos do ADR-0001, Decisão 3 | Se o processo de trabalho passar a ser um problema de operação |
| WebSocket | O espectador não envia dado pelo canal aberto, só recebe. O comentário vai por `POST` comum | Se o espectador passar a enviar muito pelo canal aberto |
| Alerta e monitoramento | Não há decisão ainda | Depois da primeira versão utilizável, como no `livequevende-ecommerce` |

### 3.3 Resend e Amazon SES lado a lado

Preços e limites das páginas dos dois, consultados em 02/12/2026, em dólar. O volume de e-mails por mês ainda não foi definido por ninguém, então o custo abaixo serve só como ordem de grandeza.

| | Resend | Amazon SES |
| --- | --- | --- |
| Custo | Plano Pro: US$ 20 por mês com 50.000 e-mails incluídos, depois US$ 0,90 por mil. Plano gratuito: 3.000 por mês e 100 por dia | Conta nova no plano Essentials (a partir de 21/07/2026): US$ 0,16 por mil e-mails, sem mensalidade |
| Limite de envio | 10 requisições por segundo por equipe (sobe por pedido), até 100 e-mails por chamada | Conta nova em modo de teste: 200 por dia e 1 por segundo, só para endereços verificados. Para sair, pedido de acesso de produção que a AWS analisa |
| Domínio e DNS | Verificar o domínio e publicar os registros DKIM e SPF (registros de DNS que provam que o remetente é o dono do domínio) | A mesma verificação, por região, dentro da conta AWS que o projeto já terá pela P14 |
| Retorno de entrega | Webhook assinado com entrega, recusa e reclamação | Conjunto de configuração com destino de eventos, que passa por mais uma peça da AWS |
| O que o original já usa | Resend | Nada |
| Segredo | Chave de API a guardar | Permissão da tarefa no Fargate, sem chave |
| Exemplo com 24.000 e-mails por mês | US$ 20 | Cerca de US$ 3,84 |

O adaptador do motor de notificação tem uma porta (destinatário, assunto, corpo e chave de envio devolvem o identificador do provedor). Trocar de provedor muda só o adaptador e o tratamento do webhook. A tabela de notificações e a regra da chave de envio (R28) não mudam.

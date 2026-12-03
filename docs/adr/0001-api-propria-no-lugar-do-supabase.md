# ADR-0001 · API própria no lugar do Supabase, com a regra de acesso na API e o tempo real por eventos enviados pelo servidor

- **Status:** Vigente
- **Data:** 02/12/2026

## Contexto

O LiveShop Enterprise original usa o Supabase para cinco coisas ao mesmo tempo: o banco PostgreSQL, a segurança dentro do banco (políticas por linha, em inglês *row level security*, ou RLS: o próprio banco decide quais linhas cada pessoa lê), a autenticação, o armazenamento de arquivos e as funções de servidor, com o agendador `pg_cron` e a fila `pgmq` rodando dentro do banco. O original tem 63 políticas em 21 tabelas (linha 13.1 do `docs/inventario-do-sistema-original.md`), e sete tarefas do `pg_cron` (iniciar a live, fechar a presença, processar as filas de e-mail e de notificação, processar a planilha, apagar as tentativas de cadastro e conferir a entrega do WhatsApp).

O LiveShop B2B troca tudo isso por uma API própria e um banco próprio (mudança M1 de `docs/notes.md`). A troca decide onde mora cada regra de acesso, como o comentário e a vitrine chegam ao varejista, e quem faz o trabalho que o `pg_cron` e o `pgmq` faziam. Trocar uma dessas peças depois do primeiro código custa uma migração, e por isso a escolha é registrada antes dele.

Os requisitos que guiam a escolha, com valor e origem, estão em `docs/stack.md` §1: 4 lives ao mesmo tempo, 2.000 espectadores por live (8.000 conexões abertas), entrega do comentário em até 2 segundos no percentil 95 (o tempo que 95 de cada 100 comentários não ultrapassam) e 100 comentários por minuto por live. Esses valores são de partida, e o Tech Lead os confirmou em 02/12/2026. As regras do `CLAUDE.md` §3 que mais limitam a escolha são R07, R09, R10, R12, R19, R22, R25, R26, R28, R31 e R32.

A parte da API já está na `main` (PR #7): Python 3.13, FastAPI, SQLAlchemy 2 assíncrono com asyncpg e Alembic. As versões estão em `docs/stack.md` §2.1. Os ADRs do original valem só como contexto neste repositório: este ADR adota, com a justificativa dele, o marcador de versão da vitrine (ADR 0027 do original), o motor de notificação com provedor plugável e chave de envio única (ADR 0014) e a conferência da entrega do WhatsApp por consulta (ADR 0024).

## Decisão

### Decisão 1. A regra de acesso a dados mora só na API

A regra de acesso a dados mora só na API, e o banco não usa política por linha (RLS). A identidade e a indústria vêm do JWT (R07), e toda consulta e gravação passa pela camada única de acesso a dados, que recebe essa identidade como argumento obrigatório e filtra por ela. É o JWT que faz o papel que a política por linha fazia no original.

No banco ficam só três coisas:

- a restrição de integridade entre indústrias, por chave estrangeira composta (R12);
- a restrição de privilégio de usuário, por gatilho (R32);
- os gatilhos do histórico de alterações dos usuários (R08).

Cada regra de isolamento (R09, R10, R11 e R34) é provada por teste da API que compara o corpo da resposta, e não só o status (`docs/diretrizes-de-desenvolvimento.md` §2). A chave estrangeira composta e os gatilhos têm teste que grava direto no banco, sem passar pela API (R12 e R32).

**Alternativa descartada: a regra na API e no banco, com política por linha.** O banco recusaria a leitura mesmo se a API errasse, que é a defesa em profundidade que o original tem. O custo é este: cada requisição abriria uma transação e gravaria a identidade (`SET LOCAL`) para as políticas lerem; a regra existiria duas vezes (em Python e em SQL), e cada tabela nova pediria política e teste de política; a política por linha não funciona com um agrupador de conexões em modo de transação (RDS Proxy, PgBouncer); e a prova da R09 continuaria sendo um teste da API. A escolha é não pagar esse custo e aceitar o risco descrito em Consequências.

### Decisão 2. O comentário e a vitrine chegam ao varejista por SSE, com aviso entre instâncias pelo PostgreSQL

SSE (*server-sent events*) é uma conexão HTTP que o navegador abre uma vez e pela qual o servidor empurra eventos. O desenho tem estas partes:

1. **Envio.** O varejista envia o comentário por um `POST` comum, com a identidade do JWT (R07). A API grava o comentário (o filtro de palavrões age antes da publicação, R27) e, na mesma transação, emite um aviso com o `NOTIFY` (comando do PostgreSQL que envia um aviso curto a todas as conexões que escutam um canal), que o banco entrega só depois de confirmar a gravação. O aviso leva só o identificador da live e o do comentário (o limite do `NOTIFY` é 8.000 bytes).
2. **Aviso entre instâncias.** Cada instância da API mantém uma conexão dedicada com o banco, em `LISTEN` (comando que põe a conexão para escutar um canal e receber os avisos do `NOTIFY`). Ao receber o aviso, a instância lê o comentário uma vez e o repassa às conexões SSE dela que pertencem àquela live. O Redis fica fora (P15), e por isso o aviso entre instâncias vai pelo próprio PostgreSQL.
3. **Janelas de até 500 ms.** Cada instância agrupa os eventos de uma live em janelas de até 500 milissegundos antes de escrever nas conexões, para o tráfego não crescer com espectadores multiplicados por comentários. A janela cabe no limite de 2 segundos do requisito 4.
4. **Cada pessoa recebe o que pode ver.** O evento é montado por tipo de pessoa. O comentário anônimo sai sem o autor para os outros varejistas e com o autor para o Admin e para o usuário da indústria dona da live (R26). A presença sai só como número (R10). A conexão SSE do varejista é a de um acesso, e o acesso é de uma live só (decisão do Pedro de 02/12/2026, confirmada pelo Tech Lead em 02/12/2026): a live vem do JWT (R07). Como o acesso só existe numa live em que a empresa tem inscrição (R10 e R13), a conexão para outra live é recusada.
5. **Vitrine.** O preço do combo varia por região (R11), e por isso o evento da vitrine não leva combo nem preço: leva só "a vitrine da live mudou, versão N". A live tem um marcador de versão da vitrine, que a API sobe na mesma transação que muda a vitrine (R19). O navegador, ao ver uma versão nova, busca a vitrine com uma chamada comum, que devolve só o preço da região dele. Duas redes de segurança cobrem o aviso que se perde: a releitura a cada 3 minutos e a releitura quando a aba volta a ficar visível ou a conexão volta.
6. **Conexão viva.** O servidor envia um sinal de manutenção a cada 15 segundos, para o balanceador de carga e o CloudFront não encerrarem a conexão parada. O caminho do SSE não passa por cache nem por compressão. Ao reconectar, o navegador envia o último identificador que recebeu, e a API reenvia os comentários perdidos. Esses detalhes são proposta para a história do comentário e para a de infraestrutura.
7. **Bloqueio.** O usuário bloqueado perde o acesso na hora (R08). A API fecha as conexões SSE abertas dele ao receber o aviso de bloqueio pelo mesmo canal do `NOTIFY`.
8. **Link de exibição.** O link de exibição (R24) abre a live sem login e sem presença, e recebe os avisos da vitrine com o preço base. Ele identifica a live pelo próprio token.

**Limites que cada desenho impõe.**

| | SSE com `LISTEN` e `NOTIFY` (escolhido) | WebSocket | Consulta periódica, como o original |
| --- | --- | --- | --- |
| Conexões no Fargate | Uma aberta por espectador: 8.000 no requisito 3, repartidas pelas instâncias da API. Quantas cabem em cada instância está a medir, no teste de carga antes da primeira live real | As mesmas 8.000, com protocolo e autenticação próprios | Nenhuma aberta, mas requisição o tempo todo |
| Conexões no PostgreSQL | Não crescem com os espectadores: uma conexão de `LISTEN` por instância da API, mais o grupo de conexões das requisições comuns. A conexão de `LISTEN` não passa por agrupador de conexões em modo de transação | Igual ao SSE | Cada consulta usa uma conexão do grupo |
| Carga de leitura | 6,7 comentários por segundo gravados e avisados (4 lives × 100 por minuto ÷ 60). O `NOTIFY` serializa o commit de quem o chama, o que é desprezível nessa taxa | Igual ao SSE | Para entregar o comentário em 2 segundos, cada espectador consulta a cada 2 segundos: 1.000 requisições por segundo por live, 4.000 com 4 lives |
| Quando serve | Comentário, vitrine | Só compensa se o espectador enviar muito pelo canal aberto, o que aqui não acontece | Serve à vitrine (o original entrega em até 20 segundos), e não ao comentário |

A vitrine pelo aviso de versão custa, na rede de segurança de 3 minutos, 44 requisições por segundo com 8.000 espectadores (8.000 ÷ 180), e custa zero no resto do tempo.

### Decisão 3. A fila do motor de notificação e as tarefas periódicas rodam num processo de trabalho, sem Redis, sem `pg_cron` e sem `pgmq`

- **Fila.** A notificação (`Notification`) é uma linha de tabela do PostgreSQL, com a chave de envio única (R28), gravada na mesma transação da chamada que a originou (R19). A chamada só grava a notificação e nunca envia (R28). Um processo de trabalho lê as linhas pendentes com `FOR UPDATE SKIP LOCKED` (cada linha vai a um só leitor, sem bloquear os outros), reserva cada linha por um prazo antes de enviar, tenta de novo com espera crescente e para depois de um limite de tentativas. Se o processo cair com a linha reservada, a linha volta à fila quando a reserva vence. O provedor de e-mail e o de WhatsApp ficam atrás de um adaptador, como o ADR 0014 do original faz.
- **Tarefas periódicas.** O mesmo processo de trabalho roda um agendador interno a cada 10 segundos, com uma trava por `pg_try_advisory_lock` (trava do PostgreSQL que só um processo ganha), para duas réplicas nunca rodarem a mesma tarefa. As tarefas são: iniciar a live agendada (R22), fechar a presença sem sinal (R25), marcar o carrinho abandonado e enviar os lembretes (R17), apagar as tentativas antigas de cadastro (R29), processar a planilha do Google (linha 12.4 do inventário) e conferir a entrega do WhatsApp (linha 9.9).
- **Onde roda.** O processo de trabalho usa a mesma imagem da API e é um segundo serviço do Fargate, sempre ligado.

**Custo no Fargate das três formas de rodar a fila e as tarefas.** Preços da lista oficial de preços da AWS (publicada em 25/11/2026), consultados em 02/12/2026, na região de São Paulo (`sa-east-1`), em dólar por mês de 730 horas. O Fargate cobra US$ 0,0696 por vCPU por hora e US$ 0,0076 por GB por hora (x86). O menor tamanho é 0,25 vCPU e 0,5 GB. Os valores não incluem tráfego de rede, endereço IPv4 público nem log, que ficam a conferir quando a infraestrutura for escrita. Se o tamanho mínimo atende o processo de trabalho está a medir, na história do motor de notificação.

| Forma | Custo por mês | O que acontece com a fila quando a API escala ou reinicia | Tempo das tarefas (requisito 8) |
| --- | --- | --- | --- |
| (a) Processo de trabalho como segundo serviço Fargate, sempre ligado (**recomendada**) | US$ 15,48 por réplica (0,25 vCPU e 0,5 GB: 0,0212 por hora × 730). Com 2 réplicas, para o envio não parar numa troca, US$ 30,95. Em ARM, US$ 12,40 por réplica (0,0557 por vCPU por hora e 0,00612 por GB por hora) | A fila fica na tabela e não depende da API: a API escalar ou reiniciar não toca nela. O processo de trabalho reiniciando (a cada deploy) pausa o envio e as tarefas até o novo subir, e a linha reservada volta à fila quando a reserva vence | A cada 10 segundos |
| (b) Agendador e fila dentro do processo da API, sem serviço a mais | US$ 0 de serviço a mais. A API pode precisar de mais memória e processador, que não foi medida | Cada instância da API rodaria o agendador, e a trava impede a duplicação. A API escala e reinicia com a carga das conexões abertas, e cada saída de instância no meio de um envio deixa a linha reservada até a reserva vencer. A carga do SSE e o envio disputam o mesmo processo | A cada 10 segundos |
| (c) EventBridge Scheduler chamando a API | 14 milhões de chamadas por mês são gratuitas, e um agendamento de 1 minuto faz 43.200. A chamada HTTP pela API destination custa US$ 0,26 por milhão: 5 agendamentos de 1 minuto são 216.000 chamadas, cerca de US$ 0,06. O desenho exato da chamada fica para a infraestrutura, e outro desenho muda o custo | A fila fica na tabela. Quem consome é a chamada do minuto: cada notificação espera até 1 minuto, e a chamada precisa de uma rota protegida por segredo, fora do JWT | No mínimo 1 minuto, como o `pg_cron` do original (até 60 segundos de atraso). Não atende o requisito 8 |

A recomendada é a (a): paga US$ 15,48 por mês a mais que a (b) para isolar o envio da carga do tempo real e atender o requisito 8, o que a (c) não atende.

**Outras alternativas descartadas.** O Amazon SQS põe o estado da notificação em um segundo lugar: a gravação da notificação e o envio à fila deixam de estar na mesma transação, e é isso que a R19 e a R28 evitam. Um agendador sem trava duplica o envio quando há duas réplicas.

### Decisão 4. Respostas já dadas que este ADR registra

| Pergunta | Resposta | Efeito neste ADR |
| --- | --- | --- |
| P12 (autenticação) | E-mail e senha, com o JWT emitido pela API própria. O usuário da indústria só existe por convite do Admin. A verificação em duas etapas e a entrada pela conta do Google entram se for possível, sem ser obrigatórias | O JWT vem da API (R04 e R05). PyJWT, `pwdlib` com Argon2id (R31), token de acesso de 15 minutos, token de renovação opaco de 7 dias guardado como hash e revogado no logout, dois tokens do varejista: o do painel da empresa varejista (a tela, em inglês *dashboard*, que a empresa vê ao entrar com o CNPJ), que identifica só a empresa e serve para listar e abrir lives, ver e editar os carrinhos da empresa e atualizar o contato (24 horas, sem renovação, e toda rota dele confere que o carrinho ou a live é da empresa do token, `docs/stack.md` §2.2), e o do acesso, que a API emite ao abrir uma live, de 24 horas sem renovação, com o acesso e a live (R07 e a decisão do Pedro de 02/12/2026, confirmada pelo Tech Lead em 02/12/2026). O estado do usuário é consultado a cada chamada, por chave primária e sem cache, e o bloqueio vale na hora mesmo com o token de acesso ainda válido (R08). O JWT fica em cookie `HttpOnly`, `Secure` e `SameSite=Lax`, com web e API no mesmo site e proteção contra CSRF (envio de formulário forjado por outro site) nas rotas que gravam. A verificação em duas etapas e o Google ficam fora da primeira versão, como história futura. Detalhes: proposta aprovada pelo Pedro em 01/12/2026, confirmada pelo Tech Lead em 02/12/2026. A live no token do varejista: decisão do Pedro de 02/12/2026, confirmada pelo Tech Lead em 02/12/2026. O token do painel, a duração dele e a criação do acesso ao abrir a live: decisão do Pedro de 02/12/2026 |
| P13 (e-mail) | Resend, atrás do adaptador do motor de notificação. O Amazon SES fica como troca possível. Resposta de 01/12/2026 | A troca de provedor muda só o adaptador e o tratamento do webhook de retorno. A comparação está em `docs/stack.md` §3.3 |
| P14 (hospedagem) | Fargate descrito em Terraform, igual ao `livequevende-ecommerce` | A API, o processo de trabalho e a web rodam como três serviços do Fargate, na região de São Paulo. A web usa `output: standalone`, e o Next.js serve o link de exibição com `X-Robots-Tag: noindex` (R24). O `docs/notes.md` cita o EC2, e a resposta prevalece |
| P15 (Redis) | Sem Redis nesta versão. Volta a ser avaliado quando houver necessidade | O aviso entre instâncias e a fila vão para o PostgreSQL (Decisões 2 e 3). O carrinho salvo fica no banco (R15). Critério para reavaliar, confirmado pelo Tech Lead em 02/12/2026 com este ADR: tempo de entrega do comentário acima de 2 segundos no percentil 95, ou o PostgreSQL limitando o aviso ou a fila |

O player é o Panda Video, com uma conta só, da LiveShop Turbo (P10). O teste da API do Panda Video é a E1-05, e o resultado dela entra neste ADR por emenda de status ou por ADR novo.

## Consequências

**O que a decisão dá.** A regra de acesso fica escrita em um lugar só, que um teste prova. O estado do sistema fica em um único serviço de dados, o PostgreSQL, sem Redis e sem fila fora do banco. A notificação e a chamada que a originou gravam na mesma transação. O envio, as tarefas periódicas e o tempo real escalam em separado.

**Custo aceito.**

1. **O banco não é a segunda barreira.** Um erro na camada de acesso a dados vaza dado entre indústrias sem o banco impedir. O que cobre o risco é o teste da R09 por recurso (corpo da resposta), a regra de que toda tabela nova entra pela camada única, e o acesso direto ao banco de produção restrito a quem opera. R12 e R32 continuam também no banco.
2. **Conexões abertas.** 8.000 conexões SSE ao mesmo tempo (requisitos 1 a 3). O número que cada instância aguenta está a medir, num teste de carga com esse volume antes da primeira live real. A conexão é de um acesso, e o acesso é de uma live só (decisão do Pedro de 02/12/2026, confirmada pelo Tech Lead em 02/12/2026), então a empresa em duas lives ao mesmo tempo usa duas conexões e o total não muda. O painel da empresa não abre conexão: usa chamada comum.
3. **Conexão de `LISTEN` fora do agrupador.** A conexão de escuta de cada instância da API precisa de conexão direta com o banco, sem agrupador de conexões em modo de transação (RDS Proxy ou PgBouncer).
4. **Carga da presença.** O sinal de presença a cada 25 segundos do original, com 8.000 conexões, são 320 gravações por segundo (requisito 7). A presença é gravada por acesso, e o acesso é de uma live só (decisão do Pedro de 02/12/2026, confirmada pelo Tech Lead em 02/12/2026), então o número de gravações não muda. O ADR não fecha o intervalo do sinal, nem se a própria conexão SSE serve de sinal de presença (R25). Isso fica para a história da presença.
5. **Imagem pública por chave aleatória.** Banner e imagem de combo são lidos por URL sem assinatura, pela chave com identificador aleatório, o que é uma exceção à leitura isolada por indústria (R09). A exceção é aceita porque a imagem não é dado restrito, porque ela já aparece no link de exibição aberto (R24), e porque a chave aleatória impede listar as imagens de outra indústria. O Tech Lead confirmou essa exceção em 02/12/2026, com este ADR.
6. **Cookie.** O `EventSource` do navegador só envia cookie. A web e a API ficam no mesmo site (por exemplo, `app.` e `api.` do mesmo domínio), a API aceita a origem da web com credenciais, e as rotas que gravam têm proteção contra CSRF. O mecanismo da proteção é escolhido na história da autenticação. O mesmo vale para os cookies do varejista: como ele pode abrir várias lives ao mesmo tempo no mesmo navegador (decisão do Pedro de 02/12/2026), o token de um acesso não pode substituir o de outro, e o desenho dos cookies é da mesma história.
7. **Processo de trabalho.** US$ 15,48 por mês por réplica, a conferir com o tráfego de rede, o IPv4 público e o log. A pausa do envio no deploy, a duplicação possível num envio aceito pelo provedor e não registrado, e o tamanho mínimo do serviço estão a medir, na história do motor de notificação: o adaptador passa a chave de envio ao provedor quando ele a aceitar.
8. **Valores de partida.** Os requisitos 1, 2, 4 e 5 são valores de partida, confirmados pelo Tech Lead em 02/12/2026. Se o Tech Lead trocar um valor, a Decisão 2 e o custo da Decisão 3 são recalculados.
9. **Panda Video.** O resultado do teste da E1-05 pode mudar a Decisão 2 (o player e a sala da live) e entra aqui por emenda de status ou por ADR novo.

## Onde a regra está escrita

- `docs/stack.md`: os requisitos (§1), a escolha de cada camada (§2), as respostas P12 a P15 e o que fica fora desta versão (§3).
- `CLAUDE.md` §3: R07, R09, R10, R12, R19, R22, R25, R26, R28, R31 e R32.
- `docs/diretrizes-de-desenvolvimento.md` §2: o teste que prova cada regra.
- `docs/inventario-do-sistema-original.md`: as linhas 13.1 (isolamento), 13.2 (escrita atômica), 13.3 (defesas no banco) e 13.6 (arquivos), e a mudança M1.
- `apps/api`: a API, com a configuração, as migrations e os testes.
- `docs/modelo-de-dominio.md` (E1-03): as chaves estrangeiras compostas, os gatilhos e a tabela de notificações.

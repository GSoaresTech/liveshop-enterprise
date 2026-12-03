# LiveShop B2B

> O objetivo, as pessoas, o escopo, as regras inegociáveis e o vocabulário do produto. Quem escreve documento, tarefa ou código lê este arquivo antes. Regra marcada com **[INEGOCIÁVEL]** reprova o PR (*pull request*, a proposta de mudança que o time revisa).

## 1. O produto

O LiveShop B2B é a plataforma de live commerce (venda por transmissão ao vivo) da LiveShop Turbo para o mercado entre empresas (B2B, do inglês *business to business*). É um serviço vendido por assinatura (SaaS, do inglês *software as a service*) que conecta indústrias e varejistas por transmissões ao vivo. A indústria apresenta os produtos em combos, para gerar demanda, engajamento comercial e apoio à venda entre empresas. O produto reescreve o LiveShop Enterprise original, com API (a parte do sistema que recebe os pedidos das telas) e banco de dados próprios, sem o Supabase (o serviço de banco de dados e de autenticação que o original usa).

1. A indústria cria a live, cadastra os combos e os produtos e os vincula à live.
2. O varejista se cadastra pelo link de um representante ou pelo link geral da indústria.
3. No dia da live, o varejista entra só com o CNPJ (número de registro da empresa), vai para o painel da empresa varejista (a tela que lista as lives dela, os carrinhos e os dados da empresa), escolhe a live, assiste à transmissão, vê os combos e os produtos, comenta e monta o carrinho.
4. O varejista finaliza o carrinho, pela live ou pelo painel, e ele vira pedido. O pedido registra a intenção de compra do varejista e não é uma venda.
5. A indústria acompanha pedidos, presença e analytics (os números da live). O representante, que não usa a plataforma, leva o atendimento adiante com o varejista.

O público são as indústrias (fornecedoras de atacado ou distribuição que querem ampliar os canais de venda) e os varejistas (empresas que compram da indústria para revender ao consumidor final).

### As pessoas

| Pessoa | Quem é | O que faz e pode | O que não pode |
| --- | --- | --- | --- |
| Admin | A equipe interna da LiveShop Turbo | Cadastra indústrias, convida, bloqueia e exclui usuários da indústria, lê o histórico de alterações dos usuários, modera os comentários e vê o autor do comentário anônimo. O que mais ele acompanha, como as lives e a analytics de todas as indústrias, depende da P18 | Não faz pedido: só o varejista finaliza o carrinho (R15) |
| Indústria | A empresa fornecedora que contrata a LiveShop Turbo. Tem um ou mais usuários, convidados pelo Admin | Cria e edita lives e combos, cadastra representantes, vê os varejistas da própria indústria (nome, CNPJ, localização, contato, acessos e carrinho, R34) e os pedidos dela, vê o autor do comentário anônimo nas próprias lives, define a data limite do carrinho (até 7 dias depois do fim da live), liga ou desliga o carrinho abandonado em cada live e escolhe os canais e o número de lembretes, gera o link de exibição, acompanha presença, ranking e analytics, exporta planilha XLSX (formato do Excel). Como a transmissão é criada depende da P10 | Não lê dado de outra indústria (R09) |
| Varejista | A empresa compradora, identificada pelo CNPJ. Pode comprar de mais de uma indústria | Se cadastra pelo link, entra só com o CNPJ, assiste à live, vê o preço da própria região, comenta (com opção anônima), monta e finaliza o carrinho, recebe confirmação e lembrete por WhatsApp e e-mail | Não paga dentro da plataforma e não lê dado de outro varejista (R10, R20) |
| Representante | O vendedor da indústria, que leva o varejista à live. **Não tem acesso à plataforma** (resposta da P4 de 26/11/2026) | Divulga o link de cadastro dele, assiste à live pelo link de exibição sem interagir e recebe o e-mail de pedido novo dos varejistas que trouxe | Não tem login, tela nem permissão. Não conta na presença. Quem lê os resultados dos varejistas que ele trouxe é a indústria (R06) |
| Equipe técnica | Quem desenvolve o produto | Escreve e prova as regras deste arquivo. Aparece nas histórias que não mudam o que as outras pessoas veem | Não decide produto nem arquitetura: o Tech Lead decide |

## 2. Escopo e regras do produto

**O escopo é o do inventário aprovado pelo Tech Lead em 27/11/2026** (`docs/inventario-do-sistema-original.md`). Entra o que o inventário manteve ou mudou. Não entra o que ele retirou, nem o que as respostas de 26/11/2026 excluíram. Tarefa que leve ao que não entra não vai para o backlog.

**Entra:**

- Entrada do Admin e da indústria por e-mail e senha, convite, bloqueio, exclusão e histórico de usuário (linhas 1.1 a 1.8 e 2.1 a 2.5). Entrada do varejista só com o CNPJ, com um acesso a cada live aberta (linha 1.3).
- Representantes e o link de cadastro de cada um (linhas 3.1 a 3.3).
- Lives, com rascunho, publicação, início automático e encerramento (linhas 4.1 a 4.8, sem o grupo VIP).
- Combos, produtos, preço por região e status do combo (linhas 5.1 a 5.9). Produto fora de combo (P7).
- Cadastro do varejista pelo link e, como alternativa, pela planilha do Google (linhas 6.1 a 6.11, 12.3 e 12.4). A planilha é uma das alternativas, e não a principal (P2).
- Sala de espera, sala da live, presença, comentários com opção anônima e moderação (linhas 7.1 a 7.8, mudança M8).
- Carrinho salvo e editável, pedido e carrinho abandonado (linhas 8.1 a 8.5, mudança M9).
- WhatsApp pela Unnichat (serviço que envia as mensagens) e e-mail, pelo mesmo motor de notificação (linhas 9.1 a 9.6 e 9.9).
- Analytics, ranking de representantes e exportação em XLSX (linhas 10.1 a 10.8).
- Link de exibição para colaboradores e representantes (linhas 11.1 e 11.2).

**Não entra:**

- Pagamento, checkout e cobrança dentro da plataforma (linha 8.5).
- Dados da Appel Home (a única indústria cliente do original) e importação em massa de representantes e de varejistas (P3; linhas 12.1 e 12.2). Se a importação em massa entrar no escopo depois, ela entra como origem nova da inscrição na live (R13).
- Link do grupo VIP de WhatsApp da live (linha 4.6).
- Convite para a live por e-mail (linha 9.7).
- Tabela `comunicacoes` do primeiro desenho do envio por e-mail (linha 13.5).
- Login, tela ou permissão de representante (P4, linha 3.4).
- O que só existe por causa da campanha da Appel Home: a indústria fixa da importação da planilha, a equipe de televendas, o WhatsApp de captação disparado por automação externa e o nome do canal "tráfego pago".

## 3. Regras inegociáveis do domínio **[INEGOCIÁVEL]**

Cada regra tem um teste automático que a prova, descrito na tabela de `docs/diretrizes-de-desenvolvimento.md` §2. O número da regra é permanente: regra nova ganha o próximo número livre, e a regra retirada mantém o número, marcada como retirada.

A origem de cada regra é uma linha do `docs/inventario-do-sistema-original.md` (por exemplo, "linha 1.3"), uma resposta P<n> do `docs/backlog.md` §2.5 ou do inventário, ou uma regra N1-NN do `CLAUDE.md` do original (`GSoaresTech/liveshop-enterprise-v1`). "Depende da P<n>" marca a parte que uma pergunta ainda aberta vai decidir. "A confirmar pelo Tech Lead" marca a proposta que não vem do inventário aprovado nem de uma resposta.

### Acesso e quem é cada pessoa

- **R01** O varejista entra só com o CNPJ, sem senha, sem e-mail e sem outro dado. A entrada abre o painel da empresa varejista, que lista as lives em que a empresa tem inscrição e que estão agendadas, ao vivo ou encerradas dentro do prazo do carrinho (R16), mostra os carrinhos da empresa e os dados dela. A R10 vale para o painel. *Origem:* P5; linha 1.3. O painel: decisão do Pedro de 02/12/2026, confirmada pelo Tech Lead em 03/12/2026.
- **R02** Cada live que o varejista abre, pelo painel ou pelo endereço da live, é gravada como um acesso novo, de uma live só e de uma live em que a empresa tem inscrição (R13), com código único e o IP (endereço de rede de quem entrou), a localização e o navegador daquela abertura. Entrar no painel não grava acesso. Várias pessoas da mesma empresa entram pelo mesmo CNPJ, e cada abertura de live é rastreável. *Origem:* P5; mudança M7; linha 1.3. O acesso de uma live só: decisão do Pedro de 02/12/2026, confirmada pelo Tech Lead em 02/12/2026. Entrar no painel sem gravar acesso: decisão do Pedro de 02/12/2026, confirmada pelo Tech Lead em 03/12/2026.
- **R03** Uma empresa, identificada pelo CNPJ, pode ser varejista de mais de uma indústria. O servidor valida o CNPJ pelos dígitos verificadores antes de gravar. *Origem:* P6; linhas 2.2, 6.6 e 13.2; N1-10.
- **R04** O Admin e o usuário da indústria entram por e-mail e senha, com um JWT (*JSON Web Token*, o token assinado que identifica a entrada) emitido pela API própria. *Origem:* P12; linhas 1.1 e 1.2.
- **R05** O usuário da indústria só passa a existir por convite do Admin e só entra depois de aceitar o convite e definir a senha. *Origem:* P12; linhas 1.5, 2.2 e 2.3.
- **R06** O representante não tem login, rota nem permissão. Ele só assiste à live pelo link de exibição, sem interagir. *Origem:* P4; linha 3.4; N1-19.
- **R07** Quem chama e o tipo de pessoa (Admin, indústria ou varejista) vêm sempre do JWT, nunca do corpo da chamada nem de parâmetro enviado pelo navegador. *Origem:* linhas 8.2 e 13.2; N1-11.
- **R08** O usuário bloqueado perde o acesso na hora. O usuário excluído é só marcado, e nenhum dado de usuário é apagado. O histórico de alterações dos usuários só o Admin lê, e a aplicação não o altera. *Origem:* linhas 2.4 e 2.5.

### Isolamento

- **R09** Uma indústria nunca lê nem altera dado de outra indústria. A regra vale para cada recurso: live, combo, empresa varejista, representante, carrinho, pedido e comentário. *Origem:* linha 13.1; N1-06.
- **R10** O varejista nunca lê dado de outro varejista: vê só o número de presentes, nunca quem são. Ele só entra nas lives em que a empresa dele tem inscrição (R13). *Origem:* linhas 7.6 e 13.1; P16, resposta de 30/11/2026, confirmada pelo Tech Lead em 30/11/2026.
- **R11** O varejista recebe só o preço da própria região, ou o preço base quando o combo tem preço único, quando o varejista não tem região ou quando a região não tem preço cadastrado. A tabela das outras regiões nunca chega a ele. O preço base do combo é o calculado na R14. *Origem:* P1; linhas 5.4 e 5.5. O preço base calculado muda a linha 5.4: aprovado pelo Tech Lead em 01/12/2026, por meio do Pedro.
- **R12** Live, combo, pedido e a ligação da empresa varejista com a indústria são sempre da mesma indústria: a empresa varejista só faz pedido de indústria em cuja base de varejistas ela está. Essa restrição fica também no banco (regra que o PostgreSQL aplica a cada gravação, mesmo que a API erre). *Origem:* P6; linhas 8.2 e 13.3.
- **R13** A empresa varejista tem um cadastro só, e cada live em que ela quer entrar exige uma inscrição na live, feita pelo meio que a indústria ou o representante oferecem. A inscrição grava a origem, que é uma destas: representante, link geral da indústria (o formulário de captura), inclusão manual pela indústria, planilha do Google ou UTM (o parâmetro do link que diz de qual campanha o varejista veio). A inscrição tem uma origem só, e a origem nunca muda. Assim, a mesma empresa pode ter uma origem diferente em cada live, e a indústria mede de onde vem cada inscrição. A lista de origens é aberta: um meio novo de inscrição, como a importação em massa, entra como origem nova sem mudar a regra. *Origem:* linha 6.3; N1-01. A inscrição por live e a lista de origens: resposta de 30/11/2026, confirmada pelo Tech Lead em 30/11/2026.
- **R34** Da empresa varejista da própria base, a indústria vê o nome, o CNPJ, a localização, o meio de contato, os acessos e o carrinho. Os acessos e os carrinhos que ela vê são só os das lives dela (R09). *Origem:* resposta de 30/11/2026, confirmada pelo Tech Lead em 30/11/2026.

### Carrinho e pedido

- **R14** O pedido pode ter só itens avulsos, só combos, ou combos e itens avulsos, na quantidade que o varejista escolher, e o produto pode ser exposto fora de combo. O produto tem o mesmo preço em qualquer situação, e dentro de um combo ele pode ter um desconto próprio daquele combo. O preço do item avulso é único e não varia por região. O preço base do combo não é digitado: é a soma, para cada produto do combo, de quantidade × preço do produto × (1 menos o desconto do produto no combo), com cada linha arredondada para centavos antes de somar, e mudar o preço de um produto muda o preço base dos combos que o contêm. *Origem:* P7; linha 8.4. A composição do pedido, o preço do produto e o desconto dentro do combo: respostas de 27/11/2026 e de 30/11/2026, confirmada pelo Tech Lead em 30/11/2026. O preço base calculado, que muda a linha 5.4: aprovado pelo Tech Lead em 01/12/2026, por meio do Pedro. O arredondamento por linha: proposta confirmada pelo Tech Lead em 02/12/2026.
- **R15** Só o carrinho finalizado pelo varejista vira pedido. O carrinho não finalizado continua gravado, ligado ao acesso do varejista que o criou e à live. A empresa varejista o edita e o finaliza pelo painel até o prazo da R16, sem mudar o acesso do carrinho. *Origem:* P8; linha 8.1. A edição e a finalização pelo painel: decisão do Pedro de 02/12/2026, confirmada pelo Tech Lead em 03/12/2026.
- **R16** O varejista edita e finaliza o carrinho até o prazo. O prazo padrão é 6 horas depois do fim real da live. A indústria pode definir uma data limite de até 7 dias depois do fim real da live, e ela vale no lugar do prazo padrão. Depois do prazo, o carrinho não pode mais ser finalizado e continua gravado. O fim real é a data e a hora gravadas quando o usuário da indústria encerra a live (R22), e por isso a live que ninguém encerra mantém os carrinhos abertos: o prazo não vence, o carrinho não expira nem é marcado como abandonado. *Origem:* P8; resposta de 30/11/2026, confirmada pelo Tech Lead em 30/11/2026. O prazo contado do fim real e a consequência da live que ninguém encerra: decisão do Pedro de 01/12/2026, confirmada pelo Tech Lead em 02/12/2026.
- **R17** A indústria liga ou desliga o carrinho abandonado em cada live. Ligado, o carrinho não finalizado é abandonado na metade do período entre o fim da live e o prazo da R16 (com o prazo padrão, 3 horas depois do fim da live), ou num momento que a indústria escolher antes do prazo. A indústria define nos parâmetros da live por quais canais (WhatsApp e e-mail) e quantas vezes o lembrete sai, e a tela mostra o custo e as consequências da escolha antes de gravar. O lembrete serve para finalizar o carrinho dentro do prazo da R16. O intervalo entre os lembretes depende da P9. *Origem:* P9; mudança M9. A escolha da indústria e a metade do período: resposta do Pedro de 30/11/2026, confirmada pelo Tech Lead em 02/12/2026.
- **R18** O preço e o total são calculados no servidor. O preço do pedido fica congelado no momento da finalização, para o total não mudar depois. *Origem:* linhas 5.5 e 8.4; N1-10.
- **R19** Toda operação que grava em mais de uma tabela grava tudo ou não grava nada. Valem para três operações: finalizar o carrinho (o pedido e todos os itens do pedido), cadastrar o varejista (a empresa varejista, a ligação dela com a indústria e, quando o cadastro é feito para uma live, a inscrição na live com a origem dela) e salvar o combo (o combo, os vínculos com as lives e os preços por região). O cadastro sem live grava a empresa e a ligação, e não tem origem nem inscrição. *Origem:* linhas 5.2, 6.6 e 13.2; N1-12. A inscrição na live no lugar da origem do cadastro: decisão do Pedro de 01/12/2026, confirmada pelo Tech Lead em 02/12/2026.
- **R20** Não existe pagamento, checkout nem cobrança na plataforma. *Origem:* linha 8.5; N1-02.
- **R33** A empresa varejista tem no máximo um pedido em cada live, que soma o que todos os acessos dela finalizaram. Cada finalização de um acesso acrescenta ao pedido as linhas do carrinho dele: cada linha guarda o acesso do carrinho finalizado, o carrinho de origem e o preço congelado (R18). O pedido só recebe linhas novas e nunca altera uma já gravada. *Origem:* linha 8.3; resposta de 30/11/2026, confirmada pelo Tech Lead em 30/11/2026. A forma de somar: decisão do Pedro de 01/12/2026, confirmada pelo Tech Lead em 02/12/2026.

### Live

- **R21** A live só é publicada com título, horário e transmissão (o vídeo ao vivo). O rascunho pode ser salvo só com o título. Como a transmissão é criada depende da P10. *Origem:* linhas 4.2 e 4.4.
- **R22** A live agendada passa a ao vivo sozinha, no horário marcado (salvo a R35). A live ao vivo só passa a encerrada quando o usuário da indústria a encerra, à mão: nenhuma rotina do sistema encerra live. *Origem:* linhas 4.7 e 4.8. O encerramento só à mão: decisão do Pedro de 01/12/2026, confirmada pelo Tech Lead em 02/12/2026.
- **R23** O status do combo é calculado pelas lives vinculadas a ele: ninguém o escolhe. O combo está ativo se tem pelo menos uma live vinculada. *Origem:* linha 5.7.
- **R24** O link de exibição abre a live sem login, sem carrinho, com o preço base e fora dos buscadores. Gerar um link novo derruba o anterior na hora. *Origem:* P1; linhas 11.1 e 11.2.
- **R25** A presença é gravada por acesso do varejista e fecha sozinha quando o sinal de presença para de chegar. Quem assiste pelo link de exibição não conta. *Origem:* P1; P4; linhas 7.4 a 7.6.
- **R35** Cada indústria tem no máximo uma live ao vivo ao mesmo tempo, e lives de indústrias diferentes podem estar ao vivo juntas. A segunda live que chega ao horário com outra da mesma indústria ainda ao vivo continua agendada e começa sozinha depois que a primeira for encerrada (R22). Nenhuma live é encerrada pelo sistema. Essa restrição fica também no banco, como na R12. *Origem:* linha 1.4; P10. A regra por indústria: decisão do Pedro de 01/12/2026, confirmada pelo Tech Lead em 02/12/2026. A segunda live que continua agendada: proposta confirmada pelo Tech Lead em 02/12/2026.
- **R36** A live só é cancelada em rascunho ou agendada, pelo usuário da indústria. Cancelada é estado final: a live cancelada não volta a outro estado, não aparece no painel da empresa varejista e não aceita acesso novo. A live ao vivo só termina por encerramento (R22). *Origem:* decisão do Pedro de 01/12/2026, confirmada pelo Tech Lead em 02/12/2026.

### Comentário

- **R26** O comentário anônimo esconde o autor só dos outros varejistas da live. O Admin e o usuário da indústria dona da live veem quem escreveu, e o autor é gravado sempre. A resposta a um varejista e ao usuário da indústria não traz o comentário barrado nem o removido (R27). *Origem:* P11; mudança M8. A parte do usuário da indústria: resposta de 30/11/2026, confirmada pelo Tech Lead em 30/11/2026.
- **R27** Antes da publicação só age o filtro de palavrões e de palavras inapropriadas. Depois da publicação, quem modera é o Admin. O comentário barrado pelo filtro e o removido pelo Admin ficam gravados com o texto, e só o Admin os vê: nem o usuário da indústria dona da live nem os varejistas os recebem. *Origem:* P11; mudança M8. O barrado e o removido gravados e vistos só pelo Admin: decisão do Pedro de 02/12/2026, confirmada pelo Tech Lead em 03/12/2026.

### Mensagens e cadastro

- **R28** Toda mensagem, de WhatsApp ou de e-mail, passa pelo motor de notificação (o conjunto que grava cada mensagem e a envia à parte da chamada que a originou) e nunca sai direto dessa chamada. A mesma chave de envio nunca envia duas vezes. *Origem:* linhas 9.1, 9.2, 9.4 e 9.8; N1-05.
- **R29** O cadastro público recusa envio automatizado: um campo escondido que só um programa preenche e um teto de tentativas por IP e por CNPJ. As tentativas antigas são apagadas. *Origem:* linhas 6.7 e 6.8.

### Dados pessoais

- **R30** Só se gravam os dados da lista abaixo. O que mais chegar numa chamada é descartado sem gravar. *Origem:* proposta confirmada pelo Tech Lead em 30/11/2026. A lista vem de `docs/Enterprise B2B-.pdf` §3.5, das linhas 3.2 e 6.1 e da P5; descartar o que não está na lista segue o padrão do `livequevende-ecommerce`.
- **R31** A senha é gravada só como hash (o resultado de uma transformação que não se desfaz), e dado pessoal nunca entra em log (o registro do que o sistema executou), inclusive o texto do comentário barrado e do removido. *Origem:* proposta sem origem no inventário, confirmada pelo Tech Lead em 30/11/2026.

**Dados pessoais que o produto grava:**

| Dado | De quem | Para que serve |
| --- | --- | --- |
| CNPJ | Empresa varejista e indústria | Identifica a empresa e é a única credencial do varejista (R01, R03) |
| E-mail | Contato do varejista, usuário da indústria, Admin e representante | Cadastro, entrada por senha, convite e envio das mensagens |
| Telefone | Contato do varejista e representante | Contato comercial e envio de WhatsApp |
| Nome | Contato do varejista, usuário da indústria, Admin e representante | Identificação e confirmação do pedido |
| Comentário | Quem comenta na live | Texto do comentário, inclusive o do barrado e o do removido, e identificação do autor, também quando o comentário é anônimo (R26, R27) |
| IP, localização e navegador | Cada acesso do varejista | Rastrear cada entrada (R02) |
| IP e CNPJ das tentativas de cadastro | Quem usa o formulário público | Teto contra envio automatizado (R29). São apagados pela limpeza periódica |
| Senha, só como hash | Admin e usuário da indústria | Entrada por e-mail e senha (R04, R31) |

Uma cópia de dado da lista em outra tabela (por exemplo, o endereço de destino da `Notification`) é o mesmo dado e segue a R30 e a R31.

Também se gravam, sem serem dado pessoal, o nome fantasia da empresa e a UF (unidade da federação, o estado), da qual se deriva a região do preço.

### Privilégio de usuário

- **R32** Só o Admin altera o tipo de pessoa de um usuário, a indústria a que ele pertence e o estado de bloqueio dele, e só o Admin ativa ou desativa uma indústria. O usuário da indústria não eleva o próprio privilégio, não troca a própria indústria, não desfaz o próprio bloqueio e não reativa a própria indústria. Essa restrição fica também no banco, como na R12. *Origem:* linha 13.3 (gatilhos `previne_escalacao_privilegio_perfis` e `previne_alteracao_indevida_industrias`).

### Pontos que ainda não são regra

Estes pontos dependem de perguntas abertas de `docs/backlog.md` ou do Tech Lead, e nenhum deles é decidido aqui:

- O que o Admin acompanha além dos usuários (P18) e de quem é o número de suporte por WhatsApp (P19).
- O preço do item avulso por região: hoje ele é único (R14), e pode passar a variar por região no futuro. O frete varia por região, e se a plataforma mostra ou calcula o frete é a P21.
- Em que intervalo saem os lembretes de carrinho abandonado (P9) e quem cria a transmissão da live (P10).
- O provedor de e-mail (P13). O WhatsApp é pela Unnichat.
- Como cada indústria indica a planilha do Google do cadastro (a origem planilha da R13): fica sem desenho, e o dono é o Tech Lead (linha 12.3).
- Como atender o pedido de um titular para apagar os próprios dados, já que a R08 diz que nenhum dado de usuário é apagado (P22). A direção é manter o cadastro no banco e apagar só os dados pessoais sensíveis dele, a discutir com o Tech Lead.

## 4. Vocabulário

Um conceito tem um nome só. A coluna "Nome em documento" vale para documento, tarefa, texto de tela, commit e PR, e a coluna "Nome no código" vale para classe, tabela, coluna e variável (o modelo da E1-03 dá a tabela e a coluna de cada nome). A coluna "Nome que não se usa" lista os apelidos e os nomes do original e do PDF que não entram.

| Conceito | Nome em documento | Nome no código | O que é | Nome que não se usa |
| --- | --- | --- | --- | --- |
| Indústria | indústria | `Industry` | A empresa fornecedora que contrata a LiveShop Turbo. É a unidade de isolamento dos dados (R09) | cliente B2B, cliente, fornecedor, tenant |
| Usuário da indústria | usuário da indústria | `IndustryUser` | A pessoa que entra pelo e-mail e senha em nome de uma indústria, depois de convidada pelo Admin | usuário cliente, cliente B2B |
| Admin | Admin | `AdminUser` | A pessoa da equipe da LiveShop Turbo que entra pelo e-mail e senha | administrador, superusuário |
| Representante | representante | `Representative` | O vendedor da indústria. É só um cadastro (nome, telefone, e-mail, UF e código do link) e não tem acesso à plataforma (R06) | vendedor, usuário representante, promotor |
| Empresa varejista | empresa varejista | `RetailerCompany` | A empresa compradora, identificada pelo CNPJ. Pode ser varejista de mais de uma indústria (R03) | varejista (como nome de tabela, pois varejista é a pessoa do §1), cliente, lead |
| Acesso do varejista | acesso do varejista | `RetailerAccess` | Cada vez que o varejista abre uma live, pelo painel ou pelo endereço da live, depois de entrar com o CNPJ. É de uma live só, com código único, IP, localização e navegador da abertura (R02). Uma empresa tem vários | sessão do varejista, login do varejista, usuário varejista |
| Link de cadastro | link de cadastro | `RegistrationLink` | O endereço em que o varejista se cadastra e se inscreve numa live. O do representante e o link geral da indústria são dois dos meios de inscrição (R13) | link de captação, link de convite |
| Inscrição na live | inscrição na live | `LiveEnrollment` | A inscrição de uma empresa varejista numa live, com a origem dela. A empresa tem uma inscrição por live (R13) | cadastro na live, participação, captação |
| Live | live | `Live` | A apresentação ao vivo de uma indústria, com título, horário, transmissão e combos | campanha, evento, sala |
| Combo | combo | `Combo` | O conjunto de produtos que a indústria oferece numa live, com preço, que pode variar por região (R11) | kit, pacote, oferta |
| Produto | produto | `Product` | O que a indústria vende. Pode estar num combo ou ser exposto sozinho (R14) | mercadoria, SKU, item (como nome de produto) |
| Carrinho | carrinho | `Cart` | O que o varejista seleciona numa live, salvo e editável até ser finalizado ou o prazo acabar. Fica ligado ao acesso do varejista e à live (R15, R16). Finalizar é a ação que o transforma em pedido | sacola, cesta, intenção de compra, pedido (enquanto não finalizado) |
| Item do carrinho | item do carrinho | `CartItem` | Uma linha do carrinho: um combo ou um item avulso, com a quantidade escolhida | linha do carrinho |
| Pedido | pedido | `Order` | O carrinho finalizado pelo varejista, com o preço congelado (R15, R18). Registra a intenção de compra do varejista e não é venda (R20) | intenção de compra, fechamento, compra, venda |
| Item do pedido | item do pedido | `OrderItem` | Uma linha do pedido, com quantidade e preço do momento. É o que o original chama de intenção de compra. Pode ser um combo ou um item avulso | intenção de compra, `PurchaseIntent`, linha do pedido |
| Intenção de compra | pedido (descrição, não conceito) | `Order` | Não é conceito com nome próprio. O pedido registra a intenção de compra, e o item do pedido é a linha que o original chamava assim | intenção de compra como nome de tabela, de item ou de tela |
| Item avulso | item avulso | `OrderItem` de um `Product` | O item do pedido que é um produto fora de combo, com preço próprio e único para todas as regiões (R14) | produto avulso, item solto, item individual |
| Comentário | comentário | `LiveComment` | O texto que alguém escreve numa live. O comentário anônimo esconde o autor só dos outros varejistas da live (R26) | mensagem, chat, post |
| Presença | presença | `LivePresence` | O registro de que um acesso do varejista está assistindo a uma live (R25) | participação, espectador, heartbeat |
| Link de exibição | link de exibição | `LiveViewingLink` | O endereço que abre a live sem login e sem interação, para colaboradores e representantes (R24) | link público, link de colaborador, link de transmissão |
| Notificação | notificação | `Notification` | Cada mensagem de WhatsApp ou de e-mail que o motor de notificação grava e envia (R28) | comunicação, disparo, mensagem (sozinha) |
| Ligação da empresa varejista com a indústria | ligação da empresa varejista com a indústria | `RetailerCompanyIndustry` | Diz que a empresa está na base de varejistas da indústria. Uma por par de empresa e indústria (R03, R12) | carteira, vínculo da empresa com a indústria, base de clientes |
| Preço do combo por região | preço do combo por região | `ComboRegionPrice` | O valor absoluto do combo numa região, que substitui o preço base para o varejista daquela região (R11) | tabela de preços, preço regional, preço sugerido |
| Produto dentro do combo | produto dentro do combo | `ComboProduct` | Um produto no combo, com quantidade e desconto próprio daquele combo (R14) | item do combo, componente, linha do combo |
| Vínculo do combo com a live | vínculo do combo com a live | `LiveCombo` | Diz que a live apresenta o combo. É dele que se calcula o status do combo (R23) | combo da live, associação |
| Exposição do produto fora de combo | exposição do produto fora de combo | `LiveProduct` | Diz que a live apresenta o produto sozinho, como item avulso (R14) | produto avulso, produto da live |
| Convite do usuário da indústria | convite do usuário da indústria | `IndustryUserInvitation` | O convite do Admin, que o usuário aceita para definir a senha (R05) | convite (sozinho), link de convite |
| Tentativa de cadastro | tentativa de cadastro | `RegistrationAttempt` | A tentativa no formulário público, com IP e CNPJ, que sustenta o teto contra envio automatizado (R29) | tentativa de captação, contador de tentativas |
| Histórico de transição de estado | histórico de transição de estado | `StateTransition` | A linha que cada mudança de estado de live, carrinho, pedido ou comentário grava, só com inserção | `eventos_historico`, log de eventos, auditoria |
| Histórico de alterações de usuário | histórico de alterações de usuário | `UserChangeHistory` | A trilha das alterações de usuário, que só o Admin lê (R08) | log de usuário, trilha, auditoria de usuário |
| Painel da empresa varejista | painel da empresa varejista | nenhum (conceito sem tabela) | A tela que a empresa vê ao entrar com o CNPJ: as lives dela, os carrinhos de todos os acessos dela e os dados da empresa. É uma leitura, e não uma entidade (R01, R10, R13, R15, R16) | menu, dashboard (sozinho), área do cliente |

Os nomes de código valem para o modelo de domínio da E1-03: a entidade que a linha nomeia leva o nome dela, e o conceito que não vira tabela usa o nome como base do identificador, salvo o painel, que não tem nome de código. A linha "Intenção de compra" existe só para dizer que o nome some como conceito: quem encontrar a expressão no original ou no PDF usa pedido e item do pedido.

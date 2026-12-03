# Modelo de domínio e ciclos de vida

> As entidades do LiveShop B2B, as relações entre elas, os estados de live, carrinho, pedido e comentário, e a definição de carrinho abandonado. O banco nasce destas restrições. As regras vêm do `CLAUDE.md` §3 (R01 a R36) e os nomes, do `CLAUDE.md` §4. Onde a regra de acesso mora (na aplicação, no banco ou nos dois) é do ADR-0001 (registro de decisão de arquitetura) e do `docs/stack.md` (E1-04), e não deste documento.

## Como ler

**Marcas de situação.** Todo ponto que não vem do `CLAUDE.md`, do `docs/inventario-do-sistema-original.md` aprovado em 27/11/2026, de uma resposta de `docs/backlog.md` §2.5 ou do código mesclado leva uma destas marcas:

| Marca | O que quer dizer |
| --- | --- |
| Aprovado | Está no `CLAUDE.md`, no inventário aprovado ou numa resposta final da §2.5. Não leva marca no texto |
| Decisão do Pedro de 01/12/2026, confirmada pelo Tech Lead em 02/12/2026 | O Pedro decidiu ao aprovar o plano deste documento, e o Tech Lead confirmou |
| Aprovado pelo Tech Lead em 01/12/2026 | O Tech Lead aprovou o ponto marcado, por meio do Pedro. É só o preço do combo calculado |
| Proposta, confirmada pelo Tech Lead em 02/12/2026 | Não vem de nenhuma fonte acima. O Tech Lead aprovou, e ela está na seção "Decisões tomadas" |
| Decisão do Pedro de 02/12/2026, confirmada pelo Tech Lead em 02/12/2026 | O Pedro mudou o acesso do varejista depois da confirmação das decisões de 01/12/2026, e o Tech Lead aprovou a mudança no mesmo dia: o acesso é de uma live só (seção "O acesso é de uma live só") |
| Decisão do Pedro de 02/12/2026, confirmada pelo Tech Lead em 03/12/2026 | O Pedro decidiu em 02/12/2026, e o Tech Lead aprovou ao revisar o PR #9. São nove: o painel da empresa varejista (a tela, em inglês *dashboard*, que a empresa vê ao entrar com o CNPJ) e o momento de criação do acesso, os estados da live em que o acesso nasce, as colunas repetidas do carrinho, do comentário e da presença, os carrinhos da empresa no painel, os dados da empresa no painel, o comentário barrado e o removido, que só o Admin vê, a duração do token do painel, que está em `docs/stack.md`, as duas edições ao mesmo tempo no mesmo carrinho e o autor do histórico quando a mudança é feita pelo painel. Estão na seção "Decisões tomadas" |
| Depende da P\<n\> | A parte espera a resposta da pergunta aberta de `docs/backlog.md` §2.1. O dono é o Tech Lead |

**Como se lê a quantidade nas relações.** O número ao lado de cada entidade diz quantas dela existem para cada uma da outra. Em "`Industry` 1 : 0..N `IndustryUser`", cada usuário da indústria tem exatamente 1 indústria, e cada indústria tem de 0 a N usuários. "N" é "sem limite", "0..1" é "nenhum ou um" e "1..N" é "pelo menos um".

**Termos técnicos usados** (cada um é explicado aqui, antes de aparecer no texto):

| Termo | O que quer dizer |
| --- | --- |
| PostgreSQL | O banco de dados do produto (`docs/notes.md`) |
| Tabela, coluna, linha | Uma entidade vira uma tabela, cada campo dela é uma coluna e cada registro é uma linha |
| Chave primária | A coluna que identifica a linha e nunca se repete |
| Chave estrangeira | A coluna que aponta para a linha de outra tabela. O banco recusa o ponteiro para uma linha que não existe |
| Chave estrangeira composta | Chave estrangeira com duas colunas, por exemplo o identificador do registro e a indústria dele. É o que impede ligar registros de indústrias diferentes (R09, R12) |
| Índice único | Restrição que recusa duas linhas com o mesmo valor na coluna |
| Índice único parcial | Índice único que vale só para as linhas que cumprem uma condição, por exemplo "só as lives ao vivo" |
| Restrição de verificação | Condição que cada linha precisa cumprir para ser gravada (em inglês, `CHECK`) |
| Gatilho | Regra que o banco executa sozinho a cada gravação (em inglês, *trigger*). A API não consegue contorná-la |
| Transação | Conjunto de gravações que o banco aplica todas ou nenhuma (R19) |
| Apenas inserção | A tabela só recebe linhas novas: a aplicação não altera nem apaga as que já existem |
| API | A parte do sistema que recebe os pedidos das telas e fala com o banco |
| Hash | O resultado de uma transformação que não se desfaz, usado para gravar a senha (R31) |
| Migration | Arquivo versionado que muda o banco. O original tem 85 |
| CNPJ, UF, IP, JWT, UTM, XLSX | Como no `CLAUDE.md`: número de registro da empresa, estado, endereço de rede de quem entrou, token assinado que identifica a entrada, parâmetro do link que diz de qual campanha veio o varejista e formato de planilha do Excel |

O que o inventário retirou não entra no modelo: grupo VIP, convite para a live por e-mail, a tabela `comunicacoes` do original, login de representante, importação em massa e dados da Appel Home. Pagamento, checkout e cobrança também não existem (R20).

## Respostas registradas (P5 a P11, P16 e P17)

As respostas abaixo são finais (as de 26/11/2026 foram confirmadas pelo Tech Lead em 27/11/2026, as de 30/11/2026 em 30/11/2026 e a P9 reescrita em 30/11/2026, em 02/12/2026). O intervalo entre os lembretes da P9 continua aberto. Cada resposta diz onde o modelo a cumpre.

| Pergunta | Resposta | Onde o modelo a cumpre |
| --- | --- | --- |
| P5 | O varejista entra só com o CNPJ, sem senha, sem e-mail e sem outro dado. Cada entrada é gravada como um acesso novo, com ID próprio e os dados de quem entrou (IP, localização, navegador). Várias pessoas da mesma empresa entram pelo mesmo CNPJ, e cada entrada é rastreável (R01, R02) | `RetailerAccess`, criado quando a live é aberta (seção "O painel da empresa varejista e a criação do acesso"), e a relação 8 |
| P6 | Sim: uma empresa, identificada pelo CNPJ, pode ser varejista de mais de uma indústria. Ela compra de toda indústria em cuja base de varejistas esteja, por cadastro pelo link ou por inclusão feita pela indústria. A resposta troca a regra do ADR 0020 do original (um CNPJ por indústria) (R03) | `RetailerCompany` e a ligação da empresa com a indústria (relação 7), uma ligação por par |
| P7 | O pedido não é feito só por combo: o varejista também pede item avulso, na quantidade que escolher (R14) | `CartItem` e `OrderItem` guardam um combo ou um produto, nunca os dois (seção Preço do combo e do produto) |
| P8 | O varejista edita e finaliza o carrinho até o prazo: por padrão, 6 horas depois do fim da live. A indústria pode definir uma data limite de até 7 dias depois do fim da live, que vale no lugar do prazo padrão. Depois do prazo, o carrinho não pode mais ser finalizado e continua gravado no banco, ligado ao acesso do varejista e à live, para análise. Só o carrinho finalizado pelo varejista vira pedido (R15, R16). Prazo reescrito em 30/11/2026, confirmado pelo Tech Lead em 30/11/2026 | `Cart` e o ciclo do carrinho (seção Ciclos de vida) |
| P9 | A indústria liga ou desliga o carrinho abandonado em cada live. Ligado, o carrinho conta como abandonado na metade do período entre o fim da live e o prazo da P8 (com o prazo padrão, 3 horas depois do fim), ou num momento que a indústria escolher antes do prazo. A indústria escolhe os canais (WhatsApp e e-mail) e o número de lembretes, e a tela mostra o custo e as consequências da escolha. O lembrete serve para o varejista finalizar o carrinho dentro do prazo da P8. **Resposta reescrita em 30/11/2026, confirmada pelo Tech Lead em 02/12/2026 (R17).** O intervalo entre os lembretes depende da P9, e a pergunta continua em aberto | Seção Carrinho abandonado e `Live`. Intervalo: seção Decisões em aberto |
| P10 | Várias lives ao mesmo tempo, de indústrias diferentes. Não são vários ângulos da mesma live. A conta do Panda Video é uma só, da LiveShop Turbo. Quem cria a transmissão depende da P10 e do teste da E1-05 | `Live` guarda uma referência da transmissão. A conta única fica sem coluna: nenhuma tabela guarda conta do Panda Video por indústria |
| P11 | O comentário anônimo esconde o autor só dos outros varejistas da live. O moderador vê quem escreveu: o Admin, a equipe da LiveShop Turbo que dá assistência durante a live, e também o usuário da indústria dona da live (resposta de 30/11/2026, confirmada pelo Tech Lead em 30/11/2026). Antes da publicação só age o filtro de palavrões e de palavras inapropriadas, e a moderação acontece depois da publicação, feita pelo Admin (R26, R27) | `LiveComment` e o ciclo do comentário |
| P16 | O varejista só entra na live em que a empresa dele tem inscrição. A empresa tem um cadastro só, e cada live exige uma inscrição, feita pelo meio que a indústria ou o representante oferecem, com a origem gravada nela (R10, R13) | `LiveEnrollment` e `RetailerAccess`, que só existe numa live em que a empresa tem inscrição |
| P17 | O combo tem produtos, e cada produto pode ter no combo um desconto próprio sobre o preço único dele (R14) | Seção Preço do combo e do produto |

## Entidades

São 19, com o nome da coluna "Nome no código" do `CLAUDE.md` §4. O item avulso não é uma tabela: é um `CartItem` ou um `OrderItem` com um `Product` no lugar do `Combo`. A coluna "Campos que definem a regra" lista só o que sustenta uma regra, e não o esquema inteiro. Os campos pessoais são só os da lista da R30. Cada tabela de uma indústria carrega o identificador da indústria (explicado na seção Relações).

### Quem entra

| Nome no código | O que é | Campos que definem a regra | Regras |
| --- | --- | --- | --- |
| `Industry` | A empresa fornecedora, unidade de isolamento dos dados | Nome fantasia, CNPJ único, estado ativa ou desativada | R09, R32: só o Admin ativa ou desativa, e o banco recusa a mudança vinda de outro usuário |
| `IndustryUser` | Pessoa que entra por e-mail e senha em nome de uma indústria | E-mail único, nome, hash da senha, uma indústria, estado de bloqueio, marca de exclusão com data | R04, R05 (só existe depois do convite aceito), R08 (bloqueio corta o acesso na hora, exclusão só marca), R31, R32 (só o Admin muda indústria e bloqueio, também no banco) |
| `AdminUser` | Pessoa da LiveShop Turbo que entra por e-mail e senha | E-mail único, nome, hash da senha. Sem indústria | R04, R08, R31. O que o Admin acompanha além dos usuários depende da P18 |
| `Representative` | O vendedor da indústria: só um cadastro, sem acesso à plataforma | Indústria, nome, telefone, e-mail, UF (a região se deriva dela) | R06 (sem login, rota nem permissão), R09 |
| `RegistrationLink` | O endereço em que o varejista se cadastra e se inscreve numa live | Indústria, representante (vazio no link geral), código único | R13 (é um dos meios de inscrição). A live escolhida vai no endereço, e não na linha do link |

### Empresa varejista, acesso e inscrição

| Nome no código | O que é | Campos que definem a regra | Regras |
| --- | --- | --- | --- |
| `RetailerCompany` | A empresa compradora, identificada pelo CNPJ. Uma só linha por CNPJ, mesmo em várias indústrias | CNPJ único com 14 dígitos (os dígitos verificadores são conferidos pela API), nome fantasia, UF e a região derivada dela, contato (nome, e-mail, telefone) | R03, R11 (a região escolhe o preço), R30. O contato vale o da última atualização (decisão do Pedro de 01/12/2026, confirmada pelo Tech Lead em 02/12/2026). A empresa atualiza o contato pelo painel (nome, e-mail e telefone), e nome, CNPJ e UF só se veem (decisão do Pedro de 02/12/2026, confirmada pelo Tech Lead em 03/12/2026, seção "O painel da empresa varejista e a criação do acesso") |
| `RetailerAccess` | Cada vez que o varejista abre uma live, pelo painel ou pelo endereço da live, depois de entrar com o CNPJ. Uma empresa tem vários, e cada um é de uma live só | Código único, empresa, live, indústria (a da live), IP, localização, navegador, data e hora da abertura da live | R01, R02, R10 e R13 (só existe numa live em que a empresa tem inscrição: chave estrangeira composta para a inscrição), R12, R30. A indústria lê os acessos das lives dela pela live do acesso (R34). Acesso de uma live só: decisão do Pedro de 02/12/2026, confirmada pelo Tech Lead em 02/12/2026 (seção "O acesso é de uma live só"). Criação ao abrir a live: decisão do Pedro de 02/12/2026, confirmada pelo Tech Lead em 03/12/2026 (seção "O painel da empresa varejista e a criação do acesso") |
| `LiveEnrollment` | A inscrição de uma empresa varejista numa live | Empresa, live, indústria (a mesma da live), origem, representante ou link de cadastro quando a origem for um deles, valor do UTM quando a origem for UTM, data. Uma por empresa e live | R10, R12, R13. A origem é uma só e nunca muda (gatilho no banco). A lista de origens é aberta: representante, link geral, inclusão manual, planilha do Google, UTM |

### Live e oferta

| Nome no código | O que é | Campos que definem a regra | Regras |
| --- | --- | --- | --- |
| `Live` | A apresentação ao vivo de uma indústria | Indústria, título, horário agendado, referência da transmissão, estado, data e hora do início real e do fim real, data limite do carrinho, carrinho abandonado ligado ou desligado, canais e número de lembretes, momento escolhido para a marca de abandono | R16, R17, R21 (rascunho só com título, publicação com título, horário e transmissão), R22, R12. Como a transmissão é criada depende da P10 |
| `Combo` | O conjunto de produtos que a indústria oferece | Indústria, nome, descrição, imagem, status calculado (ativo ou inativo) | R23 (o status é calculado pelas lives vinculadas e a gravação direta é recusada), R11, R14, R19 (salvar combo grava combo, vínculos e preços por região numa transação) |
| `Product` | O que a indústria vende, dentro de um combo ou sozinho | Indústria, nome, descrição, imagem, preço único | R14: mesmo preço em qualquer situação e em qualquer região. O produto sozinho só aparece numa live se a indústria o expôs nela |

### Carrinho e pedido

| Nome no código | O que é | Campos que definem a regra | Regras |
| --- | --- | --- | --- |
| `Cart` | O que um acesso seleciona na live dele, salvo e editável | Acesso, live e indústria (as do acesso, repetidas com chave composta), estado (aberto, finalizado, expirado), data da marca de abandono (vazia até a marca), versão (número que sobe a cada edição do carrinho; decisão do Pedro de 02/12/2026, confirmada pelo Tech Lead em 03/12/2026, seção "Os carrinhos da empresa no painel") | R15 (o carrinho continua ligado ao acesso que o criou e à live, mesmo quando a empresa o edita ou finaliza pelo painel), R16, R17, R10 (a inscrição da empresa na live está garantida pelo acesso) |
| `CartItem` | Uma linha do carrinho | Carrinho, combo ou produto (um dos dois), quantidade maior que zero | R14. Não guarda preço: o servidor calcula a cada leitura (R18) |
| `Order` | O carrinho finalizado, com o preço congelado. É intenção de compra, não venda | Empresa, live, indústria, estado (em negociação, convertido, cancelado, abandonado), data de criação. Uma por empresa e live. O total é a soma dos itens e não é coluna | R12, R15, R18, R19, R20, R33. Estados: decisão do Pedro de 01/12/2026, confirmada pelo Tech Lead em 02/12/2026 (responde a P20) |
| `OrderItem` | Uma linha do pedido | Pedido, combo ou produto (um dos dois), quantidade, preço unitário congelado, acesso do carrinho finalizado, carrinho de origem | R14, R18, R33. Só inserção: o pedido recebe linhas novas e nunca atualiza uma gravada |

### Comentário, presença, exibição e notificação

| Nome no código | O que é | Campos que definem a regra | Regras |
| --- | --- | --- | --- |
| `LiveComment` | O texto que um varejista escreve numa live | Acesso autor (gravado sempre), live e indústria (as do acesso), texto, marca de anônimo, estado (barrado, publicado, removido), data e hora | R26, R27, R30, R31 (o texto nunca vai para log). Só o varejista comenta, pelo acesso. Admin, usuário da indústria e representante não comentam (decisão do Pedro de 01/12/2026, confirmada pelo Tech Lead em 02/12/2026). O comentário barrado e o removido só o Admin lê (decisão do Pedro de 02/12/2026, confirmada pelo Tech Lead em 03/12/2026) |
| `LivePresence` | O registro de que um acesso assiste a uma live | Acesso, live e indústria (as do acesso), entrada, data do último sinal, saída | R25: no máximo uma presença aberta por acesso, e o fechamento é automático quando o sinal para. Quem assiste pelo link de exibição não gera presença |
| `LiveViewingLink` | O endereço que abre a live sem login e sem interação | Live (no máximo um por live), valor único do endereço, data de geração | R24: gerar um novo troca o valor e derruba o anterior na hora |
| `Notification` | Cada mensagem de WhatsApp ou de e-mail | Indústria, canal, tipo, destinatário, endereço de destino congelado (cópia do e-mail ou do telefone da lista da R30, feita no momento do envio, proposta 17 de Decisões tomadas), chave de envio única, estado do envio, tentativas, origem (pedido, carrinho ou inscrição na live) | R28: a mesma chave nunca envia duas vezes, e o envio nunca acontece dentro da chamada que o originou. O provedor de e-mail está em `docs/stack.md`. O WhatsApp é pela Unnichat |

O estado do envio da `Notification` segue o do original (pendente, enviando, enviado, falhou, descartado, e o estado de entrega do WhatsApp, linhas 9.1 e 9.9 do inventário). O ciclo de envio não é um dos quatro deste documento e será escrito com o motor de notificação.

## Preço do combo e do produto

Aprovado pelo Tech Lead em 01/12/2026, por meio do Pedro. Esta decisão **muda a linha 5.4 do inventário**: no original o preço base do combo era digitado pela indústria (`preco_sugerido`), e o produto não tinha preço.

- O `Product` tem um preço único. O item avulso custa esse preço para todas as regiões (R14).
- No combo, cada produto tem quantidade e um desconto próprio, de 0% a 100%.
- O preço base do combo é calculado: soma de (quantidade × preço do produto × (1 menos o desconto do produto no combo)) de todos os produtos do combo.
- O preço por região é um valor absoluto, de uma linha por combo e região, e substitui o preço base para o varejista daquela região. São cinco regiões, derivadas da UF (norte, nordeste, centro-oeste, sudeste e sul).
- O varejista recebe o preço da região dele. Recebe o preço base em três casos: combo sem preço por região, varejista sem região, ou região sem preço cadastrado (R11). Ele nunca recebe a tabela das outras regiões.
- O preço do pedido fica congelado no `OrderItem` no momento da finalização (R18). O `CartItem` e o carrinho aberto usam sempre o preço do momento. Mudar o preço do produto muda o preço base dos combos que o contêm e o carrinho aberto, e nunca muda um pedido já finalizado.
- O link de exibição mostra o preço base (R24).

## O acesso é de uma live só

**Decisão do Pedro de 02/12/2026, confirmada pelo Tech Lead em 02/12/2026.** Cada acesso do varejista serve a uma live só, e o `RetailerAccess` grava a live. A empresa abre um acesso novo para cada live em que tem inscrição e pode estar em várias lives ao mesmo tempo, cada uma por um acesso diferente. A decisão troca a de 01/12/2026, em que o acesso não gravava indústria nem live. O que muda no modelo:

- **A inscrição vira condição do acesso.** Uma chave estrangeira composta (empresa, live) liga o acesso à `LiveEnrollment`: só existe acesso numa live em que a empresa tem inscrição (R10, R13). O acesso grava também a indústria da live, por chave composta (live, indústria), como toda tabela de indústria (R12).
- **A indústria lê os acessos pela live deles.** A indústria vê os acessos das lives dela diretamente pela live do acesso (R34), tenha o acesso presença ou carrinho ou não.
- **Carrinho, presença e comentário chegam à empresa e à live pelo acesso.** A coluna da empresa sai dessas três tabelas: o acesso já a diz, e nenhuma leitura precisa dela ali. As colunas da live e da indústria continuam, por dois motivos: a leitura por live é a principal de cada uma (o fluxo de comentários, a contagem de presentes, o prazo e a marca de abandono do carrinho), e a indústria filtra as linhas dela sem passar pelo acesso (R09). Uma chave estrangeira composta (acesso, live, indústria) para o acesso impede que a live ou a indústria copiadas sejam diferentes das do acesso. Esta escolha de desenho é a decisão 3 do Pedro de 02/12/2026, confirmada pelo Tech Lead em 03/12/2026, em "Decisões tomadas".
- **Os índices passam a ser por acesso.** No máximo um carrinho aberto por acesso (relação 17) e uma presença aberta por acesso (relação 24), porque o acesso já é de uma live só.
- **A R33 continua.** Os acessos da mesma empresa na mesma live somam no mesmo pedido. Os acessos da mesma empresa em lives diferentes dão um pedido em cada live.
- **A regra de no máximo uma live ao vivo por indústria continua.** A mesma empresa pode estar ao mesmo tempo em lives ao vivo de indústrias diferentes, cada uma por um acesso.

## O painel da empresa varejista e a criação do acesso

**Decisão do Pedro de 02/12/2026, confirmada pelo Tech Lead em 03/12/2026.** Ao entrar com o CNPJ (R01), o varejista vai para o painel da empresa varejista, a tela (em inglês *dashboard*) que a empresa vê ao entrar. O painel não é entidade: não tem tabela nem nome de código. É uma leitura da empresa, das inscrições (`LiveEnrollment`), das lives, dos acessos e dos carrinhos dela, e tem três partes: as lives, os carrinhos da empresa e os dados da empresa. A entrada com o CNPJ tem dois momentos, e o `RetailerAccess` só nasce no segundo:

1. **Entrada: o painel.** O varejista digita o CNPJ, e a API abre o painel. **Entrar no painel não grava nada**: nem acesso, nem IP, localização ou navegador. A parte das lives lista só as lives em que a empresa tem inscrição (R10, R13) e que estão nos estados da tabela abaixo. Exemplo: a empresa X entra, e o painel mostra as lives A, B e C.
2. **Abertura: o acesso.** Ao abrir uma live, a partir do painel ou do endereço da live, o varejista entra nela, e a API cria o acesso (`RetailerAccess`), com código único e o IP, a localização e o navegador daquela abertura (R02). Cada live aberta gera um acesso: a mesma pessoa pode abrir A, B e C ao mesmo tempo, com três acessos, e quem abre a mesma live de novo ganha outro acesso. Quem chega pelo endereço da live sem ter passado pelo painel digita o CNPJ primeiro, e a API abre o acesso para a live do endereço. Se a empresa não tem inscrição nela ou o estado não permite, a API recusa e mostra o painel.

| Estado da live | Aparece no painel e aceita acesso novo | Por quê |
| --- | --- | --- |
| Rascunho | Não | Ainda não foi publicada (R21) |
| Agendada | Sim | É a sala de espera |
| Ao vivo | Sim | É a transmissão |
| Encerrada, dentro do prazo do carrinho (R16) | Sim | O varejista edita e finaliza o carrinho |
| Encerrada, depois do prazo | Não | O carrinho não pode mais ser finalizado (R16) |
| Cancelada | Não | A live não vai acontecer |

- **Quem confere.** O banco garante a inscrição (chave estrangeira composta da relação 8). O estado da live depende da hora, e a API o confere a cada abertura. Passado o prazo do carrinho, a live sai da lista do painel e não aceita acesso novo.
- **R07.** A live que o varejista escolhe chega à API só na chamada que abre a live, e o carrinho que ele escolhe chega só nas chamadas do painel. Nos dois casos a API confere o dono do recurso, e a identidade vem do JWT: o do painel identifica só a empresa, e o do acesso identifica o acesso e a live (`docs/stack.md`, linha Autenticação e §2.2). A R07 trata de quem chama e do tipo de pessoa, e a live ou o carrinho escolhido não é nenhum dos dois.
- **R10 e R34.** O painel mostra à empresa só as lives, os carrinhos e os dados dela, sem dado de outro varejista. A indústria lê os acessos das lives dela, mesmo o acesso que só chegou à sala de espera. O painel em si ela não lê.
- **R25.** O painel e a abertura da live não geram presença. A presença é gravada por acesso e fecha sozinha quando o sinal para (relação 24).
- **O que o painel não grava.** Entrar com o CNPJ e não abrir live nenhuma não grava nada, e por isso a R02 passa a dizer "cada live aberta" (mudança 10 da última seção). O painel só grava quando o varejista edita ou finaliza um carrinho ou atualiza o contato, e cada uma dessas ações é descrita abaixo.

### Os carrinhos da empresa no painel

**Decisão do Pedro de 02/12/2026, confirmada pelo Tech Lead em 03/12/2026.** O painel mostra os carrinhos de todos os acessos da empresa, em qualquer estado (aberto, finalizado ou expirado) e em qualquer live dela. O varejista edita e finaliza o carrinho aberto até o prazo (R16), sem precisar abrir a live de novo. Isso resolve o caso em que a pessoa abre a live de novo: ela ganha um acesso novo e um carrinho novo, e o carrinho do acesso anterior continua aberto. Pelo painel a empresa edita e finaliza esse carrinho, e ele não fica sem quem o edite.

- **O carrinho continua ligado ao acesso que o criou e à live (R15).** Editar ou finalizar pelo painel não muda o acesso do carrinho.
- **O item do pedido guarda o acesso do carrinho finalizado** (R33, na forma da seção "Pedido único da empresa na live": cada linha guarda o acesso). Finalizado pelo painel, o carrinho do acesso A1 grava as linhas do pedido com o acesso A1, e não com um acesso novo, porque o painel não cria acesso.
- **O histórico registra que foi pelo painel.** A edição e a finalização pelo painel gravam uma linha no histórico de transição de estado (`StateTransition`, seção Ciclos de vida), com quem fez igual a "empresa varejista, pelo painel" e o identificador da empresa. A edição pela live não grava linha, como antes.
- **Editar inclui** mudar a quantidade, tirar um item e acrescentar um combo ou um item avulso que a live do carrinho expõe, e a indústria do carrinho é a do combo ou do produto (R12). O preço da região da empresa é calculado no servidor a cada leitura (R11), o do item avulso é o único do produto (R14), e o preço do pedido só fica congelado na finalização (R18).
- **Finalizar** segue as mesmas conferências da finalização pela live: antes do prazo, com pelo menos um item, com o pedido da empresa na live fora de um estado final, e numa transação que grava o pedido e as linhas (R19, R33).
- **O painel não cria carrinho.** O carrinho nasce com o acesso, ao abrir a live, e a entrada no painel não grava nada. Quem quer um carrinho novo, depois de finalizar o anterior, abre a live.
- **Depois do prazo** o painel ainda mostra o carrinho, que continua gravado (R15), e recusa a edição e a finalização (R16).
- **Quem confere.** Toda chamada do painel que traz um carrinho confere que o acesso dele é de uma empresa igual à do token, e a que traz uma live confere a inscrição da empresa (R07, R10).

**Duas edições ao mesmo tempo no mesmo carrinho (decisão do Pedro de 02/12/2026, confirmada pelo Tech Lead em 03/12/2026).** Uma pessoa edita o carrinho pelo painel e outra, do mesmo acesso, o edita pela live, ao mesmo tempo. A regra:

- A API grava uma alteração de cada vez no mesmo carrinho, na ordem em que chegam, e cada alteração (mudar a quantidade, tirar ou acrescentar um item) vale na hora. Se as duas mexem no mesmo item, a última a chegar vence.
- A finalização confere a versão do carrinho que a tela mostrava. Se outra alteração mudou o carrinho depois, a API recusa a finalização e devolve o carrinho atual, e o varejista confirma de novo. Assim ninguém finaliza um carrinho diferente do que viu.
- Uma edição que chega depois da finalização é recusada, porque o carrinho finalizado é final.

A alternativa descartada era a última alteração vencer em tudo, sem coluna de versão: mais simples, mas o varejista poderia finalizar um carrinho diferente do que viu, com o preço congelado de outro conteúdo (R18).

### Os dados da empresa no painel

**Decisão do Pedro de 02/12/2026, confirmada pelo Tech Lead em 03/12/2026.** O painel mostra o nome, o CNPJ, a UF e o contato da empresa (`RetailerCompany`). O varejista pode atualizar o contato (nome, e-mail e telefone), e vale o da última atualização (decisão do Pedro de 01/12/2026, confirmada pelo Tech Lead em 02/12/2026). Nome, CNPJ e UF são só para ver, e a API recusa a mudança deles pelo painel. A empresa cujo contato muda é a do token do painel, nunca outra que a chamada indique (R07).

## Relações

### Diagrama

O diagrama (que o GitHub desenha) mostra as 19 entidades. As tabelas de apoio sem nome no `CLAUDE.md` §4 estão na tabela de relações e na seção "Conceitos sem linha no vocabulário". **Em caso de diferença entre o diagrama e a tabela, vale a tabela** (decisão do Pedro de 01/12/2026, confirmada pelo Tech Lead em 02/12/2026). O Pedro vai avaliar o diagrama e pode pedir mudança.

```mermaid
erDiagram
    Industry ||--o{ IndustryUser : "tem"
    Industry ||--o{ Representative : "cadastra"
    Industry ||--|{ RegistrationLink : "tem"
    Representative |o--|| RegistrationLink : "tem o seu"
    RetailerCompany }o--|{ Industry : "ligação (base de varejistas)"
    RetailerCompany ||--o{ RetailerAccess : "tem"
    Live ||--o{ RetailerAccess : "recebe"
    LiveEnrollment ||--o{ RetailerAccess : "dá entrada"
    RetailerCompany ||--o{ LiveEnrollment : "se inscreve"
    Live ||--o{ LiveEnrollment : "recebe"
    RegistrationLink |o--o{ LiveEnrollment : "origem"
    Industry ||--o{ Live : "cria"
    Industry ||--o{ Combo : "cria"
    Industry ||--o{ Product : "cadastra"
    Live }o--o{ Combo : "vínculo"
    Live }o--o{ Product : "exposição fora de combo"
    Product }|--o{ Combo : "compõe, com quantidade e desconto"
    RetailerAccess ||--o{ Cart : "monta"
    Cart ||--o{ CartItem : "tem"
    Combo |o--o{ CartItem : "é o item"
    Product |o--o{ CartItem : "é o item avulso"
    RetailerCompany ||--o{ Order : "tem, no máximo um por live"
    Live ||--o{ Order : "recebe"
    Order ||--|{ OrderItem : "tem"
    Cart ||--o{ OrderItem : "origem da linha"
    RetailerAccess ||--o{ OrderItem : "do carrinho finalizado"
    Combo |o--o{ OrderItem : "é o item"
    Product |o--o{ OrderItem : "é o item avulso"
    RetailerAccess ||--o{ LiveComment : "escreve"
    RetailerAccess ||--o{ LivePresence : "gera"
    Live ||--o| LiveViewingLink : "tem"
    Industry ||--o{ Notification : "dona de"
    Order |o--o{ Notification : "origina"
    Cart |o--o{ Notification : "origina o lembrete"
    LiveEnrollment |o--o{ Notification : "origina"
    RetailerCompany |o--o{ Notification : "destinatária"
    Representative |o--o{ Notification : "destinatário"
    AdminUser {
        string email
    }
```

O `AdminUser` não tem relação com a indústria. O que ele acompanha das lives e da analytics depende da P18. O carrinho, o comentário e a presença chegam à live pelo acesso, e por isso o diagrama não os liga direto à live (as colunas da live existem, com chave composta, e estão nas relações 17, 23 e 24).

### Regra de construção das chaves (R09, R12)

1. Toda tabela de uma indústria tem a coluna da indústria: `IndustryUser`, `Representative`, `RegistrationLink`, a ligação da empresa com a indústria, `Live`, `Combo`, `Product`, `LiveEnrollment`, `RetailerAccess`, `Cart`, `Order`, `OrderItem`, `CartItem`, `LiveComment`, `LivePresence`, `LiveViewingLink` e `Notification`.
2. Duas tabelas de indústria só se ligam por chave estrangeira composta (identificador do registro e indústria). Ligar uma live da indústria A a um combo da B é recusado pelo banco, sem passar pela API (R12).
3. `RetailerCompany` não pertence a uma indústria: a empresa pode estar na base de várias (R03), e a indústria chega a ela pela ligação e pela inscrição (R09, R34). O `RetailerAccess` pertence a uma live e, por ela, a uma indústria, e a indústria chega aos acessos pela live deles (R34).
4. A empresa só faz acesso, e por ele carrinho, comentário e presença, numa live em que tem inscrição (R10): o `RetailerAccess` carrega a empresa e a live, e uma chave estrangeira composta aponta para a inscrição. O `Cart`, o `LiveComment` e a `LivePresence` carregam o acesso, a live e a indústria, e uma chave estrangeira composta (acesso, live, indústria) aponta para o acesso. O `Order` carrega a empresa e a live, e uma chave estrangeira composta aponta para a inscrição.

### Tabela de relações

| Nº | De | Para | Quantos de cada lado | Restrição no banco |
| --- | --- | --- | --- | --- |
| 1 | `Industry` | `IndustryUser` | `Industry` 1 : 0..N `IndustryUser` | Chave estrangeira obrigatória. Gatilho recusa a mudança de indústria ou de bloqueio feita pelo próprio usuário (R32) |
| 2 | `Industry` | Convite do usuário da indústria (nome de código em "Conceitos sem linha no vocabulário") | `Industry` 1 : 0..N convites. Convite 0..1 : 1 `IndustryUser` (o convite aceito gera o usuário). `AdminUser` 1 : 0..N convites | O usuário só existe com convite aceito (R05). O convite tem validade e uso único |
| 3 | `AdminUser` | Histórico de alterações de usuário (nome de código em "Conceitos sem linha no vocabulário") | `AdminUser` 1 : 0..N linhas de histórico. Cada linha tem 1 usuário alterado (`IndustryUser`) | Apenas inserção. Só o Admin lê (R08) |
| 4 | `Industry` | `Representative` | `Industry` 1 : 0..N `Representative` | Chave estrangeira obrigatória. Sem tabela de usuário, de senha nem de entrada ligada ao representante (R06) |
| 5 | `Industry` | `RegistrationLink` | `Industry` 1 : 1..N `RegistrationLink` | Um link geral por indústria (índice único parcial onde o representante é vazio) |
| 6 | `Representative` | `RegistrationLink` | `Representative` 0..1 : 1 `RegistrationLink` (cada link tem 0 ou 1 representante, e cada representante tem exatamente 1 link) | Índice único no representante. Representante e link da mesma indústria (R12). O código do link é único |
| 7 | `RetailerCompany` | `Industry`, pela ligação da empresa com a indústria (nome de código em "Conceitos sem linha no vocabulário") | `RetailerCompany` 0..N : 1..N `Industry`. Dos lados da ligação: empresa 1 : 1..N ligações, indústria 1 : 0..N ligações | Uma ligação por par empresa e indústria (índice único). A ligação não guarda origem (decisão do Pedro de 01/12/2026, confirmada pelo Tech Lead em 02/12/2026). Gravada junto com a empresa, numa transação (R19) |
| 8 | `RetailerCompany`, `Live` | `RetailerAccess` | `RetailerCompany` 1 : 0..N `RetailerAccess`. `Live` 1 : 0..N `RetailerAccess`. O acesso tem exatamente 1 empresa e 1 live, e por ela 1 indústria (R01, R02) | O código do acesso é único e nunca se repete. Chave estrangeira composta (empresa, live) para a inscrição da relação 9: só existe acesso numa live em que a empresa tem inscrição (R10, R13). Chave estrangeira composta (live, indústria): a indústria do acesso é a da live (R12). A API só cria o acesso, pelo painel ou pelo endereço da live, com a live agendada, ao vivo ou encerrada dentro do prazo do carrinho (seção "O painel da empresa varejista e a criação do acesso"). Decisão do Pedro de 02/12/2026, confirmada pelo Tech Lead em 02/12/2026, para o acesso de uma live só |
| 9 | `RetailerCompany`, `Live` | `LiveEnrollment` | `RetailerCompany` 1 : 0..N `LiveEnrollment`. `Live` 1 : 0..N `LiveEnrollment`. Uma inscrição tem 1 empresa e 1 live | Índice único (empresa, live). Chave estrangeira composta para a live e para a ligação da empresa com a indústria: a empresa só se inscreve em live de indústria em cuja base está (R12). Gatilho recusa a mudança da origem (R13). É a inscrição que o acesso aponta (relação 8) |
| 10 | `RegistrationLink` | `LiveEnrollment` (a origem) | `RegistrationLink` 0..1 : 0..N `LiveEnrollment` | Verificação: origem representante ou link geral exige o link de cadastro, as outras origens não o têm, e só a origem UTM tem valor de UTM. A inscrição pelo link do representante grava o link dele, e a pelo link geral grava o link geral (R13) |
| 11 | `Industry` | `Live` | `Industry` 1 : 0..N `Live` | Índice único parcial: no máximo uma live ao vivo por indústria (decisão do Pedro de 01/12/2026, confirmada pelo Tech Lead em 02/12/2026). Várias lives agendadas são permitidas |
| 12 | `Industry` | `Combo` e `Product` | `Industry` 1 : 0..N `Combo`. `Industry` 1 : 0..N `Product` | Chave estrangeira obrigatória. O `Product` tem preço único e maior ou igual a zero (R14) |
| 13 | `Live` | `Combo`, pelo vínculo do combo com a live (nome de código em "Conceitos sem linha no vocabulário") | `Live` 0..N : 0..N `Combo` | Chave estrangeira composta com a indústria (R12). Gravado junto com o combo, numa transação (R19). O status do combo é recalculado por gatilho (R23) |
| 14 | `Live` | `Product`, pela exposição do produto fora de combo (nome de código em "Conceitos sem linha no vocabulário") | `Live` 0..N : 0..N `Product` | Chave estrangeira composta com a indústria (R12) |
| 15 | `Combo` | `Product`, pelo produto dentro do combo (nome de código em "Conceitos sem linha no vocabulário") | `Combo` 1..N : 0..N `Product`. Cada par traz quantidade (maior que zero) e desconto (de 0% a 100%) | Um produto aparece no máximo uma vez por combo. Chave estrangeira composta com a indústria (R12) |
| 16 | `Combo` | Preço do combo por região (nome de código em "Conceitos sem linha no vocabulário") | `Combo` 1 : 0..5 preços (um por região) | Índice único (combo, região). Valor absoluto maior ou igual a zero. Gravado junto com o combo (R19) |
| 17 | `RetailerAccess` | `Cart` | `RetailerAccess` 1 : 0..N `Cart`. O carrinho tem exatamente 1 acesso e, por ele, 1 live | Índice único parcial: no máximo um carrinho aberto por acesso. Chave estrangeira composta (acesso, live, indústria): a live e a indústria do carrinho são as do acesso. A inscrição da empresa na live (R10) já está garantida pelo acesso |
| 18 | `Cart` | `CartItem` | `Cart` 1 : 0..N `CartItem` (a finalização exige pelo menos 1) | Verificação: combo ou produto, nunca os dois nem nenhum. Quantidade maior que zero. Combo ou produto da mesma indústria da live (R12). Um combo ou produto aparece uma vez por carrinho |
| 19 | `Combo`, `Product` | `CartItem` e `OrderItem` | `Combo` 0..1 : 0..N itens. `Product` 0..1 : 0..N itens. Cada item tem exatamente 1 dos dois | Verificação de um dos dois. Chave estrangeira composta com a indústria |
| 20 | `RetailerCompany`, `Live` | `Order` | `RetailerCompany` 1 : 0..N `Order` (no máximo 1 por live). `Live` 1 : 0..N `Order`. O pedido tem 1 empresa e 1 live | Índice único (empresa, live) (R33). Chave estrangeira composta para a inscrição (R10, R12) |
| 21 | `Order` | `OrderItem` | `Order` 1 : 1..N `OrderItem` | O pedido nasce com as linhas da primeira finalização, numa transação (R19). A aplicação só insere linhas, nunca atualiza nem apaga (decisão do Pedro de 01/12/2026, confirmada pelo Tech Lead em 02/12/2026) |
| 22 | `Cart`, `RetailerAccess` | `OrderItem` | `Cart` 1 : 0..N `OrderItem`. `RetailerAccess` 1 : 0..N `OrderItem`. Cada linha tem 1 carrinho e 1 acesso | Chave estrangeira composta (carrinho, acesso): o acesso da linha é o do carrinho. O banco confere que a empresa e a live do pedido são as do acesso da linha |
| 23 | `RetailerAccess` | `LiveComment` | `RetailerAccess` 1 : 0..N `LiveComment`. O comentário tem exatamente 1 acesso autor e, por ele, 1 live | O autor é gravado sempre, também no anônimo (R26). Chave estrangeira composta (acesso, live, indústria): a live e a indústria do comentário são as do acesso. A inscrição (R10) está garantida pelo acesso |
| 24 | `RetailerAccess` | `LivePresence` | `RetailerAccess` 1 : 0..N `LivePresence`. A presença tem exatamente 1 acesso e, por ele, 1 live | Índice único parcial: no máximo uma presença aberta (sem saída) por acesso (R25). Chave estrangeira composta (acesso, live, indústria): a live e a indústria da presença são as do acesso. A inscrição (R10) está garantida pelo acesso |
| 25 | `Live` | `LiveViewingLink` | `Live` 1 : 0..1 `LiveViewingLink`. O link tem exatamente 1 live | Índice único na live e no valor do endereço. Gerar novo substitui o valor (R24) |
| 26 | `Industry` | `Notification` | `Industry` 1 : 0..N `Notification` | Índice único na chave de envio (R28). A origem é exatamente uma entre pedido, carrinho e inscrição na live, da mesma indústria. O destinatário é exatamente um entre empresa varejista e representante |
| 27 | Qualquer entidade dos quatro ciclos | Histórico de transição de estado (nome de código em "Conceitos sem linha no vocabulário") | 1 live, carrinho, pedido ou comentário : 0..N linhas de histórico. Cada linha tem 1 entidade | Apenas inserção. A coluna da indústria existe para a leitura respeitar a R09. **Não há chave estrangeira para a entidade, então a restrição de indústria do histórico fica na API** (decisão do Pedro de 01/12/2026, confirmada pelo Tech Lead em 02/12/2026) |
| 28 | Sem relação | Tentativa de cadastro (nome de código em "Conceitos sem linha no vocabulário") | Nenhuma entidade de cada lado: nenhuma aponta para ela, e ela não aponta para nenhuma. Guarda IP, CNPJ e data | O teto por IP e por CNPJ e a limpeza periódica (R29) |

### Do CNPJ às indústrias

O caminho da empresa até as indústrias é este: **empresa (CNPJ) → ligações → indústrias** (quem está na base de quem), **empresa → inscrições → lives** (em que lives pode entrar) e **empresa → acessos → live → indústria** (cada acesso é de uma live só).

Exemplo: a empresa X (um CNPJ, uma linha de `RetailerCompany`) está na base das indústrias P e Q (relação 7, duas ligações). Ela tem inscrição na live L1 da P e na live L2 da Q (relação 9), e as duas lives estão ao vivo ao mesmo tempo, porque são de indústrias diferentes. A live L3 da P é uma live em que X não tem inscrição. Uma pessoa de X entra com o CNPJ, e o painel da empresa mostra L1 e L2, e não L3 (R10), sem gravar nada. Ela abre L1, e o sistema grava o acesso A1 (com L1). Outra pessoa de X entra com o CNPJ, abre L2 e grava o acesso A2 (com L2). Uma terceira pessoa abre L1 e grava o acesso A3 (com L1). Os três acessos existem ao mesmo tempo, cada um numa live (relação 8). Nenhum acesso de X pode ser gravado em L3 (R10).

A indústria P vê da empresa X o nome, o CNPJ, a localização e o contato, e os acessos A1 e A3, pela live deles, com os carrinhos de cada um em L1. A indústria Q vê A2 e o carrinho dele em L2. Nenhuma das duas vê o acesso da outra (R34). Um acesso que só passou pela sala de espera também aparece para a indústria dona da live dele. Se A1 e A3 finalizarem carrinhos em L1, as linhas somam no mesmo pedido de X em L1 (R33). O que A2 finalizar em L2 é outro pedido de X, em outra live. No painel, X vê os carrinhos de A1, A2 e A3, e edita pelo painel o de A1, sem abrir L1 de novo: ele continua ligado a A1. O acesso de uma live só é decisão do Pedro de 02/12/2026, confirmada pelo Tech Lead em 02/12/2026, e o painel é decisão do Pedro de 02/12/2026, confirmada pelo Tech Lead em 03/12/2026.

## Ciclos de vida

### Regras que valem para os quatro ciclos

- O estado atual fica na própria linha da entidade. Cada mudança de estado grava uma linha no histórico de transição de estado, numa tabela só, **apenas inserção**, com: indústria, tipo da entidade (live, carrinho, pedido ou comentário), identificador da entidade, estado anterior, estado novo, quem fez (tipo: usuário da indústria, Admin, acesso do varejista, empresa varejista pelo painel ou sistema; e o identificador, que é o da empresa no tipo painel e vazio quando é o sistema) e quando. Decisão do Pedro de 01/12/2026, confirmada pelo Tech Lead em 02/12/2026: a alternativa de uma tabela por ciclo foi descartada para guardar todo registro sem impedimento, como a linha 13.4 do inventário, cuja tabela aqui é a `StateTransition`.
- A criação de live, carrinho e pedido grava a primeira linha de histórico, com o estado anterior vazio. O comentário não grava linha na criação, porque é a tabela de maior volume: o estado inicial, o autor e a data estão na própria linha. As mudanças depois da criação gravam linha (proposta confirmada pelo Tech Lead em 02/12/2026).
- Editar o conteúdo sem mudar o estado (itens do carrinho aberto pela live, dados da live, linhas acrescentadas a um pedido) não é transição e não grava linha de histórico. A exceção é a edição do carrinho pelo painel da empresa, que grava uma linha com o estado anterior e o novo iguais, para o histórico dizer que a edição foi feita pelo painel (decisão do Pedro de 02/12/2026, confirmada pelo Tech Lead em 03/12/2026).
- A transição que não está nas tabelas abaixo é recusada.
- O status calculado do combo (R23) não é um ciclo: é uma regra de cálculo, explicada no final desta seção.

### Live

Estados: **rascunho**, **agendada**, **ao vivo**, **encerrada** e **cancelada** (decisão do Pedro de 01/12/2026, confirmada pelo Tech Lead em 02/12/2026).

| Estado de origem | Estado de destino | Quem ou o que faz | Condição | O que fica no histórico |
| --- | --- | --- | --- | --- |
| (criação) | rascunho | Usuário da indústria | Só o título é obrigatório (R21). Publicar logo ao criar grava as duas linhas | Anterior vazio, novo rascunho, o usuário, a data |
| rascunho | agendada | Usuário da indústria, ao publicar | Título, horário e transmissão preenchidos (R21) | Anterior, novo, o usuário, a data |
| rascunho | cancelada | Usuário da indústria | A indústria decide não fazer mais a live | Anterior, novo, o usuário, a data |
| agendada | ao vivo | Sistema, no horário marcado (R22) | O horário chegou e a indústria não tem outra live ao vivo (índice único parcial). Grava o início real | Anterior, novo, sistema, a data |
| agendada | cancelada | Usuário da indústria | A indústria decide não fazer mais a live | Anterior, novo, o usuário, a data |
| ao vivo | encerrada | Usuário da indústria, só à mão (linha 4.8 do inventário) | Confirmação reforçada na tela. Grava o fim real, a partir do qual o prazo do carrinho corre (R16) | Anterior, novo, o usuário, a data |

Encerrada e cancelada são finais. Não existem: agendada para rascunho, ao vivo para cancelada e encerrada para qualquer outro estado.

**Cancelada no original.** O tipo de estado da live do original tem o valor `cancelada`, e o comentário da migration `20260803020100` o descreve como "terminal a partir de qualquer estado anterior a encerrada", o que inclui ao vivo. Nenhum código do original grava esse valor: ele só aparece na leitura. A decisão do Pedro limita a cancelada a rascunho e agendada, e a live ao vivo só termina por encerramento. A mudança de ao vivo para cancelada fica fora, e quem quiser incluí-la propõe ao Tech Lead.

**Consequência do encerramento só à mão.** O prazo do carrinho só corre a partir do fim real (R16), e o fim real só existe quando o usuário da indústria encerra a live. A live que ninguém encerra mantém os carrinhos abertos: o prazo não vence, o carrinho não expira e a marca de abandono não acontece. O encerramento automático não existe no original (linha 4.8) e não entra neste modelo.

**No máximo uma live ao vivo por indústria** (decisão do Pedro de 01/12/2026, confirmada pelo Tech Lead em 02/12/2026). O banco aplica um índice único parcial por indústria sobre as lives no estado ao vivo, e podem existir várias agendadas. A P10 fala de várias lives ao mesmo tempo **de indústrias diferentes**, e a regra é por indústria, como a "live corrente" única do original. A linha 1.4 do inventário diz que ela é uma só por indústria e que M3 muda isso, e a P10 esclareceu que M3 trata de várias lives de indústrias diferentes. **Proposta confirmada pelo Tech Lead em 02/12/2026, para a segunda live que chega ao horário com outra ainda ao vivo:** ela continua agendada, a tela da indústria mostra o aviso, e o sistema a inicia sozinho na primeira verificação depois que a live em andamento for encerrada. Nenhuma live é encerrada pelo sistema.

### Carrinho

Estados: **aberto**, **finalizado** e **expirado** (decisão do Pedro de 01/12/2026, confirmada pelo Tech Lead em 02/12/2026). O carrinho abandonado **não é um estado**: é uma marca com data, explicada na seção Carrinho abandonado, e o carrinho marcado continua aberto e editável até o prazo (R16).

| Estado de origem | Estado de destino | Quem ou o que faz | Condição | O que fica no histórico |
| --- | --- | --- | --- | --- |
| (criação) | aberto | Varejista, pelo acesso | O acesso é de uma live em que a empresa tem inscrição (R10). A live está ao vivo, ou encerrada dentro do prazo (proposta confirmada pelo Tech Lead em 02/12/2026). O acesso não tem outro carrinho aberto | Anterior vazio, novo aberto, o acesso, a data |
| aberto | aberto | Varejista, pela empresa no painel | Edição do carrinho pelo painel (mudar a quantidade, tirar item, acrescentar combo ou item avulso da live), antes do prazo (R16). O acesso do carrinho continua o mesmo | Anterior aberto, novo aberto, a empresa pelo painel, a data |
| aberto | finalizado | Varejista, pelo acesso, ou pela empresa no painel | Antes do prazo (R16), com pelo menos um item. O pedido da empresa na live não está num estado final (proposta confirmada pelo Tech Lead em 02/12/2026). Na mesma transação, cria o pedido ou acrescenta as linhas a ele (R19, R33) | Anterior, novo, o acesso, ou a empresa pelo painel, a data. O pedido e as linhas ficam no `Order` e no `OrderItem` |
| aberto | expirado | Sistema, quando o prazo passa | Prazo vencido sem finalização (R16). O carrinho continua gravado (R15) | Anterior, novo, sistema, a data |

Finalizado e expirado são finais. O carrinho finalizado não se edita: o acesso que quer acrescentar abre um carrinho novo (na live dele, que é uma só), e a finalização dele entra no mesmo pedido da empresa (decisão do Pedro de 01/12/2026, confirmada pelo Tech Lead em 02/12/2026). O painel não cria carrinho: o carrinho novo nasce com o acesso, ao abrir a live. O sistema recusa a finalização depois do prazo mesmo que o carrinho ainda conste aberto, porque a conferência compara a hora da chamada com o prazo.

O prazo é o fim real da live mais 6 horas, ou a data limite que a indústria definiu, de no máximo 7 dias depois do fim real (R16). Como a data limite é validada enquanto o fim real não existe é a proposta 4 da seção Decisões tomadas.

### Pedido

Estados: **em negociação**, **convertido**, **cancelado** e **abandonado**. A decisão do Pedro de 01/12/2026, confirmada pelo Tech Lead em 02/12/2026, **responde a P20**.

| Estado de origem | Estado de destino | Quem ou o que faz | Condição | O que fica no histórico |
| --- | --- | --- | --- | --- |
| (criação) | em negociação | Varejista, pelo acesso do carrinho que faz a primeira finalização da empresa na live, pela live ou pelo painel | O carrinho foi finalizado antes do prazo | Anterior vazio, novo em negociação, o acesso, ou a empresa pelo painel, a data |
| em negociação | convertido | Usuário da indústria, na tela de pedidos | O pedido é da indústria dele | Anterior, novo, o usuário, a data |
| em negociação | cancelado | Usuário da indústria, na tela de pedidos | O pedido é da indústria dele | Anterior, novo, o usuário, a data |
| em negociação | abandonado | Usuário da indústria, na tela de pedidos | A indústria registra que a negociação não foi adiante, por ela ou pelo representante | Anterior, novo, o usuário, a data |

Convertido, cancelado e abandonado são finais. A finalização de outro acesso da empresa com o pedido em negociação **acrescenta linhas sem mudar o estado**. Com o pedido já convertido, cancelado ou abandonado, a proposta, confirmada pelo Tech Lead em 02/12/2026, é **recusar a finalização** com aviso ao varejista: o carrinho continua aberto até o prazo, e a indústria já decidiu o pedido, então ele não recebe linha nova. A alternativa é aceitar a linha e voltar o pedido a em negociação, o que quebra o "estado final".

**Atenção aos dois nomes parecidos.** O pedido **abandonado** é o registro que a indústria faz de que a negociação não foi adiante. Ele não tem relação com o **carrinho abandonado**, que é só a marca com data de um carrinho não finalizado (seção Carrinho abandonado). O pedido abandonado nasceu de um carrinho finalizado, e o carrinho abandonado nunca virou pedido.

### Comentário

Estados: **barrado**, **publicado** e **removido** (decisão do Pedro de 01/12/2026, confirmada pelo Tech Lead em 02/12/2026).

| Estado de origem | Estado de destino | Quem ou o que faz | Condição | O que fica no histórico |
| --- | --- | --- | --- | --- |
| (criação) | publicado | Sistema, pelo filtro de palavrões e de palavras inapropriadas | O texto passa no filtro (R27). O autor é um acesso da live (a empresa tem inscrição nela), e a live está ao vivo (proposta confirmada pelo Tech Lead em 02/12/2026) | Nada: o estado inicial, o autor e a data estão na própria linha |
| (criação) | barrado | Sistema, pelo filtro | O texto tem palavra do filtro (R27). O texto é gravado | Nada: o estado inicial, o autor e a data estão na própria linha |
| publicado | removido | Admin | Moderação depois da publicação (R27). Só o Admin modera | Anterior, novo, o Admin, a data |

Barrado e removido são finais. O comentário **barrado é gravado com o texto**, e **só o Admin o vê** (decisão do Pedro de 02/12/2026, confirmada pelo Tech Lead em 03/12/2026, que fecha a proposta 6): nem o usuário da indústria dona da live nem os varejistas o recebem. Não existe transição de barrado para publicado, porque a R27 só deixa o filtro agir antes da publicação, e depois dela quem modera é o Admin. O comentário **removido** também é gravado com o texto, e **só o Admin o vê**, como o barrado (decisão do Pedro de 02/12/2026, confirmada pelo Tech Lead em 03/12/2026). A R30 lista o texto do comentário entre os dados gravados e a R31 só proíbe o texto em log, então gravar o barrado não fere regra.

Quem vê o comentário publicado: todo varejista da live recebe o texto, e o autor só se o comentário não for anônimo. O Admin e o usuário da indústria dona da live recebem o autor sempre (R26). O autor é gravado em todos os casos.

### Status do combo (R23): regra de cálculo

O `Combo` não tem ciclo. O status é **ativo** quando o combo tem pelo menos uma live vinculada (em qualquer estado da live) e **inativo** quando não tem. A coluna do status existe e é mantida por gatilho no banco: o gatilho impõe o valor calculado quando o combo é gravado, e recalcula quando o vínculo com uma live muda. A gravação direta do status é recusada (decisão do Pedro de 01/12/2026, confirmada pelo Tech Lead em 02/12/2026; linha 5.7 do inventário).

## Carrinho abandonado

O carrinho abandonado é uma marca com data (`Cart`: data da marca de abandono), e não um estado. As regras são da R16 e da R17, e a resposta da P9 foi confirmada pelo Tech Lead em 02/12/2026 (o intervalo entre os lembretes continua aberto).

### Definição verificável

- **O tempo.** O prazo (R16) é o fim real da live mais 6 horas, ou a data limite da indústria. O instante da marca é **a metade do período entre o fim real da live e o prazo**, ou o momento que a indústria escolheu antes do prazo. A indústria escolhe o momento na live.
- **O evento.** Um processo do sistema, que roda de minuto em minuto, grava a marca em todo carrinho que, naquele instante, cumpre as quatro condições: (1) a live tem o carrinho abandonado ligado; (2) o carrinho está **aberto**; (3) o carrinho tem pelo menos um item; (4) o carrinho ainda não tem marca. A marca grava a data do instante em que foi feita.
- **Antes do instante, nada é marcado.** O carrinho de uma live com o abandono desligado nunca é marcado.
- **A marca não muda o carrinho.** Ele continua aberto, editável e finalizável até o prazo (R16). A marca não grava linha no histórico de transição de estado, porque o estado não muda, e a data fica no próprio carrinho.
- **O lembrete.** No instante da marca, o sistema cria as `Notification` do carrinho: só pelos canais e no número que a indústria escolheu (WhatsApp, e-mail ou os dois), cada uma com uma chave de envio única (carrinho e número do lembrete), para a R28. O lembrete serve para o varejista finalizar o carrinho dentro do prazo. O primeiro lembrete sai no instante da marca (proposta confirmada pelo Tech Lead em 02/12/2026). **O intervalo entre os lembretes seguintes depende da P9** (dono: Tech Lead).
- **O lembrete que perde o sentido.** A `Notification` ainda não enviada de um carrinho que foi finalizado ou expirou passa a descartada, e nenhum lembrete sai depois do prazo (proposta confirmada pelo Tech Lead em 02/12/2026).
- **Como verificar.** Um carrinho com data de marca tem de estar numa live com o abandono ligado, ter pelo menos um item, e a data tem de ser igual ou posterior ao instante calculado e anterior ao prazo. Um carrinho aberto, com item, em live com o abandono ligado, depois do instante e sem data de marca, é defeito do processo.
- **A marca só acontece depois do fim real da live** (proposta confirmada pelo Tech Lead em 02/12/2026). Se o momento escolhido pela indústria for anterior ao fim real, a marca acontece no fim real.

### Exemplo 1: prazo padrão

A live termina (fim real) em 10/12/2026 às 12:00. O prazo é 18:00 do mesmo dia (12:00 mais 6 horas). A metade do período é 3 horas, e a marca acontece às **15:00**.

| Carrinho | Situação às 15:00 | Resultado |
| --- | --- | --- |
| K1 | Aberto, 2 itens | Marcado às 15:00 e o lembrete é criado. Finalizado às 17:50: vira pedido, e o lembrete seguinte pendente é descartado |
| K2 | Aberto, nenhum item | Não é marcado (condição 3) |
| K3 | Finalizado às 14:30 | Não é marcado (condição 2) |
| K4 | Aberto, 1 item, ninguém mexe | Marcado às 15:00 e expirado às 18:00, e continua gravado (R15) |

Se a indústria escolher o momento 16:30 em vez da metade, K1 e K4 são marcados às 16:30, e K3 continua sem marca.

### Exemplo 2: data limite da indústria

A live termina em 10/12/2026 às 20:00. A indústria definiu a data limite de 13/12/2026 às 20:00, 3 dias depois (o máximo é 17/12/2026 às 20:00, 7 dias depois). O período é de 72 horas, a metade é 36 horas, e a marca acontece em **12/12/2026 às 08:00**. Se a indústria escolher o momento 12/12/2026 às 18:00, a marca acontece então, que é antes do prazo. Um carrinho aberto com itens às 08:00 de 12/12 é marcado e pode ser finalizado até 13/12/2026 às 20:00, e depois disso expira.

## Pedido único da empresa na live (R33)

**Decisão do Pedro de 01/12/2026, confirmada pelo Tech Lead em 02/12/2026.** Cada finalização **acrescenta** ao pedido da empresa na live as linhas do carrinho daquele acesso. Cada `OrderItem` guarda o acesso do carrinho finalizado, o carrinho de origem e o preço congelado (R18). A finalização feita pelo painel da empresa grava o acesso do carrinho, e não um acesso novo. O mesmo combo vindo de dois acessos vira duas linhas. O pedido só recebe linhas novas, nunca atualiza uma gravada.

**Exemplo.** A empresa Y tem os acessos A4 e A5, os dois na live L4 (duas pessoas da empresa abriram L4). O combo C custa R$ 100,00 para a região dela.

| Quando | O que acontece | Linhas do pedido de Y |
| --- | --- | --- |
| 21:10 | A4 finaliza o carrinho K1 com C × 2. Não há pedido de Y na live: ele é criado (em negociação) | C × 2 a R$ 100,00, acesso A4, carrinho K1 |
| 21:40 | A5 finaliza o carrinho K2 com C × 3. O pedido existe e está em negociação: recebe as linhas | Mais: C × 3 a R$ 100,00, acesso A5, carrinho K2 |
| Resultado | Um pedido, duas linhas do mesmo combo | Total R$ 500,00 (2 × 100 + 3 × 100) |

Se a indústria muda o preço do combo para R$ 90,00 entre as duas finalizações, a linha de A5 sai a R$ 90,00, e a de A4 continua a R$ 100,00: o total é R$ 470,00, e nenhuma linha gravada muda (R18). Se A4 quiser acrescentar mais uma unidade de C, abre um carrinho novo, e a finalização acrescenta uma terceira linha.

**Custo aceito.** O combo C aparece duas vezes no pedido, e todo número por combo (desempenho dos combos, ranking de representantes, analytics e a exportação em XLSX) soma as linhas do mesmo combo. Em troca, o pedido só recebe inserção, cada linha diz de qual acesso é o carrinho (R02), e cada finalização congela o próprio preço.

**Duas finalizações ao mesmo tempo.** O índice único (empresa, live) do pedido decide qual transação cria o pedido. A outra acrescenta as linhas ao pedido já criado. A empresa nunca tem dois pedidos na mesma live (R33). Acessos da mesma empresa em lives diferentes não somam: cada live tem o próprio pedido.

## Conceitos sem linha no vocabulário

O `CLAUDE.md` §4 não tem linha para os conceitos abaixo. Este documento os descreve pelo nome em português e traz um nome de código, como linha para o §4. Os nove primeiros nomes foram **confirmados pelo Tech Lead em 02/12/2026** (proposta 9). O painel, na última linha, vem da decisão do Pedro de 02/12/2026, confirmada pelo Tech Lead em 03/12/2026, e não tem nome de código, porque não é tabela nem entidade. As dez linhas entraram no `CLAUDE.md` §4 (última seção, mudança 7 e mudança 10).

| Nome em documento | O que é | Origem | Nome no código |
| --- | --- | --- | --- |
| Ligação da empresa varejista com a indústria | Diz que a empresa está na base de varejistas da indústria. Uma por par | R03, R12; linha 6.6 | `RetailerCompanyIndustry` |
| Preço do combo por região | O valor absoluto do combo numa região | R11; linha 5.4 | `ComboRegionPrice` |
| Produto dentro do combo | Um produto no combo, com quantidade e desconto próprio | R14; P17 | `ComboProduct` |
| Vínculo do combo com a live | Diz que a live apresenta o combo | R23; linha 5.2 | `LiveCombo` |
| Exposição do produto fora de combo | Diz que a live apresenta o produto sozinho | R14; P7 | `LiveProduct` |
| Convite do usuário da indústria | O convite do Admin, que o usuário aceita para definir a senha | R05; linha 1.5 | `IndustryUserInvitation` |
| Tentativa de cadastro | A tentativa no formulário público, com IP e CNPJ | R29; linhas 6.7 e 6.8 | `RegistrationAttempt` |
| Histórico de transição de estado | A linha que cada mudança de estado grava (seção Ciclos de vida) | Linha 13.4 | `StateTransition` |
| Histórico de alterações de usuário | A trilha que só o Admin lê | R08; linha 2.5 | `UserChangeHistory` |
| Painel da empresa varejista | A tela, em inglês *dashboard*, que a empresa vê ao entrar com o CNPJ: as lives dela, os carrinhos de todos os acessos dela e os dados da empresa. Não é tabela nem entidade: é uma leitura de `RetailerCompany`, `LiveEnrollment`, `Live`, `RetailerAccess` e `Cart` (seção "O painel da empresa varejista e a criação do acesso") | R01, R10, R13, R15, R16; decisão do Pedro de 02/12/2026, confirmada pelo Tech Lead em 03/12/2026 | Nenhum (conceito sem tabela) |

A região (norte, nordeste, centro-oeste, sudeste e sul) não é uma entidade: é derivada da UF (ADR 0013 do original) e tem cinco valores.

## Decisões tomadas

O Tech Lead confirmou em 02/12/2026 tudo o que este documento tinha deixado para ele confirmar: as decisões do Pedro de 01/12/2026, as propostas 1 a 17 (a 6 era pergunta, e o Pedro a respondeu em 02/12/2026, na terceira tabela), a P20 como está, a cópia do endereço de destino na `Notification` e a linha 28 da tabela de relações. O Tech Lead aprovou também a mudança do acesso por live, de 02/12/2026, que está na segunda tabela. As decisões do Pedro de 02/12/2026, confirmadas pelo Tech Lead em 03/12/2026, estão na terceira tabela.

### Decisões do Pedro de 01/12/2026, confirmadas pelo Tech Lead em 02/12/2026

| Ponto | Situação |
| --- | --- |
| Estado do pedido (P20): em negociação, convertido, cancelado e abandonado | Confirmada como está. A P20 saiu da lista de perguntas abertas de `docs/backlog.md` |
| P9 reescrita em 30/11/2026: quando o carrinho passa a abandonado e o canal | Confirmada (R17). O intervalo entre os lembretes continua aberto, como a P9 em "Decisões em aberto" |
| R33: cada finalização acrescenta linhas, e o item guarda o acesso | Seção Pedido único da empresa na live |
| Live cancelada, só de rascunho ou agendada | Seção Ciclos de vida, Live |
| Encerramento da live só à mão, prazo do carrinho a partir do fim real | Seção Ciclos de vida, Live |
| No máximo uma live ao vivo por indústria, por índice único parcial | Seção Ciclos de vida, Live. Continua valendo com o acesso de uma live só |
| Comentário barrado gravado com o texto, e os estados barrado, publicado e removido | Seção Ciclos de vida, Comentário |
| Histórico numa tabela só, com a restrição de indústria na API | Seção Ciclos de vida, regras dos quatro ciclos |
| Diagrama como forma das relações, e a tabela vale em caso de diferença | Seção Relações |
| A ligação da empresa com a indústria não guarda origem, e o contato fica na empresa | Consequência: a empresa cadastrada sem live elegível não guarda o representante nem o meio de origem, porque a origem só existe na inscrição |
| Só o varejista comenta | Seção Entidades, `LiveComment` |
| Carrinho abandonado é uma marca com data, e os estados do carrinho são aberto, finalizado e expirado | Seções Ciclos de vida e Carrinho abandonado |
| O carrinho finalizado é final, e o acesso que quer acrescentar abre um carrinho novo | Seção Ciclos de vida, Carrinho |
| O status do combo é uma coluna mantida por gatilho no banco, com a gravação direta recusada | Seção Ciclos de vida, Status do combo |
| A linha 28 da tabela de relações: a tentativa de cadastro fica sem relação com outra entidade | Seção Relações |

Uma decisão desta lista foi **trocada** depois: "O acesso não tem indústria nem live, e chega à indústria pela presença ou pelo carrinho numa live dela" foi confirmada em 02/12/2026 e, no mesmo dia, o Pedro decidiu que o acesso é de uma live só, e o Tech Lead aprovou a troca (tabela seguinte).

### Decisão do Pedro de 02/12/2026, confirmada pelo Tech Lead em 02/12/2026

| Ponto | Situação |
| --- | --- |
| O acesso do varejista é de uma live só e grava a live e, por ela, a indústria. A empresa abre um acesso para cada live em que tem inscrição, e pode estar em várias lives ao mesmo tempo. Troca a decisão de 01/12/2026, em que o acesso não gravava indústria nem live | Seção "O acesso é de uma live só". Entrou no `CLAUDE.md` (R02 e §4), como diz a última seção |

### Decisões do Pedro de 02/12/2026, confirmadas pelo Tech Lead em 03/12/2026

O Tech Lead as aprovou todas ao revisar o PR #9 (resposta do Pedro de 03/12/2026).

| Nº | Ponto | Situação |
| --- | --- | --- |
| 1 | O varejista entra com o CNPJ e vai para o painel da empresa varejista, a tela que mostra as lives, os carrinhos e os dados da empresa. Entrar no painel não grava nada: o acesso nasce quando ele abre uma live, pelo painel ou pelo endereço da live, um acesso por live aberta. A R02 passa a dizer "cada live aberta". Fecha a dúvida sobre a entrada em que o varejista não abre live | Seção "O painel da empresa varejista e a criação do acesso" |
| 2 | O acesso pode ser criado, e a live aparece no painel, quando a live está agendada (sala de espera), ao vivo ou encerrada dentro do prazo do carrinho. Nunca em rascunho nem cancelada | Seção "O painel da empresa varejista e a criação do acesso" |
| 3 | A empresa sai das tabelas de carrinho, comentário e presença. A live e a indústria ficam, com chave composta para o acesso | Seção "O acesso é de uma live só" |
| 4 | O comentário barrado e o removido só o Admin vê. Nem a indústria dona da live nem os varejistas (fecha a proposta 6 e a dúvida sobre o removido) | Seção Ciclos de vida, Comentário |
| 5 | O painel mostra os carrinhos de todos os acessos da empresa, e a empresa edita e finaliza o carrinho aberto até o prazo, sem abrir a live de novo. O carrinho continua ligado ao acesso que o criou, o item do pedido guarda o acesso do carrinho finalizado, o histórico registra que foi pelo painel, e editar inclui mudar a quantidade, tirar item e acrescentar combo ou item avulso da live, com o preço da região calculado no servidor. Resolve o caso do carrinho do acesso anterior quando a pessoa abre a live de novo | Seção "Os carrinhos da empresa no painel" |
| 6 | A empresa atualiza o contato (nome, e-mail e telefone) pelo painel, e vale o da última atualização. Nome, CNPJ e UF só se veem | Seção "Os dados da empresa no painel" |
| 7 | O token do painel dura 24 horas, sem renovação | `docs/stack.md` §2.2 |
| 8 | Duas edições ao mesmo tempo no mesmo carrinho, pelo painel e pela live: cada alteração vale na hora, uma de cada vez, e a última a chegar vence no mesmo item. O carrinho tem uma coluna de versão, e a finalização que traz uma versão antiga é recusada e devolve o carrinho atual para o varejista confirmar de novo. A edição depois da finalização é recusada | Seção "Os carrinhos da empresa no painel" |
| 9 | O painel lista os carrinhos da empresa em qualquer estado e em qualquer live dela, inclusive de live encerrada depois do prazo, e só o carrinho aberto dentro do prazo é editável. A mudança pelo painel entra no histórico com quem fez igual a "empresa varejista, pelo painel" e o identificador da empresa | Seções "Os carrinhos da empresa no painel" e Ciclos de vida |

### Propostas confirmadas pelo Tech Lead em 02/12/2026

| Nº | Proposta | Alternativa que ficou de fora |
| --- | --- | --- |
| 1 | A segunda live que chega ao horário com outra ao vivo continua agendada, com aviso, e começa depois que a primeira for encerrada | Recusar a publicação da segunda enquanto a primeira está ao vivo |
| 2 | A finalização que chega com o pedido convertido, cancelado ou abandonado é recusada, e o carrinho continua aberto até o prazo | Aceitar as linhas e voltar o pedido a em negociação |
| 3 | O carrinho só é criado com a live ao vivo, ou encerrada dentro do prazo. O comentário só é aceito com a live ao vivo | Aceitar carrinho e comentário a partir de agendada |
| 4 | A data limite é gravada como data absoluta. Quando a live é encerrada, se a data passar de 7 dias do fim real, vale o fim real mais 7 dias (R16), e a tela avisa | Gravar a data limite como duração depois do fim real, de 6 a 168 horas, o que torna a regra de 7 dias verificável na hora de salvar |
| 5 | A marca de abandono só acontece depois do fim real, só em carrinho com item, e o primeiro lembrete sai no instante da marca. O lembrete não enviado de carrinho finalizado ou expirado é descartado | Marcar também antes do fim real, ou marcar o carrinho sem item |
| 7 | Admin e usuário da indústria são duas entidades (`AdminUser` e `IndustryUser`), como no §4. "O tipo de pessoa" da R32 é a própria entidade, e não existe coluna que o mude. O gatilho do banco protege a indústria e o bloqueio do usuário e o estado ativo da indústria | Uma tabela de usuários com a coluna do tipo de pessoa, como o original (`perfis`), o que leva o gatilho do original `previne_escalacao_privilegio_perfis` ao banco novo sem mudança |
| 8 | O histórico de transição só aceita inserção, garantida pela permissão da aplicação no banco (sem alteração nem exclusão). Comentário não grava a criação | Gatilho que recusa alteração e exclusão. Gravar a criação do comentário |
| 9 | Os nove nomes de código da seção "Conceitos sem linha no vocabulário" | Outros nomes |
| 10 | Como cada indústria indica a sua planilha do Google (origem planilha da R13) fica sem desenho. O inventário (linha 12.3) o entregou à E1-03 | Uma tabela de planilhas por indústria, ou uma configuração na `Industry` |
| 11 | O preço calculado do combo arredonda cada linha (quantidade × preço × (1 menos o desconto)) para centavos antes de somar | Somar sem arredondar e arredondar o total |
| 12 | O combo precisa de pelo menos um produto para ser vinculado a uma live | Aceitar combo sem produto |
| 13 | O valor do UTM (nome da campanha) fica na inscrição, e não é dado pessoal nem consta na lista da R30 | Gravar só o tipo da origem |
| 14 | O e-mail de convite do usuário da indústria e o de redefinição de senha passam pelo motor de notificação, como pede a R28 (no original saem do Supabase). O destinatário da `Notification` seria então também o usuário da indústria | Manter esses dois e-mails fora do motor |
| 15 | Nenhum aviso aos inscritos quando a live é cancelada. O inventário não tem esse envio | Criar a mensagem de live cancelada |
| 16 | Dois nomes parecidos: o pedido abandonado e o carrinho abandonado. Os dois ficam, com a explicação da seção Ciclos de vida | Trocar o nome do estado do pedido, por exemplo para "sem retorno" |
| 17 | A `Notification` grava uma cópia do endereço de destino (e-mail ou telefone, já na lista da R30) no momento do envio, como o original faz ("destino congelado"), para o registro do envio não mudar quando o contato da empresa mudar | Não gravar a cópia e ler o contato atual da empresa varejista a cada envio, o que faz o registro de envios antigos mostrar o contato novo |

A proposta 10 deixa a planilha do Google por indústria **sem desenho**, e o `CLAUDE.md` §3 a registra entre os pontos que ainda não são regra (mudança 6 da última seção). A proposta 17 não pede linha nova na lista de dados pessoais: a lista já cobre a cópia do endereço de destino, e uma frase sob a tabela diz isso (mudança 9 da última seção).

## Decisões em aberto

O dono das perguntas da Parte 2 é o Tech Lead. Cada linha diz o que o modelo faz até a resposta.

### Perguntas da Parte 2 de `docs/backlog.md` sem resposta

| Ponto | O que depende dele no modelo | Dono | O que o modelo faz até lá |
| --- | --- | --- | --- |
| P9 (intervalo dos lembretes de carrinho abandonado) | O envio do segundo lembrete em diante | Tech Lead | A `Live` guarda canais e número de lembretes. Nenhuma coluna de intervalo existe |
| P10, só a parte de quem cria a transmissão (a plataforma pela API do Panda Video, ou a indústria cola o endereço) | O preenchimento da referência da transmissão da `Live` e a regra de publicar (R21). O teste da E1-05 informa a decisão | Tech Lead | A `Live` guarda uma referência da transmissão, sem dizer quem a cria |
| P18 (o Admin acompanha lives e analytics de todas as indústrias, ou só gerencia usuários) | As telas e permissões do Admin, e se o Admin encerra live | Tech Lead | O `AdminUser` não tem indústria, e nenhuma regra de leitura de live pelo Admin é escrita. Só o usuário da indústria encerra a live |
| P19 (de quem é o número de WhatsApp do suporte da sala) | Onde o número é cadastrado: na plataforma, na `Industry` ou na `Live` | Tech Lead | Nenhuma coluna de número de suporte |
| P21 (a plataforma mostra ou calcula o frete) | O total do carrinho e do pedido e o cadastro da indústria | Tech Lead | O total é só a soma dos itens. Nenhum campo de frete |
| P22 (como apagar os dados do titular, com a R08 dizendo que nada se apaga) | Quais colunas a exclusão apaga, e a redação da R08 | Tech Lead | O cadastro continua no banco. Nenhuma coluna de apagamento é definida |

A P13 (provedor de e-mail) foi respondida na E1-04, e o provedor está em `docs/stack.md`.

### Mudanças que este modelo pede em outros documentos

Feitas no PR que leva as decisões deste modelo ao `CLAUDE.md`, a `docs/diretrizes-de-desenvolvimento.md` e ao `README.md`, depois que a E1-03 e a E1-04 foram mescladas. Cada item diz onde a mudança entrou. A lista continua aqui como registro do que o PR fez.

1. `CLAUDE.md` R33: escrever a forma da decisão (finalização acrescenta linhas, o item guarda o acesso, só inserção). Feito em: `CLAUDE.md` R33 e `docs/diretrizes-de-desenvolvimento.md` §2, linha da R33.
2. `CLAUDE.md` R22 e R16: registrar que o encerramento é só à mão e que o prazo corre do fim real, com a consequência da live que ninguém encerra. Regra nova para "no máximo uma live ao vivo por indústria" e para a live cancelada. Feito em: `CLAUDE.md` R22, R16 e as regras novas R35 (uma live ao vivo por indústria) e R36 (live cancelada), e as linhas da R16, R22, R35 e R36 de `docs/diretrizes-de-desenvolvimento.md` §2.
3. `CLAUDE.md` R26, R27, R30 e R31: o comentário barrado é gravado com o texto e só o Admin o vê, nem a indústria dona da live nem os varejistas, e o comentário removido pelo Admin também só o Admin vê (decisão do Pedro de 02/12/2026, confirmada pelo Tech Lead em 03/12/2026). A R26 hoje não diz quem vê o barrado, e a R27 só diz que o filtro age antes da publicação. Feito em: `CLAUDE.md` R27 (frase principal), R26 (remissão), R30 (linha "Comentário" da lista) e R31, e as linhas da R26 e da R27 de `docs/diretrizes-de-desenvolvimento.md` §2.
4. `CLAUDE.md` R11 e R14: o preço base do combo é calculado, e a linha 5.4 do inventário muda. Feito em: `CLAUDE.md` R14 (fórmula) e R11 (citação), e as linhas da R11 e da R14 de `docs/diretrizes-de-desenvolvimento.md` §2.
5. `CLAUDE.md` R19: a "origem do cadastro" passa a ser a inscrição na live, e o cadastro sem live não a tem. Feito em: `CLAUDE.md` R19 e a linha da R19 de `docs/diretrizes-de-desenvolvimento.md` §2.
6. `CLAUDE.md` §3, "Pontos que ainda não são regra": tirar o estado do pedido (P20), confirmado em 02/12/2026, e acrescentar a planilha do Google por indústria (proposta 10). Feito em: `CLAUDE.md` §3, "Pontos que ainda não são regra".
7. `CLAUDE.md` §4: as nove linhas dos conceitos sem nome. Feito em: `CLAUDE.md` §4, dez linhas (as nove e a do painel).
8. `docs/diretrizes-de-desenvolvimento.md` §2: as linhas de prova para as regras novas e a prova da R33 conforme a forma decidida. A linha da R02 também muda (item 10). Feito em: `docs/diretrizes-de-desenvolvimento.md` §2, linhas da R01, R02, R11, R14, R15, R16, R19, R22, R26, R27, R33, R35 e R36.
9. `CLAUDE.md` R30 e a lista de dados pessoais do §3: dizer se a cópia do endereço de destino na `Notification` (proposta 17, confirmada em 02/12/2026) precisa constar, ou se a lista já a cobre. Feito em: `CLAUDE.md` §3, frase sob a tabela de dados pessoais: a lista já cobre a cópia, e não ganhou linha.
10. `CLAUDE.md` R01, R02, R15, §1 "O produto" (passos 3 e 4) e §4: o varejista entra com o CNPJ, vai para o painel da empresa varejista e abre uma live dele (decisões do Pedro de 02/12/2026, confirmadas pelo Tech Lead em 03/12/2026). A R01 passa a dizer que a entrada com o CNPJ abre o painel, que lista as lives em que a empresa tem inscrição e que estão agendadas, ao vivo ou encerradas dentro do prazo do carrinho, mostra os carrinhos da empresa e os dados dela, e a R10 continua valendo para o painel. A R02 passa a dizer que cada live aberta é gravada como um acesso novo, para uma live em que a empresa tem inscrição, e que entrar no painel não grava nada. A R15 passa a dizer que o carrinho fica ligado ao acesso que o criou e à live, e que a empresa o edita e finaliza pelo painel até o prazo da R16, sem mudar o acesso do carrinho. O passo 3 do §1 passa a dizer que o varejista entra só com o CNPJ, vai para o painel, escolhe a live e assiste à transmissão. O passo 4 passa a dizer que o varejista finaliza o carrinho, pela live ou pelo painel, e ele vira pedido. A linha `RetailerAccess` do §4 passa a dizer que o acesso é de uma live, criado quando ela é aberta, e o §4 ganha a linha do painel da empresa varejista como conceito sem tabela e sem nome de código. A R10 e a R25 não mudam de sentido. Feito em: `CLAUDE.md` R01, R02, R15, §1 (passos 3 e 4), §2 ("Entra") e a linha `RetailerAccess` do §4, e as linhas da R01, R02 e R15 de `docs/diretrizes-de-desenvolvimento.md` §2.
11. `CLAUDE.md` R17 e `README.md`: tirar da R17 a marca que deixa a confirmação para o Tech Lead e a frase do `README.md` que diz que a parte marcada continua aberta, porque o Tech Lead confirmou a resposta da P9 em 02/12/2026. Feito em: `CLAUDE.md` R17 e `README.md`, linha do `CLAUDE.md` na tabela de documentos.

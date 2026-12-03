# Diretrizes de desenvolvimento

> As regras de escrita e de nomes do projeto e a prova de cada regra inegociável do domínio, que estão no `CLAUDE.md` §3. As demais seções são escritas pelas histórias que precisarem delas. Regra marcada com **[INEGOCIÁVEL]** reprova o PR (*pull request*, a proposta de mudança que o time revisa).

## 1. Regra de escrita e de nomes **[INEGOCIÁVEL]**

Vale para todo documento, tarefa, função, variável, tabela, coluna, arquivo, branch, commit e PR.

- Todo nome é literal: sem apelido, metáfora, jargão nem abreviação que precise de explicação.
- Um conceito tem um nome só, o da tabela de vocabulário do `CLAUDE.md` §4.
- O teste do nome: quem não participou da decisão entende o nome sem abrir outro arquivo.
- O termo técnico inevitável é explicado na primeira vez em que aparece.
- Não se usa travessão como pontuação. Usam-se dois-pontos, parênteses, vírgula ou duas frases.
- O documento, o nome do arquivo de documento, a tarefa, o PR, o commit e a branch são escritos em português. O código (identificador, tabela, coluna, comentário e mensagem de log) é escrito em inglês.

## 2. Prova das regras inegociáveis

Cada regra do `CLAUDE.md` §3 tem um teste automático que a prova, e a tabela diz o que o teste prova. Uma regra só entra no `CLAUDE.md` §3 com a linha dela nesta tabela. A regra marcada "depende da P<n>" é provada hoje só na parte já decidida. A linha de uma regra ou de uma parte marcada "a confirmar pelo Tech Lead" no `CLAUDE.md` §3 é provisória até o Tech Lead confirmar.

| Regra | O teste prova |
| --- | --- |
| R01 | Com o CNPJ de uma empresa cadastrada, a entrada é aceita sem senha, e-mail nem outro dado e abre o painel, que lista as lives em que a empresa tem inscrição e que estão agendadas, ao vivo ou encerradas dentro do prazo do carrinho, e não lista rascunho, cancelada nem encerrada depois do prazo. Entrar no painel não grava acesso. Com um CNPJ que não está cadastrado, a entrada é recusada |
| R02 | Duas aberturas de live com o mesmo CNPJ criam dois acessos com códigos diferentes, cada um com o IP, a localização e o navegador da própria abertura, e abrir a mesma live duas vezes também cria dois. O código nunca se repete. Entrar no painel sem abrir live não cria acesso. Abrir live sem inscrição da empresa, ou em rascunho, cancelada ou encerrada depois do prazo, é recusado |
| R03 | O mesmo CNPJ cadastrado em duas indústrias resulta em uma empresa varejista ligada às duas. O CNPJ com dígito verificador errado é recusado pelo servidor, mesmo que a tela o aceite |
| R04 | E-mail e senha corretos geram um JWT assinado pela API. Senha errada não gera JWT, e o JWT alterado ou vencido é recusado |
| R05 | Nenhuma rota cria usuário da indústria sem o convite do Admin. O convite aceito libera a entrada, e o convite não aceito não libera. A chamada de quem não é Admin ao convite é recusada |
| R06 | O representante cadastrado não entra por nenhuma rota de entrada. O link de exibição abre a live sem JWT e não aceita nenhuma gravação |
| R07 | O corpo ou o parâmetro com outro identificador de indústria, de varejista ou de tipo de pessoa é ignorado, e a resposta é a da identidade que está no JWT |
| R08 | O usuário bloqueado é recusado na próxima chamada, mesmo com um JWT ainda válido. A exclusão só marca o usuário e a linha continua no banco. Só o Admin lê o histórico, e nenhuma rota o altera |
| R09 | Para cada recurso (live, combo, empresa varejista, representante, carrinho, pedido e comentário), o usuário da indústria A não lê nem altera o dado da indústria B, e o teste compara o corpo da resposta, não só o status |
| R10 | O varejista não lê carrinho, pedido, acesso nem dado de outro varejista, e a resposta de presença traz só o número de presentes. O varejista cuja empresa não tem inscrição numa live não entra nela, e o que tem inscrição entra |
| R11 | A resposta ao varejista traz só o preço da região dele. O preço base vem em três casos: combo de preço único, varejista sem região e região sem preço cadastrado. A tabela das outras regiões não aparece na resposta. O preço base que o varejista recebe é o calculado dos produtos do combo (R14), e não um valor digitado |
| R12 | Gravar, direto no banco, a ligação entre live, combo, pedido e empresa varejista de indústrias diferentes é recusado pelo banco, sem passar pela API |
| R13 | A mesma empresa inscrita em duas lives tem um cadastro e duas inscrições, cada uma com a própria origem. A tentativa de mudar a origem de uma inscrição é recusada, e a inscrição com duas origens é recusada pelo banco. A inscrição pelo link do representante grava o representante, e a inscrição pelo link geral grava o link geral |
| R14 | O pedido só com itens avulsos, só com combos e com combos e itens avulsos, em quantidades escolhidas, é aceito. O produto tem o mesmo preço avulso e no combo, a não ser pelo desconto próprio daquele combo. O item avulso tem o mesmo preço para varejistas de regiões diferentes. O produto cadastrado sem combo pode ser exposto. O preço base do combo é a soma de quantidade × preço do produto × (1 menos o desconto) de cada produto, com cada linha arredondada para centavos antes de somar, e mudar o preço de um produto muda o preço base do combo que o contém e não muda um pedido já finalizado |
| R15 | O carrinho não finalizado não aparece entre os pedidos e continua gravado, ligado ao acesso e à live. Ao finalizar, o pedido nasce do carrinho. Editar ou finalizar o carrinho pelo painel não muda o acesso do carrinho, e a finalização pelo painel grava as linhas do pedido com o acesso do carrinho |
| R16 | Sem data limite, finalizar é aceito até 6 horas depois do fim real da live e recusado depois. Com a data limite da indústria, vale a data limite, e a data limite a mais de 7 dias do fim real da live é recusada. Depois do prazo, o carrinho continua gravado. Com a live ainda ao vivo, não há fim real: o prazo não vence, o carrinho não expira e não é marcado como abandonado |
| R17 | Com o carrinho abandonado desligado na live, nenhum carrinho é marcado. Ligado, o carrinho não finalizado é marcado na metade do período entre o fim da live e o prazo, ou no momento escolhido pela indústria, e não antes. Os lembretes entram no motor de notificação só pelos canais e no número que a indústria escolheu. Depende da P9 a parte do intervalo entre os lembretes |
| R18 | O preço e o total enviados pelo navegador são ignorados, e o servidor os recalcula. Mudar o preço do combo depois da finalização não muda o pedido já finalizado |
| R19 | Se a gravação de um item do pedido falha, nenhum pedido nem item fica gravado. Se a gravação vinculada ao cadastro do varejista falha (a ligação com a indústria ou a inscrição na live com a origem dela), nenhuma empresa varejista, ligação nem inscrição fica gravada. O cadastro sem live grava a empresa e a ligação, sem inscrição. Se a gravação de um vínculo com live ou de um preço por região do combo falha, nenhum combo fica gravado nem alterado |
| R20 | A lista de rotas e de tabelas não tem nenhuma de pagamento, checkout nem cobrança |
| R21 | Publicar a live sem título, sem horário ou sem transmissão é recusado. Salvar o rascunho só com o título é aceito. Depende da P10 a parte de como a transmissão é criada |
| R22 | A live agendada com o horário já passado passa a ao vivo sem ação de ninguém. A live cujo horário ainda não chegou continua agendada. A live ao vivo só passa a encerrada quando o usuário da indústria a encerra: nenhuma rotina a encerra |
| R23 | O combo com pelo menos uma live vinculada fica ativo, e o combo sem live não. A gravação direta do status do combo é recusada |
| R24 | O link de exibição abre sem login, sem carrinho, com o preço base e com o cabeçalho que impede a indexação pelos buscadores. Ao gerar um link novo, o anterior deixa de funcionar na hora |
| R25 | Cada acesso do varejista conta uma presença, e dois acessos do mesmo CNPJ contam duas. A presença de quem para de enviar o sinal é fechada depois do tempo sem sinal. Abrir o link de exibição não conta presença |
| R26 | A resposta de um comentário anônimo a outro varejista não traz o autor, e a resposta ao Admin e ao usuário da indústria dona da live traz. O autor está gravado em todos os casos. A resposta a um varejista e ao usuário da indústria não traz o comentário barrado nem o removido |
| R27 | O comentário com palavra do filtro é barrado antes de publicar. O comentário publicado só é removido pela moderação do Admin, e quem não é Admin não modera. O comentário barrado e o removido ficam gravados com o texto, e só o Admin os recebe: a resposta ao usuário da indústria e ao varejista não os traz |
| R28 | Nenhum envio de WhatsApp ou de e-mail acontece dentro da chamada que o originou: a chamada só grava a notificação. A mesma chave de envio recebida duas vezes, inclusive ao mesmo tempo, envia uma vez |
| R29 | O cadastro com o campo escondido preenchido é recusado. Acima do teto por IP e por CNPJ, o cadastro é recusado. As tentativas antigas são apagadas |
| R30 | O campo fora da lista de dados pessoais enviado numa chamada não aparece no banco depois da gravação |
| R31 | A senha gravada é diferente da digitada, e a verificação da senha correta funciona. O log da entrada, do cadastro e do comentário não contém CNPJ, e-mail, telefone, senha nem texto de comentário |
| R32 | O usuário da indústria que muda o próprio tipo de pessoa, a própria indústria ou o próprio bloqueio é recusado, e o Admin faz as três mudanças. Mudar o estado ativo da indústria é recusado para o usuário da indústria e aceito para o Admin. A recusa vale também na gravação direta no banco, sem passar pela API |
| R33 | Dois acessos da mesma empresa varejista que finalizam o carrinho na mesma live resultam em um pedido só, com as linhas dos dois, cada uma com o acesso do carrinho e o preço do momento. A segunda finalização acrescenta linhas e não altera as já gravadas. A empresa nunca tem dois pedidos na mesma live |
| R34 | A resposta à indústria sobre uma empresa varejista da base dela traz nome, CNPJ, localização, meio de contato, acessos e carrinhos. Com a empresa também na base da indústria B, a resposta à indústria A não traz acesso nem carrinho das lives da B |
| R35 | Gravar, direto no banco, a segunda live ao vivo da mesma indústria é recusado, e duas lives ao vivo de indústrias diferentes são aceitas. A segunda live agendada que chega ao horário com outra ao vivo continua agendada e passa a ao vivo depois que a primeira for encerrada. Nenhuma live é encerrada pelo sistema |
| R36 | O usuário da indústria cancela a live em rascunho ou agendada, e a mesma chamada é recusada para a live ao vivo ou encerrada. A live cancelada não volta a outro estado, não aparece no painel da empresa varejista e não aceita acesso novo |

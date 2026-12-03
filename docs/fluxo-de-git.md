# Fluxo de Git

> Como a mudança chega à `main`: branch, commit, PR, merge e autoria. Regra marcada com **[INEGOCIÁVEL]** reprova o PR (*pull request*, a proposta de mudança que o time revisa).

## 1. O modelo

- O repositório é o [`GSoaresTech/liveshop-enterprise`](https://github.com/GSoaresTech/liveshop-enterprise), e a `main` é o ramo padrão.
- A `main` é a única branch permanente.
- A `main` é protegida: só recebe mudança por PR, com a aprovação de uma pessoa diferente do autor. A verificação automática da API (`api-checks`) é obrigatória desde 03/12/2026, e a verificação da web passa a ser obrigatória na E1-07, que a cria.
- A proteção tem exceção para o administrador do repositório, que pode ignorá-la. A exceção continua por decisão do Tech Lead de 03/12/2026.
- Todo trabalho acontece em branch curta, criada a partir da `main`.
- O histórico da `main` é linear a partir do PR #5, o primeiro mesclado por rebase. Os PRs #1 a #3 entraram com commit de merge antes de a regra existir, e esses commits continuam no histórico, porque tirá-los exigiria reescrever a `main`.

## 2. Branch

- O nome é `tipo/historia-descricao`, em português, em minúsculas, sem acento e com hífen entre as palavras. Exemplo: `docs/e1-02-objetivo-perfis-regras-inegociaveis-e-vocabulario`.
- Os tipos são os mesmos do commit: `feat`, `fix`, `test`, `refactor`, `chore` e `docs`.
- A descrição diz o que muda, de forma literal (`docs/diretrizes-de-desenvolvimento.md` §1).
- A branch sem história, como um ajuste de documentação, leva só o tipo e a descrição: `docs/corrige-link-do-readme`.
- A branch dura dias. A que passa de uma semana indica história grande demais, e a história é dividida.
- Antes de abrir o PR, a branch é atualizada por rebase sobre a `main`.
- A branch que parte de outra ainda não mesclada abre o PR com a base na branch de baixo. Ao mesclar a de baixo, o GitHub muda a base do PR seguinte para a `main`.

## 3. Commit

**Commits logicamente isolados [INEGOCIÁVEL]:**

- Cada commit é uma mudança coesa, completa e explicável em uma frase.
- O repositório passa na verificação automática em cada commit.
- O teste entra no mesmo commit do código que ele prova.
- Não se mistura refatoração com funcionalidade no mesmo commit. Trabalho misturado é separado com `git add -p` antes do commit.
- Não existe commit "wip", "ajustes" ou "fix2".

**Mensagem:**

- O formato é `tipo(escopo): descrição`.
- O escopo é o nome do módulo alterado, em inglês, como está no código ou na pasta: `planning`, `product`, `api`, `web`, `db`, `ci`.
- A descrição é em português, começa com verbo no imperativo e em minúscula, e não termina com ponto: `adiciona`, `corrige`, `remove`, `registra`.
- O corpo explica o porquê quando a razão não aparece no diff, e cita a história: `Ref: E1-06`.
- Commit, branch e PR citam só o que está no repositório: código de história, ADR e arquivo.

Exemplo:

```text
docs(planning): conclui a e1-02 aprovada pelo tech lead

A E1-02 foi aprovada e mesclada nos PRs #2 e #3. A história sai do
backlog e o registro de códigos passa a entregue.

Ref: E1-02
```

## 4. PR

- Um assunto por PR.
- O PR é pequeno, perto de 400 linhas de diff. O PR maior é dividido.
- O título diz o resultado, em português, no mesmo formato da mensagem de commit.
- A descrição tem quatro partes: o que muda; por quê; como cada critério de aceite foi verificado; e o que ficou fora.
- Ninguém aprova o próprio PR. A `main` exige uma aprovação, e o GitHub não aceita a aprovação do autor.
- O PR que entrega uma história atualiza a documentação no mesmo PR (`docs/backlog.md` §1.4).

## 5. Merge

- Só o merge por rebase está habilitado no repositório: os commits da branch entram na `main` um a um, sem commit de merge. O merge commit e o squash (que junta todos os commits em um) estão desabilitados.
- A branch é apagada sozinha depois do merge.

O motivo: a regra de commit já exige que cada commit seja coeso e passe na verificação. Preservar esses commits mantém a busca do commit que introduziu um defeito (`git bisect`) e a leitura do histórico.

## 6. Autoria **[INEGOCIÁVEL]**

- Commit, PR e revisão têm sempre e somente autoria humana.
- É proibido citar ferramenta de IA como autora ou coautora: nada de `Co-Authored-By` apontando para IA, nada de rodapé "Generated with" e nada de IA registrada como revisora.
- A ferramenta de IA é ferramenta, como o compilador. Quem assina o commit leu, entendeu e responde por cada linha dele.
- Esta regra vence qualquer configuração da ferramenta que peça o contrário.

## 7. Correção urgente

A correção urgente segue o mesmo fluxo: branch a partir da `main`, PR, aprovação e verificação automática.

## 8. Exemplos

| Onde | Ruim | Bom |
| --- | --- | --- |
| Branch | `docs/ajustes-finais` | `docs/e1-06-conclui-a-historia` |
| Branch | `feat/e1-07-setup` | `feat/e1-07-api-com-lint-teste-e-build` |
| Commit | `chore: ajustes` | `chore(ci): fixa a versão do uv na verificação da API` |
| Commit | `fix: corrige bug` | `fix(api): recusa CNPJ com dígito verificador errado` |
| Título de PR | "Melhorias no backlog" | "docs(planning): conclui a E1-06 com a main protegida" |

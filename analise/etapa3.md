# Etapa 3 — Carga Operacional, Regra dos 50% e Kanban SRE

Base: os **248 itens** (85 issues e 163 PRs) criados entre 07/10/2026 e 06/12/2026 no repositório, coletados pela API do GitHub em 06/12/2026 ([dados/itens_60dias.json](https://github.com/LcAllmeida/analise-sre-memos/blob/main/dados/itens_60dias.json); resumo em [dados/COLETA.md](https://github.com/LcAllmeida/analise-sre-memos/blob/main/dados/COLETA.md), seção 4). Arquivo com a amostra classificada: [analise/amostra.json](https://github.com/LcAllmeida/analise-sre-memos/blob/main/analise/amostra.json).

## 3.0 Método de amostragem

- **População:** os 248 itens dos últimos 60 dias, ordenados por data de criação crescente (desempate pelo número); posição 1 = [#6439](https://github.com/usememos/memos/pull/6439) (07/10), posição 248 = item mais recente.
- **Técnica:** amostragem **sistemática** de n = 30. Passo k = 248 ÷ 30 = **8,2667**. Ponto inicial **4** (centro do primeiro intervalo, arredonda(k ÷ 2) = 4), fixado antes de ver os itens. Posição do i-ésimo item: arredonda(4 + (i − 1) × 8,2667), para i = 1…30. Resultado: posições 4, 12, 21, 29, 37, … , 235, 244. O passo fracionário espalha a amostra pelos 60 dias inteiros (primeiro item em 07/10, último em 05/12) sem escolher itens "interessantes".
- **Substituições:** a regra era trocar pelo item seguinte se o sorteado fosse spam ou duplicata sem conteúdo. **Nenhuma troca foi necessária.** O caso mais próximo, o PR [#6486](https://github.com/usememos/memos/pull/6486) (sem descrição), tem 3 commits de código e continua o PR [#6473](https://github.com/usememos/memos/pull/6473) (bridge AppPort). Por isso foi mantido.
- **Composição obtida:** 23 PRs e 7 issues (23 ÷ 30 = 76,7% PR; na população, 163 ÷ 248 = 65,7% são PRs).

### Regra de classificação (definida antes de classificar)

| Categoria | Entra aqui | Por quê (conceito SRE) |
|---|---|---|
| **Operação / Correção de Bugs / Suporte (Toil)** | Relato de bug (issue); PR de correção (`fix`); pergunta de suporte; bump de dependência ou correção de segurança reativa; correção de teste/CI quebrado; correção de tradução; tradução manual de strings já existentes (`chore(i18n)`) | Trabalho reativo e tático, que mantém o serviço como está: é repetitivo, não deixa valor duradouro e cresce com o tamanho do produto. Tradução manual por idioma escala linearmente e poderia ser automatizada |
| **Engenharia / Automação / Novas Funcionalidades** | Pedido de funcionalidade (issue); PR `feat`; refatoração estrutural; `perf`; melhoria de CI, testes ou automação (nova capacidade, não conserto); nova integração; documentação nova | Trabalho proativo, que muda o sistema de forma duradoura ou reduz toil futuro |
| **Desempate** | Vale o **conteúdo** do item, não só o prefixo. Issue sem Issue Type é classificada pelo texto (bug ou pedido). Item fechado sem merge mantém a classe do trabalho que propunha | Evita viés do título |

## 3.1 Amostragem real (30 itens)

| # | Item (número, título resumido e link) | Tipo | Classificação SRE | Justificativa | Status |
|---|---|---|---|---|---|
| 1 | [#6443](https://github.com/usememos/memos/pull/6443) — Adicionar campo de filtro `has_attachment` aos memos | PR | Engenharia/Automação | Nova funcionalidade (`feat`) | Fechado sem merge |
| 2 | [#6452](https://github.com/usememos/memos/pull/6452) — API: token de página só quando há mais resultados | PR | Ops/Bug (Toil) | Correção de bug de paginação | Mesclado |
| 3 | [#6461](https://github.com/usememos/memos/pull/6461) — Auth: expor falhas do store de PAT em vez de 401 silencioso | PR | Ops/Bug (Toil) | Corrige o bug da issue #6458 | Mesclado |
| 4 | [#6470](https://github.com/usememos/memos/issues/6470) — Controles centralizados de Spaces para administradores | Issue | Engenharia/Automação | Pedido de funcionalidade (Issue Type Feature) | Fechada (*not planned*, após `Stale`) |
| 5 | [#6478](https://github.com/usememos/memos/pull/6478) — Store: um PAT corrompido não deve invalidar todos os tokens | PR | Ops/Bug (Toil) | Correção de defeito (`fix`) | Aberto |
| 6 | [#6486](https://github.com/usememos/memos/pull/6486) — Atributos de manifesto do bridge AppPort | PR | Engenharia/Automação | Nova integração externa (continuação do #6473) | Fechado sem merge |
| 7 | [#6497](https://github.com/usememos/memos/pull/6497) — Servidor: tirar 404 de *well-known* da política de cache | PR | Ops/Bug (Toil) | Correção complementar ao bug #6495 | Mesclado |
| 8 | [#6506](https://github.com/usememos/memos/pull/6506) — Web: codificar nomes de arquivo nas URLs de anexos | PR | Ops/Bug (Toil) | Correção (download dava HTTP 400 com "%" no nome) | Mesclado |
| 9 | [#6514](https://github.com/usememos/memos/pull/6514) — Exportação de memos como download em streaming, só admin | PR | Engenharia/Automação | Mudança estrutural de API e nova rota (`feat`) | Mesclado |
| 10 | [#6523](https://github.com/usememos/memos/pull/6523) — i18n: traduzir textos de limites de uso para turco | PR | Ops/Bug (Toil) | Tradução manual de 47 strings existentes (regra: i18n manual = toil) | Mesclado |
| 11 | [#6533](https://github.com/usememos/memos/pull/6533) — Adicionar desenhos com `@usememos/canvas` | PR | Engenharia/Automação | Nova funcionalidade (entrou na 26.11.1) | Mesclado |
| 12 | [#6541](https://github.com/usememos/memos/pull/6541) — i18n: traduzir textos de limites de uso para espanhol | PR | Ops/Bug (Toil) | Mesmo trabalho do #6523 em outro idioma | Mesclado |
| 13 | [#6550](https://github.com/usememos/memos/issues/6550) — Listas numeradas acima de 10 quebram de linha | Issue | Ops/Bug (Toil) | Relato de bug (Issue Type Bug) | Fechada (*completed*) |
| 14 | [#6558](https://github.com/usememos/memos/pull/6558) — Atualizar golang.org/x/net para v0.62.0 (DoS no parse de HTML) | PR | Ops/Bug (Toil) | Bump de dependência por vulnerabilidade | Mesclado |
| 15 | [#6567](https://github.com/usememos/memos/pull/6567) — Editor: preservar código inline ao colar URL | PR | Ops/Bug (Toil) | Correção via bump do editor + testes de regressão | Mesclado |
| 16 | [#6576](https://github.com/usememos/memos/pull/6576) — Web: copiar link de compartilhamento sem a Clipboard API | PR | Ops/Bug (Toil) | Corrige o bug #6575 | Mesclado |
| 17 | [#6584](https://github.com/usememos/memos/pull/6584) — Teste web: fixtures de estatísticas ao meio-dia local | PR | Ops/Bug (Toil) | Conserta teste que falhava em fusos a oeste de UTC (teste quebrado, não automação nova) | Mesclado |
| 18 | [#6594](https://github.com/usememos/memos/issues/6594) — Abrir o menu de contexto com clique direito | Issue | Engenharia/Automação | Pedido de funcionalidade (Issue Type Feature) | Fechada (*completed*) |
| 19 | [#6608](https://github.com/usememos/memos/pull/6608) — Servidor: InvalidArgument para áudio que o Gemini não aceita | PR | Ops/Bug (Toil) | Correção: erro do cliente saía como HTTP 500 | Mesclado |
| 20 | [#6623](https://github.com/usememos/memos/pull/6623) — Fileserver: cookie de sessão expirado vira anônimo, não 500 | PR | Ops/Bug (Toil) | Correção de bug com HTTP 500 | Mesclado |
| 21 | [#6640](https://github.com/usememos/memos/issues/6640) — Anexos Excalidraw editáveis com prévia PNG | Issue | Engenharia/Automação | Pedido de funcionalidade (sem Issue Type; decidido pelo texto) | Aberta |
| 22 | [#6651](https://github.com/usememos/memos/pull/6651) — SSO: plural da contagem de escopos por idioma e traduções erradas | PR | Ops/Bug (Toil) | Correção de tradução (`fix`) | Mesclado |
| 23 | [#6659](https://github.com/usememos/memos/issues/6659) — Assunto ASCII longo de e-mail passa de 998 caracteres | Issue | Ops/Bug (Toil) | Relato de bug (limite da RFC 5322) | Aberta |
| 24 | [#6668](https://github.com/usememos/memos/pull/6668) — Docs: GIF de demonstração no README | PR | Engenharia/Automação | Documentação nova (não é correção) | Fechado sem merge |
| 25 | [#6676](https://github.com/usememos/memos/pull/6676) — Web: traduzir título do diálogo de usuário e Quick Find como frases | PR | Ops/Bug (Toil) | Correção de tradução invertida (parte do #6672) | Mesclado |
| 26 | [#6685](https://github.com/usememos/memos/pull/6685) — Spaces: admins podem editar memos compartilhados | PR | Engenharia/Automação | Nova funcionalidade (`feat`) | Aberto |
| 27 | [#6693](https://github.com/usememos/memos/pull/6693) — Markdown: manter autolinks `www` como escritos nos snippets | PR | Ops/Bug (Toil) | Correção de exibição (`fix`) | Aberto |
| 28 | [#6702](https://github.com/usememos/memos/issues/6702) — Reordenar Spaces no seletor | Issue | Engenharia/Automação | Pedido de funcionalidade (sem Issue Type; decidido pelo texto) | Aberta |
| 29 | [#6711](https://github.com/usememos/memos/issues/6711) — OAuth2 do SSO não define User-Agent e quebra provedores | Issue | Ops/Bug (Toil) | Relato de bug (login SSO falha) | Aberta |
| 30 | [#6721](https://github.com/usememos/memos/pull/6721) — Exportação deve funcionar com media type inválido de anexo | PR | Ops/Bug (Toil) | Corrige o bug #6720 | Aberto |

## 3.2 Cálculo da Regra dos 50% (Ops Cap), cenário SRE e válvula de segurança

Contagem: Ops/Bug = itens 2, 3, 5, 7, 8, 10, 12, 13, 14, 15, 16, 17, 19, 20, 22, 23, 25, 27, 29, 30 = **20**; Engenharia = itens 1, 4, 6, 9, 11, 18, 21, 24, 26, 28 = **10**.

- Ops (%) = (20 ÷ 30) × 100 = **66,67%**
- Engenharia (%) = (10 ÷ 30) × 100 = **33,33%**
- Teste do limite: 66,67% > 50% → **limite ultrapassado em 16,67 pontos percentuais**.

| Indicador | Resultado calculado | Interpretação SRE |
|---|---|---|
| Total de itens amostrados | 30 itens (23 PRs, 7 issues) | Período observado: últimos 60 dias (07/10 a 06/12/2026); amostra sistemática sobre 248 itens |
| Itens de Ops / Bugs / Suporte (Toil) | 20 itens = 20 ÷ 30 = **66,67%** | Regra SRE: no máximo 50% → **ultrapassado** |
| Itens de Engenharia / Automação | 10 itens = 10 ÷ 30 = **33,33%** | Regra SRE: no mínimo 50% → **abaixo** |
| Cenário de enquadramento | **Cenário 2: Sobrecarga de Ops** | Regra: < 20% Ops = Cenário 1: Sistema Maduro; ≈ 50/50 = Cenário 3: Equilíbrio Ideal 50/50; > 50% Ops = Cenário 2: Sobrecarga de Ops. Com 66,67%, o projeto está fora da faixa de equilíbrio e longe do Cenário 1 |
| Acionar Válvula de Segurança? | **Sim** | Com Ops acima de 50%, o Google SRE manda devolver o excesso de trabalho operacional aos desenvolvedores do produto até a carga voltar ao limite. Detalhe abaixo |

**Sensibilidade às decisões ambíguas.** Se as duas traduções (#6523, #6541) fossem Engenharia, Ops = 18 ÷ 30 = 60,00%. Se, além delas, a correção de teste (#6584) e o bump de dependência (#6558) também fossem, Ops = 16 ÷ 30 = 53,33%. Há ainda o [#6711](https://github.com/usememos/memos/issues/6711): foi aberto no modelo de bug, mas o PR ligado ([#6714](https://github.com/usememos/memos/pull/6714)) acrescenta uma configuração nova de User-Agent. Reclassificado sozinho como Engenharia, Ops = 19 ÷ 30 = 63,33%. Só no cenário extremo de inverter **as cinco** decisões ambíguas ao mesmo tempo (#6523, #6541, #6584, #6558 e #6711) Ops chegaria a 15 ÷ 30 = 50,00%, exatamente no limite (Cenário 3: Equilíbrio Ideal 50/50, limítrofe). Em qualquer combinação menor, Ops fica acima de 50%. A conclusão (Cenário 2) se sustenta pela regra definida antes da classificação, e a margem não é folgada.

**Verificação complementar sobre os 248 itens (não substitui a amostra oficial).** Critério automático simples aplicado a todos os itens: issue com Issue Type `Bug` = Ops; issue `Feature` = Engenharia; issue sem tipo = indeterminado. PR cujo título começa com `fix`, `hotfix`, `revert`, `chore(i18n)`, `chore(deps)` ou contém "bump" = Ops; PR que começa com `feat`, `refactor`, `perf`, `ci`, `build`, `test`, `docs` ou outro `chore` = Engenharia; o resto = indeterminado.

| Grupo | Ops | Engenharia | Indeterminado | Total |
|---|---|---|---|---|
| Issues | 23 | 21 | 41 | 85 |
| PRs | 91 | 60 | 12 | 163 |
| **Total** | **114** | **81** | **53** | **248** |

Entre os itens classificáveis: Ops = 114 ÷ 195 = **58,46%**; Engenharia = 81 ÷ 195 = **41,54%**. Sobre os 248: 114 ÷ 248 = 45,97% Ops, 81 ÷ 248 = 32,66% Engenharia, 53 ÷ 248 = 21,37% indeterminados. A verificação confirma a **direção** da amostra (mais Ops que Engenharia entre o que dá para classificar), com intensidade menor, porque o critério por prefixo conta como Engenharia alguns `chore` e `test`. Só ficaria abaixo de 50% se quase todos os 53 indeterminados fossem Engenharia; na amostra, as 4 issues sem tipo se dividiram 2 a 2 (#6659 e #6711 são bugs; #6640 e #6702 são pedidos de funcionalidade), sem sinal de que os indeterminados sejam majoritariamente Engenharia. A conclusão oficial continua sendo a da amostra: **66,67% Ops**.

**Válvula de Segurança: o que fazer.** Num projeto aberto não existe um time de Ops separado. A válvula aqui significa devolver a carga de correção a quem produz a mudança, em vez de deixar os poucos mantenedores (um único time em [CODEOWNERS](https://github.com/usememos/memos/blob/16bcfc31bb8e25a67ebcebcfbe1c6b21deb3b8b6/CODEOWNERS)) absorverem tudo:
1. O autor de uma funcionalidade fica responsável pelos bugs dela por um período após o merge (ex.: bugs de editor após [#6466](https://github.com/usememos/memos/pull/6466), como [#6480](https://github.com/usememos/memos/issues/6480)).
2. PRs de nova funcionalidade só são aceitos se trouxerem testes de regressão e, quando mexem em banco, passarem no [upgrade-smoke.yml](https://github.com/usememos/memos/blob/16bcfc31bb8e25a67ebcebcfbe1c6b21deb3b8b6/.github/workflows/upgrade-smoke.yml).
3. Parte do tempo de engenharia vai para eliminar as fontes de toil vistas na amostra: plataforma de tradução para os PRs de i18n (#6523, #6541), Dependabot/Renovate para bumps (#6558) e triagem automática por label para os 41 itens sem Issue Type.

Quando a fração de Ops cair abaixo de 50%, a Válvula de Segurança é desligada.

## 3.3 Quadro Kanban SRE ilustrativo

Imagem: `evidencias/13_kanban_sre.png` (gerada de [analise/kanban.html](https://github.com/LcAllmeida/analise-sre-memos/blob/main/analise/kanban.html)). Regra objetiva de coluna, baseada no estado real em 06/12/2026:

- **Backlog** = issue aberta sem PR aberto ligado a ela.
- **Em Progresso** = issue aberta com PR aberto que a referencia (verificado na página da issue).
- **Em Revisão** = PR aberto.
- **Concluído** = PR mesclado ou issue fechada como *completed*. Para não passar de 16 cartões, entram os **8 concluídos mais recentes** da amostra. Itens fechados sem merge ou *not planned* (#6443, #6470, #6486, #6668) foram descartados e não aparecem no quadro.

| Backlog | Em Progresso | Em Revisão | Concluído |
|---|---|---|---|
| [ENG] [#6702](https://github.com/usememos/memos/issues/6702) — Reordenar Spaces no seletor | [ENG] [#6640](https://github.com/usememos/memos/issues/6640) — Anexos Excalidraw editáveis (PR aberto [#6663](https://github.com/usememos/memos/pull/6663)) | [OPS] [#6478](https://github.com/usememos/memos/pull/6478) — PAT corrompido invalida todos os tokens | [OPS] [#6567](https://github.com/usememos/memos/pull/6567) — Preservar código inline ao colar URL |
| | [OPS] [#6659](https://github.com/usememos/memos/issues/6659) — Assunto de e-mail > 998 caracteres (PR aberto [#6661](https://github.com/usememos/memos/pull/6661)) | [ENG] [#6685](https://github.com/usememos/memos/pull/6685) — Admins editam memos compartilhados | [OPS] [#6576](https://github.com/usememos/memos/pull/6576) — Copiar link sem Clipboard API |
| | [OPS] [#6711](https://github.com/usememos/memos/issues/6711) — User-Agent no OAuth2 do SSO (PR aberto [#6714](https://github.com/usememos/memos/pull/6714)) | [OPS] [#6693](https://github.com/usememos/memos/pull/6693) — Autolinks `www` nos snippets | [OPS] [#6584](https://github.com/usememos/memos/pull/6584) — Teste de estatísticas dependente de fuso |
| | | [OPS] [#6721](https://github.com/usememos/memos/pull/6721) — Exportação com media type inválido | [ENG] [#6594](https://github.com/usememos/memos/issues/6594) — Menu de contexto com clique direito |
| | | | [OPS] [#6608](https://github.com/usememos/memos/pull/6608) — Áudio não suportado pelo Gemini dava 500 |
| | | | [OPS] [#6623](https://github.com/usememos/memos/pull/6623) — Cookie expirado dava 500 |
| | | | [OPS] [#6651](https://github.com/usememos/memos/pull/6651) — Plural e traduções do SSO |
| | | | [OPS] [#6676](https://github.com/usememos/memos/pull/6676) — Traduções como frases inteiras |

Total: 16 cartões (12 [OPS], 4 [ENG]). O quadro repete o diagnóstico da Regra dos 50%: o fluxo recente, sobretudo a coluna Concluído (7 de 8 cartões são OPS), é dominado por correções.

# Mapa do modelo 01 (Modelo_Relatorio_Completo_Trabalho_N3.docx)

Original (somente leitura): `C:\Users\Lucas Ribeiro\Downloads\Trabalho Sergio\01_Modelo_Relatorio_Completo_Trabalho_N3.docx`.
Modelo: A4 (595,3 x 841,9 pt), margens E/D 62,35 pt, sup. 75, inf. 65; largura útil ~471 pt (16,6 cm). 8 páginas, 15 tabelas, 1 seção, fonte Calibri, nenhum estilo de Word (tudo é `Normal` com formatação direta).
As **tabelas são numeradas na ordem em que aparecem no Word (Tables.Item(n))**. O montar.ps1 usa esses mesmos números (1 a 15) e guarda as referências no início, então apagar a tabela 1 não renumera as demais. Tabelas criadas por `clone_table` recebem o número dado em `as` (use 16, 17, ...).

## Cores e formatação (valores RGB; o Word grava BGR, por isso aparecem invertidos no COM)
| Uso | RGB | Observação |
|---|---|---|
| Verde principal (título, "Etapa N", cabeçalho de tabela) | `006432` | 13 pt negrito nos títulos de etapa; fundo do cabeçalho das tabelas com texto branco |
| Verde escuro (subtítulos "1.1 ...", rótulos da 1ª coluna) | `004B25` | 11 pt negrito (subtítulos); 9 a 9,5 pt negrito (rótulos) |
| Texto do corpo / células preenchidas | `222222` | 10,5 pt no corpo; 9 pt (tabelas 5, 7, 9, 12), 9,5 pt (demais) nas células |
| **Placeholder** | `666666` itálico | é o que o script troca por `222222` não-itálico |
| Linhas zebradas | `FFFFFF` / `F7FBF8` | linha par = branco, ímpar = verde claro (ao estender uma tabela o script copia o sombreado da linha i-2) |
| Caixa de instruções | fundo `EEF7F1`, texto `7F9698` | tabela 1 |
Espaçamentos: título de etapa antes 12 / depois 5,5 pt, "keep with next"; subtítulo antes 8 / depois 3,5; corpo depois 3; parágrafos em célula: antes/depois 0, linha 11,75 pt; cabeçalho de linha repete (tabela 7).

## Cabeçalho e rodapé
- Cabeçalho (primeira página e demais, igual): tabela com o brasão "UniRV" (imagem) e à direita: **"Trabalho Prático N3 — Modelo Completo de Entrega"** (verde negrito), "Me. Sergio Souza Novak", "Processo de Software — Engenharia de Software (UniRV)". Troque o primeiro texto com a operação `replace_header` (sugestão: `Relatório Final`).
- Rodapé: "Página {PAGE} de {NUMPAGES}" (campos, atualizados pelo script).
- Quebras de página: o modelo usa parágrafos com quebra manual antes de cada Etapa e antes de 1.2, 2.2 e 3.1... O script as converte em "quebra de página antes" do título seguinte (evita página em branco quando o conteúdo cresce). Para remover uma quebra: `{"op":"page_break_before","match":"1.2 Comparação","value":false}`.

## Parágrafos fora de tabelas
| Texto (início) | Papel | Ação recomendada |
|---|---|---|
| "RELATÓRIO TÉCNICO — TRABALHO PRÁTICO N3" / subtítulo cinza "Análise DevOps e Google SRE em Projeto Real do GitHub" | título (o subtítulo é cinza italic LEGÍTIMO, não é placeholder) | manter |
| "Identificação da Entrega", "Etapa 1..5 — ...", "1.1" a "4.3" | títulos | manter |
| "Liste pelo menos 4 workflows/automações reais..." (abaixo de 2.1) | instrução cinza 9,5 pt **sem colchetes** | `delete_paragraph` ou `replace_placeholder_paragraph` |
| "Preencha 20 a 30 itens reais recentes..." (abaixo de 3.1) | instrução cinza | idem (usar para texto introdutório do método da amostragem) |
| "Preencha os cartões abaixo com itens reais..." (abaixo de 3.3) | instrução cinza | idem |
Não há parágrafos de texto livre sob 1.1/1.2/3.2/4.x/Etapa 5: o modelo só tem a tabela. Parágrafos extras (síntese, método, referências) entram com `insert_paragraphs` após a tabela. Há parágrafos vazios depois de cada tabela (espaçadores); `after_table` insere ANTES deles.

## Caixa "Instruções de Uso deste Modelo" — REMOVER
Tabela 1 (1x1, logo abaixo do subtítulo). Conteúdo: três bullets pedindo para substituir os cinzas, citar links e **apagar a caixa antes do PDF**. Operação: `{"op":"delete_instruction_box"}`.

## As 15 tabelas
(L = linhas incl. cabeçalho, C = colunas; larguras em pt)

| # | Seção acima | LxC | Larguras | Conteúdo / células |
|---|---|---|---|---|
| 1 | (topo) | 1x1 | 471 | Caixa de instruções. REMOVER. |
| 2 | Identificação da Entrega | 6x2 | 160/311 | Cabeçalho "Campo / Preenchimento do(s) Aluno(s)". Linhas: (2) Aluno — `[Nome completo — RA / Matrícula]`; (3) Disciplina/Turma/Semestre (já em 222222 mas com `[Turma]` e `[Semestre/Ano]` literais: sobrescrever); (4) Projeto — `[Ex.: louislam/uptime-kuma]`; (5) Link do repositório; (6) Data da coleta. Preencher coluna 2. |
| 3 | 1.1 Apresentação do Projeto Escolhido | 5x2 | 150/321 | Dimensão / Descrição (README): Propósito, Público-alvo, Tecnologias, Criticidade. Coluna 2 das linhas 2 a 5. |
| 4 | 1.2 Comparação Sysadmin vs DevOps/SRE | 5x3 | 111/180/180 | Critério / Tradicional / DevOps-SRE. Linhas: Forma de Deploy, Escalabilidade da Equipe, Gestão de Servidores, Relação Dev vs Ops. Colunas 2 e 3. |
| 5 | 2.1 Inventário de Automações | 6x4 | 25/156/90/200 | `#`, Arquivo/Workflow (com link), Evento Disparador, Toil Eliminado. 5 linhas de exemplo (a 5ª "Opcional"). Para mais workflows: `fill_rows` estende. Para a coluna extra "O que executa" do analista: `add_column` (ver FORMATO_CONTEUDO.md) ou juntar no Toil. Para a tabela extra (itens 9 a 12): `clone_table` de 5. |
| 6 | 2.2 Releases, Tags e Lacunas Manuais | 1x1 | 471 | Caixa de texto (placeholder + 6 parágrafos vazios reservados para a captura). `set_cell` substitui tudo; a captura entra com `insert_image` com `target.cell=[6,1,1]`. Tabela de tarefas manuais: `clone_table`/`insert_paragraphs` após a tabela 6. |
| 7 | 3.1 Amostragem Real de Issues/PRs | 12x5 | 25/181/55/145/65 | `#`, Item (número, título, link), Tipo (Issue/PR), Classificação SRE, Status. 10 linhas de exemplo + linha final "..." / `[Continue preenchendo até completar de 20 a 30 itens reais]`. **Precisa crescer até 30 linhas de dados (31 com cabeçalho)**: `fill_rows` com `trim`. Coluna "Justificativa": `add_column` + `set_col_widths`. Cabeçalho repete a cada página; linhas não quebram entre páginas. |
| 8 | 3.2 Regra dos 50%, Cenário SRE, Válvula | 6x3 | 150/111/210 | Indicador / Resultado Calculado / Interpretação SRE. Linhas: Total de itens; Ops/Bug/Suporte (Toil); Engenharia/Automação; Cenário de enquadramento; Acionar válvula de segurança. Colunas 2 e 3. |
| 9 | 3.3 Quadro Kanban SRE | 4x4 | 118 x4 | Cabeçalho: Backlog / Em Progresso / Em Revisão / Concluído; 3 linhas de cartões `[ENG] #___ — ...`, `[OPS] #___ — ...`, `[OPS/ENG] #___ — ...` (texto já 222222, mas são placeholders: sobrescrever TODAS as 12 células; use `[OPS] #6603 — título`). Alternativa do modelo: substituir por captura do Trello/Miro (`evidencias/13_kanban_sre.png`) com `insert_image` após a tabela 9 (ou apagar a tabela com linhas vazias). |
| 10 | 4.1 SLIs, SLO e SLA | 6x2 | 155/316 | Elemento / Definição: SLI 1 (Disponibilidade), SLI 2 (Latência), SLO interno, SLA contratual, Por que 100% é a meta errada. Coluna 2 das linhas 2 a 6. |
| 11 | 4.2 Error Budget, Burn Rate, Release Freeze | 5x2 | 155/316 | Cálculo/Política / Desenvolvimento matemático: Error Budget %, minutos (43.200 min), Simulação 1ª semana (40% consumido; esperado 23,33% em 7 dias), Política de Release Freeze. Coluna 2 das linhas 2 a 5. |
| 12 | 4.3 Matriz de Alertas (Plantão 12h) | 7x4 | 25/156/100/190 | `#`, Evento típico, Classificação (Pager/Ticket/Log), Justificativa. 6 linhas de exemplo (2 Pager, 2 Ticket, 2 Log). |
| 13 | 4.3 (texto de sustentabilidade do plantão) | 1x1 | 471 | Caixa de texto com placeholder + 5 parágrafos vazios: regra de máx. 2 incidentes/turno de 12 h (~6 h cada), fadiga/burnout. `set_cell` em [13,1,1]. |
| 14 | Etapa 5 — Postmortem (metadados) | 4x2 | 165/306 | Título e número da issue; link direto; abertura/fechamento/MTTR estimado. Coluna 2 das linhas 2 a 4. |
| 15 | Etapa 5 (corpo) | 7x2 | 145/326 | 1 Resumo, 2 Impacto, 3 Cronologia, 4 Causa raiz (sistêmica), 5 Ações corretivas, 6 Lições aprendidas. Coluna 2 das linhas 2 a 7. Células aceitam vários parágrafos (`\n`) e listas. |

Capacidade prática: células da coluna de 316 a 326 pt comportam ~60 caracteres por linha em 9,5 pt; textos de 400 a 800 caracteres funcionam bem (a linha cresce, não corta). Linhas não são divididas entre páginas (`AllowBreakAcrossPages=false`): células enormes (mais de ~1/2 página) empurram a linha toda para a página seguinte e deixam vazio; prefira dividir a Cronologia em parágrafos curtos ou mover o excesso para parágrafos após a tabela. Colunas estreitas (`#`, Tipo, Status) não aguentam URL longa: ponha links na coluna "Item" e use `[rótulo](url)` para encurtar.

## Onde entram imagens (Figura N — legenda — fonte: link)
Enunciado exige prints de workflows, issues, PRs e releases. Todas as capturas de `evidencias/` têm 1440 px de largura; as de 1800 px de altura a 11 a 12 cm de largura ficam com ~14 a 15 cm de altura (cabem numa página com um pouco de texto). Prints de 2700 a 4300 px devem ser recortados (`crop`) em blocos de ~1500 px ou apenas na parte relevante (gatilhos `on:` + jobs). A numeração "Figura N" é automática, na ordem do documento.

| Local no relatório | Arquivo | Alvo (`target`) | Legenda e fonte sugeridas |
|---|---|---|---|
| 1.1 (após a tabela 3) | `01_repositorio.png` | `after_table: 3` | "Página inicial do repositório usememos/memos (06/12/2026)" — Fonte: https://github.com/usememos/memos |
| 2.1 (após a tabela 5) | `02_workflows_pasta.png` | `after_table: 5` | "Pasta .github/workflows" — Fonte: .../tree/16bcfc31.../.github/workflows |
| 2.1 | `08_workflow_*.png` (4) | `after_table: 5` (ou `after_paragraph`) | um recorte por workflow (backend-tests, build-canary-image, release, upgrade-smoke): "Trecho do workflow X (gatilhos e jobs)" — Fonte: permalink do .yml |
| 2.2 | `03_actions.png` | `cell: [6,1,1]` | "Aba Actions: execuções recentes" — Fonte: .../actions |
| 2.2 | `04_releases.png`, `05_tags.png` | `cell: [6,1,1]` (sequência) | "Aba Releases" / "Aba Tags" — Fonte: .../releases, .../tags |
| 3.1 (após a tabela 7) | `06_issues.png`, `07_pulls.png` | `after_table: 7` | "Issues abertas/fechadas no período" / "Pull requests no período" — Fonte: .../issues, .../pulls |
| 3.3 (após a tabela 9) | `13_kanban_sre.png` | `after_table: 9` | "Quadro Kanban SRE" — Fonte: itens da amostra (issues/PRs) |
| Etapa 5 (após a tabela 14) | `09_postmortem_issue.png` | `after_table: 14` | "Issue do incidente" — Fonte: link da issue |
| Etapa 5 (após a tabela 15) | `10_postmortem_pr.png`, `11_postmortem_pr_6572.png`, `12_release_26.11.2.png` | `after_table: 15` | "PR de correção", "PR relacionado", "Release com a correção" — Fonte: link de cada um |
Dentro de uma célula (tabelas 6/13/15) a largura máxima é 15,4 cm; no corpo, 16 cm.

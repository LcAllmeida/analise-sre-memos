# Auditoria independente — Fase 2 (texto do ANALISTA)

Escopo: `analise/etapa1.md` a `etapa5.md`, `amostra.json`, `kanban.html`, `evidencias/13_kanban_sre.png`, `referencias.md`, `AUTOVERIFICACAO.md`. Fontes de verdade: `dados/` (JSON e `raw/`), clone no SHA `16bcfc31` (somente leitura) e páginas github.com via curl (pausa de 1 s). Nenhuma chamada a api.github.com. Base de comparação: enunciado `trabalho_n3.pdf` e modelos 01–04 (texto extraído dos .docx).

Legenda: OK / FALHA (erro de fato, conta ou requisito) / RESSALVA (texto, clareza ou risco de desconto; não muda número nem conclusão).

## Tabela de checagens

| # | Etapa | Item verificado | Resultado | Evidência | Correção pedida |
|---|---|---|---|---|---|
| 1 | Todas | Cobertura do enunciado: Etapa 1 a) b); Etapa 2 a) b); Etapa 3 a) b) c) d); Etapa 4 a) b) c) d) e); Etapa 5 a) b) com as 6 seções | OK | Cada item tem seção própria (1.1, 1.2, 2.1, 2.2, 3.1–3.3, 4.1–4.3, identificação + seções 1–6) | — |
| 2 | Todas | Campos do modelo 01 (identificação, 1.1 com 4 dimensões, 1.2 com 4 critérios, 2.1 com ≥4 linhas, 2.2 com print, 3.1 com 20–30 linhas, 3.2 com 5 indicadores, 3.3, 4.1 com 5 elementos, 4.2 com 4 linhas, 4.3 com 6 eventos + parágrafo, metadados e 6 seções da Etapa 5) | OK | Comparação campo a campo com o texto do .docx | Disciplina/Turma/Semestre e RA ficam para o MONTADOR/aluno (`[RA]`) |
| 3 | 2–3 | Campos do modelo 02 (coluna "O que executa", fórmula da Regra dos 50%, "Limite ultrapassado? Sim/Não", cenário, válvula, Kanban com [OPS]/[ENG]) | OK | etapa2.md 2.1; etapa3.md 3.2 ("limite ultrapassado em 16,67 p.p.") | — |
| 4 | 4 | Campos do modelo 03 (fórmula exata dos SLIs, justificativa e limiar, SLO, SLA com penalidade, texto dos 100%, tabela de cálculo com fórmula de referência, 3 faixas, matriz de 6 eventos, parágrafo de plantão) | OK | etapa4.md 4.1–4.3 | — |
| 5 | 5 | Campos do modelo 04 (8 metadados, resumo, impacto, cronologia, causa raiz, 4 ações com tipo/papel/prioridade, lições em 3 colunas) | OK | etapa5.md | — |
| 6 | Todas | Links: 92 URLs únicos extraídos de etapa*.md, referencias.md e kanban.html | OK | 92/92 HTTP 200 (curl -L, 1 s entre pedidos); para os 47 links de issue/PR o `<title>` traz o mesmo número e título citados no texto | — |
| 7 | 2, 3, 5 | Links relativos (`../dados/...`, `amostra.json`, `kanban.html`, `candidatos_postmortem.md`) | RESSALVA → corrigida e reverificada | Não funcionam no PDF | Trocados por `https://github.com/LcAllmeida/analise-sre-memos/blob/main/...` (testados: HTTP 200) |
| 8 | 1 | Finalidade, público, tecnologias (README + AGENTS.md), Dockerfile, CODEOWNERS, integrações (Web Clipper, Memogram/Telegram, API, MCP, Compose/Kubernetes/binário) | OK | README.md linhas 12, 31–32, 48, 56–58; AGENTS.md; scripts/Dockerfile | — |
| 9 | 1 | "o mesmo pipeline atende 1 ou 10.000 instâncias" | RESSALVA → corrigida e reverificada | Número sem fonte | Reescrever sem número |
| 10 | 1 | 5.975 execuções retidas / UI "2500+" / 14 releases em 6 meses | OK | raw/actions_runs.json `total_count`; releases_p1.json | — |
| 11 | 2 | Inventário dos 8 workflows (gatilhos, jobs, matriz de 4 bancos, 7 binários, tags Docker, upgrade-smoke como gate de toda release, stale 30+7 dias, demo só manual) | OK | Leitura dos YAML no clone; fase 1 #1–#10 | — |
| 12 | 2 | Nota sobre workflows dinâmicos na UI de Actions (correção #7 da fase 1) | RESSALVA → corrigida e reverificada | Print 03 mostra Copilot, Dependency Graph, AppPort bridge sem arquivo | Acrescentar uma frase após "8 arquivos" |
| 13 | 2 | 14 releases (7 rc/7 estáveis); 10,8 d; 20,8 d; intervalos 55,0; 41,9; 0,9; 14,5; 6,3; 5,9 | OK | Recalculado: 55,0451; 41,9411; 0,9434; 14,4637; 6,3402; 5,8559 | — |
| 14 | 2 | Datas/horas de 26.11.0, 26.11.1 (22:12 BRT de 15/11), 26.11.2, 26.11.3, 26.12.0-rc.1 | OK | `published_at` em releases_p1.json | — |
| 15 | 2 | Nenhuma 26.11.x chamada de hotfix; 26 commits 26.11.1..26.11.2; 22 commits após 7afb4f36; hotfix v0.27.0→v0.27.1 ~9 h fora da janela | OK | `git rev-list --count`; notas da 26.11.2 | — |
| 16 | 2 | 43 `action_required` (16+15+7+5); 3 Demo Deploy manuais; 4 canary com sucesso entre 02 e 06/12 | OK | raw/actions_runs.json | — |
| 17 | 2 | Notas editoriais ("Highlights", "Fixes and polish") na 26.11.2; #6470 com label Stale e *not planned* | OK | releases_p1.json; itens_60dias.json | — |
| 18 | 2 | Pontuação em "→ [26.10.0](…), (a `26.10-rc.1`…" | RESSALVA → corrigida e reverificada | Vírgula antes de parêntese | Remover a vírgula |
| 19 | 3 | Método sistemático reproduzível (ordenação, passo 8,2667, início 4, fórmula, regra de substituição) | OK | Recalculado com arredondamento half-up (valor exato e 8,2667 dão o mesmo resultado): posições 4, 12, 21, 29, 37, 45, 54, 62, 70, 78, 87, 95, 103, 111, 120, 128, 136, 145, 153, 161, 169, 178, 186, 194, 202, 211, 219, 227, 235, 244 → os 30 números são exatamente os de amostra.json | — |
| 20 | 3 | Composição da amostra "21 PRs e 9 issues (70% PR)" | FALHA → corrigida e reverificada | A amostra tem 23 PRs e 7 issues (#6470, #6550, #6594, #6640, #6659, #6702, #6711) | "23 PRs e 7 issues (76,7% PR)" nas linhas 10 e 65 |
| 21 | 3 | Classificação dos 30 itens (título e corpo lidos em itens_60dias.json) segundo a regra declarada | RESSALVA → corrigida e reverificada | 29 itens seguem a regra sem dúvida. Discutível: #6711 (template de bug, mas pede configuração nova; PR #6714 "allow configuring"). Também dependentes da regra, mas coerentes com ela: #6523/#6541 (i18n), #6584 (teste quebrado), #6558 (bump), #6567 (bump + teste), #6486 (sem descrição) | #6711 acrescentado à análise de sensibilidade |
| 22 | 3 | 20 Ops/10 Eng; 66,67%/33,33%; 16,67 p.p.; sensibilidade 60,00%/53,33%/63,33%/50,00% | OK | Recontado a partir de amostra.json | — |
| 23 | 3 | Verificação complementar dos 248 (114/81/53; 58,46%; 41,54%; 45,97%; 32,66%; 21,37%) | OK | Critério por prefixo reaplicado por script: Issues 23/21/41, PRs 91/60/12 | — |
| 24 | 3 | Cenário 2 e válvula de segurança | OK | Ops > 50% com regra declarada; texto agora admite margem não folgada | — |
| 25 | 3 | Kanban: itens da amostra; regra de coluna vs estado real; #6663/#6661/#6714 abertos e ligados às issues; 8 concluídos mais recentes (por criação e por merge dão o mesmo conjunto); [OPS]/[ENG] por cor e rótulo; 12 OPS/4 ENG | OK | itens_60dias.json; PNG 13_kanban_sre.png lido: legível, legenda com contagem, regra sob cada coluna, fonte no rodapé | — |
| 26 | 4 | Endpoints dos SLIs existem no clone | OK | memo_service.proto linhas 24–50 (`/api/memos`, `/api/{name=memos/*}`); auth_service.proto 21/32/41; server/server.go 86–94 (`/healthz`, timeout 2 s linha 42, 503 "Database unavailable."); fileserver.go 142–143; `/api/sse` em server/api/sse_handler.go; rate limit de signin em internal/ratelimit (30/IP e 10/conta em 15 min) | — |
| 27 | 4 | SLIs com fórmula (bons ÷ válidos), exclusões, ponto de medição; SLO 99,9% ≥ SLA 99,5%; penalidade | OK | etapa4.md 4.1 | — |
| 28 | 4 | Limiar de 300 ms "parece imediata" | RESSALVA → corrigida e reverificada | Afirmação sem fonte | Redigir como decisão de projeto revisável |
| 29 | 4 | Contas: 0,1%; 43,2 min (43 min 12 s); 17,28 min; 7/30 = 23,33%; 1,714x; 17,5 dias; 12,5 dias; 25,92 min (60%); 1,127; 2,469; 1,44 min/dia; SLA 216 min; 17,28/216 = 8%; 4,32 e 0,43 min | OK | Refeitas | — |
| 30 | 4 | Política por faixa usa workflows reais (release.yml por tag, canary, upgrade-smoke com `workflow_dispatch`, rc 26.12.0-rc.1) | OK | Gatilhos conferidos nos YAML | — |
| 31 | 4 | Matriz: Pager só para 1 (migração derruba a instância) e 2 (5xx/burn rate 14,4x, `/healthz` 503); Ticket para disco 80% e canary; Log para 401/429 e rotinas | OK | Regra de ouro aplicada corretamente; 14,4x × 1/720 = 2%/h e 720 ÷ 14,4 = 50 h ≈ 2 dias conferem | — |
| 32 | 4 | Matriz com "6 eventos": linha 4 junta dois eventos e linha 6 junta quatro | RESSALVA → corrigida e reverificada | Enunciado pede 6 eventos | Um evento por linha |
| 33 | 4 | Parágrafo de 2 incidentes/12 h, fadiga, burnout, ações | RESSALVA → corrigida e reverificada | Falta a conta explícita | Inserir "12 h ÷ 2 = 6 h por incidente" |
| 34 | 5 | Título, número, link, abertura 22/11 03:05 BRT, fechamento 22/11 22:14 BRT, MTTR 19 h 08 min 56 s ≈ 19,15 h, 3 h 17 min 13 s até a release, exposição 6 d 8 h 9 min 57 s | OK | issues_6603.json; comentário de 2026-11-23T01:14:05Z; releases_p1.json (26.11.1 01:12:25Z, 26.11.2 09:22:22Z) | — |
| 35 | 5 | Cronologia em ordem e com fontes (08/11 07:16; 15/11 00:44; 15/11 22:01/22:12; 16/11 01:40; 10:13; 10:46→12:03; 22/11 02:40; 03:05; 06:02/06:22; 22:14); 3 h 28 min; 8 h 33 min; 22 commits; 5 d 18 h 19 min | OK | pulls_6571/6572.json, git log, releases_p1.json (created_at da tag 26.11.2 = 09:02:15Z), log do corpo do #6603 (05:40:30Z) | — |
| 36 | 5 | Impacto: MariaDB 11.x (alvo 11.4.13), mesmo digest das tags 26.11.1/26.11/stable, 1 comentário/0 reações, risco de dados, 221,87 min, 5,14x, 99,486% | OK | Corpo do #6603; contas refeitas | — |
| 37 | 5 | Causa raiz: CI sem MariaDB na tag 26.11.1 (`driver: [sqlite, mysql, postgres]`), `IS_VISIBLE` na migração da tag 26.11.1, MariaDB entra em 7afb4f36 (#6572) | OK | `git show 26.11.1:...upgrade-smoke.yml` (linha 49); `git show 26.11.1:store/migration/mysql/26.11/00__add_attachment_memo_index.sql` | — |
| 38 | 5 | "o gate de pré-release ([upgrade-smoke.yml] …)" | FALHA → corrigida e reverificada | Contradiz a correção #6 da fase 1 e a etapa 2: o job roda antes de toda release | "gate que roda antes de toda release, estável ou rc" |
| 39 | 5 | Citação do design doc "three-driver matrix" como prova da época | RESSALVA → corrigida e reverificada | O arquivo só existe a partir do #6572 | Atribuir: documento criado no #6572 descrevendo a situação anterior |
| 40 | 5 | 4 ações com tipo (Prevenção, Detecção, Mitigação, Processo), papel e prioridade; ações ligadas às 4 causas | OK | etapa5.md seção 5 | — |
| 41 | 5 | Lições em 3 colunas, com fatos verificáveis | OK | etapa5.md seção 6 | — |
| 42 | 5 | Linguagem blameless: nenhum nome/usuário; "o pipeline permitiu…", "o processo não tinha…" | OK | grep por logins (b84330808, boojack, estheruary, johnnyjoygh, Gavincent1) em etapa*.md: 0 ocorrências | — |
| 43 | 4–5 | Coerência entre etapas (SLO 99,9%, budget 43,2 min, SLA 216 min e Release Freeze da etapa 4 usados na etapa 5; válvula da etapa 3 retomada na etapa 4) | OK | Valores idênticos | — |
| 44 | Todas | pt-BR, acentuação, vírgula decimal, termos em inglês só técnicos; citações em inglês apenas entre aspas e com tradução/contexto | OK | Leitura integral | — |
| 45 | — | referencias.md (ABNT; Beyer et al. 2016; Workbook 2018 para 14,4x; Aula 8; enunciado; repositório; #6603; Releases; GitHub REST) | OK | URLs sre.google 200 | — |
| 46 | — | AUTOVERIFICACAO.md coerente com o estado final | OK | Anotou a correção 23/7 | — |

## Contagem

- Checagens: 46.
- OK desde o início: 35.
- FALHA: 2 (#20 composição 21/9 em vez de 23/7; #38 "gate de pré-release"). Ambas corrigidas e reverificadas.
- RESSALVA: 9 (#7, #9, #12, #18, #21, #28, #32, #33, #39). Todas corrigidas e reverificadas.
- Links: 92/92 HTTP 200 na primeira rodada; os 5 links novos para `LcAllmeida/analise-sre-memos` também respondem 200 (dependem de o CONTROLADOR manter esses arquivos no repositório público).

## Nota estimada por critério (situação após as correções)

| Critério | Peso | Nota estimada | O que falta para 100% |
|---|---|---|---|
| Evidências reais no GitHub (Etapas 1 e 2) | 20% | 19/20 | Prints altos (08_workflow_*, 3.200–4.300 px) precisam ir recortados e com legenda das linhas relevantes no Word (tarefa do MONTADOR); os números de runs do Actions (2500+ / 5.975 / 21.038) seguem irreconciliáveis. O texto declara isso, mas um avaliador pode descontar |
| Diagnóstico de carga e Kanban (Etapa 3) | 20% | 19/20 | O resultado depende da regra que conta i18n, teste quebrado e bump como toil. Com as 5 decisões ambíguas invertidas, Ops cai a 50,00%. A transparência da análise de sensibilidade reduz o risco, mas o professor pode discordar da regra |
| SLI, SLO, SLA e Error Budget (Etapa 4) | 25% | 24,5/25 | Nada obrigatório. Opcional: error budget do SLO de latência (5% das requisições) e indicar no Word a fórmula de referência do modelo 03 linha a linha (já está) |
| Plantão e alertas (Etapa 4) | 15% | 14,5/15 | Nada obrigatório. Opcional: mostrar quantas páginas por turno a matriz geraria no caso do #6603 (1 incidente: dentro do limite) |
| Postmortem blameless (Etapa 5) | 20% | 19,5/20 | O MTTR usa abertura → fechamento da issue, e o texto declara a métrica. Não há dado de instâncias afetadas (declarado). Print 10 precisa estar no recorte sem "Suggested reviewers" (CONTROLADOR já refez) |
| **Total estimado** | 100% | **96,5/100** | — |

## Status das falhas e ressalvas

| # | Tipo | Arquivo | Status |
|---|---|---|---|
| 20 | FALHA | etapa3.md linhas 10 e 65 | Corrigida ("23 PRs e 7 issues (23 ÷ 30 = 76,7% PR …)") e reverificada |
| 38 | FALHA | etapa5.md, seção 4, item 2 | Corrigida ("o gate que roda antes de toda release, estável ou rc") e reverificada |
| 7 | RESSALVA | etapa2/3/5 (links relativos) | Corrigida (links do repositório público, HTTP 200) e reverificada; não sobrou `](../` |
| 9 | RESSALVA | etapa1.md 1.2 | Corrigida ("publica a mesma imagem para qualquer número de instâncias") e reverificada |
| 12 | RESSALVA | etapa2.md cabeçalho | Corrigida (workflows dinâmicos listados) e reverificada |
| 18 | RESSALVA | etapa2.md 2.2 | Corrigida (vírgula removida) e reverificada |
| 21 | RESSALVA | etapa3.md sensibilidade | Corrigida (#6711: 63,33%; caso extremo de 50,00% declarado) e reverificada |
| 28 | RESSALVA | etapa4.md SLI 2 | Corrigida (300 ms como decisão de projeto revisável após 30 dias de p95) e reverificada |
| 32 | RESSALVA | etapa4.md matriz | Corrigida (linha 4 = canary; linha 6 = backup diário; demais viraram exemplos na justificativa) e reverificada |
| 33 | RESSALVA | etapa4.md plantão | Corrigida ("12 h ÷ 2 incidentes = 6 h por incidente") e reverificada |
| 39 | RESSALVA | etapa5.md seção 4 | Corrigida (design doc atribuído ao #6572; prova principal = workflow na tag 26.11.1) e reverificada |

Pendências fora do escopo do ANALISTA: (1) MONTADOR: recortar/legendar os prints altos e usar o print 10 recortado; preencher `[RA]`, turma e semestre. (2) CONTROLADOR: manter `dados/` e `analise/` no repositório público `LcAllmeida/analise-sre-memos`, porque o texto agora aponta para lá.

Uso de rede pelo AUDITOR FASE 2: 0 chamadas à API; cerca de 100 páginas github.com via curl (1 s entre pedidos).

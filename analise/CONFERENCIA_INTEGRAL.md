# Conferência integral — Trabalho Prático N3 (usememos/memos)

Conferente: CONFERENTE INTEGRAL. Data: 07/12/2026.
- Referência de autoridade: `Downloads\Trabalho Sergio\trabalho_n3.pdf` (5 p.) e modelos 01–04 (.docx, texto extraído com zipfile, parágrafos e células).
- Fontes de conferência: `dados\` (itens_60dias.json, releases.json, actions_runs.json, COLETA.md), clone `memos-src\memos` no SHA `16bcfc31…` (e tags 26.11.0, 26.11.1, 26.11.2), páginas do GitHub (sem api.github.com).
- PDF conferido: versão inicial de 28 p. (números de página "p.X (28)") e versão final de **28 p.** (números "p.X (final)").
- Estado do PDF final: 0 erros de montagem, `-Strict` sem placeholder, 17 figuras, Word fechado.

---

## Passo 1 — Matriz de conformidade com o enunciado

Legenda: SIM = atendido por completo; PARCIAL = atendido com ressalva; NÃO = ausente. Página = PDF final (28 p.).

| # | Requisito (texto do professor) | Onde no PDF final | Atendido? | Observação |
|---|---|---|---|---|
| G1 | Natureza: "análise técnica, diagnóstica e documental de um repositório open-source real" | todo o relatório | SIM | Nada foi executado; a análise usa repositório, Actions, issues, PRs e releases |
| G2 | "Não é necessário programar nem executar o sistema localmente" | — | SIM | O clone foi só lido (código e git log), sem executar o sistema |
| G3 | Formato: "Relatório técnico em PDF" | arquivo .pdf | SIM | 28 páginas, gerado do modelo 01 |
| G4 | "contendo obrigatoriamente links diretos" | todas as etapas | SIM | 98 URLs distintas, todas com HTTP 200 (ver Passo 3) |
| G5 | "e capturas de tela das evidências inspecionadas no GitHub (workflows" | p.6–8, Fig. 2–7 | SIM | Pasta de workflows, 4 YAML e aba Actions |
| G6 | "… issues" | p.13, Fig. 10; p.25–26, Fig. 13–14 | SIM | |
| G7 | "… pull requests" | p.14, Fig. 11; p.26, Fig. 15–16 | SIM | |
| G8 | "… e releases)" | p.10, Fig. 8–9; p.27, Fig. 17 | SIM | |
| G9 | Base teórica: Aula 8 e Beyer et al. (SRE book) | p.3 (Síntese), p.17–20; Referências p.28 | SIM | Capítulos 1, 3, 4, 5, 6, 11, 15 e Workbook cap. 5 citados |
| G10 | Regra de evidência: "afirmações sobre automação, bugs, carga operacional e incidentes devem citar os respectivos links ou números de issues/PRs" | todas as etapas | SIM | Cada afirmação tem link ou #número; conferido frase a frase |
| P1 | "Selecione um (1) dos 10 projetos" da Tabela 1 | capa p.1 | SIM | usememos/memos = projeto 6 da Tabela 1 |
| E1a-1 | Apresente o projeto: link do repositório | p.1 (capa e Etapa 1) | SIM | |
| E1a-2 | … finalidade | p.1, tabela 1.1 "Propósito do Software" | SIM | Citação do README |
| E1a-3 | … público-alvo | p.1, "Público-Alvo / Usuários" | SIM | |
| E1a-4 | … principais tecnologias identificadas no README.md | p.1, "Principais Tecnologias" | SIM | Diz, com honestidade, que a stack está no AGENTS.md e não no README; conferido no clone |
| E1b-1 | Tradicional: pacotes manuais | p.2, "Forma de Deploy" | SIM | binário copiado à mão |
| E1b-2 | … acesso SSH | p.2 | SIM | "SSH/SCP" |
| E1b-3 | … servidores snowflake | p.3, "Gestão de Servidores" | SIM | |
| E1b-4 | … escalabilidade linear da equipe | p.3, "Escalabilidade da Equipe" | SIM | |
| E1b-5 | … conflito Dev vs. Ops | p.3, "Relação Dev vs. Ops" | SIM | "Muralha da Confusão" |
| E1b-6 | DevOps/SRE: "class SRE implements interface DevOps" | p.3, Síntese | SIM | |
| E1b-7 | … automação | p.2–3 | SIM | release.yml, canary, upgrade-smoke |
| E1b-8 | … escala sublinear | p.3 | SIM | |
| E2-0 | Inspecione .github/workflows/, aba Actions, Dockerfile/Makefile | p.4–9 | SIM | Dockerfile analisado; ausência de Makefile registrada |
| E2a-1 | Tabela com "pelo menos 4 automações reais" | p.4–5 | SIM | 8 workflows + 4 automações fora de workflows |
| E2a-2 | … nome do arquivo/workflow (com link) | p.4–5 | SIM | links fixados no SHA |
| E2a-3 | … evento disparador (push, pull_request, release) | p.4–5 | SIM | conferido em cada YAML do clone |
| E2a-4 | … qual trabalho manual repetitivo (Toil) ela substitui | p.4–5 | SIM | "Toil eliminado" em cada linha |
| E2b-1 | Releases/Tags: entregas frequentes? | p.8, "Frequência" | SIM | 14 releases em 6 meses, 10,8 dias (recalculado) |
| E2b-2 | … pre-releases/canary? | p.8 | SIM | rc e imagem canary |
| E2b-3 | … hotfixes recorrentes? | p.8 | SIM | Não; caso #6603 |
| E2b-4 | Tarefas que ainda dependem de intervenção humana | p.9, tabela | SIM | 8 tarefas com evidência |
| E3-1 | "amostragem real de 20 a 30 itens recentes" | p.11–13 | SIM | 30 itens |
| E3-2 | "(combinando Issues e/ou Pull Requests dos últimos 30 a 60 dias)" | p.11 | SIM | 23 PRs + 7 issues, 07/10 a 06/12/2026 (60 dias) |
| E3-3 | "registrando seus respectivos números/links" | p.11–13 | SIM | |
| E3a | Classificar cada item: "Operação / Correção de Bugs / Suporte (Toil)" ou "Engenharia / Automação / Novas Funcionalidades" | p.11 (regra), p.11–13 (tabela) | SIM | Rótulos agora iguais aos do professor |
| E3b-1 | Calcular o percentual de cada categoria | p.14 | SIM | 20/30 = 66,67%; 10/30 = 33,33% |
| E3b-2 | Verificar o limite da "Regra dos 50% (Ops Cap)" | p.14 | SIM | ultrapassado em 16,67 p.p. |
| E3c-1 | Enquadrar em "Cenário 1: Sistema Maduro", "Cenário 2: Sobrecarga de Ops" ou "Cenário 3: Equilíbrio Ideal 50/50" | p.14 | SIM | "Cenário 2: Sobrecarga de Ops", com os 3 rótulos do professor |
| E3c-2 | Justificar se seria necessário acionar a "Válvula de Segurança" | p.14–15 | SIM | Sim, com 3 medidas e critério de desligamento |
| E3d-1 | "Quadro Kanban SRE ilustrativo (Trello, Miro, PowerPoint, Word ou desenhado)" | p.16 | SIM | Tabela no Word + Figura 12 |
| E3d-2 | "distribuindo parte dos itens reais coletados" | p.16 | SIM | 16 de 30 itens |
| E3d-3 | "nas colunas Backlog, Em Progresso, Em Revisão e Concluído" | p.16 | SIM | |
| E3d-4 | "diferenciando visualmente cartões de Ops/Bugs e cartões de Engenharia/Automação" | p.16 (tabela e Fig. 12) | SIM | Agora também na tabela do Word: [OPS] fundo laranja, [ENG] fundo verde, com legenda |
| E4-0 | Produção 24/7, contrato técnico | p.17 | SIM | Cenário de operação descrito |
| E4a | "2 SLIs claros e mensuráveis" | p.17–18 | SIM | Disponibilidade e latência, com fórmula e endpoints reais |
| E4b-1 | "SLO interno e SLA contratual coerentes (SLO ≥ SLA)" | p.17–18 | SIM | 99,9% ≥ 99,5% |
| E4b-2 | Explicar por que 100% é "técnica e financeiramente inviável" | p.17, p.18 | SIM | Cadeia de dependências, custo exponencial, travamento da inovação |
| E4c-1 | "Error Budget = 100% − SLO" | p.18 | SIM | 0,1% |
| E4c-2 | "mês comercial de 30 dias (720 horas = 43.200 minutos)" | p.17 e p.18–19 | SIM | |
| E4c-3 | "tempo máximo de downtime permitido em minutos" | p.19 | SIM | 43,2 min |
| E4d-1 | Simular instabilidade na 1ª semana (7 dias) consumindo "40% do Error Budget mensal" | p.19 | SIM | 17,28 min |
| E4d-2 | "calcule a taxa de queima (Burn Rate) em relação ao esperado para 7 dias (≈ 23,3% do mês)" | p.19 | SIM | 40 ÷ 23,33 = 1,71x |
| E4d-3 | Descrever "congelamento de lançamentos (Release Freeze)" ao atingir 100% | p.19 | SIM | Linha "Política de Release Freeze" + tabela por faixa |
| E4e-1 | Matriz de Alertas e Plantão (On-Call) com "6 eventos típicos" | p.20 | SIM | |
| E4e-2 | Classificar em "Alerta Urgente (Pager)", "Alerta Informativo (Ticket/E-mail)" ou "Registro de Log" | p.20 | SIM | Agora com os rótulos exatos do professor (2/2/2) |
| E4e-3 | Justificar com a "regra de ouro do pager" | p.20 | SIM | |
| E4e-4 | "no máximo 2 incidentes graves por turno de 12 horas (≈ 6 horas por incidente)" | p.20 | SIM | 12 h ÷ 2 = 6 h |
| E5-0 | "1 bug grave, falha crítica ou regressão real", de preferência encerrada | p.21 | SIM | #6603, fechada como completed |
| E5a-1 | Título | p.21 | SIM | |
| E5a-2 | Número | p.21 | SIM | |
| E5a-3 | Link direto da issue | p.21 | SIM | |
| E5a-4 | Datas de abertura e fechamento | p.21 | SIM | 22/11 03:05 e 22:14 BRT |
| E5a-5 | Tempo total de resolução como aproximação de MTTR | p.21 | SIM | 19 h 08 min 56 s ≈ 19,15 h |
| E5b-1 | "Relatório de Postmortem Blameless (Sem Culpados) completo no formato da Aula 8" | p.21–27 | SIM | Modelos 01 e 04 |
| E5b-2 | (1) Resumo do Incidente | p.21 | SIM | |
| E5b-3 | (2) Impacto | p.21–22 | SIM | |
| E5b-4 | (3) Cronologia | p.22 e p.23 | SIM | 11 eventos |
| E5b-5 | (4) Causa Raiz, sem culpar pessoas | p.22 | SIM | 4 causas sistêmicas, sem nomes |
| E5b-6 | (5) Ações Corretivas de Engenharia/Automação | p.22, p.23–24 | SIM | 4 ações com Tipo/Responsável/Prioridade |
| E5b-7 | (6) Lições Aprendidas | p.22, p.24 | SIM | 3 colunas do modelo 04 |
| C1–C5 | Critérios de avaliação (5) | — | SIM | Cobertos pelas linhas acima |

**Total: 71 requisitos atômicos (10 gerais + 1 de escolha + 60 das etapas). SIM 71, PARCIAL 0, NÃO 0.**
Antes desta conferência, 6 deles estavam PARCIAIS por terminologia ou forma: E3a, E3c-1, E3c-2 (rótulos fora do padrão do professor), E3d-4 (cor só na figura, não na tabela), E4e-2 (só "Pager/Ticket/Log") e E4d-3 (texto do freeze repetido). Todos foram corrigidos.

---

## Passo 2 — Fidelidade aos modelos (campo a campo)

| Modelo | Campo / rótulo | No PDF final | Situação |
|---|---|---|---|
| 01 | Caixa "Instruções de Uso deste Modelo" | removida | OK (o modelo manda apagar) |
| 01 | Identificação: Aluno(a) / Integrantes; Disciplina / Turma / Semestre; Projeto; Link; Data da Coleta | p.1 | OK; [RA] e [Turma] em amarelo, de propósito |
| 01 | 1.1 Dimensão: Propósito, Público-Alvo, Principais Tecnologias, Criticidade Operacional | p.1 | OK |
| 01 | 1.2 Critério: Forma de Deploy, Escalabilidade da Equipe, Gestão de Servidores, Relação Dev vs. Ops (3 colunas) | p.2–3 | OK |
| 01 | 2.1 # / Arquivo/Workflow (com Link) / Evento Disparador / Toil Eliminado (O que Evita Fazer Manualmente) | p.4–5 | OK; a 4ª coluna junta "O que Executa" (modelo 02) e "Toil Eliminado"; cabeçalho agora "O que Executa e Toil Eliminado (O que Evita Fazer Manualmente)" |
| 02 | "O que Executa" | p.4–5, em cada linha | OK |
| 02 | Gatilho (Trigger) | = "Evento Disparador" | OK |
| 01 | 2.2 caixa de análise + "1 captura de tela da aba Actions ou Releases" | p.8 caixa; Fig. 7–9 | OK |
| 01 | 3.1 # / Item (Número, Título e Link) / Tipo / Classificação SRE / Status | p.11–13 | OK; coluna "Justificativa" a mais; classificação agora "Ops/Bug (Toil)" ou "Engenharia/Automação", como no modelo |
| 02 | Ficha de amostragem (25 itens) | 30 itens | OK (enunciado aceita 20–30) |
| 01 | 3.2 Indicador: Total de Itens Amostrados; Itens de Ops / Bugs / Suporte (Toil); Itens de Engenharia / Automação; Cenário de Enquadramento; Acionar Válvula de Segurança? | p.14 | **Corrigido**: antes os rótulos eram reescritos em minúsculas pelo gerador; agora são os do modelo |
| 02 | Fórmulas (Itens ÷ N) × 100; "Ops (%) > 50%" | p.14 (lista de contas) | OK |
| 01/02 | 3.3 Kanban: Backlog / Em Progresso / Em Revisão / Concluído com [OPS]/[ENG] | p.16 | OK; **melhorado** com sombreamento e legenda (modelo 02 sugere legenda) |
| 01 | 4.1 Elemento: SLI 1 (Disponibilidade), SLI 2 (Latência / Desempenho), SLO Interno (Meta da Equipe), SLA Contratual (Clientes), Por que 100% é a Meta Errada? | p.17 | **Corrigido**: rótulos do modelo restaurados (antes "meta errada" em minúscula) |
| 03 | Nível / Indicador / Meta Definida / Justificativa para o Domínio do Projeto | p.17–18 | OK; cabeçalho com a grafia do modelo |
| 03 | Explicação "por que buscar 100% …" | p.18 | OK |
| 01 | 4.2 Cálculo / Política: Error Budget Mensal (%), Error Budget Mensal (minutos), Simulação 1ª Semana (40% consumido), Política de Release Freeze | p.18–19 | **Corrigido**: rótulos do modelo 01 restaurados; linhas extras: Taxa de Queima (Burn Rate), Projeção de Esgotamento, Saldo após a 1ª Semana |
| 03 | Fórmula de Referência (100% − SLO; 43.200 min × EB%; 0,40 × downtime; 40% ÷ (7/30 × 100%)) | p.18–19, "Fórmula:" em cada linha | OK |
| 03 | Faixas: 0% a 50% (Zona Saudável), 51% a 99% (Zona de Alerta), 100% Esgotado (Release Freeze) | p.19 | OK; grafia "Esgotado" corrigida; cabeçalho "Ação Obrigatória no Pipeline de Lançamentos" |
| 01 | 4.3 # / Evento Típico do Sistema / Classificação (Pager / Ticket / Log) / Justificativa Técnica (Regra de Ouro do Pager) | p.20 | **Corrigido**: antes "Destino" e "Ação esperada…"; agora rótulos do modelo 01, com "e Ação Esperada" do modelo 03 |
| 01/03 | Caixa de sustentabilidade de plantão (2 incidentes/12 h, ~6 h, fadiga, burnout) | p.20 | OK |
| 03 | Janela de Medição 30 dias (720 h / 43.200 min) | p.17 | OK |
| 01 | Etapa 5: Título e Número da Issue; Link Direto; Abertura / Fechamento / MTTR Estimado | p.21 | OK |
| 04 | Data/Hora de abertura e fechamento (HH:MM) | p.21 | OK |
| 04 | MTTR Estimado | p.21 | OK |
| 04 | Severidade Estimada (Sev-1/2/3) | p.21 | OK (Sev-2) |
| 01 | Seções 1. Resumo … 6. Lições Aprendidas | p.21–22 | OK |
| 04 | Cronologia: Data / Hora; Evento Registrado (com base na Issue / PR / Release) | p.23 | OK; cabeçalho com a grafia do modelo |
| 04 | Ações: # / Ação de Engenharia / Automação Proposta / Tipo / Responsável (Papel) / Prioridade | p.23–24 | OK; Prevenção, Detecção, Mitigação e Processo, como no modelo |
| 04 | Lições: O que Funcionou Bem / O que Precisa Melhorar / Onde Tivemos Sorte | p.24 | OK; cabeçalho com a grafia do modelo |
| 01 | Ordem das seções: Identificação → Etapas 1–5 | 1→5 | OK; Referências no fim |

---

## Passo 3 — Achados da conferência palavra a palavra

### 3.1 Contas refeitas (todas conferem)
- Regra dos 50%: 20/30 = 66,67%; 10/30 = 33,33%; excesso de 16,67 p.p. Sensibilidade: 18/30 = 60,00%; 16/30 = 53,33%; 19/30 = 63,33%; 15/30 = 50,00%. Composição: 23/30 = 76,7%; 163/248 = 65,7%.
- Verificação sobre os 248 itens, recalculada com o critério descrito: Issues 23/21/41, PRs 91/60/12, total 114/81/53. 114/195 = 58,46%; 81/195 = 41,54%; 114/248 = 45,97%; 81/248 = 32,66%; 53/248 = 21,37%.
- Amostragem sistemática: k = 8,2667; posições recalculadas (4, 12, 21, …, 235, 244) e os 30 números, tipos e estados conferem com `itens_60dias.json`.
- Error Budget: 100 − 99,9 = 0,1%; 43.200 × 0,001 = 43,2 min (43 min 12 s); 0,40 × 43,2 = 17,28 min (17 min 16,8 s ≈ 17 s); 7/30 = 23,33%; 40/23,33 = 1,714x; 30/1,714 = 17,5 dias (= 7/0,40); sobra de 25,92 min (60%) ÷ 23 = 1,127 min/dia; 17,28/7 = 2,469; 43,2/30 = 1,44; SLA 99,5% = 216 min; 17,28/216 = 8%; 14,4x em 1 h = 2% do budget, esgota em 30/14,4 = 2,08 dias; 99,99% = 4,32 min; 99,999% = 0,43 min; 12 h ÷ 2 = 6 h.
- Releases: 14 na janela (7 estáveis, 7 rc); média de 13 intervalos = 10,84 dias; estáveis 55,0; 41,9; 0,9; 14,5; 6,3; 5,9 → 20,76 dias. Hotfix v0.27.0 → v0.27.1 = 9 h 14 min.
- Postmortem (UTC → BRT): #6536 aberto 08/11 07:16 e mesclado 15/11 00:44; tag 26.11.1 22:01 e release 22:12 (15/11); #6571 aberto 16/11 01:40 (3 h 28 min 04 s após a release) e mesclado 10:13 (8 h 32 min 39 s ≈ 8 h 33 min); #6572 10:46 → 12:03; tag 26.11.2 06:02 e release 06:22:22 (22/11); #6603 aberta 03:05:09 e fechada 22:14:05 → MTTR 19 h 08 min 56 s = 19,149 h; abertura → release 3 h 17 min 13 s; exposição 6 d 8 h 9 min 57 s; #6572 → 26.11.2 5 d 18 h 19 min; 02:40:30 → 06:22:22 = 221,87 min; 221,87/43,2 = 5,14; 1 − 221,87/43.200 = 99,486%.
- Git: 26 commits em 26.11.1..26.11.2; 22 depois do #6572; 26.11.1 = 938ceae; `driver: [sqlite, mysql, postgres]` e `mysql:8.4` na tag 26.11.1; 26.11.0 sem o diretório `mysql/26.11`; design doc criado no #6572 com "three-driver matrix".
- Actions: 5.975 execuções; página de 100 execuções; 43 `action_required` (16/15/7/5); Canary 4 sucessos; Demo Deploy 3 manuais.
- Workflows e endpoints conferidos no clone: gatilhos, matrizes, golangci-lint v2.14.0, `-race` exceto store, Codecov só em push na main, 7 binários, 3 plataformas Docker, tags `<versão>`/`YY.MM`/`stable`, stale 30+7 dias e cron `17 2 * * *`, `/healthz` com 2 s, rotas REST/Connect/arquivos, `ratelimit.go`, CODEOWNERS `@usememos/moderators`.

### 3.2 Achados e correções

| Pág. (28) | Trecho | Problema | Correção | Fonte |
|---|---|---|---|---|
| 4 | "a aba Actions, no print 03, lista também…" | Cita o nome do arquivo ("print 03") em vez da figura; parênteses aninhados | Frase reescrita: "A aba Actions lista também workflows dinâmicos … (Copilot, …); eles não entram no inventário abaixo." (`etapa2.md`) | — |
| 8 | "marcada Pre-release em Figura 8" | Regência ("em Figura") | "marcada como *Pre-release*; ver Figura 8" (`etapa2.md`) | — |
| 4 | Backend Tests, gatilho "… `.golangci.yaml` ou o próprio workflow" | Omitia um caminho do filtro | "…, a action `setup-go` ou o próprio workflow" (`etapa2.md`) | `backend-tests.yml`, linha 14 |
| 5 | Dockerfile: "usuário não-root UID 10001" | Impreciso: o Dockerfile declara `USER root`; quem troca para o UID 10001 é o `entrypoint.sh` via `su-exec` | "o `entrypoint.sh` inicia como root, ajusta as permissões do volume e roda o memos como usuário não-root (UID 10001) via `su-exec`" (`etapa2.md`) | `scripts/Dockerfile`, linhas 31–44; `entrypoint.sh`, linha 20 |
| 4 | release.yml: "retaguear `stable` à mão" | Anglicismo | "reapontar a tag `stable` à mão" (`etapa2.md`) | — |
| 5, 8, 9 | "entre 02 e 06/12/2026" (Canary e Demo) e "(01 a 06/12/2026)" | As datas são UTC (a 1ª execução da Demo foi 01/12 23:06 BRT), mas o resto do relatório usa BRT | Indicado "datas em UTC" (`etapa2.md`) | `actions_runs.json` |
| 3 | "Muralha da confusão" | Grafia diferente do modelo 01 ("Muralha da Confusão") | Maiúsculas (`etapa1.md`) | Modelo 01 |
| 11 | Categorias "Ops / Bug / Suporte (Toil)" e "… Novas funcionalidades" | Rótulos diferentes dos do enunciado | "Operação / Correção de Bugs / Suporte (Toil)" e "Engenharia / Automação / Novas Funcionalidades" (`etapa3.md`) | Enunciado, Etapa 3a |
| 11–13 | Classificação "Engenharia" (10 linhas) | Modelo 01: "Engenharia/Automação" | "Engenharia/Automação" (`etapa3.md`) | Modelo 01, tabela 3.1 |
| 14 | "Cenário 2 — Sobrecarga de Ops"; regra "Cenário 1; … Cenário 3" | Rótulos sem o nome dos cenários do professor | "Cenário 2: Sobrecarga de Ops"; "Cenário 1: Sistema Maduro; Cenário 3: Equilíbrio Ideal 50/50" (`etapa3.md`) | Enunciado, Etapa 3c |
| 15 | "(Cenário 3 limítrofe)"; "Válvula de segurança: o que fazer"; "a válvula é desligada" | Terminologia do professor | "(Cenário 3: Equilíbrio Ideal 50/50, limítrofe)"; "Válvula de Segurança" (`etapa3.md`, `etapa4.md`) | Enunciado |
| 14, 17–18 | Rótulos das tabelas 3.2 e 4.1 em minúsculas ("Acionar válvula de segurança?", "Por que 100% é a meta errada?") | O gerador sobrescrevia os rótulos do modelo 01 | O gerador mantém a coluna 1 do modelo (`gerar_conteudo.py`) | Modelo 01 |
| 18–19 | 4.2: "Error Budget (%)", "Downtime mensal permitido (min)", "Simulação semana 1 (40% gasto)" | Rótulos do modelo 01 trocados | Rótulos do modelo 01 + 3 linhas extras com nome próprio (`gerar_conteudo.py`) | Modelo 01 |
| 19 | Texto completo do freeze repetido na linha "Política de Release Freeze" e na faixa "100%" | Redundância (pendência 14 da revisão final) | A linha 100% agora resume ("congelamento total … regras completas na linha 'Política de Release Freeze' da tabela anterior"); nenhum conteúdo perdido (`gerar_conteudo.py`) | — |
| 18 | "Margem de 0,4 ponto entre SLO e SLA" | Unidade imprecisa | "0,4 ponto percentual" (`etapa4.md`) | — |
| 20 | Matriz: "Pager", "Ticket", "Log"; cabeçalhos "Destino", "Ação esperada…" | Professor exige "Alerta Urgente (Pager)", "Alerta Informativo (Ticket/E-mail)", "Registro de Log"; cabeçalhos diferentes do modelo 01 | Rótulos exatos nas 6 linhas e no parágrafo da regra de ouro; cabeçalhos "Classificação (Pager / Ticket / Log)" e "Justificativa Técnica (Regra de Ouro do Pager) e Ação Esperada" (`etapa4.md`, `gerar_conteudo.py`) | Enunciado, Etapa 4e; modelo 01 |
| 20 | "12 h ÷ 2 incidentes = 6 h por incidente. Cada incidente consome em média cerca de 6 horas…" | Repetição da mesma ideia em duas frases | Fundidas: "… = 6 h por incidente, o tempo médio que cada um consome entre mitigação, …" (`etapa4.md`) | — |
| 21 | "Prints: Figuras 13 e 14, Figura 15, Figura 16, Figura 17." | Redação truncada | "Prints: Figuras 13 a 17." (`gerar_conteudo.py`) | — |
| 23–24 | Cabeçalhos "Data / hora (BRT)", "Responsável (papel)", "O que funcionou bem"… | Grafia diferente da do modelo 04 | Grafia do modelo (`gerar_conteudo.py`) | Modelo 04 |
| 8–9 | Título "Tarefas que ainda dependem…" e cabeçalho da tabela sozinhos no pé da p.8 | Cabeçalho órfão | `repeat_header` agora também mantém a 1ª linha junto da seguinte (`montar.ps1`) | — |

Sem erro de fato, de conta ou de conclusão: as conclusões (66,67% Ops, Cenário 2, SLO 99,9%, SLA 99,5%, postmortem do #6603) foram mantidas.

### 3.3 Coerência entre seções
248 = 85 + 163; 23 PRs / 7 issues; 20/10; 41 issues sem tipo; 14 releases e 10,8 dias; 43,2 / 17,28 / 216 min; "~6 dias" = 5 d 18 h 19 min; 3 h 28 min; 3 h 17 min; 26 e 22 commits: os mesmos valores em todas as seções.

### 3.4 Figuras
- 17 figuras numeradas em sequência, todas citadas no texto, cada uma com legenda e fonte com link. As legendas conferem com o recorte.
- Blameless: nenhum texto ou print associa pessoa ao erro. O autor do #6536 não aparece. Aparecem só o relator (Fig. 13), quem corrigiu (Fig. 15–16), o mantenedor (Fig. 14) e autores de commits sem relação com o incidente (Fig. 1–6).
- 10_postmortem_pr.png (refeito, 1440 × 830): termina no evento "requested a review from a team"; a seção do bot (CodeRabbit, "Suggested reviewers") fica fora do arquivo. Conferido visualmente.

### 3.5 Links
- 98 URLs reais distintas do `conteudo.json` testadas com `curl -L` (github.com, sre.google, docs.github.com; 1 s de pausa; sem api.github.com): **98/98 HTTP 200**.
- Um "404" do teste era artefato da extração (`…/issues/6603\nPRs`, quebra de linha do JSON colada à URL); o link real `/issues/6603` deu 200.

### 3.6 Português
Revisão frase a frase do texto extraído (`pdftotext`) e das páginas renderizadas: acentuação, crase, concordância e padrão numérico (vírgula decimal, ponto de milhar) corretos. Inglês só em citações, títulos de issues, nomes técnicos e termos do próprio enunciado (Toil, Release Freeze, Burn Rate…). As correções de redação estão na tabela 3.2.
- Detalhe estético não corrigido: o Word quebra a linha no hífen dentro de código (`-race`, `[0-9]`) na tabela 2.1. A leitura não fica prejudicada.

---

## Passo 4 — Melhorias pendentes da revisão final

| Item | Decisão | Detalhe |
|---|---|---|
| a) Prints em tema claro | **Feito (11 de 15)** | `--blink-settings=preferredColorScheme=1` funcionou de primeira (GitHub em tema claro). Refeitos com o mesmo nome: 02, 04, 05, 08 × 4, 09, 10, 11, 12. Comparei cada um lado a lado com o original: o conteúdo é idêntico, mudam só os contadores relativos ("5 days ago", "59 commits since"). Os recortes do gerador continuaram válidos (mesmas coordenadas). O 10 foi recortado em 830 px, acima do bot. **Mantidos em tema escuro: 01, 03, 06 e 07.** São páginas dinâmicas com legenda e dados "em 06/12/2026" (contagem de commits, execuções `action_required`, issues e PRs abertos), e refazê-las hoje mostraria outros dados. Originais guardados em `scratchpad\evid_escuro_backup`. |
| b) Kanban colorido no Word | **Feito** | Nova operação `shade_tags` no `montar.ps1`: [OPS] com fundo FFD8C2 e etiqueta B23A06 em negrito; [ENG] com fundo CDECCF e etiqueta 1F6F30 (as cores da Figura 12); células vazias em branco. Legenda acrescentada acima do quadro. |
| c) Espaço antes dos parágrafos colados a tabelas | **Feito** | `Write-ParaText` aplica SpaceBefore de 8 pt quando o parágrafo anterior está numa tabela ("Síntese.", "Automações fora…", "Sensibilidade…", "Interpretação." etc.). |
| d) Freeze em duplicata na 4.2 | **Feito** | O texto completo ficou na linha do modelo 01; a faixa 100% da tabela do modelo 03 tem um resumo e remete à linha. |
| extra | **Feito** | O cabeçalho órfão da tabela de tarefas manuais (p.8) e a página em branco antes da Etapa 5 (parágrafo vazio do modelo depois do quadro de plantão) foram resolvidos com a nova operação `tight_after_table`. |

Arquivos de ferramenta alterados: `relatorio\gerar_conteudo.py`, `relatorio\ferramenta\montar.ps1` (ASCII mantido nas linhas novas), `relatorio\conteudo.json` (regerado).

### Montagem final (07/12/2026, 12:17)
- A conferência visual da versão de 29 p. mostrou a **p.17 inteira em branco**: o parágrafo vazio do modelo antes do título da Etapa 4, que tem quebra de página. Criei a operação `drop_empty_before_breaks` (`montar.ps1`, chamada no LAYOUT do `gerar_conteudo.py`), que tratou 3 parágrafos.
- Resultado: **28 páginas**, 177 operações, 0 erros, 17 figuras, nenhum placeholder, `-Strict` OK, WINWORD encerrado (`tasklist`: 0 processos).
- Mapa final: Etapa 1 p.1; Etapa 2 p.4; Etapa 3 p.11; Kanban p.16; Etapa 4 p.17; 4.3 p.20; Etapa 5 p.21; Figuras 13–17 p.25–27; Referências p.28.
- As novas operações estão documentadas em `relatorio\ferramenta\FORMATO_CONTEUDO.md`.

---

## Verificação final
- Folha de contatos com as 28 páginas e leitura página a página: nenhuma página em branco, nenhum cabeçalho de tabela órfão, nenhuma figura cortada. Kanban colorido com legenda (p.16). Matriz de alertas com os rótulos do professor (p.20). Freeze sem duplicata (p.19). Parágrafos sob tabelas com espaço (p.3, 5, 14, 19, 20).
- Texto do PDF final (`pdftotext`): sem palavras repetidas, marcação Markdown ou "**" soltos. Os "achados" da varredura automática eram sequências legítimas de células de tabela.
- [RA] e [Turma] continuam em destaque amarelo, de propósito.
- Conclusões mantidas: 66,67% Ops, Cenário 2, SLO 99,9%, SLA 99,5%, postmortem do #6603.
- Nenhum commit feito.

## Nota provável por critério (pesos do professor)

| Critério | Peso | Nota provável | Motivo |
|---|---|---|---|
| Evidências (links e prints) | 20 | 19,5 | 98/98 links com 200, 17 figuras legendadas com fonte. Só 4 prints ficaram em tema escuro (escolha consciente) |
| Etapa 3 (Regra dos 50% e Kanban) | 20 | 19,5 | Amostra sistemática reproduzível, contas certas, sensibilidade, terminologia exata, Kanban em duas formas |
| SLI/SLO/Error Budget | 25 | 24,5 | Contas exatas, burn rate, freeze por faixa ligado ao pipeline real |
| Plantão (matriz de alertas) | 15 | 14,5 | 6 eventos 2/2/2, rótulos do professor, regra de ouro, 12 h ÷ 2 = 6 h |
| Postmortem blameless | 20 | 19,5 | Linha do tempo com segundos, causa sistêmica sem nomes, ações nos 4 tipos do modelo 04 |
| **Total** | 100 | **≈ 97,5** | Riscos residuais: extensão (28 p.) e a quebra de hífen dentro de código na tabela 2.1 |

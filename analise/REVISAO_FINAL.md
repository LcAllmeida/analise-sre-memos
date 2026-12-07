# Revisão final — leitura como o professor (Processo de Software, Me. Sergio Souza Novak)

Revisor: REVISOR FINAL. Data: 07/12/2026.
- PDF revisado: `relatorio/Relatorio_N3_memos_Lucas_Ribeiro.pdf`.
- Versão inicial: 29 páginas. **Versão final: 28 páginas**, 17 figuras, 0 erros de montagem, nenhum placeholder (`-Strict` passou).
- Os números de página abaixo são os da versão inicial (29 p.), salvo indicação "(final)".

## 1. Problemas encontrados

| # | Pág. (29 p.) | Problema | Situação |
|---|---|---|---|
| 1 | 12 | Incoerência: a seção 3.0 dizia "23 PRs e 7 issues", mas a frase de abertura da 3.1 dizia "21 PRs e 9 issues". A tabela tem 23 PRs e 7 issues. O texto antigo estava fixo no gerador. | **Corrigido** em `gerar_conteudo.py`: a contagem agora sai da própria tabela, com um `assert`. |
| 2 | 20 | Sinal de porcentagem dobrado na tabela 4.2: "Política por faixa de consumo (0–50%%, 51–99%%, 100%%)". | **Corrigido** no gerador. |
| 3 | 8, 9, 19 | Crases literais aparecendo no PDF: "mesclada na \`main\`", "\`action_required\`", e no SLI 2 "\`GET /api/memos\`…". Causa: o `montar.ps1` não processa código dentro de negrito. | **Corrigido**: a função `fx()` do gerador agora tira as crases dentro de `**…**`. |
| 4 | 2, 6–8, 10–11, 14–15, 26–28 | Prints ilegíveis no tamanho impresso: texto com 3 a 4 pt, porque o print inteiro de 1440 px ia para 12–13,5 cm. | **Corrigido** com recortes no conteúdo útil e largura de 14–16 cm. Ver a tabela 2. |
| 5 | 7 | A legenda da Figura 4 (upgrade-smoke.yml) prometia "início dos jobs", mas o recorte só mostrava os gatilhos e os paths. | **Corrigido**: a legenda agora diz "propósito, gatilhos (on:) e parte dos caminhos monitorados". |
| 6 | 10 | A legenda da Figura 8 citava a "lista das versões anteriores", que não aparecia no recorte novo. | **Corrigido**: a legenda remete à Figura 9 (Tags). |
| 7 | 11 | A Figura 9 ficava sozinha numa página, com 75% de espaço em branco. | **Corrigido**: as Figuras 8 e 9 ficam juntas numa página (p. 10 e 11 da versão final, sem buraco). |
| 8 | 26 | O recorte da Figura 14 mostrava um fragmento do bloco anterior ("CREATE INDEX") e a faixa "Sign up for free" do GitHub. | **Corrigido** (y 2755–2995). |
| 9 | 27 | A Figura 16 terminava num bloco do bot CodeRabbit cortado no meio. A Figura 17 cortava a linha "Windows ARM64". | **Corrigido**: os recortes param antes do bot e depois do item MariaDB. |
| 10 | 22 | A Figura 14 não era citada no texto ("Prints: Figura 13, 15, 16, 17"). | **Corrigido**: agora diz "Figuras 13 e 14, …". |
| 11 | 17 | No Kanban (Figura 12), o texto dos cartões ficava com cerca de 4 pt. | **Corrigido**: o ANALISTA gerou o PNG de novo com fonte maior (cartões em 21 px, 1600×1210). No relatório, a figura tem recorte e 15 cm de largura. |
| 12 | 18 × 19 | Pequena incoerência: a tabela 4.1 dizia que os elos "falham mais de 0,1% do tempo", e o texto dizia "0,01%". | **Corrigido** pelo ANALISTA em `etapa4.md` (agora "0,01%"). |
| 13 | 3, 5, 15, 20 | Parágrafos colados logo abaixo das tabelas ("Síntese.", "Automações fora…", "Sensibilidade…", "Interpretação."), sem espaço antes. | **Pendente** (só estético). Resolver exigiria espaçamento antes do parágrafo no `montar.ps1`, que é do MONTADOR. |
| 14 | 20 | O texto do Release Freeze aparece duas vezes: na linha "Política de Release Freeze" da 4.2 e na linha 100% da tabela por faixa. | **Pendente / aceitável**: é uma redundância, não um erro. |
| 15 | 1 | A capa usa [RA] e [Turma] em amarelo. | Intencional: o aluno preenche. |

### Tabela 2 — Figuras: tamanho antes e depois (escala aproximada no papel)
| Fig. | Conteúdo | Antes | Depois |
|---|---|---|---|
| 1 | Repositório | 1440 px em 12 cm (~3,3 pt) | recorte x100–1340, y180–1520, ~15 cm (~5 pt) |
| 2 | Pasta workflows | 1440 px em 15 cm | só o painel direito, x325–1430, 16 cm |
| 3–6 | Workflows YAML | 1120 px em 13,5 cm (~4 pt) | recorte x330–1000, 10,5 cm (~5,5 pt); alturas reduzidas, Figuras 4 e 5 na mesma página |
| 7 | Actions | 1440 px em 13,5 cm | y80–800 (inclui a barra lateral com Copilot/Dependency Graph), 16 cm |
| 8, 9 | Releases / Tags | 1440 px em 13,5 cm | sem a barra lateral, 16 e 14 cm |
| 10, 11 | Issues / PRs | 1440 px em 13,5 cm | sem a barra lateral / margens, 16 cm |
| 12 | Kanban | 1600 px em 15,5 cm, fonte ~4 pt | PNG novo com fonte maior, 15 cm |
| 13–17 | Postmortem | 1440 px em 12–14 cm | coluna principal recortada, 14–16 cm |

Blameless: nenhum print associa nome de pessoa ao erro. A Figura 13 mostra o relator da issue; as Figuras 15 e 16 mostram quem fez as correções. O autor do PR #6536 não aparece em nenhuma figura nem no texto.

## 2. Conferência contra o enunciado (versão final)
- **Etapa 1** a) tabela 1.1: link, finalidade, público e tecnologias. b) tabela 1.2 com SSH, snowflake, escala linear, Dev×Ops, e a síntese "class SRE implements interface DevOps" com escala sublinear. OK.
- **Etapa 2** a) 8 workflows mais 4 automações fora de `.github/workflows`, com link, evento e toil substituído. b) 2.2 cobre frequência (14 releases, 10,8 dias), rc/canary, hotfix (não há fluxo de hotfix; caso #6603) e uma tabela de tarefas manuais. Figuras 2 a 9. OK.
- **Etapa 3** a) 30 itens com link e classificação. b) 20/30 = 66,67% Ops e 10/30 = 33,33% Eng, com a conta escrita. c) Cenário 2 e válvula de segurança "Sim", com 3 medidas e critério de desligamento, mais análise de sensibilidade. d) Kanban com 4 colunas: na tabela, tags [OPS]/[ENG]; na Figura 12, cores laranja/verde. OK.
- **Etapa 4** a) 2 SLIs com endpoints reais. b) SLO 99,9% ≥ SLA 99,5% e justificativa contra 100%. c) 43.200 × 0,001 = 43,2 min. d) 0,40 × 43,2 = 17,28 min; 40 ÷ 23,33 = 1,714 ≈ 1,71x; esgotamento em 17,5 dias; Release Freeze com tabela por faixa. e) 6 eventos: 2 Pager, 2 Ticket, 2 Log; regra de ouro; 12 h ÷ 2 = 6 h. Contas conferidas. OK.
- **Etapa 5** a) #6603 com título, link, abertura 22/11 03:05 e fechamento 22:14 BRT; MTTR 19 h 08 min 56 s ≈ 19,15 h (conferido). b) as 6 seções nomeadas na tabela, com cronologia (11 eventos), ações (4) e lições em tabelas. OK.

## 3. Coerência interna (conferida)
- 23 PRs/7 issues e 20/10 itens batem entre 3.0, 3.1, 3.2 e a tabela.
- 248 = 85 + 163; os 41 itens indeterminados aparecem na 2.2 e na 3.2.
- SLO de 99,9%, 43,2 min e SLA de 216 min são os mesmos nas Etapas 4 e 5: 221,87 min = 5,14× o budget e disponibilidade de 99,486%, conferidos.
- O atraso de "~6 dias" para a correção é o mesmo nas seções 2.2 e 2.2-tabela e na Etapa 5 (5 d 18 h 19 min).
- 14 releases e 10,8 dias são os mesmos na 2.2 e na justificativa do SLO.
- O MTTR de 19,15 h só aparece na Etapa 5.

## 4. Português e links
- Não encontrei erros de acentuação ou de concordância. Há citações em inglês, mas entre aspas e intencionais (títulos de issues, trechos de logs).
- Links: extraí 103 URLs do `conteudo.json` e testei uma amostra de 26 com `curl` (1 s entre requisições; github.com, sre.google e docs.github.com; sem usar a API). Resultado: 26/26 com HTTP 200.

## 5. Nota provável (pesos do professor)
| Critério | Peso | Nota provável | O que ainda pode custar pontos |
|---|---|---|---|
| Evidências GitHub (Etapas 1–2) | 20 | 19,0 | Prints em tema escuro e ainda densos para impressão; relatório longo |
| Carga e Kanban (Etapa 3) | 20 | 19,5 | A tabela do Kanban diferencia só pela tag [OPS]/[ENG]; a cor está só na Figura 12 |
| SLI/SLO/SLA/Error Budget (Etapa 4) | 25 | 24,5 | — (contas e freeze completos) |
| Plantão e alertas (Etapa 4) | 15 | 15,0 | — |
| Postmortem blameless (Etapa 5) | 20 | 19,5 | Densidade de texto |
| **Total** | 100 | **≈ 97,5** | |

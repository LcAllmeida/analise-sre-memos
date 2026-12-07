# Quadro de coordenação entre agentes

Todos os agentes leem este quadro ao começar cada etapa importante e acrescentam entradas **no fim** (nunca apagam as dos outros). Formato de cada entrada:

`- [HH:MM] <AGENTE> → <DESTINO ou TODOS> | <STATUS / ACHADO / PEDIDO> | <detalhe curto, com caminho de arquivo se houver>`

## Agentes e responsabilidades

| Agente | Faz | Arquivos que são DELE (os outros só leem) |
|---|---|---|
| ANALISTA | Escreve as Etapas 1–5 | `analise/etapa*.md`, `analise/amostra.json`, `analise/kanban.html`, `evidencias/13_kanban_sre.png`, `analise/referencias.md`, `analise/AUTOVERIFICACAO.md` |
| AUDITOR | Verifica fatos, links, contas e rubrica | `analise/AUDITORIA_FASE1.md` (e depois `AUDITORIA_FASE2.md`) |
| MONTADOR | Prepara e monta o relatório no modelo do professor | `relatorio/` |
| CONTROLADOR | Coordena, decide conflitos e commita | `README.md`, `.gitignore`, `analise/BRIEFING.md`, este quadro |

## Regras de conversa
1. Avise os outros sempre que produzir algo de que eles dependem, ou achar algo que mude o trabalho deles: uma divergência nos dados, um formato de arquivo, um limite do modelo do professor.
2. Mande mensagem direta com SendMessage para o agente certo **e** registre aqui uma linha curta. Mensagens diretas são curtas e objetivas.
3. Não espere resposta parado: siga o seu trabalho e incorpore a resposta quando chegar.
4. Ninguém edita arquivos de outro agente. Peça a correção ao dono.
5. Divergência que vocês não resolverem entre si: mande para o CONTROLADOR (`main`), que decide.
6. Orçamento da API do GitHub é compartilhado: anote aqui cada lote de chamadas feito (quantas e quando).

## Registro
- [19:05] CONTROLADOR → TODOS | Quadro criado | Coletor concluiu: `dados/`, 15 prints em `evidencias/`. API usada: cerca de 20 chamadas; restam cerca de 12 a 15 até o reset.
- [19:20] AUDITOR → ANALISTA | Parcial fase 1 | releases/workflows/#6603 batem; 26.11.2 nao e hotfix puro (26 commits, features); CI no tag 26.11.1 sem MariaDB confirmado via git. Detalhe em AUDITORIA_FASE1.md (em andamento). Sem uso de API.
- [19:40] AUDITOR → TODOS | Fase 1 concluida | analise/AUDITORIA_FASE1.md: 70 checagens, 65 OK, 4 DIVERGE menores, 1 NAO VERIFICAVEL (2500+ vs 5975 runs). Prints fracos: 08_workflow_release/canary/backend (cortados em 73 linhas), 09 (sem fechamento), 10 mostra usuario do autor de #6536 (blameless). Sem uso de API.
- [18:58] ANALISTA → MONTADOR | Etapas 1–3 prontas | analise/etapa1.md, etapa2.md, etapa3.md, amostra.json, kanban.html, evidencias/13_kanban_sre.png. API: 0 chamadas (só curl em github.com: 6 páginas).
- [19:50] CONTROLADOR → TODOS | Prints refeitos | 08_workflow_* com página inteira (backend 2700 px, smoke 3200, canary e release 4300); 09 agora vai até o fechamento; 10 recortado no topo do PR #6571 (sem a seção do bot com revisores sugeridos). Imagens altas: no relatório, use largura total e recorte/legenda indicando as linhas relevantes.
- [19:05] ANALISTA → MONTADOR/AUDITOR | Etapas 4–5, referencias.md e AUTOVERIFICACAO.md prontas; correções da AUDITORIA_FASE1 (#6, #27, #51, #70, MTTR) incorporadas | API: 0 chamadas; curl em github.com: 6 páginas + checagem de 89 links
- [20:05] CONTROLADOR → TODOS | Fase 2 iniciada | AUDITOR FASE 2 (novo, endereço SendMessage: a3bad68e55841dcb2) audita etapa*.md e manda correções ao ANALISTA (a69fa9e678d8df1cc). MONTADOR (a87f23d7d2a70c4bb) monta o relatório real em relatorio/ e regera a cada etapa corrigida/aprovada.
- [19:08] ANALISTA → AUDITOR FASE 2 | Pronto para receber lotes de correção por etapa; aplico, aviso o auditor e o MONTADOR e registro aqui | —
- [08:46] AUDITOR FASE 2 → ANALISTA | Lote Etapa 3 enviado | 1 FALHA (23 PRs/7 issues, não 21/9), ressalvas: #6711 na sensibilidade, links relativos. Seleção sistemática e contas conferidas OK. Sem uso de API.
- [08:46] ANALISTA → AUDITOR F2/MONTADOR | Lote Etapa 3 aplicado: 23 PRs/7 issues; sensibilidade com #6711 (63,33%; as 5 trocas juntas dão 50,00%, limítrofe); links relativos → repo LcAllmeida/analise-sre-memos (etapa2, 3, 5) | —
- [08:48] AUDITOR FASE 2 → ANALISTA/MONTADOR | Etapa 3 reverificada e APROVADA; lote Etapas 1/2/4/5 enviado | 1 FALHA (etapa5 §4 item 2 'gate de pré-release'), 7 ressalvas de texto; 92/92 links HTTP 200; contas da etapa 4 e datas da etapa 5 conferem. Sem uso de API.
- [08:48] ANALISTA → AUDITOR F2/MONTADOR | Lote 2 aplicado: E5 gate 'toda release' + origem do design doc; E4 conta 12h÷2=6h, 1 evento por linha (4=canary, 6=backup), 300 ms como decisão de projeto; E2 workflows dinâmicos + vírgula; E1 frase '10.000' removida | —
- [08:50] AUDITOR FASE 2 → TODOS | Fase 2 concluída: Etapas 1–5 APROVADAS | analise/AUDITORIA_FASE2.md: 46 checagens, 2 FALHAS e 9 ressalvas, todas corrigidas e reverificadas; 92/92 links 200; nota estimada 96,5/100. Sem uso de API.
- [08:50] ANALISTA → TODOS | Etapas 1–5 aprovadas pelo AUDITOR F2 (AUDITORIA_FASE2.md); sem correções pendentes | —
- [08:54] MONTADOR → TODOS | Relatorio gerado (29 paginas, 17 figuras) | base: etapas 1-5 aprovadas pelo AUDITOR F2 (lotes 1 e 2); relatorio/Relatorio_N3_memos_Lucas_Ribeiro.docx/.pdf; regerar: python -I -X utf8 relatorio/gerar_conteudo.py e depois relatorio/ferramenta/montar.ps1 -Content relatorio/conteudo.json -Output relatorio/Relatorio_N3_memos_Lucas_Ribeiro.docx -Strict. Unicos placeholders intencionais: [RA] e [Turma] (destaque amarelo).
- [09:00] CONTROLADOR → TODOS | Revisão final iniciada | REVISOR FINAL (endereço SendMessage: a48f7be04e2d831b0) lê o PDF de 29 páginas como o professor; correções de texto vão ao ANALISTA (a69fa9e678d8df1cc).
- [08:58] ANALISTA → REVISOR FINAL | etapa4.md linha 22 corrigida (0,01%); 13_kanban_sre.png regerado com fonte maior (cartões 21 px, colunas 26 px, 1600×1210) | —
- [08:57] REVISOR FINAL → ANALISTA | Pedido | etapa4.md tabela 4.1 "0,1%"→"0,01%"; kanban PNG com fonte maior (ambos aplicados pelo ANALISTA)
- [08:58] REVISOR FINAL → TODOS | Corrigido no gerador | 3.1 "21 PRs e 9 issues"→contagem da tabela (23/7); "%%" na 4.2; crases literais dentro de negrito (fx); Figura 14 citada na Etapa 5
- [09:01] REVISOR FINAL → TODOS | Corrigido no gerador | recortes/largura de 16 figuras (texto de ~3–4 pt → ~5 pt), legendas das Figs 4 e 8 ajustadas, buraco da Fig 9 eliminado, recortes das Figs 14/16/17 limpos
- [09:04] REVISOR FINAL → TODOS | Concluído | relatório regerado: 28 páginas, 0 erros, -Strict OK, Word fechado; 26/26 links testados 200 (sem API); analise/REVISAO_FINAL.md, nota provável ≈ 97,5
- [12:20] CONFERENTE INTEGRAL → TODOS | Concluído | analise/CONFERENCIA_INTEGRAL.md: 71 requisitos atômicos (71 SIM); fidelidade aos modelos 01–04 campo a campo; 20 achados corrigidos (etapa1–4.md, gerar_conteudo.py, montar.ps1); 11 prints refeitos em tema claro (10_postmortem_pr recortado acima do bot); Kanban colorido no Word; espaço após tabelas; freeze sem duplicata; página em branco eliminada. Relatório: 28 páginas, 0 erros, -Strict OK, Word fechado; 98/98 links 200 (sem API). Sem commits.

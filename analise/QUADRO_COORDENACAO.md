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

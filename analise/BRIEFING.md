# Briefing comum — Trabalho Prático N3 (Processo de Software, UniRV)

Leia este arquivo inteiro antes de qualquer ação. Ele vale para todos os agentes.

## O trabalho
- Disciplina: Processo de Software — Prof. Me. Sergio Souza Novak — UniRV.
- Aluno (individual): Lucas Ribeiro de Almeida Marques. RA/matrícula: deixar `[RA]` para o aluno preencher.
- Enunciado oficial: `C:\Users\Lucas Ribeiro\Downloads\Trabalho Sergio\trabalho_n3.pdf` (leia-o).
- Modelos do professor (mesma pasta): `01_Modelo_Relatorio_Completo_Trabalho_N3.docx` (é o relatório a entregar), `02_...` (Etapas 2–3), `03_...` (Etapa 4), `04_...` (Etapa 5).
- Projeto analisado: **usememos/memos** — https://github.com/usememos/memos (item 6 da Tabela 1 do enunciado).
- Clone local (somente leitura): `C:\Users\Lucas Ribeiro\AppData\Local\Temp\memos-src\memos`, commit `16bcfc31bb8e25a67ebcebcfbe1c6b21deb3b8b6` (06/12/2026). Use permalinks com esse SHA para arquivos: `https://github.com/usememos/memos/blob/16bcfc31bb8e25a67ebcebcfbe1c6b21deb3b8b6/<caminho>`.
- Data da coleta das evidências: **06/12/2026**. Janela da amostragem (Etapa 3): itens **criados entre 07/10/2026 e 06/12/2026** (últimos 60 dias).
- Pasta do trabalho (repositório público `LcAllmeida/analise-sre-memos`): `C:\Users\Lucas Ribeiro\analise-sre-memos` com `dados/`, `evidencias/`, `analise/`, `relatorio/`.

## Critérios de avaliação (pesos do professor)
| Critério | Peso |
|---|---|
| Evidências reais no GitHub (Etapas 1 e 2): links verificáveis, capturas de tela, leitura correta dos workflows, análise do toil | 20% |
| Diagnóstico de carga e Kanban (Etapa 3): 20–30 itens reais, Regra dos 50%, cenário SRE, clareza do Kanban | 20% |
| SLI, SLO, SLA e Error Budget (Etapa 4): coerência, cálculos corretos (Error Budget e Burn Rate), Release Freeze | 25% |
| Plantão e alertas (Etapa 4): Pager/Ticket/Log corretos, limite de 2 incidentes por turno de 12h | 15% |
| Postmortem blameless (Etapa 5): bug real, sem culpados, causa raiz consistente, ações preventivas | 20% |

## Regras invioláveis
1. **Nada inventado.** Todo número, data, título, autor, label, evento de workflow ou status vem dos dados coletados em `dados/` ou do clone. Se não houver dado, escreva que não há — não estime como se fosse fato.
2. **Toda afirmação** sobre automação, bugs, carga, releases e incidentes cita o **link direto** (issue/PR/release/arquivo de workflow).
3. Tudo em **português do Brasil**, com acentuação correta. Termos técnicos (workflow, toil, SLI, burn rate, pager) podem ficar em inglês.
4. **Cultura blameless** na Etapa 5: falar de sistemas, processos e testes, nunca culpar pessoas; não citar o nome/usuário de quem introduziu o bug como culpado.
5. Hierarquia **SLO ≥ SLA**. Mês comercial = 30 dias = 720 h = **43.200 min**. Esperado em 7 dias = 7/30 = **23,33%**. Use vírgula decimal (padrão brasileiro).
6. Base teórica: Aula 8 e Beyer et al., *Site Reliability Engineering: How Google Runs Production Systems* (O'Reilly, 2016). Conceitos: toil, Ops cap de 50%, válvula de segurança (devolver carga de Ops aos devs), error budget, regra de ouro do pager (pager só para o que exige ação humana imediata e afeta usuário), máx. 2 incidentes graves por turno de 12 h (~6 h por incidente), postmortem blameless.
7. Ninguém posta, comenta, reage ou abre nada no GitHub do memos. Só leitura.
8. API pública do GitHub sem token: **60 requisições/hora por IP, compartilhadas por todos os agentes**. Consulte `https://api.github.com/rate_limit` antes de lotes e prefira páginas com `per_page=100`. Para checar links, use `curl -sI` em github.com (não na API), com pausa de ~1 s entre requisições.
9. Não use subagentes. Não faça commits (o controlador commita).

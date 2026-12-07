# Análise DevOps e Google SRE — usememos/memos

Trabalho Prático N3 da disciplina **Processo de Software** (UniRV), Prof. Me. Sergio Souza Novak.

Aluno: Lucas Ribeiro de Almeida Marques.

Este repositório reúne o relatório técnico e todas as evidências de uma auditoria de confiabilidade (SRE) feita sobre o projeto open source [usememos/memos](https://github.com/usememos/memos), um serviço de anotações auto-hospedado. É uma análise documental: nenhum código do memos foi alterado ou executado.

## Conteúdo

| Pasta | O que tem |
|---|---|
| [`relatorio/`](relatorio/) | Relatório final em PDF e DOCX, no modelo do professor |
| [`analise/`](analise/) | Texto de cada etapa em Markdown, a amostra classificada e as auditorias |
| [`evidencias/`](evidencias/) | Capturas de tela das páginas do GitHub citadas no relatório |
| [`dados/`](dados/) | Dados coletados da API pública do GitHub em 06/12/2026, em JSON bruto e resumido |

## Etapas

1. Visão geral e contraste entre o modelo Sysadmin tradicional e DevOps/SRE.
2. Mapeamento das automações do GitHub Actions e do toil que elas eliminam; análise de releases e tags.
3. Amostragem de 30 issues e pull requests dos últimos 60 dias, Regra dos 50% e Kanban SRE.
4. Plano de confiabilidade: SLI, SLO, SLA, error budget, burn rate, release freeze e matriz de alertas de plantão.
5. Postmortem blameless de um incidente real.

## Fonte dos dados

- Projeto analisado no commit [`16bcfc3`](https://github.com/usememos/memos/tree/16bcfc31bb8e25a67ebcebcfbe1c6b21deb3b8b6) de 06/12/2026.
- Issues e pull requests criados entre 07/10/2026 e 06/12/2026.
- Base teórica: BEYER, B. et al. *Site Reliability Engineering: How Google Runs Production Systems*. O'Reilly, 2016.

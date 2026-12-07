# Candidatos a postmortem (fatos coletados; sem análise opinativa)

Horários em UTC (Brasília = UTC−3). Fontes: API pública (raw em `dados/raw/`), clone no SHA 16bcfc31, páginas públicas. Nomes de autores omitidos de propósito (cultura blameless).

## Recomendado: #6603 — "26.11.1 release still fails the 26.11 MySQL/MariaDB migration with `Unknown column 'IS_VISIBLE'` — the fix is merged but not in any tagged release"

- Issue: https://github.com/usememos/memos/issues/6603 (sem label; sem Issue Type)
- Aberta: 2026-11-22T06:05:09Z (03:05 BRT, 22/11). Fechada: 2026-11-23T01:14:05Z (22:14 BRT, 22/11), por comentário de mantenedor.
- MTTR (fechamento − abertura): 19 h 08 min 56 s. Da abertura até a publicação da correção em release (26.11.2, 2026-11-22T09:22:22Z): 3 h 17 min 13 s.
- Comentários: 1. Reações: 0 (raw/issues_6603.json).
- Versão afetada: 26.11.1 (imagens `neosmemo/memos:26.11.1`, `:26.11`, `:stable`, mesmo digest). Banco: MariaDB (11.4.x) partindo de schema 26.10.1.
- Sintoma: o Memos encerra na inicialização, antes de servir HTTP: `Error 1054 (42S22): Unknown column 'IS_VISIBLE' in 'SELECT'` ao aplicar `migration/mysql/26.11/00__add_attachment_memo_index.sql` (log do reporte, 2026-11-22T05:40:30Z).
- Causa técnica (segundo issue, PR #6571 e diff `bdc41c23`): a migração consultava `information_schema.STATISTICS.IS_VISIBLE` para decidir se o índice `idx_attachment_memo_id_type` já existia. Essa coluna existe no MySQL 8 e não no MariaDB (que expõe `IGNORED`); a consulta falhava antes do `CREATE INDEX`. A migração entrou pelo PR #6536 "perf(store): index attachments by memo" (criado 2026-11-08T10:16:59Z, mesclado 2026-11-15T03:44:16Z; https://github.com/usememos/memos/pull/6536). O CI da época cobria SQLite, MySQL 8.4 e PostgreSQL (design doc `docs/design/mariadb-compatibility-testing.md`: "Upgrade Smoke has a three-driver matrix").
- PRs de correção:
  - #6571 "Drop the IS_VISIBLE clause when creating idx_attachment_memo_id_type" — https://github.com/usememos/memos/pull/6571 — criado 2026-11-16T04:40:29Z, mesclado 2026-11-16T13:13:08Z (1 arquivo, +1/−1; corpo do PR reproduz o mesmo erro no MariaDB).
  - #6572 "fix(mysql): improve MariaDB compatibility and test coverage" — https://github.com/usememos/memos/pull/6572 — criado 2026-11-16T13:46:39Z, mesclado 2026-11-16T15:03:16Z (28 arquivos, +532/−185). Simplifica a migração para `CREATE INDEX`, corrige filtros JSON/`ONLY_FULL_GROUP_BY`, adiciona MariaDB 11.4.13 às suítes de store e upgrade (`MYSQL_VARIANT=mariadb`) e ao workflow Upgrade Smoke (4 alvos).
- Release com a correção: 26.11.2, publicada 2026-11-22T09:22:22Z — https://github.com/usememos/memos/releases/tag/26.11.2 (nota: "The 26.11.1 attachment index migration failed on MariaDB with `Unknown column 'IS_VISIBLE'` and stopped the instance from starting… MariaDB instances that could not start 26.11.1 can upgrade directly to 26.11.2").
- Cronologia completa (UTC):
  1. 2026-11-15T03:44:16Z — #6536 mesclado (introduz a migração).
  2. 2026-11-16T01:01Z (tag, segundo o issue) / 01:12:25Z (release publicada) — 26.11.1 (https://github.com/usememos/memos/releases/tag/26.11.1).
  3. 2026-11-16T04:40:29Z — #6571 aberto com o erro reproduzido no MariaDB.
  4. 2026-11-16T13:13:08Z e 15:03:16Z — #6571 e #6572 mesclados na main; fix não está em nenhuma tag.
  5. 2026-11-22T05:40:30Z — log de falha do reporte; 06:05:09Z — issue #6603 aberto, com causa raiz e verificação dos binários das imagens publicadas (26.11.1 contém `IS_VISIBLE`; `canary` não; 26.11.0 não tem o diretório 26.11).
  6. 2026-11-22T09:22:22Z — 26.11.2 publicada.
  7. 2026-11-23T01:14:05Z — mantenedor comenta que reproduziu no MariaDB 11.4.13, validou o upgrade para 26.11.2 sem reparo manual e fecha o issue.
- Intervalo entre a correção estar na main (#6572, 15:03:16Z de 16/11) e a release: 5 d 18 h 19 min 06 s; do #6571 aberto (04:40:29Z) à release: 6 d 4 h 41 min 53 s.
- Evidências visuais: evidencias/09_postmortem_issue.png, 10_postmortem_pr.png, 11_postmortem_pr_6572.png, 12_release_26.11.2.png.
- Por que é a melhor evidência: cadeia completa e verificável issue → causa raiz (com logs) → 2 PRs com datas e diffs → release com nota explícita → validação e fechamento; severidade alta (instância não inicia; upgrade bloqueado em MariaDB); lacuna de processo documentada (MariaDB fora da matriz de CI; correção na main sem tag por ~6 dias). Todos os timestamps vêm de fontes primárias.
- Limites: o issue tem 1 comentário e 0 reações; MariaDB não é alvo oficial listado antes do #6572 (AGENTS.md hoje cita "MariaDB 11.4.13 compatibility tested through the MySQL driver"); número de usuários afetados não consta nos dados.

## Candidato 2: #6515 — "bug: unable to open PDFs (26.10.0)" (Issue Type: Bug)
- https://github.com/usememos/memos/issues/6515. Aberta 2026-10-31T16:53:44Z; fechada 2026-11-01T14:22:35Z; MTTR 21 h 28 min 51 s. Comentários 4; reações 0. Versão afetada: 26.10.0.
- Cronologia (timeline): PR #6516 referenciado 2026-11-01T00:55:00Z; diagnóstico de mantenedor 04:35:06Z (erro de leitura enviado com o media type do anexo; Chrome mostra "Failed to load PDF document"); reporte indica 500 `failed to resolve S3 attachment driver` (09:39Z); mantenedor atribui à remoção do carregamento de `/etc/secrets/memos-instance-setting-*.json` em 26.10.0 (#6507) (13:39Z); fechado pelo reporte 14:22:35Z.
- PR de correção parcial: #6516 "fix(server): answer file-serving errors as JSON, not the media type", mesclado 2026-11-01T04:16:55Z — https://github.com/usememos/memos/pull/6516. Release: 26.11.0 (2026-11-01T14:04:41Z) — https://github.com/usememos/memos/releases/tag/26.11.0 (cita #6515 e a mudança de `/etc/secrets`).
- Observação: a causa de fundo na instância do reporte foi mudança de configuração documentada em 26.10.0 (breaking change), não defeito de código; o PR melhora diagnóstico/logs.

## Candidato 3: #6573 — "Attachments with EXTERNAL storage type render as blank thumbnails (file route returns 200 with empty body)"
- https://github.com/usememos/memos/issues/6573 (sem Issue Type). Aberta 2026-11-16T16:02:08Z; fechada 2026-11-18T00:21:34Z; MTTR 32 h 19 min 26 s. Comentários 1.
- PR #6574 "fix(server): redirect external attachments to their reference URL", criado 2026-11-16T17:40:11Z, mesclado 2026-11-17T00:58:22Z — https://github.com/usememos/memos/pull/6574. Release: 26.11.2 (2026-11-22T09:22:22Z).
- Causa (PR): anexos com `storage_type` EXTERNAL eram servidos pela rota de arquivo como HTTP 200 com `Content-Length: 0`; navegadores tratam como imagem vazia e miniaturas ficam em branco.
- Gravidade menor (visual, sem perda de dados).

## Considerado e descartado: #6460 — "[bug] cannot save large memos after 9e3a164d…"
- https://github.com/usememos/memos/issues/6460, aberta 2026-10-12T15:31:47Z, fechada 2026-10-13T00:17:07Z (MTTR 8 h 45 min 20 s), 4 comentários. Segundo o mantenedor no issue, o formato de limites de uso era mudança não lançada; ocorreu em build canary/main, não em release; fechado sem PR de correção identificado. Não serve como regressão em produção.

## Outros bugs rápidos da janela (sem análise): #6477 (6 h 31 min, sem PR identificado nos dados), #6495 (MCP well-known retorna HTML 200; PR #6497 mesclado 2026-10-26T13:05:33Z, 26.10.0), #6518 (tags não renomeiam; 9 h 05 min). Issues Bug da janela: lista em `dados/itens_60dias.json` (campo `issue_type`).

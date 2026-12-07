# COLETA — evidências brutas (sem análise)

Coleta em 06/12/2026. Clone em SHA `16bcfc31bb8e25a67ebcebcfbe1c6b21deb3b8b6`. Horários da API em UTC; entre parênteses, horário de Brasília (BRT = UTC−3). JSON brutos em `dados/raw/`.

Chamadas a api.github.com usadas: actions/runs (1), releases (1), tags (1), issues?since (4 páginas), issues?labels=bug&state=closed (1), issues/6603 (1), issues/6603/timeline (1), issues/6603/comments (1), pulls/6571 (1), pulls/6572 (1), rate_limit (3). Total ≈ 17 de ~45 permitidas; limite não esgotou (restavam 15/60 ao final, reset em 06/12/2026 18:59 BRT, epoch 1796594342).

## 1. Workflows e arquivos de automação

Pasta: [.github/workflows](https://github.com/usememos/memos/tree/16bcfc31bb8e25a67ebcebcfbe1c6b21deb3b8b6/.github/workflows) — 8 arquivos. Detalhe estruturado em `dados/workflows.json`.

### backend-tests.yml — `name: Backend Tests`
Permalink: https://github.com/usememos/memos/blob/16bcfc31bb8e25a67ebcebcfbe1c6b21deb3b8b6/.github/workflows/backend-tests.yml

- Gatilhos (`on:`): `{"push": {"branches": ["main"]}, "pull_request": {"branches": ["main"], "paths": ["go.mod", "go.sum", "**.go", "store/migration/**", ".golangci.yaml", ".github/actions/setup-go/**", ".github/workflows/backend-tests.yml"]}}`
- Concurrency: group workflow+ref, cancel-in-progress: true
- Job **static-checks (Static Checks)**: actions/checkout@v6; ./.github/actions/setup-go; go mod tidy + git diff --exit-code; go fix -diff ./...; golangci/golangci-lint-action@v9 (golangci-lint v2.14.0, --timeout=3m)
- Job **tests (matriz test-group: store, server, internal, other)**: checkout; setup-go; store: DRIVER= go test -v -coverprofile ./store/... (todos os bancos: SQLite, MySQL, MariaDB, PostgreSQL); server: go test -race ./server/...; internal: go test -race ./internal/...; other: go test -race ./cmd/... ./core/... ./markdown/... ./filter/... ./provider/... ./proto/...; codecov/codecov-action@v5 (só em push na main; fail_ci_if_error: false)

### frontend-tests.yml — `name: Frontend Tests`
Permalink: https://github.com/usememos/memos/blob/16bcfc31bb8e25a67ebcebcfbe1c6b21deb3b8b6/.github/workflows/frontend-tests.yml

- Gatilhos (`on:`): `{"push": {"branches": ["main"]}, "pull_request": {"branches": ["main"], "paths": ["web/**", "server/frontend/**", ".github/actions/setup-web/**", ".github/workflows/frontend-tests.yml"]}}`
- Concurrency: group workflow+ref, cancel-in-progress: true
- Job **lint (Lint)**: setup-web (pnpm, Node 24); pnpm lint; pnpm test (testes unitários)
- Job **build (Build)**: setup-web; pnpm build
- Job **offline (Offline)**: setup-go; setup-web; go build -o /dev/null ./cmd/memos; pnpm exec playwright install --with-deps chromium; pnpm test:offline

### proto-linter.yml — `name: Proto Linter`
Permalink: https://github.com/usememos/memos/blob/16bcfc31bb8e25a67ebcebcfbe1c6b21deb3b8b6/.github/workflows/proto-linter.yml

- Gatilhos (`on:`): `{"push": {"branches": ["main"]}, "pull_request": {"branches": ["main"], "paths": ["proto/**"]}}`
- Concurrency: group workflow+ref, cancel-in-progress: true
- Job **lint (Lint Protos)**: bufbuild/buf-setup-action@v1; bufbuild/buf-lint-action@v1 (input: proto); buf format -d (falha se arquivos .proto não formatados)

### upgrade-smoke.yml — `name: Upgrade Smoke`
Permalink: https://github.com/usememos/memos/blob/16bcfc31bb8e25a67ebcebcfbe1c6b21deb3b8b6/.github/workflows/upgrade-smoke.yml

- Gatilhos (`on:`): `{"workflow_call": true, "workflow_dispatch": true, "pull_request": {"branches": ["main"], "paths": ["go.mod", "go.sum", "filter/**", "store/migration/**", "store/migrator.go", "store/schema_version*.go", "store/db/**", "store/test/containers.go", "store/test/main_test.go", "store/test/migrator*_test.go", "store/test/store.go", "server/server.go", "scripts/Dockerfile", "scripts/entrypoint.sh", "scripts/release_smoke_test.sh", "scripts/release_version*", "scripts/install*", ".github/actions/**", ".github/workflows/release.yml", ".github/workflows/upgrade-smoke.yml"]}}`
- Concurrency: group workflow-upgrade-smoke+ref, cancel-in-progress: true
- Job **migration-upgrade (matriz target: sqlite, mysql, mariadb, postgres)**: go test -v ./scripts/...; go test -v -timeout 30m -run TestMigration|TestUpgrade|TestFreshInstall ./store/test/... (DRIVER/MYSQL_VARIANT conforme matriz)
- Job **release-smoke**: checkout fetch-depth 0; setup-web; ./scripts/release_smoke_test.sh (instalação nova e upgrade pela imagem de release)
- Job **entrypoint**: ./scripts/entrypoint_test.sh

### release.yml — `name: Release`
Permalink: https://github.com/usememos/memos/blob/16bcfc31bb8e25a67ebcebcfbe1c6b21deb3b8b6/.github/workflows/release.yml

- Gatilhos (`on:`): `{"push": {"tags": ["[1-9][0-9].*"]}, "workflow_dispatch": true}`
- Concurrency: group workflow+ref, cancel-in-progress: true
- Job **upgrade-smoke**: uses ./.github/workflows/upgrade-smoke.yml (gate de pré-release)
- Job **prepare**: scripts/release_version.sh version <tag> / previous-tag
- Job **build-frontend**: pnpm release; upload-artifact frontend-dist
- Job **build-binaries (matriz 7 alvos)**: linux amd64/arm64/armv7, darwin amd64/arm64, windows amd64/arm64; go build -trimpath CGO_ENABLED=0, empacota tar.gz/zip
- Job **checksums**: sha256sum * > checksums.txt
- Job **release (Publish GitHub Release)**: softprops/action-gh-release@v2 (generate_release_notes; prerelease conforme tag; make_latest só estável); não roda em workflow_dispatch
- Job **build-push (matriz linux/amd64, linux/arm/v7, linux/arm64)**: docker/build-push-action@v6 com scripts/Dockerfile, push por digest para neosmemo/memos; não roda em workflow_dispatch
- Job **merge-images (Publish Release Image Tags)**: docker buildx imagetools create: tags neosmemo/memos:<tag> e ghcr.io/usememos/memos:<tag>, mais <série YY.MM> e stable quando não é pré-release; inspect

### build-canary-image.yml — `name: Build Canary Image`
Permalink: https://github.com/usememos/memos/blob/16bcfc31bb8e25a67ebcebcfbe1c6b21deb3b8b6/.github/workflows/build-canary-image.yml

- Gatilhos (`on:`): `{"push": {"branches": ["main"]}}`
- Concurrency: group workflow+repo, cancel-in-progress: true
- Job **build-frontend**: pnpm release
- Job **build-push (matriz linux/amd64, linux/arm64)**: versão por scripts/release_version.sh development-version; push por digest para neosmemo/memos
- Job **merge**: docker/metadata-action@v5 tag raw "canary" (latest=false); imagetools create para neosmemo/memos:canary e ghcr.io/usememos/memos:canary; inspect

### stale.yml — `name: Manage Stale Issues and Pull Requests`
Permalink: https://github.com/usememos/memos/blob/16bcfc31bb8e25a67ebcebcfbe1c6b21deb3b8b6/.github/workflows/stale.yml

- Gatilhos (`on:`): `{"schedule": [{"cron": "17 2 * * *"}], "workflow_dispatch": true}`
- Concurrency: group workflow, cancel-in-progress: false
- Job **stale (Mark and Close Stale Items)**: actions/stale@4391f3da… (v11.0.0); issues e PRs: stale após 30 dias sem atividade (label "Stale"), fechamento após 7 dias; remove-stale-when-updated; operations-per-run 100

### demo-deploy.yml — `name: Demo Deploy`
Permalink: https://github.com/usememos/memos/blob/16bcfc31bb8e25a67ebcebcfbe1c6b21deb3b8b6/.github/workflows/demo-deploy.yml

- Gatilhos (`on:`): `{"workflow_dispatch": true}`
- Concurrency: —
- Job **deploy-demo**: curl -X POST "$RENDER_DEPLOY_HOOK" (secret) com {"trigger":"github_action"}; echo "Demo deployment triggered successfully on Render"

### Outros arquivos de automação/processo

| Item | Existe | O que faz | Permalink |
|---|---|---|---|
| Dockerfile | sim | Build multi-stage: golang:1.27.4-alpine compila ./cmd/memos (CGO_ENABLED=0, estático); imagem final alpine:3.21, usuário nonroot UID 10001, VOLUME /var/opt/memos, EXPOSE 5230, ENTRYPOINT scripts/entrypoint.sh | https://github.com/usememos/memos/blob/16bcfc31bb8e25a67ebcebcfbe1c6b21deb3b8b6/scripts/Dockerfile |
| Makefile | não | Não existe na raiz do clone; há scripts/build.sh | — |
| scripts/ | sim | Dockerfile, build.sh, compose.yaml, entrypoint.sh (+ testes entrypoint_test.go/.sh), install.sh (+ install_test.go), release_smoke_test.sh, release_version.sh | https://github.com/usememos/memos/blob/16bcfc31bb8e25a67ebcebcfbe1c6b21deb3b8b6/scripts/ |
| .goreleaser* | não | Não existe; binários são gerados pelo release.yml (go build em matriz) | — |
| dependabot.yml / renovate | não | .github/dependabot.yml e renovate.json não existem no clone | — |
| CODEOWNERS | sim | Raiz do repositório: "* @usememos/moderators" (dono padrão de tudo) | https://github.com/usememos/memos/blob/16bcfc31bb8e25a67ebcebcfbe1c6b21deb3b8b6/CODEOWNERS |
| .github/ISSUE_TEMPLATE | sim | bug_report.yml (Bug Report), feature_request.yml (Feature Request), config.yml (blank_issues_enabled: false; links para Discussions e docs) | https://github.com/usememos/memos/blob/16bcfc31bb8e25a67ebcebcfbe1c6b21deb3b8b6/.github/ISSUE_TEMPLATE/ |
| Template de PR | não | Nenhum pull_request_template encontrado em .github/ | — |
| Composite actions | sim | setup-go (actions/setup-go@v6, go-version-file go.mod, cache) e setup-web (pnpm/action-setup 4.2.0, Node 24, pnpm install --frozen-lockfile) | https://github.com/usememos/memos/blob/16bcfc31bb8e25a67ebcebcfbe1c6b21deb3b8b6/.github/actions/ |
| .github/FUNDING.yml | sim | Configuração de patrocínio | https://github.com/usememos/memos/blob/16bcfc31bb8e25a67ebcebcfbe1c6b21deb3b8b6/.github/FUNDING.yml |

### README.md

- Finalidade: "Memos is an open-source, self-hosted note-taking app that brings your everyday thoughts together in a personal timeline. Your data stays yours, and you choose what to keep private or share." (https://github.com/usememos/memos/blob/16bcfc31bb8e25a67ebcebcfbe1c6b21deb3b8b6/README.md)
- Público/uso: auto-hospedagem pessoal e espaços compartilhados; início rápido: `docker run -d --name memos -p 5230:5230 -v ~/.memos:/var/opt/memos neosmemo/memos:stable`; outras formas (Compose, Kubernetes, binário) apontam para o guia de deploy.
- Versionamento (README, "Upgrading"): "Releases are tagged `YY.MM.N`, with release candidates as `YY.MM.N-rc.K` and no `v` prefix. The Docker tag `stable` follows stable releases, a month tag such as `26.10` follows the newest stable release of that month, and `canary` follows development builds."
- Tecnologias: o README não cita a stack. Fonte: README.md não lista a stack; ela vem de AGENTS.md: "Backend: Go 1.27.4, net/http, Connect RPC, gRPC-Gateway, Protocol Buffers. Frontend: React 19, TypeScript 7, Vite 8, Tailwind CSS v4... Storage: SQLite, MySQL, PostgreSQL; MariaDB 11.4.13 compatibility is tested through the MySQL driver." (https://github.com/usememos/memos/blob/16bcfc31bb8e25a67ebcebcfbe1c6b21deb3b8b6/AGENTS.md)

## 2. Execuções recentes de Actions

Fonte: `GET /repos/usememos/memos/actions/runs?per_page=100` (raw: `raw/actions_runs.json`). `total_count` do repositório: 5975 execuções; a página traz as 100 mais recentes, de 2026-12-01T14:09:13Z (01/12/2026 11:09 BRT) a 2026-12-06T17:58:14Z (06/12/2026 14:58 BRT) — ou seja, apenas ~5 dias.

| Workflow | Execuções na página | Conclusões | Eventos | Primeira (UTC) | Última (UTC) |
|---|---|---|---|---|---|
| Backend Tests | 31 | {'action_required': 16, 'success': 10, 'failure': 2, 'cancelled': 3} | {'pull_request': 26, 'push': 5} | 2026-12-01T14:09:13Z | 2026-12-06T17:58:14Z |
| Frontend Tests | 28 | {'action_required': 15, 'success': 10, 'cancelled': 2, 'failure': 1} | {'pull_request': 24, 'push': 4} | 2026-12-01T14:44:41Z | 2026-12-06T17:40:34Z |
| Demo Deploy | 3 | {'success': 3} | {'workflow_dispatch': 3} | 2026-12-02T02:06:16Z | 2026-12-06T04:46:14Z |
| Proto Linter | 17 | {'success': 10, 'action_required': 7} | {'push': 4, 'pull_request': 13} | 2026-12-01T14:44:41Z | 2026-12-06T04:37:54Z |
| Build Canary Image | 4 | {'success': 4} | {'push': 4} | 2026-12-02T01:17:26Z | 2026-12-06T04:37:54Z |
| Manage Stale Issues and Pull Requests | 5 | {'success': 5} | {'schedule': 5} | 2026-12-02T02:35:36Z | 2026-12-06T02:26:31Z |
| Release | 1 | {'success': 1} | {'push': 1} | 2026-12-02T13:00:49Z | 2026-12-02T13:00:49Z |
| Upgrade Smoke | 11 | {'action_required': 5, 'success': 4, 'cancelled': 2} | {'pull_request': 11} | 2026-12-01T14:44:41Z | 2026-12-02T10:20:37Z |

Observação: `action_required` ocorre quando a execução de PR de colaborador novo aguarda aprovação de um mantenedor (status da API; não é falha de teste). Falhas (`failure`) na página: Backend Tests em PRs [#47341367561](https://github.com/usememos/memos/actions/runs/47341367561) (branch fix/idp-nested-claims, 04/12 13:11 UTC) e [#46683852610](https://github.com/usememos/memos/actions/runs/46683852610) (feat/ai-memo-search, 01/12); Frontend Tests [#46768813203](https://github.com/usememos/memos/actions/runs/46768813203) (fix/whole-phrase-aria-labels, 01/12). Todas em eventos `pull_request`.

## 3. Releases e tags

Fonte: `GET /repos/usememos/memos/releases?per_page=100` (1 página cobre todo o histórico até 2022; raw: `raw/releases_p1.json`) e `GET .../tags?per_page=100` (`raw/tags.json`, `releases.json`).

### Releases dos últimos 6 meses (06/06/2026 a 06/12/2026): 14  (7 pré-releases, 7 estáveis)

| Tag | Publicada (UTC) | Brasília | Pré-release | Link |
|---|---|---|---|---|
| 26.12.0-rc.1 | 2026-12-02T13:07:24Z | 02/12/2026 10:07 BRT | sim | https://github.com/usememos/memos/releases/tag/26.12.0-rc.1 |
| 26.11.3 | 2026-11-28T05:54:50Z | 28/11/2026 02:54 BRT | não | https://github.com/usememos/memos/releases/tag/26.11.3 |
| 26.11.2 | 2026-11-22T09:22:22Z | 22/11/2026 06:22 BRT | não | https://github.com/usememos/memos/releases/tag/26.11.2 |
| 26.11.1 | 2026-11-16T01:12:25Z | 15/11/2026 22:12 BRT | não | https://github.com/usememos/memos/releases/tag/26.11.1 |
| 26.11.0 | 2026-11-01T14:04:41Z | 01/11/2026 11:04 BRT | não | https://github.com/usememos/memos/releases/tag/26.11.0 |
| 26.10.0 | 2026-10-31T15:26:12Z | 31/10/2026 12:26 BRT | não | https://github.com/usememos/memos/releases/tag/26.10.0 |
| 26.10.0-rc.2 | 2026-10-27T00:25:10Z | 26/10/2026 21:25 BRT | sim | https://github.com/usememos/memos/releases/tag/26.10.0-rc.2 |
| 26.10-rc.1 | 2026-10-09T14:49:15Z | 09/10/2026 11:49 BRT | sim | https://github.com/usememos/memos/releases/tag/26.10-rc.1 |
| v0.31.0 | 2026-09-19T16:50:57Z | 19/09/2026 13:50 BRT | não | https://github.com/usememos/memos/releases/tag/v0.31.0 |
| v0.31.0-rc.2 | 2026-09-15T01:12:02Z | 14/09/2026 22:12 BRT | sim | https://github.com/usememos/memos/releases/tag/v0.31.0-rc.2 |
| v0.31.0-rc.1 | 2026-08-30T01:44:46Z | 29/08/2026 22:44 BRT | sim | https://github.com/usememos/memos/releases/tag/v0.31.0-rc.1 |
| v0.30.0 | 2026-07-26T15:46:00Z | 26/07/2026 12:46 BRT | não | https://github.com/usememos/memos/releases/tag/v0.30.0 |
| v0.30.0-rc.2 | 2026-07-20T15:36:16Z | 20/07/2026 12:36 BRT | sim | https://github.com/usememos/memos/releases/tag/v0.30.0-rc.2 |
| v0.30.0-rc.1 | 2026-07-14T16:20:04Z | 14/07/2026 13:20 BRT | sim | https://github.com/usememos/memos/releases/tag/v0.30.0-rc.1 |

- Intervalo médio entre releases consecutivas (todas: 14 releases, 13 intervalos): 10,8 dias. Só estáveis (7 releases, 6 intervalos): 20,8 dias; intervalos: 55,0, 41,9, 0,9, 14,5, 6,3, 5,9 dias.
- Pré-releases (rc) na janela: 26.12.0-rc.1, 26.10.0-rc.2, 26.10-rc.1, v0.31.0-rc.2, v0.31.0-rc.1, v0.30.0-rc.2, v0.30.0-rc.1 (7). Nenhuma tag beta/canary em releases; "canary" é tag de imagem Docker, não release (ver abaixo). v0.29.1 (05/06/2026 00:06 UTC) fica 1 dia fora da janela de 6 meses.
- Sequências de patch: 26.11.0 (01/11) → [26.11.1](https://github.com/usememos/memos/releases/tag/26.11.1) (16/11) → [26.11.2](https://github.com/usememos/memos/releases/tag/26.11.2) (22/11) → [26.11.3](https://github.com/usememos/memos/releases/tag/26.11.3) (28/11). Também 26.10-rc.1/26.10.0-rc.2/26.10.0 (rc → estável em 31/10) e 26.10.0 → 26.11.0 em ~1 dia (31/10 15:26 UTC → 01/11 14:04 UTC). As notas de 26.11.1 e 26.11.3 trazem funcionalidades novas, portanto são "patch" no esquema YY.MM.N e não apenas hotfix; o 26.11.2 inclui correção de MariaDB (issue [#6603](https://github.com/usememos/memos/issues/6603)). Hotfix puro por patch só é evidente em anteriores à janela: v0.27.0 (18/04 20:03 UTC) → v0.27.1 (19/04 05:17 UTC) (~9 h).
- Esquema de versão: até v0.31.0 usa `vX.Y.Z`; a partir de 26.10 usa calendário `YY.MM.N[-rc.K]` (notas da [26.10.0](https://github.com/usememos/memos/releases/tag/26.10.0): "releases now use calendar…").

### Imagens Docker publicadas (por workflow)

- [release.yml](https://github.com/usememos/memos/blob/16bcfc31bb8e25a67ebcebcfbe1c6b21deb3b8b6/.github/workflows/release.yml), job `merge-images`: registries Docker Hub `neosmemo/memos` e GHCR `ghcr.io/usememos/memos`. Tags via `scripts/release_version.sh image-tags` ([https://github.com/usememos/memos/blob/16bcfc31bb8e25a67ebcebcfbe1c6b21deb3b8b6/scripts/release_version.sh](https://github.com/usememos/memos/blob/16bcfc31bb8e25a67ebcebcfbe1c6b21deb3b8b6/scripts/release_version.sh)): sempre `<versão>` (ex.: 26.11.2); para estáveis também a série `YY.MM` (ex.: 26.11) e `stable`. Plataformas: linux/amd64, linux/arm/v7, linux/arm64. Dispara em push de tag `[1-9][0-9].*`; as etapas de imagem não rodam em workflow_dispatch.
- [build-canary-image.yml](https://github.com/usememos/memos/blob/16bcfc31bb8e25a67ebcebcfbe1c6b21deb3b8b6/.github/workflows/build-canary-image.yml): a cada push na `main` publica `neosmemo/memos:canary` e `ghcr.io/usememos/memos:canary` (linux/amd64 e linux/arm64). Versão pela data do commit (`release_version.sh development-version`).
- Evidência de execução: Build Canary Image teve 4 execuções com `success` entre 02 e 06/12 e Release 1 execução `success` em 02/12 (26.12.0-rc.1) na página de runs (seção 2).

### Tags (`/tags`)

100 tags retornadas; mais recentes: v0.31.0, v0.31.0-rc.2, v0.31.0-rc.1, v0.30.0, v0.30.0-rc.2, v0.30.0-rc.1, v0.29.1, v0.29.0. Página: https://github.com/usememos/memos/tags

## 4. Issues e PRs criados entre 07/10/2026 e 06/12/2026

Fonte: `GET /issues?state=all&since=2026-10-07T00:00:00Z&per_page=100&page=1..4` (raw `raw/issues_p1..p4.json`), filtrado por `created_at` na janela (o endpoint ordena por criação decrescente; páginas 1–3 cobrem a janela). `since` filtra por atualização; itens criados na janela têm updated ≥ created, portanto nenhum é perdido.

**Total: 248** itens.

| Tipo/estado | Qtde |
|---|---|
| Issue aberto | 37 |
| Issue fechado | 48 |
| PR aberto | 42 |
| PR fechado sem merge | 19 |
| PR mesclado | 102 |

Issues: 85; PRs: 163. Labels presentes na janela: Stale (7), PR welcome (2); os demais itens não têm label. A classificação Bug/Feature das issues vem do campo `type` do GitHub (Issue Types), não de labels: na janela, 23 issues Bug, 21 Feature, 41 sem tipo (total de 85 issues).

| # | Tipo | Issue Type (GitHub) | Título | Labels | Estado | Criado (UTC) | Criado (BRT) |
|---|---|---|---|---|---|---|---|
| [6439](https://github.com/usememos/memos/pull/6439) | PR | — | fix: restamp filter-derived createTime at save | — | closed | 2026-10-07T10:27:34Z | 07/10/2026 07:27 BRT |
| [6440](https://github.com/usememos/memos/pull/6440) | PR | — | fix: accept short storage type names in deployment config | — | open | 2026-10-07T10:41:02Z | 07/10/2026 07:41 BRT |
| [6442](https://github.com/usememos/memos/issues/6442) | Issue | Feature | Feature Request: Expand AI Integration Beyond Transcription | — | open | 2026-10-07T14:52:32Z | 07/10/2026 11:52 BRT |
| [6443](https://github.com/usememos/memos/pull/6443) | PR | — | feat(filter): add has_attachment memo filter field | — | closed | 2026-10-07T18:22:58Z | 07/10/2026 15:22 BRT |
| [6444](https://github.com/usememos/memos/issues/6444) | Issue | Bug | [Wrong Repo] Please ignore. Deleting a memo is not scoped to its creator, so any user deletes any memo by id (IDOR) | — | closed | 2026-10-07T21:52:38Z | 07/10/2026 18:52 BRT |
| [6445](https://github.com/usememos/memos/pull/6445) | PR | — | docs: 添加标签规范文档 TAG_RULE.md | — | closed | 2026-10-08T04:05:24Z | 08/10/2026 01:05 BRT |
| [6446](https://github.com/usememos/memos/pull/6446) | PR | — | 修改页面文案，适配校园失物招领场景 | — | closed | 2026-10-08T04:36:19Z | 08/10/2026 01:36 BRT |
| [6447](https://github.com/usememos/memos/pull/6447) | PR | — | refactor(api)!: drop the v1 version marker and align API names with AIP | — | mesclado | 2026-10-08T09:30:36Z | 08/10/2026 06:30 BRT |
| [6448](https://github.com/usememos/memos/pull/6448) | PR | — | feat(web): pinch to zoom and swipe between images in the preview dialog | — | mesclado | 2026-10-08T15:27:12Z | 08/10/2026 12:27 BRT |
| [6450](https://github.com/usememos/memos/pull/6450) | PR | — | feat(auth): automatically start SSO when it is the only option | — | mesclado | 2026-10-10T00:31:59Z | 09/10/2026 21:31 BRT |
| [6451](https://github.com/usememos/memos/pull/6451) | PR | — | fix(web): restore list ordering after editing a new memo | — | mesclado | 2026-10-10T11:05:08Z | 10/10/2026 08:05 BRT |
| [6452](https://github.com/usememos/memos/pull/6452) | PR | — | fix(api): return attachment page token only when more results exist | — | mesclado | 2026-10-10T15:28:29Z | 10/10/2026 12:28 BRT |
| [6453](https://github.com/usememos/memos/pull/6453) | PR | — | fix: upgrade golang.org/x/net, grpc and Go to 1.27.2 (CVE-2026-78669, CVE-2026-84445) | — | mesclado | 2026-10-10T22:19:38Z | 10/10/2026 19:19 BRT |
| [6454](https://github.com/usememos/memos/pull/6454) | PR | — | fix: harden instance admin, health, and mail header handling | — | mesclado | 2026-10-11T02:30:08Z | 10/10/2026 23:30 BRT |
| [6455](https://github.com/usememos/memos/issues/6455) | Issue | Bug | tag renaming / editing is broken | — | open | 2026-10-11T10:17:47Z | 11/10/2026 07:17 BRT |
| [6456](https://github.com/usememos/memos/pull/6456) | PR | — | feat: add per-user usage limits | — | mesclado | 2026-10-11T13:09:38Z | 11/10/2026 10:09 BRT |
| [6457](https://github.com/usememos/memos/pull/6457) | PR | — | fix(web): stamp new memos with the time of saving under a date filter | — | mesclado | 2026-10-11T14:29:12Z | 11/10/2026 11:29 BRT |
| [6458](https://github.com/usememos/memos/issues/6458) | Issue | — | PAT: unexpected store errors silently become 401 — no log, resolveBearer contract mismatch | — | closed | 2026-10-12T11:15:59Z | 12/10/2026 08:15 BRT |
| [6459](https://github.com/usememos/memos/pull/6459) | PR | — | ci: pin the actions by commit, replace the archived buf actions and scope the workflow tokens | — | open | 2026-10-12T11:19:00Z | 12/10/2026 08:19 BRT |
| [6460](https://github.com/usememos/memos/issues/6460) | Issue | Bug | [bug] cannot save large memos after 9e3a164dff908f67e3b049d642f8da368d57ba4b | — | closed | 2026-10-12T15:31:47Z | 12/10/2026 12:31 BRT |
| [6461](https://github.com/usememos/memos/pull/6461) | PR | — | fix(auth): surface PAT store failures instead of a silent 401 | — | mesclado | 2026-10-12T15:49:21Z | 12/10/2026 12:49 BRT |
| [6462](https://github.com/usememos/memos/pull/6462) | PR | — | Use alternative locking syntax that both MySQL and MariaDB support | — | mesclado | 2026-10-12T17:37:11Z | 12/10/2026 14:37 BRT |
| [6463](https://github.com/usememos/memos/pull/6463) | PR | — | feat: add a comment button to memo cards | — | open | 2026-10-13T00:24:22Z | 12/10/2026 21:24 BRT |
| [6465](https://github.com/usememos/memos/issues/6465) | Issue | Feature | Feature Request: Real-Time Markdown Rendering in the Editor | — | closed | 2026-10-13T12:09:46Z | 13/10/2026 09:09 BRT |
| [6466](https://github.com/usememos/memos/pull/6466) | PR | — | feat(web): replace CodeMirror and react-markdown with @usememos/editor | — | mesclado | 2026-10-13T15:30:10Z | 13/10/2026 12:30 BRT |
| [6467](https://github.com/usememos/memos/pull/6467) | PR | — | perf(memogit): 列表接口顺带返回子文档，push/pull 不再按篇查询 | — | closed | 2026-10-13T18:53:01Z | 13/10/2026 15:53 BRT |
| [6468](https://github.com/usememos/memos/issues/6468) | Issue | Feature | Drawing canvas | — | open | 2026-10-13T22:22:38Z | 13/10/2026 19:22 BRT |
| [6469](https://github.com/usememos/memos/pull/6469) | PR | — | chore: switch release versions to YY.MM.N | — | mesclado | 2026-10-14T11:15:01Z | 14/10/2026 08:15 BRT |
| [6470](https://github.com/usememos/memos/issues/6470) | Issue | Feature | Add centralized Space management controls for instance administrators | Stale | closed | 2026-10-14T11:30:21Z | 14/10/2026 08:30 BRT |
| [6471](https://github.com/usememos/memos/pull/6471) | PR | — | Feat/youtube thumbnail preview | — | closed | 2026-10-14T14:59:54Z | 14/10/2026 11:59 BRT |
| [6472](https://github.com/usememos/memos/pull/6472) | PR | — | feat(usage): store usage limits as an ordered list of entries | — | mesclado | 2026-10-14T16:08:54Z | 14/10/2026 13:08 BRT |
| [6473](https://github.com/usememos/memos/pull/6473) | PR | — | feat(appport-bridge): opt-in, read-only AppPort bridge over the Memos… | — | closed | 2026-10-14T20:38:57Z | 14/10/2026 17:38 BRT |
| [6474](https://github.com/usememos/memos/pull/6474) | PR | — | fix(web): keep sidebar menus anchored while scrolling | — | mesclado | 2026-10-14T23:41:24Z | 14/10/2026 20:41 BRT |
| [6475](https://github.com/usememos/memos/pull/6475) | PR | — | refactor(server): replace Echo with net/http | — | mesclado | 2026-10-15T00:53:12Z | 14/10/2026 21:53 BRT |
| [6476](https://github.com/usememos/memos/issues/6476) | Issue | Feature | Ability to hide completed tasks within a memo | Stale | closed | 2026-10-15T01:48:01Z | 14/10/2026 22:48 BRT |
| [6477](https://github.com/usememos/memos/issues/6477) | Issue | Bug | Rendering of footnotes and detail blocks broken after 6529609 | — | closed | 2026-10-15T06:17:55Z | 15/10/2026 03:17 BRT |
| [6478](https://github.com/usememos/memos/pull/6478) | PR | — | fix(store): stop one corrupt PAT entry from invalidating every token | — | open | 2026-10-15T12:08:15Z | 15/10/2026 09:08 BRT |
| [6479](https://github.com/usememos/memos/pull/6479) | PR | — | chore(web): bump @usememos/editor to 26.10.14 | — | mesclado | 2026-10-15T12:36:28Z | 15/10/2026 09:36 BRT |
| [6480](https://github.com/usememos/memos/issues/6480) | Issue | Bug | Some new editor bugs I noticed while testing (updated for b9a48a70eb690912394c797183f589d301aa617c) | — | closed | 2026-10-16T14:20:49Z | 16/10/2026 11:20 BRT |
| [6481](https://github.com/usememos/memos/pull/6481) | PR | — | refactor(web): one memo component, MemoEditor, with view and edit modes | — | mesclado | 2026-10-18T04:02:41Z | 18/10/2026 01:02 BRT |
| [6482](https://github.com/usememos/memos/pull/6482) | PR | — | feat(web): add a split view with a memo list beside the open memo | — | open | 2026-10-18T07:39:35Z | 18/10/2026 04:39 BRT |
| [6483](https://github.com/usememos/memos/pull/6483) | PR | — | docs: add Chinese README translation | — | open | 2026-10-18T17:57:16Z | 18/10/2026 14:57 BRT |
| [6484](https://github.com/usememos/memos/issues/6484) | Issue | Bug | tag dropdown selector breaks after a typo and doesn't reopen after backspace | — | closed | 2026-10-19T10:56:26Z | 19/10/2026 07:56 BRT |
| [6485](https://github.com/usememos/memos/pull/6485) | PR | — | fix(web): honor link preview preference outside the timeline | — | closed | 2026-10-19T17:25:44Z | 19/10/2026 14:25 BRT |
| [6486](https://github.com/usememos/memos/pull/6486) | PR | — | Appport/bridge manifest attributes | — | closed | 2026-10-19T17:29:12Z | 19/10/2026 14:29 BRT |
| [6488](https://github.com/usememos/memos/issues/6488) | Issue | Feature | I have created accounts for Muse and Grokbot within the AI-Work space, and added them to the system. | Stale | closed | 2026-10-20T07:36:14Z | 20/10/2026 04:36 BRT |
| [6489](https://github.com/usememos/memos/issues/6489) | Issue | Bug | GetInstanceProfile exposes the admin's username to unauthenticated visitors, even in Private access mode | — | closed | 2026-10-21T18:37:02Z | 21/10/2026 15:37 BRT |
| [6490](https://github.com/usememos/memos/pull/6490) | PR | — | feat(markdown): allow Bilibili player iframes | — | mesclado | 2026-10-21T21:16:07Z | 21/10/2026 18:16 BRT |
| [6491](https://github.com/usememos/memos/pull/6491) | PR | — | fix(api): hide the instance admin from anonymous profile requests | — | mesclado | 2026-10-21T23:59:51Z | 21/10/2026 20:59 BRT |
| [6492](https://github.com/usememos/memos/pull/6492) | PR | — | feat: filter memos by attachments and images | — | mesclado | 2026-10-22T01:31:17Z | 21/10/2026 22:31 BRT |
| [6494](https://github.com/usememos/memos/pull/6494) | PR | — | fix(web): keep blurred memo content out of the detail sidebar | — | mesclado | 2026-10-22T23:29:10Z | 22/10/2026 20:29 BRT |
| [6495](https://github.com/usememos/memos/issues/6495) | Issue | — | MCP OAuth discovery well-known endpoints return HTML 200 instead of 404 (v0.31.0) | — | closed | 2026-10-23T00:10:18Z | 22/10/2026 21:10 BRT |
| [6496](https://github.com/usememos/memos/pull/6496) | PR | — | feat(ui): open attachments in another tab | — | mesclado | 2026-10-23T13:04:16Z | 23/10/2026 10:04 BRT |
| [6497](https://github.com/usememos/memos/pull/6497) | PR | — | fix(server): keep well-known 404s out of the frontend cache policy | — | mesclado | 2026-10-23T16:00:55Z | 23/10/2026 13:00 BRT |
| [6498](https://github.com/usememos/memos/pull/6498) | PR | — | feat(web): editor 26.10.26 with Markdown mode, checklist chip and plain tags in source mode | — | mesclado | 2026-10-24T07:25:35Z | 24/10/2026 04:25 BRT |
| [6499](https://github.com/usememos/memos/pull/6499) | PR | — | fix(web): show tags and mentions as plain text in source mode | — | closed | 2026-10-24T08:23:55Z | 24/10/2026 05:23 BRT |
| [6500](https://github.com/usememos/memos/issues/6500) | Issue | — | "Check all tasks" and "Uncheck all tasks" do nothing when the checklist is inside a blockquote | — | closed | 2026-10-24T19:26:46Z | 24/10/2026 16:26 BRT |
| [6501](https://github.com/usememos/memos/issues/6501) | Issue | Feature | Option to automatically enter Focus Mode when starting to edit a memo | Stale | closed | 2026-10-25T11:28:06Z | 25/10/2026 08:28 BRT |
| [6502](https://github.com/usememos/memos/pull/6502) | PR | — | feat: add a browser-local reading option to hide completed tasks | — | open | 2026-10-25T18:21:09Z | 25/10/2026 15:21 BRT |
| [6503](https://github.com/usememos/memos/issues/6503) | Issue | — | REST API auth errors are sent as `text/plain`, so JSON clients can't read them | — | closed | 2026-10-25T19:03:42Z | 25/10/2026 16:03 BRT |
| [6504](https://github.com/usememos/memos/pull/6504) | PR | — | fix(api): return JSON media type for authorization errors | — | mesclado | 2026-10-25T20:06:08Z | 25/10/2026 17:06 BRT |
| [6506](https://github.com/usememos/memos/pull/6506) | PR | — | fix(web): encode filenames in attachment URLs | — | mesclado | 2026-10-28T02:15:41Z | 27/10/2026 23:15 BRT |
| [6507](https://github.com/usememos/memos/pull/6507) | PR | — | feat: declarative configuration with plan, apply, and API ownership | — | mesclado | 2026-10-28T12:37:34Z | 28/10/2026 09:37 BRT |
| [6508](https://github.com/usememos/memos/pull/6508) | PR | — | feat(web): upgrade @usememos/editor to 26.10.29 | — | mesclado | 2026-10-28T14:12:22Z | 28/10/2026 11:12 BRT |
| [6509](https://github.com/usememos/memos/issues/6509) | Issue | Feature | Make “Markdown mode” default configurable in settings (currently per-device, off by default) | — | closed | 2026-10-29T06:55:01Z | 29/10/2026 03:55 BRT |
| [6510](https://github.com/usememos/memos/issues/6510) | Issue | Feature | Allow "Tasks" view to be edited/removed | — | closed | 2026-10-29T15:27:26Z | 29/10/2026 12:27 BRT |
| [6511](https://github.com/usememos/memos/issues/6511) | Issue | Bug | search highlight doesn't working in mobile | — | closed | 2026-10-29T21:32:57Z | 29/10/2026 18:32 BRT |
| [6512](https://github.com/usememos/memos/pull/6512) | PR | — | feat: save Markdown mode to the account as an EDITOR user setting | — | mesclado | 2026-10-29T23:06:49Z | 29/10/2026 20:06 BRT |
| [6513](https://github.com/usememos/memos/pull/6513) | PR | — | fix(store): keep the cache entry count exact and preserve fresh writes under concurrent expiry | — | mesclado | 2026-10-31T06:52:00Z | 31/10/2026 03:52 BRT |
| [6514](https://github.com/usememos/memos/pull/6514) | PR | — | feat(export): serve memo exports as a streamed, admin-only file download | — | mesclado | 2026-10-31T07:30:18Z | 31/10/2026 04:30 BRT |
| [6515](https://github.com/usememos/memos/issues/6515) | Issue | Bug | bug: unable to open PDFs (26.10.0) | — | closed | 2026-10-31T16:53:44Z | 31/10/2026 13:53 BRT |
| [6516](https://github.com/usememos/memos/pull/6516) | PR | — | fix(server): answer file-serving errors as JSON, not the media type | — | mesclado | 2026-11-01T00:54:59Z | 31/10/2026 21:54 BRT |
| [6517](https://github.com/usememos/memos/issues/6517) | Issue | Bug | the first word unexpectedly selected rich text editor with Japanese/Korean input on Safari | — | closed | 2026-11-01T07:11:03Z | 01/11/2026 04:11 BRT |
| [6518](https://github.com/usememos/memos/issues/6518) | Issue | Bug | Unable to Rename tags | — | closed | 2026-11-01T17:39:55Z | 01/11/2026 14:39 BRT |
| [6520](https://github.com/usememos/memos/issues/6520) | Issue | Feature | Feature Request: Automatically Convert HEIC/HEIF Images to JPEG on Upload | — | open | 2026-11-02T12:38:22Z | 02/11/2026 09:38 BRT |
| [6521](https://github.com/usememos/memos/issues/6521) | Issue | Feature | WIP: A way to reflect on notes | Stale | open | 2026-11-03T06:57:03Z | 03/11/2026 03:57 BRT |
| [6522](https://github.com/usememos/memos/pull/6522) | PR | — | chore(i18n): improve Czech translations | — | mesclado | 2026-11-03T12:24:00Z | 03/11/2026 09:24 BRT |
| [6523](https://github.com/usememos/memos/pull/6523) | PR | — | chore(i18n): translate usage limits strings to Turkish | — | mesclado | 2026-11-03T20:37:20Z | 03/11/2026 17:37 BRT |
| [6524](https://github.com/usememos/memos/pull/6524) | PR | — | feat: add automatic focus mode account preference | — | closed | 2026-11-04T09:46:28Z | 04/11/2026 06:46 BRT |
| [6525](https://github.com/usememos/memos/issues/6525) | Issue | — | Quick second change to a memo can leave the page showing the older state (pin/unpin, check/uncheck all, reactions) | — | closed | 2026-11-04T19:18:56Z | 04/11/2026 16:18 BRT |
| [6526](https://github.com/usememos/memos/pull/6526) | PR | — | fix(web): keep the newer state when two changes to a memo overlap | — | mesclado | 2026-11-04T19:19:59Z | 04/11/2026 16:19 BRT |
| [6527](https://github.com/usememos/memos/issues/6527) | Issue | Feature | Add a "reblur" and move the "unblur" button to a more fixed position | Stale | open | 2026-11-05T02:40:20Z | 04/11/2026 23:40 BRT |
| [6528](https://github.com/usememos/memos/pull/6528) | PR | — | feat(web): adopt @usememos/ui as the design system | — | mesclado | 2026-11-06T00:19:37Z | 05/11/2026 21:19 BRT |
| [6529](https://github.com/usememos/memos/issues/6529) | Issue | Bug | Selecting multiple photos from "Photo" picker doesn't inline images into memo body, breaking thumbnail grid display | Stale | open | 2026-11-06T01:06:38Z | 05/11/2026 22:06 BRT |
| [6530](https://github.com/usememos/memos/issues/6530) | Issue | Bug | Custom URI links are not clickable | — | closed | 2026-11-06T13:17:58Z | 06/11/2026 10:17 BRT |
| [6531](https://github.com/usememos/memos/pull/6531) | PR | — | feat(web): receive shared content as a PWA Web Share Target | — | open | 2026-11-07T07:13:55Z | 07/11/2026 04:13 BRT |
| [6533](https://github.com/usememos/memos/pull/6533) | PR | — | feat: add drawings with @usememos/canvas | — | mesclado | 2026-11-07T16:03:02Z | 07/11/2026 13:03 BRT |
| [6534](https://github.com/usememos/memos/pull/6534) | PR | — | fix(markdown): keep a space at hard line breaks in snippets and count characters when stopping early | — | mesclado | 2026-11-08T02:44:30Z | 07/11/2026 23:44 BRT |
| [6535](https://github.com/usememos/memos/issues/6535) | Issue | Feature | Year and month navigation in calendar page | — | open | 2026-11-08T02:53:08Z | 07/11/2026 23:53 BRT |
| [6536](https://github.com/usememos/memos/pull/6536) | PR | — | perf(store): index attachments by memo | — | mesclado | 2026-11-08T10:16:59Z | 08/11/2026 07:16 BRT |
| [6537](https://github.com/usememos/memos/pull/6537) | PR | — | fix(email): encode message bodies as quoted-printable | — | open | 2026-11-08T10:23:18Z | 08/11/2026 07:23 BRT |
| [6538](https://github.com/usememos/memos/issues/6538) | Issue | — | docs: --trusted-proxies and --rate-limit are missing from the environment variables reference | — | open | 2026-11-08T18:01:36Z | 08/11/2026 15:01 BRT |
| [6539](https://github.com/usememos/memos/issues/6539) | Issue | Feature | Option to hide the Tags section in the sidebar (hide display only, tag functionality unchanged) | — | open | 2026-11-09T02:42:18Z | 08/11/2026 23:42 BRT |
| [6540](https://github.com/usememos/memos/pull/6540) | PR | — | fix(editor): allow custom URI links | — | mesclado | 2026-11-09T10:26:26Z | 09/11/2026 07:26 BRT |
| [6541](https://github.com/usememos/memos/pull/6541) | PR | — | chore(i18n): translate usage limits strings to Spanish | — | mesclado | 2026-11-09T16:34:15Z | 09/11/2026 13:34 BRT |
| [6542](https://github.com/usememos/memos/pull/6542) | PR | — | chore(i18n): translate usage limits strings to French | — | mesclado | 2026-11-09T16:34:19Z | 09/11/2026 13:34 BRT |
| [6543](https://github.com/usememos/memos/pull/6543) | PR | — | chore(i18n): translate usage limits strings to German | — | mesclado | 2026-11-09T16:34:23Z | 09/11/2026 13:34 BRT |
| [6544](https://github.com/usememos/memos/pull/6544) | PR | — | chore(i18n): translate usage limits strings to Brazilian Portuguese | — | mesclado | 2026-11-09T16:34:27Z | 09/11/2026 13:34 BRT |
| [6545](https://github.com/usememos/memos/pull/6545) | PR | — | chore(i18n): translate usage limits strings to Hindi | — | mesclado | 2026-11-09T16:36:21Z | 09/11/2026 13:36 BRT |
| [6546](https://github.com/usememos/memos/pull/6546) | PR | — | Feat/hide until backend | — | closed | 2026-11-09T18:18:31Z | 09/11/2026 15:18 BRT |
| [6547](https://github.com/usememos/memos/issues/6547) | Issue | Bug | Safari: first Chinese Input Method Editor composition in an empty memo editor is not committed / 中文输入法在空白输入框无法输入 | — | closed | 2026-11-09T19:25:08Z | 09/11/2026 16:25 BRT |
| [6549](https://github.com/usememos/memos/pull/6549) | PR | — | feat: add opt-in end-to-end encryption for private text memos | — | open | 2026-11-10T09:50:59Z | 10/11/2026 06:50 BRT |
| [6550](https://github.com/usememos/memos/issues/6550) | Issue | Bug | Numbered lists >10 overflow to the next line | — | closed | 2026-11-10T15:57:49Z | 10/11/2026 12:57 BRT |
| [6551](https://github.com/usememos/memos/pull/6551) | PR | — | fix(markdown): guard non-positive maxLength in GenerateSnippet and truncateAtWord | — | closed | 2026-11-10T16:52:36Z | 10/11/2026 13:52 BRT |
| [6552](https://github.com/usememos/memos/pull/6552) | PR | — | fix(web): fixed the 2 digit numbered lists overflowing to the next ro… | — | open | 2026-11-10T18:24:38Z | 10/11/2026 15:24 BRT |
| [6553](https://github.com/usememos/memos/issues/6553) | Issue | — | Support OAuth 2.1 authorization for the built-in MCP server (ChatGPT custom connectors) | — | open | 2026-11-11T01:49:48Z | 10/11/2026 22:49 BRT |
| [6554](https://github.com/usememos/memos/pull/6554) | PR | — | fix(cache): make every Close caller wait for cleanup | — | mesclado | 2026-11-11T03:18:56Z | 11/11/2026 00:18 BRT |
| [6555](https://github.com/usememos/memos/pull/6555) | PR | — | fix(web): allow multi-digit ordered list markers to expand without wrapping | — | closed | 2026-11-11T04:16:00Z | 11/11/2026 01:16 BRT |
| [6556](https://github.com/usememos/memos/pull/6556) | PR | — | chore(ux): widen memo list to match settings page | — | open | 2026-11-12T09:46:56Z | 12/11/2026 06:46 BRT |
| [6557](https://github.com/usememos/memos/pull/6557) | PR | — | feat: add toggle to use full timeline width | — | mesclado | 2026-11-13T08:51:53Z | 13/11/2026 05:51 BRT |
| [6558](https://github.com/usememos/memos/pull/6558) | PR | — | fix(deps): upgrade golang.org/x/net to v0.62.0 (quadratic HTML parse DoS via link previews) | — | mesclado | 2026-11-13T16:59:58Z | 13/11/2026 13:59 BRT |
| [6559](https://github.com/usememos/memos/issues/6559) | Issue | — | SSO sign-in has no server-side state and does not bind redirect_uri (code replay -> session theft, conditional on IdP) | — | open | 2026-11-13T17:00:51Z | 13/11/2026 14:00 BRT |
| [6560](https://github.com/usememos/memos/pull/6560) | PR | — | fix(web): show 1.0 MB instead of 1024.0 KB at file size unit boundaries | — | open | 2026-11-14T03:31:24Z | 14/11/2026 00:31 BRT |
| [6561](https://github.com/usememos/memos/pull/6561) | PR | — | Update tr.json | — | mesclado | 2026-11-14T09:14:21Z | 14/11/2026 06:14 BRT |
| [6562](https://github.com/usememos/memos/issues/6562) | Issue | Feature | Make tags know what privacy to select automatically | — | open | 2026-11-14T10:27:05Z | 14/11/2026 07:27 BRT |
| [6563](https://github.com/usememos/memos/pull/6563) | PR | — | feat(web): blur revealed sensitive memos again | — | open | 2026-11-14T15:03:49Z | 14/11/2026 12:03 BRT |
| [6564](https://github.com/usememos/memos/pull/6564) | PR | — | chore(deps): upgrade @usememos/editor to 26.11.4 | — | mesclado | 2026-11-15T02:58:53Z | 14/11/2026 23:58 BRT |
| [6565](https://github.com/usememos/memos/pull/6565) | PR | — | fix: upgrade Go and defer Space update refreshes | — | mesclado | 2026-11-15T04:04:00Z | 15/11/2026 01:04 BRT |
| [6566](https://github.com/usememos/memos/pull/6566) | PR | — | fix(web): reset user dialogs when reopened | — | mesclado | 2026-11-15T05:40:58Z | 15/11/2026 02:40 BRT |
| [6567](https://github.com/usememos/memos/pull/6567) | PR | — | fix(editor): preserve inline code during URL paste | — | mesclado | 2026-11-15T05:50:11Z | 15/11/2026 02:50 BRT |
| [6569](https://github.com/usememos/memos/pull/6569) | PR | — | feat(calendar): add year and month navigation (#6535) | — | open | 2026-11-16T03:54:20Z | 16/11/2026 00:54 BRT |
| [6570](https://github.com/usememos/memos/pull/6570) | PR | — | feat(sidebar): collapse tags section per user (#6539) | — | open | 2026-11-16T03:56:15Z | 16/11/2026 00:56 BRT |
| [6571](https://github.com/usememos/memos/pull/6571) | PR | — | Drop the IS_VISIBLE clause when creating idx_attachment_memo_id_type | — | mesclado | 2026-11-16T04:40:29Z | 16/11/2026 01:40 BRT |
| [6572](https://github.com/usememos/memos/pull/6572) | PR | — | fix(mysql): improve MariaDB compatibility and test coverage | — | mesclado | 2026-11-16T13:46:39Z | 16/11/2026 10:46 BRT |
| [6573](https://github.com/usememos/memos/issues/6573) | Issue | — | Attachments with EXTERNAL storage type render as blank thumbnails (file route returns 200 with empty body) | — | closed | 2026-11-16T16:02:08Z | 16/11/2026 13:02 BRT |
| [6574](https://github.com/usememos/memos/pull/6574) | PR | — | fix(server): redirect external attachments to their reference URL | — | mesclado | 2026-11-16T17:40:11Z | 16/11/2026 14:40 BRT |
| [6575](https://github.com/usememos/memos/issues/6575) | Issue | — | Share link's copy button throws and copies nothing over plain HTTP (navigator.clipboard is undefined) | PR welcome | closed | 2026-11-16T18:34:40Z | 16/11/2026 15:34 BRT |
| [6576](https://github.com/usememos/memos/pull/6576) | PR | — | fix(web): copy share link when Clipboard API is unavailable | — | mesclado | 2026-11-17T04:29:26Z | 17/11/2026 01:29 BRT |
| [6577](https://github.com/usememos/memos/pull/6577) | PR | — | [CI] Add support for publishing Windows ARM64 binaries | — | mesclado | 2026-11-17T04:51:38Z | 17/11/2026 01:51 BRT |
| [6578](https://github.com/usememos/memos/pull/6578) | PR | — | Stolen SSO code replays into a full session when the IdP is lenient | — | open | 2026-11-17T08:48:35Z | 17/11/2026 05:48 BRT |
| [6579](https://github.com/usememos/memos/issues/6579) | Issue | Feature | [Feature Request] Allign View Hierarchy | — | closed | 2026-11-17T11:24:04Z | 17/11/2026 08:24 BRT |
| [6580](https://github.com/usememos/memos/pull/6580) | PR | — | feat(calendar): add year and month navigation (#6535) | — | open | 2026-11-17T14:06:32Z | 17/11/2026 11:06 BRT |
| [6581](https://github.com/usememos/memos/pull/6581) | PR | — | perf(api): page user stats by memo ID | — | open | 2026-11-17T14:31:49Z | 17/11/2026 11:31 BRT |
| [6582](https://github.com/usememos/memos/issues/6582) | Issue | Bug | [Bug] Korean IME moves cursor to the beginning of the word after pressing Space in Markdown editor | — | closed | 2026-11-18T06:58:18Z | 18/11/2026 03:58 BRT |
| [6583](https://github.com/usememos/memos/pull/6583) | PR | — | fix(web): escape search text in the link memo filter | — | mesclado | 2026-11-18T12:19:02Z | 18/11/2026 09:19 BRT |
| [6584](https://github.com/usememos/memos/pull/6584) | PR | — | test(web): build memo stats fixtures at local noon | — | mesclado | 2026-11-18T12:31:39Z | 18/11/2026 09:31 BRT |
| [6585](https://github.com/usememos/memos/issues/6585) | Issue | Feature | Allow runtime flag or config to choose manifest theme and background colour | — | closed | 2026-11-18T13:49:50Z | 18/11/2026 10:49 BRT |
| [6586](https://github.com/usememos/memos/issues/6586) | Issue | Bug | Syntax highlighting does not work for vb code blocks | — | closed | 2026-11-18T15:43:53Z | 18/11/2026 12:43 BRT |
| [6587](https://github.com/usememos/memos/issues/6587) | Issue | Bug | Cursor jumps with activated Markdown modus | — | open | 2026-11-18T16:46:53Z | 18/11/2026 13:46 BRT |
| [6589](https://github.com/usememos/memos/issues/6589) | Issue | Bug | Wrong tag count in tag settings (for wildcard tags) | — | closed | 2026-11-19T10:58:43Z | 19/11/2026 07:58 BRT |
| [6590](https://github.com/usememos/memos/pull/6590) | PR | — | Add space between label and value in InfoChip | — | mesclado | 2026-11-19T11:07:18Z | 19/11/2026 08:07 BRT |
| [6591](https://github.com/usememos/memos/pull/6591) | PR | — | fix(web): count memos for wildcard tag rules in settings | — | mesclado | 2026-11-19T13:26:47Z | 19/11/2026 10:26 BRT |
| [6592](https://github.com/usememos/memos/pull/6592) | PR | — | chore(docker): bump runtime base to Alpine 3.24 | — | open | 2026-11-19T13:45:20Z | 19/11/2026 10:45 BRT |
| [6593](https://github.com/usememos/memos/pull/6593) | PR | — | fix(cache): report the removed value from Clear | — | mesclado | 2026-11-19T17:31:05Z | 19/11/2026 14:31 BRT |
| [6594](https://github.com/usememos/memos/issues/6594) | Issue | Feature | Open (3-dot) context menu with right click | — | closed | 2026-11-20T08:59:36Z | 20/11/2026 05:59 BRT |
| [6595](https://github.com/usememos/memos/pull/6595) | PR | — | perf(markdown): stop rescanning text for emoji and links | — | mesclado | 2026-11-20T16:44:16Z | 20/11/2026 13:44 BRT |
| [6601](https://github.com/usememos/memos/pull/6601) | PR | — | fix(api): apply update_mask in UpdateInstanceSetting | — | closed | 2026-11-21T18:02:58Z | 21/11/2026 15:02 BRT |
| [6603](https://github.com/usememos/memos/issues/6603) | Issue | — | 26.11.1 release still fails the 26.11 MySQL/MariaDB migration with `Unknown column 'IS_VISIBLE'` — the fix is merged but not in any tagged release | — | closed | 2026-11-22T06:05:09Z | 22/11/2026 03:05 BRT |
| [6604](https://github.com/usememos/memos/issues/6604) | Issue | — | Memo content width changes between timeline List view and memo details | — | closed | 2026-11-22T15:20:56Z | 22/11/2026 12:20 BRT |
| [6605](https://github.com/usememos/memos/issues/6605) | Issue | — | All spaces dropdown overflows and overlaps sidebar labels with 8 or more spaces | — | closed | 2026-11-22T15:29:09Z | 22/11/2026 12:29 BRT |
| [6606](https://github.com/usememos/memos/issues/6606) | Issue | — | Make switching Spaces quicker from the sidebar | — | closed | 2026-11-22T15:41:37Z | 22/11/2026 12:41 BRT |
| [6607](https://github.com/usememos/memos/pull/6607) | PR | — | fix(server): keep concurrent same-name local uploads from overwriting each other | — | mesclado | 2026-11-22T16:39:33Z | 22/11/2026 13:39 BRT |
| [6608](https://github.com/usememos/memos/pull/6608) | PR | — | fix(server): return InvalidArgument for audio the Gemini provider cannot take | — | mesclado | 2026-11-22T16:52:18Z | 22/11/2026 13:52 BRT |
| [6609](https://github.com/usememos/memos/pull/6609) | PR | — | fix(web): keep the Space selector list inside its scroll box | — | closed | 2026-11-22T18:17:23Z | 22/11/2026 15:17 BRT |
| [6610](https://github.com/usememos/memos/issues/6610) | Issue | Bug | Calendar shows only first memo on the day | — | closed | 2026-11-22T23:58:40Z | 22/11/2026 20:58 BRT |
| [6611](https://github.com/usememos/memos/pull/6611) | PR | — | feat(web): open memo actions on right-click | — | mesclado | 2026-11-23T00:52:11Z | 22/11/2026 21:52 BRT |
| [6612](https://github.com/usememos/memos/pull/6612) | PR | — | Copy photo coordinates when Clipboard API is unavailable | — | mesclado | 2026-11-23T01:42:04Z | 22/11/2026 22:42 BRT |
| [6613](https://github.com/usememos/memos/pull/6613) | PR | — | fix(import): validate replaced memo image refs and keep preexisting attachments | — | mesclado | 2026-11-23T02:54:04Z | 22/11/2026 23:54 BRT |
| [6615](https://github.com/usememos/memos/pull/6615) | PR | — | fix(calendar): show every memo of a day in the month grid | — | mesclado | 2026-11-23T12:06:09Z | 23/11/2026 09:06 BRT |
| [6616](https://github.com/usememos/memos/pull/6616) | PR | — | chore(i18n): translate the remaining English strings in Korean | — | mesclado | 2026-11-23T14:36:48Z | 23/11/2026 11:36 BRT |
| [6623](https://github.com/usememos/memos/pull/6623) | PR | — | fix(fileserver): treat a stale session cookie as anonymous instead of a 500 | — | mesclado | 2026-11-23T18:20:57Z | 23/11/2026 15:20 BRT |
| [6624](https://github.com/usememos/memos/pull/6624) | PR | — | fix(markdown): separate nested tight list items in snippets | — | mesclado | 2026-11-23T18:22:20Z | 23/11/2026 15:22 BRT |
| [6625](https://github.com/usememos/memos/pull/6625) | PR | — | feat(web): one timeline per Space, places menu and account footer | — | mesclado | 2026-11-24T01:23:29Z | 23/11/2026 22:23 BRT |
| [6626](https://github.com/usememos/memos/issues/6626) | Issue | Feature | Can you add PDF export functionality, with support for filtering exports by time, tags, and other criteria? | — | open | 2026-11-24T01:49:56Z | 23/11/2026 22:49 BRT |
| [6627](https://github.com/usememos/memos/pull/6627) | PR | — | fix(webhook): accept 2xx responses without a JSON body | — | mesclado | 2026-11-24T07:03:41Z | 24/11/2026 04:03 BRT |
| [6628](https://github.com/usememos/memos/pull/6628) | PR | — | fix(api): reject webhook, attachment and setting requests without a body | — | mesclado | 2026-11-24T07:03:44Z | 24/11/2026 04:03 BRT |
| [6632](https://github.com/usememos/memos/issues/6632) | Issue | Feature | Feature request: WebDAV attachment storage driver | — | open | 2026-11-24T14:16:18Z | 24/11/2026 11:16 BRT |
| [6635](https://github.com/usememos/memos/pull/6635) | PR | — | chore(i18n): translate the remaining English strings in Hebrew | — | mesclado | 2026-11-24T17:04:59Z | 24/11/2026 14:04 BRT |
| [6640](https://github.com/usememos/memos/issues/6640) | Issue | — | Support editable Excalidraw attachments with PNG previews | — | open | 2026-11-24T20:57:55Z | 24/11/2026 17:57 BRT |
| [6641](https://github.com/usememos/memos/pull/6641) | PR | — | ci: enable BuildKit SBOM attestations for Docker images | — | open | 2026-11-25T04:37:05Z | 25/11/2026 01:37 BRT |
| [6642](https://github.com/usememos/memos/pull/6642) | PR | — | QA Agent: Add generated tests for usememos/memos@main [NOT-READY] | — | open | 2026-11-25T05:45:13Z | 25/11/2026 02:45 BRT |
| [6643](https://github.com/usememos/memos/issues/6643) | Issue | — | Memo snippets and titles show markdown escapes and HTML entities literally | — | closed | 2026-11-25T08:30:39Z | 25/11/2026 05:30 BRT |
| [6644](https://github.com/usememos/memos/pull/6644) | PR | — | fix(markdown): decode escapes and entities in snippets and heading titles | — | mesclado | 2026-11-25T09:16:06Z | 25/11/2026 06:16 BRT |
| [6647](https://github.com/usememos/memos/issues/6647) | Issue | — | Auto Save Memo | — | open | 2026-11-25T18:35:24Z | 25/11/2026 15:35 BRT |
| [6648](https://github.com/usememos/memos/pull/6648) | PR | — | chore(i18n): translate usage limits strings to Japanese | — | mesclado | 2026-11-25T22:34:25Z | 25/11/2026 19:34 BRT |
| [6649](https://github.com/usememos/memos/pull/6649) | PR | — | chore(i18n): translate remaining English strings in zh-Hans locale | — | mesclado | 2026-11-26T00:16:56Z | 25/11/2026 21:16 BRT |
| [6650](https://github.com/usememos/memos/pull/6650) | PR | — | chore(i18n): translate remaining English strings in ru locale | — | mesclado | 2026-11-26T00:17:12Z | 25/11/2026 21:17 BRT |
| [6651](https://github.com/usememos/memos/pull/6651) | PR | — | fix(sso): pluralize the scope count per locale and fix its mistranslations | — | mesclado | 2026-11-26T02:00:32Z | 25/11/2026 23:00 BRT |
| [6652](https://github.com/usememos/memos/issues/6652) | Issue | — | Space switcher arrow keys jump out of order when Create Space has focus | — | open | 2026-11-26T02:07:29Z | 25/11/2026 23:07 BRT |
| [6653](https://github.com/usememos/memos/issues/6653) | Issue | — | Invitation: list Memos in the Open Project Directory (free, community-run) | — | closed | 2026-11-26T06:20:30Z | 26/11/2026 03:20 BRT |
| [6654](https://github.com/usememos/memos/pull/6654) | PR | — | perf(markdown): skip emoji lookups for bytes that cannot start an emoji | — | mesclado | 2026-11-26T08:00:21Z | 26/11/2026 05:00 BRT |
| [6655](https://github.com/usememos/memos/pull/6655) | PR | — | chore(deps): bump frontend and Go dependencies | — | mesclado | 2026-11-26T14:16:15Z | 26/11/2026 11:16 BRT |
| [6656](https://github.com/usememos/memos/issues/6656) | Issue | — | Timestamp (Last updated at) overflows hovering tooltip | — | closed | 2026-11-26T15:27:31Z | 26/11/2026 12:27 BRT |
| [6657](https://github.com/usememos/memos/issues/6657) | Issue | — | Pressing arrow key moves the caret twice in iOS/iPadOS | — | closed | 2026-11-26T15:47:23Z | 26/11/2026 12:47 BRT |
| [6658](https://github.com/usememos/memos/pull/6658) | PR | — | fix(web): include Create Space in the places arrow-key order | — | open | 2026-11-26T20:19:02Z | 26/11/2026 17:19 BRT |
| [6659](https://github.com/usememos/memos/issues/6659) | Issue | — | Long ASCII email subjects can still exceed the 998-character header limit | — | open | 2026-11-26T23:39:35Z | 26/11/2026 20:39 BRT |
| [6660](https://github.com/usememos/memos/pull/6660) | PR | — | fix(web): wrap memo timestamp tooltip within its max width | — | mesclado | 2026-11-27T01:21:27Z | 26/11/2026 22:21 BRT |
| [6661](https://github.com/usememos/memos/pull/6661) | PR | — | fix(email): keep long ASCII subjects within the header line limit | — | open | 2026-11-27T03:02:55Z | 27/11/2026 00:02 BRT |
| [6663](https://github.com/usememos/memos/pull/6663) | PR | — | feat(web): add editable Excalidraw attachments with PNG previews | — | open | 2026-11-27T06:43:34Z | 27/11/2026 03:43 BRT |
| [6664](https://github.com/usememos/memos/issues/6664) | Issue | — | Payload rebuild on upgrade can skip a memo when memos change during the pass | — | closed | 2026-11-27T08:30:52Z | 27/11/2026 05:30 BRT |
| [6665](https://github.com/usememos/memos/issues/6665) | Issue | — | A code span written over two lines keeps the line break in snippets and titles | — | closed | 2026-11-27T08:31:31Z | 27/11/2026 05:31 BRT |
| [6666](https://github.com/usememos/memos/pull/6666) | PR | — | fix(memopayload): collect memo IDs in one query so none is skipped | — | mesclado | 2026-11-27T08:36:25Z | 27/11/2026 05:36 BRT |
| [6667](https://github.com/usememos/memos/pull/6667) | PR | — | fix(markdown): code span line endings become spaces in plain text | — | mesclado | 2026-11-27T08:36:44Z | 27/11/2026 05:36 BRT |
| [6668](https://github.com/usememos/memos/pull/6668) | PR | — | docs: add a short demo GIF to the README | — | closed | 2026-11-27T11:27:42Z | 27/11/2026 08:27 BRT |
| [6669](https://github.com/usememos/memos/pull/6669) | PR | — | fix(attachment): keep an attachment's place in its memo when it is edited | — | mesclado | 2026-11-27T17:56:25Z | 27/11/2026 14:56 BRT |
| [6670](https://github.com/usememos/memos/pull/6670) | PR | — | feat(i18n): add Bengali language support | — | mesclado | 2026-11-27T21:14:38Z | 27/11/2026 18:14 BRT |
| [6671](https://github.com/usememos/memos/issues/6671) | Issue | — | ollama provider uses wrong API to list models | — | closed | 2026-11-28T12:18:34Z | 28/11/2026 09:18 BRT |
| [6672](https://github.com/usememos/memos/issues/6672) | Issue | — | Some labels join translated words in English order, so they read wrong in many languages | PR welcome | open | 2026-11-28T12:49:28Z | 28/11/2026 09:49 BRT |
| [6673](https://github.com/usememos/memos/pull/6673) | PR | — | fix(ai): complete a provider endpoint that has no API path | — | mesclado | 2026-11-28T14:26:54Z | 28/11/2026 11:26 BRT |
| [6674](https://github.com/usememos/memos/pull/6674) | PR | — | fix(web): localize the language picker search phrase | — | mesclado | 2026-11-28T19:03:01Z | 28/11/2026 16:03 BRT |
| [6675](https://github.com/usememos/memos/pull/6675) | PR | — | fix(settings): ignore the IME composition Enter in the tag rule field | — | mesclado | 2026-11-28T23:58:12Z | 28/11/2026 20:58 BRT |
| [6676](https://github.com/usememos/memos/pull/6676) | PR | — | fix(web): translate the user dialog title and Quick Find search as whole phrases | — | mesclado | 2026-11-29T01:29:48Z | 28/11/2026 22:29 BRT |
| [6677](https://github.com/usememos/memos/pull/6677) | PR | — | docs: clarify email header folding limit | — | mesclado | 2026-11-29T08:48:58Z | 29/11/2026 05:48 BRT |
| [6678](https://github.com/usememos/memos/issues/6678) | Issue | — | Moving the cursor around on mobile is unreliable | — | open | 2026-11-29T12:23:10Z | 29/11/2026 09:23 BRT |
| [6679](https://github.com/usememos/memos/pull/6679) | PR | — | feat(web): add offline mode with a reading copy and a capture queue | — | mesclado | 2026-11-29T14:21:45Z | 29/11/2026 11:21 BRT |
| [6680](https://github.com/usememos/memos/issues/6680) | Issue | — | One-click deploy option: add a Deploy on Nife button? | — | open | 2026-11-29T16:03:32Z | 29/11/2026 13:03 BRT |
| [6681](https://github.com/usememos/memos/issues/6681) | Issue | — | Send test email button remains disabled after saving SMTP settings when admin account has no email | — | closed | 2026-11-30T07:51:04Z | 30/11/2026 04:51 BRT |
| [6682](https://github.com/usememos/memos/pull/6682) | PR | — | fix(settings): allow clicking Send test email to surface missing account email error | — | mesclado | 2026-11-30T07:51:20Z | 30/11/2026 04:51 BRT |
| [6683](https://github.com/usememos/memos/issues/6683) | Issue | — | Copying memo text adds a backslash before the dollar sign in both edit and read modes | — | open | 2026-11-30T07:55:32Z | 30/11/2026 04:55 BRT |
| [6684](https://github.com/usememos/memos/pull/6684) | PR | — | chore(i18n): translate remaining English strings in id locale | — | mesclado | 2026-11-30T10:35:06Z | 30/11/2026 07:35 BRT |
| [6685](https://github.com/usememos/memos/pull/6685) | PR | — | feat(spaces): allow admins to edit shared memos | — | open | 2026-11-30T12:18:15Z | 30/11/2026 09:18 BRT |
| [6686](https://github.com/usememos/memos/pull/6686) | PR | — | fix: retain fallback images after oversized metadata URLs | — | mesclado | 2026-11-30T15:21:18Z | 30/11/2026 12:21 BRT |
| [6687](https://github.com/usememos/memos/issues/6687) | Issue | — | Make it possible to prevent memos of a space to show up in home | — | open | 2026-11-30T17:18:12Z | 30/11/2026 14:18 BRT |
| [6688](https://github.com/usememos/memos/pull/6688) | PR | — | feat(web): opt-in auto-save for memos | — | open | 2026-11-30T18:22:45Z | 30/11/2026 15:22 BRT |
| [6689](https://github.com/usememos/memos/issues/6689) | Issue | — | Visibility summary translation string missing param | — | open | 2026-11-30T20:01:51Z | 30/11/2026 17:01 BRT |
| [6690](https://github.com/usememos/memos/pull/6690) | PR | — | Supply `space` param to translation string | — | open | 2026-12-01T02:38:36Z | 30/11/2026 23:38 BRT |
| [6691](https://github.com/usememos/memos/pull/6691) | PR | — | feat(web): play the welcome guide's scenes one step at a time | — | mesclado | 2026-12-01T02:54:04Z | 30/11/2026 23:54 BRT |
| [6692](https://github.com/usememos/memos/issues/6692) | Issue | — | Support for Jalali (Shamsi) Calendar alongside Gregorian | — | open | 2026-12-01T05:25:43Z | 01/12/2026 02:25 BRT |
| [6693](https://github.com/usememos/memos/pull/6693) | PR | — | fix(markdown): keep www autolinks as written in snippets | — | open | 2026-12-01T10:29:19Z | 01/12/2026 07:29 BRT |
| [6695](https://github.com/usememos/memos/pull/6695) | PR | — | feat: find memos by meaning with AI search | — | mesclado | 2026-12-01T15:49:59Z | 01/12/2026 12:49 BRT |
| [6696](https://github.com/usememos/memos/issues/6696) | Issue | — | Add AI/ML API to the provider types | — | open | 2026-12-01T16:12:11Z | 01/12/2026 13:12 BRT |
| [6697](https://github.com/usememos/memos/pull/6697) | PR | — | fix(clientip): trust zoned link-local proxy addresses | — | open | 2026-12-01T16:45:43Z | 01/12/2026 13:45 BRT |
| [6698](https://github.com/usememos/memos/issues/6698) | Issue | — | Memo Width Setting | — | closed | 2026-12-01T17:58:02Z | 01/12/2026 14:58 BRT |
| [6699](https://github.com/usememos/memos/pull/6699) | PR | — | fix(web): translate the remaining tag, view and invitation labels as whole phrases | — | open | 2026-12-01T23:20:24Z | 01/12/2026 20:20 BRT |
| [6700](https://github.com/usememos/memos/issues/6700) | Issue | Feature | Admins in Shard Spaces should be able to edit other users memos rather than just being able to read them | — | open | 2026-12-02T12:59:59Z | 02/12/2026 09:59 BRT |
| [6701](https://github.com/usememos/memos/issues/6701) | Issue | — | Copy visible memo text as plain text by default | — | open | 2026-12-02T16:00:19Z | 02/12/2026 13:00 BRT |
| [6702](https://github.com/usememos/memos/issues/6702) | Issue | — | Allow users to reorder Spaces in the Space switcher | — | open | 2026-12-02T16:15:53Z | 02/12/2026 13:15 BRT |
| [6703](https://github.com/usememos/memos/issues/6703) | Issue | — | Search across Home and Explore by default | — | open | 2026-12-02T16:42:54Z | 02/12/2026 13:42 BRT |
| [6704](https://github.com/usememos/memos/pull/6704) | PR | — | fix(linkmeta): decode the page with its declared charset | — | mesclado | 2026-12-03T07:06:16Z | 03/12/2026 04:06 BRT |
| [6705](https://github.com/usememos/memos/pull/6705) | PR | — | Fix missing {{space}} param in visibility popover description | — | open | 2026-12-03T07:30:09Z | 03/12/2026 04:30 BRT |
| [6706](https://github.com/usememos/memos/pull/6706) | PR | — | Feat/schema foundation | — | closed | 2026-12-03T21:39:18Z | 03/12/2026 18:39 BRT |
| [6708](https://github.com/usememos/memos/pull/6708) | PR | — | docs: add Weeny Cloud deploy button for Memos | — | open | 2026-12-04T09:53:59Z | 04/12/2026 06:53 BRT |
| [6709](https://github.com/usememos/memos/issues/6709) | Issue | Bug | HTTP 504 when testing tag suggestions with local ollama | — | open | 2026-12-04T10:16:45Z | 04/12/2026 07:16 BRT |
| [6710](https://github.com/usememos/memos/issues/6710) | Issue | Bug | Propose tag is not available for existing memos | — | open | 2026-12-04T10:25:36Z | 04/12/2026 07:25 BRT |
| [6711](https://github.com/usememos/memos/issues/6711) | Issue | — | SSO OAuth2 requests cannot set User-Agent, breaking providers that reject the default Go UA | — | open | 2026-12-04T12:22:27Z | 04/12/2026 09:22 BRT |
| [6712](https://github.com/usememos/memos/issues/6712) | Issue | — | SSO OAuth2 requests cannot set User-Agent, breaking providers that reject the default Go UA | — | closed | 2026-12-04T12:22:32Z | 04/12/2026 09:22 BRT |
| [6713](https://github.com/usememos/memos/issues/6713) | Issue | — | SSO OAuth2 field mapping cannot read nested claims | — | open | 2026-12-04T13:02:25Z | 04/12/2026 10:02 BRT |
| [6714](https://github.com/usememos/memos/pull/6714) | PR | — | fix(idp): allow configuring the OAuth2 User-Agent | — | open | 2026-12-04T13:11:27Z | 04/12/2026 10:11 BRT |
| [6715](https://github.com/usememos/memos/pull/6715) | PR | — | fix(idp): resolve nested claims in OAuth2 field mapping | — | open | 2026-12-04T13:11:38Z | 04/12/2026 10:11 BRT |
| [6716](https://github.com/usememos/memos/pull/6716) | PR | — | docs: add Deploy on Appdonia button | — | open | 2026-12-04T15:52:46Z | 04/12/2026 12:52 BRT |
| [6717](https://github.com/usememos/memos/pull/6717) | PR | — | fix(web): allow AI tag suggestions when editing existing memos | — | open | 2026-12-04T16:02:39Z | 04/12/2026 13:02 BRT |
| [6719](https://github.com/usememos/memos/pull/6719) | PR | — | feat(web): allow replying to a specific memo comment | — | closed | 2026-12-05T09:07:16Z | 05/12/2026 06:07 BRT |
| [6720](https://github.com/usememos/memos/issues/6720) | Issue | Bug | memo export failed | — | open | 2026-12-05T12:27:07Z | 05/12/2026 09:27 BRT |
| [6721](https://github.com/usememos/memos/pull/6721) | PR | — | Keep memo export working with invalid attachment media types | — | open | 2026-12-05T13:14:42Z | 05/12/2026 10:14 BRT |
| [6722](https://github.com/usememos/memos/pull/6722) | PR | — | Fix Quick Find intercepting IME candidate navigation | — | open | 2026-12-06T03:36:10Z | 06/12/2026 00:36 BRT |
| [6723](https://github.com/usememos/memos/pull/6723) | PR | — | fix(attachment): find the motion group siblings of an admin delete | — | open | 2026-12-06T06:27:18Z | 06/12/2026 03:27 BRT |
| [6724](https://github.com/usememos/memos/pull/6724) | PR | — | fix(web): copy visible memo text as plain text by default | — | open | 2026-12-06T12:21:08Z | 06/12/2026 09:21 BRT |
| [6725](https://github.com/usememos/memos/pull/6725) | PR | — | fix(ai): give local providers time to load a model before timing out | — | open | 2026-12-06T17:58:07Z | 06/12/2026 14:58 BRT |

## 5. Capturas de tela (Chrome headless, 06/12/2026, 1440 px de largura; todas abertas e conferidas visualmente)

| Arquivo | URL de origem | O que mostra |
|---|---|---|
| evidencias/01_repositorio.png | https://github.com/usememos/memos | Página inicial: 5.048 commits, 107 tags/releases (Latest 26.11.3), pastas, linguagens (TypeScript 50,8%, Go 48,4%), README |
| evidencias/02_workflows_pasta.png | https://github.com/usememos/memos/tree/16bcfc31bb8e25a67ebcebcfbe1c6b21deb3b8b6/.github/workflows | Os 8 arquivos de workflow no SHA do briefing |
| evidencias/03_actions.png | https://github.com/usememos/memos/actions | Lista de execuções (Backend/Frontend Tests, Canary, Stale, Demo Deploy…), vários "Action required" em PRs de colaboradores |
| evidencias/04_releases.png | https://github.com/usememos/memos/releases | Release 26.12.0-rc.1 (Pre-release) e lista lateral de versões |
| evidencias/05_tags.png | https://github.com/usememos/memos/tags | Tags 26.12.0-rc.1 a v0.31.0-rc.2 com SHAs curtos (26.11.1 = 938ceae, 26.11.2 = 00fcd17) |
| evidencias/06_issues.png | https://github.com/usememos/memos/issues | 40 issues abertas, 3.089 fechadas; tipos Bug/Feature |
| evidencias/07_pulls.png | https://github.com/usememos/memos/pulls?q=is%3Apr | 56 PRs abertos, 2.732 fechados |
| evidencias/08_workflow_release.png | .../blob/16bcfc31.../.github/workflows/release.yml | Código do workflow Release (gatilho de tags, jobs) |
| evidencias/08_workflow_build-canary-image.png | .../blob/16bcfc31.../.github/workflows/build-canary-image.yml | Workflow Build Canary Image (push na main) |
| evidencias/08_workflow_backend-tests.png | .../blob/16bcfc31.../.github/workflows/backend-tests.yml | Workflow Backend Tests |
| evidencias/08_workflow_upgrade-smoke.png | .../blob/16bcfc31.../.github/workflows/upgrade-smoke.yml | Workflow Upgrade Smoke, com matriz sqlite/mysql/mariadb/postgres |
| evidencias/09_postmortem_issue.png | https://github.com/usememos/memos/issues/6603 | Issue #6603 (Closed) com logs, causa raiz e verificação das imagens |
| evidencias/10_postmortem_pr.png | https://github.com/usememos/memos/pull/6571 | PR #6571 (Merged), remoção de IS_VISIBLE |
| evidencias/11_postmortem_pr_6572.png | https://github.com/usememos/memos/pull/6572 | PR #6572 (Merged), compatibilidade MariaDB e MariaDB nos testes |
| evidencias/12_release_26.11.2.png | https://github.com/usememos/memos/releases/tag/26.11.2 | Notas da 26.11.2 citando a correção de MariaDB (#6571, #6572) |

Nota: a página 03 mostra "2500+ workflow runs" na interface, enquanto a API retorna `total_count` 5.975; são contagens diferentes do mesmo repositório (valor da interface truncado), não reconciliadas.

## 6. Lacunas

- Execuções de Actions: só a página mais recente (~5 dias, 01–06/12/2026); sem histórico dos 60 dias.
- `reactions` e comentários completos só para #6603; para os demais candidatos, contagem de comentários vem do campo `comments`.
- Nenhuma lacuna de limite de API (restavam 12–15 de 60 requisições).

#!/usr/bin/env python
# Gera relatorio/conteudo.json a partir de analise/etapa*.md (rodar: python -I -X utf8 gerar_conteudo.py)
import json, re, os, sys

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)
AN = os.path.join(ROOT, 'analise')
SHA = '16bcfc31bb8e25a67ebcebcfbe1c6b21deb3b8b6'
GH = 'https://github.com/usememos/memos'
OWN = 'https://github.com/LcAllmeida/analise-sre-memos/blob/main'

FIG = {  # arquivo -> id
    '01_repositorio': 'f_repo', '02_workflows_pasta': 'f_pasta',
    '08_workflow_release': 'f_wrel', '08_workflow_upgrade-smoke': 'f_wsmoke',
    '08_workflow_backend-tests': 'f_wback', '08_workflow_build-canary-image': 'f_wcanary',
    '03_actions': 'f_actions', '04_releases': 'f_rel', '05_tags': 'f_tags',
    '06_issues': 'f_issues', '07_pulls': 'f_pulls', '13_kanban_sre': 'f_kanban',
    '09_postmortem_issue': 'f_pm_issue', '10_postmortem_pr': 'f_pm_pr',
    '11_postmortem_pr_6572': 'f_pm_pr2', '12_release_26.11.2': 'f_pm_rel',
}


def fx(t):
    """transformacoes de texto md -> markup do montar.ps1"""
    t = t.strip()
    t = re.sub(r'\]\(\.\./(dados/[^)]+)\)', lambda m: '](%s/%s)' % (OWN, m.group(1)), t)
    t = re.sub(r'\]\((amostra\.json|kanban\.html)\)', lambda m: '](%s/analise/%s)' % (OWN, m.group(1)), t)
    t = t.replace('`evidencias/08_workflow_*.png`', 'Figuras {{fig:f_wrel}} a {{fig:f_wcanary}}')
    def rf(m):
        k = m.group(1)
        return 'Figura {{fig:%s}}' % FIG[k]
    t = re.sub(r'`(?:evidencias/)?(\d\d_[A-Za-z0-9_\-\.]+?)\.png`', lambda m: rf(m) if m.group(1) in FIG else m.group(0), t)
    # montar.ps1 nao aninha markup: dentro de **negrito** o `codigo` sairia com crases literais
    t = re.sub(r'(`[^`\n]+`)|\*\*(.+?)\*\*', lambda m: m.group(1) or '**%s**' % m.group(2).replace('`', ''), t)
    return t


def read(name):
    return open(os.path.join(AN, name), encoding='utf-8').read().split('\n')


def blocks(lines):
    out = []; i = 0
    while i < len(lines):
        ln = lines[i]
        if not ln.strip():
            i += 1; continue
        m = re.match(r'^(#{1,4})\s+(.*)$', ln)
        if m:
            out.append(('h', len(m.group(1)), m.group(2).strip())); i += 1; continue
        if ln.startswith('|'):
            rows = []
            while i < len(lines) and lines[i].startswith('|'):
                rows.append(lines[i]); i += 1
            cells = [[c.strip() for c in r.strip().strip('|').split('|')] for r in rows]
            cells = [r for r in cells if not all(re.fullmatch(r':?-{3,}:?', c) for c in r)]
            out.append(('table', cells[0], cells[1:])); continue
        if re.match(r'^[-*]\s+', ln):
            items = []
            while i < len(lines) and re.match(r'^[-*]\s+', lines[i]):
                items.append(re.sub(r'^[-*]\s+', '', lines[i]).strip()); i += 1
            out.append(('ul', items)); continue
        if re.match(r'^\d+\.\s+', ln):
            items = []
            while i < len(lines) and re.match(r'^\d+\.\s+', lines[i]):
                items.append(lines[i].strip()); i += 1
            out.append(('ol', items)); continue
        out.append(('p', ln.strip())); i += 1
    return out


def sec(bl, start, end=None):
    """blocos desde o heading que comeca com start ate o proximo heading que comeca com end (exclusive)."""
    res = []; on = False
    for b in bl:
        if b[0] == 'h' and b[2].startswith(start) and not on:
            on = True; continue
        if on and b[0] == 'h' and (end is None or b[2].startswith(end)):
            break
        if on:
            res.append(b)
    return res


E1 = blocks(read('etapa1.md')); E2 = blocks(read('etapa2.md')); E3 = blocks(read('etapa3.md'))
E4 = blocks(read('etapa4.md')); E5 = blocks(read('etapa5.md'))

OPS_FIRST = []   # operacoes encadeadas (inserem conteudo)
OPS_FILL = []    # preenchimentos de tabelas (rodam depois, pois clone_table copia o estado atual)


def T(**k):
    return k


def tgt_table(n):
    return {'after_table': n}


def tgt_par(txt, occ=None):
    d = {'after_paragraph': txt}
    if occ: d['occurrence'] = occ
    return d


def paras_from(blks, target, h3=None, skip_tables=True):
    """converte blocos p/ul/ol/h em insert_paragraphs"""
    items = []
    for b in blks:
        if b[0] == 'p':
            items.append({'style': 'body', 'text': fx(b[1])})
        elif b[0] == 'ul':
            for x in b[1]: items.append({'style': 'bullet', 'text': fx(x)})
        elif b[0] == 'ol':
            for x in b[1]: items.append({'style': 'num', 'text': fx(x)})
        elif b[0] == 'h':
            items.append({'style': 'h3', 'text': fx(b[2])})
    return {'op': 'insert_paragraphs', 'target': target, 'paragraphs': items}


def P(target, text, style='body', **kw):
    d = {'style': style, 'text': text}; d.update(kw)
    return {'op': 'insert_paragraphs', 'target': target, 'paragraphs': [d]}


def H3(target, text):
    return P(target, text, 'h3', keep_with_next=True)


def fig(target, name, caption, source, label=None, width=14, crop=None, fid=None, maxh=None):
    d = {'op': 'insert_image', 'target': target, 'path': '../evidencias/%s.png' % name, 'width_cm': width,
         'id': fid or FIG[name], 'caption': caption, 'source': source}
    if label: d['source_label'] = label
    if crop: d['crop'] = crop
    if maxh: d['max_height_cm'] = maxh
    return d


def setc(t, r, c, text):
    return {'op': 'set_cell', 'table': t, 'row': r, 'col': c, 'text': text}


def fill(t, rows, start=2, trim=True):
    return {'op': 'fill_rows', 'table': t, 'start_row': start, 'rows': rows, 'trim': trim}


def clone(src, as_, target, rows, widths, header=None):
    ops = [{'op': 'clone_table', 'from': src, 'as': as_, 'target': target, 'rows': rows}]
    fixes = [{'op': 'set_col_widths', 'table': as_, 'widths': widths}, {'op': 'repeat_header', 'tables': [as_]}]
    if header:
        for i, h in enumerate(header, 1):
            fixes.append(setc(as_, 1, i, h))
    return ops, fixes


def blk_table(blks, n=0):
    ts = [b for b in blks if b[0] == 'table']
    return ts[n]


def link(u): return u
def wf(name): return '%s/blob/%s/.github/workflows/%s' % (GH, SHA, name)


# ======================= identificacao / geral =======================
OPS_FIRST += [
    {'op': 'delete_instruction_box'},
    {'op': 'replace_header', 'find': 'Modelo Completo de Entrega', 'replace': 'Relatório Técnico'},
]
OPS_FILL += [
    setc(2, 2, 2, 'Lucas Ribeiro de Almeida Marques — RA ==[RA]=='),
    setc(2, 3, 2, 'Processo de Software — Turma ==[Turma]== — 2º semestre/2026'),
    setc(2, 4, 2, 'usememos/memos'),
    setc(2, 5, 2, GH),
    setc(2, 6, 2, '06/12/2026'),
]

# ======================= ETAPA 1 =======================
intro1 = [b for b in E1 if b[0] == 'p'][0][1]
OPS_FIRST.append(P(tgt_par('Etapa 1 — Visão Geral'), fx(intro1)))
t11 = blk_table(sec(E1, '1.1', '1.2'))
OPS_FILL.append(fill(3, [[None, r[1]] for r in t11[2]], start=2, trim=False))
OPS_FIRST.append(fig(tgt_table(3), '01_repositorio',
    'Página inicial do repositório usememos/memos em 06/12/2026 (recorte da parte superior): arquivos, descrição, tags, releases e linguagens.',
    GH, label='github.com/usememos/memos', width=16, crop={'x0': 100, 'x1': 1340, 'y0': 180, 'y1': 1520}, maxh=18))
t12 = blk_table(sec(E1, '1.2'))
OPS_FILL.append(fill(4, [[None, r[1], r[2]] for r in t12[2]], start=2, trim=False))
OPS_FILL.append({'op': 'set_col_widths', 'table': 4, 'widths': [84, 193, 194]})
syn = [b for b in sec(E1, '1.2') if b[0] == 'p'][0][1]
OPS_FIRST.append(P(tgt_table(4), fx(syn)))

# ======================= ETAPA 2 =======================
intro2 = [b for b in E2 if b[0] == 'p'][0][1]
OPS_FIRST.append(P(tgt_par('Etapa 2 — Mapeamento'), fx(intro2)))
OPS_FIRST.append({'op': 'delete_paragraph', 'match': 'Liste pelo menos 4 workflows'})
s21 = sec(E2, '2.1', '2.2')
OPS_FIRST.append(P(tgt_par('2.1 Inventário'), fx(s21[0][1])))
tabs21 = [b for b in s21 if b[0] == 'table']
rows = []
for r in tabs21[0][2]:
    rows.append([r[0], r[1], r[2], '**O que executa:** %s\n**Toil eliminado:** %s' % (fx(r[3]), fx(r[4]))])
rows = [[x if i == 0 else fx(x) if i < 3 else x for i, x in enumerate(r)] for r in rows]
OPS_FILL.append(fill(5, rows))
OPS_FILL.append({'op': 'set_col_widths', 'table': 5, 'widths': [24, 116, 98, 233]})
OPS_FILL.append(setc(5, 1, 4, 'O que Executa e Toil Eliminado (O que Evita Fazer Manualmente)'))
# paragrafo "Automacoes fora..." + tabela extra
tk = tgt_table(5)
ps = [b for b in s21 if b[0] == 'p']
OPS_FIRST.append(P(tk, fx(ps[1][1]), keep_with_next=True))
ops, fixes = clone(5, 16, tk, 5, [24, 116, 98, 233])
OPS_FIRST += ops; OPS_FILL += fixes
rows = [[r[0], fx(r[1]), fx(r[2]), '**O que executa:** %s\n**Toil eliminado:** %s' % (fx(r[3]), fx(r[4]))] for r in tabs21[1][2]]
OPS_FILL.append(fill(16, rows))
OPS_FILL.append(setc(16, 1, 4, 'O que Executa e Toil Eliminado'))
OPS_FIRST.append(P(tk, fx(ps[2][1])))
# figuras de workflows
OPS_FIRST.append(fig(tk, '02_workflows_pasta',
    'Pasta .github/workflows no commit 16bcfc31: os 8 arquivos de workflow analisados.',
    '%s/tree/%s/.github/workflows' % (GH, SHA), label='github.com/usememos/memos/tree/16bcfc31/.github/workflows', width=16, crop={'x0': 325, 'x1': 1430, 'y0': 180, 'y1': 712}))
for nm, fn, desc, y1 in [('08_workflow_release', 'release.yml', 'gatilhos (`on:`), gate `upgrade-smoke` e início dos jobs', 850),
                     ('08_workflow_upgrade-smoke', 'upgrade-smoke.yml', 'propósito, gatilhos (`on:`) e parte dos caminhos monitorados', 770),
                     ('08_workflow_backend-tests', 'backend-tests.yml', 'gatilhos (`on:`) e início do job Static Checks', 810),
                     ('08_workflow_build-canary-image', 'build-canary-image.yml', 'gatilhos (`on:`) e início dos jobs', 830)]:
    wcrop = {'x0': 330, 'x1': 1000, 'y0': 170, 'y1': y1}
    OPS_FIRST.append(fig(tk, nm, 'Trecho inicial do workflow %s (%s). O arquivo completo está no link da fonte.' % (fn, desc),
                         wf(fn), label='github.com/usememos/memos/blob/16bcfc31/.github/workflows/%s' % fn,
                         width=10.5, crop=wcrop))

s22 = sec(E2, '2.2')
OPS_FIRST.append({'op': 'delete_paragraph', 'match': 'Analise a aba Releases/Tags'}) if False else None
p22 = [b for b in s22 if b[0] == 'p']
box = '\n'.join(fx(x[1]) for x in p22[:3])
OPS_FILL.append(setc(6, 1, 1, box))
tk6 = tgt_table(6)
OPS_FIRST.append(P(tk6, fx(p22[3][1])) if False else P(tk6, '**Tarefas que ainda dependem de intervenção humana.**', keep_with_next=True))
tman = [b for b in s22 if b[0] == 'table'][0]
ops, fixes = clone(3, 18, tk6, len(tman[2]) + 1, [250, 221], header=['Tarefa manual', 'Evidência'])
OPS_FIRST += ops; OPS_FILL += fixes
OPS_FILL.append(fill(18, [[fx(r[0]), fx(r[1])] for r in tman[2]]))
leit = [x for x in p22 if x[1].startswith('**Leitura SRE')][0][1]
OPS_FIRST.append(P(tk6, fx(leit)))
OPS_FIRST.append(fig(tk6, '03_actions', 'Aba Actions com as execuções recentes dos workflows; várias aguardam aprovação (`action_required`).',
                     GH + '/actions', label='github.com/usememos/memos/actions', width=16, crop={'x0': 0, 'x1': 1420, 'y0': 80, 'y1': 800}))
OPS_FIRST.append(fig(tk6, '04_releases', 'Aba Releases: versão 26.12.0-rc.1 marcada como Pre-release, com o início das notas (as versões anteriores estão na Figura {{fig:f_tags}}).',
                     GH + '/releases', label='github.com/usememos/memos/releases', width=16, crop={'x0': 300, 'x1': 1430, 'y0': 160, 'y1': 760}))
OPS_FIRST.append(fig(tk6, '05_tags', 'Aba Tags do repositório (versões por calendário YY.MM.N e candidatas rc).',
                     GH + '/tags', label='github.com/usememos/memos/tags', width=14, crop={'x0': 300, 'x1': 1420, 'y0': 160, 'y1': 1000}))

# ======================= ETAPA 3 =======================
p3 = [b for b in E3 if b[0] == 'p'][0][1]
tE3 = tgt_par('Etapa 3 — Carga Operacional')
OPS_FIRST.append(P(tE3, fx(p3)))
OPS_FIRST.append(H3(tE3, '3.0 Método de amostragem'))
s30 = sec(E3, '3.0', '3.1')
for b in s30:
    if b[0] == 'ul':
        OPS_FIRST.append({'op': 'insert_paragraphs', 'target': tE3, 'paragraphs': [{'style': 'bullet', 'text': fx(x)} for x in b[1]]})
    elif b[0] == 'h':
        OPS_FIRST.append(P(tE3, '**%s**' % fx(b[2])))
    elif b[0] == 'table':
        ops, fixes = clone(4, 17, tE3, len(b[2]) + 1, [95, 215, 161], header=['Categoria', 'Entra aqui', 'Por quê (conceito SRE)'])
        OPS_FIRST += ops; OPS_FILL += fixes
        OPS_FILL.append(fill(17, [[fx(c) for c in r] for r in b[2]]))
# 3.1
OPS_FIRST.append({'op': 'delete_paragraph', 'match': 'Preencha 20 a 30 itens reais'})
t31 = blk_table(sec(E3, '3.1', '3.2'))
N_PR = sum(1 for r in t31[2] if r[2].strip() == 'PR'); N_ISS = sum(1 for r in t31[2] if r[2].strip().lower() == 'issue')
assert N_PR + N_ISS == len(t31[2]), (N_PR, N_ISS, len(t31[2]))
OPS_FIRST.append(P(tgt_par('3.1 Amostragem Real'),
    'Amostra sistemática de 30 itens (%d PRs e %d issues) dos 248 criados em 07/10/2026–06/12/2026, classificados pela regra da seção 3.0. Dados estruturados: [analise/amostra.json](%s/analise/amostra.json).' % (N_PR, N_ISS, OWN)))
rows31 = [[r[0], fx(r[1]), r[2], r[3], fx(r[4]), fx(r[5])] for r in t31[2]]
OPS_FILL.append({'op': 'add_column', 'table': 7, 'after_col': 4, 'header': 'Justificativa'})
OPS_FILL.append({'op': 'set_col_widths', 'table': 7, 'widths': [20, 172, 30, 70, 112, 67]})
OPS_FILL.append(fill(7, rows31))
tk7 = tgt_table(7)
OPS_FIRST.append(fig(tk7, '06_issues', 'Aba Issues (itens abertos) em 06/12/2026, com rótulos Bug e Feature, origem de parte da amostra.',
                     GH + '/issues', label='github.com/usememos/memos/issues', width=16, crop={'x0': 262, 'x1': 1430, 'y0': 160, 'y1': 1000}))
OPS_FIRST.append(fig(tk7, '07_pulls', 'Aba Pull requests em 06/12/2026, origem de parte da amostra.',
                     GH + '/pulls', label='github.com/usememos/memos/pulls', width=16, crop={'x0': 95, 'x1': 1345, 'y0': 160, 'y1': 1000}))
# 3.2
s32 = sec(E3, '3.2', '3.3')
tk32h = tgt_par('3.2 Cálculo da Regra')
OPS_FIRST.append(paras_from([b for b in s32 if b[0] in ('p', 'ul')][:2], tk32h))
t32 = [b for b in s32 if b[0] == 'table'][0]
OPS_FILL.append(fill(8, [[None, fx(r[1]), fx(r[2])] for r in t32[2]], start=2, trim=False))  # coluna 1 = rotulos do modelo 01
tk8 = tgt_table(8)
rest = []
tb_seen = 0; collecting = False
after = []
for b in s32:
    if b[0] == 'table' and tb_seen == 0:
        tb_seen = 1; collecting = True; continue
    if collecting: after.append(b)
# after: p sensibilidade, p verificacao, p criterio?, table grupo, p entre..., p valvula, ol, p quando
for b in after:
    if b[0] == 'table':
        ops, fixes = clone(7, 19, tk8, len(b[2]) + 1, [110, 75, 90, 100, 96], header=b[1])
        OPS_FIRST += ops; OPS_FILL += fixes
        OPS_FILL.append(fill(19, [[fx(c) for c in r] for r in b[2]]))
    else:
        OPS_FIRST.append(paras_from([b], tk8))
# 3.3
OPS_FIRST.append({'op': 'delete_paragraph', 'match': 'Preencha os cartões abaixo'})
s33 = sec(E3, '3.3')
pre33 = []
for b in s33:
    if b[0] == 'table': break
    pre33.append(b)
_k = paras_from(pre33, tgt_par('3.3 Quadro Kanban'))
_k['paragraphs'].append({'style': 'body', 'text': '**Legenda dos cartões:** [OPS] = Ops / Bugs / Suporte (toil), fundo laranja; [ENG] = Engenharia / Automação, fundo verde, as mesmas cores da Figura {{fig:f_kanban}}.'})
OPS_FIRST.append(_k)
t33 = [b for b in s33 if b[0] == 'table'][0]
ncol = 4
rows33 = []
for r in t33[2]:
    rows33.append([fx(c) for c in r])
OPS_FILL.append(fill(9, rows33, start=2))
OPS_FILL.append({'op': 'shade_tags', 'table': 9, 'empty': 'FFFFFF', 'rules': [{'tag': '[OPS]', 'fill': 'FFD8C2', 'color': 'B23A06'}, {'tag': '[ENG]', 'fill': 'CDECCF', 'color': '1F6F30'}]})
tk9 = tgt_table(9)
OPS_FIRST.append(fig(tk9, '13_kanban_sre', 'Quadro Kanban SRE ilustrativo com 16 cartões da amostra (12 [OPS] e 4 [ENG]), estado real em 06/12/2026.',
                     OWN + '/analise/kanban.html', label='analise/kanban.html (repositório do trabalho)', width=13, crop={'x0': 12, 'x1': 1588, 'y0': 10, 'y1': 1170}))
lastp = [b for b in s33 if b[0] == 'p'][-1]
OPS_FIRST.append(P(tk9, fx(lastp[1])))

# ======================= ETAPA 4 =======================
tE4 = tgt_par('Etapa 4 — Contrato')
e4intro = [b for b in E4 if b[0] in ('p', 'ul')]
# ate o primeiro heading
pre = []
for b in E4:
    if b[0] == 'h' and b[2].startswith('4.1'): break
    if b[0] in ('p', 'ul'): pre.append(b)
OPS_FIRST.append(paras_from(pre, tE4))
s41 = sec(E4, '4.1', '4.2')
tabs41 = [b for b in s41 if b[0] == 'table']
OPS_FILL.append(fill(10, [[None, fx(r[1])] for r in tabs41[0][2]], start=2, trim=False))  # coluna 1 = rotulos do modelo 01
tk10 = tgt_table(10)
OPS_FIRST.append(H3(tk10, 'Detalhamento das definições (SLI, SLO e SLA)'))
ops, fixes = clone(4, 20, tk10, len(tabs41[1][2]) + 1, [88, 240, 143], header=['Nível', 'Indicador / Meta Definida', 'Justificativa para o Domínio do Projeto'])
OPS_FIRST += ops; OPS_FILL += fixes
OPS_FILL.append(fill(20, [[fx(c) for c in r] for r in tabs41[1][2]]))
ps41 = [b for b in s41 if b[0] == 'p']
OPS_FIRST.append(P(tk10, fx(ps41[-1][1])))
# 4.2
s42 = sec(E4, '4.2', '4.3')
t42 = [b for b in s42 if b[0] == 'table']
ROT42 = ['Error Budget Mensal (%)', 'Error Budget Mensal (minutos)', 'Simulação 1ª Semana (40% consumido)',
         'Taxa de Queima (Burn Rate)', 'Projeção de Esgotamento', 'Saldo após a 1ª Semana']  # rotulos do modelo 01 (+ linhas extras)
assert len(ROT42) == len(t42[0][2]), len(t42[0][2])
rows42 = [[ROT42[i], '**Fórmula:** %s\n**Desenvolvimento:** %s' % (fx(r[1]), fx(r[2]))] for i, r in enumerate(t42[0][2])]
frz = t42[1][2][2]  # linha 100%
rows42.append(['Política de Release Freeze', '**Ao esgotar 100%% do budget:** %s' % fx(frz[1]) + chr(10) + '**Política por faixa de consumo (0–50%, 51–99%, 100%):** tabela a seguir.'])
OPS_FILL.append(fill(11, rows42, start=2))
tk11 = tgt_table(11)
p42 = [b for b in s42 if b[0] == 'p']
OPS_FIRST.append(P(tk11, fx(p42[0][1])))
OPS_FIRST.append(H3(tk11, 'Política por faixa de consumo (ações no pipeline real do memos)'))
ops, fixes = clone(3, 21, tk11, len(t42[1][2]) + 1, [120, 351], header=['Consumo do Error Budget', 'Ação Obrigatória no Pipeline de Lançamentos'])
OPS_FIRST += ops; OPS_FILL += fixes
rows21 = [[fx(c) for c in r] for r in t42[1][2]]
# sem repetir o texto do freeze: ele ja esta completo na linha 'Politica de Release Freeze' da tabela 11
rows21[2][1] = '**Release Freeze:** congelamento total de novas funcionalidades; 100% do esforço vai para correções de confiabilidade e automação. As regras completas (tags, rc, PRs aceitos, rollback e critério de saída) estão na linha "Política de Release Freeze" da tabela anterior.'
OPS_FILL.append(fill(21, rows21))
# 4.3
s43 = sec(E4, '4.3')
p43 = [b for b in s43 if b[0] == 'p']
OPS_FIRST.append(P(tgt_par('4.3 Matriz de Alertas'), fx(p43[0][1])))
t43 = [b for b in s43 if b[0] == 'table'][0]
OPS_FILL.append(fill(12, [[r[0], fx(r[1]), fx(r[2]).replace('**', ''), fx(r[3])] for r in t43[2]], start=2))
OPS_FILL.append({'op': 'set_col_widths', 'table': 12, 'widths': [20, 172, 80, 199]})
OPS_FILL.append(setc(12, 1, 3, 'Classificação (Pager / Ticket / Log)'))
OPS_FILL.append(setc(12, 1, 4, 'Justificativa Técnica (Regra de Ouro do Pager) e Ação Esperada'))
OPS_FILL.append(setc(13, 1, 1, fx(p43[1][1])))
OPS_FILL.append({'op': 'tight_after_table', 'tables': [12]})  # espacador vazio do modelo entre a matriz e o quadro de plantao

# ======================= ETAPA 5 =======================
tE5 = tgt_par('Etapa 5 — Relatório Postmortem')
p5 = [b for b in E5 if b[0] == 'p'][0][1]
_p5 = re.sub(r'Prints: Figura \{\{fig:f_pm_issue\}\},.*$', 'Prints: Figuras {{fig:f_pm_issue}} a {{fig:f_pm_rel}}.', fx(p5))
assert 'Figuras {{fig:f_pm_issue}} a' in _p5, _p5
OPS_FIRST.append(P(tE5, _p5))
sid = sec(E5, 'Identificação', '1.')
tid = [b for b in sid if b[0] == 'table'][0][2]
d = {r[0]: r[1] for r in tid}
def val(prefix):
    for k, v in d.items():
        if k.startswith(prefix): return fx(v)
    raise KeyError(prefix)
issue = val('Issue / incidente')
OPS_FILL.append(fill(14, [['Severidade estimada', val('Severidade')]], start=5, trim=False))
OPS_FILL.append(setc(14, 2, 2, issue))
OPS_FILL.append(setc(14, 3, 2, val('Link direto').replace(' · ', '\n')))
OPS_FILL.append(setc(14, 4, 2, '**Abertura:** %s\n**Fechamento:** %s\n**MTTR estimado:** %s' % (val('Data/hora de abertura'), val('Data/hora de fechamento'), val('MTTR'))))
# secoes 1..6
def sblocks(n, nxt):
    return sec(E5, '%d.' % n, '%d.' % nxt if nxt else None)
s1 = sblocks(1, 2); s2 = sblocks(2, 3); s3 = sblocks(3, 4); s4 = sblocks(4, 5); s5 = sblocks(5, 6); s6 = sblocks(6, None)
def cell_text(bl):
    out = []
    for b in bl:
        if b[0] == 'p': out.append(fx(b[1]))
        elif b[0] == 'ul': out += ['• ' + fx(x) for x in b[1]]
        elif b[0] == 'ol': out += [fx(x) for x in b[1]]
    return '\n'.join(out)
OPS_FILL.append(setc(15, 2, 2, cell_text(s1)))
OPS_FILL.append(setc(15, 3, 2, cell_text(s2)))
OPS_FILL.append(setc(15, 4, 2, 'Linha do tempo com %d eventos (08/11 a 22/11/2026): da abertura do PR da migração à confirmação da correção. Tabela **Cronologia detalhada** logo abaixo.' % len([b for b in s3 if b[0]=='table'][0][2])))
OPS_FILL.append(setc(15, 5, 2, cell_text(s4)))
OPS_FILL.append(setc(15, 6, 2, '%d ações de engenharia, detecção, mitigação e processo, com tipo, papel responsável e prioridade. Tabela **Ações corretivas e preventivas** logo abaixo.' % len([b for b in s5 if b[0]=='table'][0][2])))
OPS_FILL.append(setc(15, 7, 2, 'O que funcionou bem, o que precisa melhorar e onde houve sorte. Tabela **Lições aprendidas** logo abaixo.'))
tk15 = tgt_table(15)
OPS_FIRST.append(H3(tk15, 'Cronologia detalhada (3)'))
t3 = [b for b in s3 if b[0] == 'table'][0]
ops, fixes = clone(3, 22, tk15, len(t3[2]) + 1, [105, 366], header=['Data / Hora (BRT)', 'Evento Registrado (com base na Issue / PR / Release)'])
OPS_FIRST += ops; OPS_FILL += fixes
OPS_FILL.append(fill(22, [[fx(c) for c in r] for r in t3[2]]))
OPS_FIRST.append(H3(tk15, 'Ações corretivas e preventivas (5)'))
t5 = [b for b in s5 if b[0] == 'table'][0]
ops, fixes = clone(7, 23, tk15, len(t5[2]) + 1, [18, 245, 55, 95, 58], header=['#', 'Ação de Engenharia / Automação Proposta', 'Tipo', 'Responsável (Papel)', 'Prioridade'])
OPS_FIRST += ops; OPS_FILL += fixes
OPS_FILL.append(fill(23, [[fx(c) for c in r] for r in t5[2]]))
OPS_FIRST.append(H3(tk15, 'Lições aprendidas (6)'))
t6 = [b for b in s6 if b[0] == 'table'][0]
ops, fixes = clone(4, 24, tk15, len(t6[2]) + 1, [157, 157, 157], header=['O que Funcionou Bem', 'O que Precisa Melhorar', 'Onde Tivemos Sorte'])
OPS_FIRST += ops; OPS_FILL += fixes
OPS_FILL.append(fill(24, [[fx(c) for c in r] for r in t6[2]]))
OPS_FIRST.append(H3(tk15, 'Evidências do incidente'))
OPS_FIRST.append(fig(tk15, '09_postmortem_issue', 'Issue #6603: título, descrição do defeito, passos para reproduzir e logs (parte superior da página).',
                     GH + '/issues/6603', label='github.com/usememos/memos/issues/6603', width=16, crop={'x0': 95, 'x1': 1030, 'y0': 170, 'y1': 1600}, maxh=19, fid='f_pm_issue'))
OPS_FIRST.append(fig(tk15, '09_postmortem_issue', 'Issue #6603: comentário do mantenedor confirmando a correção na 26.11.2 e fechamento da issue em 22/11/2026.',
                     GH + '/issues/6603', label='github.com/usememos/memos/issues/6603', width=14, crop={'x0': 95, 'x1': 1030, 'y0': 2755, 'y1': 2995}, fid='f_pm_issue2'))
OPS_FIRST.append(fig(tk15, '10_postmortem_pr', 'PR #6571: correção de uma linha que remove a coluna `IS_VISIBLE` da migração (aberto em 16/11/2026).',
                     GH + '/pull/6571', label='github.com/usememos/memos/pull/6571', width=16, crop={'x0': 95, 'x1': 1340, 'y0': 180}))
OPS_FIRST.append(fig(tk15, '11_postmortem_pr_6572', 'PR #6572: migração vira `CREATE INDEX` simples e MariaDB 11.4.13 entra no CI (store e Upgrade Smoke).',
                     GH + '/pull/6572', label='github.com/usememos/memos/pull/6572', width=14.5, crop={'x0': 100, 'x1': 1345, 'y0': 190, 'y1': 965}))
OPS_FIRST.append(fig(tk15, '12_release_26.11.2', 'Release 26.11.2, que contém a correção do #6603 (publicada em 22/11/2026).',
                     GH + '/releases/tag/26.11.2', label='github.com/usememos/memos/releases/tag/26.11.2', width=14, crop={'x0': 100, 'x1': 1340, 'y0': 190, 'y1': 1190}))
# referencias
OPS_FIRST.append(P(tk15, 'Referências', 'h2', page_break_before=True))
for ln in read('referencias.md')[1:]:
    if ln.strip():
        OPS_FIRST.append(P(tk15, fx(ln), 'body', size=9.5, align='left'))

# ======================= quebras e tabelas =======================
LAYOUT = []
for h in ['1.2 Comparação', '2.2 Análise', '3.1 Amostragem', '3.2 Cálculo', '3.3 Quadro', '4.2 Cálculo', '4.3 Matriz']:
    LAYOUT.append({'op': 'page_break_before', 'match': h, 'value': False})
for h in ['Etapa 2 — Mapeamento', 'Etapa 3 — Carga', 'Etapa 4 — Contrato', 'Etapa 5 — Relatório Postmortem']:
    LAYOUT.append({'op': 'page_break_before', 'match': h, 'value': True})
LAYOUT.append({'op': 'allow_row_break', 'tables': [3, 4, 5, 6, 8, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24]})
LAYOUT.append({'op': 'repeat_header', 'tables': [5, 7]})
# paragrafo vazio do modelo depois do quadro de plantao (tabela 13) gerava uma pagina em branco antes da Etapa 5
LAYOUT.append({'op': 'tight_after_table', 'tables': [13], 'delete_before_break': True})
LAYOUT.append({'op': 'drop_empty_before_breaks'})  # evita paginas em branco antes das Etapas

OPS = [o for o in OPS_FIRST if o] + OPS_FILL + LAYOUT
json.dump({'ops': OPS}, open(os.path.join(BASE, 'conteudo.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('ops:', len(OPS))

#!/usr/bin/env python
# Gera relatorio/conteudo_02.json, conteudo_03.json e conteudo_04.json (modelos auxiliares 02, 03 e 04)
# a partir dos mesmos analise/etapa*.md usados pelo gerar_conteudo.py (modelo 01).
# Rodar: python -I -X utf8 gerar_auxiliares.py
# Montar: powershell -NoProfile -ExecutionPolicy Bypass -File ferramenta\montar.ps1 -Content conteudo_02.json
#           -Template "...\02_Template_Mapeamento_Automacao_e_Amostragem_SRE.docx" -Output entrega\02_....docx -Strict
import json, re, os

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)
AN = os.path.join(ROOT, 'analise')
SHA = '16bcfc31bb8e25a67ebcebcfbe1c6b21deb3b8b6'
GH = 'https://github.com/usememos/memos'
OWN = 'https://github.com/LcAllmeida/analise-sre-memos/blob/main'
ALUNO = 'Lucas Ribeiro de Almeida Marques'
PROJ = 'usememos/memos'
DATA = '06/12/2026'
REL01 = 'Relatório Completo (01)'

# ids de figura iguais aos do gerar_conteudo.py
FIG = {
    '01_repositorio': 'f_repo', '02_workflows_pasta': 'f_pasta',
    '08_workflow_release': 'f_wrel', '08_workflow_upgrade-smoke': 'f_wsmoke',
    '08_workflow_backend-tests': 'f_wback', '08_workflow_build-canary-image': 'f_wcanary',
    '03_actions': 'f_actions', '04_releases': 'f_rel', '05_tags': 'f_tags',
    '06_issues': 'f_issues', '07_pulls': 'f_pulls', '13_kanban_sre': 'f_kanban',
    '09_postmortem_issue': 'f_pm_issue', '10_postmortem_pr': 'f_pm_pr',
    '11_postmortem_pr_6572': 'f_pm_pr2', '12_release_26.11.2': 'f_pm_rel',
}
# numeracao final das figuras no relatorio completo (01), conferida no .docx do 01 (legendas "Figura N —")
FIG01 = {'f_repo': 1, 'f_pasta': 2, 'f_wrel': 3, 'f_wsmoke': 4, 'f_wback': 5, 'f_wcanary': 6, 'f_actions': 7,
         'f_rel': 8, 'f_tags': 9, 'f_issues': 10, 'f_pulls': 11, 'f_kanban': 12, 'f_pm_issue': 13,
         'f_pm_issue2': 14, 'f_pm_pr': 15, 'f_pm_pr2': 16, 'f_pm_rel': 17}


# ---------------- funcoes reaproveitadas do gerar_conteudo.py (mesmas transformacoes de texto) ----------------
def fx(t):
    """transformacoes de texto md -> markup do montar.ps1 (identica a gerar_conteudo.fx)"""
    t = t.strip()
    t = re.sub(r'\]\(\.\./(dados/[^)]+)\)', lambda m: '](%s/%s)' % (OWN, m.group(1)), t)
    t = re.sub(r'\]\((amostra\.json|kanban\.html)\)', lambda m: '](%s/analise/%s)' % (OWN, m.group(1)), t)
    t = t.replace('`evidencias/08_workflow_*.png`', 'Figuras {{fig:f_wrel}} a {{fig:f_wcanary}}')
    def rf(m):
        return 'Figura {{fig:%s}}' % FIG[m.group(1)]
    t = re.sub(r'`(?:evidencias/)?(\d\d_[A-Za-z0-9_\-\.]+?)\.png`', lambda m: rf(m) if m.group(1) in FIG else m.group(0), t)
    t = re.sub(r'(`[^`\n]+`)|\*\*(.+?)\*\*', lambda m: m.group(1) or '**%s**' % m.group(2).replace('`', ''), t)
    return t


def ext_figs(t, local):
    """figura que nao existe neste modelo auxiliar -> numero da figura no relatorio completo (01)"""
    return re.sub(r'\{\{fig:([^}]+)\}\}', lambda m: m.group(0) if m.group(1) in local else '%d do %s' % (FIG01[m.group(1)], REL01), t)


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
    res = []; on = False
    for b in bl:
        if b[0] == 'h' and b[2].startswith(start) and not on:
            on = True; continue
        if on and b[0] == 'h' and (end is None or b[2].startswith(end)):
            break
        if on:
            res.append(b)
    return res


def paras_from(blks, target):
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


def tgt_table(n): return {'after_table': n}


def tgt_par(txt): return {'after_paragraph': txt}


def blk_table(blks, n=0):
    return [b for b in blks if b[0] == 'table'][n]


def cell_text(bl):
    out = []
    for b in bl:
        if b[0] == 'p': out.append(fx(b[1]))
        elif b[0] == 'ul': out += ['• ' + fx(x) for x in b[1]]
        elif b[0] == 'ol': out += [fx(x) for x in b[1]]
    return '\n'.join(out)


E2 = blocks(read('etapa2.md')); E3 = blocks(read('etapa3.md'))
E4 = blocks(read('etapa4.md')); E5 = blocks(read('etapa5.md'))


def dump(name, pf, keep_gray, first, fills, layout):
    ops = [o for o in first if o] + fills + layout
    path = os.path.join(BASE, name)
    json.dump({'pf': pf, 'keep_gray': keep_gray, 'ops': ops}, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(name, 'ops:', len(ops))


# ============================== MODELO 02 (Etapas 2 e 3) ==============================
# tabelas do modelo: 1 identificacao, 2 workflows, 3 amostragem, 4 regra dos 50%, 5 kanban; 6 = clone (automacoes fora de workflows)
F, L, LY = [], [], []
LOCAL02 = {'f_kanban'}
x2 = lambda t: ext_figs(t, LOCAL02)
L += [setc(1, 2, 1, ALUNO), setc(1, 2, 2, PROJ), setc(1, 2, 3, GH), setc(1, 2, 4, DATA)]
# 1. workflows (os 8 do 01, mesmas colunas, "O que Executa" e "Toil" separados como no modelo 02)
s21 = sec(E2, '2.1', '2.2')
tabs21 = [b for b in s21 if b[0] == 'table']
assert len(tabs21[0][2]) == 8
L.append(fill(2, [[r[0], x2(fx(r[1])), x2(fx(r[2])), x2(fx(r[3])), x2(fx(r[4]))] for r in tabs21[0][2]]))
ps21 = [b for b in s21 if b[0] == 'p']
F.append(P(tgt_par('1. Mapeamento de Automações'), fx(ps21[0][1])))          # "Workflows do GitHub Actions (todos os 8 do repositório):"
tk2 = tgt_table(2)
F.append(P(tk2, fx(ps21[1][1]), keep_with_next=True))                       # "Automações fora de .github/workflows:"
F.append({'op': 'clone_table', 'from': 2, 'as': 6, 'target': tk2, 'rows': len(tabs21[1][2]) + 1})
L.append({'op': 'repeat_header', 'tables': [6]})
L.append({'op': 'set_col_widths', 'table': 6, 'widths': [22.5, 117.5, 70, 120.6, 140]})   # mesmas larguras da tabela 2
L.append(setc(6, 1, 2, 'Arquivo (Link)'))
L.append(setc(6, 1, 3, 'Evento'))
L.append(fill(6, [[r[0], x2(fx(r[1])), x2(fx(r[2])), x2(fx(r[3])), x2(fx(r[4]))] for r in tabs21[1][2]]))
F.append(P(tk2, x2(fx(ps21[2][1]))))                                        # "Não existem no clone ..."
# 2. ficha de amostragem: 30 itens (o modelo traz 25 linhas)
t31 = blk_table(sec(E3, '3.1', '3.2'))
assert len(t31[2]) == 30
N_PR = sum(1 for r in t31[2] if r[2].strip() == 'PR'); N_ISS = sum(1 for r in t31[2] if r[2].strip().lower() == 'issue')
assert (N_PR, N_ISS) == (23, 7)
F.append({'op': 'replace_text', 'find': '(25 Itens Recentes', 'replace': '(30 Itens Recentes'})
th = tgt_par('2. Ficha de Amostragem Real')
F.append(P(th, 'Amostra sistemática de 30 itens (%d PRs e %d issues) dos 248 criados em 07/10/2026–06/12/2026, classificados pela regra definida antes da classificação (seção 3.0 do %s). Dados estruturados: [analise/amostra.json](%s/analise/amostra.json).' % (N_PR, N_ISS, REL01, OWN)))
s30 = sec(E3, '3.0', '3.1')
F.append({'op': 'insert_paragraphs', 'target': th, 'paragraphs': [{'style': 'bullet', 'text': fx(x)} for x in [b for b in s30 if b[0] == 'ul'][0][1]]})
CHK = {'Ops/Bug (Toil)': '**[X] Ops/Bug (Toil)**   [ ] Eng/Automação', 'Engenharia/Automação': '[ ] Ops/Bug (Toil)   **[X] Eng/Automação**'}
L.append(fill(3, [[r[0], fx(r[1]), r[2], CHK[r[3]], fx(r[5])] for r in t31[2]]))
F.append(P(tgt_table(3), '**Nota sobre o tamanho da ficha.** O modelo traz 25 linhas; a amostra oficial do trabalho tem **30 itens** (o enunciado admite de 20 a 30), por isso a ficha foi estendida para 30 linhas e o título passou de "25 Itens" para "30 Itens". É a mesma amostra, com a mesma classificação, da tabela 3.1 do %s, onde está também a justificativa de cada item.' % REL01))
# 3. regra dos 50%
s32 = sec(E3, '3.2', '3.3')
t32 = [b for b in s32 if b[0] == 'table'][0][2]
ul32 = [b for b in s32 if b[0] == 'ul'][0][1]
ops_pct = ul32[0].split(' = ', 1)[1]      # "(20 ÷ 30) × 100 = **66,67%**"
eng_pct = ul32[1].split(' = ', 1)[1]
lim = ul32[2].split(': ', 1)[1]           # "66,67% > 50% → **limite ultrapassado em 16,67 pontos percentuais**."
L.append(fill(4, [
    [None, None, '%s\n%s' % (fx(t32[0][1]), fx(t32[0][2]))],
    [None, None, '%s\n%s' % (fx(ops_pct), fx(t32[1][2]))],
    [None, None, '%s\n%s' % (fx(eng_pct), fx(t32[2][2]))],
    [None, None, '**Sim**: %s' % fx(lim)],
    [None, None, '%s\n%s' % (fx(t32[3][1]), fx(t32[3][2]))],
    [None, None, '%s\n%s' % (fx(t32[4][1]), fx(t32[4][2]))],
], start=2, trim=False))
tk4 = tgt_table(4)
p32 = [b for b in s32 if b[0] == 'p']
cont = [b for b in p32 if b[1].startswith('Contagem:')][0]
sens = [b for b in p32 if b[1].startswith('**Sensibilidade')][0]
valv = [b for b in p32 if b[1].startswith('**Válvula de Segurança')][0]
ol32 = [b for b in s32 if b[0] == 'ol'][0]
quando = [b for b in p32 if b[1].startswith('Quando a fração')][0]
F.append(paras_from([cont, sens, valv, ol32, quando], tk4))
# 4. kanban (16 cartoes, mesmas colunas e cores do 01)
s33 = sec(E3, '3.3')
pre33 = []
for b in s33:
    if b[0] == 'table': break
    pre33.append(b)
F.append({'op': 'replace_placeholder_paragraph', 'match': 'Legenda sugerida',
          'text': '**Legenda dos cartões:** [OPS] = Ops / Bugs / Suporte (toil), fundo laranja; [ENG] = Engenharia / Automação, fundo verde, as mesmas cores da Figura {{fig:f_kanban}}.'})
F.append(paras_from(pre33, tgt_par('4. Quadro Kanban SRE')))
t33 = [b for b in s33 if b[0] == 'table'][0]
assert len(t33[2]) == 8
L.append(fill(5, [[fx(c) for c in r] for r in t33[2]], start=2))
L.append({'op': 'shade_tags', 'table': 5, 'empty': 'FFFFFF', 'rules': [{'tag': '[OPS]', 'fill': 'FFD8C2', 'color': 'B23A06'}, {'tag': '[ENG]', 'fill': 'CDECCF', 'color': '1F6F30'}]})
tk5 = tgt_table(5)
F.append(P(tk5, fx([b for b in s33 if b[0] == 'p'][-1][1])))               # "Total: 16 cartões ..."
F.append(fig(tk5, '13_kanban_sre', 'Quadro Kanban SRE ilustrativo com 16 cartões da amostra (12 [OPS] e 4 [ENG]), estado real em 06/12/2026.',
             OWN + '/analise/kanban.html', label='analise/kanban.html (repositório do trabalho)', width=13, crop={'x0': 12, 'x1': 1588, 'y0': 10, 'y1': 1170}))
LY.append({'op': 'allow_row_break', 'tables': [2, 3, 4, 5, 6]})
LY.append({'op': 'repeat_header', 'tables': [2, 3, 5]})
LY.append({'op': 'drop_empty_before_breaks'})
dump('conteudo_02.json', {'body': 13, 'h2': 14, 'h3': 13}, ['Mapeamento de Automação (Toil), Amostragem'], F, L, LY)

# ============================== MODELO 03 (Etapa 4) ==============================
# tabelas: 1 identificacao, 2 regra de hierarquia (do professor, mantida), 3 niveis, 4 por que 100%, 5 calculo, 6 faixas, 7 alertas, 8 plantao
F, L, LY = [], [], []
L += [setc(1, 2, 1, ALUNO), setc(1, 2, 2, '%s — %s' % (PROJ, GH)), setc(1, 2, 4, DATA)]
pre = []
for b in E4:
    if b[0] == 'h' and b[2].startswith('4.1'): break
    if b[0] in ('p', 'ul'): pre.append(b)
F.append(paras_from(pre, tgt_table(2)))
s41 = sec(E4, '4.1', '4.2')
tabs41 = [b for b in s41 if b[0] == 'table']
t41 = tabs41[1][2]   # quadro no formato do modelo 03
assert [r[0].split(' ')[0] for r in t41] == ['SLI', 'SLI', 'SLO', 'SLA']
L.append(fill(3, [[None, fx(r[1]), fx(r[2])] for r in t41], start=2, trim=False))
ps41 = [b for b in s41 if b[0] == 'p']
L.append(setc(4, 1, 1, fx(ps41[-1][1])))
s42 = sec(E4, '4.2', '4.3')
t42 = [b for b in s42 if b[0] == 'table']
r42 = t42[0][2]
assert len(r42) == 6
rows5 = [[None, None, fx(r[2])] for r in r42[:4]]
rows5 += [['Projeção de Esgotamento', fx(r42[4][1]), fx(r42[4][2])], ['Saldo após a 1ª Semana', fx(r42[5][1]), fx(r42[5][2])]]
L.append(fill(5, rows5, start=2))
p42 = [b for b in s42 if b[0] == 'p']
F.append(P(tgt_table(5), fx(p42[0][1])))                                    # Interpretação
L.append(fill(6, [[None, fx(r[1])] for r in t42[1][2]], start=2, trim=False))
s43 = sec(E4, '4.3')
p43 = [b for b in s43 if b[0] == 'p']
F.append(P(tgt_par('3. Matriz de Alertas'), fx(p43[0][1])))
t43 = [b for b in s43 if b[0] == 'table'][0][2]
assert len(t43) == 6
L.append(fill(7, [[r[0], fx(r[1]), fx(r[2]).replace('**', ''), fx(r[3])] for r in t43], start=2))
L.append(setc(8, 1, 1, fx(p43[1][1])))
LY.append({'op': 'allow_row_break', 'tables': [3, 4, 5, 6, 7, 8]})
LY.append({'op': 'repeat_header', 'tables': [3, 5, 7]})
# a quebra de pagina fixa do modelo antes da secao 3 deixava 3 linhas do quadro de plantao sozinhas numa 5a pagina
LY.append({'op': 'page_break_before', 'match': '3. Matriz de Alertas', 'value': False})
LY.append({'op': 'drop_empty_before_breaks'})
dump('conteudo_03.json', {'body': 13, 'h2': 14, 'h3': 13}, ['Contrato de Confiabilidade em Produ'], F, L, LY)

# ============================== MODELO 04 (Etapa 5) ==============================
# tabelas: 1 principio blameless (do professor, mantida), 2 identificacao, 3 resumo, 4 impacto, 5 cronologia, 6 causa raiz, 7 acoes, 8 licoes
F, L, LY = [], [], []
LOCAL04 = {'f_pm_issue', 'f_pm_issue2', 'f_pm_pr', 'f_pm_pr2', 'f_pm_rel'}
p5 = [b for b in E5 if b[0] == 'p'][0][1]
_p5 = re.sub(r'Prints: Figura \{\{fig:f_pm_issue\}\},.*$', 'Prints: Figuras {{fig:f_pm_issue}} a {{fig:f_pm_rel}}.', fx(p5))
assert 'Figuras {{fig:f_pm_issue}} a' in _p5
F.append(P(tgt_par('Identificação do Incidente Real'), _p5))
tid = [b for b in sec(E5, 'Identificação', '1.') if b[0] == 'table'][0][2]
d = {r[0]: r[1] for r in tid}
def val(prefix):
    for k, v in d.items():
        if k.startswith(prefix): return fx(v)
    raise KeyError(prefix)
L += [setc(2, 2, 2, ALUNO), setc(2, 3, 2, '%s — %s' % (PROJ, GH)), setc(2, 4, 2, val('Issue / incidente')),
      setc(2, 5, 2, val('Link direto').replace(' · ', '\n')), setc(2, 6, 2, val('Data/hora de abertura')),
      setc(2, 7, 2, val('Data/hora de fechamento')), setc(2, 8, 2, val('MTTR')), setc(2, 9, 2, val('Severidade'))]
def sblocks(n, nxt):
    return sec(E5, '%d.' % n, '%d.' % nxt if nxt else None)
s1 = sblocks(1, 2); s2 = sblocks(2, 3); s3 = sblocks(3, 4); s4 = sblocks(4, 5); s5 = sblocks(5, 6); s6 = sblocks(6, None)
L.append(setc(3, 1, 1, cell_text(s1)))
L.append(setc(4, 1, 1, cell_text(s2)))
t3 = [b for b in s3 if b[0] == 'table'][0][2]
assert len(t3) == 11
L.append(fill(5, [[fx(c) for c in r] for r in t3]))
L.append(setc(5, 1, 1, 'Data / Hora (BRT)'))
L.append(setc(6, 1, 1, cell_text(s4)))
t5 = [b for b in s5 if b[0] == 'table'][0][2]
assert len(t5) == 4
L.append(fill(7, [[fx(c) for c in r] for r in t5]))
t6 = [b for b in s6 if b[0] == 'table'][0][2]
L.append(fill(8, [[fx(c) for c in r] for r in t6]))
tk8 = tgt_table(8)
F.append(P(tk8, 'Evidências do Incidente (Capturas de Tela)', 'h2', page_break_before=True, keep_with_next=True))
F.append(fig(tk8, '09_postmortem_issue', 'Issue #6603: título, descrição do defeito, passos para reproduzir e logs (parte superior da página).',
             GH + '/issues/6603', label='github.com/usememos/memos/issues/6603', width=16, crop={'x0': 95, 'x1': 1030, 'y0': 170, 'y1': 1600}, maxh=19, fid='f_pm_issue'))
F.append(fig(tk8, '09_postmortem_issue', 'Issue #6603: comentário do mantenedor confirmando a correção na 26.11.2 e fechamento da issue em 22/11/2026.',
             GH + '/issues/6603', label='github.com/usememos/memos/issues/6603', width=14, crop={'x0': 95, 'x1': 1030, 'y0': 2755, 'y1': 2995}, fid='f_pm_issue2'))
F.append(fig(tk8, '10_postmortem_pr', 'PR #6571: correção de uma linha que remove a coluna `IS_VISIBLE` da migração (aberto em 16/11/2026).',
             GH + '/pull/6571', label='github.com/usememos/memos/pull/6571', width=16, crop={'x0': 95, 'x1': 1340, 'y0': 180}))
F.append(fig(tk8, '11_postmortem_pr_6572', 'PR #6572: migração vira `CREATE INDEX` simples e MariaDB 11.4.13 entra no CI (store e Upgrade Smoke).',
             GH + '/pull/6572', label='github.com/usememos/memos/pull/6572', width=14.5, crop={'x0': 100, 'x1': 1345, 'y0': 190, 'y1': 965}))
F.append(fig(tk8, '12_release_26.11.2', 'Release 26.11.2, que contém a correção do #6603 (publicada em 22/11/2026).',
             GH + '/releases/tag/26.11.2', label='github.com/usememos/memos/releases/tag/26.11.2', width=14, crop={'x0': 100, 'x1': 1340, 'y0': 190, 'y1': 1190}))
LY.append({'op': 'allow_row_break', 'tables': [2, 4, 5, 6, 7, 8]})   # 3 (resumo, 1 celula curta) nao quebra: evita linha orfa no pe da pagina
LY.append({'op': 'repeat_header', 'tables': [5, 7, 8]})
LY.append({'op': 'drop_empty_before_breaks'})
dump('conteudo_04.json', {'body': 8, 'h2': 9, 'h3': 8}, ['Template Oficial'], F, L, LY)

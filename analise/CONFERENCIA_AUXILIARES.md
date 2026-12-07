# Conferência dos modelos auxiliares 02, 03 e 04

Data: 07/12/2026. Entregáveis em `relatorio\entrega\`; PDFs de conferência (não entregáveis) em `relatorio\entrega\conferencia\`.

| Doc | Arquivo | Páginas | Montagem |
|---|---|---|---|
| 01 | 01_Relatorio_Completo_Trabalho_N3_Lucas_Ribeiro.docx | 28 | cópia byte a byte do `relatorio\Relatorio_N3_memos_Lucas_Ribeiro.docx` (md5 igual) |
| 02 | 02_Mapeamento_Automacao_e_Amostragem_SRE_Lucas_Ribeiro.docx | 7 | 30 ops, 0 erro, `-Strict` sem placeholder, 1 figura |
| 03 | 03_Contrato_SLI_SLO_SLA_e_Plantao_Lucas_Ribeiro.docx | 4 | 16 ops, 0 erro, `-Strict` sem placeholder |
| 04 | 04_Postmortem_Blameless_Lucas_Ribeiro.docx | 7 | 25 ops, 0 erro, `-Strict` sem placeholder, 5 figuras |

Gerador: `relatorio\gerar_auxiliares.py` (mesmas funções `fx`/`blocks`/`sec` do `gerar_conteudo.py`) → `conteudo_02/03/04.json` → `ferramenta\montar.ps1 -Template <modelo> -Strict`.

## Ferramenta (montar.ps1)
- Novo `-Template` (alias de `-Model`; o padrão continua sendo o modelo 01). O JSON pode informar `pf` (índices dos parágrafos-modelo; 8/9/30 eram fixos do 01) e `keep_gray` (subtítulos cinza legítimos de cada modelo). Nova operação `replace_text`, que troca texto mantendo a formatação.
- Regressão: o 01 regenerado com o script alterado deu texto idêntico e XML idêntico, salvo IDs aleatórios do Word, com 28 páginas. O 01 oficial não foi tocado.
- O Word já era encerrado só pelo PID que o script abriu (diferença da lista de processos antes e depois); nenhum WINWORD ficou aberto.

## Decisões
1. **Título "25 Itens" → "30 Itens"** (02): a amostra oficial tem 30 itens (o enunciado aceita de 20 a 30). A ficha foi estendida para 30 linhas e há uma nota abaixo da tabela que registra a mudança.
2. Classificação no 02: `[X]` na opção do modelo ("Ops/Bug (Toil)" ou "Eng/Automação", rótulo do professor), equivalente a "Ops/Bug (Toil)" ou "Engenharia/Automação" no 01. A justificativa por item fica na tabela 3.1 do 01, que a nota do 02 cita.
3. No 02, "O que Executa" e "Toil Substituído" ficaram em colunas separadas, como no modelo. Foram incluídos os 8 workflows e as 4 automações fora de workflows (tabela clonada), iguais ao 01. As referências "Print: Figura N" apontam para as figuras do 01 ("Figura 5 do Relatório Completo (01)").
4. Kanban (02): 16 cartões, 4 colunas, [OPS] em laranja (FFD8C2/B23A06) e [ENG] em verde (CDECCF/1F6F30), como no 01. A linha cinza "Legenda sugerida" foi trocada pela legenda real. A Figura 1 (13_kanban_sre.png) ocupa a p.7.
5. 03: a quebra de página fixa do modelo antes da seção 3 foi removida, porque deixava 3 linhas do quadro de plantão sozinhas numa 5ª página. As fórmulas de referência do professor foram mantidas, com duas linhas extras como no 01 (Projeção de Esgotamento; Saldo após a 1ª Semana). A faixa de 100% traz o texto completo do freeze, o mesmo da linha "Política de Release Freeze" do 01.
6. 04: cabeçalho "Data / Hora (BRT)", como no 01. A tabela do Resumo não quebra entre páginas, para evitar uma linha órfã. As figuras (issue: topo e fechamento; PRs #6571 e #6572 recortados; release 26.11.2) ficam numa seção "Evidências do Incidente (Capturas de Tela)".
7. Foram mantidas as caixas conceituais do professor ("Regra de Hierarquia SRE" no 03 e "Princípio da Cultura Blameless" no 04), os subtítulos, as fórmulas de referência e a "Janela de Medição" de 30 dias. Saíram só os placeholders cinza entre colchetes e a linha "Legenda sugerida".
8. Identificação: nome sem RA nem turma; usememos/memos com link; 06/12/2026.

## Verificação visual (pdf2png, todas as páginas vistas)
02 (7 p.), 03 (4 p.) e 04 (7 p.): nenhum placeholder ou colchete cinza, nenhum campo vazio, cabeçalho, rodapé, cores e zebra do modelo mantidos, nada cortado, sem página em branco e figuras legíveis. Há meia página livre na p.4 do 02 por causa da quebra do modelo antes da seção 3, que foi mantida.

## Comparação cruzada automática (texto extraído dos 4 .docx)
238 verificações OK, 0 divergências reais:
- números: 248; 23 PRs/7 issues; 20 ÷ 30 e 10 ÷ 30; 66,67%; 33,33%; 16,67 p.p.; Cenário 2: Sobrecarga de Ops (01 = 02); 99,9%; 99,5%; 0,1%; 43,2 min; 17,28 min; 1,714 ≈ 1,71x; 17,5 dias; 25,92 min; 216 min; 12 h ÷ 2 = 6 h; fadiga de alertas; burnout; os 3 rótulos de alerta; Release Freeze (01 = 03); 19 h 08 min 56 s ≈ 19,15 h; abertura 22/11/2026 03:05 BRT (06:05:09Z); fechamento 22:14 BRT (01:14:05Z); 3 h 17 min 13 s; 6 d 8 h 9 min 57 s; Sev-2 (Alto); link da #6603; 221,87 min; 99,486% (01 = 04);
- textos: os 30 títulos de itens (01 = 02) e as 30 classificações (01 = X no 02); os 16 cartões (01 = 02); os 6 eventos de alerta (01 = 03); as 4 ações com Tipo, Responsável e Prioridade (01 = 04); as 11 datas da cronologia (01 = 04).
- Alertas do verificador analisados e descartados (falsos positivos): `**` são globs (`store/migration/**`), presentes também no 01; "25 Itens" aparece só na nota da decisão 1 (o título diz 30); o alerta nº 2 confere (o checador tinha retirado o `*` de `/api/*`).

Nenhum commit feito.

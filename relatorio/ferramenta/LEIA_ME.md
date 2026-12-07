# Ferramenta de montagem do relatório

Arquivos: `montar.ps1` (montador), `FORMATO_CONTEUDO.md` (formato do JSON e operações), `MAPA_MODELO.md` (estrutura do modelo do professor e onde entram as figuras), `conteudo_teste.json` + `teste.docx/.pdf/.log` (teste com conteúdo fictício "TESTE"), `pdf2png.ps1` (renderiza um PDF em PNGs para conferência visual).

## Como rodar
```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File montar.ps1 -Content conteudo.json -Output ..\Relatorio_Final.docx [-NoPdf] [-Strict] [-Model <caminho do modelo>]
```
- Copia o modelo para `-Output` (o original do professor nunca é aberto para escrita), abre a cópia no Word (invisível), executa as operações, atualiza campos, salva o `.docx`, exporta o `.pdf` (mesmo nome) e grava um `.log` ao lado. Fecha o Word sempre (try/finally; se ficar processo remanescente que o próprio script iniciou, ele é encerrado; processos de Word do usuário não são tocados).
- Sem `-Output`, usa o nome do JSON na pasta do JSON.
- Código de saída: 0 ok, 1 houve erro em alguma operação, 2 (`-Strict`) sobraram placeholders.
- Tempo: ~30 a 60 s. Não deixe o arquivo de saída aberto no Word (o script não consegue sobrescrever).
- Conferência visual: `powershell -File pdf2png.ps1 -Pdf x.pdf -OutDir pasta` gera `p01.png`... (usa Windows.Data.Pdf; não precisa de poppler).

## Armadilhas e lições
1. **Script em ASCII.** PowerShell 5.1 lê .ps1 sem BOM como ANSI; por isso `montar.ps1` não tem acentos (caracteres especiais usam `[char]`). O JSON é lido com `[IO.File]::ReadAllText(..., UTF8)`. O console do Windows mostra os acentos do log trocados, mas o arquivo `.log` (UTF-8 com BOM) e o documento ficam corretos.
2. **Cores do COM são BGR.** `Font.Color` do Word devolve 0xBBGGRR; o verde 006432 aparece como `326400`. O cinza de placeholder (666666) e o corpo (222222) são simétricos.
3. **Placeholders do modelo são cinza itálico**, e há os que NÃO são cinza: tabela 9 (Kanban, `[ENG] #___`) e a célula de "Turma/Semestre" da tabela 2 (texto em 222222 com colchetes). Sobrescreva todos; o aviso final detecta cinza itálico e `___`.
4. **Instruções cinza sem colchetes** abaixo de 2.1, 3.1 e 3.3 são parágrafos comuns: apague ou substitua.
5. **Quebras de página manuais** do modelo (parágrafo com Chr(12) antes de cada etapa) geram uma página em branco assim que a página anterior enche; o script as troca por "quebra antes" no título e apaga espaçadores vazios. O modelo também força quebra antes de 1.2, 2.2 e 3.1... resulta em páginas semivazias: use `page_break_before` com `value:false` se quiser compactar.
6. **Offsets de intervalo mudam ao inserir hyperlinks** (campos têm código oculto): os links são aplicados de trás para frente.
7. `Range.InsertParagraphAfter` num objeto `Paragraph` não expande o intervalo; é preciso usar um `Range`. Em célula, o último parágrafo inclui a marca de fim de célula: o script insere via `Range(End-1)`.
8. **Linhas de tabela do modelo não quebram entre páginas** (`AllowBreakAcrossPages=false`): uma célula muito longa vira um buraco branco antes dela. Mantenha células curtas ou ponha o texto longo em parágrafos depois da tabela.
9. Linhas novas (`Rows.Add`) herdam a formatação da última, mas a zebra não alterna: o script copia o sombreado da linha i-2.
10. Prints altos (1440 x 1800 a 4300 px): sem recorte ficam ilegíveis ou empurram a página; use `width_cm` 11 a 12 para 1800 px e `crop` para os mais altos. Imagem em parágrafo com altura de linha "exata" é cortada: o script usa espaçamento simples nos parágrafos de imagem.
11. Número de figura é resolvido no fim (`{{FIGCAP:id}}` e `{{fig:id}}`), portanto a ordem das operações no JSON não precisa seguir a do documento.
12. Cabeçalho do modelo diz "Modelo Completo de Entrega": troque com `replace_header`.
13. Não faça commit de `_dump.docx`, `teste.*` e logs.

## Fase 2
`relatorio/gerar_conteudo.py` converte analise/etapa*.md em `relatorio/conteudo.json`; depois rode montar.ps1 com -Strict. Markup extra: `codigo` (Consolas), *italico*, ==destaque amarelo==.

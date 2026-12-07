# Formato do arquivo de conteúdo (JSON, UTF-8)

```json
{
  "ops": [
    { "op": "delete_instruction_box" },
    { "op": "set_cell", "table": 2, "row": 2, "col": 2, "text": "Lucas ... — [RA]" }
  ]
}
```
Um único objeto com a lista `ops`, executada **na ordem**. Salve em UTF-8 (com ou sem BOM). Um erro numa operação é registrado no log (`ERRO op #n`) e o script segue; ao final o código de saída é 1 se houve erro.
Caminhos de imagem relativos são resolvidos a partir da pasta do JSON.

## Markup de texto (vale em `text`, em células, parágrafos e legendas)
- `**negrito**`
- `[rótulo](https://url)` -> hyperlink clicável com texto "rótulo"
- URL solta (`https://...`) -> vira hyperlink com a própria URL (pontuação final `.,;:!?` fica fora do link)
- `\n` dentro do texto = novo parágrafo (em célula, parágrafo dentro da mesma célula)
- `{{fig:ID}}` -> número da figura de id ID (ex.: `Figura {{fig:releases}}`). A numeração é automática, na ordem do documento, e a legenda é `Figura N — legenda. Fonte: ...`.
- Colchetes comuns são mantidos (ex.: `[OPS] #6603`); só `[texto](url)` vira link.
Texto preenchido sai em cor `222222`, sem itálico (os cinzas `666666` do modelo são sempre substituídos). Rótulos da 1ª coluna (verde) mantêm a cor.

## Operações

### Tabelas (numeração do Word, 1 a 15; ver MAPA_MODELO.md)
| op | campos | efeito |
|---|---|---|
| `set_cell` | `table, row, col, text` | substitui TODO o conteúdo da célula (inclui parágrafos vazios reservados) |
| `fill_rows` | `table, start_row` (padrão 2), `rows` (lista de listas de textos), `trim` (bool) | preenche linha a linha; cria linhas novas se faltar (copia formatação e zebra da última); `trim:true` apaga linhas sobrando do modelo (ex.: a linha "..."); `null` num valor = pula a célula |
| `ensure_rows` | `table, total` | garante pelo menos `total` linhas (cabeçalho incluso) |
| `delete_rows` | `table, from, to` | apaga linhas |
| `add_column` | `table, after_col, header, widths` (opcional) | insere coluna depois de `after_col` (0 = antes da primeira), com cabeçalho; as células novas ficam vazias; `widths` = larguras em pt de TODAS as colunas (somar ~471) |
| `set_col_widths` | `table, widths` | ajusta larguras das colunas (pt) |
| `clone_table` | `from, as, target, rows` (opcional) | copia a formatação e conteúdo da tabela `from` para o `target`, registrada como tabela `as` (use 16, 17, ...); depois use `set_cell`/`fill_rows` com `table: <as>`; `rows` = nº de linhas (cabeçalho incluso) |
| `shade_tags` | `table, empty, rules:[{tag, fill, color}]` | sombreia as células (linha 2 em diante) cujo texto começa com `tag` (fundo `fill`; a etiqueta fica em negrito na cor `color`); células vazias recebem `empty` (ex.: cartões [OPS]/[ENG] do Kanban) |
| `tight_after_table` | `tables:[n]`, `delete_before_break?` | reduz a 4 pt o parágrafo vazio logo após a tabela; com `delete_before_break:true`, apaga-o se o próximo parágrafo tiver quebra de página antes (evita página em branco) |
| `drop_empty_before_breaks` | — | trata todo parágrafo vazio fora de tabela que precede um título com quebra de página (apaga, ou reduz a 1 pt se vier logo após tabela) |

Automático: parágrafo de texto logo após uma tabela recebe 8 pt de espaço antes; `repeat_header` também mantém a 1ª linha junto da seguinte (evita cabeçalho órfão).

### Parágrafos
| op | campos | efeito |
|---|---|---|
| `replace_placeholder_paragraph` | `match, text, occurrence?, size?` | acha o parágrafo FORA de tabela que contém `match` (busca sem diferenciar maiúsculas) e troca o texto (cor corpo, 10,5 pt). `text` vazio = apaga o parágrafo |
| `delete_paragraph` | `match, occurrence?` | apaga o parágrafo |
| `insert_paragraphs` | `target, paragraphs:[...]` | cada item é string ou `{text, style, bold, italic, size, color, align, page_break_before, keep_with_next}`; `style`: `body` (padrão), `h2` (título de etapa), `h3` (subtítulo), `bullet`, `note` (itálico 9,5), `caption`; `align`: left/center/right/justify; `color`: `RRGGBB` |
| `page_break_before` | `match, value?` | força (ou, com `"value": false`, remove) quebra de página antes do parágrafo |
| `delete_instruction_box` | — | remove a caixa "Instruções de Uso deste Modelo" (tabela 1) |
| `replace_header` | `find, replace` | troca texto no cabeçalho/rodapé |

### Imagens
```json
{ "op": "insert_image",
  "target": { "after_table": 5 },
  "path": "../../evidencias/03_actions.png",
  "width_cm": 12,
  "max_height_cm": 17,
  "id": "actions",
  "caption": "Aba Actions com execuções recentes (06/12/2026).",
  "source": "https://github.com/usememos/memos/actions",
  "source_label": "github.com/usememos/memos/actions",
  "alt": "texto alternativo",
  "crop": { "y0": 0, "y1": 1500 } }
```
- `width_cm` (padrão 14; máx. 16 no corpo, 15,4 em célula); `max_height_cm` (padrão 19) reduz a imagem se ficar alta demais.
- `crop`: recorte em pixels da imagem original (`x0,x1,y0,y1`, todos opcionais); use para dividir prints altos (4300 px) em blocos.
- A legenda sai centralizada: **Figura N** — caption. Fonte: source. Sem `caption` não há legenda.

## Alvos (`target`)
- `{"after_table": N}` -> logo depois da tabela N (antes do parágrafo vazio que o modelo deixa).
- `{"after_paragraph": "texto", "occurrence": 1}` -> depois do 1º parágrafo fora de tabela que contém o texto (use títulos do modelo, ex. `"3.2 Cálculo da Regra"`). A busca vê também o texto já inserido por operações anteriores.
- `{"cell": [tabela, linha, coluna]}` -> no fim da célula.
Várias operações sobre o MESMO alvo (mesmo JSON) são encadeadas na ordem em que aparecem (a 2ª entra depois da 1ª).

## Limpeza automática
- Quebras de página manuais do modelo viram "quebra antes" no título seguinte; parágrafos vazios espaçadores antes delas são removidos (evita página em branco).
- Ao final o script lista no log (`AVISO: N placeholder(s)`) todo texto cinza itálico ou com `___` que sobrou. Com `-Strict`, sai com código 2 se restar algum.
- Campos (Página X de Y) são atualizados; o PDF é gerado a partir do mesmo documento.

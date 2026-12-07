<#
.SYNOPSIS
  Monta o relatorio a partir do modelo do professor + um JSON de conteudo.
  Uso:  powershell -NoProfile -ExecutionPolicy Bypass -File montar.ps1 -Content conteudo.json [-Output saida.docx] [-Template modelo.docx] [-NoPdf] [-Strict]
  -Template (alias de -Model): modelo de origem; padrao = modelo 01. Para outros modelos, o JSON pode trazer "pf" e "keep_gray" (ver FORMATO_CONTEUDO.md).
  Formato do JSON: ver FORMATO_CONTEUDO.md. Este arquivo e' ASCII de proposito (PowerShell 5.1).
#>
param(
  [Parameter(Mandatory=$true)][string]$Content,
  [string]$Output = '',
  [Alias('Template')][string]$Model = 'C:\Users\Lucas Ribeiro\Downloads\Trabalho Sergio\01_Modelo_Relatorio_Completo_Trabalho_N3.docx',
  [switch]$NoPdf,
  [switch]$Strict
)
$ErrorActionPreference = 'Stop'
$Content = (Resolve-Path -LiteralPath $Content).Path
$contentDir = Split-Path -Parent $Content
if (-not $Output) { $Output = Join-Path $contentDir ([IO.Path]::GetFileNameWithoutExtension($Content) + '.docx') }
$Output = [IO.Path]::GetFullPath($Output)
$pdfPath = [IO.Path]::ChangeExtension($Output, '.pdf')
$logPath = [IO.Path]::ChangeExtension($Output, '.log')
$script:log = New-Object System.Collections.Generic.List[string]
function Log([string]$m) { $line = ('[{0}] {1}' -f (Get-Date -Format 'HH:mm:ss'), $m); Write-Host $line; $script:log.Add($line) }

$GRAY = 0x666666; $BODY = 0x222222
$EMDASH = [string][char]0x2014; $BULLET = [string][char]0x2022
$script:errors = 0
$script:cursor = @{}      # key do alvo -> ultimo paragrafo inserido (para manter a ordem)
$script:imgCount = 0

function Hex2Bgr([string]$h) { $h = $h.TrimStart('#'); $r=[Convert]::ToInt32($h.Substring(0,2),16); $g=[Convert]::ToInt32($h.Substring(2,2),16); $b=[Convert]::ToInt32($h.Substring(4,2),16); return ($r + 256*$g + 65536*$b) }

# ---------- markup: **negrito**, [rotulo](url), URL solta ----------
function Parse-Markup([string]$s) {
  if ($null -eq $s) { $s = '' }
  $s = $s -replace "\r?\n", "`r"
  $rx = [regex]'(?<c>`[^`\r\n]+`)|\*\*(?<b>.+?)\*\*|==(?<h>.+?)==|\[(?<lt>[^\]]+)\]\((?<lu>https?://[^)\s]+)\)|(?<u>https?://[^\s<>"'')\]]+)|(?<![\*\w])\*(?<i>[^*\r\n]+?)\*(?![\*\w])'
  $sb = New-Object System.Text.StringBuilder
  $bold = New-Object System.Collections.ArrayList
  $links = New-Object System.Collections.ArrayList
  $ital = New-Object System.Collections.ArrayList
  $code = New-Object System.Collections.ArrayList
  $hl = New-Object System.Collections.ArrayList
  $pos = 0
  foreach ($m in $rx.Matches($s)) {
    [void]$sb.Append($s.Substring($pos, $m.Index - $pos))
    $start = $sb.Length
    if ($m.Groups['c'].Success) {
      $v = $m.Groups['c'].Value; $v = $v.Substring(1, $v.Length - 2)
      [void]$sb.Append($v); [void]$code.Add(@($start, $v.Length))
    } elseif ($m.Groups['b'].Success) {
      [void]$sb.Append($m.Groups['b'].Value); [void]$bold.Add(@($start, $m.Groups['b'].Value.Length))
    } elseif ($m.Groups['h'].Success) {
      [void]$sb.Append($m.Groups['h'].Value); [void]$hl.Add(@($start, $m.Groups['h'].Value.Length))
    } elseif ($m.Groups['i'].Success) {
      [void]$sb.Append($m.Groups['i'].Value); [void]$ital.Add(@($start, $m.Groups['i'].Value.Length))
    } elseif ($m.Groups['lt'].Success) {
      $lt = $m.Groups['lt'].Value.Replace('`', ''); [void]$sb.Append($lt); [void]$links.Add(@($start, $lt.Length, $m.Groups['lu'].Value))
    } else {
      $u = $m.Groups['u'].Value; $trail = ''
      while ($u.Length -gt 0 -and '.,;:!?'.Contains($u.Substring($u.Length-1))) { $trail = $u.Substring($u.Length-1) + $trail; $u = $u.Substring(0, $u.Length-1) }
      [void]$sb.Append($u); [void]$links.Add(@($start, $u.Length, $u)); [void]$sb.Append($trail)
    }
    $pos = $m.Index + $m.Length
  }
  [void]$sb.Append($s.Substring($pos))
  return @{ Text = $sb.ToString(); Bold = $bold; Links = $links; Italic = $ital; Code = $code; Hl = $hl }
}

# aplica negrito e hyperlinks sobre texto ja inserido a partir de $start
function Apply-Spans($doc, [int]$start, $parsed) {
  foreach ($b in $parsed.Bold) { $doc.Range($start + $b[0], $start + $b[0] + $b[1]).Font.Bold = 1 }
  foreach ($b in $parsed.Italic) { $doc.Range($start + $b[0], $start + $b[0] + $b[1]).Font.Italic = 1 }
  foreach ($b in $parsed.Hl) { $doc.Range($start + $b[0], $start + $b[0] + $b[1]).HighlightColorIndex = 7 }
  foreach ($b in $parsed.Code) { $cr = $doc.Range($start + $b[0], $start + $b[0] + $b[1]); $sz = $cr.Font.Size; $cr.Font.Name = 'Consolas'; if ($sz -gt 8 -and $sz -lt 50) { $cr.Font.Size = [single]($sz - 1) } }
  for ($i = $parsed.Links.Count - 1; $i -ge 0; $i--) {   # de tras p/ frente (campos mudam offsets)
    $l = $parsed.Links[$i]
    $r = $doc.Range($start + $l[0], $start + $l[0] + $l[1])
    [void]$doc.Hyperlinks.Add($r, $l[2])
  }
}

function Find-BodyPara($doc, [string]$match, [int]$occ = 1, [bool]$inTable = $false) {
  if ($match.Length -gt 200) { $match = $match.Substring(0, 200) }
  $r = $doc.Content; $n = 0
  while ($true) {
    $f = $r.Find; $f.ClearFormatting()
    $ok = $f.Execute($match, $false, $false, $false, $false, $false, $true, 0)
    if (-not $ok) { break }
    $isT = [bool]$r.Information(12)
    if ($isT -eq $inTable) { $n++; if ($n -eq $occ) { return $r.Paragraphs.Item(1) } }
    $e = $r.End; $r = $doc.Range($e, $doc.Content.End)
  }
  throw "Paragrafo nao encontrado: '$match' (ocorrencia $occ)"
}

# ---------- estilos de paragrafo ----------
function Style-Spec([string]$name) {
  switch ($name) {
    'h2'      { return @{ pf='h2'; size=13;  color=0x326400; bold=1; italic=0; align=0 } }
    'h3'      { return @{ pf='h3'; size=11;  color=0x254B00; bold=1; italic=0; align=0 } }
    'caption' { return @{ pf='body'; size=9; color=0x444444; bold=0; italic=0; align=1 } }
    'note'    { return @{ pf='body'; size=9.5; color=0x444444; bold=0; italic=1; align=0 } }
    'num'     { return @{ pf='body'; size=10.5; color=$BODY; bold=0; italic=0; align=0; hang=$true } }
    'bullet'  { return @{ pf='body'; size=10.5; color=$BODY; bold=0; italic=0; align=0; bullet=$true } }
    default   { return @{ pf='body'; size=10.5; color=$BODY; bold=0; italic=0; align=0 } }
  }
}


# cria paragrafo vazio logo apos o paragrafo que contem $prev, sem usar InsertParagraphAfter (que cai dentro de tabela seguinte)
function New-ParaAfterPara($doc, $prev) {
  $pp = $doc.Range($prev.Start, $prev.Start).Paragraphs.Item(1).Range
  $e = $pp.End - 1
  $doc.Range($e, $e).InsertAfter("`r")
  return $doc.Range($e + 1, $e + 1).Paragraphs.Item(1).Range
}

# cria um paragrafo novo vazio segundo o alvo; devolve @{Range=<paragrafo>; InCell=bool}
function New-ParaAtTarget($doc, $tables, $t, [string]$key) {
  if ($t.cell) {
    $c = $tables[[int]$t.cell[0]].Cell([int]$t.cell[1], [int]$t.cell[2])
    $r = $c.Range
    if ($script:cursor.ContainsKey($key) -or $r.Text.Length -gt 1) {
      $r2 = $doc.Range($r.End - 1, $r.End - 1); $r2.InsertAfter("`r")
      return @{ Range = $c.Range.Paragraphs.Last.Range; InCell = $true }
    }
    $script:cursor[$key] = $true
    return @{ Range = $c.Range.Paragraphs.Last.Range; InCell = $true }
  }
  if ($t.after_table) {
    if ($script:cursor.ContainsKey($key)) { $prev = $script:cursor[$key]; $prev.InsertParagraphAfter(); $np = $prev.Paragraphs.Last.Range }
    else {
      $tr = $tables[[int]$t.after_table].Range; $tr.Collapse(0)
      $p = $tr.Paragraphs.Item(1).Range; $p.InsertParagraphBefore(); $np = $p.Paragraphs.Item(1).Range
    }
    $script:cursor[$key] = $np
    return @{ Range = $np; InCell = $false }
  }
  if ($t.after_paragraph) {
    $occ = 1; if ($t.occurrence) { $occ = [int]$t.occurrence }
    if ($script:cursor.ContainsKey($key)) { $prev = $script:cursor[$key] }
    else { $prev = (Find-BodyPara $doc ([string]$t.after_paragraph) $occ).Range }
    $np = New-ParaAfterPara $doc $prev
    $script:cursor[$key] = $np
    return @{ Range = $np; InCell = $false }
  }
  throw "alvo invalido (use cell, after_table ou after_paragraph)"
}

function Write-ParaText($doc, $paraRange, [string]$text, $spec, [bool]$inCell, $item) {
  $parsed = Parse-Markup $text
  if ($spec.bullet) { $parsed = Parse-Markup ($BULLET + '  ' + $text) }
  $s = $paraRange.Start
  $r = $doc.Range($s, $s)
  if ($parsed.Text.Length -gt 0) { $r.InsertAfter($parsed.Text) }
  $full = $doc.Range($s, $s + $parsed.Text.Length)
  if (-not $inCell) {
    $pr = $doc.Range($s, $s + $parsed.Text.Length + 0).Paragraphs.Item(1)
    $pf = $script:PF[$spec.pf]; if ($pf) { $pr.Format = $pf }
    $pr.Format.Alignment = $spec.align
    $pr.Format.PageBreakBefore = 0
    $pr.Format.LeftIndent = 0; $pr.Format.FirstLineIndent = 0
    if ($spec.bullet) { $pr.Format.LeftIndent = 14; $pr.Format.FirstLineIndent = -10 }
    if ($spec.hang) { $pr.Format.LeftIndent = 16; $pr.Format.FirstLineIndent = -14 }
    # paragrafo logo abaixo de uma tabela: garante respiro (o estilo do modelo tem SpaceBefore 0)
    $pv = $pr.Previous(1)
    if ($pv -and [bool]$pv.Range.Information(12) -and $pr.Format.SpaceBefore -lt 8) { $pr.Format.SpaceBefore = 8 }
    $fr = $pr.Range
    $fr.Font.Size = [single]$spec.size; $fr.Font.Color = $spec.color; $fr.Font.Bold = $spec.bold; $fr.Font.Italic = $spec.italic
  } else {
    $pr = $paraRange.Paragraphs.Item(1)
    $csz = $paraRange.Cells.Item(1).Range.Paragraphs.Item(1).Range.Font.Size
    if ($csz -gt 50 -or $csz -lt 6) { $csz = 9.5 }
    $full.Font.Size = [single]$csz; $full.Font.Color = $BODY; $full.Font.Italic = 0
    if ($full.Font.Color -eq $GRAY) { $full.Font.Color = $BODY; $full.Font.Italic = 0 }
    $full.Font.Bold = 0
  }
  if ($item) {
    $tr = $doc.Range($s, $s + $parsed.Text.Length)
    if ($null -ne $item.bold)   { $tr.Font.Bold = [int]([bool]$item.bold) * -1 }
    if ($null -ne $item.italic) { $tr.Font.Italic = [int]([bool]$item.italic) * -1 }
    if ($item.size)  { $tr.Font.Size = [single]$item.size }
    if ($item.color) { $tr.Font.Color = (Hex2Bgr ([string]$item.color)) }
    if ($item.align) { $pr.Format.Alignment = @{left=0;center=1;right=2;justify=3}[[string]$item.align] }
    if ($item.page_break_before) { $pr.Format.PageBreakBefore = -1 }
    if ($item.keep_with_next) { $pr.Format.KeepWithNext = -1 }
  }
  Apply-Spans $doc $s $parsed
}

# ---------- operacoes ----------
function Op-SetCell($doc, $tables, $tIdx, $row, $col, [string]$text) {
  $c = $tables[[int]$tIdx].Cell([int]$row, [int]$col)
  $cr = $c.Range; $ws = $cr.Start
  $orig = $doc.Range($ws, $ws + 1).Font.Color
  $parsed = Parse-Markup $text
  $r2 = $doc.Range($ws, $cr.End - 1)
  $r2.Text = $parsed.Text
  $new = $doc.Range($ws, $ws + $parsed.Text.Length)
  if ($orig -eq $GRAY -or $orig -eq 9999999) { $new.Font.Color = $BODY; $new.Font.Italic = 0 }
  Apply-Spans $doc $ws $parsed
}

function Op-EnsureRows($doc, $tables, $tIdx, [int]$total) {
  $tbl = $tables[[int]$tIdx]
  while ($tbl.Rows.Count -lt $total) {
    $null = $tbl.Rows.Add()
    $i = $tbl.Rows.Count
    if ($i -ge 4) {  # copia sombreado da linha i-2 (mantem zebra)
      for ($c = 1; $c -le $tbl.Rows.Item($i).Cells.Count; $c++) {
        $tbl.Cell($i, $c).Shading.BackgroundPatternColor = $tbl.Cell($i - 2, $c).Shading.BackgroundPatternColor
      }
    }
  }
}

function Op-DeleteRows($tables, $tIdx, [int]$from, [int]$to) {
  $tbl = $tables[[int]$tIdx]
  if ($to -gt $tbl.Rows.Count) { $to = $tbl.Rows.Count }
  for ($i = $to; $i -ge $from; $i--) { $tbl.Rows.Item($i).Delete() }
}


# recorta retangulo (pixels da imagem original) e grava PNG temporario; crop = {y0,y1,x0,x1} (todos opcionais)
function Crop-Image([string]$path, $crop) {
  Add-Type -AssemblyName System.Drawing
  $img = [System.Drawing.Image]::FromFile($path)
  try {
    $x0 = 0; $y0 = 0; $x1 = $img.Width; $y1 = $img.Height
    if ($null -ne $crop.x0) { $x0 = [int]$crop.x0 }; if ($null -ne $crop.x1) { $x1 = [Math]::Min([int]$crop.x1, $img.Width) }
    if ($null -ne $crop.y0) { $y0 = [int]$crop.y0 }; if ($null -ne $crop.y1) { $y1 = [Math]::Min([int]$crop.y1, $img.Height) }
    $rect = New-Object System.Drawing.Rectangle($x0, $y0, ($x1 - $x0), ($y1 - $y0))
    $bmp = New-Object System.Drawing.Bitmap($img)
    $out = $bmp.Clone($rect, $bmp.PixelFormat)
    $dir = Join-Path $env:TEMP 'montar_crops'; New-Item -ItemType Directory -Force $dir | Out-Null
    $dst = Join-Path $dir ([IO.Path]::GetFileNameWithoutExtension($path) + "_${x0}_${y0}_${x1}_${y1}.png")
    $out.Save($dst, [System.Drawing.Imaging.ImageFormat]::Png)
    $out.Dispose(); $bmp.Dispose()
    return $dst
  } finally { $img.Dispose() }
}

function Op-Image($doc, $tables, $op) {
  $path = [string]$op.path
  if (-not [IO.Path]::IsPathRooted($path)) { $path = Join-Path $contentDir $path }
  if (-not (Test-Path -LiteralPath $path)) { throw "imagem nao encontrada: $path" }
  if ($op.crop) { $path = Crop-Image $path $op.crop }
  $key = ($op.target | ConvertTo-Json -Compress -Depth 5)
  $para = New-ParaAtTarget $doc $tables $op.target $key
  $pr = $para.Range
  $script:imgCount++
  $id = [string]$op.id; if (-not $id) { $id = "img$($script:imgCount)" }
  $maxW = 16.0; if ($para.InCell) { $maxW = 15.4 }
  $w = 14.0; if ($op.width_cm) { $w = [double]$op.width_cm }; if ($w -gt $maxW) { $w = $maxW }
  $maxH = 19.0; if ($op.max_height_cm) { $maxH = [double]$op.max_height_cm }
  $s = $pr.Start
  $ins = $doc.Range($s, $s)
  $pr.Paragraphs.Item(1).Format = $script:PF['body']
  $ish = $doc.InlineShapes.AddPicture($path, $false, $true, $ins)
  $ish.LockAspectRatio = -1
  $ish.Width = $w * 28.3465
  if ($ish.Height -gt $maxH * 28.3465) { $ish.Height = $maxH * 28.3465 }
  if ($op.alt) { $ish.AlternativeText = [string]$op.alt } else { $ish.AlternativeText = [string]$op.caption }
  $pp = $doc.Range($s, $s + 1).Paragraphs.Item(1)
  $pp.Format.Alignment = 1; $pp.Format.LineSpacingRule = 0
  $pp.Format.SpaceBefore = 4; $pp.Format.SpaceAfter = 2; $pp.Format.LeftIndent = 0; $pp.Format.FirstLineIndent = 0
  $pp.Format.PageBreakBefore = 0
  if ($op.caption) { $pp.Format.KeepWithNext = -1 }
  # legenda
  if ($op.caption) {
    $cap = '**Figura {{FIGCAP:' + $id + '}}** ' + $EMDASH + ' ' + [string]$op.caption
    if ($op.source) {
      if ($op.source_label) { $cap += ' Fonte: [' + $op.source_label + '](' + $op.source + ')' } else { $cap += ' Fonte: ' + $op.source }
    }
    # novo paragrafo apos a imagem
    if ($para.InCell) { $e = $pp.Range.End - 1; $doc.Range($e, $e).InsertAfter("`r"); $np = $doc.Range($e + 1, $e + 1).Paragraphs.Item(1).Range }
    else { $np = New-ParaAfterPara $doc $pp.Range }
    $script:cursor[$key] = $np
    $spec = Style-Spec 'caption'
    if ($para.InCell) {
      Write-ParaText $doc $np $cap $spec $true $null
      $np2 = $doc.Range($np.Start, $np.Start + 1).Paragraphs.Item(1)
      $np2.Format.Alignment = 1; $np2.Format.LineSpacingRule = 0; $np2.Format.SpaceAfter = 4
      $np2.Format.KeepTogether = -1
      $cr = $np2.Range; $cr.Font.Size = 9; $cr.Font.Color = 0x444444; $cr.Font.Italic = 0
    } else {
      Write-ParaText $doc $np $cap $spec $false $null
      $np2 = $doc.Range($np.Start, $np.Start + 1).Paragraphs.Item(1)
      $np2.Format.SpaceAfter = 8
      $np2.Format.KeepTogether = -1
    }
  } else { $script:cursor[$key] = $pp.Range }
}

function Op-Paragraphs($doc, $tables, $op) {
  $key = ($op.target | ConvertTo-Json -Compress -Depth 5)
  foreach ($it in $op.paragraphs) {
    if ($it -is [string]) { $it = [pscustomobject]@{ text = $it } }
    $para = New-ParaAtTarget $doc $tables $op.target $key
    $spec = Style-Spec ([string]$it.style)
    Write-ParaText $doc $para.Range ([string]$it.text) $spec $para.InCell $it
  }
}

function Op-ReplacePara($doc, $op) {
  $occ = 1; if ($op.occurrence) { $occ = [int]$op.occurrence }
  $p = Find-BodyPara $doc ([string]$op.match) $occ
  $text = [string]$op.text
  if ([string]::IsNullOrEmpty($text)) { $p.Range.Delete() | Out-Null; return }
  $rng = $p.Range; $s = $rng.Start
  $parsed = Parse-Markup $text
  $r2 = $doc.Range($s, $rng.End - 1); $r2.Text = $parsed.Text
  $new = $doc.Range($s, $s + $parsed.Text.Length)
  $size = 10.5; if ($op.size) { $size = [double]$op.size }
  $new.Font.Color = $BODY; $new.Font.Italic = 0; $new.Font.Bold = 0; $new.Font.Size = [single]$size
  $new.ParagraphFormat.Alignment = 0
  Apply-Spans $doc $s $parsed
}

function Op-ReplaceHeader($doc, $op) {
  $find = [string]$op.find; $rep = [string]$op.replace; $n = 0
  foreach ($sec in $doc.Sections) {
    foreach ($coll in @($sec.Headers, $sec.Footers)) {
      foreach ($k in 1, 2, 3) {
        $r = $coll.Item($k).Range
        $f = $r.Find; $f.ClearFormatting(); $f.Replacement.ClearFormatting()
        if ($f.Execute($find, $false, $false, $false, $false, $false, $true, 0, $false, $rep, 2)) { $n++ }
      }
    }
  }
  if ($n -eq 0) { Log "AVISO replace_header: '$find' nao encontrado" }
}


function Op-AddColumn($tables, $op) {
  $tbl = $tables[[int]$op.table]; $after = [int]$op.after_col
  if ($after -ge $tbl.Columns.Count) { $null = $tbl.Columns.Add() } else { $null = $tbl.Columns.Add($tbl.Columns.Item($after + 1)) }
  $nc = $after + 1
  if ($null -ne $op.header) { Op-SetCellRaw $tbl 1 $nc ([string]$op.header) }
  for ($r = 2; $r -le $tbl.Rows.Count; $r++) { $tbl.Cell($r, $nc).Range.Text = '' }
  if ($op.widths) { Op-ColWidths $tables $op }
}
# sombreia celulas cujo texto comeca com uma etiqueta (ex.: [OPS]/[ENG] no Kanban) e colore/negrita a etiqueta
function Op-ShadeTags($tables, $op) {
  $tbl = $tables[[int]$op.table]
  for ($r = 2; $r -le $tbl.Rows.Count; $r++) {
    $cells = $tbl.Rows.Item($r).Cells
    for ($c = 1; $c -le $cells.Count; $c++) {
      $cell = $cells.Item($c); $t = $cell.Range.Text.Trim([char]13, [char]7, ' ')
      if ($t.Length -eq 0) { if ($op.empty) { $cell.Shading.BackgroundPatternColor = (Hex2Bgr ([string]$op.empty)) }; continue }
      foreach ($rule in @($op.rules)) {
        $tag = [string]$rule.tag
        if ($t.StartsWith($tag)) {
          $cell.Shading.BackgroundPatternColor = (Hex2Bgr ([string]$rule.fill))
          $s = $cell.Range.Start; $tr = $cell.Range; $tr.SetRange($s, $s + $tag.Length)
          $tr.Font.Bold = -1; $tr.Font.Color = (Hex2Bgr ([string]$rule.color))
        }
      }
    }
  }
}
function Op-SetCellRaw($tbl, $r, $c, [string]$t) { $cr = $tbl.Cell($r, $c).Range; $cr.MoveEnd(1, -1) | Out-Null; $cr.Text = $t }
function Op-ColWidths($tables, $op) {
  $tbl = $tables[[int]$op.table]; $tbl.AllowAutoFit = $false
  $i = 1; foreach ($w in @($op.widths)) { $tbl.Columns.Item($i).Width = [single]$w; $i++ }
}
function Op-CloneTable($doc, $tables, $op) {
  $src = $tables[[int]$op.from]
  $key = ($op.target | ConvertTo-Json -Compress -Depth 5)
  $sp = New-ParaAtTarget $doc $tables $op.target $key          # separador antes
  $sr = $sp.Range; $sr.Font.Size = 4; $sr.ParagraphFormat.SpaceAfter = 0; $sr.ParagraphFormat.KeepWithNext = -1
  $tp = New-ParaAtTarget $doc $tables $op.target $key          # onde entra a tabela
  $tr = $tp.Range; $s = $tr.Start; $tr.Font.Size = 6
  $dest = $doc.Range($s, $s)
  $dest.FormattedText = $src.Range.FormattedText
  $new = $doc.Range($s, $s + 1).Tables.Item(1)
  $tables[[int]$op.as] = $new
  $script:cursor[$key] = $new.Range.Paragraphs.Last.Range.Next(4, 1)
  if ($op.rows) { Op-EnsureRows $doc $tables $op.as ([int]$op.rows); if ($new.Rows.Count -gt [int]$op.rows) { Op-DeleteRows $tables $op.as ([int]$op.rows + 1) $new.Rows.Count } }
}


# O modelo usa paragrafos com quebra de pagina manual (Chr(12)) antes de cada secao; quando o conteudo cresce, isso gera paginas em branco.
# Troca cada um por "quebra antes" (PageBreakBefore) no paragrafo seguinte.
function Normalize-PageBreaks($doc) {
  $n = 0; $paras = @($doc.Paragraphs)
  for ($i = $paras.Count - 1; $i -ge 0; $i--) {
    $p = $paras[$i]
    if ($p.Range.Text.Contains([string][char]12) -and $p.Range.Text.Trim([char]12, [char]13, ' ').Length -eq 0) {
      $nx = $p.Next(1)
      if ($nx) { $nx.Format.PageBreakBefore = -1 }
      $pv = $null; if ($nx) { $pv = $nx.Previous(1) }
      $p.Range.Delete() | Out-Null; $n++
      while ($pv -and $pv.Range.Text -eq "`r" -and -not [bool]$pv.Range.Information(12)) { $tmp = $pv.Previous(1); $pv.Range.Delete() | Out-Null; $pv = $tmp }
    }
  }
  $lp = $doc.Paragraphs.Last
  if ($lp.Range.Text -eq "`r") { $lp.Range.Font.Size = 1; $lp.Format.SpaceAfter = 0; $lp.Format.SpaceBefore = 0; $lp.Format.LineSpacingRule = 0 }
  Log "Quebras de pagina manuais convertidas em 'quebra antes': $n"
}

function Finalize-Figures($doc) {
  $map = @{}; $n = 0
  $rx = [regex]'\{\{FIGCAP:([^}]*)\}\}'
  foreach ($p in $doc.Paragraphs) {
    $t = $p.Range.Text
    if ($t.IndexOf('{{FIGCAP:') -ge 0) {
      $m = $rx.Match($t)
      $n++; $map[$m.Groups[1].Value] = $n
      $r = $p.Range; $f = $r.Find; $f.ClearFormatting(); $f.Replacement.ClearFormatting()
      $null = $f.Execute($m.Value, $true, $false, $false, $false, $false, $true, 0, $false, [string]$n, 1)
    }
  }
  foreach ($k in $map.Keys) {
    $r = $doc.Content; $f = $r.Find; $f.ClearFormatting(); $f.Replacement.ClearFormatting()
    $null = $f.Execute('{{fig:' + $k + '}}', $false, $false, $false, $false, $false, $true, 0, $false, [string]$map[$k], 2)
  }
  $left = $doc.Content.Text
  foreach ($m in ([regex]'\{\{fig:([^}]*)\}\}').Matches($left)) { Log "AVISO referencia a figura inexistente: $($m.Value)" }
  Log "Figuras numeradas: $n"
}

function Scan-Leftovers($doc) {
  $found = New-Object System.Collections.Generic.List[string]
  foreach ($p in $doc.Paragraphs) {
    $r = $p.Range; $t = $r.Text
    if ($t.Length -lt 2) { continue }
    $skip = $false; foreach ($k in $script:keepGray) { if ($t.Contains($k)) { $skip = $true } }   # subtitulos do modelo sao cinza italico legitimo
    if ($skip) { continue }
    $c = $doc.Range($r.Start, $r.Start + 1)
    if (($c.Font.Color -eq $GRAY -and $c.Font.Italic -ne 0) -or $t.Contains('___')) {
      $short = ($t -replace '[\r\a]', ' '); if ($short.Length -gt 70) { $short = $short.Substring(0, 70) + '...' }
      $found.Add($short.Trim())
    }
  }
  return $found
}

# ================= principal =================
$spec = [IO.File]::ReadAllText($Content, [Text.Encoding]::UTF8) | ConvertFrom-Json
$script:keepGray = @('em Projeto Real do GitHub'); if ($spec.keep_gray) { $script:keepGray += @($spec.keep_gray) }
if (-not (Test-Path -LiteralPath $Model)) { throw "Modelo nao encontrado: $Model" }
Copy-Item -LiteralPath $Model -Destination $Output -Force
Log "Modelo copiado para $Output"

$before = @(Get-Process WINWORD -ErrorAction SilentlyContinue | ForEach-Object { $_.Id })
$word = $null; $doc = $null; $ourPid = $null
try {
  $word = New-Object -ComObject Word.Application
  $word.Visible = $false; $word.DisplayAlerts = 0
  $after = @(Get-Process WINWORD -ErrorAction SilentlyContinue | ForEach-Object { $_.Id })
  $ourPid = $after | Where-Object { $before -notcontains $_ } | Select-Object -First 1
  $doc = $word.Documents.Open($Output, $false, $false)
  $tables = @{}; $i = 0
  foreach ($t in $doc.Tables) { $i++; $tables[$i] = $t }
  Log "Documento aberto: $($doc.Tables.Count) tabelas, $($doc.Paragraphs.Count) paragrafos"
  # modelos de formato de paragrafo (do modelo intacto)
  # indices dos paragrafos-modelo: 8/9/30 no modelo 01; outros modelos informam "pf": {"body":n,"h2":n,"h3":n} no JSON
  $pfi = @{ body = 8; h2 = 9; h3 = 30 }
  if ($spec.pf) { foreach ($k in 'body', 'h2', 'h3') { if ($null -ne $spec.pf.$k) { $pfi[$k] = [int]$spec.pf.$k } } }
  $script:PF = @{ body = $doc.Paragraphs.Item($pfi.body).Format.Duplicate; h2 = $doc.Paragraphs.Item($pfi.h2).Format.Duplicate; h3 = $doc.Paragraphs.Item($pfi.h3).Format.Duplicate }
  Normalize-PageBreaks $doc
  $opN = 0
  foreach ($op in $spec.ops) {
    $opN++
    $name = [string]$op.op
    try {
      switch ($name) {
        'set_cell' { Op-SetCell $doc $tables $op.table $op.row $op.col ([string]$op.text) }
        'fill_rows' {
          $start = 2; if ($op.start_row) { $start = [int]$op.start_row }
          $rows = @($op.rows)
          $need = $start - 1 + $rows.Count
          Op-EnsureRows $doc $tables $op.table $need
          $ri = $start
          foreach ($row in $rows) {
            $ci = 1
            foreach ($val in @($row)) { if ($null -ne $val) { Op-SetCell $doc $tables $op.table $ri $ci ([string]$val) }; $ci++ }
            $ri++
          }
          if ($op.trim) { $tb = $tables[[int]$op.table]; if ($tb.Rows.Count -gt $need) { Op-DeleteRows $tables $op.table ($need + 1) $tb.Rows.Count } }
        }
        'ensure_rows' { Op-EnsureRows $doc $tables $op.table ([int]$op.total) }
        'delete_rows' { Op-DeleteRows $tables $op.table ([int]$op.from) ([int]$op.to) }
        'replace_placeholder_paragraph' { Op-ReplacePara $doc $op }
        'delete_paragraph' { $p = Find-BodyPara $doc ([string]$op.match) $(if ($op.occurrence) { [int]$op.occurrence } else { 1 }); $p.Range.Delete() | Out-Null }
        'insert_paragraphs' { Op-Paragraphs $doc $tables $op }
        'insert_image' { Op-Image $doc $tables $op }
        'allow_row_break' { foreach ($tn in @($op.tables)) { $tables[[int]$tn].Rows.AllowBreakAcrossPages = -1 } }
        'repeat_header' { foreach ($tn in @($op.tables)) { $tables[[int]$tn].Rows.Item(1).HeadingFormat = -1; $tables[[int]$tn].Rows.Item(1).Range.ParagraphFormat.KeepWithNext = -1 } }
        'shade_tags' { Op-ShadeTags $tables $op }
        'drop_empty_before_breaks' {
          # paragrafo vazio (fora de tabela) logo antes de um titulo com quebra de pagina pode virar uma pagina em branco
          $paras = @($doc.Paragraphs); $nd = 0
          for ($i = $paras.Count - 2; $i -ge 0; $i--) {
            $p = $paras[$i]; $nx = $paras[$i + 1]
            if ($p.Range.Text -eq "`r" -and -not [bool]$p.Range.Information(12) -and $nx.Format.PageBreakBefore -ne 0 -and -not [bool]$nx.Range.Information(12) -and $p.Range.InlineShapes.Count -eq 0) {
              $pv = $p.Previous(1)
              if ($pv -and [bool]$pv.Range.Information(12)) { $p.Range.Font.Size = 1; $p.Format.SpaceBefore = 0; $p.Format.SpaceAfter = 0; $p.Format.LineSpacingRule = 0 }  # nao pode apagar a marca logo apos tabela sem colar a tabela no titulo
              else { $p.Range.Delete() | Out-Null }
              $nd++
            }
          }
          Log "Paragrafos vazios antes de quebra tratados: $nd"
        }
        'tight_after_table' { foreach ($tn in @($op.tables)) { $tr = $tables[[int]$tn].Range; $tr.Collapse(0); $p = $tr.Paragraphs.Item(1); if ($p.Range.Text -eq "`r" -and -not [bool]$p.Range.Information(12)) {
            $nx = $p.Next(1)
            if ($op.delete_before_break -and $nx -and $nx.Format.PageBreakBefore -ne 0 -and -not [bool]$nx.Range.Information(12)) { $p.Range.Delete() | Out-Null }
            else { $p.Range.Font.Size = 4; $p.Format.SpaceBefore = 0; $p.Format.SpaceAfter = 0; $p.Format.LineSpacingRule = 0 } } } }
        'add_column' { Op-AddColumn $tables $op }
        'set_col_widths' { Op-ColWidths $tables $op }
        'clone_table' { Op-CloneTable $doc $tables $op }
        'delete_instruction_box' { $tables[1].Delete() }
        'replace_header' { Op-ReplaceHeader $doc $op }
        'replace_text' {
          # troca texto no corpo mantendo a formatacao original (ex.: titulo do modelo)
          $r = $doc.Content; $f = $r.Find; $f.ClearFormatting(); $f.Replacement.ClearFormatting()
          if (-not $f.Execute([string]$op.find, $true, $false, $false, $false, $false, $true, 0, $false, [string]$op.replace, 1)) { throw "replace_text: '$($op.find)' nao encontrado" }
        }
        'page_break_before' { $p = Find-BodyPara $doc ([string]$op.match) $(if ($op.occurrence) { [int]$op.occurrence } else { 1 }); $p.Format.PageBreakBefore = $(if ($op.value -eq $false) { 0 } else { -1 }) }
        default { throw "operacao desconhecida: $name" }
      }
    } catch {
      $script:errors++
      Log ("ERRO op #{0} ({1}): {2} @ {3}" -f $opN, $name, $_.Exception.Message, ($_.ScriptStackTrace -replace "[

]+"," | "))
    }
  }
  Log "$opN operacoes processadas, $($script:errors) erro(s)"
  Finalize-Figures $doc
  $left = Scan-Leftovers $doc
  if ($left.Count -gt 0) { Log "AVISO: $($left.Count) placeholder(s) nao preenchido(s):"; foreach ($l in $left) { Log "   - $l" } } else { Log "Nenhum placeholder remanescente." }
  # atualizar campos (Pagina X de Y) e repaginar
  $doc.Repaginate()
  $null = $doc.Fields.Update()
  foreach ($sec in $doc.Sections) { foreach ($coll in @($sec.Headers, $sec.Footers)) { foreach ($k in 1, 2, 3) { $null = $coll.Item($k).Range.Fields.Update() } } }
  $doc.Save()
  Log "DOCX salvo: $Output  (paginas: $($doc.ComputeStatistics(2)))"
  if (-not $NoPdf) {
    $doc.ExportAsFixedFormat($pdfPath, 17)
    Log "PDF exportado: $pdfPath"
  }
  if ($Strict -and $left.Count -gt 0) { $script:strictFail = $true }
}
catch { $script:errors++; Log ("ERRO FATAL: " + $_.Exception.Message) }
finally {
  try { if ($doc) { $doc.Close(0) } } catch {}
  try { if ($word) { $word.Quit(0) } } catch {}
  foreach ($o in @($doc, $word)) { if ($o) { try { [void][Runtime.InteropServices.Marshal]::ReleaseComObject($o) } catch {} } }
  [GC]::Collect(); [GC]::WaitForPendingFinalizers()
  if ($ourPid) { Start-Sleep -Milliseconds 800; $pr = Get-Process -Id $ourPid -ErrorAction SilentlyContinue; if ($pr) { Stop-Process -Id $ourPid -Force; Log "WINWORD $ourPid encerrado a forca" } }
  [IO.File]::WriteAllLines($logPath, $script:log, (New-Object Text.UTF8Encoding($true)))
}
if ($script:errors -gt 0) { exit 1 }
if ($script:strictFail) { exit 2 }
exit 0

param([string]$Only = '')
$R = 'C:\Users\Lucas Ribeiro\analise-sre-memos\relatorio'
$T = 'C:\Users\Lucas Ribeiro\Downloads\Trabalho Sergio'
$jobs = @(
  @('02', "$T\02_Template_Mapeamento_Automacao_e_Amostragem_SRE.docx", '02_Mapeamento_Automacao_e_Amostragem_SRE_Lucas_Ribeiro'),
  @('03', "$T\03_Template_Contrato_SLI_SLO_SLA_e_Plantao.docx", '03_Contrato_SLI_SLO_SLA_e_Plantao_Lucas_Ribeiro'),
  @('04', "$T\04_Template_Postmortem_Blameless.docx", '04_Postmortem_Blameless_Lucas_Ribeiro'))
New-Item -ItemType Directory -Force "$R\entrega\conferencia" | Out-Null
foreach ($j in $jobs) {
  if ($Only -and $Only -ne $j[0]) { continue }
  $out = "$R\entrega\$($j[2]).docx"
  powershell -NoProfile -ExecutionPolicy Bypass -File "$R\ferramenta\montar.ps1" -Content "$R\conteudo_$($j[0]).json" -Template $j[1] -Output $out -Strict | Out-Null
  "$($j[0]) exit $LASTEXITCODE"
  Move-Item -Force "$R\entrega\$($j[2]).pdf" "$R\entrega\conferencia\$($j[2]).pdf"
  Move-Item -Force "$R\entrega\$($j[2]).log" "$R\entrega\conferencia\$($j[2]).log"
  Get-Content "$R\entrega\conferencia\$($j[2]).log" -Encoding UTF8
}
Get-Process WINWORD -EA SilentlyContinue | select Id

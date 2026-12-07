# Renderiza paginas de um PDF em PNG usando Windows.Data.Pdf (WinRT). Uso: pdf2png.ps1 -Pdf x.pdf -OutDir pasta [-Width 1000]
param([Parameter(Mandatory=$true)][string]$Pdf,[Parameter(Mandatory=$true)][string]$OutDir,[int]$Width=1000)
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$null=[Windows.Data.Pdf.PdfDocument,Windows.Data.Pdf,ContentType=WindowsRuntime]
$null=[Windows.Storage.StorageFile,Windows.Storage,ContentType=WindowsRuntime]
$null=[Windows.Storage.Streams.InMemoryRandomAccessStream,Windows.Storage.Streams,ContentType=WindowsRuntime]
$asTask=([System.WindowsRuntimeSystemExtensions].GetMethods()|?{$_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1'})[0]
function Await($op,$type){ $t=$asTask.MakeGenericMethod($type).Invoke($null,@($op)); $t.Wait(-1)|Out-Null; $t.Result }
$asAction=([System.WindowsRuntimeSystemExtensions].GetMethods()|?{$_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncAction'})[0]
New-Item -ItemType Directory -Force $OutDir|Out-Null
$f=Await ([Windows.Storage.StorageFile]::GetFileFromPathAsync((Resolve-Path $Pdf).Path)) ([Windows.Storage.StorageFile])
$d=Await ([Windows.Data.Pdf.PdfDocument]::LoadFromFileAsync($f)) ([Windows.Data.Pdf.PdfDocument])
for($i=0;$i -lt $d.PageCount;$i++){
  $p=$d.GetPage($i); $ms=New-Object Windows.Storage.Streams.InMemoryRandomAccessStream
  $o=New-Object Windows.Data.Pdf.PdfPageRenderOptions; $o.DestinationWidth=$Width
  $t=$p.RenderToStreamAsync($ms,$o); $at=$asAction.Invoke($null,@($t)); $at.Wait(-1)|Out-Null
  $s=[System.IO.WindowsRuntimeStreamExtensions]::AsStream($ms); $out=Join-Path (Resolve-Path $OutDir).Path ("p{0:00}.png" -f ($i+1))
  $fs=[IO.File]::Create($out); $s.Seek(0,0)|Out-Null; $s.CopyTo($fs); $fs.Close(); $p.Dispose()
}
"$($d.PageCount) paginas"

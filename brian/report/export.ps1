$ErrorActionPreference='Stop'
$dir=(Resolve-Path "$PSScriptRoot/../deliverables").Path
$word=New-Object -ComObject Word.Application
try {
 $word.Visible=$false
 $word.DisplayAlerts=0
 $doc=$word.Documents.Open("$dir\碳鏈智造隊_CarbonLedger_AI-ERP.docx",$false,$true)
 $doc.ExportAsFixedFormat("$dir\碳鏈智造隊_CarbonLedger_AI-ERP.pdf",17)
} finally {
 if ($doc) {$doc.Close(0)}
 $word.Quit()
}

# Read image bytes over stdin and return UTF-8 text, without writing the voucher to disk.
param([string]$Language = "zh-Hant-TW")
$ErrorActionPreference = "Stop"
[Console]::OutputEncoding = [Text.UTF8Encoding]::new($false)
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$null = [Windows.Media.Ocr.OcrEngine,Windows.Foundation,ContentType=WindowsRuntime]
$null = [Windows.Graphics.Imaging.BitmapDecoder,Windows.Foundation,ContentType=WindowsRuntime]
$null = [Windows.Storage.Streams.InMemoryRandomAccessStream,Windows.Foundation,ContentType=WindowsRuntime]
$null = [Windows.Globalization.Language,Windows.Foundation,ContentType=WindowsRuntime]
$method = [System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object {
    $_.Name -eq 'AsTask' -and $_.IsGenericMethod -and $_.GetGenericArguments().Length -eq 1 -and
    $_.GetParameters().Length -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation' + [char]96 + '1'
} | Select-Object -First 1
function Get-WinResult($Operation, [Type]$ResultType) {
    $task = $method.MakeGenericMethod($ResultType).Invoke($null, @($Operation))
    $task.GetAwaiter().GetResult()
}
$engine = [Windows.Media.Ocr.OcrEngine]::TryCreateFromLanguage([Windows.Globalization.Language]::new($Language))
if (!$engine) { throw "Missing OCR language pack" }
$stream = [Windows.Storage.Streams.InMemoryRandomAccessStream]::new()
$writer = [System.IO.WindowsRuntimeStreamExtensions]::AsStreamForWrite($stream)
[Console]::OpenStandardInput().CopyTo($writer)
$writer.Flush()
$stream.Seek(0)
$decoder = Get-WinResult ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($stream)) ([Windows.Graphics.Imaging.BitmapDecoder])
if ($decoder.PixelWidth * [long]$decoder.PixelHeight -gt 16000000 -or [Math]::Max($decoder.PixelWidth,$decoder.PixelHeight) -gt [Windows.Media.Ocr.OcrEngine]::MaxImageDimension) { throw "Image too large" }
$bitmap = Get-WinResult ($decoder.GetSoftwareBitmapAsync()) ([Windows.Graphics.Imaging.SoftwareBitmap])
$result = Get-WinResult ($engine.RecognizeAsync($bitmap)) ([Windows.Media.Ocr.OcrResult])
[Console]::Write(($result.Lines | ForEach-Object { $_.Text }) -join [Environment]::NewLine)

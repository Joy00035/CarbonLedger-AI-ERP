# Use system Node first, or the bundled Node in a local Codex installation.
$ErrorActionPreference = "Stop"
$nodePath = (Get-Command node.exe -ErrorAction SilentlyContinue).Source
$runtimeFile = Join-Path $HOME ".cache\codex-runtimes\codex-primary-runtime\selected-framework"
if (-not $nodePath -and (Test-Path -LiteralPath $runtimeFile)) {
    $runtime = (Get-Content -LiteralPath $runtimeFile -Raw).Trim()
    $nodePath = Join-Path $runtime "dependencies\node\bin\node.exe"
}
if (-not $nodePath -or -not (Test-Path -LiteralPath $nodePath)) {
    throw "Install Node.js 22.13 or newer and run this script again."
}
& $nodePath (Join-Path $PSScriptRoot "server.js")

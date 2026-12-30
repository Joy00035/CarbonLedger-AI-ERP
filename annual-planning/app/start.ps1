# CarbonLedger AI-ERP One-Click Startup Script (Windows PowerShell)
$ErrorActionPreference = "Stop"
$AppDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Write-Host "Starting CarbonLedger AI-ERP at http://localhost:3721 ..." -ForegroundColor Green
node "$AppDir\server.js"

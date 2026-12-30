$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
if (!(Test-Path .venv/Scripts/python.exe)) { python -m venv .venv }
& .venv/Scripts/python.exe -m pip install --only-binary=:all: --extra-index-url https://abetlen.github.io/llama-cpp-python/whl/cpu -r requirements.txt
if ($LASTEXITCODE) {throw 'Dependency setup failed'}
New-Item -ItemType Directory -Force .models | Out-Null
if (!(Test-Path .models/qwen.gguf)) {
 curl.exe -fL --retry 2 https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/resolve/main/qwen2.5-0.5b-instruct-q4_k_m.gguf -o .models/qwen.gguf
}
if ((Get-FileHash .models/qwen.gguf).Hash -ne '74A4DA8C9FDBCD15BD1F6D01D621410D31C6FC00986F5EB687824E7B93D7A9DB') {throw 'Model checksum mismatch'}

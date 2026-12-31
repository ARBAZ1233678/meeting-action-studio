$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
if (!(Test-Path '.venv312\Scripts\python.exe')) { py -3.12 -m venv .venv312; if ($LASTEXITCODE -ne 0) { throw 'Install Python 3.12 first: winget install -e --id Python.Python.3.12' } }
& .\.venv312\Scripts\python.exe -m pip install --only-binary=:all: -r requirements.txt
if ($LASTEXITCODE -ne 0) { throw 'Dependency installation failed. Server not started.' }
& .\.venv312\Scripts\python.exe server.py

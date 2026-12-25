@echo off
setlocal
pushd "%~dp0"
powershell.exe -NoProfile -Command "if (Get-NetTCPConnection -State Listen -LocalPort 8766 -ErrorAction SilentlyContinue) { Start-Process 'http://127.0.0.1:8766/'; exit 0 }; $pkg = Get-AppxPackage 'OpenAI.CodexPrimaryRuntime*' | Sort-Object Version -Descending | Select-Object -First 1; if ($pkg) { $rt = Join-Path $pkg.InstallLocation 'dependencies\python\python.exe'; if (Test-Path -LiteralPath $rt) { & $rt 'studio.py' --open; exit $LASTEXITCODE } }; if (Get-Command py.exe -ErrorAction SilentlyContinue) { & py.exe -3 'studio.py' --open } else { & python.exe 'studio.py' --open }; exit $LASTEXITCODE"
if errorlevel 1 pause
popd

# compila.ps1 [-Libs PASTA]  precisa do Visual Studio 2022 (ou Build Tools) com C++ e CMake
param([string]$Libs="$PSScriptRoot\vendor",[int]$Partes=4)
Remove-Item Env:NoDefaultCurrentDirectoryInExePath -EA 0; Set-Location $PSScriptRoot
$vs=& "${env:ProgramFiles(x86)}\Microsoft Visual Studio\Installer\vswhere.exe" -products * -latest -property installationPath
$bat="$vs\VC\Auxiliary\Build\vcvars64.bat"; if(-not (Test-Path $bat)){'Visual Studio 2022 com C++ nao encontrado';exit 1}
$l=$Libs -replace '\\','/'
cmd /c "`"$bat`" >nul 2>nul && cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release -DLIBS=`"$l`" > build.log 2>&1 && cmake --build build --target Percepcao -j $Partes >> build.log 2>&1"
"saida $LASTEXITCODE"; Select-String build.log -Pattern ' error |fatal error|CMake Error' | Select-Object -First 8 | % { $_.Line.Substring(0,[Math]::Min(260,$_.Line.Length)) }

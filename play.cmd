@echo off
setlocal
cd /d "%~dp0"
set "engine=.runtime\windows"
if exist "%engine%\spring.exe" goto start
if not exist "%engine%" mkdir "%engine%"
set "extractor=%ProgramFiles%\7-Zip\7z.exe"
if not exist "%extractor%" (
  where 7z.exe >nul 2>&1
  if errorlevel 1 (
    echo Please install 7-Zip from https://www.7-zip.org/ and retry.
    goto failed
  )
  set "extractor=7z.exe"
)
echo Downloading Recoil Engine for Windows x64...
curl.exe -fL --retry 2 https://github.com/beyond-all-reason/RecoilEngine/releases/download/2026.09.03/recoil_2026.09.03_amd64-windows.7z -o ".runtime\recoil-windows.7z" || goto failed
powershell.exe -NoProfile -Command "if ((Get-FileHash -Algorithm SHA256 -LiteralPath '.runtime\recoil-windows.7z').Hash -ne '168e793b5f336880502829d0954f33059de4b8cba707d540dedb72da963f9998') {throw 'Engine checksum mismatch'}" || goto failed
"%extractor%" x -y ".runtime\recoil-windows.7z" "-o%engine%" || goto failed
:start
if not exist "%engine%\caldera.cfg" copy settings.cfg "%engine%\caldera.cfg" >nul
xcopy "games\CalderaCommand.sdd" "%engine%\games\CalderaCommand.sdd" /E /I /D /Y /Q || goto failed
xcopy "maps\Caldera.sdd" "%engine%\maps\Caldera.sdd" /E /I /D /Y /Q || goto failed
xcopy "maps\NeedlePass.sdd" "%engine%\maps\NeedlePass.sdd" /E /I /D /Y /Q || goto failed
xcopy "maps\CopperDivide.sdd" "%engine%\maps\CopperDivide.sdd" /E /I /D /Y /Q || goto failed
xcopy "maps\RimeShelf.sdd" "%engine%\maps\RimeShelf.sdd" /E /I /D /Y /Q || goto failed
set "script=%CD%\games\CalderaCommand.sdd\LuaUI\skirmish.txt"
cd "%engine%"
spring.exe --isolation --only-local --config "%CD%\caldera.cfg" "%script%" || goto failed
exit /b 0
:failed
echo Caldera Command could not start. Check the messages above.
pause
exit /b 1

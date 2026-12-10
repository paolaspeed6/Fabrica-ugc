@echo off
rem ATUALIZAR CENTRAL (2 cliques). Puxa o codigo novo do GitHub e copia para C:\horst\tablet
rem SEM tocar nos dados dela: nenhum .json/.csv existente e sobrescrito (so entra .json novo que nao existia).
setlocal
chcp 65001 >nul
set REPO=%~dp0..
set SRC=%~dp0scripts
set DEST=C:\horst\tablet
for /f %%T in ('powershell -NoProfile -Command "Get-Date -Format yyyyMMdd_HHmm"') do set CARIMBO=%%T
echo.
echo [1/6] Baixando o codigo novo (git pull)...
rem PC Paola 10/12: o Git do winget nao fica no PATH; usa o caminho direto se precisar
set GIT=git
where git >nul 2>&1 || set "GIT=C:\Program Files\Git\cmd\git.exe"
"%GIT%" -C "%REPO%" pull
if errorlevel 1 (
  echo.
  echo ERRO no git pull. Tire um print desta janela e mande no chat.
  pause
  exit /b 1
)
echo.
echo [2/6] Guardando copia do codigo antigo em %DEST%\backup_central_%CARIMBO%
robocopy "%DEST%" "%DEST%\backup_central_%CARIMBO%" *.py *.pyw *.cmd *.bat *.html *.ps1 *.vbs /S /XD backup_central_* prints videos platform-tools /NFL /NDL /NJH /NJS >nul
echo.
echo [3/6] Copiando o codigo novo (dados dela nao sao tocados)...
robocopy "%SRC%" "%DEST%" /E /XF *.json *.csv instalar.cmd /NFL /NDL /NJH /NJS >nul
robocopy "%SRC%" "%DEST%" *.json /S /XC /XN /XO /NFL /NDL /NJH /NJS >nul
echo.
echo [4/6] Conferindo se o codigo novo abre sem erro...
set PY=%LOCALAPPDATA%\Programs\Python\Python312\python.exe
if not exist "%PY%" set PY=python
"%PY%" -m py_compile "%DEST%\conferir_afiliados.py" "%DEST%\ponte_esposa.py" "%DEST%\central_horst.pyw" "%DEST%\afiliados\rodar_candidatos.py" "%DEST%\afiliados\resultado_drive.py"
if errorlevel 1 (
  echo ERRO: codigo novo com defeito. Tire um print desta janela e mande no chat.
  pause
  exit /b 1
)
echo ok
echo.
echo [5/6] Reiniciando a Central...
powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \"Name='pythonw.exe' or Name='python.exe'\" | Where-Object { $_.CommandLine -match 'central_horst' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }"
timeout /t 3 /nobreak >nul
start "" wscript "%DEST%\central\abrir_central.vbs"
"%PY%" "%DEST%\afiliados\resultado_drive.py" >nul 2>&1
echo.
echo [6/6] Celular conectado? (tem que aparecer "device" no fim da linha)
"%DEST%\platform-tools\adb.exe" devices
echo.
echo PRONTO. Agora na Central: aba Robos, cartao Filtro, botao Ligar.
echo Se acima apareceu "unauthorized" ou nada: desbloqueie o celular, tire e ponha o cabo e aceite "Permitir depuracao USB".
pause

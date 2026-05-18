@echo off
REM ===========================================================
REM  Instala o monitor para iniciar AUTOMATICAMENTE com o Windows
REM  Cria um atalho do monitor_nfs_silencioso.vbs na pasta Inicializar
REM ===========================================================
setlocal

set SCRIPT_DIR=%~dp0
set TARGET=%SCRIPT_DIR%monitor_nfs_silencioso.vbs
set STARTUP=%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup
set SHORTCUT=%STARTUP%\Monitor_NotasFiscais.lnk

echo Criando atalho em: %SHORTCUT%
echo Apontando para: %TARGET%
echo.

powershell -NoProfile -Command ^
  "$ws = New-Object -ComObject WScript.Shell;" ^
  "$sc = $ws.CreateShortcut('%SHORTCUT%');" ^
  "$sc.TargetPath = '%TARGET%';" ^
  "$sc.WorkingDirectory = '%SCRIPT_DIR%';" ^
  "$sc.Description = 'Monitor de Notas Fiscais — organiza PDFs automaticamente';" ^
  "$sc.Save()"

if exist "%SHORTCUT%" (
    echo.
    echo [OK] Monitor instalado com sucesso!
    echo O monitor sera iniciado automaticamente na proxima vez que voce ligar o computador.
    echo.
    echo Quer iniciar agora mesmo? Pressione qualquer tecla...
    pause >nul
    wscript "%TARGET%"
    echo Monitor iniciado em background.
) else (
    echo [ERRO] Falha ao criar atalho.
)

echo.
pause

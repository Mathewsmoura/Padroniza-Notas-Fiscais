@echo off
REM ===========================================================
REM  Setup inicial — instala dependencias Python necessarias
REM  Execute UMA VEZ antes do primeiro uso
REM ===========================================================
echo.
echo Instalando dependencias (pdfplumber e watchdog)...
python -m pip install --upgrade pip
python -m pip install pdfplumber watchdog
echo.
echo Setup concluido!
echo.
echo Proximos passos:
echo   1. Execute: instalar_monitor_inicializacao.bat
echo      (para iniciar automaticamente com o Windows)
echo   2. OU execute: monitor_nfs.bat
echo      (para iniciar manualmente quando quiser)
echo.
pause

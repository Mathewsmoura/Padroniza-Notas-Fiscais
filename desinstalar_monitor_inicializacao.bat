@echo off
REM ===========================================================
REM  Remove o monitor da inicializacao automatica do Windows
REM ===========================================================
set SHORTCUT=%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\Monitor_NotasFiscais.lnk

if exist "%SHORTCUT%" (
    del "%SHORTCUT%"
    echo Atalho removido. O monitor nao iniciara mais automaticamente.
) else (
    echo Nenhum atalho encontrado. O monitor ja nao estava na inicializacao.
)

echo.
echo Para parar o monitor que esta rodando agora, abra o Gerenciador de Tarefas
echo e finalize os processos "python.exe" relacionados ao monitor_nfs.py.
echo.
pause

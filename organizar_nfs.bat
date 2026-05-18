@echo off
REM ===========================================================
REM  Executor do script de organizacao de NFs
REM  Use este .bat para rodar manualmente ou via agendador
REM ===========================================================
cd /d "%~dp0"
python organizar_nfs.py

@echo off
REM ===========================================================
REM  Inicia o monitor de Notas Fiscais (modo visivel)
REM  Mostra logs em janela. Feche a janela para parar.
REM ===========================================================
cd /d "%~dp0"
title Monitor de Notas Fiscais
python monitor_nfs.py
pause

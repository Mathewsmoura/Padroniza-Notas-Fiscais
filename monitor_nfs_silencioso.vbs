' ===========================================================
'  Inicia o monitor em MODO SILENCIOSO (sem janela de console)
'  Usado para inicializacao automatica com o Windows
' ===========================================================
Set WshShell = CreateObject("WScript.Shell")
strPath = WScript.ScriptFullName
Set fso = CreateObject("Scripting.FileSystemObject")
strFolder = fso.GetParentFolderName(strPath)

' Roda o script Python sem mostrar janela (0 = janela oculta, False = nao espera)
WshShell.Run "cmd /c cd /d """ & strFolder & """ && python monitor_nfs.py", 0, False

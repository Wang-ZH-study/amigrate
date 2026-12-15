' Launch amigrate desktop UI silently (no console window), path-independent
Set fso = CreateObject("Scripting.FileSystemObject")
Set sh = CreateObject("WScript.Shell")
base = fso.GetParentFolderName(WScript.ScriptFullName)
sh.CurrentDirectory = base
sh.Run """D:\Python312\pythonw.exe"" """ & base & "\tools\amigrate_app.py""", 0, False
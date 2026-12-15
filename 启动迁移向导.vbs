' Start amigrate web server in background (no console), path-independent, then open browser
Set fso = CreateObject("Scripting.FileSystemObject")
Set sh = CreateObject("WScript.Shell")
base = fso.GetParentFolderName(WScript.ScriptFullName)
sh.CurrentDirectory = base
sh.Run """D:\Python312\pythonw.exe"" """ & base & "\tools\webui.py""", 0, False
WScript.Sleep 1800
sh.Run "http://127.0.0.1:8800"
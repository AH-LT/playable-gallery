@echo off
setlocal
set "PATH=%ProgramFiles%\Git\cmd;%PATH%"
start "" pythonw.exe -B "%~dp0gallery_gui.py"

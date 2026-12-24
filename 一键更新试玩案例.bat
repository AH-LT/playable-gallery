@echo off
chcp 65001 >nul
setlocal
set "PATH=%ProgramFiles%\Git\cmd;%PATH%"
python -B -u "%~dp0update_gallery.py" %*
if errorlevel 1 (
 echo 更新未完成，请查看上方提示。
) else (
 echo 处理完成。
)
pause

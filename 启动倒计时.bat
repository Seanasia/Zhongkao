@echo off
chcp 65001 >nul
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 goto use_python
py -3 countdown.py
goto done
:use_python
python countdown.py
:done
if errorlevel 1 (
  echo 程序启动失败。请安装 Python 3，并确保已安装 Tcl/Tk 支持。
  pause
)

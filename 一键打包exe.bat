@echo off
setlocal EnableExtensions DisableDelayedExpansion
chcp 65001 >nul
cd /d "%~dp0"
if errorlevel 1 goto failed

if not exist "countdown.py" (
  echo 找不到 countdown.py，请将本脚本放在程序同一文件夹中。
  goto failed
)

if exist ".venv-build\Scripts\python.exe" goto ready
py -3 -c "import sys; assert sys.version_info >= (3, 10)" >nul 2>nul
if errorlevel 1 goto use_python
py -3 -m venv .venv-build
if errorlevel 1 goto failed
goto ready

:use_python
python -c "import sys; assert sys.version_info >= (3, 10)" >nul 2>nul
if errorlevel 1 (
  echo 请先安装 Python 3.10 或更高版本，包含 Tcl/Tk，并加入 PATH。
  goto failed
)
python -m venv .venv-build
if errorlevel 1 goto failed

:ready
set "BUILD_PYTHON=%CD%\.venv-build\Scripts\python.exe"
"%BUILD_PYTHON%" -c "import tkinter, sqlite3"
if errorlevel 1 goto failed
"%BUILD_PYTHON%" -m pip show PyInstaller >nul 2>nul
if not errorlevel 1 goto build
echo 正在安装打包工具，首次使用需要联网……
"%BUILD_PYTHON%" -m pip install PyInstaller
if errorlevel 1 goto failed

:build
echo 正在生成 countdown.exe……
"%BUILD_PYTHON%" -m PyInstaller --noconfirm --clean --onefile --windowed --name countdown --distpath "." --workpath "build" --specpath "build" "countdown.py"
if errorlevel 1 goto failed
if not exist "countdown.exe" goto failed
echo.
echo 打包成功：%CD%\countdown.exe
echo 数据库为 exe 同一文件夹中的 countdown.sqlite3，首次运行自动创建。
echo 打包不会覆盖已有数据库。分享时可将 exe 和数据库一起复制。
pause
exit /b 0

:failed
echo.
echo 打包失败，请查看上方错误信息。重新打包前请关闭 countdown.exe。
pause
exit /b 1

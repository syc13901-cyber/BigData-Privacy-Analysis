@echo off
chcp 65001 >nul
cd /d "%~dp0"
py -3.13 app.py
if errorlevel 1 (
  echo.
  echo 程序退出，错误码 %errorlevel%。请确认已安装 Python 3.13 及 requirements.txt 中的依赖。
  pause
)

@echo off
python "%~dp0main.py"
if %errorlevel% neq 0 pause

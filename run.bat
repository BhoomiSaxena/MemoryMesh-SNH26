@echo off
cd /d "%~dp0"
set MEMORYMESH_LOCAL=1
.venv\Scripts\python.exe -m streamlit run app.py
pause

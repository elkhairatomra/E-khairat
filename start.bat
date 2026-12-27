@echo off
cd /d "%~dp0"
set PY=py -3
%PY% -c "import sys; sys.exit(sys.version_info < (3, 11))" >nul 2>&1
if errorlevel 1 set PY=python
%PY% -c "import sys; sys.exit(sys.version_info < (3, 11))" >nul 2>&1
if errorlevel 1 (
    echo Python 3.11 ou plus recent est requis : https://www.python.org/downloads/
    echo Cochez "Add python.exe to PATH" pendant l'installation.
    pause
    exit /b 1
)
if not exist ".venv\Scripts\python.exe" %PY% -m venv .venv
if not exist ".venv\installed.ok" (
    echo Installation des bibliotheques, connexion internet requise une seule fois...
    ".venv\Scripts\python.exe" -m pip install -r requirements.txt
    if errorlevel 1 (
        echo L'installation a echoue. Verifiez internet et relancez.
        pause
        exit /b 1
    )
    echo ok> ".venv\installed.ok"
)
".venv\Scripts\python.exe" start_local.py
pause

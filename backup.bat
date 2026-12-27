@echo off
cd /d "%~dp0"
if not exist backups mkdir backups
".venv\Scripts\python.exe" deploy\backup.py umrah.db backups
pause

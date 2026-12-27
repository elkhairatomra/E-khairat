@echo off
rem Opens port 8000 for other devices on a private network. Run once.
net session >nul 2>&1
if errorlevel 1 (
    powershell -Command "Start-Process -FilePath '%~f0' -Verb RunAs"
    exit /b
)
netsh advfirewall firewall delete rule name="Umrah Registration" >nul 2>&1
netsh advfirewall firewall add rule name="Umrah Registration" dir=in action=allow protocol=TCP localport=8000 profile=private
pause

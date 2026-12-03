@echo off
REM Holt den neuesten Stand und startet den Dienst neu. Als Administrator ausfuehren.
cd /d "%~dp0.."
git pull
python -m pip install -q -r dashboard\requirements.txt
schtasks /End /TN "KI-Dashboard"
schtasks /Run /TN "KI-Dashboard"
echo Fertig.
pause

@echo off
REM Wird von der Windows-Aufgabe "KI-Dashboard" beim Rechnerstart ausgefuehrt.
cd /d "%~dp0.."
if not exist daten mkdir daten
python -m dashboard --kein-browser >> daten\dashboard.log 2>&1

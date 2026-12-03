<#
  KI-Dashboard – Einrichtung auf dem eigenen Windows-11-Rechner (Vollversion)

  Als Administrator ausführen, im Projektordner:
      powershell -ExecutionPolicy Bypass -File windows\installieren.ps1 -ChefPcIp 192.168.1.23

  Was das Skript macht:
    1. prüft Python und Git
    2. installiert die benötigten Pakete
    3. legt dashboard\.env an (falls noch nicht vorhanden)
    4. richtet die Windows-Aufgabe "KI-Dashboard" ein: startet beim Hochfahren, auch ohne Anmeldung,
       und startet bei einem Absturz automatisch neu
    5. Firewall: eingehend ist nur der PC von Hr. Koopman auf den Dashboard-Port erlaubt
#>
#Requires -RunAsAdministrator
param(
    [Parameter(Mandatory = $true)][string]$ChefPcIp,
    [int]$Port = 8443
)
$ErrorActionPreference = "Stop"
$Ordner = Split-Path -Parent $PSScriptRoot
Set-Location $Ordner

Write-Host "1/5 Prüfe Python und Git ..."
foreach ($p in @("python", "git")) {
    if (-not (Get-Command $p -ErrorAction SilentlyContinue)) {
        throw "$p ist nicht installiert oder nicht im PATH. Python bitte 'für alle Benutzer' installieren."
    }
}

Write-Host "2/5 Installiere Pakete ..."
python -m pip install -q -r dashboard\requirements.txt

Write-Host "3/5 Einstellungen ..."
$envDatei = Join-Path $Ordner "dashboard\.env"
if (-not (Test-Path $envDatei)) {
    Copy-Item (Join-Path $Ordner "dashboard\.env.example") $envDatei
    Write-Host "   dashboard\.env angelegt - bitte den Abschnitt VOLLVERSION ausfüllen (siehe windows\ANLEITUNG.md)." -ForegroundColor Yellow
}
# Nur Administratoren und SYSTEM dürfen die Einstellungen (Passwörter, API-Schlüssel) lesen
icacls $envDatei /inheritance:r /grant:r "*S-1-5-32-544:F" "*S-1-5-18:F" | Out-Null
New-Item -ItemType Directory -Force -Path (Join-Path $Ordner "daten") | Out-Null
icacls (Join-Path $Ordner "daten") /inheritance:r /grant:r "*S-1-5-32-544:(OI)(CI)F" "*S-1-5-18:(OI)(CI)F" | Out-Null

Write-Host "4/5 Autostart-Aufgabe ..."
$aktion = New-ScheduledTaskAction -Execute "cmd.exe" -Argument "/c `"$Ordner\windows\dienst.bat`"" -WorkingDirectory $Ordner
$ausloeser = New-ScheduledTaskTrigger -AtStartup
$einst = New-ScheduledTaskSettingsSet -StartWhenAvailable -RestartCount 999 -RestartInterval (New-TimeSpan -Minutes 1) `
         -ExecutionTimeLimit ([TimeSpan]::Zero) -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries
Register-ScheduledTask -TaskName "KI-Dashboard" -Action $aktion -Trigger $ausloeser -Settings $einst `
    -User "SYSTEM" -RunLevel Highest -Force | Out-Null

Write-Host "5/5 Firewall ..."
Get-NetFirewallRule -DisplayName "KI-Dashboard*" -ErrorAction SilentlyContinue | Remove-NetFirewallRule
New-NetFirewallRule -DisplayName "KI-Dashboard (nur PC Hr. Koopman)" -Direction Inbound -Protocol TCP `
    -LocalPort $Port -RemoteAddress $ChefPcIp -Action Allow | Out-Null
Set-NetFirewallProfile -All -Enabled True -DefaultInboundAction Block

Start-ScheduledTask -TaskName "KI-Dashboard"
Write-Host ""
Write-Host "Fertig. Das Dashboard startet jetzt und künftig bei jedem Hochfahren." -ForegroundColor Green
Write-Host "Protokoll: $Ordner\daten\dashboard.log"
Write-Host "Aufruf vom PC von Hr. Koopman: https://<IP dieses Rechners>:$Port"

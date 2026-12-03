<#
  KI-Dashboard – Einrichtung auf dem PC von Hr. Koopman

  Ausführen (normaler Benutzer reicht):
      powershell -ExecutionPolicy Bypass -File chef-pc-einrichten.ps1 -ServerIp 192.168.1.50 -Zertifikat .\dashboard.crt

  Was das Skript macht:
    1. vertraut dem Zertifikat des Dashboard-Rechners (keine Browser-Warnung mehr)
    2. legt eine Verknüpfung in den Autostart: Beim Anmelden öffnet sich das Dashboard im Browser
    3. legt dieselbe Verknüpfung auf den Desktop
#>
param(
    [Parameter(Mandatory = $true)][string]$ServerIp,
    [int]$Port = 8443,
    [string]$Zertifikat = ""
)
$ErrorActionPreference = "Stop"
$url = "https://${ServerIp}:$Port"

if ($Zertifikat) {
    Import-Certificate -FilePath $Zertifikat -CertStoreLocation Cert:\CurrentUser\Root | Out-Null
    Write-Host "Zertifikat importiert."
}

$inhalt = "[InternetShortcut]`r`nURL=$url`r`n"
$autostart = [Environment]::GetFolderPath("Startup")
$desktop = [Environment]::GetFolderPath("Desktop")
Set-Content -Path (Join-Path $autostart "KI-Dashboard.url") -Value $inhalt -Encoding ASCII
Set-Content -Path (Join-Path $desktop "KI-Dashboard.url") -Value $inhalt -Encoding ASCII

Write-Host "Fertig. Beim nächsten Anmelden öffnet sich $url automatisch." -ForegroundColor Green
Start-Process $url

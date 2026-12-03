# KI-Dashboard – Einrichtung der Vollversion (Windows 11)

Für die IT. Dauer ca. 1 Stunde, wenn die Zugänge (Schritt 3 und 4) vorliegen.

## Überblick

```
[san6-Server] ──► [Dashboard-Rechner, Windows 11] ──► [PC Hr. Koopman, Browser]
                         │
                         └──► Internet: nur Microsoft 365 und Claude-API
```

## 1. Netzwerk / Firewall

**Eingehend:** nur vom PC von Hr. Koopman auf Port **8443** (HTTPS). Alles andere gesperrt.
Das stellt `installieren.ps1` automatisch in der Windows-Firewall ein.

**Ausgehend** (bitte in der Netzwerk-Firewall freigeben, alles andere sperren):

| Ziel | Port | Wofür |
|---|---|---|
| san6-Server (Adresse von Hr. Koopman) | Port des san6-Webservice, meist 8084 | Daten aus san6 |
| `api.anthropic.com` | 443 | KI (Claude) |
| `graph.microsoft.com` | 443 | Mails und Kalender |
| `login.microsoftonline.com` | 443 | Anmeldung Microsoft 365 |
| `github.com`, `pypi.org`, `files.pythonhosted.org` | 443 | nur für Installation und Updates |

Hinweis: Die Windows-Firewall kann ausgehend nicht nach Namen filtern. Die ausgehende Sperre deshalb am Router bzw. in der Netzwerk-Firewall einrichten.

Steht der Rechner nicht im selben Netz wie san6 und der PC von Hr. Koopman (z. B. in Lgd): VPN-Verbindung dorthin.

## 2. Rechner vorbereiten

1. Windows 11 aktuell halten, BitLocker (Festplattenverschlüsselung) einschalten.
2. **Python 3.12** installieren (python.org): „Install for all users“ und „Add Python to PATH“ anhaken.
3. **Git** installieren (git-scm.com), Standard-Einstellungen.
4. Projekt holen (PowerShell als Administrator):
   ```
   cd C:\
   git clone https://github.com/Merlin5435/sanit-ts-dashboard.git KI-Dashboard
   ```

## 3. Zugang san6 (Hr. Koopman)

In san6 unter **Vorbereitung → API-Schnittstelle** ein neues System anlegen:
- Systemnummer und Passwort notieren
- nur diese Funktionen freigeben: `PING, TERMINE, AUFTRAEGE1, ABRECHNUNG1, ABRECHNUNG2, ABRECHNUNG3, REZEPTANFORDERUNGEN, WIEDERVORLAGEN, OFFENEORGAS, INKASSO1, EINKAUF5, RECHNUNGEN`
- falls „erlaubte IPs“ genutzt werden: IP des Dashboard-Rechners eintragen
- Server-Adresse, Company, Product und Mandant notieren (stehen in der URL des Webservice)

## 4. Zugang Microsoft 365 (Admin)

1. Im **Entra Admin Center** → App-Registrierungen → **Neue Registrierung**, Name „KI-Dashboard“.
2. **API-Berechtigungen** → Microsoft Graph → **Anwendungsberechtigungen**: `Mail.Read` und `Calendars.Read` → **Administratorzustimmung erteilen**.
3. **Zertifikate & Geheimnisse** → neuer geheimer Clientschlüssel → Wert notieren.
4. Notieren: **Verzeichnis-ID (Tenant)**, **Anwendungs-ID (Client)**, **geheimer Schlüssel**.
5. **Zugriff nur auf das Postfach von Hr. Koopman** beschränken (Exchange Online PowerShell):
   ```
   New-DistributionGroup -Name "KI-Dashboard-Postfach" -Type Security -Members koopman@FIRMA.de
   New-ApplicationAccessPolicy -AppId <Anwendungs-ID> -PolicyScopeGroupId "KI-Dashboard-Postfach" -AccessRight RestrictAccess -Description "KI-Dashboard nur Postfach Koopman"
   ```
   (Alternativ über „RBAC für Anwendungen“ in Exchange Online.)

## 5. Einstellungen eintragen

`C:\KI-Dashboard\dashboard\.env` öffnen (wird in Schritt 6 aus der Vorlage angelegt, falls noch nicht da).
Im Abschnitt **VOLLVERSION** das `#` vor jeder Zeile entfernen und ausfüllen:
- `DASHBOARD_PASSWORT` – langes Passwort, das Hr. Koopman im Browser eingibt
- `DASHBOARD_ADRESSE` – IP-Adresse dieses Rechners
- `SAN6_…` – aus Schritt 3
- `GRAPH_…` – aus Schritt 4
- `CHEF_POSTFACH`, `CHEF_SAN6_NUMMER`
- `ANTHROPIC_API_KEY` – Claude-Schlüssel des Firmenkontos (console.anthropic.com, mit Ausgabenlimit)

Den Testteil oben (`DASHBOARD_MODUS=test`, `DASHBOARD_PORT=8090`) löschen.

## 6. Installieren

PowerShell **als Administrator**:
```
cd C:\KI-Dashboard
powershell -ExecutionPolicy Bypass -File windows\installieren.ps1 -ChefPcIp <IP des PCs von Hr. Koopman>
```
Danach läuft das Dashboard und startet bei jedem Hochfahren automatisch, auch ohne Anmeldung.
Protokoll: `C:\KI-Dashboard\daten\dashboard.log`

Kurz prüfen: im Protokoll muss „KI-Dashboard (Vollversion) läuft“ und „KI: verbunden“ stehen.

## 7. PC von Hr. Koopman

1. Datei `C:\KI-Dashboard\daten\zertifikat\dashboard.crt` vom Dashboard-Rechner auf seinen PC kopieren
   (entsteht beim ersten Start).
2. Auf seinem PC (PowerShell, normaler Benutzer):
   ```
   powershell -ExecutionPolicy Bypass -File chef-pc-einrichten.ps1 -ServerIp <IP Dashboard-Rechner> -Zertifikat .\dashboard.crt
   ```
   Das Skript liegt im Projekt unter `windows\chef-pc-einrichten.ps1`.
3. Beim ersten Öffnen fragt der Browser nach Benutzer und Passwort: Benutzer beliebig, Passwort = `DASHBOARD_PASSWORT`. Der Browser kann es sich merken.

Ab dann öffnet sich das Dashboard bei jeder Anmeldung automatisch.

## Updates

Auf dem Dashboard-Rechner `windows\aktualisieren.bat` **als Administrator** ausführen.
Holt den neuesten Stand und startet den Dienst neu.

## Datensicherung

Sichern: `C:\KI-Dashboard\dashboard\.env` (Zugangsdaten) und `C:\KI-Dashboard\daten\` (Verlauf, Erledigt-Status).
Beides enthält vertrauliche Daten – nur verschlüsselt sichern.

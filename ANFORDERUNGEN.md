# KI-Dashboard – Anforderungen (Stand 10.12.2026)

KI-Dashboard für Hr. Koopman (Chef, Sanitätshaus). Holt Daten aus san6 (TopM) und Microsoft 365,
eine KI (Claude) sortiert sie nach Wichtigkeit. Code: `dashboard/` (Python/Flask), Testwelt mit
simulierten Daten: `dashboard/testwelt/`, Einrichtung Windows: `windows/ANLEITUNG.md`.

## So soll es sein
- **Kacheln, nach Wichtigkeit sortiert:**
  1. Termine heute (Outlook + san6) und Postfach (Outlook) – ganz oben
  2. „Am wichtigsten heute“ (von der KI sortiert, groß) und Assistent (klein, Fragen stellen)
  3. Hotline-Anliegen, offene Patientenrechnungen, Abrechnungsstatus / offene Abrechnungen
  4. Offene KVs, eingereichte KVs älter als 3 Wochen, offene Aufträge
  5. Kranke Mitarbeiter / Mitarbeiter im Urlaub
  6. Mahnungen Stufe 3 + 4
  7. KI-Telefonie: Anzahl Anrufe + Zufriedenheit
  8. Rezeptprüfung (Absetzungsgründe neuer Verordnungen), Abgleich Rezepte ↔ Abrechnungen, Absetzungen der letzten 3 Wochen
- **Kacheln verschiebbar und in der Größe änderbar** (wie Apps auf Android), Anordnung wird gespeichert, „Anordnung zurücksetzen“.
- **Winziger Hell/Dunkel-Schalter** oben rechts (Sonne/Mond).
- **Design:** schlicht, ruhig, warm (wie Claude), kompakt. „Am wichtigsten heute“ darf nicht die halbe Seite füllen.
- **KI-Texte:** kurze Sätze, keine langen Satzketten.
- **Täglicher Abgleich um 5 Uhr**, Dashboard öffnet sich automatisch beim Anmelden am PC des Chefs.
- **Läuft auf eigenem, abgeschottetem Windows-11-Rechner.** Nur Verbindungen zu san6, Microsoft 365, Claude-API und zum PC des Chefs. Passwort + HTTPS.
- **Nur sein Postfach und Kalender**, nur lesen.
- **Datenschutz:** An die KI nur Kürzel statt Patientennamen. Keine Diagnosen, Versichertennummern, Telefonnummern, Geburtsdaten. Krank/Urlaub ohne Grund. Rezeptprüfung mit Diagnosen läuft nur lokal.
- **Idee für später:** KI entwirft Antworten auf offene Mails, senden nur nach Freigabe per Klick.

## So soll es NICHT sein
- Keine Kacheln für Umsatz/Controlling, fehlende Rezepte oder Orgas (die KI darf solche Punkte aber in „Am wichtigsten heute“ einsortieren).
- Keine Ampel-Spalten- oder Karten-Darstellung für „Am wichtigsten heute“ (abgelehnt).
- Keine harten Wortgrenzen für KI-Texte, Inhalte nicht ohne Rückfrage kürzen.
- Design oder Texte nicht ungefragt umbauen – erst Beispiele zeigen, dann entscheiden lassen.
- Keine offenen Forderungen an Krankenkassen (liefert die san6-API nicht).
- Keine echten Patientendaten in der Testversion.

## Arbeitsweise
- Antworten auf Deutsch, kurz, nur so lang wie nötig.
- Kommunikation mit dem Chef nur per E-Mail, daher Fragen sammeln und nur das Nötigste fragen.
- Änderungen über GitHub; auf dem PC startet `start.bat` (holt Updates automatisch).

## Noch offen
- Was ist „Offene B… in TOP-M“ (Handschrift unklar)?
- Anbieter der KI-Hotline; Quelle für Anrufzahlen/Zufriedenheit
- Quelle der Absetzungen (san6-Bericht oder Export der Abrechnungsstelle)
- Statusnummern für KV und Mahnstufe 3/4 in san6; stehen Urlaub/Krank im TopM-Timer?
- san6-API-Zugang und Microsoft-365-App-Registrierung (siehe `windows/ANLEITUNG.md`)

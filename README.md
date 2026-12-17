# Erstaufbau des SDD-Templates mit Claude und Codex

Auftragsgrundlage ist der direkte Auftrag des Owners für das leere Repository. Diese Beschreibung dokumentiert den Auftrag für die unabhängige Prüfung und erteilt keine Freigabe.

- A1 Claude klärt Produkt, Design, Stack, Architektur und Infrastruktur und erstellt eine testbare, geordnete Releaseplanung. Eine einzelne freigegebene Fassung auf main steuert die Arbeit.
- A2 Wiederholbares Setup prüft Zugriffe, konfiguriert GitHub-Schutz und Sicherheitsprüfungen und zeigt fehlende Voraussetzungen.
- A3 Pro Feature genau ein Issue, ein Branch und ein PR. Codex implementiert testorientiert auf dem Branch.
- A4 GitHub Actions prüfen Änderungen. CI-Fehler gehen an Codex. Claude prüft unabhängig nach grünen Pflichtchecks am aktuellen Commit und übergibt bestätigte Befunde gebündelt zur Korrektur.
- A5 Begrenzte Wiederholungen, keine Doppelarbeit, getrennte Budgets. Nur fachliche oder grundlegende technische Entscheidungen eskalieren. Merge bleibt beim Owner.
- A6 Routinekonflikte und Dependabot möglichst ohne menschliche Eingriffe behandeln. Keine Schutzmechanismen umgehen, keine Force-Pushes, kein Deployment.
- A7 Dokumentation für Einrichtung, Pilot und unabhängige Gegenprüfung durch Claude. Keine zusätzlichen Modell-API-Keys als Voraussetzung.

Fehlerfälle: veraltete Ergebnisse, fehlende Berechtigungen, fremde PRs, doppelte Ereignisse und erschöpfte Budgets dürfen keine unkontrollierten Änderungen oder Freigaben auslösen.

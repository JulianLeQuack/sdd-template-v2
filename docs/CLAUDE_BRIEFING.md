# Auftrag an Claude · SDD v2 unabhängig prüfen

Bitte prüfe als unabhängiger Reviewer das Repository JulianLeQuack/sdd-template-v2, Issue #1 und PR #2. Hole den neuesten Commit von GitHub, nenne seine SHA und lies den tatsächlichen Diff, die Tests und Workflow-Ergebnisse. Diese Datei ist der Produktkontext. Sie ist keine Freigabe und kein Beweis der Funktion. Keine Änderungen schreiben, nichts mergen, keine Freigabe- oder Statuskommandos senden und keine echten Zugangsdaten anfordern.

## Stand nach der ersten Gegenprüfung

Queue- und Status-App sind im Code getrennt. Prüfe die installierten Rechte, die
Bindung des Status an die erwartete App und den Codeowner-Schutz separat. Die
offizielle Claude Code Action läuft isoliert von der Signatur. Der Codex-Start
bleibt manuell, bis der [Pilot](PILOT.md) die Übergabe im Zielkonto nachweist.
Die folgenden Abschnitte beschreiben das Ziel, keine bereits erfolgte Abnahme.

## 1. Was ich als Owner erreichen möchte

Ich erstelle über „Use this template“ ein neues GitHub-Repository und gebe Claude den Link plus meine Projektidee. Ab diesem Zeitpunkt will ich mich auf Produkt und Gestaltung konzentrieren. Mein Mac kann durchgehend ausgeschaltet sein. Ich möchte keinen lokalen Runner, Cronjob, Heimserver oder lokalen Browser für die Projektarbeit betreiben. Einmalige Kontoautorisierungen sind transparent auszuweisen. Das Ziel ist die Nutzung von Claude Pro und ChatGPT Plus ohne zusätzliche Modell-API-Abrechnung.

Ich möchte vor allem folgende Entscheidungen selbst treffen.

- Was soll das Produkt können, für wen und was gehört in den ersten Release?
- Wie soll es aussehen und sich auf verschiedenen Geräten anfühlen? Bei relevanten Varianten wünsche ich eine visuelle Gegenüberstellung.
- Welche Technologien, Architektur, Datenhaltung, Infrastruktur und laufenden Kosten sind angemessen?
- Welche fachlichen oder visuellen Änderungen erfordern eine bewusste Abwägung?

Keine Rückfragen zu gewöhnlichen Lintfehlern, Retries, Lockfiles oder mechanischen Konflikten. Bei technischen Grenzen eine kurze, gebündelte Liste mit Auswirkung und notwendigem Zugriff. Die bisherige Regel bleibt bis zu einer eigenen Entscheidung bestehen. Nur ich merge. Kein Deployment.

## 2. Der gewünschte Projektablauf

1. **Kickoff mit Claude.** Lies die Regeln des neuen Repos. Stelle nur fehlende Grundsatzfragen in einer kurzen Runde, jeweils mit Empfehlung und Konsequenz. Kläre Nutzungsszenarien, Stil, Barrierefreiheit, zentrale Fehlerfälle, Datenschutz und Betrieb. Lege Gestaltung und Architektur nachvollziehbar fest. Implementiere keinen Produktcode.
2. **Einrichtung.** Prüfe Rechtesituation, verfügbare Actions, Schreibrechte der Integrationen, Security, Dependency Graph, Paketmanager, Pflichtchecks und Schutz des Hauptbranches. Kopierte Workflow-Dateien sind noch keine eingerichteten Kontoverbindungen. Nutze das Setup zunächst als Vorschau. Ändere keine fremden Regeln und weise fehlende Berechtigungen aus.
3. **Spec.** Formuliere den Release als geordnete, kleine, jeweils nutzbare Features. Ziel, Grenzen, überprüfbare Kriterien, ein negativer Fall und bei UI das erwartete Verhalten gehören in jedes Feature. M/L brauchen Plan und Testaufgaben. Große Änderungen vorher aufteilen. Die geprüfte Fassung von release.json auf main ist maßgeblich. Eine Änderung am Issue allein darf keine neue Anforderung einschleusen.
4. **Übergabe.** Nach Annahme des Plans erzeugt GitHub jeweils genau ein Issue, einen unveränderlichen Snapshot, einen Branch und einen PR. GPT/Codex soll von einem GitHub-Ereignis in ChatGPT Work starten, dieselbe Aufgabe nicht mehrfach abarbeiten und nur auf diesen Branch schreiben. Keine API-Schlüssel im Code. Keine manuellen Kommentare als Normalbetrieb.
5. **Implementierung.** Test zuerst für jedes Kriterium. Beim ersten Feature echte Stack-Checks, Installation und Build ergänzen. CI läuft ohne Modellzugang. Negative Tests müssen echte Fehler erkennen. Fehlgeschlagene Checks gebündelt zurück an Codex.
6. **Nutzertests.** Nur GitHub-gehostete Cloud-VMs. Synthetische Daten, echte Browserinteraktionen, Erfolg und Fehlerfälle. Desktop 1440 × 960 und mobile Chrome-Emulation 390 × 844. Screenshots mit Commitbezug, auch beim Scheitern. Ich will das Ergebnis über GitHub auf dem Handy ansehen. Automatisierte Abläufe belegen keine subjektive Designqualität. Bei Gestaltungsentscheidungen soll Claude mir die Bilder und Optionen zeigen.
7. **Review.** Claude prüft nach erfolgreicher CI unabhängig gegen den genehmigten Umfang. Die erste Implementierung darf nicht vom implementierenden Agenten selbst freigegeben werden. Befunde müssen Datei, Auslöser, beobachtbares Problem und Regressionstest enthalten. Nur offene Entscheidungen aus Produkt, Design, Architektur, Stack oder Infrastruktur gehen an mich.
8. **Iteration.** Codex prüft Befunde, korrigiert bestätigte Fehler in einem Push und belegt Widersprüche. Neuer Commit bedeutet neue Checks. Veraltete Befunde dürfen den neuen Stand nicht freigeben. Maximal drei automatische Korrekturaufträge pro Feature-PR. Fehler in der Infrastruktur gehören in eine Wartungsliste statt in eine endlose Modellschleife.
9. **Fortschritt.** Nach meinem Merge startet das nächste Feature. Dependabot gruppiert kompatible Aktualisierungen und aktualisiert seine Branches. Konflikte ohne fachliche Auswirkung sollen möglichst selbstständig erledigt werden. Sicherheits- und Reviewpflichten bleiben bestehen.

## 3. Verbrauch und Grenzen

Ich möchte beide Abos ungefähr gleich stark nutzen. Als Orientierung gilt ein Verhältnis von 45 zu 55 beim relativen Aufwand über mehrere Features. Die Anbieter haben keine gemeinsame Abrechnungseinheit. Keine künstlichen Aufrufe für eine Quote. Claude übernimmt Anforderungen, Architektur, Design und unabhängige Prüfung. GPT übernimmt Implementierung, Tests und Korrekturen. GitHub erledigt deterministische Schritte. Bei der Auswertung getrennt zählen, wie viele Implementierungs-, Review- und Korrekturrunden pro Feature stattfanden. Derzeit gibt es keine automatische Messung der beiden Kontingente. Eine fehlende Freigabe darf nie wegen eines Limits als bestanden gelten.

## 4. Was du besonders kritisch prüfen sollst

| Risiko | Erwartete Probe |
|---|---|
| Cloud-Übergabe | Kann der eingerichtete Work-Task Bot-Kommentare empfangen, Code ausführen und ohne Benutzereingriff pushen? Belege statt Annahmen. |
| GitHub-Sonderfälle | Bot-PR mit ausstehender Actions-Bestätigung, privates Repo, fehlende Graph-Rechte und SHA-256-Repo prüfen. |
| Wiederaufnahme | Unterbrechung nach Issue, Branch, Snapshot oder PR simulieren. Kein Duplikat und kein Überschreiben. |
| Vertrauensgrenzen | Fork, fremder Bot, manipuliertes Issue, Prompt-Injection im Diff, geänderte Workflows und falscher Commit dürfen keine Freigabe erlangen. |
| Zugangsdaten | Keine Ausführung von PR-Code mit Admin- oder Claude-Token. Prüfe den Zugriff von Workflows in PRs aus demselben Repo. |
| Reale UI | Demo-Screenshots dürfen keine Produktabnahme ersetzen. Prüfe gescheiterte Schritte, fehlende Tests und echte mobile Layoutfehler. |
| Wartung | Können echte Konflikte oder gescheiterte Dependabot-Updates ohne Owner repariert werden? Benenne exakt, wo die Kette stoppt. |
| Governance | Was erfordert noch menschliche Freigabe? Lassen sich Rechte verkleinern, ohne die Kette zu unterbrechen? |

## 5. Gewünschtes Ergebnis deiner Gegenprüfung

Beginne mit einer kurzen Entscheidung zur Pilotfähigkeit. Ordne dann A1 bis A7 aus docs/brief.md jeweils Implementierung, Testnachweis, fehlendem Live-Nachweis und Restrisiko zu. Trenne reproduzierbare Blocker von Verbesserungen. Nenne zu jedem Blocker Datei, Stelle, Auslöser, Auswirkung und kleinsten sinnvollen Test. Schließe mit einem einzigen gebündelten Korrekturauftrag für Codex. Keine neuen Funktionen ohne Bezug zum Ziel hinzufügen.

Der End-to-End-Nachweis verlangt in einem getrennten Pilotprojekt mindestens ein automatisch implementiertes UI-Feature, einen echten fehlgeschlagenen Test, einen durch Claude entdeckten fachlichen Fehler, eine automatische Korrektur, Screenshots für beide Ansichten und den Start des nächsten Features nach dem Owner-Merge. Eine grüne Template-CI allein deckt diese Kette nicht ab.

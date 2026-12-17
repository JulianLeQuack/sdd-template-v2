# SDD v2 · Vom Produktwunsch zum geprüften Pull Request

Claude plant und prüft unabhängig. GPT/Codex implementiert. GitHub Actions führt
die Tests auf gehosteten VMs aus. Der Owner entscheidet über Umfang und Merge.
Kein laufender Mac, eigener Server oder lokaler Browser nötig.

**Für die Gegenprüfung dieses Templates** [Briefing für Claude](docs/CLAUDE_BRIEFING.md)
und [Auftragsgrundlage](docs/brief.md). Die Browserdemo beweist die CI-Kette.
Für den vollständigen Nachweis braucht es ein separates Projekt mit verbundenen Konten.

## Ein Projekt starten

Nach Übernahme des Template-PRs auf main „Use this template“ verwenden.
Ein neues persönliches GitHub-Repo mit Standardbranch main anlegen.
Zugriffe nur für das neu erstellte Repo erteilen. Dann in Claude Code in der Cloud:

> Mein Repo ist https://github.com/OWNER/REPO. Meine Idee ist …
> Lies CLAUDE.md. Kläre mit mir die wesentlichen Produkt-, Design-, Stack- und
> Architekturfragen. Prüfe die Cloud-Einrichtung und erstelle einen Plan-PR
> mit der ersten lieferbaren Version. Nenne fehlende Berechtigungen gesammelt.

Die aktive Planung ist [release.json im Beispiel](examples/release.json) im
Wurzelverzeichnis des neuen Repos. Projektentscheidungen bleiben innerhalb eines
laufenden Features stabil. Vergib neue IDs für Änderungen. Nur der Owner übernimmt
den geprüften Plan nach main. Kein Releaseplan im Template selbst.

## Einmalig je Projekt verbinden

1. **GitHub.** Aktiviere Issues, Actions und die Erstellung von PRs durch Actions.
   Verbinde das Repo mit Claude und ChatGPT Work. Prüfe den Dependency Graph
   unter den Sicherheitseinstellungen. Bei öffentlichen Repos nach erfolgreichem
   Graph-Test die Actions-Variable `SDD_REQUIRE_GRAPH=true` setzen. Dann blockiert
   auch ein HTTP 403. Ohne die Variable erscheint bei 403 eine Warnung. Auf
   jedem PR bleiben der OSV-Vergleich und Gitleaks Pflicht. Persönliches Konto
   vorausgesetzt. Für Organisationen kann Gitleaks eine Lizenz benötigen.
2. **Claude.** Erstelle das GitHub-Environment `sdd-review` und beschränke es auf
   den Branch main. Hinterlege dort ausschließlich das Secret
   `CLAUDE_CODE_OAUTH_TOKEN` für das eigene Abo. Erzeuge es einmal in einer
   vertrauenswürdigen angemeldeten Claude-Code-Sitzung mit `claude setup-token`.
   Auch dafür ist eine eigene sichere Cloud-Shell möglich. Kein Token im Chat,
   in einem öffentlichen Codespace-Log oder im Repository. Die Review-VM liest
   nur den Diff und den Auftrag. Sie führt keinen PR-Code aus.
3. **ChatGPT Work.** Richte die Aufgabe aus [CODEX_HANDOFF.md](prompts/CODEX_HANDOFF.md)
   für genau OWNER/REPO ein. Trigger GitHub-PR, Titel enthält `[SDD]`,
   neue Kommentare **einschließlich Bot-Kommentaren**, keine Benachrichtigung
   für jeden Push. Die Aufgabe muss GitHub-Lese- und Schreibzugriff besitzen.
   Ein Ereignis allein garantiert keine unbeaufsichtigten Schreibrechte. Prüfe
   diese im Pilot. Die Aufgabe wird nicht mit dem Template kopiert.
4. **Schutz.** Prüfe zuerst CI und den echten Claude-Status mit einem Plan-PR.
   Vor dessen Merge alle vier Checks verpflichtend machen. Entweder manuell
   oder mit **Actions → Configure repository**. Für den Workflow ein zweites,
   auf main beschränktes Environment `sdd-setup` anlegen. Nur dort einen
   kurzlebigen, auf das neue Repo begrenzten Adminzugriff als `SDD_ADMIN_TOKEN`
   bereitstellen. Er benötigt u. a. Administration und die Berechtigungen der
   verwendeten Security-Endpunkte. Erst Vorschau, dann nach Prüfung `apply`.
   Token anschließend entfernen. Teilweise angewandte Änderungen bleiben bei
   einem API-Fehler bestehen. Bei bestehenden abweichenden Regeln stoppt das Skript.
   Ohne Admin-Token die in [bootstrap.py](scripts/bootstrap.py) aufgelisteten
   Einstellungen in GitHub setzen. Nie einen Modell-API-Key dafür verwenden.

Pflichtchecks sind **check**, **security**, **browser**, **claude-review**.
Das Ruleset verlangt einen aktuellen PR, sperrt Löschung und Force-Push.
Für Solo-Owner sind null zusätzliche GitHub-Reviews eingestellt. Der Owner
klickt selbst auf Merge. Die Software erzwingt keine personengebundene Merge-
Berechtigung für weitere Schreibberechtigte. Verwende nur vertrauenswürdige
Schreibkonten. Workflows mit Schreibrechten können Statuskontexte nachahmen.
Private Accounts und eingeschränkte Tarife können einzelne Funktionen ausschließen.

## Was automatisch geschieht

| Ereignis | Aktion und Grenze |
| --- | --- |
| Plan auf main oder manueller Lauf von Release queue | Erstes offenes Feature als Issue, Snapshot und PR anlegen. Kein Force-Push. |
| Bot-Kommentar mit build und SHA | Die verbundene Work-Aufgabe verifiziert den Auftrag und implementiert auf dem Branch. |
| Push im PR | CI läuft ohne Modell-Secrets. Ein reiner Snapshot ist noch kein Produkt und erfüllt die Produktchecks nicht. GitHub kann für bot-erzeugte PRs eine einmalige Bestätigung verlangen. |
| Rote CI am implementierten Feature | Technischer Korrekturauftrag ohne Modellreview. Bei fehlenden Checks wartet die Kette. |
| Grüne CI | Independent review auf dem Standardbranch prüft bis zu 48.000 Diff-Zeichen, nur für interne, identifizierte PRs. |
| BLOCKED | Befunde und Link zum Artefakt. Maximal drei fix-Aufträge je Feature-PR, einschließlich CI-Fixes. |
| DECISION | Offene Grundsatzfrage im PR, keine automatische Umsetzung. |
| PASS | Status gilt nur für den geprüften Commit. Menschlicher Merge startet die nächste Runde. |
| Hauptbranch fortgeschritten | Release queue versucht ein konfliktfreies Branch-Update oder fordert bei erkanntem Konflikt technische Hilfe an. Bei unbekanntem Mergezustand erneut starten. |
| Abhängigkeiten | Dependabot gruppiert kompatible Actions-Updates und aktualisiert seine Branches. Für Projektpakete Ökosystem ergänzen. Defekte Wartungs-PRs werden nicht ungeprüft gemergt. |

**Wiederanlauf.** Bei Unterbrechung Release queue erneut starten. Bei abgelaufenem
Claude-Token Zugang erneuern und Independent review erneut ausführen. Nach einem
verlorenen Codex-Ereignis dieselbe Aufgabe in Work erneut anstoßen. Vor einem
erneuten Push den Head prüfen. Für ein bewusst geschlossenes, ungemergtes
Feature den Auftrag prüfen und denselben PR wieder öffnen. Kein automatischer
Scope-Wechsel und kein unbegrenzter Retry bei Konto- oder Rechteproblemen.

## Browsernachweise

**Actions → CI → Artifacts → screenshots-&lt;commit&gt;** enthält für sieben Tage
PNG-Dateien und report.txt. Der Review-Kommentar verlinkt den Download.
Für einen echten UI-Auftrag übernimmt `project.mk` die Ziele setup, check und
serve. Die App muss auf 127.0.0.1:4173 erreichbar sein. Codex legt pro UI-Feature
`journeys/<id>.json` an. [Beispiel](examples/demo.json) mit fill, click, expect,
reload und optional capture. Verwende nur synthetische Daten. Screenshots in
öffentlichen Projekten sind keine vertraulichen Dokumente.

Ohne release.json läuft nur die Leselisten-Demo. Im Projekt laufen alle vorhandenen
Journeys in Chrome in getrennten Desktop- und Mobilkontexten, auch nach Fehlern.
Backend-only Projekte erhalten einen Hinweis statt erfundener Screenshots.
Bei einem Startfehler vor dem Browser kann kein Bild entstehen. Die visuelle
Beurteilung übernimmt der Owner. Das Textreview sieht keine PNGs.

## Betrieb und Pilot

- Für jede neue Funktion ein nachweisbarer Negativtest und mindestens ein Test je
  Kriterium. M/L mit `make feature-check FEATURE=specs/<id>`.
- `make setup` und `make check` testen Steuerung und Projekt. UI ausschließlich
  in GitHub Actions. Keine produktiven Daten, kein Deployment.
- Keine automatische Gleichverteilung der Abo-Kontingente. Der Ablauf spart
  Claude-Aufrufe bei roter CI und bündelt Korrekturen. Vergleiche nach fünf
  Features die Auslastung beider Abos und die Zahl der Korrekturrunden.
- Pilot mit der Leseliste als echtem Projekt, mindestens einem echten negativen
  Test, einem unabhängigen Review, einer Korrektur und einer zweiten Funktion
  durchführen. Erst danach als unbeaufsichtigten Ablauf einplanen.

[ChatGPT-Ereignisaufgaben](https://help.openai.com/en/articles/10291617-tasks-in-chatgpt) ·
[Claude in GitHub Actions](https://code.claude.com/docs/en/github-actions) ·
[GitHub-Ereignisse und Berechtigungen](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/trigger-a-workflow)

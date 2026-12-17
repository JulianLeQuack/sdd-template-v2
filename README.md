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

**Aktueller Modus: manueller Codex-Start in der Cloud.** Für einen neuen Auftrag
oder eine Korrektur den bestehenden PR mit [CODEX_HANDOFF.md](prompts/CODEX_HANDOFF.md)
in Work öffnen. Automatisches Schreiben erst nach erfolgreichem
[30-Minuten-Pilot](docs/PILOT.md) einplanen. Unterstützte GitHub-Ereignisse und
unbeaufsichtigte Schreibrechte sind zwei getrennte Voraussetzungen.

### 1. GitHub-Identitäten

Aktiviere Issues und Actions im persönlichen Repo mit Standardbranch main.
Lege zwei getrennte GitHub Apps an, deaktiviere unbenötigte Webhooks und installiere
sie nur auf dem Ziel-Repo. Hinterlege die angegebenen Actions-Variablen auf
Repository-Ebene. Slug ist der Name aus der App-URL ohne `[bot]`. Verwende die
numerische App-ID, keine Client- oder Installations-ID.

| App | Repository-Berechtigungen | Variablen | Environment und Secret |
| --- | --- | --- | --- |
| Queue | Contents, Issues und Pull requests jeweils write | SDD_QUEUE_APP_ID, SDD_QUEUE_SLUG | sdd-queue · SDD_QUEUE_PRIVATE_KEY |
| Status | Commit statuses und Issues jeweils write | SDD_REVIEW_APP_ID, SDD_REVIEW_SLUG | sdd-status · SDD_REVIEW_PRIVATE_KEY |

Die Apps benötigen außer dem automatisch gewährten Metadata-Lesezugriff keine
weiteren Rechte. Kein Workflows-Schreibrecht, kein Ruleset-Bypass. Nur ein
kurzlebiges Installationstoken der Queue-App schreibt Branches und PRs. Das
vermeidet die zusätzliche Bestätigung bei vom eingebauten GITHUB_TOKEN
erzeugten PR-Ereignissen. Kein Rückfall auf den eingebauten Schreibtoken.

**Vor dem Speichern der Secrets** alle vier Environments sdd-queue, sdd-status,
sdd-review und sdd-setup auf den Branch main beschränken, keine Tags zulassen.
Schlüssel nur als Environment-Secrets, nie im Repo, im Chat oder in PR-Jobs.
Bei fehlender Environment-Isolation keinen unbeaufsichtigten Einsatz starten.
Zugriffe von ChatGPT und Claude auf das Projekt beschränken. Für Codex weder
Workflows noch Commit statuses zum Schreiben zulassen. Falls die installierte
Integration ihre Rechte fest vorgibt und diese darüber hinausgehen, ist diese
Anforderung nicht nachgewiesen. Keine Rechteerweiterung als Workaround.
Nur vertrauenswürdigen Personen Schreibzugriff erteilen.

### 2. Claude und unabhängige Prüfung

Im Environment sdd-review ausschließlich `CLAUDE_CODE_OAUTH_TOKEN` für das eigene
Abo hinterlegen. Einmalig über `claude setup-token` in einer vertrauenswürdigen
angemeldeten Claude-Code-Sitzung erzeugen, etwa in einer geschützten Cloud-Shell.
Ablaufdatum und Zuständigkeit außerhalb des Repos erfassen. Vor Ablauf, bei
Kontowechsel oder Verdacht auf Verlust neuen Token erzeugen, Secret ersetzen,
Testreview prüfen und alte Berechtigung beim Anbieter widerrufen. Nur das
GitHub-Secret zu löschen widerruft den Token nicht.

Die offizielle Claude Code Action erhält ein lesendes GitHub-Token und die
Werkzeuge Read, Grep und Glob. Sie sieht die vertrauenswürdige main-Version,
die Spec, den vollständigen Diff, Dateinamen und bestätigte Checknamen. Kein
PR-Body, keine Ausführung von PR-Code, kein Zugriff auf den Status-Schlüssel.
Der Modellaufruf läuft auf einer eigenen VM. Ein zweiter Job prüft Schema und
Head, bevor die Status-App das Ergebnis schreibt. Der Status bleibt bei
Quota-, OAuth- oder Antwortproblemen pending. Nach Reset oder Rotation den
**gesamten** Lauf Independent review erneut starten. Keine automatische
Zusatzabrechnung einplanen. Prompt-Injection bleibt ein Risiko für das
fachliche Urteil. Der Owner prüft die Belege und entscheidet über den Merge.

### 3. Schutz und Pilot

- Passe [.github/CODEOWNERS](.github/CODEOWNERS) vor dem Aktivieren an das
  neue Konto an. Änderungen an geschützten Dateien brauchen ein explizites
  Codeowner-Review. Ein Merge-Klick ersetzt dieses Review nicht. Wenn du solche
  PRs selbst erstellst, muss ein zweiter berechtigter Codeowner eingetragen
  sein. Keine Selbstfreigabe. Unter Solo-Bedingungen solche PRs über eine
  andere vertrauenswürdige Identität einreichen lassen.
- Führe erst den isolierten Übergabetest und dann einen echten Plan-PR mit
  unabhängiger Prüfung durch. Prüfe, dass die Status-App das Urteil erzeugt hat.
  Vor dem produktiven Plan-Merge die Pflichtchecks einrichten. Im Environment
  sdd-setup dafür einen kurzlebigen, auf das Ziel-Repo begrenzten Adminzugriff
  als `SDD_ADMIN_TOKEN` hinterlegen. Er benötigt Administration und die
  Berechtigungen der verwendeten Security-Endpunkte. **Actions → Configure
  repository** zuerst als Vorschau ausführen, anschließend nach Prüfung mit
  `apply`. Admin-Secret danach wieder entfernen. Bei API-Fehlern bleiben
  vorherige erfolgreiche Änderungen bestehen.
- Ohne Admin-Token die Einstellungen aus [bootstrap.py](scripts/bootstrap.py)
  manuell setzen. Abweichende bestehende Rulesets werden nie überschrieben.
  Bei Migration in sdd-v2 für claude-review explizit die Status-App als Quelle
  wählen und Codeowner-Review aktivieren. Vor Freigabe den tatsächlichen
  Ruleset-Zustand prüfen. Ein früheres ungepinntes Ruleset reicht nicht.
- Pflichtchecks sind **check**, **security**, **browser**, **claude-review**.
  Die letzte Quelle ist per integration_id an die Status-App gebunden. Die
  Regeln verlangen einen aktuellen PR und sperren Löschung und Force-Push.
  Die Beschränkung „nur der Owner mergt“ ist eine Projektregel und erfordert
  entsprechend eingeschränkte Schreibberechtigungen.
- Prüfe den Dependency Graph. Für öffentliche Repos nach erfolgreichem
  Graph-Test die Actions-Variable `SDD_REQUIRE_GRAPH=true` setzen. Dann
  blockiert auch HTTP 403. Sonst löst 403 eine Warnung aus. OSV-Vergleich
  und Gitleaks bleiben für PRs Pflicht. Für Organisationen kann Gitleaks eine
  Lizenz benötigen. Bei privaten Repos sind Tarifgrenzen zu beachten.

## Ablauf und Grenzen

| Ereignis | Aktion und Grenze |
| --- | --- |
| Plan auf main oder manueller Lauf von Release queue | Erstes offenes Feature als Issue, Snapshot und PR anlegen. Kein Force-Push. |
| Bot-Kommentar mit build und SHA | Codex manuell starten, nach erfolgreichem Pilot kann die Work-Aufgabe den Auftrag übernehmen. |
| Push im PR | CI läuft ohne Modell-Secrets. Ein reiner Snapshot ist noch kein Produkt und erfüllt die Produktchecks nicht. Die Queue-App löst normale PR-Ereignisse aus. |
| Rote CI am implementierten Feature | Technischer Korrekturauftrag ohne Modellreview. Bei fehlenden Checks wartet die Kette. |
| Grüne CI | Independent review auf dem Standardbranch prüft bis zu 80.000 Diff-Bytes, nur für interne, identifizierte PRs. |
| BLOCKED | Befunde und Link zum Artefakt. Maximal drei fix-Aufträge je Feature-PR, einschließlich CI-Fixes. |
| DECISION | Offene Grundsatzfrage im PR, keine automatische Umsetzung. |
| PASS | Status gilt nur für den geprüften Commit. Menschlicher Merge startet die nächste Runde. |
| Hauptbranch fortgeschritten | Release queue versucht ein konfliktfreies Branch-Update oder fordert bei erkanntem Konflikt technische Hilfe an. Bei unbekanntem Zustand oder geschlossenem PR erklärt ein Kommentar, was zu tun ist. |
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

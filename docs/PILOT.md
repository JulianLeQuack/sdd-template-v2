# B1 · Nachweis für die Übergabe in ChatGPT Work

**Status: offen.** Ein vorhandener Trigger beweist weder einen gestarteten Lauf
noch einen Schreibzugriff. Bis zur Abnahme Codex für jedes Feature und jede
Korrekturrunde ausdrücklich in der Cloud starten.

## Vorbedingungen

Ein separates, leeres Testprojekt aus dem vollständigen Template anlegen.
Keine echten Produktdaten oder Produktionsrechte. Keine weiteren Trigger im
Testprojekt. Nur die Queue-App aus dem README einrichten. Für den isolierten
Versuch dürfen die Review-App und die Ruleset-Einrichtung noch fehlen.
Vorher den ChatGPT-GitHub-Zugriff auf dieses eine Repo beschränken und prüfen,
ob die benötigten Schreibrechte ohne Workflow-Verwaltung verfügbar sind.

## Zeitbox von 30 Minuten

1. **0–5 Minuten.** Eine einzige Work-Aufgabe mit dem Inhalt von
   [CODEX_HANDOFF.md](../prompts/CODEX_HANDOFF.md) anlegen. OWNER/REPO und
   App-Namen ersetzen. PR-Titel enthält [SDD], Kommentare aktivieren und
   Bot-Kommentare einschließen. Keine Push- oder Review-Trigger. Falls das Konto
   diese Optionen nicht anbietet, Befund dokumentieren und abbrechen.
2. **5–10 Minuten.** Als Owner [pilot.json](../examples/pilot.json) unverändert
   als release.json über den Plan-PR auf main übernehmen. Der Queue-Lauf soll
   ein Issue, den Branch sdd/handoff-probe und einen PR anlegen. Kein Feature
   mergen. Zeit, Queue-Lauf, initialen Head und Kommentar-URL sichern. Ein
   Snapshot ohne project.mk ist absichtlich noch keine grüne Implementierung.
3. **10–25 Minuten.** Kein @codex, kein Run now, kein Push oder Approval von Hand.
   In Work prüfen, welches Ereignis den Lauf ausgelöst hat. Der initiale PR-Event
   allein genügt nicht als Nachweis eines Bot-Kommentars. Bei zusammengefassten
   Events den Kommentar als Auslöser nur werten, wenn die Zuordnung erkennbar ist.
   Falls möglich den Kommentar separat mit einer eigens auf den existierenden
   PR begrenzten Aufgabe testen. Prüfen, ob ein neuer SHA auf genau diesem PR
   entsteht und der neue CI-Lauf ohne Freigabeklick grün wird.
4. **25–30 Minuten.** Alten und neuen Head, Identität des Pushers, Task-Verlauf,
   GitHub-Lauf und Ergebnis der Tests dokumentieren. Hat Work nur gelesen,
   eine Freigabe verlangt, einen zweiten PR erstellt oder ist die Herkunft
   unklar, bleibt der automatische Modus deaktiviert. Aufgabe danach pausieren.

| Stufe | Beleg | Ergebnis |
| --- | --- | --- |
| App erstellt PR und Kommentar | PR- und Kommentar-URL, erster SHA | offen |
| Work startet wegen Bot-Kommentar | Ereignis im Task-Verlauf | offen |
| Unbeaufsichtigter Schreibzugriff | zweiter SHA auf demselben Branch, ohne Nutzeraktion | offen |
| Folge-CI läuft ohne Bestätigung | Run-URL, drei Pflichtjobs grün | offen |

Ein manuell angestoßener Erfolg zählt nur als Nachweis für den manuellen Modus.
Danach separat mit der Review-App und der Browserdemo den vollständigen Ablauf
aus dem [Briefing](CLAUDE_BRIEFING.md) testen. Für ein produktives Repo die
Übergabe mit dessen eigenen Zugriffsrechten erneut verifizieren.

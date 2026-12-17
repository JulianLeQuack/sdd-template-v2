# Erstaufbau
Die geprüfte release.json auf main gibt die Reihenfolge vor. GitHub Actions führt
die Queue, CI, Browser-Tests und die unabhängige Prüfung auf GitHub-gehosteten VMs
aus. Die Queue-App erstellt Branches und PRs. Das Modell hat keinen Zugriff auf
den Schlüssel der Status-App. Nur die getrennte Veröffentlichung setzt das Urteil.
Codex startet im Cloud-Chat manuell, bis der Pilot für das konkrete Projekt
die vollständige Ereigniskette inklusive Push nachgewiesen hat. Kein lokaler Dienst.

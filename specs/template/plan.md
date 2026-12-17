# Erstaufbau
Eine von main gelesene Release-Datei definiert die Reihenfolge. Ein lokaler Python-Prozess
koordiniert gh, Git und die zwei angemeldeten CLIs. CI läuft ohne Modellzugriff.
Die Zustandsmaschine trennt neue Arbeit, Checks, Review, Nacharbeit und Warten auf Merge.

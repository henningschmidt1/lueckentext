# PocketBase: Hooks und Importdateien

Serverteil des Lückentexts, entwickelt mit PocketBase 0.40.6. Ein Push ändert nichts am laufenden Server; Hooks werden von Hand eingespielt, Importdateien von Hand importiert.

## pb_hooks

Server-Skripte für den Ordner `pb_hooks` der PocketBase-Installation. Den Zweck beschreibt der Kopf jeder Datei. Nach dem Einspielen den Dienst neu starten und Prüfwert und Log kontrollieren, nie während des Unterrichts.

## import

Änderungen an Sammlungen und Regeln, eine Datei je Schritt.

- Die Dateien zeigen jeweils den Stand ihrer Version, nicht den heutigen. **Einen alten Schritt nie in die laufende Datenbank importieren:** Er kann neuere Regeln und Einstellungen durch ältere ersetzen.
- Neue Schritte nur mit „Merge with the existing collections“ importieren, vorher ein Backup anlegen.
- Die Reihe ist für einen Neuaufbau nicht vollständig, der Schritt 2 (`texte` in Version 2) fehlt. Zum Wiederherstellen dient der aktuelle Export der Sammlungen, der nicht in diesem Repository liegt.

Nicht hierher gehören Passwörter, Backups und Exporte.

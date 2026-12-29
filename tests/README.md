# Tests

`test.html` (im Hauptordner) prüft die Logik. Hier liegen die Browser- und Regeltests in Python. Sie gehören nicht auf den eigenen Server.

Vorbereitung, einmalig je Rechner:

```
python3 -m pip install playwright
python3 -m playwright install chromium
```

Alle Tests aus diesem Ordner starten (`cd tests`), da einige auf `test_3.13_faecher.py` zugreifen.

| Tests | Art | Hinweis |
|---|---|---|
| 3.4, 3.7, 3.9, 3.11, 3.13, 3.14, 3.15_inhalt, 3.17 | Browser, Server nachgebildet | im Hauptordner läuft `python3 -m http.server 8000` in einem eigenen Terminalfenster |
| 3.2, 3.3 | Browser, **echter Server** | schreiben in die Testgruppen 34 und 33 des Testtexts |
| 3.6, 3.8, 3.10, 3.12, 3.15_inhalt_regeln | Zugriffsregeln, **echter Server** | vorher Backup; Admin-Anmeldung aus dem macOS-Schlüsselbund (Einrichtung in `anmeldung.py`), sonst wird sie abgefragt; nie im Skript speichern |

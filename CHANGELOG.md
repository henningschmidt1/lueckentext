# Changelog – Kooperativer Lückentext

## Version 3.22 – 12.12.2026

Lizenz (Pflichtenheft, Offene Punkte Version 3, Punkt 10; Entscheidung Henning Schmidt 12.12.2026: EUPL-1.2). Keine Änderung an Logik oder Datenbank; `logik.js` unverändert (`?v=3.19`).

### Neu
- `LICENSE`: amtlicher Text der EUPL-1.2 (englische Fassung, unverändert aus der SPDX-Lizenzliste; alle Sprachfassungen sind gleichwertig).
- `README.md`: Urheber, Lizenz, Link auf die deutschen Fassungen, Hinweis auf die enthaltene QR-Code-Bibliothek (MIT, Lizenztext in der Datei).
- Anmeldeseite der Lehrerseite (unter „Datenschutz auf einen Blick“): Zeile „© 2026 Henning Schmidt · Software: EUPL-1.2“ mit Link auf `LICENSE` im Repository (dort auch der Quellcode). Nicht auf den Schülerseiten und nicht nach der Anmeldung (Platz auf dem Handy; Entscheidung Henning Schmidt).

### Geändert
- Versionsangabe aller drei Seiten 3.22 (Schülerseiten sonst unverändert).

## Version 3.21 – 12.12.2026

Ergänzung „Datenschutz auf einen Blick“ (Vorschlag Server-Chat, Wortlaut Henning Schmidt). Keine Änderung an Logik oder Datenbank; `logik.js` unverändert (`?v=3.19`).

### Geändert
- Punkt 2: „Schülerinnen und Schüler benötigen kein Konto und geben keinen Namen ein. Bei der Gruppenarbeit werden die eingesetzten Wörter und eine zufällige Gerätekennung gespeichert – kein Name, keine IP-Adresse.“
- Versionsangabe aller drei Seiten 3.21.

## Version 3.20 – 12.12.2026

Wortlaut der Erklärung auf der Anmeldeseite (Lehrerbereich) nach Vorgabe Henning Schmidt; „Datenschutz auf einen Blick“ unter dem Anmeldefeld (Pflichtenheft, Offene Punkte Version 3, Punkt 8). Keine Änderung an Logik oder Datenbank; `logik.js` unverändert (`?v=3.19`).

### Geändert
- Anmeldeseite: „Ein Lückentext, den die Lerngruppe nur gemeinsam lösen kann:“ (eigene Zeile) „Alle sehen den vollständigen Text, aber jede Person erhält nur einen Teil der Lösungswörter – und dazu einige Füllwörter. Mit einer KI-Vorlage erstellen Sie den Text und verteilen ihn per QR-Code. Auf ihren eigenen Geräten tragen die Schülerinnen und Schüler ihre Wörter zusammen und finden so gemeinsam die Lösung.“
- Anmeldeseite: Abschnitt „Datenschutz auf einen Blick“ mit sechs Punkten (Server und Vertrag, Schüler ohne Konto und Namen, Lehrerkonten und Passwörter, keine Werbung/Tracking/fremden Quellen, Protokolle 3 Tage ohne IP-Adresse, Hinweis zu KI und Feedback); nur vor der Anmeldung sichtbar.
- Versionsangabe aller drei Seiten 3.20.
- Browser-Test 3.14 auf den neuen Wortlaut angepasst.

## Version 3.19 – 12.12.2026

Korrektur zu 3.17 (Handtest 12.12.2026): Wer die Testversion ohne „.html“ aufruft (`henningschmidt1.github.io/lueckentext/lehrer` – GitHub Pages liefert die Seite auch so aus), bekam im Hinweis „Testversion“ einen Link auf `lueckentext.cloudteaching.de/lehrer`; PocketBase kennt nur `lehrer.html` und antwortet mit 404. Keine Änderung an der Datenbank.

### Behoben
- `logik.js`, `hauptLink()`: Seitenname immer mit „.html“ (`lehrer.html`, `gruppe.html`); Ordner, `index`, `index.html` und unbekannte Namen führen auf die Schülerseite `/`. Parameter bleiben erhalten.

### Geändert
- Versionsangabe aller drei Seiten 3.19 (Fußzeile, Kopfkommentar, Fehlerprotokoll; Regel Pflichtenheft 1.44: gleiche Version je Tag); `logik.js?v=3.19`.
- `test.html` 153 Tests; Browser-Test `Tests/test_3.17_umgebung.py` 22 Prüfungen (Aufruf ohne „.html“).

## Version 3.18 – 12.12.2026

Korrektur zu 3.17 (Hinweis Server-Chat, Server-Stand 1.38): Auf `lueckentext.cloudteaching.de` leitet PocketBase jede Anfrage auf `…/index.html?…` per 301 auf `/` um und verliert dabei alle Parameter. Schülerlinks, QR-Codes und Vorschau führten dort deshalb auf eine leere Schülerseite. GitHub Pages und lokale Tests waren nicht betroffen. Keine Änderung an der Datenbank.

### Behoben
- `lehrer.html`: Schülerlinks und QR-Codes zeigen auf den Ordner (`…/?text=…`) statt auf `…/index.html?text=…` (`schuelerBasis()`); Vorschau `./?text=…&n=1`.
- `logik.js`: `hauptLink()` bildet die Schülerseite als `/` (vorher `/index.html`); Link im Testhinweis auf GitHub Pages damit wieder mit allen Parametern.
- `gruppe.html`-Links unverändert (nicht betroffen). Bereits gedruckte Codes auf `henningschmidt1.github.io/…/index.html?…` funktionieren dort weiter.

### Geändert
- Versionsangabe Lehrerseite 3.18; `logik.js?v=3.18`.
- `test.html` 151 Tests; Browser-Test `Tests/test_3.17_umgebung.py` bildet die Umleitung von PocketBase nach (20 Prüfungen); Browser-Tests 3.4, 3.9, 3.14 auf Links ohne `index.html` angepasst.
- Neue Hook-Vorlage `PocketBase/lueckentext_cache.pb.js` (OneDrive, nicht im Repository): `Cache-Control: no-cache` für `/`, `.html` und `.js`; Einspielen über den Server-Chat.

## Version 3.17 – 12.12.2026

Vorbereitung der Hauptversion auf dem eigenen Server `https://lueckentext.cloudteaching.de` (Pflichtenheft 1.43, Offene Punkte Version 3, Punkt 9). GitHub Pages bleibt Testversion. Keine Änderung an der Datenbank.

### Neu
- `logik.js`: `HAUPTADRESSE`, `umgebung(host)` („lokal“, „test“ = `*.github.io`, „haupt“) und `hauptLink(pfad, suche)` (gleiche Seite mit allen Parametern auf der Hauptversion).
- Testversion (GitHub Pages): Fußzeile aller Seiten „Testversion – für den Unterricht: lueckentext.cloudteaching.de“ mit Link auf dieselbe Seite samt Parametern (Text, Gruppengröße, Gruppe, Rolle); Lehrerseite zusätzlich deutlicher Hinweis oben.
- `test.html` 150 Tests; Browser-Test `Tests/test_3.17_umgebung.py` (17 Prüfungen, Seiten unter beiden Adressen nachgebildet).

### Geändert
- Lehrerseite, QR-Codes und „Links kopieren“: Warnung nur noch lokal („läuft auf diesem Rechner“) und in der Testversion („Codes zeigen auf die Testversion“), jeweils mit Verweis auf `lueckentext.cloudteaching.de`; auf der Hauptversion keine Warnung. Bisher warnte jede Adresse außer `github.io`.
- Versionsangabe aller drei Seiten 3.17 (Schülerseite und `gruppe.html` vorher 3.11; Fußzeile und Fehlerprotokoll); `logik.js?v=3.17`.
- Browser-Test 3.11: Versionsangabe der Schülerseite nicht mehr fest 3.11.

## Version 3.16 – 12.12.2026

Korrektur zu 3.14/3.15: Anzahl Füllwörter frei von 0 bis 16 (Rückmeldung Handtest 12.12.2026). Keine Änderung an der Datenbank.

### Behoben
- „Anzahl Füllwörter“ ließ nur 4 bis 16 zu (Eingabe 3 wurde zu 4). Jetzt 0 bis 16: Untergrenze im Zahlenfeld und in `fuellwoerterEingabe` 0; die Prüfung des Importtexts verlangt nicht mehr mindestens 4 Füllwörter (gilt auch für Schülerseite und `gruppe.html`; die Zeile „Füllwörter:“ bleibt Pflicht). Vorlage bei 0: „Keine Füllwörter“ statt Rückfall auf den Wert der Stufe (`a.fuell || stufe.fuell` behandelte 0 als „nicht angegeben“).
- Browser-Test 3.14 angepasst (Untergrenze 0 statt 4).
- `test.html` 146 Tests (7 neue zu 0–3 Füllwörtern); Browser-Test `Tests/test_3.15_inhalt.py` um 8 Prüfungen erweitert (32).
- `logik.js?v=3.16` in allen Seiten.

## Version 3.15 – 12.12.2026

Feld „Inhaltsbeschreibung“ in „Neuer Text“ (Entwurf `Prototypen/Design_2026-12-12`, Bilder 7 und 8, freigegeben 12.12.2026). Voraussetzung: Datenbank 3.15 (`pocketbase_import_3.15_inhalt.json`, Feld `texte.inhalt`).

### Neu
- „Neuer Text“ / „Bearbeiten“: freiwilliges Feld „Inhaltsbeschreibung“ (höchstens 1000 Zeichen) unter Fach, Klasse, Thema und Schwierigkeitsgrad; grauer Platzhalter „Beschreiben Sie den Inhalt und Ihre Anforderungen genauer.“ Wird gespeichert, beim Bearbeiten geladen und beim Kopieren eines freigegebenen Textes übernommen.
- KI-Vorlage: Zeile „Inhaltsbeschreibung: …“ nach dem Thema; ohne Angabe „[optional: Inhalt und Anforderungen genauer beschreiben]“.
- Datenbank: Feld `inhalt` in `texte` (Text, nicht Pflicht, max. 1000); Regeln unverändert.
- `test.html` 139 Tests; Browser-Test `Tests/test_3.15_inhalt.py`, Regeltest `Tests/test_3.15_inhalt_regeln.py` (OneDrive).

### Geändert
- Versionsangabe Lehrerseite (Fußzeile, QR-PDF) 3.15; Kopfkommentar `lehrer.html` korrigiert (stand noch auf 3.4).
- Hinweis zu den Füllwörtern rechts neben dem Zahlenfeld: „Füllwörter sind zusätzliche Fachbegriffe zum Thema, die zu keiner Lücke gehören und den Schülerinnen und Schülern die Auswahl der richtigen Wörter erschweren sollen.“
- Entfernt: Hinweis zur Verteilung der Füllwörter (2 – 2 – 1) und Empfehlung zu Lücken je Wörter/Gruppengröße.

## Version 3.14 – 12.12.2026

Gestaltung der Lehrerseite und Anzahl Füllwörter (Pflichtenheft, Offene Punkte Version 3, Punkte 4–7; Entwurf `Prototypen/Design_2026-12-12`, freigegeben 12.12.2026). Nur `lehrer.html`, `logik.js`, `test.html`; `index.html` und `gruppe.html` nur `logik.js?v=3.14`. Keine Änderung an der Datenbank.

### Neu
- Anmeldeseite: Titel „Kooperativer Lückentext“ und kurze Erklärung; nach der Anmeldung nicht mehr sichtbar.
- „Meine Texte“: je Text nur noch zwei Symbole (QR-Codes, Bearbeiten) und „…“ mit Menü für Vorschau, Eingaben leeren (neue Klasse) und Löschen (rot, abgesetzt). Menü schließt bei Klick daneben und mit Escape. Symbole als eigene SVG-Zeichnungen im Code (keine fremde Bibliothek), mit Beschriftung beim Darüberfahren und für Bildschirmleser. „Freigegebene Texte“: Vorschau als Symbol.
- Vorschau als Ebene über der Lehrerseite statt in neuem Tab; Kopfzeile „Vorschau: Fach - Kennung - Titel“, Schaltfläche „Vorschau schließen“ (auch Escape) führt zurück.
- „Neuer Text“: Zahlenfeld „Anzahl Füllwörter“ (4–16) neben „Textlänge und Lücken“, vorbelegt mit dem Wert der Stufe (beim Bearbeiten: Anzahl im gespeicherten Text). Die Zahl geht in die KI-Vorlage ein und ist Maßstab der Warnung beim Prüfen. Verteilung auf die Rollen reihum wie bisher (z. B. 2 – 2 – 1).
- `logik.js`: `fuellwoerterEingabe`, `FUELL_MIN`/`FUELL_MAX`; `vorlageErstellen` nimmt `a.fuell`; `test.html` 135 Tests.
- Browser-Test `Tests/test_3.14_gestaltung.py` (OneDrive): 29 Prüfungen.

### Geändert
- Schaltflächen mit feinem Rahmen, weiße Kopfzeile, ruhigere Farben.
- Auswahl „Textlänge und Lücken“ ohne Füllwörter: „12 Lücken · ca. 250 Wörter · ½ DIN-A4-Seite“.
- Beschreibung „Meine Texte“: „Aktivieren Sie „Schule“, um Ihre Texte für Kolleginnen und Kollegen zum Kopieren freizugeben.“
- Freigegebene Texte laden zusätzlich die Kennung (für die Kopfzeile der Vorschau).
- `vorschauLink` entfernt (ersetzt durch `vorschauOeffnen`).
- Browser-Tests 3.4 und 3.9 an Symbole, Menü und Vorschau-Ebene angepasst.

## Version 3.13 – 11.12.2026

Fächerliste je Schule und Filter nach Fach (Pflichtenheft, Offene Punkte Version 3, Punkt 3). Voraussetzung: Datenbank 3.12.

### Neu
- „Neuer Text“ / „Bearbeiten“: Fach als Auswahl aus der Fächerliste der Schule (statt freier Eingabe); „+ neues Fach …“ legt ein Fach an (jede Lehrkraft, sofort für alle nutzbar). Gleiche Schreibweise ohne Groß-/Kleinschreibung und Leerzeichen am Rand nutzt das vorhandene Fach. Pflichtfeld, sobald die Schule eine Fächerliste hat. Bei älteren Texten mit nur eingetipptem Fach: Hinweis „Bisher eingetragen: …“.
- „Meine Texte“: Auswahlfeld „Fach“ (alle, jedes Fach, „ohne Fach“) für beide Listen; Auswahl bleibt auf dem Gerät gespeichert. Spalte „Fach“ zeigt den Namen aus der Liste.
- Bereich „Fächer“ (nur Admins, Kopfzeile): Liste mit Anzahl Texten der Schule; umbenennen (wirkt auf alle Texte); zusammenlegen (Texte gehen auf das andere Fach über, Fach wird gelöscht); löschen nur ohne Texte; Fach hinzufügen; „Aus vorhandenen Texten übernehmen“ (legt aus den bisher eingetippten Fächern die Liste an und ordnet die Texte zu).
- „Als eigenen Text kopieren“ übernimmt das Fach.
- `logik.js`: `fachNormalisieren`, `fachFinden`, `fachName`, `fachPasst`; `texteZaehlen(texte, feld)`; `test.html` 127 Tests.
- Browser-Test `Tests/test_3.13_faecher.py` (OneDrive; Server nachgebildet): 31 Prüfungen.

### Geändert
- Browser-Tests 3.4, 3.7, 3.9, 3.11: Server-Nachbildung liefert eine leere Fächerliste.

## Version 3.12 – 11.12.2026 (nur Datenbank und Server)

Import `pocketbase_import_3.12_faecher.json`: neue Sammlung `faecher` (Name, Schule; Name je Schule eindeutig ohne Groß-/Kleinschreibung; lesen und anlegen alle Lehrkräfte der Schule, umbenennen und löschen nur Admin) und Feld `texte.fach_id` (Bezug auf `faecher`, freiwillig; `texte.fach` bleibt). Hook `lueckentext_faecher.pb.js`: Löschen nur ohne Texte; `texte.fach_id` nur mit einem Fach derselben Schule (Anlegen und Ändern, Hinweis Server-Chat); Routen `/api/lueckentext/faecher/zusammenlegen` und `/api/lueckentext/faecher/uebernehmen` (nur Admin; ändern `texte` per SQL, „Geändert“ bleibt). Regeltest `Tests/test_3.12_faecher_regeln.py` (OneDrive). Dateien nicht im Repository.

## Version 3.11 – 11.12.2026

Feedback und automatisches Fehlerprotokoll (Pflichtenheft Punkt 11; umfasst die geplanten Schritte 3.11–3.13). Voraussetzung: Datenbank 3.10 (Sammlung `meldungen`, Hook `lueckentext_meldungen.pb.js`, Rate Limit).

### Neu
- `protokoll.js` (neue gemeinsame Datei, von `lehrer.html`, `index.html` und `gruppe.html` geladen; Entscheidung 11.12.2026):
  - Automatisches Fehlerprotokoll: angezeigte Fehler nach fehlgeschlagenen Serveranfragen (mit Statuscode, 0 = keine Verbindung), unerwartete Programmfehler (mit Datei und Zeile) und fehlerhafte Texte werden ohne Zutun gespeichert. Mitgesendet: Seite, Version, Aktion, Text-ID, Gruppengröße, Rolle, Gerätetyp; keine Eingaben, keine Passwörter. Auf der Lehrerseite setzt der Server das Konto aus der Anmeldung.
  - Ohne Verbindung im Gerät zwischengespeichert (höchstens 20) und später gesendet (beim Laden der Seite und wenn das Gerät wieder online ist). Gleiche Einträge höchstens einmal pro Minute. Antworten 429 (zu viele Anfragen) werden nicht protokolliert, da die Meldung selbst wieder abgelehnt würde (Hinweis Server-Chat).
  - Knopf „Feedback / Fehler melden“ in der Fußzeile aller Seiten: Art (Fehler im Tool, Fehler im Text, Vorschlag, Sonstiges), Nachricht bis 1000 Zeichen, Hinweis „Bitte keine Namen nennen.“, unsichtbares Lockfeld, 10 s Sperre nach dem Senden. Fehlt `protokoll.js`, laufen die Seiten ohne diese Funktionen weiter.
- Lehrerseite, Bereich „Meldungen“ (nur Admins, Kopfzeile): Liste mit Filtern (Quelle, Art, Status, Seite, Zeitraum 7/30/180 Tage oder alle), Status und Notiz änderbar, „CSV herunterladen“ (Semikolon, UTF-8 mit BOM für Excel, Formeln entschärft). Alle Texte mit `textContent`.
- Lehrerseite: Eingabehinweise, abgelaufene Anmeldung und falsches Passwort bei der Anmeldung werden nicht protokolliert.
- `logik.js`: `meldungenFilter`, `csvErstellen`; `test.html` testet auch `protokoll.js` (119 Tests).
- Browser-Test `Tests/test_3.11_protokoll.py` (OneDrive; Server nachgebildet): 39 Prüfungen.

### Geändert
- `index.html` (3.11), `gruppe.html` (3.11): Fehlerstellen melden an das Protokoll; `gruppe.html`: `hinweisZeigen(art, text, err, aktion)`.
- `lehrer.html`: `api()` setzt `err.status` (0 = keine Verbindung).
- `Tests/test_3.7_lehrer.py` und `test_3.9_lehrer.py`: Server-Nachbildung nimmt Meldungen an; prüfen zusätzlich das Protokoll (48 bzw. 27 Prüfungen).

## Version 3.10 – 11.12.2026 (nur Datenbank und Server)

Sammlung `meldungen` (Import `pocketbase_import_3.10_meldungen.json`), Hook `lueckentext_meldungen.pb.js` (Konto, Schule und Status beim Anlegen; täglicher Löschjob: automatische Einträge nach 30 Tagen, erledigtes Feedback nach 180 Tagen), Rate Limit `meldungen:create`. Löschjob täglich 03:17 UTC. Regeltest `Tests/test_3.10_meldungen_regeln.py` (OneDrive). Dateien nicht im Repository.

## Version 3.9 – 11.12.2026

Lehrerseite: Texte freigeben und als eigenen Text kopieren (Pflichtenheft Punkt 10). Voraussetzung: Datenbank 3.8.

### Neu
- „Meine Texte“: Spalte „Freigabe“ mit Kästchen „Schule“ je Text; wird sofort gespeichert. Bei einem Fehler springt das Kästchen zurück und eine Meldung erscheint. Zurücknehmen der Freigabe lässt bereits erstellte Kopien bestehen.
- Neue Liste „Freigegebene Texte“ unter „Meine Texte“: Texte anderer Lehrkräfte der eigenen Schule mit Freigabe (Titel, Fach, Klasse, Lücken, Datum), mit „Vorschau“ und „Als eigenen Text kopieren“; ohne Bearbeiten, Löschen und QR-Codes. Die Suche gilt für beide Listen.
- „Als eigenen Text kopieren“: neuer Datensatz mit Inhalt und Angaben des Originals, Besitzer und Schule der eigenen Sitzung, Freigabe aus. Kennung wie im Original; ist sie bei der Lehrkraft schon vergeben, „-kopie“, „-kopie2“ … Die Kopie erscheint sofort unter „Meine Texte“.
- `logik.js`: `kennungFuerKopie(kennung, vorhandene)`; `test.html` mit 7 neuen Tests (101). `logik.js?v=3.9` in allen Seiten.
- Browser-Test `Tests/test_3.9_lehrer.py` (OneDrive; Server nachgebildet): 26 Prüfungen.

### Geändert
- Leerzeilen der Tabellen über eine Funktion `zeile(text, spalten)` (vorher eigene Funktion für das Kollegium); Vorschau-Link über `vorschauLink`.
- `Tests/test_3.7_lehrer.py`: Prüfung der Fußzeile akzeptiert jede Version 3.x.

### Offen
- Auf dem Handy ist die Tabelle „Meine Texte“ durch die zusätzliche Spalte etwas breiter als der Bildschirm (Lehrerseite wird überwiegend am PC genutzt).

## Version 3.8 – 11.12.2026 (nur Datenbank)

Sammlung `texte` für Punkt 10 (Import `pocketbase_import_3.8_freigabe.json`, OneDrive; nicht im Repository).

### Neu
- Felder `freigabe_schule` und `freigabe_alle` (Ja/Nein, voreingestellt Nein).
- List-Regel: zusätzlich Texte der eigenen Schule mit `freigabe_schule` und Texte mit `freigabe_alle`.
- Anlegen und Ändern: `freigabe_alle = true` abgelehnt (wird erst in Version 5 wirksam).

### Geändert
- Kennung eindeutig je Lehrkraft (Index über `besitzer` und `kennung`) statt im ganzen System.
- Regeltest `Tests/test_3.8_freigabe_regeln.py` (OneDrive): 18 von 19 bestanden; der Fehlschlag lag am Testskript (PocketBase antwortet bei nicht erfüllter Update-Regel mit 404), korrigiert.

## Version 3.7 – 11.12.2026

Lehrerseite für den Adminbereich (Pflichtenheft Punkt 9). Voraussetzung: Datenbank und Hook aus 3.6 (Import `pocketbase_import_3.6_admin.json`, Hook `lueckentext_users.pb.js`, eingespielt 11.12.2026). `gruppe.html` und `index.html` nur mit neuer `logik.js`-Version (`?v=3.7`).

### Neu
- „Passwort ändern“ (Kopfzeile, alle Lehrkräfte): bisheriges Passwort, neues Passwort mit mindestens 10 Zeichen und Wiederholung. Danach meldet sich die Seite mit dem neuen Passwort neu an (PocketBase macht beim Ändern alle Anmeldungen ungültig); auf anderen Geräten ist eine neue Anmeldung nötig.
- „Kollegium“ (Kopfzeile, nur für Konten mit `admin`): Liste der Konten der eigenen Schule mit Name, E-Mail, Anzahl Texte und Datum der Anlage; eigenes Konto ohne Aktionen.
  - Konto anlegen (Name, E-Mail): Startpasswort wird im Browser zufällig erzeugt (12 Zeichen ohne verwechselbare Zeichen, Form „abcd-efgh-jkmn“) und einmal angezeigt, mit „Kopieren“.
  - Passwort zurücksetzen (mit Bestätigung): neues Startpasswort, einmal angezeigt.
  - Konto löschen (mit Bestätigung und Hinweis, wie viele Texte auf das eigene Konto übergehen); die Texte erscheinen danach unter „Meine Texte“.
- „← Zurück“ aus beiden Bereichen führt in den vorher geöffneten Bereich; ein halb bearbeiteter Text bleibt erhalten.
- `logik.js`: `startpasswort(zufallsbytes)` und `texteZaehlen(texte)`; `test.html` mit 8 neuen Tests (94).
- Browser-Test `Tests/test_3.7_lehrer.py` (OneDrive; Server nachgebildet): 46 Prüfungen, Admin und normales Konto.

### Geändert
- „Meine Texte“ zeigt nur noch eigene Texte (Filter `besitzer = eigenes Konto`). Admins dürfen laut Regel seit 3.6 auch die Texte ihrer Schule lesen; ohne Filter erschienen diese seit 3.6 in „Meine Texte“.
- Bestätigungszeilen (Text löschen, Eingaben leeren, Kollegium) und die Behandlung abgelaufener Anmeldungen in je einer Funktion zusammengefasst (`abfrageZeile`, `sitzungAbgelaufen`); Verhalten unverändert.
- `Tests/test_3.4_lehrer.py`: Prüfung der Fußzeile akzeptiert jede Version 3.x.

## Version 3.4 – 05.12.2026

Lehrerseite für die Echtzeit in der Gruppe. Damit ist `gruppe.html` über QR-Codes und Links erreichbar. `index.html`, `gruppe.html`, `logik.js` unverändert.

### Neu
- QR-Codes: Auswahl „Art“ – „Echtzeit (jede Gruppe eigene Codes)“ (Voreinstellung) oder „ohne Echtzeit (alle Gruppen gleiche Codes)“ wie in Version 2. Bei Übung (1 Schüler) immer ohne Echtzeit.
- Echtzeit: je Gruppe eigene Codes auf `gruppe.html` mit Gruppennummer im Link (`&g=…`); im Mittelfeld Gruppe und Rolle, z. B. „3A“. Das Mittelfeld ist dafür 1,5-mal so breit (ca. 9 % der Codefläche, Fehlerkorrektur H). Vorschau und Vollbild zeigen Gruppe 1; die PDF enthält je Gruppe eigene Codes, Überschrift „Gruppe 3 (Echtzeit)“.
- Anzahl Gruppen bis 35 (vorher 20).
- „Links kopieren“ im QR-Bereich bei Echtzeit: Links je Gruppe („Gruppe 1: Rolle A · Rolle B …“) für die gewählte Gruppengröße und Anzahl. Ohne Echtzeit und in Schritt 4 unverändert (alle Gruppengrößen).
- „Eingaben für neue Klasse leeren“: in „Meine Texte“ je Text („Eingaben leeren“, mit Bestätigungszeile) und im QR-Bereich bei Echtzeit (Bestätigung durch zweiten Klick). Löscht alle Gruppen zum Text samt Eingaben und Prüfversuchen; die QR-Codes bleiben gültig, beim nächsten Scan entsteht die Gruppe neu. Meldung mit Anzahl der geleerten Gruppen.
- Browser-Test `Tests/test_3.4_lehrer.py` (OneDrive; Server nachgebildet, keine Anmeldung nötig): 28 Prüfungen, darunter Auslesen der QR-Codes der PDF mit einem QR-Decoder (auch „35D“).

### Behoben
- (während der Entwicklung) PDF ohne Echtzeit: überschriebene Schleifenvariable führte zu einer Endlosschleife; vor der Auslieferung behoben und durch den Browser-Test abgedeckt.

## Version 3.3 – 04.12.2026

Gemeinsames Prüfen in `gruppe.html` (Pflichtenheft 3a). Weiterhin nicht verlinkt; `index.html`, `lehrer.html`, `logik.js` unverändert.

### Neu
- „Prüfen (3)“: aktiv, sobald alle Lücken gefüllt sind (egal von wem); Bestätigung „Prüfen für die ganze Gruppe?“. Die Gruppe hat zusammen 3 Versuche.
- Ergebnis bei allen Geräten gleichzeitig (über die Echtzeit-Verbindung): falsche Lücken im ganzen Text rot, „2 Fehler – … Noch 2 Versuche.“; die rote Markierung einer Lücke verschwindet, sobald dort ein Wort geändert wird.
- Fehlerfrei: bei allen das komplette Lösungswort (keine Aufteilung auf Rollen), alle Wörter sichtbar, Eingabe gesperrt.
- Nach dem 3. Fehlversuch: Lösung bei allen gestrichelt, Gruppe gesperrt.
- „Neu starten“ (nur nach dem Lösen bzw. nach angezeigter Lösung, mit Bestätigung): löscht alle Eingaben der Gruppe, 3 neue Versuche; Aufdecken und Wortreihenfolge werden auf allen Geräten zurückgesetzt.
- Server-Hook `lueckentext_gruppen.pb.js` (Routen `/api/lueckentext/pruefen` und `/api/lueckentext/neustart`, nicht im Repository): zählt Versuche in einer Transaktion; gleichzeitiges Prüfen verbraucht nur einen Versuch (der zweite Klick erhält „Die Gruppe wurde gerade von einem anderen Mitglied geprüft.“). Die falschen Lücken berechnet `logik.js` im Browser.
- Browser-Test `Tests/test_3.3_pruefen.py` (OneDrive): 19 Prüfungen mit zwei Geräten.

### Behoben
- Browser-Test 3.2: Ablehnung (400) beim gleichzeitigen Anlegen einer neuen Gruppe durch zwei Geräte ist erwartet (das zweite Gerät findet die Gruppe danach) und wird nicht mehr als Fehler gewertet.

## Version 3.2 – 04.12.2026

Neue Seite für die Echtzeit in der Gruppe; noch nicht verlinkt (Lehrerseite folgt in 3.4). `index.html` und `lehrer.html` unverändert.

### Neu
- `gruppe.html` (`?text=<ID>&n=2..4&g=1..35&rolle=A..D`): Gruppe wird beim ersten Aufruf angelegt; Wörter einsetzen und herausnehmen, sofort in der Datenbank und über die Echtzeit-Verbindung bei allen Geräten der Gruppe.
- Sperre: belegte Lücken anderer Rollen vor dem Aufdecken hell in der Rollenfarbe mit Rollenbuchstabe und Schloss („B 🔒“), ohne Wort; Antippen zeigt einen Hinweis. Gleichzeitiges Einsetzen in dieselbe Lücke: der Server nimmt nur eines an, der andere erhält „Diese Lücke wurde gerade von einer anderen Rolle belegt.“
- Herausnehmen nur durch das Gerät, das das Wort eingesetzt hat (zufällige Gerätekennung im Browser, Prüfung durch Server-Hook).
- „Aufdecken“, sobald die Rolle so viele Wörter eingesetzt hat, wie sie eigene Lücken hat: danach fremde Wörter in der Rollenfarbe mit Rollenbuchstabe. Wortreihenfolge und „Aufgedeckt“ bleiben beim Neuladen erhalten.
- Zähler „eigene Wörter“ und „Gruppe: gefüllte Lücken“.
- Echtzeit ohne SDK (`EventSource` auf `/api/realtime`); nach Verbindungsabbruch automatischer Neuaufbau mit Neuladen des Stands, Hinweis „Verbindung unterbrochen – wird wiederhergestellt …“.
- Verständliche Meldungen bei ungültigem Link, unbekanntem Text, fehlender Verbindung und Überlast (429).
- Browser-Test `Tests/test_3.2_gruppe.py` (Python-Playwright, in OneDrive, nicht im Repository): 18 Prüfungen mit zwei Geräten.

### Offen
- Gemeinsames Prüfen, Lösungswort und „Neu starten“ folgen in 3.3 (Server-Hooks).

## Version 3.1 – 04.12.2026

Beginn Version 3 (Echtzeit in der Gruppe). Noch keine sichtbare Änderung für Schüler und Lehrkräfte.

### Neu
- Datenbank (JSON-Import `pocketbase_import_3.1_gruppen_eingaben.json`, nicht im Repository): Sammlungen `gruppen` (Text, Gruppengröße, Gruppennummer 1–35, gemeinsame Prüfversuche, Status, falsche Lücken) und `eingaben` (Gruppe, Lückennummer, Wort, Rolle, versteckte Gerätekennung). Eindeutiger Index je Gruppe und Lücke = Sperre durch die Datenbank.
- `logik.js`: Funktionen für die Echtzeit-Seite `gruppe.html` (Adresse mit Gruppennummer prüfen, Belegung aus Eingaben, Anzeige leer/eigen/fremd/gesperrt, Gruppenzähler, „Aufdecken“ und „Prüfen“ aktiv, gemeinsame Auswertung, Wort benutzt).
- `test.html`: 22 neue Tests (jetzt 86).

### Geändert
- `linkParameter` mit optionaler Gruppennummer (`&g=…`); ohne Gruppennummer unverändert.
- `index.html`, `lehrer.html`, `test.html`: `logik.js?v=3.1` (Zwischenspeicher).
- Versionsnummer in Fußzeile und Kopfkommentar von `index.html` und `lehrer.html` auf 3.1 (im ersten Commit zu 3.1 vergessen); erscheint auch in der QR-PDF und bei „Links kopieren“.

## Version 2 – abgeschlossen 03.12.2026

- Gerätetest mit einer Klasse am 03.12.2026 durchgeführt; Rückmeldungen in 2.26–2.32 umgesetzt. Letzte Programmversion von Version 2: 2.32 (Pflichtenheft 1.18).
- Funktionsumfang bereits mit 2.25 (02.12.2026) vollständig; lokal und automatisch getestet (`test.html`: 64 Tests).
- Server-Aufgaben erledigt (Server-Stand 1.11): Regeln `users`, Request-Logs 3 Tage, JSON-Export, Wiederherstellungstest.

## Version 2.32 – 03.12.2026

### Geändert
- Lehrerseite, QR-Codes: Nach „PDF öffnen“ wird die PDF bei Änderung von Gruppengröße oder Anzahl Gruppen im Hintergrund neu erzeugt (ohne neuen Tab); der Speicher-Link zeigt sofort auf die neue PDF und trägt den passenden Namen. Der bereits geöffnete Tab zeigt weiter die frühere PDF. Beim Wechsel zu einem anderen Text wird die Meldung entfernt.

## Version 2.31 – 03.12.2026

### Behoben
- Lehrerseite, QR-Codes: Der Speicher-Link der PDF blieb nach Änderung von Gruppengröße oder Anzahl Gruppen stehen und verwies auf die vorher erzeugte PDF (z. B. „3 Schüler“ statt „4 Schüler“). Die Meldung mit dem Link wird jetzt bei jeder Änderung entfernt; nach „PDF öffnen“ erscheint der passende Link.

## Version 2.30 – 03.12.2026

### Geändert
- Schülerseite: Anrede durchgehend „Sie“ (Schüler werden gesiezt): „Sie füllen 4 von 12 Lücken.“, „Ihr Teil des Lösungsworts“, „Setzen Sie das Lösungswort mit Ihrer Gruppe zusammen.“ Übrige Texte waren bereits ohne Anrede formuliert.

## Version 2.29 – 03.12.2026

### Geändert
- „Links kopieren“: Überschrift „Lückentext - Titel“; Links öffnen sich in einem neuen Tab (`target="_blank"`, soweit Moodle/Teams das übernehmen); darunter nach einer Leerzeile in kleiner Schrift die Herkunft „(Nachname - Kennung - Programmversion)“, z. B. „(Schmidt - bwl-01 - V2.29)“. Nachname = letztes Wort des Namens im Lehrerkonto.

## Version 2.28 – 03.12.2026

### Geändert
- Hinweis nach dem Öffnen einer PDF: „Die PDF wird in einem neuen Tab geöffnet. Möchten Sie die Datei speichern, nutzen Sie den folgenden Link: …“

## Version 2.27 – 03.12.2026

### Neu
- Knopf „Links kopieren“ im Bereich QR-Codes und in Schritt 4 (aktiv nach dem Speichern): legt Titel und alle Schülerlinks (Üben, 2, 3 und 4 Schüler mit Rollen A–D) in die Zwischenablage – als formatierter Text mit anklickbaren Links (für Moodle-Editor und Teams) und als reiner Text mit vollständigen Adressen. Falls der Browser das Kopieren nicht erlaubt, erscheint der Text zum Markieren. Warnung, wenn die Seite nicht auf GitHub Pages läuft.

## Version 2.26 – 03.12.2026

### Behoben
- PDFs bekamen beim Speichern aus dem Browser-Tab einen zufälligen Namen (z. B. `afff2035-…`), weil sie über eine Blob-Adresse geöffnet werden; der Tab kann keinen Dateinamen festlegen. Nach „PDF öffnen“ bzw. „PDF Musterlösung“ erscheint jetzt zusätzlich ein Link mit lesbarem Dateinamen, der die PDF direkt so speichert, z. B. „Lückentext QR-Codes 2 Schüler - Rechtsformen der Unternehmen.pdf“, „Lückentext QR-Codes Übung - ….pdf“, „Lückentext Musterlösung - ….pdf“ (verbotene Zeichen entfernt, höchstens 100 Zeichen).

## Version 2.25 – 02.12.2026

### Geändert
- Hinweis unter „Kennung“: „Großbuchstaben → Kleinbuchstaben“ statt „Kleinbuchstaben“.

## Version 2.24 – 02.12.2026

### Geändert
- PDF Musterlösung mit je einem Abschnitt ab neuer Seite für 2, 3 und 4 Schüler (Lücken in den Rollenfarben A blau, B grün, C orange, D lila); je Abschnitt Füllwörter und Teil des Lösungsworts je Rolle. Unten auf der Seite für 2 Schüler fett: „Auf den Folgeseiten Musterlösungen für 3 und 4 Schüler in einer Gruppe.“ So kann die Lehrkraft nur die benötigte Seite drucken.

## Version 2.23 – 02.12.2026

### Neu
- Schritt 4: vierter Knopf „PDF Musterlösung“ (aktiv wie „QR-Codes anzeigen“, also nach dem Speichern). Öffnet in einem neuen Tab eine A4-PDF mit Titel, dem Text und den ausgefüllten Lücken in Rollenfarbe mit Rahmen (Verteilung wie in der Vorschau: 2 Schüler, A blau, B grün), darunter Füllwörter und Lösungswort; Kopf- und Fußzeile wie bei der QR-PDF; längere Texte über mehrere Seiten.

### Geändert
- PDF-Baustein: Kopf-/Fußzeile (`pdfKopfFuss`) und Öffnen im neuen Tab (`pdfOeffnen`) gemeinsam für QR-PDF und Musterlösung.

## Version 2.22 – 02.12.2026

### Geändert
- Kennung wird nicht mehr beim Tippen, sondern erst beim Speichern umgewandelt (Großschreibung beim Tippen war verwirrend); das Feld zeigt danach die gespeicherte Form.

## Version 2.21 – 02.12.2026

### Geändert
- Schritt 4: Knopf „Zurück zu „Meine Texte““ heißt jetzt „Meine Texte“ (Hinweistext angepasst).

## Version 2.20 – 02.12.2026

### Neu
- „Neuer Text“/„Bearbeiten“, Schritt 4: neben „Speichern“ die Knöpfe „Zurück zu „Meine Texte““ und „QR-Codes anzeigen“. Bei ungespeicherten Änderungen ist nur „Speichern“ aktiv; nach dem Speichern (oder beim Öffnen eines unveränderten Textes) ist „Speichern“ grau und die beiden anderen aktiv. Jede Eingabe im Formular schaltet wieder um.

## Version 2.19 – 02.12.2026

### Geändert
- Kennung wird beim Tippen automatisch umgewandelt: Kleinbuchstaben, ä → ae, ö → oe, ü → ue, ß → ss, Akzente entfernt (é → e), Leerzeichen und Unterstrich → Bindestrich, andere Zeichen entfernt, höchstens 40 Zeichen. Regel am Server unverändert (`^[a-z0-9-]+$`).
- `logik.js`: `kennungNormalisieren()`; `test.html`: 64 Tests; `logik.js?v=2.19`.

## Version 2.18 – 02.12.2026

### Geändert
- Anzahl der Füllwörter richtet sich nach der Lückenzahl: 8 Lücken → 4, 12 und 16 Lücken → 6, 24 Lücken → 8 (eigene Lückenzahl: bis 8 → 4, bis 16 → 6, darüber 8). Verteilung weiter reihum (z. B. 6 bei 4 Rollen: 2, 2, 1, 1; 8 bei 3 Rollen: 3, 3, 2).
  - KI-Vorlage verlangt die passende Zahl (auch die Formatzeile „Wort1; …“ hat die passende Länge); Dropdown „Textlänge und Lücken“ zeigt sie an.
  - Beim Prüfen Warnung, wenn die Zahl abweicht (Speichern bleibt möglich); Mindestzahl weiter 4.
- `logik.js`: `fuellwoerterAnzahl()`, `STUFEN[].fuell`; `test.html`: 59 Tests; `logik.js?v=2.18`.

## Version 2.17 – 02.12.2026

### Neu
- „Neuer Text“/„Bearbeiten“, Schritt 4: Feld „Titel“ unter der Kennung. Beim Prüfen wird es aus dem eingefügten Text gefüllt, wenn es leer ist; beim Bearbeiten steht der gespeicherte Titel darin.
- Beim Speichern wird der Titel auch in die Zeile „Titel:“ des Importtextes geschrieben (die Schülerseite liest ihn dort), der Text erneut geprüft und die Vorschau aktualisiert.
- `logik.js`: `titelErsetzen(roh, titel)`; `test.html`: 52 Tests.

### Geändert
- QR-PDF: Gruppenüberschrift nur mit Titel, ohne Kennung (Kennung steht in der Fußzeile).
- `logik.js?v=2.17` in allen Seiten (logik.js geändert).

## Version 2.16 – 02.12.2026

### Geändert
- QR-PDF: Kopfzeile „Lückentext“ oben links auf jeder Seite, gleiche Schrift wie die Gruppenüberschrift (Helvetica fett, 11 pt).

## Version 2.15 – 02.12.2026

### Geändert
- QR-PDF: Fußzeile mit Programmversion, z. B. „Lückentext (V2.15) - bwl-01 - Seite 1 von 2“.
- Versionsnummer der Lehrerseite steht nur noch an einer Stelle (`KONFIG.version`); die Fußzeile der Seite übernimmt sie.

## Version 2.14 – 02.12.2026

### Neu
- QR-PDF: Code und Beschriftung „Rolle …“ sind anklickbar (PDF-Link) und öffnen den Lückentext für diese Rolle, z. B. wenn die PDF am Rechner geöffnet ist.

## Version 2.13 – 02.12.2026

### Geändert
- QR-Codes: Knopf „PDF öffnen (neuer Tab)“ statt Druckdialog. Die Lehrerseite erzeugt selbst eine echte PDF (A4, je Gruppe ein gestrichelt umrandeter Block zum Ausschneiden, 4 Gruppen je Seite, Codes 39 mm, Seitenzahl in der Fußzeile) und öffnet sie in einem neuen Tab; dort drucken oder speichern. Wird der Tab blockiert, erscheint ein Link „PDF öffnen“.
- Eigene, kleine PDF-Erzeugung ohne Bibliothek (Baustein „PDF“ in `lehrer.html`): Rechtecke, Text in Helvetica/Helvetica-Bold (Windows-1252, andere Zeichen als „?“), QR-Code je Rolle einmal als Formular gespeichert und wiederverwendet (PDF für 6 Vierergruppen ca. 41 KB).
- Bildschirm zeigt nur noch einen Satz Codes als Vorschau; Druck-CSS entfernt.
- QR-Geometrie (Module, Mittelfeld) in einer gemeinsamen Funktion für Bildschirm und PDF.

## Version 2.12 – 02.12.2026

### Behoben
- Knopf „QR-Codes“ ohne Wirkung (Fehler `L.linkParameter is not a function`): Der Browser nutzte nach dem Update von 2.11 noch die alte `logik.js` aus dem Zwischenspeicher (GitHub Pages: bis 10 Minuten). `logik.js` wird jetzt mit Versionsangabe geladen (`logik.js?v=2.12`) in `lehrer.html`, `index.html` und `test.html`; bei jeder Änderung an `logik.js` die Zahl erhöhen.
- Schülerlinks/QR-Codes falsch, wenn die Lehrerseite als `…/lueckentext/lehrer` (ohne `.html`) aufgerufen wird: Die Codes hätten auf die Lehrerseite gezeigt. Die Adresse der Schülerseite wird jetzt mit `new URL("index.html", location.href)` gebildet (betraf seit 2.8 auch die Testlinks nach dem Speichern).

## Version 2.11 – 02.12.2026

### Neu
- Lehrerseite „QR-Codes“ (Knopf in „Meine Texte“ jetzt aktiv): Gruppengröße 1 (Übung) bis 4 wählen, Anzahl Gruppen für den Ausdruck (1–20).
  - Je Gruppe ein Block „Gruppe n · Titel (Kennung)“ mit 1–4 Codes, beschriftet „Rolle A–D“ in der Rollenfarbe; Übung mit „Ü“ in Grau.
  - Fehlerkorrektur Stufe H; weißes Mittelfeld mit Rollenbuchstabe, ca. 6 % der Codefläche.
  - „Drucken / Als PDF speichern“ (Druckansicht zeigt nur die Codes) und „Vollbild (Beamer)“ mit einem Satz Codes, Schließen mit Esc.
  - Hinweis, wenn die Lücken für die Gruppengröße nicht glatt aufgehen (z. B. „A 3, B 3, C 2“).
  - Warnung, wenn die Lehrerseite nicht unter GitHub Pages läuft (Codes würden auf localhost zeigen).
  - Links zu den Codes zum Anklicken/Kopieren.
- `logik.js`: `linkParameter(id, n, rolle)` für die Schülerlinks (auch für die Testlinks nach dem Speichern genutzt).

### Abhängigkeit
- `qrcodegen-1.8.0.js`: QR Code generator library 1.8.0 von Project Nayuki (MIT-Lizenz), Tag v1.8.0 von https://github.com/nayuki/QR-Code-generator, Datei `typescript-javascript/qrcodegen.ts` mit tsc 7.0.2 nach JavaScript übersetzt (ohne Kommentare, Lizenztext oben in der Datei), 27,9 KB, nur von `lehrer.html` geladen. Prüfung auf neue Versionen etwa einmal im Jahr oder bei Scanproblemen.

### Geändert
- `test.html`: 48 Tests.

## Version 2.10 – 02.12.2026

### Behoben
- KI-Vorlage wurde missverstanden (Test mit ChatGPT 02.12.2026: leere Klammern `[]` statt Lösungswörtern, Arbeitsaufträge im Text). Vorlage jetzt eindeutig: gesuchtes Fachwort IN die eckigen Klammern mit Beispiel, leere Klammern verboten, nur Sachtext ohne Arbeitsaufträge, Hinweis „Text wird von einem Programm eingelesen“.

### Geändert
- Fehlermeldung bei leerer Klammer ergänzt: „in jede Klammer gehört das gesuchte Lösungswort“.
- `test.html`: 46 Tests.

## Version 2.9 – 02.12.2026

### Neu
- Lehrerseite „Bearbeiten“ / „Text ersetzen“: lädt den Text in dasselbe Formular wie „Neuer Text“ (Angaben, Importtext, Kennung vorausgefüllt); nach „Prüfen“ speichert „Änderungen speichern“ per PATCH in denselben Datensatz. Die ID bleibt gleich, Links und gedruckte QR-Codes gelten weiter.
- Hinweis im Formular: Schüler beginnen nach dem Neuladen von vorn, wenn sich Lücken oder Wörter geändert haben.
- Hat ein Text eine Lückenzahl außerhalb der vier Stufen, erscheint im Dropdown eine zusätzliche Stufe „bisherige Lückenzahl“ (1 Lücke je 20–25 Wörter).

### Geändert
- Nach dem ersten Speichern eines neuen Textes wechselt das Formular in den Bearbeiten-Modus; erneutes Speichern ändert denselben Datensatz statt einen zweiten anzulegen.
- Beim Ändern werden `besitzer` und `schule` nicht mitgesendet (bleiben unverändert).

## Version 2.8 – 02.12.2026

### Neu
- Lehrerseite „Neuer Text“ in vier Schritten:
  1. Vorlage für die KI aus Fach, Klasse, Thema, Schwierigkeitsgrad und Stufe „Textlänge und Lücken“ (8/12/16/24 Lücken), Knopf „Vorlage kopieren“ (bei gesperrter Zwischenablage wird der Text markiert).
  2. KI-Ergebnis einfügen und „Prüfen“ mit `logik.js` (gleiche Prüfung wie die Schülerseite); falsche Lückenzahl sperrt das Speichern, Abweichung der Wortzahl über 10 % und ≠ 8 Füllwörter nur als Warnung.
  3. Vorschau mit farbig markierten Lücken (Rollen A/B bei 2 Schülern), Füllwörter und Lösungswort.
  4. Kennung (Kleinbuchstaben, Ziffern, Bindestrich) und „In Datenbank speichern“; Besitzer und Schule kommen aus dem Lehrerkonto. Danach Testlinks für Rolle A, B und Übung.
- Meldung, wenn eine Kennung schon vergeben ist.
- `logik.js`: Wortzählung, Stufen, Wortzahl-Warnung, Vorlage für die KI, Prüfung der Kennung.
- `test.html`: 44 Tests.

### Geändert
- Lehrerseite: Fehlerart bei Status 400 heißt jetzt „ungueltig“ und enthält die Einzelheiten des Servers (für Anmeldung und Speichern genutzt).
- Jede Änderung im Einfügefeld verwirft die letzte Prüfung; Speichern erst nach erneutem „Prüfen“.

## Version 2.7 – 01.12.2026

### Geändert
- Reine Logik (Importtext prüfen, Verteilung, Lösungswort, Auswertung, Speicherschlüssel) aus `index.html` in die neue Datei `logik.js` ausgelagert. Grund: Die Lehrerseite muss Texte genauso prüfen wie die Schülerseite; keine doppelte Logik (Entscheidung 01.12.2026). Verhalten der Schülerseite unverändert.
- `index.html` lädt `logik.js`; fehlt die Datei, erscheint eine Meldung statt eines leeren Bildschirms.
- `test.html` prüft `logik.js` direkt (ohne unsichtbares Laden von `index.html`).

## Version 2.6 – 01.12.2026

### Neu
- Lehrerseite `lehrer.html` (erste Fassung):
  - Anmeldung mit dem PocketBase-Lehrerkonto (`auth-with-password`); Meldungen bei falschen Daten, Rate Limit (429) und fehlender Verbindung.
  - Anmeldetoken nur im sessionStorage des Tabs (endet beim Schließen); beim Neuladen Token-Erneuerung über `auth-refresh`; „Abmelden“.
  - „Meine Texte“: Liste der eigenen Texte (Kennung, Titel, Fach, Lücken, Datum), Suche, „Aktualisieren“.
  - „Vorschau“ öffnet den Text als Übung (`index.html?text=<ID>&n=1`) in einem neuen Tab.
  - „Löschen“ mit Bestätigung und Warnung „Gedruckte QR-Codes zu diesem Text werden ungültig.“
  - „Neuer Text“, „Bearbeiten“, „QR-Codes“ noch deaktiviert (folgen).
- Seite mit `noindex` (nicht in Suchmaschinen).

## Version 2.5 – 01.12.2026

### Neu
- Höchstens 3 Prüfversuche (auch Übung); Knopf zeigt verbleibende Versuche („Prüfen (2)“), Fehlermeldung nennt sie.
- Knopf „Lösung“ ab dem ersten Prüfen: zeigt die richtigen Wörter in den eigenen Lücken (gestrichelt, kursiv); nach dem 3. Fehlversuch automatisch. Während die Lösung angezeigt wird, kein Lösungswort-Teil; Eingaben gesperrt bis „Neu starten“.
- Speichern auf dem Gerät (localStorage) je Text, Gruppengröße und Rolle: Eingaben, Wortreihenfolge, Versuche, Lösungs- und Erfolgsstatus bleiben beim Neuladen erhalten. Gesperrter Speicher (z. B. privater Modus) → Spiel läuft ohne Speichern weiter (Hinweis in der Konsole).
- test.html: Tests für den Speicherschlüssel (35 Tests).

### Geändert
- „Neu starten“ setzt zusätzlich Versuche, Lösungsanzeige und gespeicherten Stand zurück; Rückfrage lautet kurz „Wirklich?“.
- Nach fehlerfreier Prüfung ist „Prüfen“ gesperrt, bis eine Lücke geändert wird.

## Version 2.4 – 01.12.2026

### Geändert
- Zeilenabstand im Lückentext verkleinert (2,0 → 1,65), Absatzabstand 12 px; Lücken etwas flacher (Höhe 1,45 em), damit Zeilen mit Lücke nicht deutlich höher werden.

## Version 2.3 – 01.12.2026

### Geändert
- Wortleiste kompakter (Handy-Test 01.12.2026: nahm zu viel Platz ein): kleinere Wortknöpfe (16 px, min. 36 px hoch), kleinere Knöpfe „Neu starten“/„Prüfen“ (40 px), kleinerer Zähler und Ergebnis, weniger Abstände.
- Bei vielen Wörtern (z. B. Übung) scrollt nur der Wortbereich (höchstens ca. ein Viertel der Bildschirmhöhe); Zähler, „Neu starten“ und „Prüfen“ bleiben immer sichtbar.

## Version 2.2 – 01.12.2026

### Neu
- Gruppen mit 3 und 4 Rollen (`n=3`, `n=4`; Rollen C orange, D lila). Lücken und Füllwörter reihum, Lösungswort in n Teile (erste Rollen bei Rest je ein Buchstabe mehr).
- Lückenzähler oben in der Wortleiste: „Du füllst 3 von 8 Lücken.“ und Stand „0 / 3“; Übung: „Du füllst alle 8 Lücken.“
- Meldung, wenn ein Text weniger Lücken hat als die Gruppe Personen.
- Testseite `test.html`: prüft Importtext, Verteilung, Lösungswort-Teile und Auswertung für 1–4 Rollen (33 Tests, Aufruf über `http://localhost:8000/test.html`).

### Geändert
- Auswertung als eigene Funktion `auswerten()` und Zahl der eigenen Lücken als `eigeneLuecken()` aus der Oberfläche herausgelöst; Logikfunktionen über `window.LueckentextLogik` für die Testseite zugänglich.

## Version 2.1 – 01.12.2026

### Geändert
- Text wird per Einzelabruf über die Datensatz-ID geladen (`/api/collections/texte/records/<ID>`), nicht mehr über `kennung` und eine Listenabfrage. Link: `?text=<15-stellige ID>&n=2&rolle=A`. Voraussetzung für die gesperrte List-Regel von `texte`.
- Es werden nur die Felder `titel`, `luecken`, `importtext` abgerufen.

### Neu
- Getrennte Meldungen für unbekannte Text-ID (404), zu viele Anfragen (429), Serverfehler und fehlende Verbindung; unerwartete Fehler werden angezeigt statt still verschluckt.

## Version 2.0 – 28.11.2026

### Neu
- Text wird aus PocketBase geladen (`https://db.cloudteaching.de`, Sammlung `texte`); Aufruf über `?text=bwl-01&n=2&rolle=A`, Übung über `n=1`.
- Meldungen bei unvollständigem Link, unbekanntem Text, fehlerhaftem Text und fehlender Verbindung (Wartezeit 10 Sekunden).
- Code in Bausteine gegliedert (Einstellungen, Adresse, Laden, Importtext, Rollen/Verteilung, Oberfläche) – vorbereitet für 3 und 4 Rollen.
- Farben für Rolle C (orange) und D (lila) vorbereitet.

### Geändert
- Importtext steht nicht mehr im Quelltext.
- Füllwörter reihum verteilt: bei 2 Rollen 4 je Rolle (vorher 2).
- Lückenzahl wird gegen das Feld `luecken` des Datensatzes geprüft (statt fest 8); Lösungswort mindestens 6 Buchstaben.
- Ergebnis nennt den Teil des Lösungsworts als „Teil 1 von 2“ statt Anfang/Ende.
- Alte Links `?rolle=A` ohne `text` funktionieren nicht mehr.

### Offen
- Gruppen mit 3 und 4 Rollen, Lückenzähler, Prüfversuche, Lösung anzeigen, Speichern auf dem Gerät (folgende Schritte).

## Version 1.2 – 27.11.2026

### Geändert
- Kopfzeile kleiner: Rolle und Titel in einer Zeile, kleinere Schrift, weniger Innenabstand.
- Bedienhinweis vom Seitenanfang unter den Text verschoben (über der Versionsangabe), kleiner und grau.

### Getestet
- 27.11.2026: alle Tests laut Testplan Version 1 auf echten Geräten erfolgreich. Version 1 abgeschlossen.

## Version 1.1 – 27.11.2026

### Neu
- Umgekehrte Reihenfolge möglich: erst leere Lücke antippen (dicker Rahmen), dann Wort antippen → Wort wird eingesetzt. Erneutes Antippen der Lücke hebt die Auswahl auf. Reihenfolge Wort → Lücke funktioniert weiter.

### Geändert
- Hinweistext oben: „Wort und Lücke antippen – in beliebiger Reihenfolge.“

## Version 1.0 – 25.11.2026

### Neu
- Eine HTML-Datei ohne externe Bibliotheken; Importtext im markierten Bereich am Anfang des Quelltexts.
- Prüfung des Importtexts beim Laden (Titel, Lösungswort, Text, Füllwörter, genau 8 Lücken, Klammern, Dubletten, Füllwort = Lösungswort, Lösungswort ≥ 4 Buchstaben) mit verständlichen Meldungen.
- Rollen über die Adresse: `?rolle=A` (blau), `?rolle=B` (grün), `?rolle=solo` (grau, Übung). Ohne Rolle: Auswahlseite mit drei Links.
- Verteilung: Lücken abwechselnd A/B; Füllwörter abwechselnd, je Rolle 2. Übung: alle Lösungs- und Füllwörter.
- Bedienung: Wort antippen, dann Lücke antippen; befüllte Lücke antippen gibt das Wort frei; Wort auf befüllte Lücke ersetzt das alte.
- Wortleiste fest am unteren Rand, Wörter gemischt, eingesetzte Wörter ausgegraut.
- Leere Lücken gleich breit, befüllte passen sich an.
- Prüfen: Fehlerzahl, falsche Lücken mit rotem Rand; ohne Fehler Teil des Lösungsworts (A größere Hälfte) mit Aufforderung zum Zusammensetzen; Übung zeigt das ganze Lösungswort.
- „Neu starten“ mit Bestätigung durch zweites Antippen (3 Sekunden).
- Versionsnummer und Datum am Seitenende.
- „Prüfen“ wird aktiv, sobald 4 Wörter eingesetzt sind (Anzahl der eigenen Lücken); im Übungsmodus, sobald alle 8 Lücken gefüllt sind. Pflichtenheft Punkt 6 angepasst (bestätigt 27.11.2026).

### Geändert
- Datei heißt im Repository `index.html` statt `luecke_v1.0.html`; online unter https://henningschmidt1.github.io/lueckentext/?rolle=A (bzw. `B`, `solo`).


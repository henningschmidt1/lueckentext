/// <reference path="../pb_data/types.d.ts" />
// Vergibt neuen Schulen automatisch die nächste fortlaufende Nummer (1, 2, 3, …).
// Gilt für Anlegen über die API und über den Admin-Bereich.
// Ablage auf dem Server: /opt/pocketbase/pb_hooks/schulen_nummer.pb.js – danach PocketBase neu starten.
// Stand 04.12.2026: kein try/catch mehr. findRecordsByFilter liefert ohne Treffer eine leere Liste;
// jeder andere Fehler (z. B. Datenbank) bricht das Anlegen mit Fehlermeldung ab, statt still Nummer 1 zu vergeben.
onRecordCreate((e) => {
  if (!e.record.getInt("nummer")) {
    let hoechste = 0;
    const liste = e.app.findRecordsByFilter("schulen", "nummer > 0", "-nummer", 1, 0);
    if (liste.length > 0) hoechste = liste[0].getInt("nummer");
    e.record.set("nummer", hoechste + 1);
  }
  e.next();
}, "schulen");

/* Kooperativer Lückentext – gemeinsame Logik für index.html, lehrer.html und test.html
   Version 3.19 – 12.12.2026
   Nur reine Funktionen ohne Oberfläche und ohne Serverzugriff. */
(function(){
"use strict";

var ROLLEN = ["A", "B", "C", "D"];

/* =====================================================================
   BAUSTEIN: Hilfsfunktionen
   ===================================================================== */
function norm(s){ return s.trim().replace(/\s+/g, " ").toLowerCase(); }
function anfang(s){ s = s.replace(/\s+/g, " ").trim(); return s.length > 15 ? s.slice(0, 15) : s; }
function ende(s){ s = s.replace(/\s+/g, " ").trim(); return s.length > 15 ? s.slice(-15) : s; }
function mischen(a){
  for (var i = a.length - 1; i > 0; i--){
    var j = Math.floor(Math.random() * (i + 1)); var t = a[i]; a[i] = a[j]; a[j] = t;
  }
  return a;
}

/* =====================================================================
   BAUSTEIN: Importtext lesen und prüfen
   ===================================================================== */
function importLesen(roh, erwarteteLuecken){
  var fehler = [];
  var titel = null, loesungswort = null, textZeilen = null, fuellZeilen = null, modus = null;
  roh.replace(/\r/g, "").split("\n").forEach(function(z){
    var t = z.trim(), m;
    if ((m = t.match(/^Titel:\s*(.*)$/i))){ titel = m[1].trim(); modus = null; return; }
    if ((m = t.match(/^Lösungswort:\s*(.*)$/i))){ loesungswort = m[1].trim(); modus = null; return; }
    if ((m = t.match(/^Text:\s*(.*)$/i))){ textZeilen = []; modus = "text"; if (m[1]) textZeilen.push(m[1]); return; }
    if ((m = t.match(/^Füllwörter:\s*(.*)$/i))){ fuellZeilen = []; modus = "fuell"; if (m[1]) fuellZeilen.push(m[1]); return; }
    if (modus === "text") textZeilen.push(z);
    else if (modus === "fuell") fuellZeilen.push(z);
  });

  if (!titel) fehler.push("Titel fehlt.");
  if (!loesungswort) fehler.push("Lösungswort fehlt.");
  else if (loesungswort.replace(/\s/g, "").length < 6) fehler.push("Lösungswort „" + loesungswort + "“ ist zu kurz (mindestens 6 Buchstaben).");

  var absaetze = [], luecken = [];
  if (!textZeilen || !textZeilen.join("").trim()) fehler.push("Text fehlt.");
  else {
    textZeilen.join("\n").split(/\n\s*\n/).forEach(function(abs){
      abs = abs.replace(/\s*\n\s*/g, " ").trim();
      if (!abs) return;
      var teile = [], puffer = "", i = 0;
      while (i < abs.length){
        var c = abs[i];
        if (c === "["){
          var zu = abs.indexOf("]", i + 1), auf = abs.indexOf("[", i + 1);
          if (zu === -1 || (auf !== -1 && auf < zu)){
            fehler.push("Klammer nach ‚" + anfang(abs.slice(i + 1)) + "…‘ nicht geschlossen.");
            puffer += c; i++; continue;
          }
          var wort = abs.slice(i + 1, zu).replace(/\s+/g, " ").trim();
          if (!wort) fehler.push("Leere Klammer [ ] nach ‚…" + ende(puffer) + "‘ – in jede Klammer gehört das gesuchte Lösungswort.");
          else {
            if (puffer) teile.push(puffer);
            puffer = "";
            teile.push({ luecke: luecken.length });
            luecken.push(wort);
          }
          i = zu + 1; continue;
        }
        if (c === "]"){ fehler.push("Schließende Klammer ohne öffnende nach ‚…" + ende(puffer) + "‘."); i++; continue; }
        puffer += c; i++;
      }
      if (puffer) teile.push(puffer);
      absaetze.push(teile);
    });
    if (!luecken.length) fehler.push("Keine Lücken gefunden.");
    else if (erwarteteLuecken && luecken.length !== erwarteteLuecken)
      fehler.push(luecken.length + " Lücken gefunden (erwartet: " + erwarteteLuecken + ").");
  }

  var fuell = [];
  if (!fuellZeilen) fehler.push("Füllwörter fehlen.");
  else {
    fuell = fuellZeilen.join(" ").split(";").map(function(w){ return w.replace(/\s+/g, " ").trim(); }).filter(Boolean);
  }

  var gesehen = {};
  luecken.forEach(function(w){
    var k = norm(w);
    if (gesehen[k] === "L") fehler.push("Lösungswort ‚" + w + "‘ kommt doppelt vor.");
    gesehen[k] = "L";
  });
  fuell.forEach(function(w){
    var k = norm(w);
    if (gesehen[k] === "L") fehler.push("Füllwort ‚" + w + "‘ ist auch ein Lösungswort.");
    else if (gesehen[k] === "F") fehler.push("Füllwort ‚" + w + "‘ kommt doppelt vor.");
    else gesehen[k] = "F";
  });

  var woerter = textZeilen ? woerterZaehlen(textZeilen.join(" ")) : 0;
  return { fehler: fehler, titel: titel, loesungswort: loesungswort, absaetze: absaetze, luecken: luecken, fuell: fuell, woerter: woerter };
}

/* =====================================================================
   BAUSTEIN: Rollen und Verteilung (für 1–4 Rollen vorbereitet)
   ===================================================================== */
function rollenIndex(rolle){ return ROLLEN.indexOf(rolle); }

// Lücken reihum A, B, C, D, A, … – bei Rest haben die ersten Rollen eine mehr
function lueckeGehoert(i, n){ return ROLLEN[i % n]; }

// Wörter einer Rolle: eigene Lösungswörter + Füllwörter reihum; Übung: alle
function woerterFuer(daten, n, rolle){
  if (n === 1) return daten.luecken.concat(daten.fuell);
  var r = rollenIndex(rolle), liste = [];
  daten.luecken.forEach(function(w, i){ if (i % n === r) liste.push(w); });
  daten.fuell.forEach(function(w, i){ if (i % n === r) liste.push(w); });
  return liste;
}

// Lösungswort in n Teile; bei Rest erhalten die ersten Rollen je einen Buchstaben mehr
function loesungswortTeil(wort, n, rolle){
  var r = rollenIndex(rolle), basis = Math.floor(wort.length / n), rest = wort.length % n, start = 0;
  for (var i = 0; i < r; i++) start += basis + (i < rest ? 1 : 0);
  return wort.slice(start, start + basis + (r < rest ? 1 : 0));
}

// Anzahl der Lücken, die eine Rolle füllen muss (Übung: alle)
function eigeneLuecken(anzahl, n, rolle){
  if (n === 1) return anzahl;
  var r = rollenIndex(rolle);
  return Math.floor(anzahl / n) + (r < anzahl % n ? 1 : 0);
}

/* =====================================================================
   BAUSTEIN: Auswertung
   loesungen: Lösungswörter je Lücke; eingesetzt: eingesetztes Wort je
   Lücke oder null. Ergebnis: Nummern der falschen Lücken.
   Eigene Lücke falsch, wenn leer oder falsches Wort; fremde Lücke
   falsch, wenn dort ein Wort steht (alle Wörter dieses Geräts sind eigene).
   ===================================================================== */
function auswerten(loesungen, eingesetzt, n, rolle){
  var falsch = [];
  loesungen.forEach(function(loesung, i){
    var w = eingesetzt[i];
    var eigen = n === 1 || lueckeGehoert(i, n) === rolle;
    var fehler = eigen ? (w === null || norm(w) !== norm(loesung)) : w !== null;
    if (fehler) falsch.push(i);
  });
  return falsch;
}

/* =====================================================================
   BAUSTEIN: Wortzahl und Stufen „Textlänge und Lücken“ (Lehrerseite)
   Wörter = durch Leerzeichen getrennte Teile mit mindestens einem Buchstaben
   oder einer Ziffer; Lösungswörter in [Klammern] zählen mit.
   ===================================================================== */
function woerterZaehlen(text){
  return String(text).replace(/[\[\]]/g, " ").split(/\s+/).filter(function(t){ return /[0-9A-Za-zÄÖÜäöüß]/.test(t); }).length;
}

// Anzahl Füllwörter nach Lückenzahl (Entscheidung 02.12.2026): bis 8 Lücken 4, bis 16 Lücken 6, darüber 8.
// Verteilung reihum, z. B. 6 Füllwörter bei 4 Rollen: 2, 2, 1, 1
function fuellwoerterAnzahl(luecken){ return luecken <= 8 ? 4 : luecken <= 16 ? 6 : 8; }

// Grundlage: 1 Lücke je 20–25 Wörter, 500 Wörter je DIN-A4-Seite, Wortzahl ±10 % (Pflichtenheft A4)
var STUFEN = [
  { luecken: 8,  ziel: 170, von: 150, bis: 190, seite: "⅓ DIN-A4-Seite" },
  { luecken: 12, ziel: 250, von: 225, bis: 275, seite: "½ DIN-A4-Seite" },
  { luecken: 16, ziel: 375, von: 340, bis: 410, seite: "¾ DIN-A4-Seite" },
  { luecken: 24, ziel: 500, von: 450, bis: 550, seite: "1 DIN-A4-Seite" }
].map(function(st){ st.fuell = fuellwoerterAnzahl(st.luecken); return st; });

// Warnung, wenn die Wortzahl mehr als 10 % vom Zielwert der Stufe abweicht; sonst null
function wortzahlWarnung(woerter, stufe){
  if (Math.abs(woerter - stufe.ziel) <= stufe.ziel * 0.1) return null;
  return "Der Text hat " + woerter + " Wörter (Ziel " + stufe.ziel + ", empfohlen " + stufe.von + "–" + stufe.bis + ").";
}

// Vorlage für die KI (Pflichtenheft Abschnitt 8)
function vorlageErstellen(a, stufe){
  function wert(x, ersatz){ x = String(x || "").trim(); return x || ersatz; }
  var fuell = typeof a.fuell === "number" ? a.fuell : stufe.fuell;   // 0 ist eine gültige Anzahl
  return [
    "Erstelle einen Lückentext für eine kooperative Gruppenaufgabe.",
    "Dein Text wird von einem Programm eingelesen. Halte dich deshalb genau an die Vorgaben und das Ausgabeformat.",
    "",
    "Fach: " + wert(a.fach, "[Fach eintragen]"),
    "Zielgruppe: " + wert(a.klasse, "[Klasse / Bildungsgang eintragen]"),
    "Thema: " + wert(a.thema, "[Thema eintragen]"),
    "Inhaltsbeschreibung: " + wert(a.inhalt, "[optional: Inhalt und Anforderungen genauer beschreiben]"),
    "Schwierigkeitsgrad: " + wert(a.schwierigkeit, "mittel"),
    "Grundlage: [optional: Stichpunkte oder Material einfügen]",
    "",
    "Vorgaben:",
    "- Fließtext mit " + stufe.von + " bis " + stufe.bis + " Wörtern, sachlich korrekt, Sprache passend zur Zielgruppe. Nur Sachtext: keine Arbeitsaufträge, keine Anrede der Schüler, keine Hinweise zur Gruppenarbeit.",
    "- Genau " + stufe.luecken + " Lücken. Schreibe das gesuchte Fachwort jeweils IN die eckigen Klammern, z. B. „Die [GmbH] haftet nur mit ihrem Gesellschaftsvermögen.“ Das Programm macht aus jedem Wort in Klammern selbst eine Lücke. Leere Klammern [ ] sind nicht erlaubt.",
    "- Jede Lücke ist ein einzelnes Fachwort oder ein kurzer Fachbegriff (max. 3 Wörter).",
    "- Jedes Lösungswort kommt nur einmal als Lücke vor und passt eindeutig nur in genau eine Lücke.",
    "- Keine Lücke darf sich durch die Grammatik verraten (Artikel, Endungen, Groß-/Kleinschreibung beachten).",
    "- Lücken möglichst gleichmäßig über den Text verteilen.",
    fuell ? "- Genau " + fuell + " Füllwörter: Fachbegriffe aus demselben Themenfeld, plausibel, aber in keiner Lücke richtig."
          : "- Keine Füllwörter. Die Zeile „Füllwörter:“ trotzdem ausgeben, ohne Wörter dahinter.",
    "- Ein Lösungswort mit 6 bis 10 Großbuchstaben, ohne Umlaute, passend zum Thema.",
    "",
    "Ausgabe ausschließlich in diesem Format, ohne weitere Erklärungen:",
    "",
    "Titel: ...",
    "Lösungswort: ...",
    "Text:",
    "... Fließtext, das gesuchte Wort steht in eckigen Klammern, z. B. Die [GmbH] haftet ...",
    "Füllwörter:",
    Array.apply(null, Array(fuell)).map(function(x, i){ return "Wort" + (i + 1); }).join("; ")
  ].join("\n");
}

// Titel im Importtext ersetzen (jede Zeile „Titel: …“; fehlt sie, wird sie vorangestellt).
// Die Schülerseite liest den Titel aus dem Importtext, deshalb muss er dort stehen.
function titelErsetzen(roh, titel){
  var zeile = "Titel: " + String(titel).replace(/[\r\n]+/g, " ").trim();
  var zeilen = roh.replace(/\r/g, "").split("\n"), gefunden = false;
  zeilen = zeilen.map(function(z){
    if (/^\s*Titel:/i.test(z)){ gefunden = true; return zeile; }
    return z;
  });
  return gefunden ? zeilen.join("\n") : zeile + "\n" + zeilen.join("\n");
}

// Kennung: Kleinbuchstaben, Ziffern, Bindestrich, 2–40 Zeichen (wie Feld `kennung` in PocketBase)
function kennungGueltig(k){ return /^[a-z0-9-]{2,40}$/.test(String(k)); }

// Eingabe in eine gültige Kennung umwandeln: klein, ä → ae, ö → oe, ü → ue, ß → ss,
// andere Akzente ohne Zeichen (é → e), Leerzeichen/Unterstrich → -, übrige Zeichen entfernt, höchstens 40 Zeichen
function kennungNormalisieren(text){
  return String(text).toLowerCase()
    .replace(/ä/g, "ae").replace(/ö/g, "oe").replace(/ü/g, "ue").replace(/ß/g, "ss")
    .normalize("NFD").replace(/[\u0300-\u036f]/g, "")
    .replace(/[\s_]/g, "-")
    .replace(/[^a-z0-9-]/g, "")
    .slice(0, 40);
}

/* =====================================================================
   BAUSTEIN: Speicherschlüssel (Speichern auf dem Gerät)
   ===================================================================== */
function speicherSchluessel(textId, n, rolle){ return "lueckentext:" + textId + ":" + n + ":" + rolle; }

/* =====================================================================
   BAUSTEIN: Schülerlink (Parameter für index.html bzw. gruppe.html)
   n = 1: Übung ohne Rolle; sonst Rolle A–D passend zur Gruppengröße.
   g (optional, ab 3.1): Gruppennummer für die Echtzeit-Seite gruppe.html
   ===================================================================== */
function linkParameter(textId, n, rolle, g){
  if (n === 1) return "?text=" + encodeURIComponent(textId) + "&n=1";
  return "?text=" + encodeURIComponent(textId) + "&n=" + n + (g ? "&g=" + g : "") + "&rolle=" + rolle;
}

/* =====================================================================
   BAUSTEIN: Echtzeit in der Gruppe (Version 3, gruppe.html)
   Eine Eingabe aus PocketBase (Sammlung `eingaben`) hat die Felder
   id, feld (Lückennummer als Text), wert (Wort), rolle (A–D).
   Belegung = Liste je Lücke: null oder { id, wert, rolle }.
   Gruppenstatus: "" = offen, "geloest", "aufgeloest" (Lösung angezeigt).
   ===================================================================== */
var GRUPPEN_MAX = 35, VERSUCHE_MAX = 3;

// Adresse ?text=<ID>&n=2..4&g=1..35&rolle=A..D prüfen (suche = location.search)
function gruppenAdresse(suche){
  var q = new URLSearchParams(suche || "");
  var text = (q.get("text") || "").trim();
  var n = parseInt(q.get("n") || "", 10);
  var g = parseInt(q.get("g") || "", 10);
  var rolle = (q.get("rolle") || "").trim().toUpperCase();
  var fehler = [];
  if (!/^[a-z0-9]{15}$/.test(text)) fehler.push("Die Text-ID in der Adresse fehlt oder ist ungültig. Bitte den QR-Code erneut scannen.");
  if (!(n >= 2 && n <= 4)) fehler.push("Die Gruppengröße fehlt oder ist ungültig (möglich: 2 bis 4).");
  if (!(g >= 1 && g <= GRUPPEN_MAX)) fehler.push("Die Gruppennummer fehlt oder ist ungültig (möglich: 1 bis " + GRUPPEN_MAX + ").");
  if (n >= 2 && n <= 4 && ROLLEN.slice(0, n).indexOf(rolle) === -1) fehler.push("Die Rolle fehlt oder passt nicht zur Gruppengröße (möglich: " + ROLLEN.slice(0, n).join(", ") + ").");
  return { text: text, n: n, g: g, rolle: rolle, fehler: fehler };
}

// Eingaben der Gruppe in die Belegung je Lücke umwandeln; ungültige Lückennummern werden ignoriert
function belegungAusEingaben(eingaben, anzahl){
  var belegung = [];
  for (var i = 0; i < anzahl; i++) belegung.push(null);
  (eingaben || []).forEach(function(e){
    var i = /^[0-9]+$/.test(String(e.feld)) ? Number(e.feld) : -1;
    if (i >= 0 && i < anzahl) belegung[i] = { id: e.id, wert: e.wert, rolle: e.rolle };
  });
  return belegung;
}

// Wie wird eine Lücke angezeigt?
// "leer" | "eigen" (eigenes Wort) | "fremd" (Wort einer anderen Rolle, nach dem Aufdecken)
// | "gesperrt" (von einer anderen Rolle belegt, vor dem Aufdecken: nur Rollenbuchstabe, kein Wort)
function lueckeAnzeige(eintrag, meineRolle, aufgedeckt){
  if (!eintrag) return { art: "leer", text: "", rolle: null };
  if (eintrag.rolle === meineRolle) return { art: "eigen", text: eintrag.wert, rolle: eintrag.rolle };
  if (aufgedeckt) return { art: "fremd", text: eintrag.wert, rolle: eintrag.rolle };
  return { art: "gesperrt", text: "", rolle: eintrag.rolle };
}

// Gefüllte Lücken der ganzen Gruppe
function gefuellteLuecken(belegung){
  return belegung.filter(function(e){ return e !== null; }).length;
}

// Von dieser Rolle eingesetzte Wörter (egal in welcher Lücke)
function eingesetztVon(belegung, rolle){
  return belegung.filter(function(e){ return e !== null && e.rolle === rolle; }).length;
}

// „Aufdecken“ aktiv, sobald die Rolle so viele Wörter eingesetzt hat, wie sie eigene Lücken hat
function aufdeckenMoeglich(belegung, n, rolle){
  return eingesetztVon(belegung, rolle) >= eigeneLuecken(belegung.length, n, rolle);
}

// „Prüfen“ aktiv, wenn alle Lücken gefüllt sind, die Gruppe offen ist und Versuche übrig sind
function pruefenMoeglich(belegung, gruppe){
  return gefuellteLuecken(belegung) === belegung.length && (gruppe.status || "") === "" &&
         (gruppe.versuche || 0) < VERSUCHE_MAX;
}

// Gemeinsames Prüfen: alle Lücken zählen, egal wer das Wort eingesetzt hat (wie Übung, n = 1)
function gruppeAuswerten(loesungen, belegung){
  return auswerten(loesungen, belegung.map(function(e){ return e ? e.wert : null; }), 1, "solo");
}

// Ist ein Wort dieser Rolle schon eingesetzt? (für die Wortleiste)
function wortBenutzt(belegung, rolle, wort){
  return belegung.some(function(e){ return e !== null && e.rolle === rolle && e.wert === wort; });
}

/* ---------- Version 3.7: Adminbereich (Kollegium) ---------- */
// Zeichen für Startpasswörter ohne leicht verwechselbare Zeichen (i, l, o, I, O, 0, 1)
var PASSWORT_ZEICHEN = "abcdefghjkmnpqrstuvwxyzABCDEFGHJKLMNPQRSTUVWXYZ23456789";

// Startpasswort aus Zufallsbytes (0–255, z. B. crypto.getRandomValues), Form „abcd-efgh-jkmn“.
// Bytes ab der Grenze werden verworfen, damit jedes Zeichen gleich wahrscheinlich ist; reichen die Bytes nicht: null
function startpasswort(zufall){
  var grenze = 256 - 256 % PASSWORT_ZEICHEN.length, z = "";
  for (var i = 0; i < zufall.length && z.length < 12; i++){
    if (zufall[i] < grenze) z += PASSWORT_ZEICHEN.charAt(zufall[i] % PASSWORT_ZEICHEN.length);
  }
  return z.length < 12 ? null : z.slice(0, 4) + "-" + z.slice(4, 8) + "-" + z.slice(8);
}

// Anzahl Texte je Wert eines Feldes: { wert: Anzahl }; Standard: je Konto (Feld besitzer), ab 3.13 auch je Fach (fach_id)
function texteZaehlen(texte, feld){
  feld = feld || "besitzer";
  var z = {};
  texte.forEach(function(t){ z[t[feld]] = (z[t[feld]] || 0) + 1; });
  return z;
}

/* ---------- Version 3.9: Texte freigeben und kopieren ---------- */
// Kennung für die Kopie eines freigegebenen Textes: die Original-Kennung, wenn sie bei der Lehrkraft frei ist,
// sonst „-kopie“, „-kopie2“, „-kopie3“ … (höchstens 40 Zeichen; der Anfang wird bei Bedarf gekürzt)
function kennungFuerKopie(kennung, vorhandene){
  var belegt = {};
  vorhandene.forEach(function(k){ belegt[k] = true; });
  if (!belegt[kennung]) return kennung;
  for (var i = 1; ; i++){
    var zusatz = "-kopie" + (i === 1 ? "" : i);
    var neu = kennung.slice(0, 40 - zusatz.length).replace(/-+$/, "") + zusatz;
    if (!belegt[neu]) return neu;
  }
}

/* ---------- Version 3.11: Meldungen (Adminbereich) ---------- */
// PocketBase-Filter aus der Auswahl im Bereich „Meldungen“. Leere Werte = alle.
// Nur feste Werte aus den Auswahllisten werden übernommen (Schutz vor eingeschleusten Filtern).
var MELDUNG_WERTE = {
  quelle: ["feedback", "automatisch"],
  art: ["fehler_tool", "fehler_text", "vorschlag", "sonstiges", "netz", "server", "programm"],
  status: ["neu", "in_arbeit", "erledigt"],
  seite: ["lehrer", "index", "gruppe"]
};
function meldungenFilter(auswahl, jetztMs){
  var teile = [];
  Object.keys(MELDUNG_WERTE).forEach(function(feld){
    var w = auswahl[feld];
    if (w && MELDUNG_WERTE[feld].indexOf(w) !== -1) teile.push(feld + ' = "' + w + '"');
  });
  var tage = Number(auswahl.tage);
  if (tage > 0){
    var ab = new Date(jetztMs - tage * 24 * 60 * 60 * 1000).toISOString().replace("T", " ").slice(0, 19);
    teile.push('created >= "' + ab + '"');
  }
  return teile.join(" && ");
}

// CSV für Excel (deutsch): Trennzeichen Semikolon, Felder in Anführungszeichen, Zeilenende CRLF.
// Zellen, die mit = + - @ beginnen, erhalten ein ' davor (sonst führt Excel sie als Formel aus).
function csvErstellen(kopf, zeilen){
  function zelle(w){
    var t = w == null ? "" : String(w);
    if (/^[=+\-@\t\r]/.test(t)) t = "'" + t;
    return '"' + t.replace(/"/g, '""') + '"';
  }
  return [kopf].concat(zeilen).map(function(z){ return z.map(zelle).join(";"); }).join("\r\n");
}

/* ---------- Version 3.13: Fächerliste je Schule ---------- */
// Name eines Fachs vereinheitlichen: Leerzeichen am Rand weg, mehrere Leerzeichen zu einem, höchstens 60 Zeichen
function fachNormalisieren(name){
  return String(name || "").trim().replace(/\s+/g, " ").slice(0, 60);
}
// Vorhandenes Fach mit gleicher Schreibweise (ohne Groß-/Kleinschreibung und Leerzeichen) oder null
function fachFinden(name, faecher){
  var k = fachNormalisieren(name).toLowerCase();
  if (!k) return null;
  for (var i = 0; i < faecher.length; i++){
    if (fachNormalisieren(faecher[i].name).toLowerCase() === k) return faecher[i];
  }
  return null;
}
// Anzeigename des Fachs eines Textes: aus der Fächerliste (fach_id), sonst das bisher eingetippte Fach
function fachName(text, faecherNachId){
  var f = text.fach_id && faecherNachId[text.fach_id];
  return f ? f.name : (text.fach || "");
}
// Filter „Fach“: "" = alle, "ohne" = Texte ohne Zuordnung zur Fächerliste, sonst die ID des Fachs
function fachPasst(text, auswahl){
  if (!auswahl) return true;
  if (auswahl === "ohne") return !text.fach_id;
  return text.fach_id === auswahl;
}

/* ---------- Version 3.14: Anzahl Füllwörter frei wählbar ---------- */
var FUELL_MIN = 0, FUELL_MAX = 16;
// Eingabe im Zahlenfeld in eine gültige Anzahl bringen (ganze Zahl 0–16, seit 3.16; vorher 4–16); leer oder unlesbar: ersatz
function fuellwoerterEingabe(eingabe, ersatz){
  var z = Math.round(Number(String(eingabe).replace(",", ".")));
  if (String(eingabe).trim() === "" || !isFinite(z)) return ersatz;
  return Math.min(FUELL_MAX, Math.max(FUELL_MIN, z));
}

/* ---------- Version 3.17: Hauptversion auf eigenem Server, GitHub Pages als Testversion ---------- */
var HAUPTADRESSE = "https://lueckentext.cloudteaching.de";
// Wo läuft die Seite? "lokal" (eigener Rechner, Datei), "test" (GitHub Pages) oder "haupt" (eigener Server)
function umgebung(host){
  host = String(host || "").toLowerCase();
  if (!host || host === "localhost" || host === "127.0.0.1" || host === "[::1]" || host === "::1" || /\.localhost$/.test(host)) return "lokal";
  if (/\.github\.io$/.test(host)) return "test";
  return "haupt";
}
// Gleiche Seite mit gleichen Parametern auf der Hauptversion (GitHub: /lueckentext/gruppe.html → /gruppe.html).
// Schülerseite immer als Ordner „/“, nie „/index.html“: PocketBase leitet …/index.html?… ohne Parameter auf / um (3.18).
// GitHub Pages liefert Seiten auch ohne „.html“ aus (…/lehrer), PocketBase nicht (404): Name daher immer mit „.html“ (3.19).
// Alles andere (Ordner, index, unbekannte Namen) führt auf die Schülerseite.
var HAUPTSEITEN = ["gruppe", "lehrer"];
function hauptLink(pfad, suche){
  var name = String(pfad || "").split("/").pop().replace(/\.html$/i, "").toLowerCase();
  var datei = HAUPTSEITEN.indexOf(name) !== -1 ? name + ".html" : "";
  return HAUPTADRESSE + "/" + datei + (suche || "");
}

window.LueckentextLogik = {
  ROLLEN: ROLLEN,
  norm: norm, mischen: mischen,
  importLesen: importLesen, rollenIndex: rollenIndex, lueckeGehoert: lueckeGehoert,
  woerterFuer: woerterFuer, loesungswortTeil: loesungswortTeil, eigeneLuecken: eigeneLuecken,
  auswerten: auswerten, speicherSchluessel: speicherSchluessel, linkParameter: linkParameter,
  woerterZaehlen: woerterZaehlen, STUFEN: STUFEN, fuellwoerterAnzahl: fuellwoerterAnzahl, wortzahlWarnung: wortzahlWarnung,
  vorlageErstellen: vorlageErstellen, kennungGueltig: kennungGueltig, kennungNormalisieren: kennungNormalisieren, titelErsetzen: titelErsetzen,
  GRUPPEN_MAX: GRUPPEN_MAX, VERSUCHE_MAX: VERSUCHE_MAX, gruppenAdresse: gruppenAdresse,
  belegungAusEingaben: belegungAusEingaben, lueckeAnzeige: lueckeAnzeige, gefuellteLuecken: gefuellteLuecken,
  eingesetztVon: eingesetztVon, aufdeckenMoeglich: aufdeckenMoeglich, pruefenMoeglich: pruefenMoeglich,
  gruppeAuswerten: gruppeAuswerten, wortBenutzt: wortBenutzt,
  startpasswort: startpasswort, texteZaehlen: texteZaehlen, kennungFuerKopie: kennungFuerKopie,
  MELDUNG_WERTE: MELDUNG_WERTE, meldungenFilter: meldungenFilter, csvErstellen: csvErstellen,
  fachNormalisieren: fachNormalisieren, fachFinden: fachFinden, fachName: fachName, fachPasst: fachPasst,
  FUELL_MIN: FUELL_MIN, FUELL_MAX: FUELL_MAX, fuellwoerterEingabe: fuellwoerterEingabe,
  HAUPTADRESSE: HAUPTADRESSE, umgebung: umgebung, hauptLink: hauptLink
};
})();

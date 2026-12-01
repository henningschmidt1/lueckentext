/* Kooperativer Lückentext – gemeinsame Logik für index.html, lehrer.html und test.html
   Version 2.7 – 01.12.2026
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
          if (!wort) fehler.push("Leere Klammer [ ] nach ‚…" + ende(puffer) + "‘.");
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
    if (fuell.length < 4) fehler.push("Nur " + fuell.length + " Füllwörter gefunden (mindestens 4, empfohlen 8).");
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

  return { fehler: fehler, titel: titel, loesungswort: loesungswort, absaetze: absaetze, luecken: luecken, fuell: fuell };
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
   BAUSTEIN: Speicherschlüssel (Speichern auf dem Gerät)
   ===================================================================== */
function speicherSchluessel(textId, n, rolle){ return "lueckentext:" + textId + ":" + n + ":" + rolle; }

window.LueckentextLogik = {
  ROLLEN: ROLLEN,
  norm: norm, mischen: mischen,
  importLesen: importLesen, rollenIndex: rollenIndex, lueckeGehoert: lueckeGehoert,
  woerterFuer: woerterFuer, loesungswortTeil: loesungswortTeil, eigeneLuecken: eigeneLuecken,
  auswerten: auswerten, speicherSchluessel: speicherSchluessel
};
})();

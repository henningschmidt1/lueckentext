/* Kooperativer Lückentext – Feedback-Formular und automatisches Fehlerprotokoll
   Version 3.11 – 11.12.2026
   Geladen von lehrer.html, index.html und gruppe.html (Entscheidung 11.12.2026: gemeinsame Datei innerhalb
   des Lückentext-Tools wie logik.js). Schreibt in die Sammlung `meldungen` (nur Anlegen; Lesen nur Admins).
   Gespeichert werden keine Eingaben der Schüler, keine Passwörter, keine IP-Adressen; auf der Lehrerseite
   setzt der Server das Konto aus der Anmeldung (Hook lueckentext_meldungen.pb.js).
   Ohne Verbindung: Einträge im localStorage zwischenspeichern (höchstens 20) und später senden.
   Gleiche automatische Einträge höchstens einmal pro Minute. Fehler beim Senden werden nicht protokolliert. */
(function(){
"use strict";

var SERVER = "https://db.cloudteaching.de";
var PUFFER_SCHLUESSEL = "lueckentext-meldungen";
var PUFFER_MAX = 20, SPERRE_MS = 60000, TEXT_MAX = 1000, KNOPF_SPERRE_MS = 10000;
var ARTEN_FEEDBACK = [["fehler_tool", "Fehler im Tool"], ["fehler_text", "Fehler im Text"], ["vorschlag", "Vorschlag"], ["sonstiges", "Sonstiges"]];

/* ---------- reine Funktionen (getestet in test.html) ---------- */

// Gerätetyp grob aus Browserkennung und Touch-Punkten (iPad meldet sich als Mac mit Touch)
function geraetetypAus(ua, touchPunkte){
  ua = String(ua || "");
  if (/iPad|Tablet/i.test(ua) || (/Macintosh/.test(ua) && touchPunkte > 1)) return "tablet";
  if (/iPhone|iPod|Mobi/i.test(ua)) return "handy";
  if (/Android/i.test(ua)) return "tablet";
  return "pc";
}

// Datensatz für `meldungen` aus Seitenkontext und Angaben; nur erlaubte Felder, Längen begrenzt
function eintragBauen(kontext, angaben){
  var e = {
    quelle: angaben.quelle, art: angaben.art,
    text: String(angaben.text || "").trim().slice(0, TEXT_MAX),
    seite: kontext.seite, version: String(kontext.version || "").replace(/[^0-9.]/g, "").slice(0, 20),
    geraetetyp: kontext.geraetetyp || "pc"
  };
  if (angaben.aktion) e.aktion = String(angaben.aktion).slice(0, 60);
  if (typeof angaben.statuscode === "number" && angaben.statuscode >= 0 && angaben.statuscode <= 999) e.statuscode = angaben.statuscode;
  if (/^[a-z0-9]{15}$/.test(kontext.textId || "")) e.text_id = kontext.textId;
  if (kontext.n >= 1 && kontext.n <= 4) e.n = kontext.n;
  if (["A", "B", "C", "D", "solo"].indexOf(kontext.rolle) !== -1) e.rolle = kontext.rolle;
  return e;
}

// Zwischenspeicher: neuen Eintrag anhängen, älteste verwerfen, wenn mehr als max
function pufferAufnehmen(liste, eintrag, max){
  return liste.concat([eintrag]).slice(-max);
}

// Art eines automatischen Eintrags aus dem HTTP-Status (0 = keine Verbindung)
function artAusStatus(status){
  return status === 0 ? "netz" : "server";
}

/* ---------- Zustand ---------- */
var kontext = { seite: "", version: "", textId: "", n: 0, rolle: "", token: null, geraetetyp: "pc" };
var zuletzt = {};      // Schlüssel art|aktion|text → Zeitpunkt
var sendetPuffer = false;

function pufferLesen(){
  try {
    var roh = window.localStorage.getItem(PUFFER_SCHLUESSEL);
    var l = roh ? JSON.parse(roh) : [];
    return Array.isArray(l) ? l : [];
  } catch (err){
    console.warn("Zwischenspeicher für Meldungen nicht lesbar.", err);
    return [];
  }
}
function pufferSchreiben(liste){
  try {
    if (liste.length) window.localStorage.setItem(PUFFER_SCHLUESSEL, JSON.stringify(liste));
    else window.localStorage.removeItem(PUFFER_SCHLUESSEL);
  } catch (err){ console.warn("Meldung kann auf diesem Gerät nicht zwischengespeichert werden.", err); }
}

// Ergebnis: "ok", "spaeter" (keine Verbindung, 429, Serverfehler) oder "verworfen" (vom Server abgelehnt)
function uebertragen(eintrag){
  var kopf = { "Content-Type": "application/json" };
  var token = kontext.token ? kontext.token() : "";
  if (token) kopf.Authorization = token;
  return fetch(SERVER + "/api/collections/meldungen/records", {
    method: "POST", headers: kopf, body: JSON.stringify(eintrag), keepalive: true
  }).then(function(antwort){
    if (antwort.ok) return "ok";
    if (antwort.status === 429 || antwort.status >= 500) return "spaeter";
    console.warn("Meldung vom Server abgelehnt (" + antwort.status + ").");
    return "verworfen";
  }, function(){ return "spaeter"; });
}

function senden(eintrag){
  return uebertragen(eintrag).then(function(ergebnis){
    if (ergebnis === "spaeter") pufferSchreiben(pufferAufnehmen(pufferLesen(), eintrag, PUFFER_MAX));
    else if (ergebnis === "ok") nachsenden();
    return ergebnis;
  });
}

// Zwischengespeicherte Einträge nacheinander senden; was wieder scheitert, bleibt gespeichert
function nachsenden(){
  if (sendetPuffer) return;
  var liste = pufferLesen();
  if (!liste.length) return;
  sendetPuffer = true;
  pufferSchreiben([]);
  var rest = [];
  liste.reduce(function(kette, e){
    return kette.then(function(){
      return uebertragen(e).then(function(erg){ if (erg === "spaeter") rest.push(e); });
    });
  }, Promise.resolve()).then(function(){
    // inzwischen neu gespeicherte Einträge bleiben erhalten; die älteren (rest) kommen davor
    if (rest.length) pufferSchreiben(rest.concat(pufferLesen()).slice(-PUFFER_MAX));
    sendetPuffer = false;
  });
}

/* ---------- automatisches Fehlerprotokoll ---------- */
// art: "netz", "server", "programm" oder "fehler_text"; status nur bei netz/server
function fehler(art, aktion, text, status){
  var schluessel = art + "|" + (aktion || "") + "|" + text;
  var jetzt = Date.now();
  if (zuletzt[schluessel] && jetzt - zuletzt[schluessel] < SPERRE_MS) return;
  zuletzt[schluessel] = jetzt;
  senden(eintragBauen(kontext, { quelle: "automatisch", art: art, aktion: aktion, text: text, statuscode: status }));
}
// 429 (zu viele Anfragen) wird nicht protokolliert: Die Meldung ginge an denselben ausgelasteten Server und
// würde selbst wieder abgelehnt (Schleife; Hinweis Server-Chat 11.12.2026). Das Rate Limit zeigt der Server-Log.
function serverFehler(aktion, text, status){
  if (status === 429) return;
  fehler(artAusStatus(status), aktion, text, status);
}

function programmfehlerAbfangen(){
  window.addEventListener("error", function(ev){
    if (!ev.message || ev.message === "Script error.") return;   // fremde Skripte (z. B. Erweiterungen) liefern keine Angaben
    var ort = String(ev.filename || "").split("/").pop() + ":" + (ev.lineno || 0);
    fehler("programm", "Programmfehler", ev.message + " (" + ort + ")");
  });
  window.addEventListener("unhandledrejection", function(ev){
    var g = ev.reason;
    fehler("programm", "Programmfehler", (g && (g.stack || g.message)) ? String(g.message || g) + (g.stack ? " | " + String(g.stack).split("\n").slice(0, 2).join(" ") : "") : String(g));
  });
}

/* ---------- Feedback-Formular ---------- */
var STIL = ".pr-knopf{font:inherit;font-size:13px;background:none;border:none;color:inherit;text-decoration:underline;cursor:pointer;padding:0;margin-left:8px}" +
  ".pr-hinter{position:fixed;inset:0;background:rgba(0,0,0,.45);z-index:50;display:flex;align-items:center;justify-content:center;padding:12px}" +
  ".pr-form{background:#fff;color:#1a1a1a;border-radius:10px;max-width:460px;width:100%;padding:16px 18px;font-size:16px;line-height:1.4;text-align:left;box-shadow:0 4px 24px rgba(0,0,0,.3)}" +
  ".pr-form h2{margin:0 0 6px;font-size:18px}.pr-form p{margin:0 0 10px;font-size:14px;color:#555}" +
  ".pr-form label{display:block;font-weight:600;font-size:14px;margin:8px 0 4px}" +
  ".pr-form select,.pr-form textarea{font:inherit;width:100%;box-sizing:border-box;padding:8px;border:1px solid #bbb;border-radius:6px}" +
  ".pr-form textarea{min-height:120px;font-size:15px}.pr-zahl{font-size:12px;color:#777;text-align:right}" +
  ".pr-falle{position:absolute;left:-9999px;width:1px;height:1px;overflow:hidden}" +
  ".pr-knoepfe{display:flex;gap:10px;justify-content:flex-end;margin-top:12px}" +
  ".pr-knoepfe button{font:inherit;font-weight:600;padding:8px 14px;border-radius:8px;border:2px solid #37474f;background:#fff;color:#37474f;cursor:pointer}" +
  ".pr-knoepfe button.pr-senden{background:#37474f;color:#fff}.pr-knoepfe button:disabled{opacity:.45;cursor:default}" +
  ".pr-meldung{margin-top:10px;font-size:14px;border-radius:6px;padding:8px 10px}.pr-meldung.ok{background:#e8f5e9;color:#1b5e20}.pr-meldung.fehler{background:#fdecea;color:#c62828}";

function el(tag, klasse, text){
  var e = document.createElement(tag);
  if (klasse) e.className = klasse;
  if (text != null) e.textContent = text;
  return e;
}

var gesperrtBis = 0;
function formularOeffnen(){
  var hinter = el("div", "pr-hinter"), form = el("form", "pr-form");
  form.setAttribute("role", "dialog"); form.setAttribute("aria-modal", "true"); form.noValidate = true;
  form.appendChild(el("h2", null, "Feedback / Fehler melden"));
  form.appendChild(el("p", null, "Bitte keine Namen nennen. Seite, Version und Gerätetyp werden automatisch mitgesendet."));
  var lArt = el("label", null, "Art"); lArt.htmlFor = "prArt";
  var art = el("select"); art.id = "prArt";
  ARTEN_FEEDBACK.forEach(function(a){ var o = el("option", null, a[1]); o.value = a[0]; art.appendChild(o); });
  var lText = el("label", null, "Ihre Nachricht"); lText.htmlFor = "prText";
  var text = el("textarea"); text.id = "prText"; text.maxLength = TEXT_MAX;
  var zahl = el("div", "pr-zahl", "0 / " + TEXT_MAX);
  text.addEventListener("input", function(){ zahl.textContent = text.value.length + " / " + TEXT_MAX; });
  // Lockfeld gegen automatische Eingaben: für Menschen unsichtbar, wird nie ausgefüllt
  var falle = el("div", "pr-falle"); falle.setAttribute("aria-hidden", "true");
  var falleFeld = el("input"); falleFeld.name = "webseite"; falleFeld.tabIndex = -1; falleFeld.autocomplete = "off";
  falle.appendChild(falleFeld);
  var knoepfe = el("div", "pr-knoepfe");
  var abbrechen = el("button", null, "Abbrechen"); abbrechen.type = "button";
  var absenden = el("button", "pr-senden", "Senden"); absenden.type = "submit";
  knoepfe.appendChild(abbrechen); knoepfe.appendChild(absenden);
  var meldung = el("div", "pr-meldung"); meldung.hidden = true;
  [lArt, art, lText, text, zahl, falle, knoepfe, meldung].forEach(function(x){ form.appendChild(x); });
  hinter.appendChild(form);
  document.body.appendChild(hinter);
  text.focus();

  function schliessen(){ hinter.remove(); document.removeEventListener("keydown", taste); }
  function taste(ev){ if (ev.key === "Escape") schliessen(); }
  function zeigen(klasse, t){ meldung.className = "pr-meldung " + klasse; meldung.textContent = t; meldung.hidden = false; }
  document.addEventListener("keydown", taste);
  abbrechen.addEventListener("click", schliessen);
  hinter.addEventListener("click", function(ev){ if (ev.target === hinter) schliessen(); });
  form.addEventListener("submit", function(ev){
    ev.preventDefault();
    if (falleFeld.value){ schliessen(); return; }
    if (Date.now() < gesperrtBis){ zeigen("fehler", "Bitte einige Sekunden warten, bevor Sie erneut senden."); return; }
    if (!text.value.trim()){ zeigen("fehler", "Bitte eine Nachricht eingeben."); text.focus(); return; }
    absenden.disabled = true;
    gesperrtBis = Date.now() + KNOPF_SPERRE_MS;
    senden(eintragBauen(kontext, { quelle: "feedback", art: art.value, text: text.value })).then(function(erg){
      if (erg === "verworfen"){
        absenden.disabled = false;
        zeigen("fehler", "Die Meldung wurde vom Server nicht angenommen. Bitte später erneut versuchen.");
        return;
      }
      text.value = ""; zahl.textContent = "0 / " + TEXT_MAX;
      zeigen("ok", erg === "ok" ? "Danke, Ihre Meldung wurde gesendet." : "Keine Verbindung – die Meldung wird gesendet, sobald das Gerät wieder online ist.");
      abbrechen.textContent = "Schließen";
      setTimeout(function(){ absenden.disabled = false; }, KNOPF_SPERRE_MS);
    });
  });
}

/* ---------- Einrichten ---------- */
// k: { seite, version, textId, n, rolle, token: Funktion → Anmeldetoken oder "", knopfIn: Element für den Knopf }
function einrichten(k){
  kontext.seite = k.seite; kontext.version = k.version;
  kontext.textId = k.textId || ""; kontext.n = k.n || 0; kontext.rolle = k.rolle || "";
  kontext.token = k.token || null;
  kontext.geraetetyp = geraetetypAus(navigator.userAgent, navigator.maxTouchPoints || 0);
  var stil = el("style", null, STIL);
  document.head.appendChild(stil);
  if (k.knopfIn){
    var knopf = el("button", "pr-knopf", "Feedback / Fehler melden"); knopf.type = "button";
    knopf.addEventListener("click", formularOeffnen);
    k.knopfIn.appendChild(knopf);
  }
  programmfehlerAbfangen();
  window.addEventListener("online", nachsenden);
  nachsenden();
}

window.LueckentextProtokoll = {
  einrichten: einrichten, fehler: fehler, serverFehler: serverFehler,
  // für test.html
  geraetetypAus: geraetetypAus, eintragBauen: eintragBauen, pufferAufnehmen: pufferAufnehmen, artAusStatus: artAusStatus
};
})();

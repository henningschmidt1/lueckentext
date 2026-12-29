/// <reference path="../pb_data/types.d.ts" />
// Lückentext 3.18 – Zwischenspeicher der Tool-Seiten (Pflichtenheft 1.43, Punkt 9, Entscheidung 3).
// PocketBase liefert pb_public nur mit Last-Modified aus (Server-Stand 1.38); Browser dürfen Seiten dann eine
// Zeit lang ohne Nachfrage aus dem eigenen Speicher nehmen. „no-cache“ heißt: Der Browser fragt jedes Mal nach
// (meist Antwort 304 ohne Inhalt) und erhält nach dem Einspielen sofort die neue Fassung.
// Gilt für "/" sowie alle .html- und .js-Dateien (GET und HEAD, damit auch „curl -I“ den Header zeigt).
// /api/ ist nicht betroffen (Pfade enden nicht auf .html/.js). Namen laut types.d.ts (Server-Chat, 12.12.2026):
// routerUse, e.request.url.path, e.request.method, e.response.header().set, e.next().
routerUse((e) => {
  const pfad = e.request.url.path
  const methode = e.request.method
  if ((methode === "GET" || methode === "HEAD") && (pfad === "/" || pfad.endsWith(".html") || pfad.endsWith(".js"))) {
    e.response.header().set("Cache-Control", "no-cache")
  }
  return e.next()
})

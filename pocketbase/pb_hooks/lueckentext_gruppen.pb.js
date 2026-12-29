/// <reference path="../pb_data/types.d.ts" />
// Lückentext Version 3.3 – 04.12.2026 – gemeinsames Prüfen und Neu starten für die Sammlung `gruppen`
// Ablage auf dem Server: /opt/pocketbase/pb_hooks/lueckentext_gruppen.pb.js, danach: systemctl restart pocketbase
//
// Grund: `gruppen` darf über die API nicht geändert werden (Update-Regel gesperrt), sonst könnte jeder die
// Prüfversuche zurücksetzen. Beide Routen arbeiten in einer Transaktion:
// - POST /api/lueckentext/pruefen  { gruppe, versuch, falsch }
//   Prüft: Gruppe offen, `versuch` = bisherige Versuche + 1 (zwei gleichzeitige Klicks verbrauchen nur einen
//   Versuch, der zweite erhält 409), alle Lücken gefüllt, `falsch` gültige Lückennummern. Die falschen Lücken
//   berechnet logik.js im Browser (keine doppelte Logik); der Server zählt den Versuch und speichert das Ergebnis.
//   Status danach: "geloest" (0 Fehler), "aufgeloest" (3. Fehlversuch) oder weiter offen ("").
// - POST /api/lueckentext/neustart { gruppe }
//   Nur wenn die Gruppe gelöst oder aufgelöst ist: löscht alle Eingaben der Gruppe, Versuche 0, Status offen.
// Beide ohne Login (Schüler); wer die zufällige Gruppen-ID kennt, kann sie aufrufen (wie die übrigen Regeln).
// Änderungen gehen per Echtzeit an alle Geräte der Gruppe.

routerAdd("POST", "/api/lueckentext/pruefen", (e) => {
    const VERSUCHE_MAX = 3
    const body = e.requestInfo().body || {}
    const gruppeId = String(body.gruppe || "")
    const versuch = Number(body.versuch)
    const falsch = body.falsch
    if (!/^[a-z0-9]{15}$/.test(gruppeId)) throw new BadRequestError("Gruppe fehlt oder ist ungültig.")
    if (!Number.isInteger(versuch) || versuch < 1 || versuch > VERSUCHE_MAX) throw new BadRequestError("Versuch fehlt oder ist ungültig.")
    if (!Array.isArray(falsch)) throw new BadRequestError("Ergebnis fehlt.")

    let ergebnis = null
    e.app.runInTransaction((txApp) => {
        let g
        try {
            g = txApp.findRecordById("gruppen", gruppeId)
        } catch (err) {
            throw new NotFoundError("Gruppe nicht gefunden.")
        }
        if (g.getString("status") !== "") throw new BadRequestError("Die Gruppe ist bereits abgeschlossen.")
        if (g.getInt("versuche") !== versuch - 1) {
            ergebnis = { konflikt: true }
            return
        }
        const anzahl = txApp.findRecordById("texte", g.getString("text")).getInt("luecken")
        const gefuellt = txApp.findAllRecords("eingaben", $dbx.hashExp({ gruppe: gruppeId })).filter((x) => {
            const f = x.getString("feld")
            return /^[0-9]+$/.test(f) && Number(f) < anzahl
        }).length
        if (gefuellt !== anzahl) throw new BadRequestError("Es sind noch nicht alle Lücken gefüllt.")
        const liste = []
        for (const x of falsch) {
            if (!Number.isInteger(x) || x < 0 || x >= anzahl || liste.indexOf(x) !== -1) throw new BadRequestError("Ergebnis ist ungültig.")
            liste.push(x)
        }
        liste.sort((a, b) => a - b)
        g.set("versuche", versuch)
        g.set("falsch", liste)
        g.set("status", liste.length === 0 ? "geloest" : (versuch >= VERSUCHE_MAX ? "aufgeloest" : ""))
        txApp.save(g)
        ergebnis = { id: g.id, status: g.getString("status"), versuche: g.getInt("versuche"), falsch: liste }
    })
    if (ergebnis.konflikt) return e.json(409, { status: 409, message: "Die Gruppe wurde gerade schon geprüft.", data: {} })
    return e.json(200, ergebnis)
})

routerAdd("POST", "/api/lueckentext/neustart", (e) => {
    const body = e.requestInfo().body || {}
    const gruppeId = String(body.gruppe || "")
    if (!/^[a-z0-9]{15}$/.test(gruppeId)) throw new BadRequestError("Gruppe fehlt oder ist ungültig.")

    let ergebnis = null
    e.app.runInTransaction((txApp) => {
        let g
        try {
            g = txApp.findRecordById("gruppen", gruppeId)
        } catch (err) {
            throw new NotFoundError("Gruppe nicht gefunden.")
        }
        if (g.getString("status") === "") throw new BadRequestError("Neu starten ist erst nach dem Lösen oder nach angezeigter Lösung möglich.")
        for (const x of txApp.findAllRecords("eingaben", $dbx.hashExp({ gruppe: gruppeId }))) txApp.delete(x)
        g.set("versuche", 0)
        g.set("falsch", null)
        g.set("status", "")
        txApp.save(g)
        ergebnis = { id: g.id, status: "", versuche: 0, falsch: null }
    })
    return e.json(200, ergebnis)
})

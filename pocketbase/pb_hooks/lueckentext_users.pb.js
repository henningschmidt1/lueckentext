/// <reference path="../pb_data/types.d.ts" />
// Lückentext – Konto löschen durch einen Admin: Texte übertragen (Version 3.6, korrigiert 29.12.2026)
// Ablage auf dem Server: /opt/pocketbase/pb_hooks/lueckentext_users.pb.js, danach: systemctl restart pocketbase
//
// Grund (Pflichtenheft 1.22, Punkt 9, Entscheidung 05.12.2026): Löscht ein Admin das Konto einer Lehrkraft seiner
// Schule, gehen deren Texte auf das Konto des Admins über, damit gedruckte QR-Codes gültig bleiben. Die Regeln für
// `texte` erlauben das Umschreiben von `besitzer` nicht, und PocketBase löscht kein Konto, auf das ein Pflicht-Bezug
// (`texte.besitzer`) zeigt. Deshalb überträgt dieser Hook die Texte und löscht das Konto in einer Transaktion selbst.
// Die Delete-Regel von `users` (nur Admin derselben Schule, nicht das eigene Konto) prüft PocketBase vor diesem Hook.
// Superuser (Admin-Bereich): keine Übertragung, normales Löschen (scheitert, solange Texte auf das Konto zeigen).
//
// Korrektur 29.12.2026 (Prüfbericht 12.12.2026, H1): Die Kennung ist je Besitzer eindeutig (idx_texte_besitzer_kennung).
// Hat der Admin die Kennung schon, erhält der übertragene Text „-uebernommen“, „-uebernommen2“ … (höchstens 40 Zeichen,
// gleiches Verfahren wie kennungFuerKopie in logik.js). Links und QR-Codes nutzen die Datensatz-ID und bleiben gültig.

onRecordDeleteRequest((e) => {
    if (e.hasSuperuserAuth() || !e.auth) return e.next()
    const zielId = e.record.id
    const adminId = e.auth.id
    e.app.runInTransaction((txApp) => {
        const belegt = {}
        for (const t of txApp.findAllRecords("texte", $dbx.hashExp({ besitzer: adminId }))) {
            belegt[t.getString("kennung")] = true
        }
        for (const t of txApp.findAllRecords("texte", $dbx.hashExp({ besitzer: zielId }))) {
            const kennung = t.getString("kennung")
            let neu = kennung
            for (let i = 1; belegt[neu]; i++) {
                const zusatz = "-uebernommen" + (i === 1 ? "" : i)
                neu = kennung.slice(0, 40 - zusatz.length).replace(/-+$/, "") + zusatz
            }
            belegt[neu] = true
            t.set("kennung", neu)
            t.set("besitzer", adminId)
            txApp.save(t)
        }
        txApp.delete(txApp.findRecordById("users", zielId))
    })
    return e.noContent(204)
}, "users")

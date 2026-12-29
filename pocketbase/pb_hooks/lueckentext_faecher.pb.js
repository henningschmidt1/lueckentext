/// <reference path="../pb_data/types.d.ts" />
// Lückentext Version 3.12 – 11.12.2026 – Fächerliste je Schule (Sammlung `faecher`, Feld `texte.fach_id`)
// Ablage auf dem Server: /opt/pocketbase/pb_hooks/lueckentext_faecher.pb.js, danach: systemctl restart pocketbase
//
// Entscheidungen 11.12.2026 (Pflichtenheft, Offene Punkte Version 3, Punkt 3): Jede Lehrkraft darf Fächer ihrer
// Schule anlegen (sofort nutzbar); der Admin der Schule korrigiert (umbenennen, zusammenlegen) und darf nur Fächer
// ohne Texte löschen. Die Regeln für `texte` erlauben dem Admin keine Änderung fremder Texte; deshalb laufen
// Zusammenlegen und Übernehmen über eigene Routen. Sie ändern `texte` per SQL, damit `updated` (Sortierung
// „Geändert“ in „Meine Texte“) unverändert bleibt.
// 1. Löschen eines Fachs: abgelehnt, solange Texte darauf verweisen (gilt auch für Superuser).
// 1a. Anlegen und Ändern von Texten: `fach_id` muss zu einem Fach derselben Schule wie der Text gehören
//     (Hinweis Server-Chat 11.12.2026). Als Hook statt API-Regel, weil die Dokumentation den Zugriff auf Felder
//     eines verknüpften Datensatzes über @request.body (z. B. @request.body.fach_id.schule) nicht beschreibt.
//     Superuser (Admin-Bereich) ausgenommen.
// 2. POST /api/lueckentext/faecher/zusammenlegen { von, nach }: nur Admin, beide Fächer seiner Schule;
//    alle Texte von `von` erhalten `nach` (fach_id und Name in `fach`), danach wird `von` gelöscht.
// 3. POST /api/lueckentext/faecher/uebernehmen: nur Admin; legt aus den bisher eingetippten Fächern (`texte.fach`)
//    seiner Schule fehlende Fächer an (gleiche Schreibweise ohne Groß-/Kleinschreibung und Leerzeichen = gleiches
//    Fach) und ordnet alle Texte ohne fach_id zu.

// Hinweis: Jeder Handler läuft in PocketBase isoliert; Hilfsfunktionen außerhalb der Handler sind dort nicht
// sichtbar. Prüfung „Admin“ und Vergleich der Schreibweise stehen deshalb in den Handlern selbst.

onRecordDeleteRequest((e) => {
    const anzahl = e.app.countRecords("texte", $dbx.hashExp({ fach_id: e.record.id }))
    if (anzahl > 0) throw new BadRequestError("Das Fach hat noch " + anzahl + " Texte. Bitte mit einem anderen Fach zusammenlegen statt löschen.")
    return e.next()
}, "faecher")

onRecordCreateRequest((e) => {
    if (e.hasSuperuserAuth()) return e.next()
    const fachId = e.record.getString("fach_id")
    if (fachId) {
        const f = e.app.findRecordsByFilter("faecher", "id = {:id} && schule = {:s}", "", 1, 0, { id: fachId, s: e.record.getString("schule") })
        if (!f.length) throw new BadRequestError("Das Fach gehört nicht zu Ihrer Schule.")
    }
    return e.next()
}, "texte")

onRecordUpdateRequest((e) => {
    if (e.hasSuperuserAuth()) return e.next()
    const fachId = e.record.getString("fach_id")
    if (fachId) {
        const f = e.app.findRecordsByFilter("faecher", "id = {:id} && schule = {:s}", "", 1, 0, { id: fachId, s: e.record.getString("schule") })
        if (!f.length) throw new BadRequestError("Das Fach gehört nicht zu Ihrer Schule.")
    }
    return e.next()
}, "texte")

routerAdd("POST", "/api/lueckentext/faecher/zusammenlegen", (e) => {
    const admin = e.auth
    if (!admin || admin.collection().name !== "users" || !admin.getBool("admin")) throw new ForbiddenError("Nur für Admins der Schule.")
    const schule = admin.getString("schule")
    const body = e.requestInfo().body || {}
    const von = String(body.von || ""), nach = String(body.nach || "")
    if (!/^[a-z0-9]{15}$/.test(von) || !/^[a-z0-9]{15}$/.test(nach) || von === nach) throw new BadRequestError("Bitte zwei verschiedene Fächer angeben.")
    let anzahl = 0
    e.app.runInTransaction((txApp) => {
        const a = txApp.findRecordsByFilter("faecher", "id = {:id} && schule = {:s}", "", 1, 0, { id: von, s: schule })
        const b = txApp.findRecordsByFilter("faecher", "id = {:id} && schule = {:s}", "", 1, 0, { id: nach, s: schule })
        if (!a.length || !b.length) throw new NotFoundError("Fach nicht gefunden.")
        anzahl = txApp.countRecords("texte", $dbx.hashExp({ fach_id: von }))
        txApp.db().newQuery("UPDATE texte SET fach_id = {:nach}, fach = {:name} WHERE fach_id = {:von}")
            .bind({ nach: nach, name: b[0].getString("name"), von: von }).execute()
        txApp.delete(a[0])
    })
    return e.json(200, { texte: anzahl })
}, $apis.requireAuth("users"))

routerAdd("POST", "/api/lueckentext/faecher/uebernehmen", (e) => {
    const admin = e.auth
    if (!admin || admin.collection().name !== "users" || !admin.getBool("admin")) throw new ForbiddenError("Nur für Admins der Schule.")
    const schule = admin.getString("schule")
    let neu = 0, zugeordnet = 0
    e.app.runInTransaction((txApp) => {
        const schluessel = (name) => String(name || "").trim().replace(/\s+/g, " ").toLowerCase()
        const nachSchluessel = {}
        for (const f of txApp.findRecordsByFilter("faecher", "schule = {:s}", "", 0, 0, { s: schule })) {
            nachSchluessel[schluessel(f.getString("name"))] = f
        }
        const sammlung = txApp.findCollectionByNameOrId("faecher")
        for (const t of txApp.findRecordsByFilter("texte", "schule = {:s} && fach_id = ''", "", 0, 0, { s: schule })) {
            const name = String(t.getString("fach")).trim().replace(/\s+/g, " ").slice(0, 60)
            const k = schluessel(name)
            if (!k) continue
            if (!nachSchluessel[k]) {
                const f = new Record(sammlung)
                f.set("name", name)
                f.set("schule", schule)
                txApp.save(f)
                nachSchluessel[k] = f
                neu++
            }
            const fach = nachSchluessel[k]
            txApp.db().newQuery("UPDATE texte SET fach_id = {:f}, fach = {:name} WHERE id = {:id}")
                .bind({ f: fach.id, name: fach.getString("name"), id: t.id }).execute()
            zugeordnet++
        }
    })
    return e.json(200, { neu: neu, zugeordnet: zugeordnet })
}, $apis.requireAuth("users"))

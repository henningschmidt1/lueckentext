/// <reference path="../pb_data/types.d.ts" />
// Lückentext Version 3.10 – 11.12.2026 – Sammlung `meldungen` (Feedback und automatisches Fehlerprotokoll)
// Ablage auf dem Server: /opt/pocketbase/pb_hooks/lueckentext_meldungen.pb.js, danach: systemctl restart pocketbase
// 1. Anlegen (ohne Login erlaubt): Der Server setzt status = "neu", leert notiz und bestimmt konto und schule selbst.
//    Die Create-Regel verbietet, diese Felder mitzuschicken; der Hook läuft nach der Regelprüfung.
//    - Angemeldete Lehrkraft: konto = eigenes Konto, schule = Schule des Kontos.
//    - Ohne Login (Schülerseiten): schule aus dem Text (text_id); unbekannter oder gelöschter Text: ohne Schule
//      (dann nur für den Superuser sichtbar).
// 2. Täglich 03:17 UTC (Cron-Zeiten in PocketBase sind UTC; deutsche Zeit 04:17, Sommerzeit 05:17):
//    automatische Einträge nach 30 Tagen löschen, erledigtes Feedback nach 180 Tagen
//    (Entscheidungen 11.12.2026, Pflichtenheft Punkt 11).
// Ausnahme Superuser (Admin-Bereich): keine Änderung der Felder beim Anlegen.

onRecordCreateRequest((e) => {
    if (e.hasSuperuserAuth()) return e.next()
    const r = e.record
    r.set("status", "neu")
    r.set("notiz", "")
    let konto = ""
    let schule = ""
    if (e.auth && e.auth.collection().name === "users") {
        konto = e.auth.id
        schule = e.auth.getString("schule")
    }
    const textId = r.getString("text_id")
    if (!schule && textId) {
        const treffer = e.app.findRecordsByFilter("texte", "id = {:id}", "", 1, 0, { id: textId })
        if (treffer.length) schule = treffer[0].getString("schule")
    }
    r.set("konto", konto)
    r.set("schule", schule)
    return e.next()
}, "meldungen")

cronAdd("lueckentext_meldungen_aufraeumen", "17 3 * * *", () => {
    const tag = 24 * 60 * 60 * 1000
    const pbDatum = (ms) => new Date(Date.now() - ms).toISOString().replace("T", " ")
    const alt = $app.findRecordsByFilter(
        "meldungen",
        "(quelle = 'automatisch' && created < {:g30}) || (quelle = 'feedback' && status = 'erledigt' && updated < {:g180})",
        "", 0, 0,
        { g30: pbDatum(30 * tag), g180: pbDatum(180 * tag) }
    )
    $app.runInTransaction((txApp) => {
        for (const m of alt) txApp.delete(m)
    })
    $app.logger().info("Lückentext: alte Meldungen gelöscht", "anzahl", alt.length)
})

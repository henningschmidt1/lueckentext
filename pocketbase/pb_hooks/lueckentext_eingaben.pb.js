/// <reference path="../pb_data/types.d.ts" />
// Lückentext Version 3.1b – 04.12.2026 – Gerätekennung für die Sammlung `eingaben`
// Ablage auf dem Server: /opt/pocketbase/pb_hooks/lueckentext_eingaben.pb.js, danach: systemctl restart pocketbase
// Grund: Das Feld `geraet` ist versteckt (nicht in Antworten und Echtzeit-Nachrichten). Versteckte Felder
// können in API-Regeln nicht verglichen werden (Test 04.12.2026). Deshalb prüft dieser Hook die Gerätekennung:
// - Anlegen: `geraet` wird aus dem Header X-Geraet gesetzt (ein mitgeschickter Wert wird überschrieben).
// - Löschen: nur mit derselben Gerätekennung, mit der das Wort eingetragen wurde.
// Ausnahme Superuser (Admin-Bereich, Pflege): keine Prüfung, wie bei den API-Regeln, die für Superuser ebenfalls
// nicht gelten. Löschen durch die Lehrkraft (Gruppe löschen) und durch Server-Hooks (Neu starten) läuft nicht
// über diese Anfrage-Hooks und ist davon nicht betroffen.

onRecordCreateRequest((e) => {
    if (e.hasSuperuserAuth()) return e.next()
    const geraet = String(e.requestInfo().headers["x_geraet"] || "")
    if (!/^[A-Za-z0-9_-]{16,64}$/.test(geraet)) {
        throw new BadRequestError("Gerätekennung fehlt oder ist ungültig.")
    }
    e.record.set("geraet", geraet)
    e.next()
}, "eingaben")

onRecordDeleteRequest((e) => {
    if (e.hasSuperuserAuth()) return e.next()
    const geraet = String(e.requestInfo().headers["x_geraet"] || "")
    if (!geraet || e.record.getString("geraet") !== geraet) {
        throw new ForbiddenError("Nur das Gerät, das das Wort eingesetzt hat, darf es herausnehmen.")
    }
    e.next()
}, "eingaben")

/// <reference path="../pb_data/types.d.ts" />
// Lückentext – Admin-Oberfläche /_/ unter der Tool-Adresse sperren (29.12.2026, Prüfbericht 12.12.2026, H2)
// Ablage auf dem Server: /opt/pocketbase/pb_hooks/lueckentext_adminsperre.pb.js, danach: systemctl restart pocketbase
//
// Grund: Meldet sich ein Superuser unter lueckentext.cloudteaching.de/_/ an, liegt sein Token im Browserspeicher
// derselben Herkunft wie die Tool-Seiten. Unter der Tool-Adresse antwortet /_/ deshalb mit 404.
// Unter db.cloudteaching.de/_/ bleibt die Oberfläche unverändert erreichbar. /api/ ist nicht betroffen.
routerUse((e) => {
    const host = e.request.host.toLowerCase().split(":")[0]
    const pfad = e.request.url.path
    if (host === "lueckentext.cloudteaching.de" && (pfad === "/_" || pfad.startsWith("/_/"))) {
        throw new NotFoundError("Nicht gefunden.")
    }
    return e.next()
})

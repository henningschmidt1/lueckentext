# Test Lückentext 3.12 – Fächerliste (Sammlung `faecher`, Feld `texte.fach_id`, Hook lueckentext_faecher.pb.js)
# gegen den echten Server.
# Ablauf: python3 test_3.12_faecher_regeln.py – fragt E-Mail und Passwort des Admin-Kontos ab (Passwort unsichtbar).
# Voraussetzungen: Import pocketbase_import_3.12_faecher.json (Merge), Hook eingespielt, vorher Backup.
# Legt ein Wegwerfkonto, Testfächer und Testtexte an und räumt am Ende auf. „Aus vorhandenen Texten übernehmen“
# wird nur auf Nachfrage getestet, weil es alle Texte Ihrer Schule ohne Fach zuordnet (echte Daten).
# Optional: Prüfung „Fach einer anderen Schule“. Dafür im PocketBase-Admin als Superuser eine Testschule und darin
# ein Testfach anlegen (Sammlung faecher, Schule = Testschule) und dessen ID beim Start eingeben.
# 2 Anmeldungen, Laufzeit wenige Sekunden. Nur Python-Standardbibliothek.
class Abbruch(Exception): pass
import json, getpass, secrets, sys, urllib.request, urllib.error, urllib.parse
S = "https://db.cloudteaching.de/api"
ok, fail = [], []
def check(name, cond, info=""):
    (ok if cond else fail).append(name + ("" if cond else " – " + str(info)[:250]))
def api(method, pfad, daten=None, token=None):
    req = urllib.request.Request(S + pfad, method=method, data=json.dumps(daten).encode() if daten is not None else None)
    req.add_header("Content-Type", "application/json")
    if token: req.add_header("Authorization", token)
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            body = r.read(); return r.status, (json.loads(body) if body else None)
    except urllib.error.HTTPError as e:
        body = e.read(); return e.code, (json.loads(body) if body else None)
def login(email, pw):
    return api("POST", "/collections/users/auth-with-password", {"identity": email, "password": pw})
def q(f): return urllib.parse.quote(f)

email = input("E-Mail Admin-Konto: ").strip()
pw = getpass.getpass("Passwort (unsichtbar): ")
fremd = input("ID des Testfachs einer anderen Schule (leer = Prüfung überspringen): ").strip()
mit_uebernehmen = input("Auch „Aus vorhandenen Texten übernehmen“ testen? Ordnet ALLE Texte Ihrer Schule ohne Fach zu (j/N): ").strip().lower() == "j"
st, a = login(email, pw)
if st != 200: sys.exit("Anmeldung fehlgeschlagen (%s) – Test abgebrochen." % st)
AT, ADMIN = a["token"], a["record"]
if ADMIN.get("admin") is not True: sys.exit("Ihr Konto hat kein Adminrecht – Test abgebrochen.")
SCHULE = ADMIN["schule"]
M = "Test312-" + secrets.token_hex(3)
pwk = secrets.token_urlsafe(12); kmail = "test312-%s@example.com" % secrets.token_hex(4)
konto_id = KT = None; faecher = []; texte = []
def fach(name, token):
    st, r = api("POST", "/collections/faecher/records", {"name": name, "schule": SCHULE}, token)
    if st == 200: faecher.append(r["id"])
    return st, r
def text(token, extra):
    d = {"kennung": "t312-" + secrets.token_hex(3), "titel": M, "luecken": 1, "besitzer": konto_id, "schule": SCHULE,
         "importtext": "Titel: %s\nLösungswort: TESTEN\nText:\nEin [Test].\nFüllwörter:\nA; B; C; D" % M}
    d.update(extra)
    st, r = api("POST", "/collections/texte/records", d, token)
    if st == 200: texte.append(r["id"])
    return st, r
try:
    st, r = api("POST", "/collections/users/records", {"email": kmail, "name": "Testkonto 3.12", "password": pwk, "passwordConfirm": pwk, "schule": SCHULE}, AT)
    if st != 200: raise Abbruch("Testkonto konnte nicht angelegt werden (%s): %s" % (st, r))
    konto_id = r["id"]
    st, t = login(kmail, pwk)
    if st != 200: raise Abbruch("Anmeldung Testkonto fehlgeschlagen (%s)" % st)
    KT = t["token"]
    # --- Lesen und Anlegen
    st, r = api("GET", "/collections/faecher/records", None, None)
    check("Ohne Login: Fächerliste leer", st == 200 and r["items"] == [], (st, r))
    st, r = fach(M + "-A", KT)
    check("Lehrkraft legt Fach an", st == 200, (st, r))
    if st != 200: raise Abbruch("Fach konnte nicht angelegt werden")
    fa = r["id"]
    st, r = api("GET", "/collections/faecher/records?perPage=500&filter=" + q('id = "%s"' % fa), None, KT)
    check("Lehrkraft sieht Fächer ihrer Schule", st == 200 and len(r["items"]) == 1, (st, r))
    st, r = fach(M.lower() + "-a", KT)
    check("Gleicher Name in anderer Groß-/Kleinschreibung abgelehnt", st == 400, (st, r))
    st, r = api("POST", "/collections/faecher/records", {"name": M + "-X", "schule": "aaaaaaaaaaaaaaa"}, KT)
    check("Fach für fremde Schule abgelehnt", st in (400, 403), (st, r))
    st, r = fach(" " + M + "-Rand", KT)
    check("Name mit Leerzeichen am Rand abgelehnt", st == 400, (st, r))
    # --- Ändern und Löschen
    st, r = api("PATCH", "/collections/faecher/records/" + fa, {"name": M + "-A2"}, KT)
    check("Lehrkraft kann Fach nicht umbenennen", st in (403, 404), st)
    st, r = api("DELETE", "/collections/faecher/records/" + fa, None, KT)
    check("Lehrkraft kann Fach nicht löschen", st in (403, 404), st)
    st, r = api("PATCH", "/collections/faecher/records/" + fa, {"name": M + "-A"}, AT)
    check("Admin kann Fach umbenennen", st == 200, (st, r))
    st, r = api("PATCH", "/collections/faecher/records/" + fa, {"schule": "aaaaaaaaaaaaaaa"}, AT)
    check("Admin kann Schule eines Fachs nicht ändern", st in (400, 403, 404), st)
    st, r = text(KT, {"fach_id": fa, "fach": M + "-A"})
    check("Lehrkraft legt Text mit fach_id an", st == 200 and r.get("fach_id") == fa, (st, r))
    ta = r.get("id") if st == 200 else None
    st, r = api("DELETE", "/collections/faecher/records/" + fa, None, AT)
    check("Fach mit Texten kann nicht gelöscht werden (Hook)", st == 400, (st, r))
    # --- Zusammenlegen
    st, r = fach(M + "-B", AT)
    fb = r.get("id") if st == 200 else None
    st, r = api("POST", "/lueckentext/faecher/zusammenlegen", {"von": fa, "nach": fb}, None)
    check("Zusammenlegen ohne Login abgelehnt", st in (401, 403), st)
    st, r = api("POST", "/lueckentext/faecher/zusammenlegen", {"von": fa, "nach": fb}, KT)
    check("Zusammenlegen durch Lehrkraft ohne Adminrecht abgelehnt", st == 403, st)
    st, r = api("POST", "/lueckentext/faecher/zusammenlegen", {"von": fa, "nach": fa}, AT)
    check("Zusammenlegen mit sich selbst abgelehnt", st == 400, st)
    st, vorher = api("GET", "/collections/texte/records/" + ta, None, KT)
    st, r = api("POST", "/lueckentext/faecher/zusammenlegen", {"von": fa, "nach": fb}, AT)
    check("Admin legt Fächer zusammen (1 Text)", st == 200 and r == {"texte": 1}, (st, r))
    st, nachher = api("GET", "/collections/texte/records/" + ta, None, KT)
    check("Text hat danach das Zielfach (fach_id und Name)", st == 200 and nachher["fach_id"] == fb and nachher["fach"] == M + "-B", nachher)
    check("„Geändert“ des Textes bleibt unverändert", st == 200 and nachher["updated"] == vorher["updated"], (vorher.get("updated"), nachher.get("updated")))
    st, r = api("GET", "/collections/faecher/records/" + fa, None, AT)
    check("Zusammengelegtes Fach gelöscht", st == 404, st)
    st, r = api("PATCH", "/collections/texte/records/" + ta, {"fach_id": ""}, KT)
    st, r = api("PATCH", "/collections/texte/records/" + ta, {"fach_id": fb}, KT)
    check("Hook: Fach der eigenen Schule beim Ändern erlaubt", st == 200 and r.get("fach_id") == fb, (st, r))
    # --- Fach einer anderen Schule (Hook lueckentext_faecher.pb.js)
    if fremd:
        st, r = api("GET", "/collections/faecher/records/" + fremd, None, KT)
        check("Fremde Schule: Lehrkraft sieht das Testfach nicht", st == 404, st)
        st, r = api("GET", "/collections/faecher/records/" + fremd, None, AT)
        check("Fremde Schule: Admin sieht das Testfach nicht", st == 404, st)
        st, r = text(KT, {"fach_id": fremd, "fach": "fremd"})
        check("Fremde Schule: Text mit fremdem Fach anlegen abgelehnt", st == 400, (st, r))
        st, r = api("PATCH", "/collections/texte/records/" + ta, {"fach_id": fremd}, KT)
        check("Fremde Schule: Text auf fremdes Fach ändern abgelehnt", st == 400, (st, r))
        st, r = api("POST", "/lueckentext/faecher/zusammenlegen", {"von": fb, "nach": fremd}, AT)
        check("Fremde Schule: Zusammenlegen mit fremdem Fach abgelehnt", st == 404, (st, r))
        st, r = api("PATCH", "/collections/faecher/records/" + fremd, {"name": "x"}, AT)
        check("Fremde Schule: Admin kann fremdes Fach nicht umbenennen", st in (403, 404), st)
    else:
        print("Hinweis: Prüfung „Fach einer anderen Schule“ übersprungen (keine Testfach-ID).")
    if st == 404: faecher.remove(fa)
    # --- Übernehmen (optional)
    st, r = api("POST", "/lueckentext/faecher/uebernehmen", {}, KT)
    check("Übernehmen durch Lehrkraft ohne Adminrecht abgelehnt", st == 403, st)
    if mit_uebernehmen:
        st, r = text(KT, {"fach": "  " + M + "-neu  "})
        tn = r.get("id") if st == 200 else None
        st, r = text(KT, {"fach": M.upper() + "-NEU"})
        tn2 = r.get("id") if st == 200 else None
        st, r = api("POST", "/lueckentext/faecher/uebernehmen", {}, AT)
        check("Admin übernimmt Fächer aus Texten", st == 200 and r["zugeordnet"] >= 2 and r["neu"] >= 1, (st, r))
        st, a1 = api("GET", "/collections/texte/records/" + tn, None, KT)
        st, a2 = api("GET", "/collections/texte/records/" + tn2, None, KT)
        check("Gleiche Schreibweise (Groß/klein, Leerzeichen) → ein Fach", a1["fach_id"] and a1["fach_id"] == a2["fach_id"], (a1.get("fach_id"), a2.get("fach_id")))
        if a1.get("fach_id"): faecher.append(a1["fach_id"])
except Abbruch as e:
    print("ABBRUCH:", e)
finally:
    for tid in texte:
        st, r = api("DELETE", "/collections/texte/records/" + tid, None, KT)
        if st != 204: print("Aufräumen: Testtext %s nicht gelöscht (%s)" % (tid, st))
    for fid in faecher:
        st, r = api("DELETE", "/collections/faecher/records/" + fid, None, AT)
        if st != 204: print("Aufräumen: Testfach %s nicht gelöscht (%s) – bitte im Admin löschen" % (fid, st))
    print("Aufräumen: Testtexte und Testfächer gelöscht")
    if konto_id:
        st, r = api("DELETE", "/collections/users/records/" + konto_id, None, AT)
        print("Aufräumen: Testkonto gelöscht" if st == 204 else "Aufräumen: Testkonto %s nicht gelöscht (%s)" % (kmail, st))
print("BESTANDEN:", len(ok)); [print(" ✓", x) for x in ok]
print("FEHLGESCHLAGEN:", len(fail)); [print(" ✗", x) for x in fail]

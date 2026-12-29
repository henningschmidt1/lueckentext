# Test Lückentext 3.10 – Sammlung `meldungen` (Regeln und Hook lueckentext_meldungen.pb.js) gegen den echten Server
# Ablauf: python3 test_3.10_meldungen_regeln.py – fragt E-Mail und Passwort des Admin-Kontos ab (Passwort unsichtbar).
# Voraussetzungen: Import pocketbase_import_3.10_meldungen.json (Merge), Hook eingespielt, vorher Backup.
# Legt einen Testtext, ein Wegwerfkonto (ohne Adminrecht) und Testmeldungen an; räumt am Ende auf.
# Ausnahme: Eine automatische Meldung zu einem unbekannten Text ist nur für den Superuser sichtbar und kann vom
# Skript nicht gelöscht werden; der tägliche Hook löscht sie nach 30 Tagen (oder im Admin von Hand löschen).
# Anlegen ohne Leserecht: PocketBase antwortet mit 200 oder 204 (ohne Inhalt); beides gilt als angelegt.
# 2 Anmeldungen, Laufzeit wenige Sekunden. Nur Python-Standardbibliothek.
class Abbruch(Exception): pass
import json, getpass, secrets, sys, urllib.request, urllib.error, urllib.parse
S = "https://db.cloudteaching.de/api/collections"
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
    return api("POST", "/users/auth-with-password", {"identity": email, "password": pw})
def q(f): return urllib.parse.quote(f)

email = input("E-Mail Admin-Konto: ").strip()
pw = getpass.getpass("Passwort (unsichtbar): ")
st, a = login(email, pw)
if st != 200: sys.exit("Anmeldung fehlgeschlagen (%s) – Test abgebrochen." % st)
AT, ADMIN = a["token"], a["record"]
if ADMIN.get("admin") is not True: sys.exit("Ihr Konto hat kein Adminrecht – Test abgebrochen.")
SCHULE = ADMIN["schule"]
MARKE = "test310-" + secrets.token_hex(3)
pwk = secrets.token_urlsafe(12); kmail = "test310-%s@example.com" % secrets.token_hex(4)
text_id = konto_id = KT = None
def meldung(extra=None, token=None):
    d = {"quelle": "feedback", "art": "vorschlag", "text": MARKE + " Testmeldung", "seite": "index", "version": "3.10"}
    d.update(extra or {})
    return api("POST", "/meldungen/records", d, token)
def sichtbare(token):
    st, r = api("GET", "/meldungen/records?perPage=200&filter=" + q('text ~ "%s"' % MARKE), None, token)
    return st, (r or {}).get("items", [])
try:
    st, r = api("POST", "/texte/records", {"kennung": MARKE, "titel": "Testtext 3.10", "luecken": 1, "besitzer": ADMIN["id"], "schule": SCHULE,
        "importtext": "Titel: Testtext 3.10\nLösungswort: TESTEN\nText:\nEin [Test].\nFüllwörter:\nA; B; C; D"}, AT)
    if st != 200: raise Abbruch("Testtext konnte nicht angelegt werden (%s): %s" % (st, r))
    text_id = r["id"]
    # --- Anlegen ohne Login (Schülerseite)
    st, r = meldung({"text_id": text_id, "n": 2, "rolle": "A", "geraetetyp": "handy"})
    check("Ohne Login: Feedback anlegen erlaubt", st in (200, 204), (st, r))
    st, r = meldung({"status": "erledigt"})
    check("Ohne Login: status mitschicken abgelehnt", st in (400, 403), st)
    st, r = meldung({"notiz": "x"})
    check("Ohne Login: notiz mitschicken abgelehnt", st in (400, 403), st)
    st, r = meldung({"konto": ADMIN["id"]})
    check("Ohne Login: konto mitschicken abgelehnt", st in (400, 403), st)
    st, r = meldung({"schule": SCHULE})
    check("Ohne Login: schule mitschicken abgelehnt", st in (400, 403), st)
    st, r = meldung({"text": MARKE + " " + "x" * 1000})
    check("Text über 1000 Zeichen abgelehnt", st == 400, st)
    st, r = meldung({"art": "unbekannt"})
    check("Unbekannte Art abgelehnt", st == 400, st)
    st, r = meldung({"quelle": "automatisch", "art": "netz", "aktion": "Text laden", "text_id": "aaaaaaaaaaaaaaa"})
    check("Ohne Login: automatische Meldung zu unbekanntem Text angelegt", st in (200, 204), (st, r))
    st, r = api("GET", "/meldungen/records", None, None)
    check("Ohne Login: Liste leer", st == 200 and r["items"] == [], (st, r))
    # --- Admin
    st, items = sichtbare(AT)
    schueler = [m for m in items if m.get("text_id") == text_id]
    check("Admin sieht Schülermeldung zu seinem Text", len(schueler) == 1, items)
    if schueler:
        m = schueler[0]
        check("Hook: status neu, Schule aus dem Text, ohne Konto", m["status"] == "neu" and m["schule"] == SCHULE and m["konto"] == "", m)
        check("Felder übernommen (n, rolle, geraetetyp)", m["n"] == 2 and m["rolle"] == "A" and m["geraetetyp"] == "handy", m)
        st, r = api("PATCH", "/meldungen/records/" + m["id"], {"status": "erledigt", "notiz": "geprüft"}, AT)
        check("Admin ändert Status und Notiz", st == 200 and r["status"] == "erledigt" and r["notiz"] == "geprüft", (st, r))
        st, r = api("PATCH", "/meldungen/records/" + m["id"], {"text": "verändert"}, AT)
        check("Admin kann Meldungstext nicht ändern", st in (400, 403, 404), st)
    check("Admin sieht Meldung ohne Schule (unbekannter Text) nicht", not any(m.get("text_id") == "aaaaaaaaaaaaaaa" for m in items), items)
    st, r = meldung({"seite": "lehrer", "art": "fehler_tool"}, AT)
    check("Admin legt Feedback an", st == 200, (st, r))
    st, items = sichtbare(AT)
    eig = [m for m in items if m["seite"] == "lehrer" and m["konto"] == ADMIN["id"]]
    check("Hook: Konto und Schule der Lehrkraft gesetzt", len(eig) == 1 and eig[0]["schule"] == SCHULE, items)
    # --- Lehrkraft ohne Adminrecht
    st, r = api("POST", "/users/records", {"email": kmail, "name": "Testkonto 3.10", "password": pwk, "passwordConfirm": pwk, "schule": SCHULE}, AT)
    if st != 200: raise Abbruch("Testkonto konnte nicht angelegt werden (%s): %s" % (st, r))
    konto_id = r["id"]
    st, t = login(kmail, pwk)
    if st != 200: raise Abbruch("Anmeldung Testkonto fehlgeschlagen (%s)" % st)
    KT = t["token"]
    st, r = meldung({"seite": "lehrer"}, KT)
    check("Lehrkraft legt Feedback an", st in (200, 204), (st, r))
    st, items = sichtbare(KT)
    check("Lehrkraft ohne Adminrecht sieht keine Meldungen", st == 200 and items == [], (st, items))
    st, items = sichtbare(AT)
    lk = [m for m in items if m["konto"] == konto_id]
    check("Hook: Konto der Lehrkraft gesetzt (Admin sieht es)", len(lk) == 1, items)
    if lk:
        st, r = api("PATCH", "/meldungen/records/" + lk[0]["id"], {"status": "erledigt"}, KT)
        check("Lehrkraft kann Status nicht ändern", st in (403, 404), st)
        st, r = api("DELETE", "/meldungen/records/" + lk[0]["id"], None, KT)
        check("Lehrkraft kann Meldung nicht löschen", st in (403, 404), st)
except Abbruch as e:
    print("ABBRUCH:", e)
finally:
    st, items = sichtbare(AT)
    for m in items:
        st, r = api("DELETE", "/meldungen/records/" + m["id"], None, AT)
        if st != 204: print("Aufräumen: Meldung %s nicht gelöscht (%s)" % (m["id"], st))
    print("Aufräumen: %d Testmeldungen gelöscht (Meldung zum unbekannten Text bleibt bis zum Löschjob)" % len(items))
    if konto_id:
        st, r = api("DELETE", "/users/records/" + konto_id, None, AT)
        print("Aufräumen: Testkonto gelöscht" if st == 204 else "Aufräumen: Testkonto %s nicht gelöscht (%s)" % (kmail, st))
    if text_id:
        st, r = api("DELETE", "/texte/records/" + text_id, None, AT)
        print("Aufräumen: Testtext gelöscht" if st == 204 else "Aufräumen: Testtext %s nicht gelöscht (%s)" % (MARKE, st))
print("BESTANDEN:", len(ok)); [print(" ✓", x) for x in ok]
print("FEHLGESCHLAGEN:", len(fail)); [print(" ✗", x) for x in fail]

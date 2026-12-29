# Test Lückentext 3.6 – Regeln Adminbereich (users, texte) und Hook „Konto löschen“ gegen den echten Server
# Ablauf: python3 test_3.6_admin_regeln.py  – fragt E-Mail und Passwort des Admin-Kontos im Terminal ab
# (Eingabe des Passworts unsichtbar; es wird nirgends gespeichert oder ausgegeben).
# Voraussetzungen: Hook lueckentext_users.pb.js (Fassung 29.12.2026) eingespielt, Import pocketbase_import_3.6_admin.json,
# im PocketBase-Admin bei Ihrem Konto „admin“ angehakt.
# Legt zwei Wegwerfkonten (Testkonto, Zielkonto) und zwei Testtexte an und entfernt alles am Ende wieder.
# Angriffe eines normalen Kontos richten sich gegen das Zielkonto, nicht gegen Ihr echtes Konto (Korrektur 11.12.2026).
# Wegen des Rate Limits für Anmeldungen (5 pro 60 s) wartet das Skript einmal 61 s. Laufzeit ca. 1,5 Minuten.
# Nur Python-Standardbibliothek, kein Playwright nötig.
class Abbruch(Exception): pass
import json, secrets, sys, time, urllib.request, urllib.error, urllib.parse
from anmeldung import zugang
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

email, pw = zugang()
st, a = login(email, pw)
if st != 200: sys.exit("Anmeldung fehlgeschlagen (%s) – Test abgebrochen." % st)
AT, ADMIN = a["token"], a["record"]
check("Admin-Konto hat admin = true", ADMIN.get("admin") is True, ADMIN.get("admin"))
if ADMIN.get("admin") is not True:
    print("Ihr Konto hat kein Adminrecht (Feld admin fehlt oder ist nicht angehakt).")
    print("Erst Import pocketbase_import_3.6_admin.json und Häkchen „admin“ bei Ihrem Konto im PocketBase-Admin, dann erneut starten.")
    sys.exit(1)
SCHULE = ADMIN["schule"]
pw1 = secrets.token_urlsafe(12); pw2 = secrets.token_urlsafe(12); pw3 = secrets.token_urlsafe(12)
tmail = "test36-%s@example.com" % secrets.token_hex(4)
zmail = "ziel36-%s@example.com" % secrets.token_hex(4)
test_id = ziel_id = text_id = admin_text_id = None
try:
    # --- Anlegen durch Admin
    st, r = api("POST", "/users/records", {"email": tmail, "name": "Testkonto 3.6", "password": pw1, "passwordConfirm": pw1, "schule": SCHULE, "admin": True}, AT)
    check("Anlegen mit admin=true abgelehnt", st in (400, 403), st)
    st, r = api("POST", "/users/records", {"email": tmail, "name": "Testkonto 3.6", "password": pw1, "passwordConfirm": pw1, "schule": "aaaaaaaaaaaaaaa"}, AT)
    check("Anlegen für fremde Schule abgelehnt", st in (400, 403), st)
    st, r = api("POST", "/users/records", {"email": tmail, "name": "Testkonto 3.6", "password": pw1, "passwordConfirm": pw1, "schule": SCHULE}, AT)
    check("Admin legt Konto der eigenen Schule an", st == 200, (st, r))
    test_id = r and r.get("id")
    if st != 200: raise Abbruch("Testkonto konnte nicht angelegt werden (%s): %s" % (st, r))
    st, r = api("POST", "/users/records", {"email": zmail, "name": "Zielkonto 3.6", "password": pw1, "passwordConfirm": pw1, "schule": SCHULE}, AT)
    ziel_id = r and r.get("id")
    if st != 200: raise Abbruch("Zielkonto konnte nicht angelegt werden (%s): %s" % (st, r))
    st, r = api("GET", "/users/records?perPage=200&fields=id,email,name", None, AT)
    ids = [x["id"] for x in (r or {}).get("items", [])]
    check("Admin sieht eigenes und neues Konto (mit E-Mail)", ADMIN["id"] in ids and test_id in ids and any(x.get("email") == tmail for x in r["items"]), r)
    # --- Testkonto (keine Adminrechte)
    st, t = login(tmail, pw1); check("Testkonto kann sich anmelden", st == 200, st)
    if st != 200: raise Abbruch("Anmeldung des Testkontos fehlgeschlagen (%s)" % st)
    TT = t["token"]
    st, r = api("GET", "/users/records", None, TT)
    check("Testkonto sieht nur sich selbst", st == 200 and [x["id"] for x in r["items"]] == [test_id], r)
    st, r = api("PATCH", "/users/records/" + test_id, {"admin": True}, TT)
    check("Testkonto kann sich nicht zum Admin machen", st in (400, 403, 404), st)
    st, r = api("POST", "/users/records", {"email": "x" + tmail, "password": pw1, "passwordConfirm": pw1, "schule": SCHULE}, TT)
    check("Testkonto kann keine Konten anlegen", st in (400, 403), st)
    st, r = api("DELETE", "/users/records/" + ziel_id, None, TT)
    check("Testkonto kann fremdes Konto (Zielkonto) nicht löschen", st in (403, 404), st)
    st, r = api("PATCH", "/users/records/" + ziel_id, {"password": pw2, "passwordConfirm": pw2}, TT)
    check("Testkonto kann Passwort eines Kollegen (Zielkonto) nicht ändern", st in (400, 403, 404), st)
    # --- Text des Testkontos
    KENNUNG = "test36-" + secrets.token_hex(3)
    st, r = api("POST", "/texte/records", {"kennung": KENNUNG, "titel": "Testtext 3.6", "luecken": 1,
        "importtext": "Titel: Testtext 3.6\nLösungswort: TESTEN\nText:\nEin [Test].\nFüllwörter:\nA; B; C; D", "besitzer": test_id, "schule": SCHULE}, TT)
    check("Testkonto legt Text an", st == 200, (st, r)); text_id = r and r.get("id")
    if st != 200: raise Abbruch("Testtext konnte nicht angelegt werden (%s): %s" % (st, r))
    # Seit Version 3.8 sind auch Texte sichtbar, die für die Schule freigegeben sind (Erwartung angepasst 29.12.2026)
    st, r = api("GET", "/texte/records?fields=id,besitzer,schule,freigabe_schule&perPage=500", None, TT)
    fremd = [x for x in (r or {}).get("items", []) if x["besitzer"] != test_id]
    check("Testkonto sieht nur eigene und für die Schule freigegebene Texte", st == 200 and text_id in [x["id"] for x in r["items"]]
        and all(x["freigabe_schule"] is True and x["schule"] == SCHULE for x in fremd), [x for x in fremd if not x.get("freigabe_schule")] or r)
    st, r = api("GET", "/texte/records?fields=id,besitzer&perPage=500&filter=" + urllib.parse.quote("besitzer='%s'" % test_id), None, AT)
    check("Admin sieht Texte des Kollegen (Anzahl Texte)", st == 200 and [x["id"] for x in r["items"]] == [text_id], r)
    st, r = api("PATCH", "/texte/records/" + text_id, {"titel": "geändert"}, AT)
    check("Admin kann fremden Text nicht ändern", st in (403, 404), st)
    # --- Passwort zurücksetzen durch Admin (Verwaltungsregel)
    st, r = api("PATCH", "/users/records/" + test_id, {"password": pw2, "passwordConfirm": pw2}, AT)
    check("Admin setzt Passwort zurück (ohne altes Passwort)", st == 200, (st, r))
    check("Anmeldung mit neuem Passwort", login(tmail, pw2)[0] == 200)
    check("altes Passwort ungültig", login(tmail, pw1)[0] == 400)
    st, r = api("PATCH", "/users/records/" + test_id, {"admin": True}, AT)
    check("Admin kann Kollegen nicht zum Admin machen", st in (400, 403, 404), st)
    # --- eigenes Passwort ändern (mit altem Passwort); vorher Rate Limit *:auth (5 Anmeldungen pro 60 s) abwarten
    print("Warte 61 s (Rate Limit für Anmeldungen) …"); time.sleep(61)
    st, t = login(tmail, pw2)
    if st != 200: raise Abbruch("Anmeldung mit neuem Passwort fehlgeschlagen (%s)" % st)
    TT = t["token"]
    st, r = api("PATCH", "/users/records/" + test_id, {"oldPassword": pw2, "password": pw3, "passwordConfirm": pw3}, TT)
    check("Lehrkraft ändert eigenes Passwort mit altem Passwort", st == 200 and login(tmail, pw3)[0] == 200, (st, r))
    # --- Admin hat einen Text mit derselben Kennung (Prüfbericht 12.12.2026, H1; ergänzt 29.12.2026)
    st, r = api("POST", "/texte/records", {"kennung": KENNUNG, "titel": "Testtext 3.6 Admin", "luecken": 1,
        "importtext": "Titel: Testtext 3.6\nLösungswort: TESTEN\nText:\nEin [Test].\nFüllwörter:\nA; B; C; D", "besitzer": ADMIN["id"], "schule": SCHULE}, AT)
    check("Admin legt Text mit derselben Kennung an", st == 200, (st, r)); admin_text_id = r and r.get("id")
    if st != 200: raise Abbruch("Text des Admins konnte nicht angelegt werden (%s): %s" % (st, r))
    # --- Löschen
    st, r = api("DELETE", "/users/records/" + ADMIN["id"], None, AT)
    check("Admin kann eigenes Konto nicht löschen", st in (403, 404), st)
    st, r = api("DELETE", "/users/records/" + test_id, None, AT)
    check("Admin löscht Testkonto (trotz gleicher Kennung)", st == 204, (st, r))
    if st == 204: test_id = None
    st, r = api("GET", "/texte/records/" + text_id + "?fields=besitzer,kennung", None, AT)
    check("Text des gelöschten Kontos gehört jetzt dem Admin", st == 200 and r["besitzer"] == ADMIN["id"], (st, r))
    check("Übertragener Text hat eindeutige Kennung (-uebernommen)", st == 200 and r["kennung"] == KENNUNG + "-uebernommen", (st, r))
    st, r = api("GET", "/texte/records/" + admin_text_id + "?fields=kennung", None, AT)
    check("Kennung des Admin-Textes unverändert", st == 200 and r["kennung"] == KENNUNG, (st, r))
except Abbruch as err:
    fail.append("ABBRUCH: " + str(err)[:300])
finally:
    for tid in (text_id, admin_text_id):
        if tid:
            st, r = api("DELETE", "/texte/records/" + tid, None, AT)
            print("Aufräumen: Testtext gelöscht" if st == 204 else "Aufräumen: Testtext %s nicht gelöscht (%s) – bitte im Admin löschen" % (tid, st))
    for kid, kmail, kname in ((test_id, tmail, "Testkonto"), (ziel_id, zmail, "Zielkonto")):
        if kid:
            st, r = api("DELETE", "/users/records/" + kid, None, AT)
            print("Aufräumen: %s gelöscht" % kname if st == 204 else "Aufräumen: %s %s nicht gelöscht (%s) – bitte im Admin löschen" % (kname, kmail, st))
print("BESTANDEN:", len(ok)); [print(" ✓", x) for x in ok]
print("FEHLGESCHLAGEN:", len(fail)); [print(" ✗", x) for x in fail]

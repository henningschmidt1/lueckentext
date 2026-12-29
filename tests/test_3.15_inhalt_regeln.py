# Test Lückentext 3.15 – Feld `texte.inhalt` (Inhaltsbeschreibung) gegen den echten Server.
# Ablauf: python3 test_3.15_inhalt_regeln.py – fragt E-Mail und Passwort des Admin-Kontos ab (Passwort unsichtbar).
# Voraussetzungen: Import pocketbase_import_3.15_inhalt.json (Merge), vorher Backup.
# Legt mit Ihrem Konto drei Testtexte an (Titel „Test315-…“) und löscht sie am Ende wieder.
# 1 Anmeldung, Laufzeit wenige Sekunden. Nur Python-Standardbibliothek.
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

email = input("E-Mail Admin-Konto: ").strip()
pw = getpass.getpass("Passwort (unsichtbar): ")
st, a = api("POST", "/collections/users/auth-with-password", {"identity": email, "password": pw})
if st != 200: sys.exit("Anmeldung fehlgeschlagen (%s) – Test abgebrochen." % st)
T, ICH = a["token"], a["record"]
M = "Test315-" + secrets.token_hex(3)
texte = []
def text(extra):
    d = {"kennung": "t315-" + secrets.token_hex(3), "titel": M, "luecken": 1, "besitzer": ICH["id"], "schule": ICH["schule"],
         "importtext": "Titel: %s\nLösungswort: TESTEN\nText:\nEin [Test].\nFüllwörter:\nA; B; C; D" % M}
    d.update(extra)
    st, r = api("POST", "/collections/texte/records", d, T)
    if st == 200: texte.append(r["id"])
    return st, r
try:
    # --- Anlegen
    st, r = text({"inhalt": "x" * 1000})
    check("Anlegen mit 1000 Zeichen Inhaltsbeschreibung → 200", st == 200, (st, r))
    if st != 200: raise Abbruch("Feld inhalt fehlt oder Anlegen gesperrt – Import 3.15 eingespielt?")
    t1 = r["id"]
    check("Inhaltsbeschreibung gespeichert (1000 Zeichen)", len(r.get("inhalt", "")) == 1000, len(r.get("inhalt", "")))
    st, r = text({"inhalt": "x" * 1001})
    check("Anlegen mit 1001 Zeichen → 400", st == 400 and "inhalt" in (r or {}).get("data", {}), (st, r))
    st, r = text({})
    check("Anlegen ohne Inhaltsbeschreibung → 200, Feld leer (nicht Pflicht)", st == 200 and r.get("inhalt") == "", (st, r))
    t2 = r.get("id") if st == 200 else None
    st, r = text({"inhalt": "Antrag & <b>Annahme</b> – Kaufvertrag über einen Gebrauchtwagen"})
    check("Sonderzeichen und spitze Klammern unverändert gespeichert", st == 200 and r.get("inhalt") == "Antrag & <b>Annahme</b> – Kaufvertrag über einen Gebrauchtwagen", (st, r))
    # --- Ändern
    st, r = api("PATCH", "/collections/texte/records/" + t1, {"inhalt": "Neue Beschreibung"}, T)
    check("Ändern der Inhaltsbeschreibung → 200", st == 200 and r.get("inhalt") == "Neue Beschreibung", (st, r))
    st, r = api("PATCH", "/collections/texte/records/" + t1, {"inhalt": "y" * 1001}, T)
    check("Ändern auf 1001 Zeichen → 400", st == 400, (st, r))
    st, r = api("PATCH", "/collections/texte/records/" + t1, {"inhalt": ""}, T)
    check("Inhaltsbeschreibung leeren → 200", st == 200 and r.get("inhalt") == "", (st, r))
    # --- Lesen
    st, r = api("GET", "/collections/texte/records/" + t1 + "?fields=titel,luecken,importtext")
    check("Schülerseite (ohne Login, nur titel/luecken/importtext) → 200 ohne inhalt", st == 200 and "inhalt" not in r, (st, r))
    st, r = api("GET", "/collections/texte/records/" + t1)
    check("Ohne Login per ID: Feld inhalt sichtbar wie importtext (bekannte, akzeptierte Schwäche)", st == 200 and "inhalt" in r, (st, r))
    st, r = api("GET", "/collections/texte/records?filter=" + urllib.parse.quote('titel = "%s"' % M))
    check("Liste ohne Login weiter leer", st == 200 and r.get("totalItems") == 0, (st, r))
    st, r = api("GET", "/collections/texte/records?filter=" + urllib.parse.quote('titel = "%s"' % M) + "&fields=id,inhalt", None, T)
    check("Liste mit Login: eigene Testtexte mit inhalt", st == 200 and r.get("totalItems") == 3 and all("inhalt" in x for x in r["items"]), (st, r))
except Abbruch as e:
    fail.append("Abbruch: " + str(e))
finally:
    for i in texte:
        st, r = api("DELETE", "/collections/texte/records/" + i, None, T)
        if st != 204: fail.append("Aufräumen: Text %s nicht gelöscht (%s) – bitte im Admin löschen (Titel %s)" % (i, st, M))
print("\nBestanden: %d" % len(ok))
for x in ok: print("  ok  ", x)
print("Fehlgeschlagen: %d" % len(fail))
for x in fail: print("  FEHLER", x)

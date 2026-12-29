# Test Lückentext 3.8 – Regeln „Texte freigeben“ (texte) gegen den echten Server
# Ablauf: python3 test_3.8_freigabe_regeln.py  – fragt E-Mail und Passwort des Admin-Kontos im Terminal ab
# (Eingabe des Passworts unsichtbar; es wird nirgends gespeichert oder ausgegeben).
# Voraussetzung: Import pocketbase_import_3.8_freigabe.json (mit „Merge“), vorher Backup.
# Der Admin legt zwei Wegwerfkonten A und B (ohne Adminrecht) an; A und B legen Testtexte an.
# Am Ende löschen A und B ihre Texte, danach löscht der Admin beide Konten. 3 Anmeldungen, Laufzeit wenige Sekunden.
# Nur Python-Standardbibliothek.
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
def q(filter_):
    return urllib.parse.quote(filter_)

email = input("E-Mail Admin-Konto: ").strip()
pw = getpass.getpass("Passwort (unsichtbar): ")
st, a = login(email, pw)
if st != 200: sys.exit("Anmeldung fehlgeschlagen (%s) – Test abgebrochen." % st)
AT, ADMIN = a["token"], a["record"]
if ADMIN.get("admin") is not True: sys.exit("Ihr Konto hat kein Adminrecht – Test abgebrochen.")
SCHULE = ADMIN["schule"]
pwk = secrets.token_urlsafe(12)
mails = {"A": "test38a-%s@example.com" % secrets.token_hex(4), "B": "test38b-%s@example.com" % secrets.token_hex(4)}
konto, token, texte = {}, {}, {"A": [], "B": []}
kenn = "test38-" + secrets.token_hex(3)
def text_anlegen(wer, kennung, extra=None):
    daten = {"kennung": kennung, "titel": "Testtext 3.8 " + wer, "luecken": 1,
             "importtext": "Titel: Testtext 3.8\nLösungswort: TESTEN\nText:\nEin [Test].\nFüllwörter:\nA; B; C; D",
             "besitzer": konto[wer], "schule": SCHULE}
    daten.update(extra or {})
    st, r = api("POST", "/texte/records", daten, token[wer])
    if st == 200: texte[wer].append(r["id"])
    return st, r
def sichtbar(wer, tid):
    st, r = api("GET", "/texte/records?perPage=500&fields=id&filter=" + q('id = "%s"' % tid), None, token[wer])
    return st == 200 and [x["id"] for x in r["items"]] == [tid]
try:
    for wer in ("A", "B"):
        st, r = api("POST", "/users/records", {"email": mails[wer], "name": "Testkonto 3.8 " + wer, "password": pwk, "passwordConfirm": pwk, "schule": SCHULE}, AT)
        if st != 200: raise Abbruch("Konto %s konnte nicht angelegt werden (%s): %s" % (wer, st, r))
        konto[wer] = r["id"]
        st, t = login(mails[wer], pwk)
        if st != 200: raise Abbruch("Anmeldung Konto %s fehlgeschlagen (%s)" % (wer, st))
        token[wer] = t["token"]
    # --- Anlegen
    st, r = text_anlegen("A", kenn)
    check("A legt Text an (Freigaben voreingestellt aus)", st == 200 and r.get("freigabe_schule") is False and r.get("freigabe_alle") is False, (st, r))
    if st != 200: raise Abbruch("Text von A konnte nicht angelegt werden")
    ta = r["id"]
    st, r = text_anlegen("A", kenn)
    check("A: gleiche Kennung ein zweites Mal abgelehnt", st == 400, (st, r))
    st, r = text_anlegen("B", kenn)
    check("B: gleiche Kennung wie A erlaubt (je Lehrkraft eindeutig)", st == 200, (st, r))
    st, r = text_anlegen("B", kenn + "-alle", {"freigabe_alle": True})
    check("Anlegen mit freigabe_alle = true abgelehnt (erst Version 5)", st in (400, 403), (st, r))
    st, r = text_anlegen("B", kenn + "-schule", {"freigabe_schule": True})
    check("Anlegen mit freigabe_schule = true erlaubt", st == 200, (st, r))
    tb_frei = r and r.get("id")
    # --- Sichtbarkeit
    check("B sieht nicht freigegebenen Text von A nicht", not sichtbar("B", ta))
    st, r = api("GET", "/texte/records?fields=id&filter=" + q('id = "%s"' % ta), None, AT)
    check("Admin sieht Text von A (Admin derselben Schule)", st == 200 and [x["id"] for x in r["items"]] == [ta], (st, r))
    st, r = api("PATCH", "/texte/records/" + ta, {"freigabe_schule": True}, token["A"])
    check("A gibt eigenen Text für die Schule frei", st == 200 and r.get("freigabe_schule") is True, (st, r))
    check("B sieht freigegebenen Text von A", sichtbar("B", ta))
    check("A sieht freigegebenen Text von B", bool(tb_frei) and sichtbar("A", tb_frei))
    st, r = api("PATCH", "/texte/records/" + ta, {"freigabe_alle": True}, token["A"])
    # PocketBase antwortet bei nicht erfüllter Update-Regel mit 404 (Datensatz für diese Anfrage nicht gefunden)
    check("freigabe_alle setzen abgelehnt (erst Version 5)", st in (400, 403, 404), (st, r))
    # --- Fremder Text bleibt geschützt
    st, r = api("PATCH", "/texte/records/" + ta, {"titel": "geändert von B"}, token["B"])
    check("B kann freigegebenen Text von A nicht ändern", st in (403, 404), st)
    st, r = api("PATCH", "/texte/records/" + ta, {"freigabe_schule": False}, token["B"])
    check("B kann Freigabe von A nicht zurücknehmen", st in (403, 404), st)
    st, r = api("DELETE", "/texte/records/" + ta, None, token["B"])
    check("B kann freigegebenen Text von A nicht löschen", st in (403, 404), st)
    st, r = api("GET", "/texte/records?perPage=500&fields=id&filter=" + q('besitzer != "%s" && (freigabe_schule = true || freigabe_alle = true)' % konto["B"]), None, token["B"])
    check("Liste „Freigegebene Texte“ für B enthält Text von A", st == 200 and ta in [x["id"] for x in r["items"]], (st, r))
    # --- Kopie (neuer Datensatz mit Kennung -kopie bei B, da B kenn schon hat)
    st, orig = api("GET", "/texte/records/" + ta, None, token["B"])
    st, r = text_anlegen("B", kenn + "-kopie", {k: orig[k] for k in ("titel", "luecken", "importtext")})
    check("B legt Kopie mit eigener Kennung an", st == 200 and r["besitzer"] == konto["B"] and r["id"] != ta, (st, r))
    # --- Zurücknehmen
    st, r = api("PATCH", "/texte/records/" + ta, {"freigabe_schule": False}, token["A"])
    check("A nimmt Freigabe zurück", st == 200 and r.get("freigabe_schule") is False, (st, r))
    check("freigabe_alle ist weiterhin aus", st == 200 and r.get("freigabe_alle") is False, (st, r))
    check("B sieht Text von A danach nicht mehr", not sichtbar("B", ta))
    check("Kopie von B bleibt bestehen", len(texte["B"]) >= 3 and sichtbar("B", texte["B"][-1]))
except Abbruch as e:
    print("ABBRUCH:", e)
finally:
    for wer in ("A", "B"):
        for tid in texte[wer]:
            st, r = api("DELETE", "/texte/records/" + tid, None, token.get(wer))
            if st != 204: print("Aufräumen: Text %s von %s nicht gelöscht (%s)" % (tid, wer, st))
    for wer in ("A", "B"):
        if wer in konto:
            st, r = api("DELETE", "/users/records/" + konto[wer], None, AT)
            print("Aufräumen: Konto %s gelöscht" % wer if st == 204 else "Aufräumen: Konto %s (%s) nicht gelöscht (%s) – bitte im Admin löschen" % (wer, mails[wer], st))
print("BESTANDEN:", len(ok)); [print(" ✓", x) for x in ok]
print("FEHLGESCHLAGEN:", len(fail)); [print(" ✗", x) for x in fail]

# Browser-Test Lückentext 3.11 – Feedback-Formular, automatisches Fehlerprotokoll (protokoll.js), Bereich „Meldungen“
# Der Server wird nachgebildet (keine Anmeldung, keine Änderung an der echten Datenbank).
# Die Regeln selbst prüft test_3.10_meldungen_regeln.py gegen den echten Server.
# Ablauf: im Repo-Ordner python3 -m http.server 8000, dann python3 test_3.11_protokoll.py
import asyncio, json, re
from urllib.parse import urlparse, parse_qs, unquote
from playwright.async_api import async_playwright

ok=[];fail=[]
def check(name,cond,info=""): (ok if cond else fail).append(name+("" if cond else " – "+str(info)[:300]))
TID="abcdefghijklmno"
GUT="Titel: Test\nLösungswort: TESTEN\nText:\nEin [Alpha] und [Beta] und [Gamma] und [Delta].\nFüllwörter:\nA1; B1; C1; D1"
SCHLECHT="Titel: Kaputt\nText:\nohne Lücken"
ICH={"id":"adm","name":"Henning Schmidt","email":"h@schule.de","admin":True,"schule":"s1"}
UA_HANDY="Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 Mobile/15E148"

class Server:
    def __init__(self):
        self.meldungen=[]; self.text_status=200; self.importtext=GUT; self.offline=False; self.log=[]
        self.liste=[{"id":"m1","created":"2026-12-11 10:00:00.000Z","quelle":"feedback","art":"fehler_text","text":"<b>Lücke 3</b> hat zwei Lösungen","seite":"index","version":"3.11","geraetetyp":"handy","text_id":TID,"n":2,"rolle":"A","status":"neu","notiz":"","statuscode":None,"aktion":""},
                    {"id":"m2","created":"2026-12-11 11:00:00.000Z","quelle":"automatisch","art":"server","text":"=Fehler beim Speichern","aktion":"Prüfen","statuscode":500,"seite":"gruppe","version":"3.11","geraetetyp":"pc","status":"in_arbeit","notiz":"prüfen","expand":{"konto":{"name":"Kollegin Eins"}}}]
    async def handle(self, route):
        r=route.request; url=urlparse(r.url); q=parse_qs(url.query); path=url.path; m=r.method
        body=json.loads(r.post_data) if r.post_data else None
        self.log.append((m,path,q,body))
        if self.offline: return await route.abort()
        if path=="/api/collections/meldungen/records" and m=="POST":
            self.meldungen.append({"body":body,"auth":r.headers.get("authorization","")}); return await route.fulfill(json=dict(body,id="neu"))
        if path=="/api/collections/meldungen/records" and m=="GET":
            return await route.fulfill(json={"page":1,"totalPages":1,"items":self.liste})
        mm=re.fullmatch(r"/api/collections/meldungen/records/(\w+)",path)
        if mm and m=="PATCH":
            x=next(i for i in self.liste if i["id"]==mm.group(1)); x.update(body); return await route.fulfill(json=x)
        if path=="/api/collections/texte/records/"+TID:
            if self.text_status!=200: return await route.fulfill(status=self.text_status,json={"message":"x"})
            return await route.fulfill(json={"titel":"Test","luecken":4,"importtext":self.importtext})
        if path=="/api/collections/faecher/records" and m=="GET": return await route.fulfill(json={"page":1,"totalPages":1,"items":[]})   # Fächerliste (ab 3.13)
        if path.endswith("/auth-refresh"): return await route.fulfill(json={"token":"tok0","record":ICH})
        if path=="/api/collections/texte/records": return await route.fulfill(json={"page":1,"totalPages":1,"items":[]})
        await route.fulfill(status=404,json={"message":"?"})

def auto(S): return [x["body"] for x in S.meldungen if x["body"]["quelle"]=="automatisch"]

async def seite(br, S, url, ua=None, lehrer=False):
    ctx=await br.new_context(viewport={"width":1200,"height":900}, **({"user_agent":ua} if ua else {}))
    if lehrer: await ctx.add_init_script("sessionStorage.setItem('lueckentext-lehrer-sitzung', JSON.stringify({token:'tok0',record:%s}))" % json.dumps(ICH))
    await ctx.route("https://db.cloudteaching.de/api/**", S.handle)
    p=await ctx.new_page(); errs=[]
    p.on("pageerror", lambda e: errs.append(str(e)))
    await p.goto(url); await asyncio.sleep(0.8)
    return ctx,p,errs

async def main():
  async with async_playwright() as pw:
    br=await pw.chromium.launch()
    # ---------- index.html: Text nicht gefunden ----------
    S=Server(); S.text_status=404
    ctx,p,errs=await seite(br,S,"http://localhost:8000/index.html?text=%s&n=3&rolle=B" % TID, UA_HANDY)
    a=auto(S)
    check("index: 404 beim Laden automatisch gespeichert", len(a)==1 and a[0]["art"]=="server" and a[0]["statuscode"]==404, a)
    if a:
        e=a[0]
        # Version: die aktuelle Versionsangabe der Schülerseite (seit 3.17 nicht mehr fest 3.11)
        check("index: Kontext (Seite, Version, Text-ID, n, Rolle, Gerät)", (e["seite"],e["text_id"],e["n"],e["rolle"],e["geraetetyp"])==("index",TID,3,"B","handy") and re.fullmatch(r"3\.\d+", e["version"] or ""), e)
        check("index: keine Eingaben/Personendaten im Eintrag", set(e)<= {"quelle","art","text","seite","version","geraetetyp","aktion","statuscode","text_id","n","rolle"}, e)
    check("index: Feedback-Knopf in der Fußzeile", await p.locator("footer .pr-knopf").count()==1)
    await ctx.close()
    # ---------- index.html: 429 wird nicht protokolliert (Schleifengefahr) ----------
    S=Server(); S.text_status=429
    ctx,p,errs=await seite(br,S,"http://localhost:8000/index.html?text=%s&n=2&rolle=A" % TID)
    check("index: 429 beim Laden nicht protokolliert", auto(S)==[] and "Zu viele Anfragen" in await p.text_content("body"), auto(S))
    await ctx.close()
    # ---------- index.html: Fehler im Text, Programmfehler, Doppelte ----------
    S=Server(); S.importtext=SCHLECHT
    ctx,p,errs=await seite(br,S,"http://localhost:8000/index.html?text=%s&n=2&rolle=A" % TID)
    a=auto(S)
    check("index: fehlerhafter Importtext als fehler_text gespeichert", any(x["art"]=="fehler_text" for x in a), a)
    await p.evaluate("setTimeout(function(){ throw new Error('Testfehler 311'); }, 0); setTimeout(function(){ throw new Error('Testfehler 311'); }, 5)")
    await asyncio.sleep(0.5)
    pf=[x for x in auto(S) if x["art"]=="programm"]
    check("Programmfehler gespeichert (mit Datei und Zeile)", len(pf)>=1 and "Testfehler 311" in pf[0]["text"] and "(" in pf[0]["text"], pf)
    check("Gleicher Fehler innerhalb einer Minute nur einmal", len(pf)==1, pf)
    await p.evaluate("setTimeout(function(){ Promise.reject(new Error('Ablehnung 311')); }, 0)"); await asyncio.sleep(0.4)
    check("Unbehandelte Promise-Ablehnung gespeichert", any("Ablehnung 311" in x["text"] for x in auto(S)), auto(S))
    # ---------- Feedback-Formular ----------
    await p.click("footer .pr-knopf")
    check("Formular öffnet mit Hinweis „keine Namen“", "keine Namen" in await p.text_content(".pr-form"))
    await p.click(".pr-senden")
    check("Leere Nachricht: Hinweis, nichts gesendet", "Nachricht eingeben" in await p.text_content(".pr-meldung") and not [x for x in S.meldungen if x["body"]["quelle"]=="feedback"])
    await p.select_option("#prArt","fehler_text"); await p.fill("#prText","Lücke 2 ist mehrdeutig.")
    await p.click(".pr-senden"); await asyncio.sleep(0.4)
    fb=[x["body"] for x in S.meldungen if x["body"]["quelle"]=="feedback"]
    check("Feedback gesendet (Art, Text, Kontext)", len(fb)==1 and fb[0]["art"]=="fehler_text" and fb[0]["text"]=="Lücke 2 ist mehrdeutig." and fb[0]["seite"]=="index" and fb[0]["rolle"]=="A", fb)
    check("Feedback: Danke-Meldung, Senden-Knopf gesperrt", "Danke" in await p.text_content(".pr-meldung") and await p.is_disabled(".pr-senden"))
    check("Feedback von Schülerseite ohne Anmeldung (kein Authorization-Header)", all(x["auth"]=="" for x in S.meldungen))
    await p.keyboard.press("Escape")
    check("Escape schließt das Formular", await p.locator(".pr-form").count()==0)
    # Lockfeld
    await p.click("footer .pr-knopf"); await p.fill("#prText","Spam")
    await p.evaluate("document.querySelector('.pr-falle input').value='http://spam'")
    n=len(S.meldungen); await p.click(".pr-senden"); await asyncio.sleep(0.3)
    check("Lockfeld ausgefüllt: nichts gesendet, Formular zu", len(S.meldungen)==n and await p.locator(".pr-form").count()==0)
    await ctx.close()
    # ---------- Ohne Verbindung: zwischenspeichern und nachsenden ----------
    S=Server(); S.offline=True
    ctx,p,errs=await seite(br,S,"http://localhost:8000/index.html?text=%s&n=1" % TID)
    puffer=await p.evaluate("JSON.parse(localStorage.getItem('lueckentext-meldungen')||'[]')")
    check("Offline: Netzfehler im Gerät zwischengespeichert", len(puffer)==1 and puffer[0]["art"]=="netz" and puffer[0]["statuscode"]==0, puffer)
    await p.click("footer .pr-knopf"); await p.fill("#prText","Offline-Feedback"); await p.click(".pr-senden"); await asyncio.sleep(0.4)
    check("Offline: Feedback-Hinweis „sobald online“", "sobald" in await p.text_content(".pr-meldung"))
    S.offline=False
    await p.reload(); await asyncio.sleep(1.0)
    texte=[x["body"]["text"] for x in S.meldungen]
    check("Wieder online: Zwischenspeicher nachgesendet", any("Offline-Feedback"==t for t in texte) and any(x["body"]["art"]=="netz" for x in S.meldungen), texte)
    rest=await p.evaluate("localStorage.getItem('lueckentext-meldungen')")
    check("Wieder online: Zwischenspeicher leer", rest is None, rest)
    await ctx.close()
    # ---------- gruppe.html: fehlerhafter Text ----------
    S=Server(); S.importtext=SCHLECHT
    ctx,p,errs=await seite(br,S,"http://localhost:8000/gruppe.html?text=%s&n=2&g=3&rolle=A" % TID)
    a=auto(S)
    check("gruppe: fehler_text gespeichert mit Seite gruppe", any(x["art"]=="fehler_text" and x["seite"]=="gruppe" for x in a), a)
    check("gruppe: Feedback-Knopf vorhanden", await p.locator("footer .pr-knopf").count()==1)
    await ctx.close()
    # ---------- lehrer.html: Meldungen ----------
    S=Server()
    ctx,p,errs=await seite(br,S,"http://localhost:8000/lehrer.html",lehrer=True)
    check("Lehrer: Feedback-Knopf vorhanden", await p.locator("footer .pr-knopf").count()==1)
    check("Lehrer (Admin): Meldungen im Kopf", await p.is_visible("#meldungenKnopf"))
    await p.click("#meldungenKnopf"); await p.wait_for_selector("#meldungenListe tr:nth-child(2)")
    g=[x for x in S.log if x[0]=="GET" and x[1]=="/api/collections/meldungen/records"][-1][2]
    check("Meldungen: Standardfilter 30 Tage, sortiert, mit Konto", 'created >= "' in g.get("filter",[""])[0] and g["sort"]==["-created"] and g["expand"]==["konto"], g)
    z=await p.eval_on_selector_all("#meldungenListe tr","e=>e.map(r=>r.innerText)")
    check("Meldungen: HTML im Text als Text ausgegeben", "<b>Lücke 3</b>" in z[0] and await p.locator("#meldungenListe b").count()==0, z)
    check("Meldungen: Herkunft und Konto", "Kollegin Eins" in z[1] and "Status 500" in z[1] and "Aktion: Prüfen" in z[1], z[1])
    check("Meldungen: Anzahl", (await p.text_content("#meldungenAnzahl"))=="2 Meldungen")
    await p.select_option("#mfQuelle","automatisch"); await asyncio.sleep(0.3)
    g=[x for x in S.log if x[0]=="GET" and x[1]=="/api/collections/meldungen/records"][-1][2]
    check("Meldungen: Filter Quelle", 'quelle = "automatisch"' in g.get("filter",[""])[0], g)
    await p.select_option("#mfTage",""); await p.select_option("#mfQuelle",""); await asyncio.sleep(0.3)
    g=[x for x in S.log if x[0]=="GET" and x[1]=="/api/collections/meldungen/records"][-1][2]
    check("Meldungen: alle ohne Filter", "filter" not in g, g)
    await p.locator("#meldungenListe tr").nth(0).locator("select.status").select_option("erledigt"); await asyncio.sleep(0.3)
    pa=[x for x in S.log if x[0]=="PATCH"][-1]
    check("Status ändern: PATCH nur status", pa[1].endswith("/m1") and pa[3]=={"status":"erledigt"}, pa)
    await p.locator("#meldungenListe tr").nth(0).locator(".notiz input").fill("Text korrigiert")
    await p.locator("#meldungenListe tr").nth(0).locator(".notiz button").click(); await asyncio.sleep(0.3)
    pa=[x for x in S.log if x[0]=="PATCH"][-1]
    check("Notiz speichern: PATCH nur notiz", pa[3]=={"notiz":"Text korrigiert"}, pa)
    async with p.expect_download() as dl: await p.click("#meldungenCsv")
    d=await dl.value; inhalt=open(await d.path(),encoding="utf-8-sig").read()
    check("CSV: Dateiname", d.suggested_filename.startswith("Lückentext Meldungen ") and d.suggested_filename.endswith(".csv"), d.suggested_filename)
    check("CSV: Kopf, Semikolon, Formel entschärft", inhalt.startswith('"Datum";"Quelle";"Art";"Meldung"') and '"\'=Fehler beim Speichern"' in inhalt and "Text korrigiert" in inhalt, inhalt[:300])
    check("CSV: mit BOM für Excel", open(await d.path(),"rb").read(3)==b"\xef\xbb\xbf")
    await p.click("#meldungenZurueck")
    check("Zurück zu Meine Texte", await p.is_visible("#bereichTexte"))
    check("Lehrer: keine Programmfehler", not errs, errs)
    await ctx.close()
    # Lehrkraft ohne Adminrecht
    S=Server(); ICH["admin"]=False
    ctx,p,errs=await seite(br,S,"http://localhost:8000/lehrer.html",lehrer=True)
    check("Kein Admin: Meldungen ausgeblendet", await p.is_hidden("#meldungenKnopf"))
    await p.click("footer .pr-knopf"); await p.fill("#prText","Bitte Export als Word"); await p.select_option("#prArt","vorschlag"); await p.click(".pr-senden"); await asyncio.sleep(0.4)
    fb=[x for x in S.meldungen if x["body"]["quelle"]=="feedback"]
    check("Lehrkraft-Feedback mit Anmeldetoken (Server setzt Konto)", len(fb)==1 and fb[0]["auth"]=="tok0" and fb[0]["body"]["seite"]=="lehrer" and "konto" not in fb[0]["body"], fb)
    await ctx.close(); await br.close()
asyncio.run(main())
print("BESTANDEN:",len(ok)); [print(" ✓",x) for x in ok]; print("FEHLGESCHLAGEN:",len(fail)); [print(" ✗",x) for x in fail]

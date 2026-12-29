# Browser-Test Lückentext 3.7 – Lehrerseite: Meine Texte nur eigene, Passwort ändern, Kollegium (Admin)
# Der Server wird nachgebildet (keine Anmeldung, keine Änderung an der echten Datenbank).
# Die Rechte selbst prüft der echte Server (Regeln Version 3.6, getestet mit test_3.6_admin_regeln.py);
# hier wird geprüft, ob die Seite die richtigen Anfragen schickt und die Antworten richtig anzeigt.
# Ablauf: im Repo-Ordner python3 -m http.server 8000, dann python3 test_3.7_lehrer.py
import asyncio, json, re, copy
from urllib.parse import urlparse, parse_qs
from playwright.async_api import async_playwright

ok=[];fail=[]
def check(name,cond,info=""): (ok if cond else fail).append(name+("" if cond else " – "+str(info)[:300]))
PW_FORM=re.compile(r"^[a-km-np-zA-HJ-NP-Z2-9]{4}-[a-km-np-zA-HJ-NP-Z2-9]{4}-[a-km-np-zA-HJ-NP-Z2-9]{4}$")

START_USERS=[
  {"id":"adm","name":"Henning Schmidt","email":"h@schule.de","admin":True,"schule":"s1","created":"2026-11-29 10:00:00Z","pw":"altpasswort1"},
  {"id":"k1","name":"Kollegin Eins","email":"k1@schule.de","admin":False,"schule":"s1","created":"2026-12-11 09:00:00Z","pw":"x"}]
START_TEXTE=[
  {"id":"t1","besitzer":"adm","kennung":"eigen","titel":"Eigener Text","fach":"BWL","luecken":8,"updated":"2026-12-10 10:00:00Z"},
  {"id":"t2","besitzer":"k1","kennung":"fremd","titel":"Text Kollegin","fach":"BWL","luecken":8,"updated":"2026-12-10 11:00:00Z"}]

class Server:
    def __init__(self, ich):
        self.users=copy.deepcopy(START_USERS); self.texte=copy.deepcopy(START_TEXTE); self.ich=ich
        self.log=[]; self.fehler401=False; self.meldungen=[]
    def rec(self,u): return {k:v for k,v in u.items() if k!="pw"}
    def user(self,i): return next((u for u in self.users if u["id"]==i),None)
    async def handle(self, route):
        r=route.request; url=urlparse(r.url); q=parse_qs(url.query); path=url.path; m=r.method
        body=json.loads(r.post_data) if r.post_data else None
        self.log.append((m,path,q,body))
        if path=="/api/collections/meldungen/records" and m=="POST":   # Fehlerprotokoll (protokoll.js, ab 3.11)
            self.meldungen.append(body); return await route.fulfill(json=dict(body,id="m%d"%len(self.meldungen)))
        if path=="/api/collections/faecher/records" and m=="GET": return await route.fulfill(json={"page":1,"totalPages":1,"items":[]})   # Fächerliste (ab 3.13)
        if path.endswith("/auth-refresh"):
            return await route.fulfill(json={"token":"tok0","record":self.rec(self.user(self.ich))})
        if path.endswith("/auth-with-password"):
            u=next((u for u in self.users if u["email"]==body["identity"]),None)
            if not u or u["pw"]!=body["password"]: return await route.fulfill(status=400,json={"message":"Failed to authenticate.","data":{}})
            return await route.fulfill(json={"token":"tok-neu","record":self.rec(u)})
        if path=="/api/collections/texte/records" and m=="GET":
            f=q.get("filter",[""])[0]; mt=re.fullmatch(r'besitzer = "(\w+)"',f)
            items=[t for t in self.texte if not mt or t["besitzer"]==mt.group(1)]
            return await route.fulfill(json={"page":1,"totalPages":1,"items":items})
        if path=="/api/collections/users/records" and m=="GET":
            if self.fehler401: return await route.fulfill(status=401,json={"message":"x"})
            return await route.fulfill(json={"page":1,"totalPages":1,"items":[self.rec(u) for u in self.users]})
        if path=="/api/collections/users/records" and m=="POST":
            if any(u["email"]==body["email"] for u in self.users):
                return await route.fulfill(status=400,json={"message":"x","data":{"email":{"code":"validation_not_unique","message":"Value must be unique."}}})
            u={"id":"neu%d"%len(self.users),"name":body["name"],"email":body["email"],"admin":False,"schule":body["schule"],"created":"2026-12-11 15:00:00Z","pw":body["password"]}
            self.users.append(u); return await route.fulfill(json=self.rec(u))
        mm=re.fullmatch(r"/api/collections/users/records/(\w+)",path)
        if mm and m=="PATCH":
            u=self.user(mm.group(1))
            if u["id"]==self.ich:
                if u["pw"]!=body.get("oldPassword"): return await route.fulfill(status=400,json={"message":"x","data":{"oldPassword":{"code":"validation_invalid_old_password","message":"Missing or invalid old password."}}})
            u["pw"]=body["password"]; return await route.fulfill(json=self.rec(u))
        if mm and m=="DELETE":
            i=mm.group(1)
            for t in self.texte:
                if t["besitzer"]==i: t["besitzer"]=self.ich
            self.users=[u for u in self.users if u["id"]!=i]
            return await route.fulfill(status=204,body="")
        await route.fulfill(status=404,json={"message":"?"})

async def seite(br, server):
    ctx=await br.new_context(viewport={"width":1200,"height":900})
    await ctx.grant_permissions(["clipboard-read","clipboard-write"],origin="http://localhost:8000")
    rec=server.rec(server.user(server.ich))
    await ctx.add_init_script("if(!sessionStorage.getItem('lueckentext-lehrer-sitzung'))sessionStorage.setItem('lueckentext-lehrer-sitzung', JSON.stringify({token:'tok0',record:%s}))" % json.dumps(rec))
    await ctx.route("https://db.cloudteaching.de/api/**", server.handle)
    p=await ctx.new_page(); errs=[]
    p.on("pageerror", lambda e: errs.append(str(e))); p.on("console", lambda m: errs.append(m.text) if m.type=="error" else None)
    await p.goto("http://localhost:8000/lehrer.html"); await p.wait_for_selector("#textliste tr td")
    await asyncio.sleep(0.3)
    return ctx,p,errs

def letzte(server, m, pfad):
    return [x for x in server.log if x[0]==m and x[1].startswith(pfad)]

async def main():
  async with async_playwright() as pw:
    br=await pw.chromium.launch()
    # ---------- Admin ----------
    S=Server("adm"); ctx,p,errs=await seite(br,S)
    check("Fußzeile Version 3.x", re.search(r"Version 3\.\d", await p.text_content("footer")) is not None, await p.text_content("footer"))
    tq=letzte(S,"GET","/api/collections/texte/records")[0][2]
    check("Meine Texte: Filter besitzer = eigenes Konto", tq.get("filter")==['besitzer = "adm"'], tq)
    liste=await p.text_content("#textliste")
    check("Meine Texte: nur eigener Text", "Eigener Text" in liste and "Text Kollegin" not in liste, liste)
    check("Admin: Kollegium im Kopf sichtbar", await p.is_visible("#kollegiumKnopf"))
    check("Passwort ändern im Kopf sichtbar", await p.is_visible("#passwortKnopf"))
    # Halb bearbeiteten Text anlegen, dann Kollegium und zurück
    await p.click("#neuerText"); await p.fill("#nImport","Titel: Entwurf")
    await p.click("#kollegiumKnopf"); await p.wait_for_selector("#kollegiumListe tr:nth-child(2)")
    check("Kollegium: nur Bereich Kollegium sichtbar", await p.is_visible("#bereichKollegium") and await p.is_hidden("#bereichNeu") and await p.is_hidden("#bereichTexte"))
    zeilen=await p.eval_on_selector_all("#kollegiumListe tr","e=>e.map(r=>r.innerText)")
    check("Kollegium: zwei Konten", len(zeilen)==2, zeilen)
    eigen=[z for z in zeilen if "Henning" in z][0]; koll=[z for z in zeilen if "Kollegin" in z][0]
    check("Kollegium: eigenes Konto mit (Sie) · Admin, ohne Knöpfe", "(Sie)" in eigen and "Admin" in eigen and "Löschen" not in eigen and "zurücksetzen" not in eigen, eigen)
    check("Kollegium: Kollegin mit E-Mail, 1 Text, Knöpfen", "k1@schule.de" in koll and "\t1\t" in koll and "Löschen" in koll and "zurücksetzen" in koll, koll)
    tq=[x[2] for x in letzte(S,"GET","/api/collections/texte/records")][-1]
    check("Kollegium: Textanzahl aus Liste ohne Filter", "filter" not in tq, tq)
    # Konto anlegen: Prüfungen im Browser
    await p.click("#kontoAnlegen")
    check("Anlegen ohne Name: Meldung", "Namen" in await p.text_content("#kontoMeldung"))
    await p.fill("#kName","Neue Lehrkraft"); await p.fill("#kEmail","keine-mail"); await p.click("#kontoAnlegen")
    check("Anlegen mit falscher E-Mail: Meldung", "gültige E-Mail" in await p.text_content("#kontoMeldung"))
    n=len(S.log)
    await p.fill("#kEmail","k1@schule.de"); await p.click("#kontoAnlegen"); await asyncio.sleep(0.4)
    check("Anlegen mit vergebener E-Mail: Meldung", "schon vergeben" in await p.text_content("#kontoMeldung"), await p.text_content("#kontoMeldung"))
    check("Anlegen abgelehnt: kein Startpasswort sichtbar", await p.is_hidden("#startpwBox"))
    await p.fill("#kEmail","neu@schule.de"); await p.click("#kontoAnlegen"); await p.wait_for_selector("#startpwBox:not([hidden])")
    post=letzte(S,"POST","/api/collections/users/records")[-1][3]
    prot=[x for x in S.meldungen if x.get("quelle")=="automatisch"]
    check("Fehlerprotokoll (3.11): abgelehnte E-Mail mit Status 400 gespeichert", any(x["aktion"]=="kontoMeldung" and x.get("statuscode")==400 and x["seite"]=="lehrer" for x in prot), prot)
    check("Fehlerprotokoll (3.11): Eingabehinweise (Name, E-Mail) nicht gespeichert", not any("Namen" in x["text"] or "gültige E-Mail" in x["text"] for x in prot), prot)
    check("Anlegen: Schule = eigene, kein admin", post["schule"]=="s1" and "admin" not in post, post)
    check("Anlegen: Startpasswort im Format abcd-efgh-jkmn", PW_FORM.match(post["password"]) and post["password"]==post["passwordConfirm"], post)
    check("Anlegen: angezeigtes = gesendetes Startpasswort", await p.text_content("#startpw")==post["password"])
    check("Anlegen: Formular geleert", await p.input_value("#kName")=="" and await p.input_value("#kEmail")=="")
    await asyncio.sleep(0.4)
    check("Anlegen: Liste neu geladen (3 Konten)", await p.locator("#kollegiumListe tr").count()==3)
    await p.click("#startpwKopieren"); await asyncio.sleep(0.2)
    check("Startpasswort kopieren", await p.evaluate("navigator.clipboard.readText()")==post["password"])
    # Passwort zurücksetzen: Abbrechen, dann ausführen
    zk=p.locator("#kollegiumListe tr", has_text="Kollegin Eins")
    await zk.get_by_role("button",name="Passwort zurücksetzen").click()
    check("Zurücksetzen: Bestätigungszeile", "nicht mehr" in await p.text_content("#kollegiumListe tr.warnung"))
    await p.click("#kollegiumListe tr.warnung >> text=Abbrechen")
    check("Zurücksetzen: Abbrechen schickt nichts", not letzte(S,"PATCH","/api/collections/users/records/k1") and await p.locator("#kollegiumListe tr.warnung").count()==0)
    await zk.get_by_role("button",name="Passwort zurücksetzen").click()
    await p.click("#kollegiumListe tr.warnung >> button.primaer"); await asyncio.sleep(0.4)
    pa=letzte(S,"PATCH","/api/collections/users/records/k1")[-1][3]
    check("Zurücksetzen: nur password/passwordConfirm, ohne oldPassword", set(pa)=={"password","passwordConfirm"} and PW_FORM.match(pa["password"]), pa)
    check("Zurücksetzen: neues Startpasswort angezeigt", await p.text_content("#startpw")==pa["password"] and "Kollegin Eins" in await p.text_content("#startpwText"))
    # Konto löschen
    await zk.get_by_role("button",name="Löschen").click()
    w=await p.text_content("#kollegiumListe tr.warnung")
    check("Löschen: Warnung nennt Übertrag des Textes", "Der Text dieser Lehrkraft geht auf Ihr Konto über" in w, w)
    await p.click("#kollegiumListe tr.warnung >> button.primaer"); await asyncio.sleep(0.6)
    check("Löschen: DELETE an k1", bool(letzte(S,"DELETE","/api/collections/users/records/k1")))
    check("Löschen: Meldung und Liste ohne Kollegin", "gelöscht" in await p.text_content("#kollegiumMeldung") and "Kollegin Eins" not in await p.text_content("#kollegiumListe"))
    check("Löschen: Startpasswort ausgeblendet", await p.is_hidden("#startpwBox"))
    # Zurück: halb bearbeiteter Text bleibt
    await p.click("#kollegiumZurueck")
    check("Zurück führt in „Neuer Text“, Eingabe erhalten", await p.is_visible("#bereichNeu") and await p.input_value("#nImport")=="Titel: Entwurf")
    await p.click("#zurueck")
    check("Meine Texte: übertragener Text erscheint", "Text Kollegin" in await p.text_content("#textliste"))
    # Passwort ändern
    await p.click("#passwortKnopf")
    check("Passwort ändern: Bereich sichtbar", await p.is_visible("#bereichPasswort") and await p.is_hidden("#bereichTexte"))
    async def pw_eingeben(a,b,c):
        await p.fill("#pwAlt",a); await p.fill("#pwNeu",b); await p.fill("#pwNeu2",c); await p.click("#passwortSpeichern"); await asyncio.sleep(0.4)
        return await p.text_content("#passwortMeldung")
    check("Passwort: zu kurz", "mindestens 10" in await pw_eingeben("altpasswort1","kurz","kurz"))
    check("Passwort: Wiederholung falsch", "Wiederholung" in await pw_eingeben("altpasswort1","neuespasswort","neuespasswortx"))
    check("Passwort: gleich wie bisher", "unterscheiden" in await pw_eingeben("altpasswort1","altpasswort1","altpasswort1"))
    check("Passwort: bisheriges falsch", "bisherige Passwort ist falsch" in await pw_eingeben("falschfalsch","neuespasswort","neuespasswort"))
    m=await pw_eingeben("altpasswort1","neuespasswort","neuespasswort")
    pa=letzte(S,"PATCH","/api/collections/users/records/adm")[-1][3]
    check("Passwort: PATCH mit oldPassword", pa=={"oldPassword":"altpasswort1","password":"neuespasswort","passwordConfirm":"neuespasswort"}, pa)
    au=letzte(S,"POST","/api/collections/users/auth-with-password")[-1][3]
    check("Passwort: neue Anmeldung mit neuem Passwort", au=={"identity":"h@schule.de","password":"neuespasswort"}, au)
    check("Passwort: Erfolgsmeldung, Felder leer", "geändert" in m and await p.input_value("#pwAlt")=="" and await p.input_value("#pwNeu")=="", m)
    tok=await p.evaluate("JSON.parse(sessionStorage.getItem('lueckentext-lehrer-sitzung')).token")
    check("Passwort: neues Token gespeichert", tok=="tok-neu", tok)
    await p.click("#passwortZurueck")
    check("Passwort: Zurück zu Meine Texte", await p.is_visible("#bereichTexte"))
    # Abgelaufene Anmeldung im Kollegium
    S.fehler401=True; await p.click("#kollegiumKnopf"); await asyncio.sleep(0.4)
    check("401 im Kollegium: Anmeldung erscheint", await p.is_visible("#bereichAnmeldung") and await p.is_hidden("#bereichKollegium"))
    check("Admin: keine Konsolenfehler", not [e for e in errs if "401" not in e and "400" not in e], errs)
    await ctx.close()
    # ---------- normales Konto ----------
    S=Server("k1"); ctx,p,errs=await seite(br,S)
    check("Kein Admin: Kollegium ausgeblendet", await p.is_hidden("#kollegiumKnopf") and await p.is_visible("#passwortKnopf"))
    tq=letzte(S,"GET","/api/collections/texte/records")[0][2]
    check("Kein Admin: Filter auf eigenes Konto", tq.get("filter")==['besitzer = "k1"'], tq)
    check("Kein Admin: keine Kontenliste geladen", not letzte(S,"GET","/api/collections/users/records"))
    check("Kein Admin: keine Konsolenfehler", not errs, errs)
    await ctx.close(); await br.close()
asyncio.run(main())
print("BESTANDEN:",len(ok)); [print(" ✓",x) for x in ok]; print("FEHLGESCHLAGEN:",len(fail)); [print(" ✗",x) for x in fail]

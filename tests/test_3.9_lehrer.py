# Browser-Test Lückentext 3.9 – Lehrerseite: Texte für die Schule freigeben, „Freigegebene Texte“, als eigenen Text kopieren
# Der Server wird nachgebildet (keine Anmeldung, keine Änderung an der echten Datenbank).
# Die Regeln selbst prüft test_3.8_freigabe_regeln.py gegen den echten Server.
# Ablauf: im Repo-Ordner python3 -m http.server 8000, dann python3 test_3.9_lehrer.py
import asyncio, json, re, copy
from urllib.parse import urlparse, parse_qs
from playwright.async_api import async_playwright

ok=[];fail=[]
def check(name,cond,info=""): (ok if cond else fail).append(name+("" if cond else " – "+str(info)[:300]))
IMPORT="Titel: {t}\nLösungswort: TESTEN\nText:\nEin [Test].\nFüllwörter:\nA; B; C; D"
def text(i,b,k,t,fs=False): return {"id":i,"besitzer":b,"schule":"s1","kennung":k,"titel":t,"fach":"BWL","klasse":"HB5a","thema":"Thema "+t,"schwierigkeit":"mittel","luecken":8,"woerter":170,"importtext":IMPORT.format(t=t),"freigabe_schule":fs,"freigabe_alle":False,"updated":"2026-12-10 10:00:00Z"}
START=[text("t1","adm","bwl-01","Eigener Text"),text("t2","k1","bwl-01","Kaufvertrag",True),text("t3","k1","geheim","Nicht freigegeben"),text("t4","k1","rw-05","Bilanz",True)]
ICH={"id":"adm","name":"Henning Schmidt","email":"h@schule.de","admin":True,"schule":"s1"}

class Server:
    def __init__(self):
        self.texte=copy.deepcopy(START); self.log=[]; self.patch_fehler=False; self.n=0; self.meldungen=[]
    def liste(self,f):
        m=re.fullmatch(r'besitzer = "(\w+)"',f)
        if m: return [t for t in self.texte if t["besitzer"]==m.group(1)]
        m=re.fullmatch(r'besitzer != "(\w+)" && \(freigabe_schule = true \|\| freigabe_alle = true\)',f)
        if m: return [t for t in self.texte if t["besitzer"]!=m.group(1) and (t["freigabe_schule"] or t["freigabe_alle"])]
        return None
    async def handle(self, route):
        r=route.request; url=urlparse(r.url); q=parse_qs(url.query); path=url.path; m=r.method
        body=json.loads(r.post_data) if r.post_data else None
        self.log.append((m,path,q,body))
        if path=="/api/collections/meldungen/records" and m=="POST":   # Fehlerprotokoll (protokoll.js, ab 3.11)
            self.meldungen.append(body); return await route.fulfill(json=dict(body,id="m%d"%len(self.meldungen)))
        if path=="/api/collections/faecher/records" and m=="GET": return await route.fulfill(json={"page":1,"totalPages":1,"items":[]})   # Fächerliste (ab 3.13)
        if path.endswith("/auth-refresh"): return await route.fulfill(json={"token":"tok0","record":ICH})
        if path=="/api/collections/texte/records" and m=="GET":
            items=self.liste(q.get("filter",[""])[0])
            if items is None: return await route.fulfill(status=400,json={"message":"Filter unbekannt"})
            return await route.fulfill(json={"page":1,"totalPages":1,"items":items})
        if path=="/api/collections/texte/records" and m=="POST":
            if any(t["besitzer"]==body["besitzer"] and t["kennung"]==body["kennung"] for t in self.texte):
                return await route.fulfill(status=400,json={"message":"x","data":{"kennung":{"code":"validation_not_unique","message":"Value must be unique."}}})
            self.n+=1; neu=dict(body,id="neu%d"%self.n,freigabe_schule=False,freigabe_alle=False,updated="2026-12-11 16:00:00Z")
            self.texte.append(neu); return await route.fulfill(json=neu)
        mm=re.fullmatch(r"/api/collections/texte/records/(\w+)",path)
        if mm:
            t=next((x for x in self.texte if x["id"]==mm.group(1)),None)
            if not t: return await route.fulfill(status=404,json={"message":"not found"})
            if m=="GET": return await route.fulfill(json=t)
            if m=="PATCH":
                if self.patch_fehler: return await route.fulfill(status=500,json={"message":"x"})
                t.update(body); return await route.fulfill(json=t)
        await route.fulfill(status=404,json={"message":"?"})

def zeilen(p,sel): return p.eval_on_selector_all(sel+" tr","e=>e.map(r=>r.innerText)")

async def main():
  async with async_playwright() as pw:
    br=await pw.chromium.launch(); ctx=await br.new_context(viewport={"width":1200,"height":900})
    S=Server()
    await ctx.add_init_script("sessionStorage.setItem('lueckentext-lehrer-sitzung', JSON.stringify({token:'tok0',record:%s}))" % json.dumps(ICH))
    await ctx.route("https://db.cloudteaching.de/api/**", S.handle)
    p=await ctx.new_page(); errs=[]
    p.on("pageerror", lambda e: errs.append(str(e))); p.on("console", lambda m: errs.append(m.text) if m.type=="error" else None)
    await p.goto("http://localhost:8000/lehrer.html"); await p.wait_for_selector("#freiliste tr td >> text=Kaufvertrag")
    check("Fußzeile mit Version 3.x", re.search(r"Version 3\.\d", await p.text_content("footer")) is not None)
    eigen=await zeilen(p,"#textliste"); frei=await zeilen(p,"#freiliste")
    check("Meine Texte: nur eigener Text", len(eigen)==1 and "Eigener Text" in eigen[0], eigen)
    check("Freigegeben: nur freigegebene Texte anderer", len(frei)==2 and any("Kaufvertrag" in z for z in frei) and any("Bilanz" in z for z in frei) and not any("Nicht freigegeben" in z for z in frei), frei)
    fq=[x[2].get("filter",[""])[0] for x in S.log if x[0]=="GET" and x[1]=="/api/collections/texte/records"]
    check("Freigegeben: Filter ohne eigene Texte", 'besitzer != "adm" && (freigabe_schule = true || freigabe_alle = true)' in fq, fq)
    check("Freigegeben: Klasse angezeigt, keine Kennung", "HB5a" in frei[0] and "bwl-01" not in " ".join(frei), frei)
    check("Freigegeben: kein Bearbeiten/Löschen/QR", await p.locator("#freiliste button", has_text="Löschen").count()==0 and await p.locator("#freiliste button", has_text="QR").count()==0 and await p.locator("#freiliste button", has_text="Bearbeiten").count()==0)
    # ab 3.14: Vorschau als Ebene mit „Vorschau schließen“
    await p.locator("#freiliste tr", has_text="Kaufvertrag").get_by_role("button",name="Vorschau").click()
    src=await p.get_attribute(".vorschauEbene iframe","src"); kopf=await p.text_content(".vorschauKopf b")
    check("Freigegeben: Vorschau als Übung in der Seite", src=="./?text=t2&n=1", src)   # seit 3.18 ohne index.html
    check("Vorschau: Kopfzeile Fach - Kennung - Titel", kopf=="Vorschau: BWL - bwl-01 - Kaufvertrag", kopf)
    await p.click(".vorschauKopf button")
    check("Vorschau schließen: zurück zur Übersicht", await p.locator(".vorschauEbene").count()==0 and await p.is_visible("#bereichTexte"))
    # Freigabe setzen
    box=p.locator("#textliste tr", has_text="Eigener Text").locator("input[type=checkbox]")
    check("Kästchen „Schule“ zunächst aus", not await box.is_checked())
    await box.check(); await asyncio.sleep(0.3)
    pa=[x for x in S.log if x[0]=="PATCH"][-1]
    check("Freigeben: PATCH nur freigabe_schule = true", pa[1].endswith("/t1") and pa[3]=={"freigabe_schule":True}, pa)
    check("Freigeben: Meldung", "jetzt für Ihre Schule freigegeben" in await p.text_content("#textmeldung"))
    S.patch_fehler=True; await box.uncheck(); await asyncio.sleep(0.4)
    check("Fehlerprotokoll (3.11): Serverfehler 500 beim Freigeben gespeichert", any(x.get("statuscode")==500 and x["aktion"]=="textmeldung" for x in S.meldungen), S.meldungen)
    check("Freigabe zurücknehmen bei Serverfehler: Kästchen springt zurück, Fehlermeldung", await box.is_checked() and "nicht geändert" in await p.text_content("#textmeldung"), await p.text_content("#textmeldung"))
    S.patch_fehler=False; await box.uncheck(); await asyncio.sleep(0.3)
    check("Freigabe zurücknehmen: Hinweis auf bestehende Kopien", (not await box.is_checked()) and "Kopien bleiben bestehen" in await p.text_content("#textmeldung"))
    # Kopieren: Kennung belegt → -kopie
    await p.locator("#freiliste tr", has_text="Kaufvertrag").get_by_role("button",name="Als eigenen Text kopieren").click()
    await p.wait_for_selector("#textliste >> text=bwl-01-kopie")
    po=[x for x in S.log if x[0]=="POST"][-1][3]
    check("Kopie: Kennung bwl-01-kopie (eigene bwl-01 belegt)", po["kennung"]=="bwl-01-kopie", po)
    check("Kopie: Besitzer und Schule eigene", po["besitzer"]=="adm" and po["schule"]=="s1", po)
    check("Kopie: Inhalt und Angaben übernommen", all(po[k]==START[1][k] for k in ("titel","fach","klasse","thema","schwierigkeit","luecken","woerter","importtext")), po)
    check("Kopie: keine Freigabe-Felder gesendet", "freigabe_schule" not in po and "freigabe_alle" not in po, po)
    check("Kopie: Meldung mit Kennung", "bwl-01-kopie" in await p.text_content("#freimeldung"), await p.text_content("#freimeldung"))
    check("Kopie erscheint unter Meine Texte", len(await zeilen(p,"#textliste"))==2)
    # Kennung frei → unverändert; zweite Kopie → -kopie2
    await p.locator("#freiliste tr", has_text="Bilanz").get_by_role("button",name="Als eigenen Text kopieren").click()
    await p.wait_for_selector("#textliste >> text=rw-05"); await asyncio.sleep(0.3)
    check("Kopie: freie Kennung unverändert (rw-05)", [x for x in S.log if x[0]=="POST"][-1][3]["kennung"]=="rw-05")
    await p.locator("#freiliste tr", has_text="Kaufvertrag").get_by_role("button",name="Als eigenen Text kopieren").click()
    await p.wait_for_selector("#textliste >> text=bwl-01-kopie2"); await asyncio.sleep(0.3)
    check("Zweite Kopie: bwl-01-kopie2", [x for x in S.log if x[0]=="POST"][-1][3]["kennung"]=="bwl-01-kopie2")
    check("Original unverändert", S.texte[1]["besitzer"]=="k1" and S.texte[1]["kennung"]=="bwl-01")
    # Suche wirkt auf beide Listen
    await p.fill("#suche","bilanz"); await asyncio.sleep(0.2)
    e=await zeilen(p,"#textliste"); f=await zeilen(p,"#freiliste")
    check("Suche: beide Listen gefiltert", len(f)==1 and "Bilanz" in f[0] and len(e)==1 and "rw-05" in e[0], (e,f))
    await p.fill("#suche","")
    # Original inzwischen gelöscht
    S.texte=[t for t in S.texte if t["id"]!="t4"]
    await p.locator("#freiliste tr", has_text="Bilanz").get_by_role("button",name="Als eigenen Text kopieren").click(); await asyncio.sleep(0.4)
    check("Kopie eines gelöschten Originals: Meldung", "inzwischen gelöscht" in await p.text_content("#freimeldung"), await p.text_content("#freimeldung"))
    check("Kopieren-Knopf danach wieder aktiv", await p.locator("#freiliste tr", has_text="Bilanz").get_by_role("button",name="Als eigenen Text kopieren").is_enabled())
    # Löschen-Bestätigung (Spaltenzahl 7) weiter funktionsfähig
    await p.locator("#textliste tr", has_text="Eigener Text").get_by_role("button",name="Weitere Aktionen").click()
    await p.click(".menue >> text=Löschen")
    cs=await p.eval_on_selector("#textliste tr.warnung td","e=>e.colSpan")
    check("Bestätigungszeile über alle 7 Spalten", cs==7, cs)
    check("keine Konsolenfehler", not [x for x in errs if "500" not in x and "404" not in x], errs)
    await br.close()
asyncio.run(main())
print("BESTANDEN:",len(ok)); [print(" ✓",x) for x in ok]; print("FEHLGESCHLAGEN:",len(fail)); [print(" ✗",x) for x in fail]

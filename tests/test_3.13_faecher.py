# Browser-Test Lückentext 3.13 – Fächerliste: Filter, Auswahl in „Neuer Text“, neues Fach, Kopie, Bereich „Fächer“
# Der Server wird nachgebildet (keine Anmeldung, keine Änderung an der echten Datenbank).
# Regeln und Hook prüft test_3.12_faecher_regeln.py gegen den echten Server.
# Ablauf: im Repo-Ordner python3 -m http.server 8000, dann python3 test_3.13_faecher.py
import asyncio, json, re, copy
from urllib.parse import urlparse, parse_qs
from playwright.async_api import async_playwright

ok=[];fail=[]
def check(name,cond,info=""): (ok if cond else fail).append(name+("" if cond else " – "+str(info)[:300]))
WOERTER=["Kaufvertrag","Angebot","Annahme","Willenserklärung","Antrag","Lieferung","Zahlung","Mangel","Rüge","Frist","Vertrag","Recht"]
def importtext():
    satz=" ".join("Im Kaufrecht spielt der Begriff [%s] eine wichtige Rolle für alle Beteiligten im Alltag." % w for w in WOERTER)
    return "Titel: Fachtest\nLösungswort: HANDEL\nText:\n"+satz+" "+" ".join(["Weitere Erläuterungen folgen im Unterricht."]*8)+"\nFüllwörter:\nSkonto; Rabatt; Bonus; Prokura; Mahnung; Kredit"
def text(i,b,fid,fach,titel,fs=False): return {"id":i,"besitzer":b,"schule":"s1","kennung":i+"-k","titel":titel,"fach":fach,"fach_id":fid,"klasse":"HB5a","thema":"","schwierigkeit":"mittel","luecken":12,"woerter":250,"importtext":importtext(),"freigabe_schule":fs,"freigabe_alle":False,"updated":"2026-12-10 10:00:00Z"}
def START_F(): return [{"id":"f1","name":"BWL","schule":"s1"},{"id":"f2","name":"Rechnungswesen","schule":"s1"},{"id":"f3","name":"Rechnugswesen","schule":"s1"}]
def START_T(): return [text("t1","adm","f1","BWL","Text BWL"),text("t2","adm","","Deutsch","Text Deutsch"),text("t3","adm","f3","Rechnugswesen","Text RW-Tippfehler"),text("t4","k1","f2","Rechnungswesen","Text RW Kollegin",True)]

class Server:
    def __init__(self, ich):
        self.ich=ich; self.faecher=START_F(); self.texte=START_T(); self.log=[]; self.n=0
    def sortiert(self): return sorted(self.faecher,key=lambda f:f["name"].lower())
    async def handle(self, route):
        r=route.request; url=urlparse(r.url); q=parse_qs(url.query); path=url.path; m=r.method
        body=json.loads(r.post_data) if r.post_data else None
        self.log.append((m,path,q,body))
        if path.endswith("/auth-refresh"): return await route.fulfill(json={"token":"tok0","record":self.ich})
        if path=="/api/collections/meldungen/records": return await route.fulfill(json={"id":"m"})
        if path=="/api/collections/faecher/records" and m=="GET": return await route.fulfill(json={"page":1,"totalPages":1,"items":self.sortiert()})
        if path=="/api/collections/faecher/records" and m=="POST":
            if any(f["name"].lower()==body["name"].lower() for f in self.faecher): return await route.fulfill(status=400,json={"message":"x","data":{"name":{"code":"validation_not_unique"}}})
            self.n+=1; f={"id":"fn%d"%self.n,"name":body["name"],"schule":body["schule"]}; self.faecher.append(f); return await route.fulfill(json=f)
        mm=re.fullmatch(r"/api/collections/faecher/records/(\w+)",path)
        if mm:
            f=next(x for x in self.faecher if x["id"]==mm.group(1))
            if m=="PATCH": f.update(body); return await route.fulfill(json=f)
            if m=="DELETE":
                if any(t["fach_id"]==f["id"] for t in self.texte): return await route.fulfill(status=400,json={"message":"Das Fach hat noch Texte.","data":{}})
                self.faecher.remove(f); return await route.fulfill(status=204,body="")
        if path=="/api/lueckentext/faecher/zusammenlegen":
            von,nach=body["von"],body["nach"]; name=next(f["name"] for f in self.faecher if f["id"]==nach); n=0
            for t in self.texte:
                if t["fach_id"]==von: t["fach_id"]=nach; t["fach"]=name; n+=1
            self.faecher=[f for f in self.faecher if f["id"]!=von]; return await route.fulfill(json={"texte":n})
        if path=="/api/lueckentext/faecher/uebernehmen":
            neu=zu=0
            for t in self.texte:
                if t["fach_id"] or not t["fach"].strip(): continue
                f=next((f for f in self.faecher if f["name"].lower()==t["fach"].strip().lower()),None)
                if not f: self.n+=1; f={"id":"fn%d"%self.n,"name":t["fach"].strip(),"schule":"s1"}; self.faecher.append(f); neu+=1
                t["fach_id"]=f["id"]; zu+=1
            return await route.fulfill(json={"neu":neu,"zugeordnet":zu})
        if path=="/api/collections/texte/records" and m=="GET":
            f=q.get("filter",[""])[0]
            mo=re.fullmatch(r'besitzer = "(\w+)"',f); mf=re.fullmatch(r'besitzer != "(\w+)" && \(freigabe_schule = true \|\| freigabe_alle = true\)',f)
            if mo: items=[t for t in self.texte if t["besitzer"]==mo.group(1)]
            elif mf: items=[t for t in self.texte if t["besitzer"]!=mf.group(1) and t["freigabe_schule"]]
            else: items=self.texte   # Admin: alle Texte der Schule
            return await route.fulfill(json={"page":1,"totalPages":1,"items":items})
        if path=="/api/collections/texte/records" and m=="POST":
            self.n+=1; t=dict(body,id="tn%d"%self.n,updated="2026-12-11 17:00:00Z",freigabe_schule=False,freigabe_alle=False); self.texte.append(t); return await route.fulfill(json=t)
        mm=re.fullmatch(r"/api/collections/texte/records/(\w+)",path)
        if mm and m=="GET":
            t=next((x for x in self.texte if x["id"]==mm.group(1)),None)
            return await route.fulfill(json=t) if t else await route.fulfill(status=404,json={"message":"x"})
        await route.fulfill(status=404,json={"message":"?"})

ADMIN={"id":"adm","name":"Henning Schmidt","email":"h@schule.de","admin":True,"schule":"s1"}
KOLL={"id":"k1","name":"Kollegin Eins","email":"k1@schule.de","admin":False,"schule":"s1"}
async def seite(br,S):
    ctx=await br.new_context(viewport={"width":1200,"height":900})
    await ctx.add_init_script("if(!sessionStorage.getItem('lueckentext-lehrer-sitzung'))sessionStorage.setItem('lueckentext-lehrer-sitzung', JSON.stringify({token:'tok0',record:%s}))" % json.dumps(S.ich))
    await ctx.route("https://db.cloudteaching.de/api/**", S.handle)
    p=await ctx.new_page(); errs=[]
    p.on("pageerror", lambda e: errs.append(str(e)))
    await p.goto("http://localhost:8000/lehrer.html"); await p.wait_for_selector("#textliste >> text=Text BWL"); await asyncio.sleep(0.4)
    return ctx,p,errs
def zeilen(p,sel): return p.eval_on_selector_all(sel+" tr","e=>e.map(r=>r.innerText)")
async def fachzeile(p,name):
    i=await p.eval_on_selector_all("#faecherListe tr","(rs,n)=>rs.findIndex(r=>{const e=r.querySelector('input.fachname');return e&&e.value===n})",name)
    return p.locator("#faecherListe tr").nth(i)
def letzte(S,m,pfad): return [x for x in S.log if x[0]==m and x[1]==pfad]

async def main():
  async with async_playwright() as pw:
    br=await pw.chromium.launch()
    S=Server(ADMIN); ctx,p,errs=await seite(br,S)
    e=await zeilen(p,"#textliste")
    check("Meine Texte: Fachname aus Liste bzw. eingetippt", any("Text BWL" in z and "BWL" in z for z in e) and any("Text Deutsch" in z and "Deutsch" in z for z in e), e)
    opts=await p.eval_on_selector_all("#fachFilter option","e=>e.map(o=>o.textContent)")
    check("Filter: Alle, Fächer der Liste, ohne Fach", opts[0]=="Alle Fächer" and "BWL" in opts and opts[-1].startswith("ohne Fach"), opts)
    await p.select_option("#fachFilter","f1")
    e=await zeilen(p,"#textliste"); f=await zeilen(p,"#freiliste")
    check("Filter BWL: nur Text BWL; freigegebene Liste ohne Treffer", len(e)==1 and "Text BWL" in e[0] and "passt zu Suche bzw. Fach" in f[0], (e,f))
    await p.select_option("#fachFilter","f2")
    f=await zeilen(p,"#freiliste")
    check("Filter Rechnungswesen wirkt auch auf freigegebene Texte", len(f)==1 and "Text RW Kollegin" in f[0], f)
    await p.select_option("#fachFilter","ohne")
    e=await zeilen(p,"#textliste")
    check("Filter „ohne Fach“: nur eingetippte Fächer", len(e)==1 and "Text Deutsch" in e[0], e)
    await p.reload(); await p.wait_for_selector("#textliste tr td"); await asyncio.sleep(0.4)
    check("Filter bleibt nach Neuladen erhalten", await p.input_value("#fachFilter")=="ohne")
    await p.select_option("#fachFilter","")
    # Neuer Text
    await p.click("#neuerText")
    nf=await p.eval_on_selector_all("#nFach option","e=>e.map(o=>o.value)")
    check("Neuer Text: Auswahl mit Platzhalter, Fächern und „neues Fach“", nf[0]=="" and "f1" in nf and nf[-1]=="__neu", nf)
    await p.select_option("#nFach","f1")
    check("KI-Vorlage enthält gewähltes Fach", "Fach: BWL" in await p.input_value("#nVorlage"))
    await p.select_option("#nFach","__neu"); await p.fill("#nFachNeu"," bwl "); await p.click("#fachNeuKnopf"); await asyncio.sleep(0.3)
    check("Neues Fach mit vorhandener Schreibweise: vorhandenes genommen, nichts angelegt", not letzte(S,"POST","/api/collections/faecher/records") and await p.input_value("#nFach")=="f1" and "gibt es schon" in await p.text_content("#fachMeldung"))
    await p.select_option("#nFach","__neu"); await p.fill("#nFachNeu","Politik"); await p.click("#fachNeuKnopf"); await asyncio.sleep(0.4)
    po=letzte(S,"POST","/api/collections/faecher/records")
    check("Neues Fach angelegt (Schule aus dem Konto) und ausgewählt", len(po)==1 and po[0][3]=={"name":"Politik","schule":"s1"} and (await p.eval_on_selector("#nFach","s=>s.options[s.selectedIndex].text"))=="Politik", po)
    # Speichern ohne Fach → Hinweis, mit Fach → fach_id
    await p.fill("#nImport", importtext()); await p.click("#pruefen"); await asyncio.sleep(0.3)
    await p.fill("#nKennung","fachtest"); await p.select_option("#nFach","")
    await p.click("#speichern"); await asyncio.sleep(0.3)
    check("Speichern ohne Fach abgelehnt (Liste vorhanden)", "Fach wählen" in await p.text_content("#speichermeldung") and not letzte(S,"POST","/api/collections/texte/records"), await p.text_content("#speichermeldung"))
    await p.select_option("#nFach","f2"); await p.click("#speichern"); await asyncio.sleep(0.4)
    pt=letzte(S,"POST","/api/collections/texte/records")
    check("Speichern mit Fach: fach_id und Name", len(pt)==1 and pt[0][3]["fach_id"]=="f2" and pt[0][3]["fach"]=="Rechnungswesen", pt)
    await p.click("#zurueckUnten"); await asyncio.sleep(0.3)
    # Bearbeiten eines Textes mit nur eingetipptem Fach
    await p.locator("#textliste tr", has_text="Text Deutsch").get_by_role("button",name="Bearbeiten").click(); await asyncio.sleep(0.4)
    check("Bearbeiten: eingetipptes Fach ohne Liste → Hinweis, keine Auswahl", await p.input_value("#nFach")=="" and "Bisher eingetragen: „Deutsch“" in await p.text_content("#fachMeldung"))
    await p.click("#zurueck")
    # Kopie mit Fach
    await p.locator("#freiliste tr", has_text="Text RW Kollegin").get_by_role("button",name="Als eigenen Text kopieren").click(); await asyncio.sleep(0.4)
    pt=letzte(S,"POST","/api/collections/texte/records")[-1][3]
    check("Kopie übernimmt Fach aus der eigenen Liste", pt["fach_id"]=="f2" and pt["fach"]=="Rechnungswesen", pt)
    # Bereich Fächer
    await p.click("#faecherKnopf"); await p.wait_for_selector("#faecherListe tr:nth-child(3)")
    z=await zeilen(p,"#faecherListe")
    check("Fächer: Liste mit Anzahl Texten", len(z)==4, z)
    check("Fächer: Hinweis auf Texte ohne Fach", "1 Text hat noch kein Fach" in await p.text_content("#faecherOhne"), await p.text_content("#faecherOhne"))
    zeile_pol=await fachzeile(p,"Politik")
    check("Löschen nur ohne Texte möglich", await p.locator("#faecherListe tr").nth(0).get_by_role("button",name="Löschen").is_disabled() and await zeile_pol.get_by_role("button",name="Löschen").is_enabled())
    # Umbenennen auf vorhandenen Namen → Hinweis, kein PATCH
    tipp=await fachzeile(p,"Rechnugswesen")
    await tipp.locator("input.fachname").fill("rechnungswesen"); await tipp.get_by_role("button",name="Umbenennen").click(); await asyncio.sleep(0.2)
    check("Umbenennen auf vorhandenen Namen: Hinweis auf Zusammenlegen", "Zusammenlegen" in await p.text_content("#faecherMeldung") and not letzte(S,"PATCH","/api/collections/faecher/records/f3"))
    await zeile_pol.locator("input.fachname").fill("Politik  und Gesellschaft "); await zeile_pol.get_by_role("button",name="Umbenennen").click(); await asyncio.sleep(0.4)
    pa=[x for x in S.log if x[0]=="PATCH" and "/faecher/records/" in x[1]]
    check("Umbenennen: PATCH mit vereinheitlichtem Namen", pa and pa[-1][3]=={"name":"Politik und Gesellschaft"}, pa)
    # Zusammenlegen Tippfehler → Rechnungswesen
    tipp=await fachzeile(p,"Rechnugswesen")
    await tipp.locator("select").select_option("f2"); await tipp.get_by_role("button",name="Zusammenlegen").click()
    w=await p.text_content("#faecherListe tr.warnung")
    check("Zusammenlegen: Bestätigung nennt Ziel und Löschen", "„Rechnugswesen“ mit „Rechnungswesen“" in w and "gelöscht" in w, w)
    await p.click("#faecherListe tr.warnung >> button.primaer"); await asyncio.sleep(0.6)
    zl=letzte(S,"POST","/api/lueckentext/faecher/zusammenlegen")
    check("Zusammenlegen: Route mit von/nach", zl and zl[-1][3]=={"von":"f3","nach":"f2"}, zl)
    check("Zusammenlegen: Fach verschwunden, Meldung", "Rechnugswesen" not in " ".join(await p.eval_on_selector_all("#faecherListe input.fachname","e=>e.map(i=>i.value)")) and "Zusammengelegt" in await p.text_content("#faecherMeldung"))
    # Löschen eines Fachs ohne Texte
    zeile_pol=await fachzeile(p,"Politik und Gesellschaft")
    await zeile_pol.get_by_role("button",name="Löschen").click(); await p.click("#faecherListe tr.warnung >> button.primaer"); await asyncio.sleep(0.5)
    check("Löschen eines Fachs ohne Texte", bool([x for x in S.log if x[0]=="DELETE" and "/faecher/records/" in x[1]]) and not any(f["name"].startswith("Politik") for f in S.faecher))
    # Übernehmen
    await p.click("#faecherUebernehmen"); await asyncio.sleep(0.6)
    check("Übernehmen: Meldung mit Anzahl", "1 Fach angelegt, 1 Texte zugeordnet" in await p.text_content("#faecherMeldung"), await p.text_content("#faecherMeldung"))
    check("Übernehmen: neues Fach in der Liste, Hinweis weg", "Deutsch" in await p.eval_on_selector_all("#faecherListe input.fachname","e=>e.map(i=>i.value)") and (await p.text_content("#faecherOhne"))=="")
    # Neues Fach im Bereich
    await p.fill("#faecherNeu","Englisch"); await p.click("#faecherNeuKnopf"); await asyncio.sleep(0.4)
    check("Fach hinzufügen im Bereich", "Englisch" in await p.eval_on_selector_all("#faecherListe input.fachname","e=>e.map(i=>i.value)"))
    await p.click("#faecherZurueck"); await asyncio.sleep(0.3)
    opts=await p.eval_on_selector_all("#fachFilter option","e=>e.map(o=>o.textContent)")
    check("Filter nach Änderungen aktualisiert", "Englisch" in opts and "Rechnugswesen" not in opts, opts)
    check("Admin: keine Programmfehler", not errs, errs)
    await ctx.close()
    # ---------- Lehrkraft ohne Adminrecht ----------
    S=Server(KOLL); S.texte.append(text("tk","k1","f1","BWL","Text BWL")) 
    ctx,p,errs=await seite(br,S)
    check("Kein Admin: Bereich Fächer ausgeblendet", await p.is_hidden("#faecherKnopf"))
    await p.click("#neuerText"); await p.select_option("#nFach","__neu"); await p.fill("#nFachNeu","Sport"); await p.click("#fachNeuKnopf"); await asyncio.sleep(0.4)
    check("Kein Admin: darf neues Fach anlegen", bool(letzte(S,"POST","/api/collections/faecher/records")) and (await p.eval_on_selector("#nFach","s=>s.options[s.selectedIndex].text"))=="Sport")
    check("Kein Admin: keine Programmfehler", not errs, errs)
    await ctx.close(); await br.close()
asyncio.run(main())
print("BESTANDEN:",len(ok)); [print(" ✓",x) for x in ok]; print("FEHLGESCHLAGEN:",len(fail)); [print(" ✗",x) for x in fail]

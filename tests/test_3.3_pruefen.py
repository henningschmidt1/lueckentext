# Browser-Test Lückentext 3.3 – gemeinsames Prüfen, Lösungswort, 3. Fehlversuch, Neu starten
# Voraussetzung: Hook lueckentext_gruppen.pb.js auf dem Server; Playwright (siehe test_3.2_gruppe.py)
# Ablauf: im Repo-Ordner python3 -m http.server 8000 starten, dann: python3 test_3.3_pruefen.py
# Nutzt den Testtext bwl-v3-test (ID bdlhiad6mcnyzz2), Gruppe 33, n = 2. Am Ende ist die Gruppe leer (Neu starten).
import asyncio, json, re, urllib.request, urllib.parse
from playwright.async_api import async_playwright
T="bdlhiad6mcnyzz2"; SERVER="https://db.cloudteaching.de"
U="http://localhost:8000/gruppe.html?text="+T+"&n=2&g=33&rolle="
ok=[];fail=[]
def check(name,cond,info=""): (ok if cond else fail).append(name+("" if cond else " – "+str(info)))
def get(pfad): return json.load(urllib.request.urlopen(SERVER+pfad, timeout=10))
LOES=re.findall(r"\[([^\]]+)\]", get("/api/collections/texte/records/"+T+"?fields=importtext")["importtext"])
def gruppe(): return get("/api/collections/gruppen/records?text="+T+"&filter="+urllib.parse.quote("(n=2 && nummer=33)"))["items"][0]
async def setze(p,i,w):
    await p.locator(f'#woerter button:text-is("{w}")').click(); await p.locator(".luecke").nth(i).click()
    await p.wait_for_function(f"document.querySelectorAll('.luecke')[{i}].classList.contains('voll')",timeout=8000)
async def raus(p,i):
    await p.locator(".luecke").nth(i).click()
    await p.wait_for_function(f"!document.querySelectorAll('.luecke')[{i}].classList.contains('voll')",timeout=8000)
async def fuellen(A,B,tausch):
    for i,w in enumerate(LOES):
        if i%2==1: await setze(B,i,w)
    eigene=[i for i in range(len(LOES)) if i%2==0]
    for i in eigene:
        w=LOES[i]
        if tausch and i==0: w=LOES[2]
        elif tausch and i==2: w=LOES[0]
        await setze(A,i,w)
async def warte_text(p,sel,teil): await p.wait_for_function(f"(document.querySelector('{sel}').textContent||'').includes({json.dumps(teil)})",timeout=10000)
async def rot(p): return await p.eval_on_selector_all(".luecke.falsch","els=>els.map(e=>[...document.querySelectorAll('.luecke')].indexOf(e))")
async def main():
  async with async_playwright() as pw:
    br=await pw.chromium.launch(); errs=[]
    A=await (await br.new_context(viewport={"width":390,"height":800})).new_page(); B=await (await br.new_context(viewport={"width":390,"height":800})).new_page()
    for n,p in (("A",A),("B",B)):
        p.on("dialog", lambda d: asyncio.ensure_future(d.accept()))
        p.on("pageerror", lambda e,n=n: errs.append(n+": pageerror "+str(e)))
        p.on("response", lambda r,n=n: errs.append(n+": HTTP "+str(r.status)+" "+r.request.method+" "+r.url[:110]) if r.status>=400 else None)
    await A.goto(U+"A"); await B.goto(U+"B")
    await A.wait_for_selector(".wort:not([disabled])",timeout=15000); await B.wait_for_selector(".wort:not([disabled])",timeout=15000)
    check("Start: Gruppe leer und offen", (await A.text_content("#gruppenstand")).startswith("0 /") and gruppe()["status"]=="", await A.text_content("#gruppenstand"))
    await fuellen(A,B,True)
    await A.wait_for_function("document.getElementById('gruppenstand').textContent.startsWith('12 /')",timeout=8000)
    check("Prüfen aktiv bei 12/12", not await A.is_disabled("#pruefen") and not await B.is_disabled("#pruefen"))
    check("Beschriftung Prüfen (3)", (await A.text_content("#pruefen"))=="Prüfen (3)", await A.text_content("#pruefen"))
    await A.click("#pruefen")
    await warte_text(A,"#gruppenergebnis","2 Fehler"); await warte_text(B,"#gruppenergebnis","2 Fehler")
    check("1. Prüfung: 2 Fehler bei A und B, noch 2 Versuche", "Noch 2 Versuche" in (await B.text_content("#gruppenergebnis")), await B.text_content("#gruppenergebnis"))
    check("rot markiert: Lücken 0 und 2 (beide Geräte)", await rot(A)==[0,2] and await rot(B)==[0,2], (await rot(A), await rot(B)))
    # gleichzeitig prüfen → nur ein Versuch
    await asyncio.gather(A.click("#pruefen"), B.click("#pruefen")); await asyncio.sleep(2.5)
    g=gruppe(); check("gleichzeitig geprüft: nur 1 Versuch verbraucht", g["versuche"]==2 and g["status"]=="", (g["versuche"],g["status"]))
    check("Konflikt-Hinweis beim zweiten", "gerade von einem anderen Mitglied geprüft" in ((await A.text_content("#ergebnis"))+(await B.text_content("#ergebnis"))), "")
    # korrigieren
    await raus(A,0); await raus(A,2)
    check("rote Markierung weg nach Herausnehmen", await rot(B)==[], await rot(B))
    await setze(A,0,LOES[0]); await setze(A,2,LOES[2])
    await B.click("#pruefen")
    await warte_text(A,"#gruppenergebnis","Alles richtig"); await warte_text(B,"#gruppenergebnis","Alles richtig")
    check("gelöst: Lösungswort bei A und B", (await A.text_content("#gruppenergebnis .loesung"))==(await B.text_content("#gruppenergebnis .loesung")) and len(await A.text_content("#gruppenergebnis .loesung"))>=6, await A.text_content("#gruppenergebnis"))
    check("gelöst: Prüfen/Aufdecken weg, Neu starten sichtbar", await A.is_hidden("#pruefen") and await A.is_hidden("#aufdecken") and await A.is_visible("#neu"))
    check("gelöst: alle Wörter sichtbar (keine Sperre)", await B.locator(".luecke.gesperrt").count()==0)
    check("gelöst: Wortleiste gesperrt", await A.locator("#woerter .wort:not([disabled])").count()==0)
    check("Server: Status geloest", gruppe()["status"]=="geloest")
    await B.click("#neu")
    await A.wait_for_function("document.getElementById('gruppenstand').textContent.startsWith('0 /')",timeout=10000)
    check("Neu starten: bei A leer, Prüfen (3), Aufdecken wieder da", (await A.text_content("#pruefen"))=="Prüfen (3)" and await A.is_visible("#aufdecken") and (await A.text_content("#aufdecken"))=="Aufdecken", (await A.text_content("#pruefen"),await A.text_content("#aufdecken")))
    g=gruppe(); check("Server: nach Neustart offen, 0 Versuche", g["status"]=="" and g["versuche"]==0, g)
    # dreimal falsch
    await fuellen(A,B,True)
    for k in (1,2,3):
        await A.wait_for_function("!document.getElementById('pruefen').disabled",timeout=8000)
        await A.click("#pruefen"); await asyncio.sleep(1.5)
    await warte_text(B,"#gruppenergebnis","Versuche verbraucht")
    gest=await B.eval_on_selector_all(".luecke.loesungsanzeige","els=>els.map(e=>e.textContent)")
    check("3. Fehlversuch: Lösung gestrichelt bei B", gest==LOES, gest[:3])
    check("Server: Status aufgeloest, 3 Versuche", gruppe()["status"]=="aufgeloest" and gruppe()["versuche"]==3)
    await A.click("#neu")
    await B.wait_for_function("document.getElementById('gruppenstand').textContent.startsWith('0 /')",timeout=10000)
    leer=get("/api/collections/eingaben/records?gruppe="+gruppe()["id"])["totalItems"]
    check("aufgeräumt: keine Eingaben, Gruppe offen", leer==0 and gruppe()["status"]=="", leer)
    # erlaubt: 400 beim gleichzeitigen Anlegen der Gruppe (erster Lauf einer neuen Gruppe)
    unerwartet=[e for e in errs if not ("HTTP 409" in e or ("HTTP 400" in e and "/gruppen/records" in e))]
    check("nur die erwartete 409 beim gleichzeitigen Prüfen", len([e for e in errs if "HTTP 409" in e])==1 and not unerwartet, errs)
    await br.close()
asyncio.run(main())
print("BESTANDEN:",len(ok)); [print(" ✓",x) for x in ok]; print("FEHLGESCHLAGEN:",len(fail)); [print(" ✗",x) for x in fail]

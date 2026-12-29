# Browser-Test Lückentext 3.2 – gruppe.html mit zwei Geräten (Rolle A und B) gegen den echten Server
# Voraussetzung (einmalig auf dem Mac): python3 -m pip install playwright && python3 -m playwright install chromium
# Ablauf: im Repo-Ordner python3 -m http.server 8000 starten, dann in einem zweiten Terminal:
#   python3 "test_3.2_gruppe.py"
# Nutzt den Testtext bwl-v3-test (ID bdlhiad6mcnyzz2), Gruppe 34, n = 2. Am Ende nimmt jede Rolle ihre Wörter wieder heraus.
# Erwartet: genau eine Ablehnung (400) beim Konflikttest – zwei Rollen setzen gleichzeitig in dieselbe Lücke.
import asyncio, sys, json
from playwright.async_api import async_playwright
U="http://localhost:8000/gruppe.html?text=bdlhiad6mcnyzz2&n=2&g=34&rolle="
ok=[];fail=[]
def check(name,cond,info=""):
    (ok if cond else fail).append(name+("" if cond else " – "+str(info)))
async def gaps(p): return await p.eval_on_selector_all(".luecke","els=>els.map(e=>e.className.replace('luecke','').trim()+'|'+e.textContent.trim())")
async def main():
  async with async_playwright() as pw:
    br=await pw.chromium.launch()
    ca=await br.new_context(viewport={"width":390,"height":800}); cb=await br.new_context(viewport={"width":390,"height":800})
    A=await ca.new_page(); B=await cb.new_page()
    errs=[]
    for n,p in (("A",A),("B",B)):
        p.on("console", lambda m,n=n: errs.append(n+": "+m.type+" "+m.text) if m.type in("error","warning") else None)
        p.on("pageerror", lambda e,n=n: errs.append(n+": pageerror "+str(e)))
        p.on("response", lambda r,n=n: errs.append(n+": HTTP "+str(r.status)+" "+r.request.method+" "+r.url[:140]) if r.status>=400 else None)
    await A.goto(U+"A"); await B.goto(U+"B")
    await A.wait_for_selector(".wort:not([disabled])",timeout=15000); await B.wait_for_selector(".wort:not([disabled])",timeout=15000)
    check("Kopfzeile", (await A.text_content("#rollenname"))=="Gruppe 34 · Rolle A", await A.text_content("#rollenname"))
    n=len(await gaps(A)); check("Lücken leer zu Beginn", all(g.endswith("|") for g in await gaps(A)), await gaps(A))
    zt=await A.text_content("#zaehlertext"); print("Lücken",n,zt, await A.text_content("#gruppenstand"))
    # A: Wort, dann Lücke 0
    w=await A.locator(".wort").first.text_content()
    await A.locator(".wort").first.click(); await A.locator(".luecke").nth(0).click()
    await A.wait_for_function("document.querySelectorAll('.luecke')[0].classList.contains('voll')",timeout=8000)
    check("A sieht eigenes Wort", (await gaps(A))[0]=="voll|"+w, (await gaps(A))[0])
    await B.wait_for_function("document.querySelectorAll('.luecke')[0].classList.contains('gesperrt')",timeout=8000)
    check("B sieht gesperrt ohne Wort", (await gaps(B))[0]=="gesperrt r-A|A 🔒", (await gaps(B))[0])
    check("Gruppenzähler B 1", (await B.text_content("#gruppenstand")).startswith("1 /"), await B.text_content("#gruppenstand"))
    await B.locator(".luecke").nth(0).click()
    check("B: Hinweis belegt", "von Rolle A belegt" in (await B.text_content("#ergebnis")), await B.text_content("#ergebnis"))
    # A nimmt heraus
    await A.locator(".luecke").nth(0).click()
    await B.wait_for_function("!document.querySelectorAll('.luecke')[0].classList.contains('gesperrt')",timeout=8000)
    check("Herausnehmen kommt bei B an", (await gaps(B))[0]=="|", (await gaps(B))[0])
    # Gleichzeitig dieselbe Lücke 1: Lücke zuerst wählen, dann Wort
    await A.locator(".luecke").nth(1).click(); await B.locator(".luecke").nth(1).click()
    await asyncio.gather(A.locator(".wort").first.click(), B.locator(".wort").first.click())
    await asyncio.sleep(2.5)
    ga=(await gaps(A))[1]; gb=(await gaps(B))[1]
    hint=(await A.text_content("#ergebnis"))+(await B.text_content("#ergebnis"))
    check("Konflikt: genau einer gewinnt", (ga.startswith("voll") and gb.startswith("gesperrt")) or (gb.startswith("voll") and ga.startswith("gesperrt")), (ga,gb))
    check("Konflikt: Hinweis beim Verlierer", "gerade von einer anderen Rolle belegt" in hint, hint)
    # B setzt ein Wort in Lücke 3 (falls frei), A füllt eigene Wörter in Lücken ab 4
    await B.locator(".wort:not([disabled])").first.click(); await B.locator(".luecke").nth(3).click()
    await B.wait_for_function("document.querySelectorAll('.luecke')[3].classList.contains('voll')",timeout=8000)
    eigene=int((await A.text_content("#zaehlerstand")).split("/")[1])
    check("Aufdecken zunächst gesperrt", await A.is_disabled("#aufdecken"))
    k=4
    while int((await A.text_content("#zaehlerstand")).split("/")[0]) < eigene:
        await A.locator(".wort:not([disabled])").first.click(); await A.locator(".luecke").nth(k).click(); k+=1
        await A.wait_for_function(f"document.querySelectorAll('.luecke')[{k-1}].classList.contains('voll')",timeout=8000)
    check("Aufdecken aktiv", not await A.is_disabled("#aufdecken"))
    check("vor Aufdecken: B-Wort bei A gesperrt", (await gaps(A))[3].startswith("gesperrt"), (await gaps(A))[3])
    await A.click("#aufdecken")
    g3=(await gaps(A))[3]; check("nach Aufdecken: B-Wort sichtbar mit Marke", g3.startswith("fremd r-B|") and g3.endswith("B"), g3)
    # Neuladen A: Stand und Aufgedeckt bleiben
    await A.reload(); await A.wait_for_selector(".wort",timeout=15000); await A.wait_for_function("document.querySelectorAll('.luecke.voll').length>0",timeout=10000)
    check("nach Neuladen: aufgedeckt", (await A.text_content("#aufdecken"))=="Aufgedeckt")
    check("nach Neuladen: B-Wort sichtbar", (await gaps(A))[3].startswith("fremd"), (await gaps(A))[3])
    await A.screenshot(path="a.png", full_page=True); await B.screenshot(path="b.png", full_page=True)
    # Aufräumen: jeder nimmt eigene Wörter heraus
    for p in (A,B):
        while await p.locator(".luecke.voll").count():
            await p.locator(".luecke.voll").first.click(); await asyncio.sleep(0.7)
    await asyncio.sleep(1.5)
    check("aufgeräumt", (await A.text_content("#gruppenstand")).startswith("0 /") and (await B.text_content("#gruppenstand")).startswith("0 /"), (await A.text_content("#gruppenstand"),await B.text_content("#gruppenstand")))
    # erlaubt: 400 beim gleichzeitigen Anlegen der Gruppe (erster Lauf einer neuen Gruppe; danach wird sie gefunden)
    erwartet=[e for e in errs if "400" in e]
    rest=[e for e in errs if "400" not in e]
    check("nur die erwartete Ablehnung (400) aus dem Konflikttest", len([e for e in erwartet if "HTTP 400 POST" in e and "/eingaben/" in e])==1, erwartet)
    check("keine weiteren Konsolenfehler", not rest, rest)
    await br.close()
asyncio.run(main())
print("BESTANDEN:",len(ok)); [print(" ✓",x) for x in ok]; print("FEHLGESCHLAGEN:",len(fail)); [print(" ✗",x) for x in fail]

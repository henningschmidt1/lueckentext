# Browser-Test Lückentext 3.4 – Lehrerseite: QR-Codes je Gruppe, Links mit g, Echtzeit/ohne, Eingaben leeren
# Der Server wird nachgebildet (keine Anmeldung, keine Änderung an der echten Datenbank).
# Prüft außerdem, ob die QR-Codes der PDF (auch „35D“) mit einem QR-Decoder lesbar sind.
# Voraussetzung: Playwright; für das Auslesen der QR-Codes zusätzlich python3 -m pip install zxing-cpp pillow
# und pdftoppm (Mac: brew install poppler). Fehlt das, werden nur diese Prüfungen übersprungen.
# Ablauf: im Repo-Ordner python3 -m http.server 8000, dann python3 test_3.4_lehrer.py
import asyncio, json, base64, re, io
from playwright.async_api import async_playwright
import shutil
try:
    import zxingcpp
    from PIL import Image
    DECODER = shutil.which("pdftoppm") is not None
except ImportError:
    DECODER = False
T="bdlhiad6mcnyzz2"
ok=[];fail=[]
def check(name,cond,info=""): (ok if cond else fail).append(name+("" if cond else " – "+str(info)[:300]))
gruppen=[{"id":"aaaaaaaaaaaaaa1"},{"id":"aaaaaaaaaaaaaa2"}]; geloescht=[]
async def api(route):
    r=route.request; u=r.url
    if "/collections/faecher/records" in u: return await route.fulfill(json={"page":1,"totalPages":1,"items":[]})   # Fächerliste (ab 3.13)
    if "auth-refresh" in u: return await route.fulfill(json={"token":"x","record":{"id":"u1","name":"Henning Schmidt","email":"t@x"}})
    if "/collections/texte/records" in u: return await route.fulfill(json={"items":[{"id":T,"kennung":"bwl-v3-test","titel":"Testtext V3","fach":"BWL","luecken":12,"updated":"2026-12-04 10:00:00Z"}]})
    if "/collections/gruppen/records/" in u and r.method=="DELETE":
        gid=u.rsplit("/",1)[1]; geloescht.append(gid); gruppen[:]=[g for g in gruppen if g["id"]!=gid]; return await route.fulfill(status=204,body="")
    if "/collections/gruppen/records" in u:
        check("Gruppenliste mit Text-Parameter", "text="+T in u, u); return await route.fulfill(json={"items":list(gruppen)})
    await route.fulfill(status=404,json={"message":"?"})
async def pdf_holen(page):
    alt=await page.evaluate("(document.querySelector('#qrPdfMeldung a[download]')||{}).href||''")
    await page.click("#qrPdf")
    await page.wait_for_function("a=>{const l=document.querySelector('#qrPdfMeldung a[download]');return l&&l.href!==a}",arg=alt)
    url=await page.get_attribute("#qrPdfMeldung a[download]","href")
    b64=await page.evaluate("u=>fetch(u).then(r=>r.arrayBuffer()).then(b=>{let s='',a=new Uint8Array(b);for(let i=0;i<a.length;i++)s+=String.fromCharCode(a[i]);return btoa(s)})",url)
    return base64.b64decode(b64)
def qr_lesen(pdf, seite):
    import subprocess, tempfile, os
    d=tempfile.mkdtemp(); open(d+"/q.pdf","wb").write(pdf)
    subprocess.run(["pdftoppm","-f",str(seite+1),"-l",str(seite+1),"-r","200","-png",d+"/q.pdf",d+"/s"],check=True)
    img=Image.open(d+"/"+[f for f in os.listdir(d) if f.endswith(".png")][0])
    return sorted(r.text for r in zxingcpp.read_barcodes(img))
async def main():
  async with async_playwright() as pw:
    br=await pw.chromium.launch(); ctx=await br.new_context(viewport={"width":1200,"height":900})
    await ctx.grant_permissions(["clipboard-read","clipboard-write"],origin="http://localhost:8000")
    await ctx.add_init_script("sessionStorage.setItem('lueckentext-lehrer-sitzung', JSON.stringify({token:'x',record:{name:'Henning Schmidt'}})); window.open=function(){return {}}")
    await ctx.route("https://db.cloudteaching.de/api/**", api)
    p=await ctx.new_page(); errs=[]
    p.on("pageerror", lambda e: errs.append(str(e))); p.on("console", lambda m: errs.append(m.text) if m.type=="error" else None)
    await p.goto("http://localhost:8000/lehrer.html"); await p.wait_for_selector("text=Testtext V3")
    check("Fußzeile mit Version 3.x", re.search(r"Version 3\.\d", await p.text_content("footer")) is not None, await p.text_content("footer"))
    # Eingaben leeren aus der Liste
    # ab 3.14 im Menü „…“ (Weitere Aktionen)
    await p.click("#textliste button.punkte"); await p.click(".menue >> text=Eingaben leeren"); await p.wait_for_selector("tr.warnung")
    check("Bestätigungszeile", "QR-Codes bleiben gültig" in await p.text_content("tr.warnung"))
    await p.click("tr.warnung >> text=Eingaben leeren"); await p.wait_for_selector("#textmeldung:not([hidden])")
    check("Leeren: 2 Gruppen gelöscht", sorted(geloescht)==["aaaaaaaaaaaaaa1","aaaaaaaaaaaaaa2"] and "2 Gruppen" in await p.text_content("#textmeldung"), (geloescht, await p.text_content("#textmeldung")))
    await p.click("#textliste button.punkte"); await p.click(".menue >> text=Eingaben leeren")
    await p.click("tr.warnung >> text=Eingaben leeren"); await asyncio.sleep(0.8)
    check("Leeren ohne Gruppen: Hinweis", "nichts zu leeren" in await p.text_content("#textmeldung"), await p.text_content("#textmeldung"))
    # QR-Bereich
    await p.click("#textliste button[aria-label='QR-Codes']"); await p.wait_for_selector("#bereichQR:not([hidden])")   # ab 3.14 Symbol
    check("Voreinstellung Echtzeit", await p.input_value("#qrArt")=="echtzeit")
    await p.select_option("#qrN","4"); await p.fill("#qrAnzahl","35"); await p.dispatch_event("#qrAnzahl","input")
    mitte=await p.eval_on_selector_all("#qrAusgabe svg text","e=>e.map(x=>x.textContent)")
    check("Vorschau Gruppe 1: 1A–1D", mitte==["1A","1B","1C","1D"], mitte)
    links=await p.eval_on_selector_all("#qrLinks a","e=>e.map(x=>x.href)")
    check("Links Gruppe 1 auf gruppe.html mit g=1", links and all(("/gruppe.html?text="+T+"&n=4&g=1&rolle=") in l for l in links), links)
    check("Knopf Eingaben leeren im QR-Bereich sichtbar", await p.is_visible("#qrLeeren"))
    pdf=await pdf_holen(p); txt=pdf.decode("latin-1")
    seiten=len(re.findall(r"/Type /Page\b",txt))
    check("PDF Echtzeit: 9 Seiten für 35 Gruppen", seiten==9, seiten)
    uris=re.findall(r"/URI \(([^)]*)\)",txt)
    erwartet={f"http://localhost:8000/gruppe.html?text={T}&n=4&g={g}&rolle={r}" for g in range(1,36) for r in "ABCD"}
    check("PDF: 140 Links, je Gruppe und Rolle", set(uris)==erwartet, (len(set(uris)), list(set(uris)-erwartet)[:2]))
    check("PDF: Überschrift Gruppe 35 (Echtzeit)", "Gruppe 35 \\(Echtzeit\\)" in txt)
    if not DECODER: print("Hinweis: QR-Decoder (zxing-cpp/pdftoppm) fehlt – Lesbarkeit der Codes nicht geprüft.")
    gel=qr_lesen(pdf,8) if DECODER else None
    if DECODER: check("QR-Decoder Seite 9: 12 Codes (Gruppen 33–35, auch 35A–35D) lesbar", len(gel)==12 and {f"http://localhost:8000/gruppe.html?text={T}&n=4&g=35&rolle={r}" for r in "ABCD"} <= set(gel), gel)
    gel1=qr_lesen(pdf,0) if DECODER else []
    if DECODER: check("QR-Decoder Seite 1: 16 Codes (Gruppen 1–4) lesbar", len(gel1)==16, len(gel1))
    # Links kopieren Echtzeit
    await p.click("#qrLinksKopieren"); await asyncio.sleep(0.8)
    clip=await p.evaluate("navigator.clipboard.readText()")
    check("Links kopieren Echtzeit: Gruppe 1–35", "Gruppe 35:" in clip and "&g=35&rolle=D" in clip and "Echtzeit, 4 Schüler" in clip, clip[:200])
    # Eingaben leeren im QR-Bereich (zweiter Klick bestätigt)
    gruppen[:]=[{"id":"aaaaaaaaaaaaaa3"}]
    await p.click("#qrLeeren"); check("QR-Leeren: erst Rückfrage", (await p.text_content("#qrLeeren"))=="Wirklich leeren?")
    await p.click("#qrLeeren"); await p.wait_for_function("document.getElementById('qrLeerenMeldung').textContent.includes('1 Gruppe)')",timeout=5000)
    check("QR-Leeren: 1 Gruppe gelöscht", "aaaaaaaaaaaaaa3" in geloescht, (geloescht, await p.text_content("#qrLeerenMeldung")))
    # Ohne Echtzeit
    await p.select_option("#qrArt","einfach")
    mitte=await p.eval_on_selector_all("#qrAusgabe svg text","e=>e.map(x=>x.textContent)")
    links=await p.eval_on_selector_all("#qrLinks a","e=>e.map(x=>x.href)")
    check("Ohne Echtzeit: A–D, Schülerseite (Ordner, seit 3.18 ohne index.html) ohne g", mitte==["A","B","C","D"] and all("/?text=" in l and "index.html" not in l and "&g=" not in l for l in links), (mitte,links))
    check("Ohne Echtzeit: Leeren-Knopf ausgeblendet", await p.is_hidden("#qrLeeren"))
    pdf=await pdf_holen(p); txt=pdf.decode("latin-1")
    check("PDF ohne Echtzeit: gleiche Codes, keine gruppe.html", "gruppe.html" not in txt and len(set(re.findall(r"/URI \(([^)]*)\)",txt)))==4)
    # Übung
    await p.select_option("#qrN","1")
    check("Übung: Art gesperrt, Ü", await p.is_disabled("#qrArt") and (await p.eval_on_selector_all("#qrAusgabe svg text","e=>e.map(x=>x.textContent)"))==["Ü"])
    check("Übung: Link auf die Schülerseite (Ordner, seit 3.18 ohne index.html)", all("/?text=" in l and "index.html" not in l and "&n=1" in l for l in await p.eval_on_selector_all("#qrLinks a","e=>e.map(x=>x.href)")))
    # Links kopieren unten (Schritt 4) bleibt V2-Format: über Funktion im QR-Bereich mit 'einfach'
    await p.select_option("#qrN","2"); await p.select_option("#qrArt","einfach"); await p.click("#qrLinksKopieren"); await asyncio.sleep(0.5)
    clip=await p.evaluate("navigator.clipboard.readText()")
    check("Links kopieren ohne Echtzeit: Format wie V2", "Üben (allein):" in clip and "4 Schüler:" in clip and "gruppe.html" not in clip, clip[:150])
    check("keine Konsolenfehler", not [e for e in errs if "404" not in e], errs)
    await br.close()
asyncio.run(main())
print("BESTANDEN:",len(ok)); [print(" ✓",x) for x in ok]; print("FEHLGESCHLAGEN:",len(fail)); [print(" ✗",x) for x in fail]

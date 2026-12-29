# Browser-Test Lückentext 3.17–3.22 – Hauptversion (lueckentext.cloudteaching.de), Testversion (GitHub Pages), lokal.
# Die Seiten werden unter den echten Adressen nachgebildet (Dateien aus dem Repo über localhost:8000),
# die Datenbank wie in test_3.13_faecher.py. Keine Änderung an der echten Datenbank, kein Zugriff auf GitHub oder den Server.
# Ablauf: im Repo-Ordner python3 -m http.server 8000, dann python3 test_3.17_umgebung.py
import asyncio, json, re, urllib.request
src=open("test_3.13_faecher.py",encoding="utf-8").read().split("async def main")[0]
exec(src)   # Server, ADMIN, check(), ok/fail
HAUPT="https://lueckentext.cloudteaching.de"; TEST="https://henningschmidt1.github.io/lueckentext"
def START_T():
    t=[text("t1","adm","f1","BWL","Text BWL")]; t[0]["id"]="t1aaaaaaaaaaaaa"; return t

async def kontext(br, S, angemeldet):
    ctx=await br.new_context(viewport={"width":1200,"height":900})
    if angemeldet:
        await ctx.add_init_script("if(!sessionStorage.getItem('lueckentext-lehrer-sitzung'))sessionStorage.setItem('lueckentext-lehrer-sitzung', JSON.stringify({token:'tok0',record:%s}))" % json.dumps(S.ich))
    await ctx.route("https://db.cloudteaching.de/api/**", S.handle)
    async def datei(route):
        # wie PocketBase: …/index.html wird per 301 ohne Parameter auf den Ordner umgeleitet
        if route.request.url.startswith(HAUPT+"/index.html"):
            return await route.fulfill(status=301, headers={"Location": HAUPT+"/"}, body="")
        name=route.request.url.split("?")[0].rstrip("/").split("/")[-1]
        if name in ("lueckentext","lueckentext.cloudteaching.de"): name="index.html"
        elif "." not in name: name+=".html"   # GitHub Pages liefert auch ohne .html aus
        with urllib.request.urlopen("http://localhost:8000/"+name) as r: body=r.read()
        typ="text/html" if name.endswith(".html") else "application/javascript"
        await route.fulfill(status=200, body=body, headers={"Content-Type":typ+"; charset=utf-8"})
    await ctx.route(TEST+"/**", datei); await ctx.route(HAUPT+"/**", datei)
    p=await ctx.new_page(); errs=[]; p.on("pageerror", lambda e: errs.append(str(e)))
    return ctx,p,errs

async def qr_oeffnen(p):
    await p.wait_for_selector("#textliste >> text=Text BWL"); await asyncio.sleep(0.3)
    await p.locator("#textliste tr", has_text="Text BWL").get_by_role("button",name="QR-Codes").click(); await asyncio.sleep(0.6)

async def main():
  async with async_playwright() as pw:
    br=await pw.chromium.launch(); alle=[]
    # ---------- Testversion (GitHub Pages) ----------
    S=Server(ADMIN); ctx,p,errs=await kontext(br,S,False); alle.append(errs)
    await p.goto(TEST+"/index.html?text=t1aaaaaaaaaaaaa&n=2&rolle=A"); await asyncio.sleep(0.6)
    fuss=await p.text_content("#fuss"); href=await p.get_attribute("#fuss a[href^='https://lueckentext']","href")
    check("Test: Schülerseite Fußzeile „Testversion – für den Unterricht“", "Testversion – für den Unterricht: lueckentext.cloudteaching.de" in fuss, fuss)
    check("Test: Schülerseite Link mit allen Parametern (seit 3.18 ohne index.html)", href==HAUPT+"/?text=t1aaaaaaaaaaaaa&n=2&rolle=A", href)
    check("Test: Schülerseite mit Versionsangabe", re.search(r"Version 3\.\d+", fuss) is not None, fuss)
    await p.goto(TEST+"/gruppe.html?text=t1aaaaaaaaaaaaa&n=3&g=2&rolle=B"); await asyncio.sleep(0.6)
    href=await p.get_attribute("#fuss a[href^='https://lueckentext']","href")
    check("Test: gruppe.html Link mit allen Parametern", href==HAUPT+"/gruppe.html?text=t1aaaaaaaaaaaaa&n=3&g=2&rolle=B", href)
    check("Test: gruppe.html mit Versionsangabe", re.search(r"Version 3\.\d+", await p.text_content("#fuss")) is not None)
    await p.goto(TEST+"/index.html"); await asyncio.sleep(0.4)
    check("Test: Hinweis auch bei unvollständigem Link", "Testversion" in await p.text_content("#fuss"))
    await ctx.close()
    S=Server(ADMIN); ctx,p,errs=await kontext(br,S,False); alle.append(errs)
    await p.goto(TEST+"/lehrer.html"); await asyncio.sleep(0.5)
    th=p.locator("#testHinweis")
    check("Test: Lehrerseite (Anmeldung) deutlicher Hinweis oben", await th.is_visible() and "Testversion" in await th.text_content(), await th.text_content())
    check("Test: Lehrerseite Hinweis verlinkt auf lehrer.html der Hauptversion", await th.locator("a").get_attribute("href")==HAUPT+"/lehrer.html")
    check("Test: Lehrerseite Fußzeile mit Hinweis", "Testversion – für den Unterricht" in await p.text_content("#fuss"))
    await p.goto(TEST+"/lehrer"); await asyncio.sleep(0.5)
    check("Test: Aufruf ohne .html → Link auf lehrer.html der Hauptversion (3.19)", await p.locator("#testHinweis a").get_attribute("href")==HAUPT+"/lehrer.html")
    await p.goto(TEST+"/gruppe?text=t1aaaaaaaaaaaaa&n=2&g=1&rolle=A"); await asyncio.sleep(0.5)
    check("Test: gruppe ohne .html → gruppe.html mit Parametern (3.19)", await p.get_attribute("#fuss a[href^='https://lueckentext']","href")==HAUPT+"/gruppe.html?text=t1aaaaaaaaaaaaa&n=2&g=1&rolle=A")
    await ctx.close()
    S=Server(ADMIN); ctx,p,errs=await kontext(br,S,True); alle.append(errs)
    await p.goto(TEST+"/lehrer.html"); await qr_oeffnen(p)
    w=await p.text_content("#qrLokal")
    check("Test: QR-Bereich warnt „Testversion … Codes zeigen auf die Testversion“", await p.is_visible("#qrLokal") and "Testversion" in w and "Die Codes zeigen auf die Testversion" in w and "lueckentext.cloudteaching.de" in w, w)
    await ctx.close()
    # ---------- Hauptversion ----------
    S=Server(ADMIN); ctx,p,errs=await kontext(br,S,False); alle.append(errs)
    await p.goto(HAUPT+"/index.html?text=t1aaaaaaaaaaaaa&n=2&rolle=A"); await asyncio.sleep(0.6)
    fuss=await p.text_content("#fuss")
    check("Haupt: Schülerseite ohne Testhinweis", "Testversion" not in fuss, fuss)
    await p.goto(HAUPT+"/lehrer.html"); await asyncio.sleep(0.5)
    check("Haupt: Lehrerseite ohne Hinweis oben und in der Fußzeile", await p.is_hidden("#testHinweis") and "Testversion" not in await p.text_content("#fuss"))
    await ctx.close()
    S=Server(ADMIN); ctx,p,errs=await kontext(br,S,True); alle.append(errs)
    await p.goto(HAUPT+"/lehrer.html"); await qr_oeffnen(p)
    check("Haupt: QR-Bereich ohne Warnung", await p.is_hidden("#qrLokal"), await p.text_content("#qrLokal"))
    links=await p.eval_on_selector_all("#qrLinks a","e=>e.map(a=>a.href)")
    check("Haupt: QR-Links zeigen auf lueckentext.cloudteaching.de", links and all(l.startswith(HAUPT+"/") for l in links), links[:3])
    await p.select_option("#qrN","1"); await asyncio.sleep(0.3)
    uebung=await p.eval_on_selector_all("#qrLinks a","e=>e.map(a=>a.href)")
    check("Haupt: Übungslink auf / ohne index.html (3.18)", uebung and all(l.startswith(HAUPT+"/?text=") and l.endswith("&n=1") for l in uebung), uebung)
    await p.goto(HAUPT+"/index.html?text=t1aaaaaaaaaaaaa&n=1"); await asyncio.sleep(0.3)
    check("Nachbildung PocketBase: /index.html?… landet ohne Parameter auf /", p.url==HAUPT+"/", p.url)
    await p.goto(HAUPT+"/?text=t1aaaaaaaaaaaaa&n=1"); await asyncio.sleep(0.6)
    check("Haupt: /?text=…&n=1 behält die Parameter (Schülerseite lädt den Text)", "text=t1aaaaaaaaaaaaa" in p.url and await p.locator("#inhalt .laden").count()==0, p.url)
    await ctx.close()
    # ---------- Lizenzzeile (3.22): nur auf der Anmeldeseite ----------
    S=Server(ADMIN); ctx,p,errs=await kontext(br,S,False); alle.append(errs)
    await p.goto(HAUPT+"/lehrer.html"); await asyncio.sleep(0.5)
    lz=(await p.text_content(".lizenz") or "").strip(); href=await p.get_attribute(".lizenz a","href")
    check("Lizenzzeile auf der Anmeldeseite", await p.is_visible(".lizenz") and lz=="© 2026 Henning Schmidt · Software: EUPL-1.2" and href=="https://github.com/henningschmidt1/lueckentext/blob/main/LICENSE", (lz,href))
    for adresse in ["/?text=t1aaaaaaaaaaaaa&n=1", "/gruppe.html?text=t1aaaaaaaaaaaaa&n=2&g=1&rolle=A"]:
        await p.goto(HAUPT+adresse); await asyncio.sleep(0.5)
        check("Keine Lizenzzeile auf %s" % adresse.split("?")[0], await p.locator(".lizenz").count()==0)
    await ctx.close()
    S=Server(ADMIN); ctx,p,errs=await kontext(br,S,True); alle.append(errs)
    await p.goto(HAUPT+"/lehrer.html"); await p.wait_for_selector("#textliste >> text=Text BWL")
    check("Lizenzzeile nach der Anmeldung ausgeblendet", await p.is_hidden(".lizenz"))
    await ctx.close()
    # ---------- lokal ----------
    S=Server(ADMIN); ctx,p,errs=await seite(br,S); alle.append(errs)
    await qr_oeffnen(p)
    w=await p.text_content("#qrLokal")
    check("Lokal: QR-Bereich warnt „läuft auf diesem Rechner“", await p.is_visible("#qrLokal") and "läuft auf diesem Rechner (localhost:8000)" in w and "lueckentext.cloudteaching.de" in w, w)
    check("Lokal: kein Testhinweis", await p.is_hidden("#testHinweis"))
    await ctx.close()
    check("Keine Programmfehler", not any(alle), alle)
    await br.close()
  print("BESTANDEN: %d" % len(ok))
  for x in ok: print(" ✓", x)
  print("FEHLGESCHLAGEN: %d" % len(fail))
  for x in fail: print(" ✗", x)
asyncio.run(main())

# Browser-Test Lückentext 3.15 – Feld „Inhaltsbeschreibung“ in „Neuer Text“, Vorlage, Speichern, Bearbeiten, Kopieren;
# Hinweis Füllwörter neben dem Zahlenfeld. Der Server wird nachgebildet (Server-Nachbildung aus test_3.13_faecher.py).
# Keine Änderung an der echten Datenbank. Regeln prüft test_3.15_inhalt_regeln.py gegen den echten Server.
# Ablauf: im Repo-Ordner python3 -m http.server 8000, dann python3 test_3.15_inhalt.py
import asyncio, json, re
src=open("test_3.13_faecher.py",encoding="utf-8").read().split("async def main")[0]
exec(src)   # Server, text(), importtext(), ADMIN, seite(), zeilen(), letzte()
INHALT="Zwei übereinstimmende Willenserklärungen am Beispiel eines Autohauses: Antrag und Annahme."
_alt=START_T
def START_T():
    t=_alt()
    for x in t: x["id"]=(x["id"]+"aaaaaaaaaaaaaaa")[:15]
    t[0]["inhalt"]="Gespeicherte Beschreibung"; t[3]["inhalt"]="Beschreibung der Kollegin"
    return t
class Server2(Server):
    async def handle(self, route):
        r=route.request; m=r.method; path=urlparse(r.url).path
        mm=re.fullmatch(r"/api/collections/texte/records/(\w+)",path)
        if mm and m=="PATCH":
            body=json.loads(r.post_data); self.log.append((m,path,{},body))
            t=next(x for x in self.texte if x["id"]==mm.group(1)); t.update(body); return await route.fulfill(json=t)
        return await Server.handle(self, route)

async def main():
  async with async_playwright() as pw:
    br=await pw.chromium.launch()
    S=Server2(ADMIN); ctx,p,errs=await seite(br,S)
    dialoge=[]; p.on("dialog", lambda d: (dialoge.append(d.message), asyncio.ensure_future(d.accept())))
    # ---------- Neuer Text ----------
    await p.click("#neuerText"); await asyncio.sleep(0.3)
    f=p.locator("#nInhalt")
    check("Feld „Inhaltsbeschreibung“ vorhanden, leer", await f.count()==1 and await f.input_value()=="")
    check("Beschriftung „Inhaltsbeschreibung“", (await p.text_content("label[for=nInhalt]")).strip()=="Inhaltsbeschreibung")
    check("Platzhalter „Beschreiben Sie den Inhalt und Ihre Anforderungen genauer.“", await f.get_attribute("placeholder")=="Beschreiben Sie den Inhalt und Ihre Anforderungen genauer.")
    farbe=await p.evaluate("getComputedStyle(document.getElementById('nInhalt'),'::placeholder').color")
    check("Platzhalter grau", farbe=="rgb(138, 147, 153)", farbe)
    check("Höchstens 1000 Zeichen", await f.get_attribute("maxlength")=="1000")
    await f.fill("z"*1100); check("Eingabe über 1000 Zeichen wird abgeschnitten", len(await f.input_value())==1000)
    await f.fill("")
    v=await p.input_value("#nVorlage")
    check("Vorlage ohne Angabe: Platzhalterzeile", "Inhaltsbeschreibung: [optional: Inhalt und Anforderungen genauer beschreiben]" in v, v[:400])
    check("Vorlage: keine Zeile „Inhaltliche Schwerpunkte“", "Inhaltliche Schwerpunkte" not in v)
    await p.fill("#nThema","Kaufvertrag"); await f.fill(INHALT)
    v=await p.input_value("#nVorlage")
    zl=v.split("\n")
    check("Vorlage übernimmt Eingabe sofort, Zeile nach dem Thema", "Inhaltsbeschreibung: "+INHALT in zl and zl[zl.index("Thema: Kaufvertrag")+1]=="Inhaltsbeschreibung: "+INHALT, v[:500])
    # Hinweise
    hinweis=(await p.text_content(".fuellhinweis")).strip()
    check("Füllwort-Hinweis neben dem Zahlenfeld", hinweis=="Füllwörter sind zusätzliche Fachbegriffe zum Thema, die zu keiner Lücke gehören und den Schülerinnen und Schülern die Auswahl der richtigen Wörter erschweren sollen.", hinweis)
    seite_text=await p.text_content("#bereichNeu")
    check("Hinweis 2 – 2 – 1 entfernt", "2 – 2 – 1" not in seite_text)
    check("Empfehlung „1 Lücke je 20–25 Wörter“ entfernt", "1 Lücke je 20–25 Wörter" not in seite_text)
    bz=await p.evaluate("""()=>{const a=document.getElementById('nFuell').getBoundingClientRect(),h=document.querySelector('.fuellhinweis').getBoundingClientRect();return [h.left>=a.right, h.bottom<=a.bottom+40]}""")
    check("Hinweis rechts neben dem Zahlenfeld (PC)", bz==[True,True], bz)
    # Füllwörter 0 bis 16 (Korrektur 3.15)
    check("Zahlenfeld Füllwörter: min 0, max 16", [await p.get_attribute("#nFuell","min"), await p.get_attribute("#nFuell","max")]==["0","16"])
    for z in ["0","1","2","3"]:
        await p.fill("#nFuell",z); await p.dispatch_event("#nFuell","change")
        check("Füllwörter %s bleibt %s" % (z,z), await p.input_value("#nFuell")==z, await p.input_value("#nFuell"))
    await p.fill("#nFuell","3"); await p.dispatch_event("#nFuell","change")
    v=await p.input_value("#nVorlage")
    check("Vorlage: „Genau 3 Füllwörter“, Musterzeile Wort1–Wort3", "Genau 3 Füllwörter" in v and v.rstrip().endswith("Wort1; Wort2; Wort3"), v[-120:])
    await p.fill("#nFuell","0"); await p.dispatch_event("#nFuell","change")
    v=await p.input_value("#nVorlage")
    check("Vorlage bei 0: „Keine Füllwörter“, kein Rückfall auf 6", "- Keine Füllwörter." in v and "Genau 6 Füllwörter" not in v and v.endswith("Füllwörter:\n"), v[-160:])
    ohne=importtext().split("Füllwörter:")[0]+"Füllwörter:\n"
    await p.fill("#nImport", ohne); await p.click("#pruefen"); await asyncio.sleep(0.3)
    ok0=await p.text_content("#pruefmeldung"); w0=await p.text_content("#pruefwarnung") or ""
    check("Prüfen: Text ohne Füllwörter bei Vorgabe 0 → in Ordnung, keine Füllwort-Warnung", "Text in Ordnung" in ok0 and "0 Füllwörter" in ok0 and "Füllwörter" not in w0, (ok0,w0))
    await p.fill("#nFuell","6"); await p.dispatch_event("#nFuell","change"); await p.fill("#nImport","")
    # Speichern
    await p.select_option("#nFach","f1")
    await p.fill("#nImport", importtext()); await p.click("#pruefen"); await asyncio.sleep(0.3)
    await p.fill("#nKennung","inhalt-test"); await p.click("#speichern"); await asyncio.sleep(0.5)
    posts=letzte(S,"POST","/api/collections/texte/records")
    check("Speichern sendet inhalt", posts and posts[-1][3].get("inhalt")==INHALT, posts[-1][3] if posts else "kein POST")
    # ---------- Bearbeiten ----------
    await p.click("#zurueckUnten"); await asyncio.sleep(0.3)
    await p.locator("#textliste tr", has_text="Text BWL").get_by_role("button",name="Bearbeiten").click(); await asyncio.sleep(0.4)
    check("Bearbeiten lädt gespeicherte Beschreibung", await f.input_value()=="Gespeicherte Beschreibung", await f.input_value())
    check("Bearbeiten: Vorlage mit gespeicherter Beschreibung", "Inhaltsbeschreibung: Gespeicherte Beschreibung" in await p.input_value("#nVorlage"))
    await f.fill("  Geänderte Beschreibung  ")
    check("Änderung der Beschreibung aktiviert „Änderungen speichern“", not await p.is_disabled("#speichern"))
    await p.click("#pruefen"); await asyncio.sleep(0.3); await p.click("#speichern"); await asyncio.sleep(0.5)
    pa=[x for x in S.log if x[0]=="PATCH" and "/texte/records/" in x[1]]
    check("Bearbeiten speichert geänderte Beschreibung (ohne Leerzeichen am Rand)", pa and pa[-1][3].get("inhalt")=="Geänderte Beschreibung", pa[-1][3] if pa else "kein PATCH")
    # Neuer Text nach Bearbeiten: Feld leer
    await p.click("#zurueckUnten"); await asyncio.sleep(0.3); await p.click("#neuerText"); await asyncio.sleep(0.3)
    check("„Neuer Text“ nach Bearbeiten: Feld wieder leer", await f.input_value()=="")
    # Text ohne Feld (ältere Texte)
    S.texte[1].pop("inhalt", None)
    await p.click("#zurueck"); await asyncio.sleep(0.3)
    await p.locator("#textliste tr", has_text="Text Deutsch").get_by_role("button",name="Bearbeiten").click(); await asyncio.sleep(0.4)
    check("Älterer Text ohne Feld: Beschreibung leer, kein Fehler", await f.input_value()=="" and not errs, errs)
    # ---------- Kopieren eines freigegebenen Textes ----------
    await p.click("#zurueck"); await asyncio.sleep(0.3)
    n=len(letzte(S,"POST","/api/collections/texte/records"))
    await p.locator("#freiliste tr", has_text="Text RW Kollegin").get_by_role("button",name="Als eigenen Text kopieren").click(); await asyncio.sleep(0.6)
    posts=letzte(S,"POST","/api/collections/texte/records")
    check("Kopie übernimmt Beschreibung des Originals", len(posts)==n+1 and posts[-1][3].get("inhalt")=="Beschreibung der Kollegin", posts[-1][3] if posts else "")
    # ---------- Handy ----------
    await p.set_viewport_size({"width":390,"height":844})
    await p.click("#neuerText"); await asyncio.sleep(0.3)
    breit=await p.evaluate("document.documentElement.scrollWidth<=window.innerWidth+1")
    check("Handy: kein waagerechtes Scrollen", breit)
    bz=await p.evaluate("""()=>{const a=document.getElementById('nFuell').getBoundingClientRect(),h=document.querySelector('.fuellhinweis').getBoundingClientRect();return h.top>=a.bottom-1}""")
    check("Handy: Hinweis unter dem Zahlenfeld", bz)
    check("Keine Skriptfehler, keine Rückfragen", not errs and not dialoge, (errs,dialoge))
    await ctx.close(); await br.close()
  print("Bestanden: %d" % len(ok))
  for x in fail: print("FEHLER", x)
asyncio.run(main())

# Browser-Test Lückentext 3.14 – Gestaltung Lehrerseite: Startseite, Symbole und Menü „…“, Vorschau als Ebene,
# Anzahl Füllwörter frei wählbar (Pflichtenheft, Offene Punkte Version 3, Punkte 4–7).
# Der Server wird nachgebildet (Server-Nachbildung aus test_3.13_faecher.py). Keine Änderung an der echten Datenbank.
# Ablauf: im Repo-Ordner python3 -m http.server 8000, dann python3 test_3.14_gestaltung.py
import asyncio, json
src=open("test_3.13_faecher.py",encoding="utf-8").read().split("async def main")[0]
exec(src)   # Server, text(), importtext(), ADMIN, seite(), zeilen(), letzte()
_alt=START_T
def START_T():
    t=_alt()
    for x in t: x["id"]=(x["id"]+"aaaaaaaaaaaaaaa")[:15]   # gültige Datensatz-IDs (15 Zeichen) für die Vorschau
    return t
FUENF=importtext().replace("Skonto; Rabatt; Bonus; Prokura; Mahnung; Kredit","Skonto; Rabatt; Bonus; Prokura; Mahnung")

async def main():
  async with async_playwright() as pw:
    br=await pw.chromium.launch()
    # ---------- Anmeldeseite ----------
    ctx=await br.new_context(viewport={"width":1200,"height":850}); S=Server(ADMIN)
    await ctx.route("https://db.cloudteaching.de/api/**", S.handle)
    p=await ctx.new_page(); errs=[]; p.on("pageerror", lambda e: errs.append(str(e)))
    await p.goto("http://localhost:8000/lehrer.html"); await asyncio.sleep(0.5)
    check("Anmeldeseite: Titel „Kooperativer Lückentext“", (await p.text_content(".start h1")).strip()=="Kooperativer Lückentext")
    t=await p.text_content(".start p")
    check("Anmeldeseite: erste Zeile eigener Absatz (Zeilenumbruch)", await p.locator(".start p br").count()==1)
    check("Anmeldeseite: Erklärung im Wortlaut von 3.20", t.strip()=="Ein Lückentext, den die Lerngruppe nur gemeinsam lösen kann:Alle sehen den vollständigen Text, aber jede Person erhält nur einen Teil der Lösungswörter – und dazu einige Füllwörter. Mit einer KI-Vorlage erstellen Sie den Text und verteilen ihn per QR-Code. Auf ihren eigenen Geräten tragen die Schülerinnen und Schüler ihre Wörter zusammen und finden so gemeinsam die Lösung.", t)
    # Datenschutz auf einen Blick (3.20)
    check("Anmeldeseite: „Datenschutz auf einen Blick“ mit 6 Punkten, sichtbar", await p.is_visible("#datenschutz") and (await p.text_content("#datenschutz h2")).strip()=="Datenschutz auf einen Blick" and await p.locator("#datenschutz li").count()==6)
    ds=await p.text_content("#datenschutz")
    check("Anmeldeseite: Datenschutz nennt IONOS, 3 Tage, keine IP-Adresse", all(w in ds for w in ["IONOS in Deutschland","3 Tage","keine IP-Adresse","nicht Teil dieses Tools","zufällige Gerätekennung"]), ds)
    await p.screenshot(path="/tmp/anmeldung_320.png", full_page=True)
    await ctx.close()
    # ---------- angemeldet ----------
    S=Server(ADMIN); ctx,p,errs=await seite(br,S)
    check("Nach der Anmeldung: Startseite ausgeblendet", await p.is_hidden(".start"))
    check("Nach der Anmeldung: Datenschutz-Abschnitt ausgeblendet", await p.is_hidden("#datenschutz"))
    check("Meine Texte: Beschreibung „Aktivieren Sie „Schule“ …“", (await p.text_content("#bereichTexte .unter")).strip()=="Aktivieren Sie „Schule“, um Ihre Texte für Kolleginnen und Kollegen zum Kopieren freizugeben.")
    zeile=p.locator("#textliste tr").nth(0)
    namen=await zeile.locator("td.aktionen > button").evaluate_all("b=>b.map(x=>x.getAttribute('aria-label'))")
    check("Je Text drei Symbole: QR-Codes, Bearbeiten, Weitere Aktionen", namen==["QR-Codes","Bearbeiten","Weitere Aktionen"], namen)
    check("Symbole mit Beschriftung beim Darüberfahren", await zeile.locator("button[title='QR-Codes'] svg").count()==1)
    await zeile.get_by_role("button",name="Weitere Aktionen").click()
    items=await p.eval_on_selector_all(".menue button","b=>b.map(x=>x.textContent)")
    check("Menü „…“: Vorschau, Eingaben leeren, Löschen", items==["Vorschau","Eingaben leeren (neue Klasse)","Löschen"], items)
    check("Menü: Löschen rot abgesetzt", await p.locator(".menue button.gefahr").count()==1 and await p.locator(".menue hr").count()==1)
    check("Menü: Knopf zeigt aria-expanded", await zeile.get_by_role("button",name="Weitere Aktionen").get_attribute("aria-expanded")=="true")
    await p.keyboard.press("Escape")
    check("Menü schließt mit Escape", await p.locator(".menue").count()==0)
    await zeile.get_by_role("button",name="Weitere Aktionen").click(); await p.click("#bereichTexte h2")
    check("Menü schließt bei Klick daneben", await p.locator(".menue").count()==0)
    await zeile.get_by_role("button",name="Weitere Aktionen").click(); await p.locator("#textliste tr").nth(1).get_by_role("button",name="Weitere Aktionen").evaluate("b=>b.click()")
    check("Nur ein Menü gleichzeitig offen", await p.locator(".menue").count()==1)
    await p.keyboard.press("Escape")
    # Vorschau
    await zeile.get_by_role("button",name="Weitere Aktionen").click(); await p.click(".menue >> text=Vorschau"); await asyncio.sleep(0.8)
    kopf=await p.text_content(".vorschauKopf b"); src=await p.get_attribute(".vorschauEbene iframe","src")
    check("Vorschau: Kopfzeile „Vorschau: Fach - Kennung - Titel“", kopf.startswith("Vorschau: ") and kopf.count(" - ")==2 and "-k - " in kopf, kopf)
    check("Vorschau: Schülerseite als Übung in der Ebene", src.startswith("./?text=") and src.endswith("&n=1"), src)   # seit 3.18 ohne index.html
    fr=p.frame_locator(".vorschauEbene iframe")
    check("Vorschau: Text geladen", await fr.locator(".luecke").count()==12)
    await p.click(".vorschauKopf >> text=Vorschau schließen")
    check("Vorschau schließen: zurück zu Meine Texte", await p.locator(".vorschauEbene").count()==0 and await p.is_visible("#bereichTexte"))
    await zeile.get_by_role("button",name="Weitere Aktionen").click(); await p.click(".menue >> text=Vorschau"); await asyncio.sleep(0.3)
    await p.keyboard.press("Escape")
    check("Vorschau schließt auch mit Escape", await p.locator(".vorschauEbene").count()==0)
    # Löschen über das Menü: Bestätigungszeile
    await zeile.get_by_role("button",name="Weitere Aktionen").click(); await p.click(".menue >> text=Löschen")
    check("Löschen über Menü zeigt Bestätigung", "wirklich löschen" in await p.text_content("#textliste tr.warnung"))
    await p.click("#textliste tr.warnung >> text=Abbrechen")
    # ---------- Füllwörter ----------
    await p.click("#neuerText")
    opt=await p.eval_on_selector_all("#nStufe option","o=>o.map(x=>x.textContent)")
    check("Stufen ohne Füllwörter: „12 Lücken · ca. 250 Wörter · ½ DIN-A4-Seite“", "12 Lücken · ca. 250 Wörter · ½ DIN-A4-Seite" in opt and not any("Füllwörter" in o for o in opt), opt)
    check("Füllwörter vorbelegt mit Wert der Stufe (12 Lücken → 6)", await p.input_value("#nFuell")=="6")
    await p.select_option("#nStufe","0")
    check("Andere Stufe (8 Lücken) → 4 Füllwörter", await p.input_value("#nFuell")=="4")
    await p.select_option("#nStufe","1"); await p.fill("#nFuell","5")
    v=await p.input_value("#nVorlage")
    check("Vorlage übernimmt 5 Füllwörter", "Genau 5 Füllwörter" in v and v.rstrip().endswith("Wort5"), v[-80:])
    await p.fill("#nFuell","40"); await p.dispatch_event("#nFuell","change")
    check("Eingabe über 16 wird auf 16 begrenzt", await p.input_value("#nFuell")=="16" and "Genau 16 Füllwörter" in await p.input_value("#nVorlage"))
    await p.fill("#nFuell","-3"); await p.dispatch_event("#nFuell","change")
    check("Eingabe unter 0 wird auf 0 gesetzt (seit 3.15; vorher Untergrenze 4)", await p.input_value("#nFuell")=="0")
    await p.fill("#nFuell","5")
    await p.fill("#nImport", FUENF); await p.click("#pruefen"); await asyncio.sleep(0.3)
    check("Prüfen: 5 Füllwörter wie vorgegeben → keine Füllwort-Warnung", "Füllwörter" not in (await p.text_content("#pruefwarnung") or ""), await p.text_content("#pruefwarnung"))
    await p.fill("#nFuell","6"); await p.fill("#nImport", FUENF+" "); await p.click("#pruefen"); await asyncio.sleep(0.3)
    w=await p.text_content("#pruefwarnung")
    check("Prüfen: Abweichung → Warnung mit eingetragener Zahl", "Vorgesehen sind 6 Füllwörter (gefunden: 5)" in w, w)
    await p.click("#zurueck")
    # Bearbeiten: Anzahl aus dem gespeicherten Text
    S.texte[0]["importtext"]=FUENF
    await p.locator("#textliste tr").nth(0).get_by_role("button",name="Bearbeiten").click(); await asyncio.sleep(0.4)
    check("Bearbeiten: Füllwörter aus dem gespeicherten Text (5)", await p.input_value("#nFuell")=="5")
    check("keine Programmfehler", not errs, errs)
    await ctx.close()
    # ---------- iPad-Breite ----------
    S=Server(ADMIN); ctx,p,errs=await seite(br,S)
    await p.set_viewport_size({"width":820,"height":1000}); await asyncio.sleep(0.2)
    breit=await p.evaluate("document.documentElement.scrollWidth")
    check("iPad-Breite: kein waagerechtes Scrollen", breit<=820, breit)
    await ctx.close(); await br.close()
asyncio.run(main())
print("BESTANDEN:",len(ok)); [print(" ✓",x) for x in ok]; print("FEHLGESCHLAGEN:",len(fail)); [print(" ✗",x) for x in fail]

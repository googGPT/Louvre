# Contrôle du site dans un navigateur sans tête (playwright) : aucune erreur JavaScript, tous les onglets, tous les outils,
# quelques fiches, recherche par résumé, bascule anglais / espagnol, et liste des phrases restées en français.
# Usage : servir site/ (cd site && python3 -m http.server 8765) puis : python3 validation/controle_navigateur.py [--captures]
import asyncio, json, sys, os
import subprocess
# La politique de sécurité (CSP) doit correspondre aux scripts de la page, sinon le navigateur les refuse.
if subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "csp.py"), "--verifie"]).returncode: sys.exit(1)
from playwright.async_api import async_playwright
BASE="http://localhost:8765/index.html"
TOOLS=["filtres","manuscrit","checklist","cascade","comparer","refus","souscote","appels"]
async def main(shots=True):
    async with async_playwright() as p:
        b = await p.chromium.launch()
        errs=[]
        async def newpage(w,h,scheme="light"):
            ctx = await b.new_context(viewport={"width":w,"height":h}, color_scheme=scheme)
            pg = await ctx.new_page()
            pg.on("pageerror", lambda e: errs.append("PAGEERROR "+str(e)))
            pg.on("console", lambda m: errs.append("CONSOLE "+m.text) if m.type=="error" else None)
            return pg
        pg = await newpage(1366,900)
        await pg.goto(BASE); await pg.wait_for_selector("#list .row")
        untr = {}
        async def collect(tag):
            r = await pg.evaluate("""()=>{const out=[];const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);let n;
              const vis=p=>p.offsetParent||p.closest('dialog[open]');
              while(n=w.nextNode()){const p=n.parentElement; if(!p||p.closest('script,style,textarea,.noi18n,[hidden],datalist,select#fnd,select#ajgf,#os_dom,#oa_dom,h3 .rt,td .rt,.mono'))continue; if(!vis(p))continue;
              const o=I18N_ORIG.get(n); const s=(o===undefined?n.nodeValue:o).trim(); if(s.length<3||!/[a-zà-ÿ]{3}/i.test(s))continue; if(LANG===0||trOne(s)===s) out.push(s);}
              document.querySelectorAll('[placeholder],[aria-label],[title]').forEach(e=>{ if(!vis(e)||e.closest('.noi18n'))return; for(const a of ['placeholder','aria-label','title']){ if(!e.hasAttribute(a))continue; const o=e.getAttribute('data-o-'+a)||e.getAttribute(a); if(LANG===0||trOne(o)===o) out.push('@'+a+'='+o)}});
              return [...new Set(out)]}""")
            untr[tag]=r
        async def tour(lang):
            for v in ["journaux","ciblage","outils","favoris","actualiser","guide","sources"]:
                await pg.evaluate(f"location.hash='#{v}'"); await pg.wait_for_timeout(250)
                await collect(f"{lang}:{v}")
                if shots and lang=="fr": await pg.screenshot(path=f"s_{v}.png")
            await pg.evaluate("location.hash='#outils'"); await pg.wait_for_timeout(200)
            for t in TOOLS:
                await pg.click(f'#otabs [data-ot="{t}"]'); await pg.wait_for_timeout(300)
                if t in ("checklist","refus"):
                    sel = "#oc_q" if t=="checklist" else "#or_q"
                    await pg.fill(sel,"Journal of Banking & Finance"); await pg.dispatch_event(sel,"change"); await pg.wait_for_timeout(200)
                if t in ("cascade","comparer"):
                    k = "cas" if t=="cascade" else "cmp"
                    for name in ["Applied Economics","Journal of Banking & Finance","Accounting and Business Research"]:
                        await pg.fill(f"#pk_{k}",name); await pg.click(f"#pkb_{k}"); await pg.wait_for_timeout(100)
                await collect(f"{lang}:outil-{t}")
                if shots and lang=="fr": await pg.screenshot(path=f"s_outil_{t}.png")
            # fiches
            await pg.evaluate("location.hash='#journaux'"); await pg.wait_for_timeout(200)
            ids = await pg.evaluate("Object.keys(GUIDES).slice(0,400).filter((k,n)=>n%40==0).map(Number).concat([0,1,2])")
            for i in ids:
                await pg.evaluate(f"openCard({i})"); await pg.wait_for_timeout(80)
                if i==ids[0]:
                    await collect(f"{lang}:fiche")
                    if shots and lang=="fr": await pg.screenshot(path="s_fiche.png")
                await pg.evaluate("document.getElementById('dlg').close()")
            # ciblage
            await pg.evaluate("location.hash='#ciblage'"); await pg.click("#demo"); await pg.click("#go")
            await pg.wait_for_selector("#cout .row", timeout=60000); await pg.wait_for_timeout(300)
            await collect(f"{lang}:ciblage-res")
            for wid in [753, 2046, 1284, 304]:
                await pg.evaluate(f"openCard({wid})"); await pg.wait_for_timeout(60); await collect(f"{lang}:fiche{wid}"); await pg.evaluate("document.getElementById('dlg').close()")
            if shots and lang=="fr": await pg.screenshot(path="s_ciblage_res.png")
            if lang=="fr":
                await pg.click("#refine"); await pg.wait_for_timeout(11000)
                await collect("fr:refine")
                # favoris, export, quick, tri, recherche
                await pg.evaluate("location.hash='#journaux'"); await pg.wait_for_timeout(200)
                await pg.click('#list .star'); await pg.fill('#q','finance banking'); await pg.wait_for_timeout(200)
                n1 = await pg.evaluate("document.querySelectorAll('#list .row').length"); print('search finance banking rows', n1)
                await pg.fill('#q',''); await pg.select_option('#sort','t1'); await pg.wait_for_timeout(200)
                await pg.click('[data-quick="fn1"]'); await pg.wait_for_timeout(200)
                await pg.click('#list .rt'); await pg.wait_for_timeout(200)
                print('dialog open', await pg.evaluate("document.getElementById('dlg').open"))
                await pg.click('#dlgcmp'); await pg.click('#dlgchk'); await pg.wait_for_timeout(300)
                print('hash', await pg.evaluate("location.hash"), 'chk', await pg.evaluate("document.getElementById('oc_q').value"))
                await pg.click('#oc_copy'); await pg.wait_for_timeout(200); await collect('fr:copydlg'); await pg.click('#cpdx')
                await pg.evaluate("location.hash='#favoris'"); await pg.wait_for_timeout(200); await collect('fr:favoris2')
                print('warn fiches', await pg.evaluate("Object.keys(GUIDES).filter(i=>guideWarn(+i).length).length"), 'TPL', await pg.evaluate("JSON.stringify([...TPL])"), 'COVER', await pg.evaluate("JSON.stringify(COVER)"))
                print('feeFree bug check', await pg.evaluate("J.filter(j=>j.fee>0 && feeFree(j,gOf(j.i))).length"))
        await tour("fr")
        await pg.select_option("#lang","1"); await pg.wait_for_timeout(300); await tour("en")
        await pg.select_option("#lang","2"); await pg.wait_for_timeout(300); await tour("es")
        if shots:
            m = await newpage(390,800); await m.goto(BASE); await m.wait_for_selector("#list .row"); await m.screenshot(path="m_journaux.png")
            await m.evaluate("openCard(0)"); await m.wait_for_timeout(200); await m.screenshot(path="m_fiche.png"); await m.evaluate("document.getElementById('dlg').close()")
            await m.evaluate("location.hash='#outils'"); await m.wait_for_timeout(300); await m.screenshot(path="m_outils.png")
            await m.evaluate("location.hash='#ciblage'"); await m.wait_for_timeout(300); await m.screenshot(path="m_ciblage.png")
            ov = await m.evaluate("document.documentElement.scrollWidth>document.documentElement.clientWidth")
            print("mobile overflow:",ov)
            d = await newpage(1366,900,"dark"); await d.goto(BASE); await d.wait_for_selector("#list .row"); await d.screenshot(path="d_journaux.png")
        json.dump(untr, open(os.environ.get("AJ_TEXTS","/tmp/atlas_textes.json"),"w"), ensure_ascii=False, indent=0)
        print("ERRORS:", len(errs)); [print(" ",e[:300]) for e in errs[:30]]
        await b.close()
asyncio.run(main(shots="--captures" in sys.argv))
# ---- phrases restées en français quand la langue est l'anglais ou l'espagnol ----
import re
ICI = os.path.dirname(os.path.abspath(__file__))
T = json.load(open(os.environ.get("AJ_TEXTS","/tmp/atlas_textes.json")))
J = json.load(open(os.path.join(ICI, "../site/data/journaux.json")))["J"]
skip = set()                                    # noms propres : titres, éditeurs, sociétés savantes, mots-clés, thèmes
for j in J:
    skip.add(j["t"]); skip.add(j.get("pub") or "")
    for x in (j.get("soc") or []) + (j.get("kw") or []) + [t[0] for t in (j.get("top") or [])]: skip.add(x)
FR = re.compile(r"[àâçéèêëîïôûùüÿœ«»]|\b(le|la|les|des|une|du|et|ou|pour|avec|sans|dans|sur|votre|vos|mon|mes|revue|revues|journaux|frais|mots|jours|aucun|aucune|ajouter|vider|exporter|copier|imprimer|oui|non|au|aux|de|par|en)\b", re.I)
for lang in ("en", "es"):
    seen = {}
    for k, v in T.items():
        if k.startswith(lang + ":"):
            for x in v:
                raw = x.split("=", 1)[1] if x.startswith("@") else x
                if raw not in skip and FR.search(x): seen.setdefault(x, k)
    print(f"Non traduit ({lang}) : {len(seen)} (noms propres et titres d'articles compris)")
    if lang == "en":
        for x, k in seen.items(): print("  ", k, "|", x[:160])

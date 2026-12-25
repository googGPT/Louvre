# Génère une page statique par revue (référencement Google) + revue/index.html + sitemap.xml + robots.txt
# Usage : python3 pages_revues.py <dossier_site_publié>   (ex. le clone de googGPT/atlas-journaux)
# Les données sont lues dans <dossier>/data/ ; si ce dossier n'existe pas (test), dans site/data du dépôt.
import json, re, sys, html, os, unicodedata, datetime, collections
SITE = sys.argv[1]
BASE = "https://googgpt.github.io/atlas-journaux/"
TODAY = datetime.date.today().isoformat()                                          # date de génération (lastmod, filtre des appels)
DATA = os.path.join(SITE, "data")
if not os.path.exists(os.path.join(DATA, "journaux.json")):                        # test hors du site publié : données du dépôt
    DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "site/data")
J = json.load(open(os.path.join(DATA, "journaux.json")))["J"]
G = json.load(open(os.path.join(DATA, "guides.json")))
try: A = json.load(open(os.path.join(DATA, "appels.json")))["appels"]
except Exception: A = {}
LAB = [("mots_max","Longueur maximale (mots)"),("pages_max","Longueur maximale (pages)"),("resume_mots","Résumé (mots max.)"),("mots_cles","Mots-clés"),
  ("references","Style de références"),("evaluation","Évaluation"),("frais_soumission","Frais de soumission"),("apc","APC (libre accès)"),
  ("modele_acces","Modèle d'accès"),("taux_acceptation","Taux d'acceptation"),("systeme_soumission","Système de soumission"),
  ("highlights","Highlights"),("resume_graphique","Résumé graphique"),("ia","IA générative"),("donnees","Données"),("statut_revue","Statut de la revue")]
DJ = [("premiere_decision_j","1re décision (jours)"),("decision_apres_revue_j","Décision après évaluation (jours)"),("acceptation_j","Soumission → acceptation (jours)"),("publication_en_ligne_j","Acceptation → en ligne (jours)")]
e = lambda s: html.escape(str(s))
# Sécurité : un lien n'est écrit que s'il commence par http:// ou https:// (jamais javascript:, data:, ni adresse relative).
ok_url = lambda u: bool(re.match(r"^https?://[^\s\"'<>`\\]+$", str(u or "").strip(), re.I))
# Liens sortants en https quand le domaine est celui d'un éditeur connu (https assuré) ; les autres restent tels quels.
PUBDOM = ("sciencedirect.com elsevier.com wiley.com tandfonline.com taylorandfrancis.com springer.com sagepub.com emerald.com emeraldgrouppublishing.com "
          "oup.com cambridge.org jstor.org mdpi.com inderscience.com degruyter.com degruyterbrill.com informs.org aeaweb.org uchicago.edu mit.edu nature.com "
          "palgrave.com worldscientific.com nowpublishers.com annualreviews.org cairn.info apa.org aom.org aaahq.org igi-global.com iospress.com ieee.org "
          "frontiersin.org hindawi.com scielo.br jhu.edu ingentaconnect.com kluwerlawonline.com openedition.org erudit.org persee.fr routledge.com akjournals.com "
          "think.taylorandfrancis.com bam.ac.uk informs.org strategicmanagement.net sfs.org").split()
HTTPS = re.compile(r"^http://(?:[a-z0-9-]+\.)*(?:" + "|".join(re.escape(d) for d in PUBDOM) + r")(?::\d+)?(?:/|$)", re.I)
out_url = lambda u: ("https://" + u.strip()[7:]) if HTTPS.match(u.strip()) else u.strip()
# Ces pages n'ont aucun script exécutable : la politique de sécurité interdit tout script, toute image externe et tout formulaire.
# Le bloc JSON-LD (type application/ld+json) est une donnée, jamais exécutée : la politique ne le bloque pas et les moteurs le lisent.
CSP = "default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'"
STYLE = ("body{font-family:system-ui,sans-serif;max-width:820px;margin:2em auto;padding:0 1em;line-height:1.6;color:#1d2433}table{border-collapse:collapse;width:100%}"
         "td,th{border-bottom:1px solid #e3e6ee;padding:6px;text-align:left}th{width:45%;color:#5b6475;font-weight:500}"
         ".b{display:inline-block;background:#eef1f8;border-radius:99px;padding:2px 10px;margin:2px;font-size:14px}"
         "a.btn{display:inline-block;background:#2b4a8b;color:#fff;padding:9px 16px;border-radius:10px;text-decoration:none}"
         ".warn{background:#fff6e5;border-left:4px solid #e0a100;padding:8px 12px;border-radius:6px}nav a{margin-right:12px}"
         "ul.idx{columns:2;padding-left:18px}@media(max-width:600px){ul.idx{columns:1}}")
def slug(t):
  t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()
  return re.sub(r"[^a-z0-9]+", "-", t).strip("-")[:70]
def ld_json(obj):                                                                  # JSON-LD sans possibilité de fermer la balise <script>
  return json.dumps(obj, ensure_ascii=False).replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
def cut(s, n):                                                                     # coupe à n caractères sur une limite de mot
  if len(s) <= n: return s
  return s[: s.rfind(" ", 0, n - 1)].rstrip(" ,;·:") + "…"
def head(title, desc, canon, robots, extra=""):
  return (f'<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="{CSP}">'
          f'<meta name="referrer" content="strict-origin-when-cross-origin"><meta name="viewport" content="width=device-width,initial-scale=1">\n'
          f'<title>{e(title)}</title>\n<meta name="description" content="{e(desc)}"><meta name="robots" content="{robots}"><link rel="canonical" href="{canon}">'
          f'{extra}\n<style>{STYLE}</style></head><body>\n')
NAV = f'<nav><a href="{BASE}">Atlas Journaux</a><a href="{BASE}revue/index.html">Toutes les revues (A–Z)</a></nav>'

os.makedirs(os.path.join(SITE, "revue"), exist_ok=True)
urls = [(BASE, TODAY), (BASE + "revue/index.html", TODAY)]
index = collections.defaultdict(list); thin = 0
for j in J:
  i = j["i"]; g = G.get(str(i), {}); name = f"{i}-{slug(j['t'])}.html"
  ranks = [x for x in [j.get("ft") and "FT50", j.get("fn") and f"FNEGE {j['fn']}", j.get("ajg") and f"AJG {j['ajg']}", j.get("abdc") and f"ABDC {j['abdc']}", j.get("q") and f"Scopus {j['q']}"] if x]
  rows = [(l, g[k]) for k, l in LAB if g.get(k) not in (None, "")]
  # « aucun mentionné » = la page n'en parle pas : on le dit, pour ne pas laisser croire à une gratuité confirmée
  rows = [(l, "aucun mentionné sur la page de la revue (à confirmer)" if v == "aucun mentionné" else v) for l, v in rows]
  # une limite sous 2 000 mots concerne presque toujours un autre format que l'article
  rows = [(l, f"{v} (limite basse : concerne peut-être un autre format)" if l == "Longueur maximale (mots)" and isinstance(v, int) and v < 2000 else v) for l, v in rows]
  rows += [(l, (g.get("delais_jours") or {}).get(k)) for k, l in DJ if (g.get("delais_jours") or {}).get(k) is not None]
  if g.get("delais_note"): rows.append(("Remarque sur les délais", g["delais_note"]))
  # Données déjà connues de la fiche (utiles surtout quand les consignes n'ont pas été trouvées)
  facts = []
  if j.get("pub"): facts.append(("Éditeur", j["pub"]))
  if ranks: facts.append(("Classements", " · ".join(ranks)))
  if j.get("sjr") is not None: facts.append(("SJR (SCImago)", f"{j['sjr']}" + (f" ({j['q']})" if j.get("q") else "") + (f", {j['sjry']}" if j.get("sjry") else "")))
  if j.get("h") is not None: facts.append(("Indice h (OpenAlex)", j["h"]))
  if j.get("cit2") is not None: facts.append(("Citations moyennes à 2 ans (OpenAlex)", round(j["cit2"], 2)))
  if j.get("oa"): facts.append(("Accès", j["oa"] + (f" · APC {j['apc']} USD" if j.get("apc") else "")))
  if j.get("fee") is not None: facts.append(("Frais de soumission", "aucun" if j["fee"] == 0 else f"{j['fee']} USD"))
  if j.get("top"): facts.append(("Thèmes les plus publiés", " ; ".join(t[0] for t in j["top"][:5])))
  if j.get("kw"): facts.append(("Mots-clés propres au journal", ", ".join(j["kw"][:10])))
  if j.get("y0"): facts.append(("Première année indexée (OpenAlex)", j["y0"]))
  info = sum(1 for l, _ in facts if l not in ("Éditeur", "Première année indexée (OpenAlex)"))
  robots = "index,follow" if rows or info >= 3 else "noindex,follow"               # page trop maigre : pas d'indexation, mais liens suivis
  if robots.startswith("noindex"): thin += 1
  else: urls.append((BASE + "revue/" + name, g.get("verifie_le") if re.fullmatch(r"\d{4}-\d{2}-\d{2}", g.get("verifie_le") or "") and g["verifie_le"] <= TODAY else TODAY))
  # Titre ≤ 65 caractères si possible, description de 70 à 160 caractères
  title = next((t for t in (f"{j['t']} : consignes et classements | Atlas Journaux", f"{j['t']} : consignes | Atlas Journaux", f"{j['t']} | Atlas Journaux") if len(t) <= 65), f"{j['t']} | Atlas Journaux")
  bits = ranks[:3] + [f"{g['mots_max']} mots max." if isinstance(g.get("mots_max"), int) and g["mots_max"] >= 2000 else None, g.get("evaluation"),
                      f"frais : {g['frais_soumission']}" if g.get("frais_soumission") and not g["frais_soumission"].startswith("aucun mentionné") else None]
  desc = f"{j['t']} : consignes aux auteurs, classements et frais. " + " · ".join(x for x in bits if x)
  if len(desc) < 70: desc += " Éditeur, indicateurs de citation et accès ouvert, sur Atlas Journaux."
  desc = cut(desc, 160)
  calls = [c for c in A.get(str(i), []) if not c.get("date_limite") or c["date_limite"] >= TODAY]   # appels encore ouverts le jour de la génération
  calls = "".join((f'<li>{e(c.get("date_limite", ""))} : <a href="{e(out_url(c["url"]))}" rel="noopener noreferrer">{e(c["titre"])}</a></li>' if ok_url(c.get("url")) else f'<li>{e(c.get("date_limite", ""))} : {e(c["titre"])}</li>') for c in calls)
  ld = {"@context": "https://schema.org", "@type": "Periodical", "name": j["t"], "url": BASE + "revue/" + name}
  if j.get("is"): ld["issn"] = j["is"]
  if j.get("pub"): ld["publisher"] = {"@type": "Organization", "name": j["pub"]}
  if ok_url(j.get("url")): ld["sameAs"] = out_url(j["url"])
  site = f'<p><a href="{e(out_url(j["url"]))}" rel="noopener noreferrer">Site de la revue</a></p>' if ok_url(j.get("url")) else ""
  page = head(title, desc, f"{BASE}revue/{name}", robots, f'\n<script type="application/ld+json">{ld_json(ld)}</script>') + f"""{NAV}
<h1>{e(j['t'])}</h1>
<p>{e(j.get('pub') or '')}{' · ISSN ' + e(' / '.join(j.get('is') or [])) if j.get('is') else ''}</p>
<p>{''.join(f'<span class="b">{e(r)}</span>' for r in ranks)}</p>
{f'<p class="warn">Remarque : {e(j["nt"])}</p>' if j.get("nt") else ''}
<h2>Consignes aux auteurs : l'essentiel</h2>
{('<table>' + ''.join(f'<tr><th>{e(l)}</th><td>{e(v)}</td></tr>' for l, v in rows) + '</table>') if rows else "<p>Consignes aux auteurs non trouvées sur la page de la revue : voir le site officiel.</p>"}
{f'<p>Source : <a href="{e(out_url(g["page"]))}" rel="noopener noreferrer">page officielle</a>, relevée le {e(g.get("verifie_le",""))}. Une case absente veut dire « non trouvé ».</p>' if ok_url(g.get('page')) else ''}
{('<h2>La revue en bref</h2><table>' + ''.join(f'<tr><th>{e(l)}</th><td>{e(v)}</td></tr>' for l, v in facts) + '</table>') if facts else ''}
{site}
{f'<h2>Appels à contributions ouverts</h2><ul>{calls}</ul>' if calls else ''}
<p><a class="btn" href="{BASE}#revue={i}">Ouvrir la fiche complète dans l'Atlas</a></p>
<p><a href="{BASE}revue/index.html">Toutes les revues de l'Atlas, de A à Z</a></p>
</body></html>"""
  open(os.path.join(SITE, "revue", name), "w").write(page)
  first = unicodedata.normalize("NFKD", re.sub(r"^(the|la|le|les|l')\s*", "", j["t"].strip(), flags=re.I)).encode("ascii", "ignore").decode()[:1].upper()
  index[first if first.isalpha() else "#"].append((j["t"], name, robots.startswith("index")))

# Index statique de toutes les revues, groupées par lettre (liens vers chaque page)
letters = sorted(index, key=lambda x: (x == "#", x))
body = "".join(f'<h2 id="l-{e(L)}">{e(L)}</h2><ul class="idx">' + "".join(f'<li><a href="{e(n)}">{e(t)}</a></li>' for t, n, _ in sorted(index[L], key=lambda x: x[0].lower())) + "</ul>" for L in letters)
idx = head("Toutes les revues de l'Atlas, de A à Z | Atlas Journaux",
           f"Liste alphabétique des {len(J)} revues de l'Atlas Journaux : consignes aux auteurs, classements (FNEGE, AJG, ABDC, FT50, Scopus) et frais.",
           f"{BASE}revue/index.html", "index,follow") + f"""{NAV}
<h1>Toutes les revues de l'Atlas, de A à Z</h1>
<p>{len(J)} revues. Chaque lien ouvre une page résumée (consignes aux auteurs, classements, frais).</p>
<p>{' '.join(f'<a href="#l-{e(L)}">{e(L)}</a>' for L in letters)}</p>
{body}
</body></html>"""
open(os.path.join(SITE, "revue", "index.html"), "w").write(idx)
open(os.path.join(SITE, "sitemap.xml"), "w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
    + "".join(f"<url><loc>{e(u)}</loc><lastmod>{d}</lastmod></url>" for u, d in urls) + "</urlset>")
open(os.path.join(SITE, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\nSitemap: {BASE}sitemap.xml\n")
print(len(J), "pages,", thin, "en noindex (trop peu d'informations),", len(urls), "adresses dans le sitemap")

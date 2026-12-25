# Génère une page statique par revue (référencement Google) + sitemap.xml + robots.txt
# Usage : python3 pages_revues.py <dossier_site_publié>   (ex. le clone de googGPT/atlas-journaux)
import json, re, sys, html, os, unicodedata
SITE = sys.argv[1]
BASE = "https://googgpt.github.io/atlas-journaux/"
J = json.load(open(os.path.join(SITE, "data/journaux.json")))["J"]
G = json.load(open(os.path.join(SITE, "data/guides.json")))
try: A = json.load(open(os.path.join(SITE, "data/appels.json")))["appels"]
except Exception: A = {}
LAB = [("mots_max","Longueur maximale (mots)"),("pages_max","Longueur maximale (pages)"),("resume_mots","Résumé (mots max.)"),("mots_cles","Mots-clés"),
  ("references","Style de références"),("evaluation","Évaluation"),("frais_soumission","Frais de soumission"),("apc","APC (libre accès)"),
  ("modele_acces","Modèle d'accès"),("taux_acceptation","Taux d'acceptation"),("systeme_soumission","Système de soumission"),
  ("highlights","Highlights"),("resume_graphique","Résumé graphique"),("ia","IA générative"),("donnees","Données"),("statut_revue","Statut de la revue")]
DJ = [("premiere_decision_j","1re décision (jours)"),("decision_apres_revue_j","Décision après évaluation (jours)"),("acceptation_j","Soumission → acceptation (jours)"),("publication_en_ligne_j","Acceptation → en ligne (jours)")]
e = lambda s: html.escape(str(s))
# Sécurité : un lien n'est écrit que s'il commence par http:// ou https:// (jamais javascript:, data:, ni adresse relative).
ok_url = lambda u: bool(re.match(r"^https?://[^\s\"'<>`\\]+$", str(u or "").strip(), re.I))
# Ces pages n'ont aucun script : la politique de sécurité interdit tout script, toute image externe et tout formulaire.
CSP = "default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'"
def slug(t):
  t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()
  return re.sub(r"[^a-z0-9]+", "-", t).strip("-")[:70]
os.makedirs(os.path.join(SITE, "revue"), exist_ok=True)
urls = [BASE]
for j in J:
  i = j["i"]; g = G.get(str(i), {}); name = f"{i}-{slug(j['t'])}.html"; urls.append(BASE + "revue/" + name)
  ranks = [x for x in [j.get("ft") and "FT50", j.get("fn") and f"FNEGE {j['fn']}", j.get("ajg") and f"AJG {j['ajg']}", j.get("abdc") and f"ABDC {j['abdc']}", j.get("q") and f"Scopus {j['q']}"] if x]
  rows = [(l, g[k]) for k, l in LAB if g.get(k) not in (None, "")]
  # « aucun mentionné » = la page n'en parle pas : on le dit, pour ne pas laisser croire à une gratuité confirmée
  rows = [(l, "aucun mentionné sur la page de la revue (à confirmer)" if v == "aucun mentionné" else v) for l, v in rows]
  # une limite sous 2 000 mots concerne presque toujours un autre format que l'article
  rows = [(l, f"{v} (limite basse : concerne peut-être un autre format)" if l == "Longueur maximale (mots)" and isinstance(v, int) and v < 2000 else v) for l, v in rows]
  rows += [(l, (g.get("delais_jours") or {}).get(k)) for k, l in DJ if (g.get("delais_jours") or {}).get(k) is not None]
  desc_bits = ranks[:3] + [f"{g['mots_max']} mots max." if isinstance(g.get("mots_max"), int) and g["mots_max"] >= 2000 else None, g.get("evaluation"), f"frais : {g['frais_soumission']}" if g.get("frais_soumission") and g["frais_soumission"] != "aucun mentionné" else None]
  desc = f"{j['t']} : classements, consignes aux auteurs et frais. " + " · ".join(x for x in desc_bits if x)
  calls = "".join((f'<li>{e(c["date_limite"])} : <a href="{e(c["url"].strip())}" rel="noopener noreferrer">{e(c["titre"])}</a></li>' if ok_url(c.get("url")) else f'<li>{e(c["date_limite"])} : {e(c["titre"])}</li>') for c in A.get(str(i), []))
  page = f"""<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="{CSP}"><meta name="referrer" content="strict-origin-when-cross-origin"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(j['t'])} : consignes aux auteurs, classements, frais | Atlas Journaux</title>
<meta name="description" content="{e(desc[:300])}"><link rel="canonical" href="{BASE}revue/{name}">
<style>body{{font-family:system-ui,sans-serif;max-width:820px;margin:2em auto;padding:0 1em;line-height:1.6;color:#1d2433}}table{{border-collapse:collapse;width:100%}}td,th{{border-bottom:1px solid #e3e6ee;padding:6px;text-align:left}}th{{width:45%;color:#5b6475;font-weight:500}}.b{{display:inline-block;background:#eef1f8;border-radius:99px;padding:2px 10px;margin:2px;font-size:14px}}a.btn{{display:inline-block;background:#2b4a8b;color:#fff;padding:9px 16px;border-radius:10px;text-decoration:none}}</style></head><body>
<p><a href="{BASE}">Atlas Journaux</a></p>
<h1>{e(j['t'])}</h1>
<p>{e(j.get('pub') or '')}{' · ISSN ' + e(' / '.join(j.get('is') or [])) if j.get('is') else ''}</p>
<p>{''.join(f'<span class="b">{e(r)}</span>' for r in ranks)}</p>
<h2>Consignes aux auteurs : l'essentiel</h2>
{('<table>' + ''.join(f'<tr><th>{e(l)}</th><td>{e(v)}</td></tr>' for l, v in rows) + '</table>') if rows else '<p>Consignes non trouvées.</p>'}
{f'<p>Source : <a href="{e(g["page"].strip())}" rel="noopener noreferrer">page officielle</a>, relevée le {e(g.get("verifie_le",""))}. Une case absente veut dire « non trouvé ».</p>' if ok_url(g.get('page')) else ''}
{f'<h2>Appels à contributions ouverts</h2><ul>{calls}</ul>' if calls else ''}
<p><a class="btn" href="{BASE}#revue={i}">Ouvrir la fiche complète dans l'Atlas</a></p>
</body></html>"""
  open(os.path.join(SITE, "revue", name), "w").write(page)
open(os.path.join(SITE, "sitemap.xml"), "w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(f"<url><loc>{e(u)}</loc></url>" for u in urls) + "</urlset>")
open(os.path.join(SITE, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\nSitemap: {BASE}sitemap.xml\n")
print(len(urls) - 1, "pages")

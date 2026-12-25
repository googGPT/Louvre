# Récupère la fiche OpenAlex du jour (ISSN, éditeur, site, APC, DOAJ) de chaque revue de site/data/journaux.json
# et l'écrit dans guides/cache_openalex.json. Ce cache sert à guides/nettoyage.py quand work/enriched.json
# (produit par enrich.py pendant update.sh) n'est pas disponible. Aucune adresse e-mail n'est envoyée.
# Usage : python3 guides/cache_openalex.py        (une requête par lot de 50 revues, ~1 minute)
import json, os, sys, time, urllib.request                       # lecture/écriture JSON, chemins, pause, requêtes HTTP
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # dossier du dépôt
OUT = os.path.join(BASE, "guides/cache_openalex.json")           # fichier de cache
FIELDS = "id,display_name,alternate_titles,issn,issn_l,host_organization_name,homepage_url,apc_usd,is_in_doaj,is_oa"   # champs utiles

def get(url, tries=4):                                           # requête avec quelques nouvelles tentatives
    for k in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=40) as r: return json.load(r)
        except Exception:
            time.sleep(2 + 3 * k)                                 # attente croissante avant de réessayer
    return None

def main():
    J = json.load(open(os.path.join(BASE, "site/data/journaux.json")))["J"]   # fiches du site
    ids = sorted({j["oaid"] for j in J if j.get("oaid")})        # identifiants OpenAlex (S…)
    src, fails = {}, 0
    for k in range(0, len(ids), 50):                              # lots de 50 identifiants
        chunk = "|".join(ids[k:k + 50])
        res = get(f"https://api.openalex.org/sources?filter=ids.openalex:{chunk}&per-page=50&select={FIELDS}")
        if res is None: fails += 1; continue                      # lot perdu : on le signale à la fin
        for s in res.get("results", []):
            src[s["id"].rsplit("/", 1)[-1]] = {f: s.get(f) for f in FIELDS.split(",") if f != "id"}
        time.sleep(0.15)                                          # politesse envers l'API
    if fails or len(src) < 0.9 * len(ids):                        # garde-fou : ne pas écraser un bon cache par un cache incomplet
        sys.exit(f"Cache incomplet ({len(src)}/{len(ids)}, {fails} lots en échec) : fichier non écrit.")
    json.dump({"date": time.strftime("%Y-%m-%d"), "src": src}, open(OUT, "w"), ensure_ascii=False, separators=(",", ":"))
    print(len(src), "fiches OpenAlex en cache ->", OUT)

if __name__ == "__main__":
    main()

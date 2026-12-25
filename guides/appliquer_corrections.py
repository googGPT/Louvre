# Applique guides/corrections_acces.json à site/data/journaux.json et site/data/guides.json.
# À lancer après build_data.py (update.sh le fait). Peut être relancé sans risque : le résultat est le même.
import json, os, sys                                              # lecture des fichiers JSON et des chemins
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # dossier du dépôt
C = json.load(open(os.path.join(BASE, "guides/corrections_acces.json")))   # corrections vérifiées
PJ = os.path.join(BASE, "site/data/journaux.json"); PG = os.path.join(BASE, "site/data/guides.json")
D = json.load(open(PJ)); G = json.load(open(PG)); n = 0           # données du site
for i, c in C["revues"].items():                                  # une correction par revue
    j = D["J"][int(i)]
    if j["t"] != c["t"]:                                          # garde-fou : le numéro doit toujours désigner la même revue
        sys.exit(f"Titre inattendu pour {i} : {j['t']} (attendu : {c['t']}). Corriger corrections_acces.json.")
    for k in ("oa", "apc"):                                       # champs de la fiche revue
        if k in c: j[k] = c[k]
    j["av"] = c["src"] + " (vérifié le " + C["verifie_le"] + ")"  # source affichée sur la fiche
    for k, v in c.get("guide", {}).items(): G[i][k] = v           # champs de la fiche « consignes »
    n += 1
for j in D["J"]:                                                  # ISSN répété deux fois dans la même fiche : on n'en garde qu'un
    if j.get("is"): j["is"] = list(dict.fromkeys(j["is"]))
D["meta"]["sources"]["Contrôle des accès"] = "DOAJ et OpenAlex, " + C["verifie_le"] + f" ({n} revues corrigées)"
json.dump(D, open(PJ, "w"), ensure_ascii=False, separators=(",", ":"))
json.dump(G, open(PG, "w"), ensure_ascii=False, separators=(",", ":"))
print(n, "corrections appliquées")

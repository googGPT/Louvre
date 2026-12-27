"""Rejoue les APC des listes officielles des éditeurs (Elsevier, Wiley, Sage, Springer Nature) sur site/data/journaux.json.

Pourquoi : ces 897 montants ont été relevés à la main dans les listes de prix des éditeurs (guides/listes_apc/) et écrits
directement dans journaux.json en décembre 2026. Or update.sh reconstruit journaux.json à partir d'OpenAlex : sans ce script,
la mise à jour complète remplacerait ces montants officiels par ceux d'OpenAlex (souvent plus anciens) et effacerait les
lignes « APC Elsevier / Wiley / Sage / Springer Nature » du tableau des sources.

Le registre guides/apc_officiels.json garde, par numéro de revue : le titre (garde-fou), le montant et la liste d'origine.
Relançable sans risque : le résultat est le même. À lancer après build_data.py et guides/ancrage.py, avant
appliquer_corrections.py (les corrections vérifiées à la main restent prioritaires).

Usage : python3 guides/apc_officiels.py [dossier_data]
Quand un éditeur publie une nouvelle liste : mettre à jour les montants du registre (et la date de la source), puis relancer.
"""
import json, os, sys, datetime                                                    # bibliothèques standard uniquement

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))                # dossier du dépôt
DATA = sys.argv[1] if len(sys.argv) > 1 else os.path.join(BASE, "site", "data")    # dossier des données du site
PJ = os.path.join(DATA, "journaux.json")
R = json.load(open(os.path.join(BASE, "guides", "apc_officiels.json"), encoding="utf-8"))   # registre des montants officiels
D = json.load(open(PJ, encoding="utf-8")); J = D["J"]

n = 0                                                                             # nombre de montants remis
for i, r in R["revues"].items():
    j = J[int(i)] if int(i) < len(J) else None
    if j is None or j["t"] != r["t"]:                                             # garde-fou : le numéro doit désigner la même revue
        sys.exit(f"Titre inattendu pour le n° {i} : {j and j['t']} (attendu : {r['t']}). Lancer guides/ancrage.py, ou corriger apc_officiels.json.")
    if j.get("apc") != r["apc"]:
        j["apc"] = r["apc"]; n += 1                                               # montant officiel remis
for k, v in R["sources"].items():
    D["meta"].setdefault("sources", {})[k] = v                                    # lignes du tableau « Sources »
tmp = PJ + ".tmp"                                                                 # écriture en deux temps (jamais de fichier à moitié écrit)
with open(tmp, "w", encoding="utf-8") as f:
    json.dump(D, f, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
os.replace(tmp, PJ)
print(f"APC officiels : {len(R['revues'])} revues au registre, {n} montant(s) remis.")
age = (datetime.date.today() - datetime.date.fromisoformat(R["releve_le"])).days   # ancienneté du relevé
if age > 400:
    print(f"ATTENTION : listes de prix relevées il y a {age} jours ({R['releve_le']}) : télécharger les listes de l'année en cours.")

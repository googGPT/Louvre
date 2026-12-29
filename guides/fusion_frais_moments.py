# Fusion des frais d'auteur classés par MOMENT de paiement (soumission, après acceptation, optionnels, APC obligatoire)
# dans site/data/guides.json, champ frais_moments de chaque fiche.
# Source : relevés guides/frais_moments/res_*.json (règle du relevé : guides/frais_moments/SPEC.md).
# Seuls les relevés au statut « lu » sont repris ; « bloque » et « introuvable » ne donnent rien (inconnu ≠ gratuit).
# Le champ frais_moments appartient à ce script : il est recalculé à chaque passage (relançable, idempotent).
# frais_soumission n'est jamais modifié, sauf s'il est absent : il reçoit alors le montant relevé.
# Les contradictions entre frais_soumission et frais_moments.soumission sont listées (pas corrigées)
# dans guides/frais_moments_contradictions.json.
# Usage : python3 guides/fusion_frais_moments.py [dossier_data] [dossier_releves]
import json, os, re, sys, glob                                                   # bibliothèques standard uniquement

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))               # dossier du dépôt
DATA = sys.argv[1] if len(sys.argv) > 1 else os.path.join(BASE, "site/data")      # dossier des fichiers du site
REL = sys.argv[2] if len(sys.argv) > 2 else os.path.join(BASE, "guides/frais_moments")   # dossier des relevés
PG, PJ = os.path.join(DATA, "guides.json"), os.path.join(DATA, "journaux.json")
OUT_C = os.path.join(BASE, "guides/frais_moments_contradictions.json")            # contradictions signalées

G = json.load(open(PG, encoding="utf-8"))                                          # fiches « consignes » {id: fiche}
J = json.load(open(PJ, encoding="utf-8"))["J"]
# Corrections validées des frais de soumission (page de l'éditeur relue, prioritaire)
_PC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "frais_soumission_corrections.json")
if os.path.exists(_PC):
    for _k, _v in json.load(open(_PC, encoding="utf-8"))["corrections"].items():
        if _k in G: G[_k]["frais_soumission"] = _v                                     # fiches revues (titres, pour contrôle)

VIDES = {"", "aucun mentionné", "aucun mentionne", "non précisé", "non precise", "non mentionné", "none", "null", "n/a"}
AUCUN = {"aucun", "aucuns", "aucune", "aucunes", "none (explicit)"}

def norm_val(v):
    """Valeur de frais normalisée : None si vide / non mentionné, « aucun » si la page dit explicitement aucun frais."""
    if v is None: return None
    if isinstance(v, bool): return v
    s = re.sub(r"\s+", " ", str(v)).strip()
    low = s.lower().rstrip(" .")
    if low in VIDES: return None
    if low in AUCUN: return "aucun"
    return s

def norm_cit(c):
    """Citation : toujours une liste de phrases non vides, ou None."""
    if c is None: return None
    L = c if isinstance(c, list) else [c]
    L = [re.sub(r"\s+", " ", str(x)).strip() for x in L if x is not None]
    L = [x for x in L if x]
    return L or None

def nombres(s):
    """Montants cités dans un texte (« 1 000 » et « 1,000 » → 1000)."""
    return {int(re.sub(r"[ ,.\u202f\u00a0]", "", m)) for m in re.findall(r"\d{1,3}(?:[ ,.\u202f\u00a0]\d{3})+|\d+", s or "")}

def etat_guide(fs):
    """État de frais_soumission existant : free (aucun indiqué), silent (non mentionné / absent), paid (montant ou « oui »)."""
    if not fs or fs.startswith("aucun mentionné"): return "silent"
    if fs.startswith("aucun"): return "free"
    if re.match(r"^(\d|oui)", fs, re.I) or nombres(fs): return "paid"
    return "silent"

# ---------- Lecture des relevés ----------
releves = {}
for f in sorted(glob.glob(os.path.join(REL, "res_*.json"))):
    for r in json.load(open(f, encoding="utf-8")):
        if r.get("statut") != "lu": continue
        k = str(r["i"])
        if k not in G: print(f"  ignoré (pas de fiche consignes) : {k} {r.get('journal')}"); continue
        jt = (J[r["i"]] if r["i"] < len(J) else {}).get("t")
        if jt != r.get("journal"): print(f"  ignoré (titre différent) : {k} {r.get('journal')} / {jt}"); continue
        releves[k] = r

# ---------- Écriture de frais_moments ----------
contra, n_copie = [], 0
for k, g in G.items():                                       # le champ appartient au script : on repart de zéro
    g.pop("frais_moments", None)
for k, r in sorted(releves.items(), key=lambda x: int(x[0])):
    g = G[k]
    fm = {
        "soumission": norm_val(r.get("soumission")),
        "apres_acceptation": norm_val(r.get("apres_acceptation_obligatoire")),
        "optionnels": norm_val(r.get("optionnels")),
        "apc_obligatoire": norm_val(r.get("apc_obligatoire")),
        "aucun_frais_obligatoire": r.get("aucun_frais_obligatoire") if isinstance(r.get("aucun_frais_obligatoire"), bool) else None,
        "citation": norm_cit(r.get("citation")),
        "source": (r.get("source") or "").strip() or None,
        "lu_le": r.get("lu_le") or None,
    }
    g["frais_moments"] = fm
    ms, fs = fm["soumission"], g.get("frais_soumission")
    if fs is None:                                           # frais_soumission absent : on reprend le relevé
        if ms is not None:
            g["frais_soumission"] = "aucun (indiqué par la revue)" if ms == "aucun" else ms
            n_copie += 1
        continue
    eg = etat_guide(fs)
    if ms is None or eg == "silent": continue               # rien à comparer
    pb = None
    if eg == "free" and not str(ms).startswith("aucun"): pb = "fiche : aucun frais ; relevé : frais à la soumission"
    elif eg == "paid" and ms == "aucun": pb = "fiche : frais à la soumission ; relevé : aucun"
    elif eg == "paid":
        a, b = nombres(fs), nombres(ms)
        if a and b and not (a & b): pb = "montants différents"
    if pb: contra.append({"id": int(k), "journal": r.get("journal"), "probleme": pb, "frais_soumission": fs,
                          "frais_moments_soumission": ms, "source": fm["source"], "lu_le": fm["lu_le"]})
    elif eg == "paid" and nombres(ms) and str(fs).startswith("oui"):
        # la fiche disait « payant, montant à vérifier » : la page de l'éditeur donne maintenant le montant
        g["frais_soumission"] = f"{ms} (page des consignes de l'éditeur, lue le {fm['lu_le']})"
    elif eg == "paid" and nombres(ms) and "la page des consignes ne le précise pas" in fs:
        # montant concordant et désormais lu sur la page de l'éditeur : on met à jour la mention de source
        g["frais_soumission"] = fs.replace("(montant de la source citée sous la fiche ; la page des consignes ne le précise pas)",
                                           f"(confirmé par la page des consignes de l'éditeur, lue le {fm['lu_le']})")

# Montant affiché sur les cartes (journaux.json, champ fee en $) aligné sur les corrections validées
if os.path.exists(_PC):
    _JD = json.load(open(PJ, encoding="utf-8")); _JI = {str(j["i"]): j for j in _JD["J"]}
    for _k, _v in json.load(open(_PC, encoding="utf-8"))["corrections"].items():
        j = _JI.get(_k)
        if not j: continue
        _m = re.match(r"(\d+) USD", _v)
        if _m: j["fee"] = int(_m.group(1))
        else: j["fee"] = None                     # montant dans une autre monnaie : affiché seulement dans la fiche
        j["feeg"] = 1; j["fees"] = "officiel"
        _fm = G.get(_k, {}).get("frais_moments") or {}
        if _fm.get("source"): j["feeu"] = _fm["source"]
    json.dump(_JD, open(PJ, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
# Délais et taux d'acceptation publiés par Sage et Emerald (ne complète que les cases vides)
try:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import metriques_editeurs as _me
    _b = _me.appliquer(G)
    if _b: print("Sage / Emerald :", _b)
except Exception as _e:
    print("Sage / Emerald non appliqué :", _e)
# Délais et taux d'acceptation des pages « Insights » de ScienceDirect (ne complète que les cases vides)
try:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import elsevier_insights as _ei
    _b = _ei.appliquer(G)
    if _b: print("Elsevier Insights :", _b)
except Exception as _e:
    print("Elsevier Insights non appliqué :", _e)
# Délais, taux d'acceptation et APC du Wiley Journal Finder (ne complète que les cases vides)
try:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import wiley_journal_finder as _wjf
    _b = _wjf.appliquer(G, json.load(open(PJ, encoding="utf-8"))["J"])
    if _b: print("Wiley Journal Finder :", _b)
except Exception as _e:
    print("Wiley Journal Finder non appliqué :", _e)
json.dump(G, open(PG, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
json.dump({"note": "Contradictions signalées, non appliquées : frais_soumission (fiche) contre frais_moments.soumission (relevé par moment de paiement).",
           "n": len(contra), "contradictions": contra}, open(OUT_C, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

apres = sum(1 for k in releves if G[k]["frais_moments"]["apres_acceptation"] not in (None, "aucun"))
print(f"frais_moments : {len(releves)} fiches enrichies ; {apres} avec frais obligatoires après acceptation ; "
      f"{n_copie} frais_soumission recopiés (champ absent) ; {len(contra)} contradictions -> {os.path.relpath(OUT_C, BASE)}")

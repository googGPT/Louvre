"""Ancrage des numéros de revues : chaque revue garde le même numéro (champ « i ») d'une mise à jour à l'autre.

Pourquoi : les fiches de consignes (guides.json), les appels (appels.json), les corrections d'accès, les frais relevés et
les pages par revue (revue/<numéro>-...) sont rangés PAR NUMÉRO. Or merge.py numérote les revues dans l'ordre des fichiers
de classement : une seule revue ajoutée ou retirée dans une nouvelle édition (ABDC, FNEGE, AJG) décalerait tous les numéros
suivants, et des milliers de fiches se retrouveraient attachées à la mauvaise revue, sans message d'erreur.

Ce script compare site/data/journaux.json à la référence guides/ancrage.json (numéro -> titre + ISSN) :
  - même ordre : rien à faire ;
  - ordre différent : il renumérote journaux.json pour que chaque revue connue retrouve son numéro ; les nouvelles revues
    reçoivent les numéros suivants (à la fin) ;
  - une revue connue a disparu : il s'arrête avec la liste (décision humaine : changement de titre, ou vrai retrait).

Usage (depuis la racine du dépôt) :
  python3 guides/ancrage.py                 vérifie et, si besoin, renumérote (lancé par update.sh juste après build_data.py)
  python3 guides/ancrage.py --verifie       vérifie sans rien modifier (code de retour 1 si un écart existe)
  python3 guides/ancrage.py --enregistrer   enregistre l'état actuel comme nouvelle référence (fin de update.sh)
  Option : --data <dossier> (par défaut site/data), --ancre <fichier> (par défaut guides/ancrage.json).
"""
import json, os, re, sys, unicodedata                                              # bibliothèques standard uniquement

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))                 # dossier du dépôt


def norm(t):
    """Titre comparable : minuscules, sans accents, sans ponctuation, sans « the » ni « and »."""
    t = unicodedata.normalize("NFD", str(t or "").lower().replace("&", " and "))   # sépare les accents des lettres
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")                   # retire les accents
    t = re.sub(r"[^a-z0-9]+", " ", t)                                              # ponctuation -> espace
    return " ".join(w for w in t.split() if w not in ("the", "and"))               # mots vides retirés


def charger(p):
    """Lit un fichier JSON en UTF-8."""
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def ecrire(p, obj, **kw):
    """Écrit un fichier JSON en deux temps (fichier temporaire puis remplacement) : jamais de fichier à moitié écrit."""
    tmp = p + ".tmp"                                                               # fichier provisoire à côté du vrai
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, **kw)
    os.replace(tmp, p)                                                             # remplacement atomique


def apparier(ancre, J):
    """Retrouve, pour chaque revue de la référence, sa position dans la nouvelle liste J.

    Renvoie (pos, perdues, ambigues) : pos = {ancien numéro: position dans J}, perdues = anciens numéros introuvables,
    ambigues = anciens numéros qui correspondent à plusieurs revues nouvelles (on ne devine pas).
    """
    par_issn, par_titre = {}, {}                                                   # index des nouvelles revues
    for k, j in enumerate(J):
        for s in j.get("is") or []:
            par_issn.setdefault(s, set()).add(k)                                   # un ISSN -> positions qui le portent
        par_titre.setdefault(norm(j.get("t")), set()).add(k)                       # un titre normalisé -> positions
    pos, perdues, ambigues, pris = {}, [], [], set()
    for passe in ("issn", "titre"):                                                # 1re passe : ISSN (sûr) ; 2e passe : titre
        for a in ancre:
            i = a["i"]
            if i in pos: continue                                                  # déjà retrouvée par ISSN
            if passe == "issn":
                cand = set().union(*[par_issn.get(s, set()) for s in a.get("is") or []]) if a.get("is") else set()
                if len(cand) > 1:                                                  # plusieurs revues partagent ces ISSN : départager par le titre
                    cand = {k for k in cand if norm(J[k].get("t")) == norm(a["t"])} or cand
            else:
                cand = par_titre.get(norm(a["t"]), set())
            cand = cand - pris                                                     # une nouvelle revue ne sert qu'une fois
            if len(cand) == 1:
                k = next(iter(cand)); pos[i] = k; pris.add(k)
            elif len(cand) > 1 and passe == "titre":
                ambigues.append(i)
    perdues = [a["i"] for a in ancre if a["i"] not in pos and a["i"] not in ambigues]
    return pos, perdues, ambigues


def main(argv):
    opt = lambda nom, defaut: argv[argv.index(nom) + 1] if nom in argv else defaut  # lecture d'une option « --nom valeur »
    data = opt("--data", os.path.join(BASE, "site", "data"))                       # dossier des données du site
    p_ancre = opt("--ancre", os.path.join(BASE, "guides", "ancrage.json"))         # fichier de référence
    pj = os.path.join(data, "journaux.json")
    D = charger(pj); J = D["J"]

    if "--enregistrer" in argv:                                                    # nouvelle référence = état actuel
        assert all(j["i"] == k for k, j in enumerate(J)), "journaux.json : le champ i ne suit pas la position"
        ecrire(p_ancre, {"note": "Référence des numéros de revues (voir guides/ancrage.py). Ne pas modifier à la main.",
                         "n": len(J), "revues": [{"i": j["i"], "t": j["t"], "is": j.get("is") or []} for j in J]}, separators=(",", ":"))
        print(f"Ancrage enregistré : {len(J)} revues -> {os.path.relpath(p_ancre, BASE)}")
        return 0

    if not os.path.exists(p_ancre):
        print("Pas de référence d'ancrage : lancer une fois « python3 guides/ancrage.py --enregistrer ».")
        return 1
    ancre = charger(p_ancre)["revues"]
    pos, perdues, ambigues = apparier(ancre, J)
    if perdues or ambigues:                                                        # on ne devine jamais : arrêt et liste
        print(f"ANCRAGE IMPOSSIBLE : {len(perdues)} revue(s) connue(s) introuvable(s), {len(ambigues)} ambiguë(s).")
        titre = {a["i"]: a for a in ancre}
        for i in (perdues + ambigues)[:40]:
            print(f"  n° {i} : {titre[i]['t']}  {titre[i].get('is') or ''}" + ("  (plusieurs candidates)" if i in ambigues else ""))
        print("Que faire : si la revue a changé de titre ou d'ISSN, corriger merge.py (MANUAL / alias) pour qu'elle garde l'un des deux ;\n"
              "si elle a vraiment quitté tous les classements, décider à la main du sort de sa fiche, puis relancer.")
        return 1
    identique = all(pos[a["i"]] == a["i"] for a in ancre) and all(j["i"] == k for k, j in enumerate(J))
    nouvelles = [k for k in range(len(J)) if k not in set(pos.values())]            # revues absentes de la référence
    if identique:
        print(f"Ancrage : {len(ancre)} revues à leur numéro" + (f", {len(nouvelles)} nouvelle(s) à la fin" if nouvelles else "") + ".")
        return 0
    deplacees = sum(1 for a in ancre if pos[a["i"]] != a["i"])
    print(f"Ancrage : {deplacees} revue(s) ont changé de position, {len(nouvelles)} nouvelle(s).")
    if "--verifie" in argv:
        return 1
    n0 = max(a["i"] for a in ancre) + 1                                            # premier numéro libre
    if sorted(a["i"] for a in ancre) != list(range(n0)):
        print("Référence d'ancrage incomplète (numéros manquants) : arrêt."); return 1
    out = [None] * (n0 + len(nouvelles))
    for a in ancre: out[a["i"]] = J[pos[a["i"]]]                                    # revue connue : son ancien numéro
    for d, k in enumerate(nouvelles): out[n0 + d] = J[k]                            # nouvelle revue : numéro suivant
    for k, j in enumerate(out): j["i"] = k                                          # le champ i suit la position
    D["J"] = out
    if isinstance(D.get("meta"), dict) and "n" in D["meta"]: D["meta"]["n"] = len(out)
    ecrire(pj, D, separators=(",", ":"), allow_nan=False)
    print(f"journaux.json renuméroté : {len(ancre)} revues ont retrouvé leur numéro, {len(nouvelles)} nouvelle(s) numérotée(s) de {n0} à {len(out) - 1}.")
    print("Attention : corpus.json et corpus-index.txt écrits par build_data.py portent encore l'ancienne numérotation ;"
          " build/reconstruire.sh (étape suivante de update.sh) les refait avec la bonne.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

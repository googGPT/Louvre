"""Contrôle des données avant publication : compare l'ancien journaux.json au nouveau et refuse ce qui est anormal.

Sert à deux endroits :
  - mise à jour hebdomadaire (GitHub Actions) : python3 validation/controle_donnees.py <ancien journaux.json> site/data --hebdo
  - mise à jour complète (fin de update.sh)   : python3 validation/controle_donnees.py work/avant_journaux.json site/data

Ce qui BLOQUE (code de retour 1) :
  - fichier illisible, valeur NaN, numéro de revue (champ i) qui ne suit pas la position ;
  - nombre de revues qui bouge de plus de 3 % (mode complet) ou qui change tout court (mode --hebdo) ;
  - en mode --hebdo : un titre ou une note de classement (FNEGE, AJG, ABDC, FT50 et leurs anciennes éditions) qui change :
    la mise à jour de la semaine ne touche jamais aux classements ;
  - un indicateur hors bornes (pourcentage hors 0-100, valeur négative), ou plus de 10 % des revues qui perdent un indicateur ;
  - guides.json ou appels.json illisibles, ou rangés sous un numéro de revue qui n'existe pas.
Ce qui est seulement RAPPORTÉ : le nombre de valeurs ajoutées, retirées et modifiées pour chaque champ (pour repérer
une donnée saisie à la main qu'une reconstruction aurait effacée), et les appels à contributions échus.
Dans GitHub Actions, le rapport est aussi écrit dans le résumé de l'exécution (onglet « Summary »).
"""
import json, os, re, sys, collections, datetime                                   # bibliothèques standard uniquement

CLASSEMENTS = ("fn", "fnd", "fnv", "fn22", "fn19", "ajg", "ajg21", "ajg18", "ajgf", "abdc", "abdc22", "for", "ft", "ftx")   # champs des classements
INDICATEURS = ("cit2", "h", "nw", "oap", "wy", "y0", "sjr", "q", "apc")           # champs dont la disparition en masse est anormale
NOMS = {"fn": "FNEGE", "ajg": "AJG", "abdc": "ABDC", "ft": "FT50"}                # noms affichés dans le rapport


def lire(p):
    """Lit un JSON ; refuse la valeur NaN (elle casse le site : JSON.parse du navigateur ne la connaît pas)."""
    def interdit(x): raise ValueError(f"valeur {x} interdite dans {p}")
    with open(p, encoding="utf-8") as f:
        return json.load(f, parse_constant=interdit)


def controle(p_ancien, data, hebdo):
    err, rap = [], []                                                             # erreurs bloquantes, lignes du rapport
    try:
        A = lire(p_ancien)["J"]; D = lire(os.path.join(data, "journaux.json")); B = D["J"]
    except Exception as e:
        return [f"journaux.json illisible : {e}"], rap
    rap.append(f"Revues : {len(A)} avant, {len(B)} après.")
    if any(j.get("i") != k for k, j in enumerate(B)): err.append("le champ i ne suit plus la position des revues")
    if hebdo and len(A) != len(B): err.append(f"nombre de revues modifié par la mise à jour hebdomadaire : {len(A)} -> {len(B)}")
    if abs(len(B) - len(A)) > 0.03 * len(A): err.append(f"nombre de revues : {len(A)} -> {len(B)} (plus de 3 %)")

    # --- Classements : nombre de revues classées, puis comparaison revue par revue ---
    for k, nom in NOMS.items():
        na, nb = sum(1 for j in A if j.get(k)), sum(1 for j in B if j.get(k))
        rap.append(f"{nom} : {na} revues classées avant, {nb} après.")
    communes = min(len(A), len(B))
    titres = [k for k in range(communes) if A[k].get("t") != B[k].get("t")]
    notes = [(k, c) for k in range(communes) for c in CLASSEMENTS if A[k].get(c) != B[k].get(c)]
    if titres: rap.append(f"Titres modifiés : {len(titres)} (ex. « {A[titres[0]].get('t')} » -> « {B[titres[0]].get('t')} »).")
    if notes: rap.append(f"Notes de classement modifiées : {len(notes)} (ex. n° {notes[0][0]} {B[notes[0][0]].get('t')} : {notes[0][1]} {A[notes[0][0]].get(notes[0][1])} -> {B[notes[0][0]].get(notes[0][1])}).")
    if hebdo and notes: err.append(f"{len(notes)} note(s) de classement modifiée(s) : interdit dans la mise à jour hebdomadaire")
    if hebdo and len(titres) > 0.01 * len(A): err.append(f"{len(titres)} titres modifiés d'un coup (plus de 1 %)")

    # --- Champ par champ : valeurs ajoutées, retirées, modifiées ---
    champs = sorted({c for j in A for c in j} | {c for j in B for c in j})
    lignes = []
    for c in champs:
        aj = sum(1 for k in range(communes) if c not in A[k] and c in B[k])        # valeur apparue
        re_ = sum(1 for k in range(communes) if c in A[k] and c not in B[k])       # valeur disparue
        mo = sum(1 for k in range(communes) if c in A[k] and c in B[k] and A[k][c] != B[k][c])   # valeur changée
        if aj or re_ or mo: lignes.append((c, aj, re_, mo))
        avant = sum(1 for k in range(communes) if c in A[k])
        if c in INDICATEURS and avant >= 50 and re_ > 0.10 * avant:
            err.append(f"champ {c} : {re_} revues sur {avant} perdent leur valeur (plus de 10 %)")
    if lignes:
        rap.append("Champs modifiés (champ : ajoutées / retirées / changées) : " + " ; ".join(f"{c} : {a} / {r} / {m}" for c, a, r, m in lignes) + ".")
    else:
        rap.append("Aucune valeur modifiée dans les fiches des revues.")

    forts = [k for k in range(communes) if isinstance(A[k].get("h"), (int, float)) and isinstance(B[k].get("h"), (int, float)) and abs(B[k]["h"] - A[k]["h"]) > 0.3 * max(A[k]["h"], 10)]
    if forts:                                                                     # signalé, pas bloquant : OpenAlex corrige parfois ses propres données
        rap.append(f"Indice h modifié de plus de 30 % pour {len(forts)} revue(s) (ex. {B[forts[0]].get('t')} : {A[forts[0]]['h']} -> {B[forts[0]]['h']}) : variation venue d'OpenAlex, à regarder si le nombre est élevé.")

    # --- Bornes des indicateurs ---
    for j in B:
        for c in ("oap",):
            if c in j and not (0 <= j[c] <= 100): err.append(f"{j.get('t')} : {c} = {j[c]} hors 0-100"); break
        for c in ("cit2", "h", "nw", "wy", "apc", "sjr"):
            if c in j and (not isinstance(j[c], (int, float)) or isinstance(j[c], bool) or j[c] < 0): err.append(f"{j.get('t')} : {c} = {j[c]!r} invalide"); break
        if len(err) > 30: break
    if not isinstance(D.get("meta"), dict) or not re.match(r"^\d{4}-\d{2}-\d{2}$", str(D["meta"].get("built", ""))):
        err.append("meta.built absent ou mal formé (il sert de version au cache du corpus)")

    # --- Fiches de consignes et appels : lisibles, et rangés sous un numéro de revue existant ---
    try:
        G = lire(os.path.join(data, "guides.json"))
        hors = [k for k in G if not k.isdigit() or int(k) >= len(B)]
        if hors: err.append(f"guides.json : {len(hors)} fiche(s) sous un numéro de revue inexistant (ex. {hors[0]})")
        rap.append(f"Fiches de consignes : {len(G)}.")
    except Exception as e:
        err.append(f"guides.json illisible : {e}")
    try:
        P = lire(os.path.join(data, "appels.json")); auj = datetime.date.today().isoformat(); n = ech = 0
        for k, L in (P.get("appels") or {}).items():
            if not k.isdigit() or int(k) >= len(B): err.append(f"appels.json : numéro de revue inexistant ({k})"); continue
            for c in L:
                n += 1
                if not re.match(r"^\d{4}-\d{2}-\d{2}$", str(c.get("date_limite", ""))): err.append(f"appels.json : date mal formée ({c.get('date_limite')!r}, revue {k})")
                elif c["date_limite"] < auj: ech += 1
        age = (datetime.date.today() - datetime.date.fromisoformat(P["verifie_le"])).days if P.get("verifie_le") else None
        rap.append(f"Appels à contributions : {n - ech} ouverts, {ech} échus (masqués par le site), relevé du {P.get('verifie_le')}" + (f" (il y a {age} jours)." if age is not None else "."))
        if age is not None and age > 60: rap.append("⚠ Le relevé des appels a plus de 60 jours : il n'est pas automatique (pages d'éditeurs), à refaire à la main.")
    except Exception as e:
        err.append(f"appels.json illisible : {e}")
    for f in ("corpus.json",):                                                    # le corpus doit rester lisible (il n'est pas modifié chaque semaine)
        p = os.path.join(data, f)
        if os.path.exists(p):
            try:
                C = lire(p)
                if any(x[0] >= len(B) for x in C.get("jx", [])): err.append("corpus.json cite un numéro de revue inexistant")
            except Exception as e:
                err.append(f"{f} illisible : {e}")
    return err, rap


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 2: sys.exit(__doc__)
    err, rap = controle(args[0], args[1], "--hebdo" in sys.argv)
    titre = "Contrôle des données : " + ("REFUSÉ" if err else "OK")
    print(titre); [print(" -", l) for l in rap]; [print(" ✗", e) for e in err[:40]]
    resume = os.environ.get("GITHUB_STEP_SUMMARY")                                 # résumé affiché par GitHub Actions
    if resume:
        with open(resume, "a", encoding="utf-8") as f:
            f.write(f"## {titre}\n\n" + "\n".join(f"- {l}" for l in rap) + ("\n\n**Erreurs**\n\n" + "\n".join(f"- {e}" for e in err[:40]) if err else "") + "\n")
    sys.exit(1 if err else 0)

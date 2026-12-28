"""Délai jusqu'à la 1re décision, taux d'acceptation et APC des revues Wiley, d'après le Wiley Journal Finder.

Entrée : guides/wiley_journal_finder.json, relevé dans le navigateur sur https://www.wiley.com/en-us/journal-finder
(autorisation d'affichage transmise par l'auteur du site le 2026-12-28 ; chiffres attribués à Wiley, avec date et lien).
Appariement avec l'atlas par ISSN (l'adresse de la couverture contient l'ISSN électronique), sinon par titre exact.
Règle : une valeur relevée sur la page officielle de la revue n'est jamais remplacée ; le Journal Finder ne fait que
compléter les cases vides. Appelé par fusion_frais_moments.py, donc rejoué à chaque mise à jour.
"""
import json, os, re, unicodedata

D = os.path.dirname(os.path.abspath(__file__))
PW = os.path.join(D, "wiley_journal_finder.json")
PD = os.path.join(D, "wiley_journal_finder_details.json")   # fiches détaillées : rédaction, classement CAS, vues, liens


def norm(t):
    t = unicodedata.normalize("NFKD", t or "").encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", " ", t.replace("&", " and ")).strip()


def appliquer(G, J):
    """Complète G (fiches) avec les chiffres Wiley ; renvoie un petit bilan."""
    if not os.path.exists(PW):
        return None
    W = json.load(open(PW, encoding="utf-8"))
    date = W.get("releve_le", "")
    par_issn, par_titre = {}, {}
    for code, r in W["revues"].items():
        m = re.search(r"\(ISSN\)(\d{4}-?\d{3}[\dXx])", r.get("cover", ""))
        if m:
            par_issn[m.group(1).replace("-", "").upper()] = r
        par_titre[norm(r.get("titre"))] = r
    DET = json.load(open(PD, encoding="utf-8")) if os.path.exists(PD) else {}
    bilan = {"apparies": 0, "delai": 0, "taux": 0, "details": 0}
    for j in J:
        r = None
        for s in j.get("is") or []:
            r = par_issn.get(str(s).replace("-", "").upper())
            if r: break
        if r is None:
            r = par_titre.get(norm(j.get("t")))
        if r is None:
            continue
        g = G.get(str(j["i"]))
        if g is None:
            continue
        bilan["apparies"] += 1
        dj = g.get("delais_jours") or {}
        mj = re.match(r"(\d+)\s*day", r.get("delai", ""))
        ajout = []
        if mj and dj.get("premiere_decision_j") is None:
            dj["premiere_decision_j"] = int(mj.group(1)); g["delais_jours"] = dj; ajout.append("délai de 1re décision"); bilan["delai"] += 1
        mt = re.match(r"(\d+(?:\.\d+)?)\s*%", r.get("acc", ""))
        if mt and not g.get("taux_acceptation"):
            g["taux_acceptation"] = f"{mt.group(1)}%"; ajout.append("taux d'acceptation"); bilan["taux"] += 1
        g["wiley_jf"] = {k: r.get(k) for k in ("delai", "acc", "apc", "url")}
        g["wiley_jf"]["releve_le"] = date
        det = DET.get(r.get("url", "").rsplit("/", 1)[-1])
        if det:
            g["wiley_jf"].update({k: v for k, v in det.items() if v}); bilan["details"] += 1
        if ajout:
            note = f"Chiffres complétés depuis le Wiley Journal Finder ({', '.join(ajout).replace('taux d' + chr(39) + 'acceptation', 'taux de sélection')}), relevé le {date}"
            old = g.get("delais_note")
            g["delais_note"] = f"{old} · {note}" if isinstance(old, str) and old.strip() else note
    return bilan

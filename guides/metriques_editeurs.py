"""Délais et taux d'acceptation publiés par Sage et Emerald sur les pages de leurs revues.

Entrées (relevées dans le navigateur, avec l'autorisation des deux éditeurs transmise par l'auteur du site le 2026-12-29) :
  guides/sage_metrics.json    {"releve_le", "source", "revues": {id: {d1, pr, d3, d4, acc, code}}}
      page : https://journals.sagepub.com/overview-metric/<code>
      d1 = soumission → 1re décision ; pr = durée du 1er tour d'évaluation ; d3 = soumission → acceptation ;
      d4 = acceptation → mise en ligne ; acc = taux d'acceptation (%), médianes selon Sage.
  guides/emerald_metrics.json {"releve_le", "source", "revues": {id: {d1, d4, acc, c}}}
      page : https://www.emerald.com/<code>  (« Metrics snapshot »)
Règle : ne complète que les cases vides ; une valeur déjà relevée n'est jamais remplacée.
Appelé par fusion_frais_moments.py, donc rejoué à chaque mise à jour.
"""
import json, os

D = os.path.dirname(os.path.abspath(__file__))
SOURCES = {
    "sage": ("sage_metrics.json", "Sage", "page « Journal overview and metrics » de Sage",
             "https://journals.sagepub.com/overview-metric/{c}"),
    "emerald": ("emerald_metrics.json", "Emerald", "page de la revue sur le site d'Emerald (Metrics snapshot)",
                "https://www.emerald.com/{c}"),
}
CLES = {"d1": "premiere_decision_j", "d3": "acceptation_j", "d4": "publication_en_ligne_j"}


def _jours(v):
    try:
        return int(round(float(v)))
    except (TypeError, ValueError):
        return None


def appliquer(G):
    bilans = {}
    for cle, (fichier, nom, libelle, url) in SOURCES.items():
        p = os.path.join(D, fichier)
        if not os.path.exists(p):
            continue
        E = json.load(open(p, encoding="utf-8"))
        date = E.get("releve_le", "")
        b = {"revues": 0, "delais_ajoutes": 0, "taux_ajoutes": 0}
        for k, r in E["revues"].items():
            g = G.get(str(k))
            if g is None or r.get("err"):
                continue
            dj = g.get("delais_jours") or {}
            ajout = False
            for c, champ in CLES.items():
                v = _jours(r.get(c))
                if v is not None and dj.get(champ) is None:
                    dj[champ] = v; ajout = True
            if dj:
                g["delais_jours"] = dj
            if ajout:
                b["delais_ajoutes"] += 1
            if r.get("acc") and not g.get("taux_acceptation"):
                g["taux_acceptation"] = f"{r['acc']}%"; b["taux_ajoutes"] += 1; ajout = True
            code = r.get("code") or r.get("c")
            if ajout:
                if not g.get("delais_source"):
                    g["delais_source"] = f"{nom}, {libelle}, {date}"
                note = f"Chiffres complétés depuis la {libelle}, relevée le {date}"
                if code:
                    note += f" ({url.format(c=code)})"
                old = g.get("delais_note")
                if not (isinstance(old, str) and nom in old and "relevée le" in old):
                    g["delais_note"] = f"{old} · {note}" if isinstance(old, str) and old.strip() else note
            b["revues"] += 1
        bilans[nom] = b
    return bilans

"""Délais et taux d'acceptation des revues Elsevier, d'après les pages « Insights » de ScienceDirect.

Entrée : guides/elsevier_insights.json ({"releve_le": date, "revues": {id_atlas: {d1, d2, d3, d4, acc}}}),
relevé dans le navigateur sur https://www.sciencedirect.com/journal/<revue>/about/insights
(autorisation d'utilisation transmise par l'auteur du site le 2026-12-28 ; chiffres attribués à Elsevier, avec la date).
  d1 = soumission → 1re décision ; d2 = soumission → décision après évaluation ; d3 = soumission → acceptation ;
  d4 = acceptation → mise en ligne ; acc = taux d'acceptation (%).
Règle : ne complète que les cases vides ; une valeur déjà relevée n'est jamais remplacée.
Appelé par fusion_frais_moments.py, donc rejoué à chaque mise à jour.
"""
import json, os

D = os.path.dirname(os.path.abspath(__file__))
PE = os.path.join(D, "elsevier_insights.json")
CLES = {"d1": "premiere_decision_j", "d2": "decision_apres_revue_j", "d3": "acceptation_j", "d4": "publication_en_ligne_j"}


def appliquer(G):
    if not os.path.exists(PE):
        return None
    E = json.load(open(PE, encoding="utf-8"))
    date = E.get("releve_le", "")
    bilan = {"revues": 0, "delais_ajoutes": 0, "taux_ajoutes": 0}
    for k, r in E["revues"].items():
        g = G.get(str(k))
        if g is None or r.get("err"):
            continue
        dj = g.get("delais_jours") or {}
        ajout = False
        for c, champ in CLES.items():
            v = r.get(c)
            if v not in (None, "") and dj.get(champ) is None:
                dj[champ] = int(v); ajout = True
        if dj:
            g["delais_jours"] = dj
        if ajout:
            bilan["delais_ajoutes"] += 1
        if r.get("acc") and not g.get("taux_acceptation"):
            g["taux_acceptation"] = f"{r['acc']}%"; bilan["taux_ajoutes"] += 1; ajout = True
        if ajout:
            if not g.get("delais_source"):
                g["delais_source"] = f"ScienceDirect Journal insights, {date}"
            note = f"Chiffres complétés depuis la page « Insights » de ScienceDirect (Elsevier), relevée le {date}"
            old = g.get("delais_note")
            if not (isinstance(old, str) and "Insights" in old):
                g["delais_note"] = f"{old} · {note}" if isinstance(old, str) and old.strip() else note
        bilan["revues"] += 1
    return bilan

"""Mise à jour légère et rapide de site/data/journaux.json depuis OpenAlex (pour la tâche hebdomadaire).

Ne refait PAS le corpus du ciblage ni les classements : met seulement à jour, pour chaque revue déjà reliée à
OpenAlex (champ oaid), les indicateurs qui bougent au fil des semaines, avec les mêmes définitions que build_data.py :
  cit2 (citations moyennes à 2 ans), h (indice h), nw (nombre d'articles), oap (% en accès ouvert), y0 (première année),
  wy (articles de la dernière année complète), gr (croissance sur 3 ans), oly (dernière année avec des articles).
Une revue dont la réponse manque garde ses anciennes valeurs. Aucune adresse e-mail n'est envoyée à OpenAlex.
"""
import json, os, sys, time, datetime, urllib.request
from concurrent.futures import ThreadPoolExecutor

BASE = os.environ.get("AJ_BASE", os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PJ = os.path.join(BASE, "site", "data", "journaux.json")
UA = {"User-Agent": "AtlasJournaux/1.0 (mise a jour hebdomadaire)"}


def get(url, essais=5):
    """Lit une URL JSON ; réessaie avec une attente croissante (OpenAlex limite le débit)."""
    for k in range(essais):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                return json.load(r)
        except Exception:
            time.sleep(3 + 5 * k)
    return None


def sources(ids):
    """Fiches OpenAlex de 50 revues en une seule requête."""
    r = get("https://api.openalex.org/sources?per-page=50&filter=openalex:" + "|".join(ids))
    return {s["id"].rsplit("/", 1)[-1]: s for s in (r or {}).get("results", [])}


def annees(sid):
    """Articles par année (même requête que years.py)."""
    r = get(f"https://api.openalex.org/works?filter=primary_location.source.id:{sid},from_publication_date:2018-01-01&group_by=publication_year")
    if not r:
        return sid, None
    return sid, {int(g["key"]): g["count"] for g in r.get("group_by", []) if str(g.get("key", "")).isdigit()}


def main(limite=None):
    D = json.load(open(PJ, encoding="utf-8"))
    J = [j for j in D["J"] if j.get("oaid")]
    if limite:
        J = J[:limite]                                          # mode test sur un échantillon
    ids = [j["oaid"] for j in J]
    S = {}
    for k in range(0, len(ids), 50):                             # 1) fiches des revues, par paquets de 50
        S.update(sources(ids[k:k + 50]))
        time.sleep(0.3)
    Y = {}
    with ThreadPoolExecutor(3) as ex:                            # 2) articles par année, une requête par revue
        for sid, v in ex.map(annees, ids):
            if v is not None:
                Y[sid] = v
    LY = datetime.date.today().year - 1                          # dernière année complète
    maj = 0
    for j in J:
        s, yrs = S.get(j["oaid"]), Y.get(j["oaid"])
        avant = dict(j)
        if s:
            st = s.get("summary_stats") or {}
            if st.get("2yr_mean_citedness") is not None: j["cit2"] = st["2yr_mean_citedness"]
            if st.get("h_index") is not None: j["h"] = st["h_index"]
            if s.get("works_count") is not None: j["nw"] = s["works_count"]
            if (s.get("works_count") or 0) >= 20 and s.get("oa_works_count") is not None:
                j["oap"] = round(100 * s["oa_works_count"] / s["works_count"])
            if s.get("first_publication_year"): j["y0"] = s["first_publication_year"]
        if yrs is not None:
            j["wy"] = yrs.get(LY, 0)
            if yrs.get(LY - 3, 0) >= 20 and yrs.get(LY): j["gr"] = round(100 * (yrs[LY] / yrs[LY - 3] - 1))
            else: j.pop("gr", None)
            last = max([y for y, n in yrs.items() if n > 0], default=None)
            if last is None or last < LY - 1: j["oly"] = last or 0
            else: j.pop("oly", None)
        maj += j != avant
    if not limite:
        D["meta"].setdefault("sources", {})["OpenAlex (mise à jour hebdomadaire)"] = datetime.date.today().isoformat()
        json.dump(D, open(PJ, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    print(f"revues reliées à OpenAlex : {len(ids)} | fiches lues : {len(S)} | années lues : {len(Y)} | revues modifiées : {maj}")
    if len(S) < 0.9 * len(ids) or len(Y) < 0.9 * len(ids):
        sys.exit("Trop de réponses OpenAlex manquantes : mise à jour refusée")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else None)

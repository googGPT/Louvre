"""Mise à jour légère et rapide de site/data/journaux.json depuis OpenAlex (pour la tâche hebdomadaire).

Ne refait PAS le corpus du ciblage ni les classements : met seulement à jour, pour chaque revue déjà reliée à
OpenAlex (champ oaid), les indicateurs qui bougent au fil des semaines, avec les mêmes définitions que build_data.py :
  cit2 (citations moyennes à 2 ans), h (indice h), nw (nombre d'articles), oap (% en accès ouvert), y0 (première année),
  wy (articles de la dernière année complète), gr (croissance sur 3 ans), oly (dernière année avec des articles).
Une revue dont la réponse manque garde ses anciennes valeurs. Aucune adresse e-mail n'est envoyée à OpenAlex.
"""
import json, os, sys, time, datetime, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor

BASE = os.environ.get("AJ_BASE", os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PJ = os.path.join(BASE, "site", "data", "journaux.json")
UA = {"User-Agent": "AtlasJournaux/1.0 (mise a jour hebdomadaire)"}


REFUS = []                                                        # refus nets du serveur (403) : on n'insiste pas


def get(url, essais=5):
    """Lit une URL JSON ; réessaie avec une attente croissante (OpenAlex limite le débit). Un refus net (403) arrête tout."""
    for k in range(essais):
        if REFUS:
            return None                                          # le serveur a dit non : plus aucune requête
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 403:
                REFUS.append(url); return None                   # accès refusé : on respecte, la mise à jour sera annulée
            time.sleep(3 + 5 * k)                                # 429 (trop de requêtes) ou erreur passagère : attendre davantage
        except Exception:
            time.sleep(3 + 5 * k)
    return None


def sources(ids):
    """Fiches OpenAlex de 50 revues en une seule requête."""
    r = get("https://api.openalex.org/sources?per-page=50&filter=openalex:" + "|".join(ids))
    return {s["id"].rsplit("/", 1)[-1]: s for s in (r or {}).get("results", [])}


AN0 = 2018                                                        # première année comptée (comme years.py)


def annees_lot(lot):
    """Articles par année pour 50 revues à la fois : une requête par année au lieu d'une requête par revue.

    Même définition que years.py (articles dont la revue est la source principale, depuis 2018) : les comptes sont identiques,
    avec 5 fois moins de requêtes. Si une seule année manque, tout le lot est abandonné (ses revues gardent leurs anciennes
    valeurs) : un compte incomplet ferait croire qu'une revue n'a rien publié.
    """
    out = {sid: {} for sid in lot}
    for y in range(AN0, datetime.date.today().year + 1):
        r = get("https://api.openalex.org/works?per-page=200&group_by=primary_location.source.id&filter=publication_year:"
                + str(y) + ",primary_location.source.id:" + "|".join(lot))
        if not r or "group_by" not in r:
            return {}
        for g in r["group_by"]:
            sid = str(g.get("key", "")).rsplit("/", 1)[-1]
            if sid in out: out[sid][y] = g["count"]
    return out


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
    with ThreadPoolExecutor(3) as ex:                            # 2) articles par année, par paquets de 50 revues
        for v in ex.map(annees_lot, [ids[k:k + 50] for k in range(0, len(ids), 50)]):
            Y.update(v)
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
    print(f"revues reliées à OpenAlex : {len(ids)} | fiches lues : {len(S)} | années lues : {len(Y)} | revues modifiées : {maj}")
    if REFUS:
        sys.exit("OpenAlex a refusé l'accès (403) : mise à jour annulée, rien n'est écrit")
    if len(S) < 0.9 * len(ids) or len(Y) < 0.9 * len(ids):
        sys.exit("Trop de réponses OpenAlex manquantes : mise à jour refusée, rien n'est écrit")
    if not limite:
        auj = datetime.date.today().isoformat()
        D["meta"].setdefault("sources", {})["OpenAlex (mise à jour hebdomadaire)"] = auj
        D["meta"]["maj"] = auj                                   # date des indicateurs, affichée dans l'en-tête du site (meta.built reste la date des classements et du corpus)
        tmp = PJ + ".tmp"                                        # écriture en deux temps : jamais de fichier à moitié écrit
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(D, f, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
        os.replace(tmp, PJ)


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else None)

#!/usr/bin/env bash
# Reconstruit les données du ciblage « Trouver mon journal » (version de décembre 2026 : corpus élargi + modèle appris).
# À lancer depuis le dossier qui contient site/, validation/ et build/. Durée : environ 45 minutes (dont 10 de collecte OpenAlex,
# 4 de découpage en termes, 12 d'apprentissage sur 2 cœurs). Dépendances : python3, numpy, scipy (aucun GPU).
# Sorties : site/data/corpus.json, site/data/corpus-index.txt, site/data/corpus-emb.txt (les trois se publient ENSEMBLE).
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p work/raw work/tok
python3 build/fetch_works.py                 # 1. par revue : 200 articles les plus cités + échantillon aléatoire (400, ou 800 si > 1 000 articles)
python3 - <<'PY'                             # 2. revues dont moins de 90 % des articles collectés ont un résumé (Elsevier surtout)
import json
need = []
for l in open('work/raw/works.jsonl'):
    r = json.loads(l); arts = r['top'] + r['samp']; n = sum(1 for x in arts if len(x['a']) > 200)
    if n / max(1, len(arts)) < 0.9 and r['n'] > n: need.append(r['i'])
json.dump(need, open('work/raw/need_abs.json', 'w')); print(len(need), 'revues à compléter')
PY
python3 build/fetch_works_abs.py             # 3. pour ces revues : mêmes listes, limitées aux articles qui ont un résumé
python3 build/tokenize_corpus.py             # 4. vocabulaire et matrice articles × termes (work/tok/)
python3 build/train_emb.py 128 100000 8 work/all_128_100k.npz all      # 5. modèle appris (tous les articles)
python3 build/build_ciblage.py work/all_128_100k.npz site/data --voisins 20   # 6. fichiers du site
# 7. si site/index.html vient de la version du 25 déc. 2026 non modifiée : python3 build/patch_index_html.py && python3 validation/csp.py
node validation/rang_vraie_revue.js site/index.html site/data validation/test_100_articles_2026.json   # contrôle anti-régression : top10 ≥ 85 (91 le 25 déc. 2026)
# Mesure honnête (articles d'évaluation retirés ; NE PAS publier ces fichiers) :
#   python3 build/train_emb.py 128 100000 8 work/h_128_100k.npz
#   python3 build/build_ciblage.py work/h_128_100k.npz work/data_h --sans-eval && cp site/data/journaux.json work/data_h/
#   node validation/rang_vraie_revue.js site/index.html work/data_h validation/test_400_articles_2026.json      (234/400 le 25 déc. 2026)

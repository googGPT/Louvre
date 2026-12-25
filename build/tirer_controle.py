"""Jeux neufs et indépendants (OpenAlex), absents des jeux existants :
   controle_strat_200 : nov.-déc. 2026, une revue par article, stratifié discipline × taille de revue (terciles d'articles depuis 2021) ;
   controle_volume_200 : nov.-déc. 2026, revues tirées en proportion de leur volume annuel (un article au hasard « dans l'Atlas ») ;
   reglage_volume_200 : sept.-oct. 2026, même tirage en proportion du volume, pour RÉGLER (jamais pour la mesure finale)."""
import json, random, sys, os, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from atlas_common import *
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
J = json.load(open(BASE + '/site/data/journaux.json'))['J']
C = json.load(open(BASE + '/site/data/corpus.json'))
idx = {x[0] for x in C['jx']}
used_t = set(); 
for f in ('reglage_200_articles_2026', 'test_100_articles_2026', 'test_400_articles_2026'):
    for x in json.load(open(f'{BASE}/validation/{f}.json')): used_t.add(ntitle(x['t']))
pool = [j for j in J if j.get('oaid') and j['i'] in idx and (j.get('n21') or 0) >= 20]
def draw(j, d0, d1, n, seed):
    url = (f"https://api.openalex.org/works?filter=primary_location.source.id:{j['oaid']},from_publication_date:{d0},to_publication_date:{d1},type:article,has_abstract:true"
           f"&sample={n}&seed={seed}&select=id,title,doi,publication_date,language,abstract_inverted_index,keywords")
    r = get(url); out = []
    for w in (r or {}).get('results', []):
        a = inv(w.get('abstract_inverted_index'))
        if w.get('title') and len(a.split()) >= 80 and not a.lower().startswith(('this article', 'abstract unavailable')) and ntitle(w['title']) not in used_t and (w.get('language') in (None, 'en')):
            used_t.add(ntitle(w['title']))
            out.append({'i': j['i'], 'journal': j['t'], 't': w['title'], 'a': a[:3000], 'doi': w.get('doi'), 'id': w['id'].rsplit('/', 1)[-1], 'd': w.get('publication_date'),
                        'k': '; '.join(k['display_name'] for k in (w.get('keywords') or []))})
    return out
# --- A : stratifié discipline × taille ---
rnd = random.Random(20261225)
sizes = sorted(j['n21'] for j in pool); t1, t2 = sizes[len(sizes)//3], sizes[2*len(sizes)//3]
strata = collections.defaultdict(list)
for j in pool:
    d = sorted(disc_of(j))[0] if len(disc_of(j)) == 1 else rnd.choice(sorted(disc_of(j)))
    strata[(d, 0 if j['n21'] < t1 else 1 if j['n21'] < t2 else 2)].append(j)
for v in strata.values(): rnd.shuffle(v)
A = []; keys = sorted(strata); quota = {k: 0 for k in keys}; target = 200
order = []
while len(order) < 2000 and any(strata.values()):
    for k in keys:
        if strata[k]: order.append((k, strata[k].pop()))
for k, j in order:
    if len(A) >= target: break
    if quota[k] >= 5: continue                       # 14 disciplines × 3 tailles × 5 au plus
    got = draw(j, '2026-11-01', '2026-12-31', 5, 23)
    if got: x = got[0]; x['strate'] = f"{k[0]}-{'PMG'[k[1]]}"; A.append(x); quota[k] += 1
json.dump(A, open(BASE + '/validation/controle_strat_200_nov_dec_2026.json', 'w'), ensure_ascii=False, indent=0)
print('A', len(A), collections.Counter(x['strate'] for x in A).most_common(50), 'terciles', t1, t2, flush=True)
# --- B et réglage : en proportion du volume ---
def vol(name, d0, d1, seed):
    r2 = random.Random(seed); w = [max(1, j.get('wy') or 0) for j in pool]
    cnt = collections.Counter(j['i'] for j in r2.choices(pool, weights=w, k=320)); byi = {j['i']: j for j in pool}; out = []
    for i, m in cnt.items():
        if len(out) >= 200: break
        out += draw(byi[i], d0, d1, m + 6, seed)[:m]
    out = out[:200]
    json.dump(out, open(f'{BASE}/validation/{name}.json', 'w'), ensure_ascii=False, indent=0); print(name, len(out), len({x['i'] for x in out}), flush=True)
vol('controle_volume_200_nov_dec_2026', '2026-11-01', '2026-12-31', 31)
vol('reglage_volume_200_sep_oct_2026', '2026-09-01', '2026-10-31', 57)

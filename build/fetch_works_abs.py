"""Récupère pour chaque revue de l'Atlas (OpenAlex, articles depuis 2021) :
   - les 200 articles les plus cités (les 100 premiers reproduisent le corpus actuel) ;
   - un échantillon aléatoire (graine fixe) de 400 articles, 800 pour les revues de plus de 1 000 articles.
   Sortie : work/raw/works_abs.jsonl (une ligne par revue). Reprise possible (revues déjà faites sautées)."""
import json, time, os, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
J = json.load(open(BASE + '/site/data/journaux.json'))['J']
OUT = BASE + '/work/raw/works_abs.jsonl'
done = set()
if os.path.exists(OUT):
    for l in open(OUT):
        try: done.add(json.loads(l)['i'])
        except Exception: pass
SEL = "id,title,doi,publication_year,publication_date,cited_by_count,abstract_inverted_index,language,primary_topic,keywords"
def abstract(inv):
    if not inv: return ''
    pos = {}
    for w, ps in inv.items():
        for p in ps: pos[p] = w
    return ' '.join(pos[k] for k in sorted(pos))[:3000]
def get(url):
    for k in range(5):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'journal-atlas-research/1.0'})
            with urllib.request.urlopen(req, timeout=90) as r: return json.load(r)
        except Exception as e:
            time.sleep(2 + 4 * k)
    return None
def conv(x):
    pt = x.get('primary_topic') or {}
    return {'id': x['id'].rsplit('/', 1)[-1], 't': x.get('title') or '', 'a': abstract(x.get('abstract_inverted_index')), 'doi': (x.get('doi') or '').replace('https://doi.org/', ''),
            'y': x.get('publication_year'), 'd': x.get('publication_date'), 'c': x.get('cited_by_count'), 'l': x.get('language'),
            'tp': [pt.get('display_name'), (pt.get('subfield') or {}).get('display_name'), (pt.get('field') or {}).get('display_name')] if pt else None,
            'k': [k['display_name'] for k in (x.get('keywords') or [])][:8]}
def fetch(j):
    f = f"primary_location.source.id:{j['oaid']},from_publication_date:2021-01-01,type:article,has_abstract:true"
    r = get(f"https://api.openalex.org/works?filter={f}&sort=cited_by_count:desc&per-page=200&select={SEL}")
    if r is None: return {'i': j['i'], 'err': 1}
    n = r['meta']['count']; top = [conv(x) for x in r['results']]; samp = []
    if n > 200:
        size = 800 if n >= 1000 else 400
        for p in range(1, size // 200 + 1):
            if (p - 1) * 200 >= n: break
            r2 = get(f"https://api.openalex.org/works?filter={f}&sample={min(size, n)}&seed=11&per-page=200&page={p}&select={SEL}")
            if r2 is None: break
            samp += [conv(x) for x in r2['results']]
    return {'i': j['i'], 'oaid': j['oaid'], 'n': n, 'top': top, 'samp': samp}
NEED = set(json.load(open(BASE + '/work/raw/need_abs.json')))
todo = [j for j in J if j.get('oaid') and j['i'] not in done and j['i'] in NEED]
print('à faire', len(todo), flush=True)
with open(OUT, 'a') as f, ThreadPoolExecutor(6) as ex:
    for k, r in enumerate(ex.map(fetch, todo)):
        if not r.get('err'): f.write(json.dumps(r, ensure_ascii=False) + '\n')
        if k % 100 == 0: print(k, time.strftime('%H:%M:%S'), flush=True); f.flush()
print('fini', flush=True)

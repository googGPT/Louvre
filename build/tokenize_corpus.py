"""Passe 1 : vocabulaire (termes employés ≥ 2 fois par une revue, dans ≥ 4 revues). Passe 2 : matrice articles × termes (fréquences).
   Les articles des jeux d'évaluation sont retirés (titre ou DOI). Sortie : work/tok/."""
import json, os, sys, collections, numpy as np, scipy.sparse as sp, time
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from textproc import terms
from atlas_common import ntitle
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = BASE + '/work/tok'; os.makedirs(OUT, exist_ok=True)
EXT, EXD = set(), set()
for f in os.listdir(BASE + '/validation'):
    if f.endswith('.json') and ('2026' in f) and f != 'cas_qualitatifs.json':
        for x in json.load(open(f'{BASE}/validation/{f}')):
            EXT.add(ntitle(x['t'])); 
            if x.get('doi'): EXD.add(x['doi'].replace('https://doi.org/', '').lower())
def load():
    """Par revue : liste d'articles uniques avec leurs rangs dans chaque liste."""
    AB = {}
    p = BASE + '/work/raw/works_abs.jsonl'
    if os.path.exists(p):
        for l in open(p):
            r = json.loads(l); AB[r['i']] = r
    for l in open(BASE + '/work/raw/works.jsonl'):
        r = json.loads(l); ab = AB.get(r['i'])
        docs = {}
        def add(lst, key):
            for k, x in enumerate(lst):
                d = docs.setdefault(x['id'], dict(x, rt=-1, rta=-1, rs=-1))
                if d[key] < 0: d[key] = k
        add(r['top'], 'rt')
        hasabs = lambda x: len(x['a']) > 100
        add(ab['top'] if ab else [x for x in r['top'] if hasabs(x)], 'rta')
        add(ab['samp'] if ab else [x for x in r['samp'] if hasabs(x)], 'rs')
        if ab is None and not r['samp']:      # petite revue : tout est dans top ; ordre aléatoire reproductible pour l'échantillon
            import random; l2 = [x for x in r['top'] if hasabs(x)]; random.Random(r['i']).shuffle(l2); add(l2, 'rs')
        out = []
        for d in docs.values():
            d['ev'] = 1 if (ntitle(d['t']) in EXT or (d['doi'] or '').lower() in EXD) else 0
            out.append(d)
        yield r['i'], r['n'], (ab or {}).get('n'), out
def text(d): return d['t'] + ' ' + d['t'] + ' ' + d['a'][:1500]
def p1(job):
    i, docs = job; c = collections.Counter()
    for d in docs: c.update(terms(text(d)))
    return [t for t, n in c.items() if n >= 2]
VOC = None
def p2(job):
    i, docs = job; rows = []; krows = []
    for d in docs:
        c = collections.Counter(v for v in (VOC.get(t) for t in terms(text(d))) if v is not None)
        rows.append((np.fromiter(c.keys(), np.int32, len(c)), np.fromiter(c.values(), np.int16, len(c))))
        ck = collections.Counter(v for v in (VOC.get(t) for t in terms(' . '.join(d.get('k') or []))) if v is not None)
        krows.append((np.fromiter(ck.keys(), np.int32, len(ck)), np.fromiter(ck.values(), np.int16, len(ck))))
    return rows, krows
if __name__ == '__main__':
    t0 = time.time(); jobs = []; meta = []
    for i, n, nabs, docs in load():
        jobs.append((i, [{'t': d['t'], 'a': d['a'], 'k': d['k']} for d in docs]))
        for d in docs: meta.append((i, d['id'], d['doi'], d['t'][:220], d['y'] or 0, d['c'] or 0, d['rt'], d['rta'], d['rs'], 1 if len(d['a']) > 100 else 0, d['l'] or '', d['ev'], d['d'] or ''))
    print('articles', len(meta), 'revues', len(jobs), 'exclus (évaluation)', sum(m[11] for m in meta), round(time.time() - t0), flush=True)
    df = collections.Counter()
    with Pool(2) as p:
        for ts in p.imap(p1, jobs, chunksize=8): df.update(ts)
    vocab = sorted(t for t, n in df.items() if n >= 4)
    print('vocabulaire', len(vocab), 'sur', len(df), round(time.time() - t0), flush=True)
    del df
    VOC = {t: k for k, t in enumerate(vocab)}
    ind, dat, ptr, kind, kdat, kptr = [], [], [0], [], [], [0]
    with Pool(2) as p:
        for rows, krows in p.imap(p2, jobs, chunksize=8):
            for a, b in rows: ind.append(a); dat.append(b); ptr.append(ptr[-1] + len(a))
            for a, b in krows: kind.append(a); kdat.append(b); kptr.append(kptr[-1] + len(a))
    X = sp.csr_matrix((np.concatenate(dat), np.concatenate(ind), np.array(ptr, np.int64)), shape=(len(meta), len(vocab)))
    K = sp.csr_matrix((np.concatenate(kdat), np.concatenate(kind), np.array(kptr, np.int64)), shape=(len(meta), len(vocab)))
    sp.save_npz(OUT + '/X.npz', X, compressed=False); sp.save_npz(OUT + '/K.npz', K, compressed=False)
    json.dump(vocab, open(OUT + '/vocab.json', 'w'))
    json.dump(meta, open(OUT + '/meta.json', 'w'), ensure_ascii=False)
    print('fini', X.shape, X.nnz, round(time.time() - t0), flush=True)

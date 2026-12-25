"""Écrit les fichiers du ciblage pour le site :
     data/corpus.json      vocabulaire, idf, table des revues, articles voisins, paramètres du modèle appris
     data/corpus-index.txt index lexical (Rocchio + BM25), même format binaire qu'avant (base64)
     data/corpus-emb.txt   modèle appris : vecteurs de termes E puis vecteurs de revues W, 1 octet par valeur (base64)
   usage : build_ciblage.py <modele.npz> <dossier data de sortie> [--sans-eval] [--voisins N] [--top N] [--bits B]
   --sans-eval : retire les articles des jeux d'évaluation (mesure honnête ; NE PAS publier cette version)."""
import sys, os, base64, argparse, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ap = argparse.ArgumentParser(); ap.add_argument('model'); ap.add_argument('out'); ap.add_argument('--sans-eval', action='store_true')
ap.add_argument('--voisins', type=int, default=30); ap.add_argument('--top', type=int, default=800); ap.add_argument('--bits', type=int, default=4)
ap.add_argument("--dfmin", type=int, default=8); ap.add_argument('--selection', default='final', choices=['final', 'top100', 'top100abs']); ap.add_argument("--beta", type=float, default=0.25); ap.add_argument('--T', type=float, default=4.0); ap.add_argument('--sans-emb', action='store_true')
a = ap.parse_args()
from exp2 import *
sel = {'final': sel_final, 'top100': lambda: sel_top(100), 'top100abs': lambda: sel_top(100, True)}[a.selection]()   # top100 = corpus d'origine (pour les mesures de référence)
if a.sans_eval: sel = sel & ~ev
B = Base(sel, dfmin=a.dfmin)
# ----- index lexical : par revue, les --top termes de plus fort poids de Rocchio parmi ceux employés au moins 2 fois -----
keep = B.keepmask(2); cen = B.cen.multiply(keep).tocsr(); cen.eliminate_zeros()
for j in range(NJ):
    s, e = cen.indptr[j], cen.indptr[j + 1]
    if a.top and e - s > a.top: d = cen.data[s:e]; th = np.partition(d, -a.top)[-a.top]; d[d < th] = 0
cen.eliminate_zeros(); cen.sort_indices()
TFk = B.TF.multiply((cen > 0).astype(np.float32)).tocsr(); TFk.sort_indices()
assert (TFk.indices == cen.indices).all()
# ----- articles voisins : --voisins par revue (les 12 plus cités, puis les plus récents), 10 termes de plus fort poids -----
M = None if a.sans_emb else np.load(a.model)
ids = B.ids; A = B.A; rta_s = rta[ids]; year_s = year[ids]; cit_s = cit[ids]
byj = collections.defaultdict(list)
for k, j in enumerate(B.js): byj[int(j)].append(k)
arts = {}; used = set()
for j, rows in byj.items():
    rows = [k for k in rows if meta[ids[k]][3]]
    top = sorted(rows, key=lambda k: -cit_s[k])[:min(12, a.voisins)]
    rest = sorted((k for k in rows if k not in set(top)), key=lambda k: (-year_s[k], meta[ids[k]][12] or '', k), reverse=False)
    rest = sorted((k for k in rows if k not in set(top)), key=lambda k: (meta[ids[k]][12] or str(year_s[k])), reverse=True)
    lst = []
    for k in top + rest[:max(0, a.voisins - len(top))]:
        s, e = A.indptr[k], A.indptr[k + 1]; ix = A.indices[s:e]; w = A.data[s:e]
        o = np.argsort(-w)[:10]; nr = float(np.sqrt((w[o] ** 2).sum())) or 1
        v = [(int(ix[q]), round(float(w[q]) / nr, 2)) for q in o]; used.update(t for t, _ in v)
        m = meta[ids[k]]; lst.append([m[3], m[2] or '', int(m[4]), int(m[5]), v])
    arts[j] = lst
# ----- vocabulaire du site : termes du modèle d'abord (ligne r de E = terme r), puis les autres termes de l'index et des voisins -----
mv = np.array([], int) if M is None else M['mv']
inidx = np.zeros(NV, bool); inidx[cen.indices] = True; inidx[list(used)] = True; inidx[mv] = False
order = np.concatenate([mv, np.flatnonzero(inidx)]); new = -np.ones(NV, int); new[order] = np.arange(len(order))
site_vocab = [vocab[t] for t in order]
bidf = np.log(1 + (B.N - B.jdf + 0.5) / (B.jdf + 0.5))
def varint(n, out):
    while True:
        b = n & 127; n >>= 7
        if n: out.append(b | 128)
        else: out.append(b); return
binbuf = bytearray(); jx = []
for j in range(NJ):
    s, e = cen.indptr[j], cen.indptr[j + 1]
    if e == s: continue
    nid = new[cen.indices[s:e]]; o = np.argsort(nid); nid = nid[o]; x = cen.data[s:e][o]; tf = TFk.data[s:e][o]
    mx = float(x.max()); off = len(binbuf); prev = 0
    for k in nid: varint(int(k - prev), binbuf); prev = int(k)
    binbuf.extend(np.maximum(1, np.minimum(255, np.round(x / mx * 255))).astype(np.uint8).tobytes())
    binbuf.extend(np.minimum(255, tf).astype(np.uint8).tobytes())
    jx.append([j, off, int(e - s), round(mx, 6), int(B.dlen[j])])
os.makedirs(a.out, exist_ok=True)
open(a.out + '/corpus-index.txt', 'w').write(base64.b64encode(bytes(binbuf)).decode('ascii'))
corpus = {'vocab': site_vocab, 'idf': [round(float(B.idf[t]), 2) for t in order], 'bidf': [round(float(bidf[t]), 3) for t in order], 'jx': jx,
          'art': {str(j): [[t, doi, y, c, [[int(new[tt]), x] for tt, x in v]] for t, doi, y, c, v in lst] for j, lst in sorted(arts.items())}}
if M is not None:
    def q8(X, bits):
        lim = float(np.percentile(np.abs(X), 99.9)); L = 2 ** (bits - 1) - 1; sc = lim / L
        return np.clip(np.round(X / sc), -L, L).astype(np.int8), sc
    E8, sE = q8(M['E'], a.bits); W8, sW = q8(M['W'], 8)
    if a.bits == 4:      # 2 valeurs par octet (−7..7 décalées de 8) : fichier deux fois plus petit, même sans compression du serveur
        f = (E8.ravel().astype(np.int16) + 8).astype(np.uint8); Eb = ((f[0::2] << 4) | f[1::2]).astype(np.uint8).tobytes()
    else: Eb = E8.tobytes()
    open(a.out + '/corpus-emb.txt', 'w').write(base64.b64encode(Eb + W8.tobytes()).decode('ascii'))
    corpus['emb'] = {'d': int(E8.shape[1]), 'n': int(E8.shape[0]), 'bits': a.bits, 'sE': sE, 'sW': sW, 'cls': [int(c) for c in M['cls']],
                     'bias': [round(float(x), 3) for x in M['bias']], 'logn': [round(float(x), 3) for x in M['logn']], 'beta': a.beta, 'T': a.T}
    assert np.allclose(M['idf'], B.idf[mv], atol=1e-4), "le modèle n'a pas été appris sur la même sélection d'articles (idf différents)"
json.dump(corpus, open(a.out + '/corpus.json', 'w'), ensure_ascii=False, separators=(',', ':'))
import gzip
for f in ('corpus.json', 'corpus-index.txt', 'corpus-emb.txt'):
    p = a.out + '/' + f
    if os.path.exists(p): raw = open(p, 'rb').read(); print(f, round(len(raw) / 1e6, 2), 'Mo ; gzip', round(len(gzip.compress(raw, 6)) / 1e6, 2), 'Mo')
print('revues', len(jx), '| entrées index', cen.nnz, '| vocabulaire', len(site_vocab), '| voisins', sum(len(v) for v in arts.values()))

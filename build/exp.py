"""Banc d'essai : reconstruit l'index (Rocchio + BM25) pour une sélection d'articles et mesure le rang de la vraie revue.
   Reproduit le calcul de runMatch (index.html) sous forme matricielle."""
import json, os, sys, math, collections, numpy as np, scipy.sparse as sp
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from textproc import terms, STOP, STOP_EN
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOK = BASE + '/work/tok'
J = json.load(open(BASE + '/site/data/journaux.json'))['J']; NJ = len(J)
vocab = json.load(open(TOK + '/vocab.json')); VID = {t: k for k, t in enumerate(vocab)}; NV = len(vocab)
X = sp.load_npz(TOK + '/X.npz').astype(np.float32)
meta = json.load(open(TOK + '/meta.json'))
jrn = np.array([m[0] for m in meta]); year = np.array([m[4] for m in meta]); cit = np.array([m[5] for m in meta])
rt = np.array([m[6] for m in meta]); rta = np.array([m[7] for m in meta]); rs = np.array([m[8] for m in meta])
hasabs = np.array([m[9] for m in meta]).astype(bool); lang = np.array([m[10] for m in meta]); ev = np.array([m[11] for m in meta]).astype(bool)
ND = len(meta)
_fr = {x['id'] for x in json.load(open(BASE + '/validation/test_fr_articles_francophones.json'))} if os.path.exists(BASE + '/validation/test_fr_articles_francophones.json') else set()
ev |= np.array([m[1] in _fr for m in meta])
SETS = {'reg': 'reglage_200_articles_2026', 'regv': 'reglage_volume_200_sep_oct_2026', 't100': 'test_100_articles_2026', 't400': 'test_400_articles_2026',
        'cS': 'controle_strat_200_nov_dec_2026', 'cV': 'controle_volume_200_nov_dec_2026', 'fr': 'test_fr_articles_francophones'}
def load_set(name): return json.load(open(f'{BASE}/validation/{SETS.get(name, name)}.json'))
def qcounts(x, stop=STOP, accents=True, fields=(2, 1, 2)):
    text = ' '.join([x['t']] * fields[0] + [x['a']] * fields[1] + [x.get('k', '')] * fields[2])
    c = collections.Counter(terms(text, stop=stop, accents=accents))
    return {VID[t]: n for t, n in c.items() if t in VID}
def qmatrix(S, **kw):
    r, c, d = [], [], []
    for k, x in enumerate(S):
        for t, n in qcounts(x, **kw).items(): r.append(k); c.append(t); d.append(n)
    return sp.csr_matrix((d, (r, c)), shape=(len(S), NV), dtype=np.float32)
class Index:
    def __init__(self, sel, k1=1.2, b=0.75, minn=2, quant=True, dfmin=4, dfmax=0.5, Xm=None, prune_roc=None, wdoc=None):
        """sel : masque booléen des articles retenus. wdoc : poids par article (facultatif)."""
        Xm = X if Xm is None else Xm
        ids = np.flatnonzero(sel); Xs = Xm[ids]; js = jrn[ids]
        M = sp.csr_matrix((np.ones(len(ids), np.float32) if wdoc is None else wdoc[ids].astype(np.float32), (js, np.arange(len(ids)))), shape=(NJ, len(ids)))
        M1 = sp.csr_matrix((np.ones(len(ids), np.float32), (js, np.arange(len(ids)))), shape=(NJ, len(ids)))
        TF = (M1 @ Xs).tocsr()                                   # fréquences par revue
        self.nart = np.asarray(M1.sum(1)).ravel(); self.has = self.nart > 0; N = int(self.has.sum()); self.N = N
        T2 = TF.copy(); T2.data = (T2.data >= minn).astype(np.float32); T2.eliminate_zeros()
        df = np.asarray(T2.sum(0)).ravel()
        ok = (df >= dfmin) & (df <= dfmax * N)
        idf = np.where(ok, np.log((N + 1) / (df + 1)) + 1, 0).astype(np.float32); self.idf = idf
        A = Xs.copy(); A.data = 1 + np.log(A.data); A = A @ sp.diags(idf); A.eliminate_zeros()
        nr = np.sqrt(np.asarray(A.multiply(A).sum(1)).ravel()); nr[nr == 0] = 1
        A = sp.diags(1 / nr) @ A; self.A = A.tocsr(); self.ids = ids; self.js = js
        cen = (M @ A).tocsr()
        TFok = (TF @ sp.diags(ok.astype(np.float32))).tocsr(); TFok.eliminate_zeros()
        jdf = np.asarray((TFok > 0).sum(0)).ravel(); dlen = np.asarray(TFok.sum(1)).ravel()
        keep = TFok.copy(); keep.data = (keep.data >= minn).astype(np.float32); keep.eliminate_zeros()
        cen = cen.multiply(keep).tocsr(); cen.eliminate_zeros()
        if prune_roc:                                             # garder les prune_roc termes les plus lourds par revue
            cen = cen.tolil() if False else cen
            for j in range(NJ):
                s, e = cen.indptr[j], cen.indptr[j + 1]
                if e - s > prune_roc:
                    d = cen.data[s:e]; th = np.partition(d, -prune_roc)[-prune_roc]; d[d < th] = 0
            cen.eliminate_zeros()
        if quant:
            mx = np.asarray(cen.max(1).todense()).ravel(); mx[mx == 0] = 1
            for j in range(NJ):
                s, e = cen.indptr[j], cen.indptr[j + 1]
                cen.data[s:e] = np.maximum(1, np.minimum(255, np.round(cen.data[s:e] / mx[j] * 255))) * mx[j] / 255
        nr = np.sqrt(np.asarray(cen.multiply(cen).sum(1)).ravel()); nr[nr == 0] = 1
        self.R = (sp.diags(1 / nr) @ cen).T.tocsr()              # termes × revues
        self.TF = TFok.multiply(keep).tocsr(); self.dlen = dlen; self.jdf = jdf
        self.NJF = N; self.set_bm(k1, b)
        self.nnz = self.R.nnz
    def set_bm(self, k1, b, delta=0.0):
        bidf = np.log(1 + (self.NJF - self.jdf + 0.5) / (self.jdf + 0.5)).astype(np.float32); self.bidf = bidf
        avgdl = self.dlen[self.has].mean(); K = k1 * (1 - b + b * self.dlen / avgdl)
        T = self.TF.tocoo(); tf = np.minimum(T.data, 255)
        d = (tf * (k1 + 1) / (tf + K[T.row]) + delta) * bidf[T.col]
        self.B = sp.csr_matrix((d, (T.col, T.row)), shape=(NV, NJ))
    def qvec(self, Q):
        W = Q.copy(); W.data = 1 + np.log(W.data); W = (W @ sp.diags(self.idf)).tocsr(); W.eliminate_zeros()
        return W
    def score(self, Q, w_roc=0.5, qmult=None, parts=False):
        """qmult : multiplicateur par terme (poids réduit des termes de méthode, etc.)."""
        W = self.qvec(Q); F = W.copy(); F.data[:] = 1
        if qmult is not None: W = (W @ sp.diags(qmult)).tocsr(); F = (F @ sp.diags(qmult)).tocsr()
        nr = np.sqrt(np.asarray(W.multiply(W).sum(1)).ravel()); nr[nr == 0] = 1
        W = sp.diags(1 / nr) @ W
        roc = np.asarray((W @ self.R).todense()); bm = np.asarray((F @ self.B).todense())
        mR = roc.max(1, keepdims=True); mB = bm.max(1, keepdims=True); mR[mR == 0] = 1; mB[mB == 0] = 1
        if parts: return roc / mR, bm / mB
        return w_roc * roc / mR + (1 - w_roc) * bm / mB
def ranks(S, sc):
    out = []
    for k, x in enumerate(S):
        s = sc[k]; out.append(int((s > s[x['i']]).sum()) + 1 if s[x['i']] > 0 else 9999)
    return np.array(out)
def metr(r): return dict(n=len(r), top1=int((r <= 1).sum()), top5=int((r <= 5).sum()), top10=int((r <= 10).sum()), top25=int((r <= 25).sum()), med=int(np.median(r)), mrr=round(float((1 / r).mean()), 3))
def fmt(m): return f"top1={m['top1']:3d} top5={m['top5']:3d} top10={m['top10']:3d} top25={m['top25']:3d} méd={m['med']:3d} MRR={m['mrr']:.3f}"
def sel_top(n, abs_only=False): return ((rta >= 0) & (rta < n)) if abs_only else ((rt >= 0) & (rt < n))
def sel_samp(n): return (rs >= 0) & (rs < n)
def sel_final():
    """Sélection retenue : tous les articles collectés qui ont un résumé ; pour les revues qui en ont moins de 30, on ajoute leurs articles sans résumé (titre seul)."""
    cnt = np.bincount(jrn[hasabs], minlength=NJ)
    return hasabs | ((cnt[jrn] < 30) & (rt >= 0) & (rt < 100))

"""Variante du banc d'essai : statistiques de base calculées une fois par sélection, puis pondérations dérivées à la demande."""
from exp import *
class Base:
    def __init__(self, sel, minn=2, dfmin=4, dfmax=0.5, Xm=None, wdoc=None):
        Xm = X if Xm is None else Xm
        ids = np.flatnonzero(sel); Xs = Xm[ids]; js = jrn[ids]; self.ids = ids; self.js = js
        M1 = sp.csr_matrix((np.ones(len(ids), np.float32), (js, np.arange(len(ids)))), shape=(NJ, len(ids))); self.M1 = M1
        TF = (M1 @ Xs).tocsr(); self.nart = np.asarray(M1.sum(1)).ravel(); self.has = self.nart > 0; self.N = int(self.has.sum())
        T2 = TF.copy(); T2.data = (T2.data >= minn).astype(np.float32); T2.eliminate_zeros(); df = np.asarray(T2.sum(0)).ravel()
        ok = (df >= dfmin) & (df <= dfmax * self.N); self.ok = ok
        self.idf = np.where(ok, np.log((self.N + 1) / (df + 1)) + 1, 0).astype(np.float32)
        A = Xs.copy(); A.data = 1 + np.log(A.data); A = A @ sp.diags(self.idf); A.eliminate_zeros()
        nr = np.sqrt(np.asarray(A.multiply(A).sum(1)).ravel()); nr[nr == 0] = 1
        self.A = (sp.diags(1 / nr) @ A).tocsr()
        Mw = M1 if wdoc is None else sp.csr_matrix((wdoc[ids].astype(np.float32), (js, np.arange(len(ids)))), shape=(NJ, len(ids)))
        self.cen = (Mw @ self.A).tocsr()                        # somme des vecteurs d'articles normalisés
        self.TF = (TF @ sp.diags(ok.astype(np.float32))).tocsr(); self.TF.eliminate_zeros()
        Xb = Xs.copy(); Xb.data[:] = 1
        self.DF = ((M1 @ Xb) @ sp.diags(ok.astype(np.float32))).tocsr(); self.DF.eliminate_zeros()   # nb d'articles de la revue contenant le terme
        self.jdf = np.asarray((self.TF > 0).sum(0)).ravel(); self.dlen = np.asarray(self.TF.sum(1)).ravel()
        self.ctf = np.asarray(self.TF.sum(0)).ravel()
    def keepmask(self, minn=2, rel=0.0):
        """Terme gardé pour une revue si fréquence ≥ max(minn, rel × nb d'articles de la revue)."""
        K = self.TF.tocoo(); th = np.maximum(minn, rel * self.nart[K.row])
        m = K.data >= th
        return sp.csr_matrix((np.ones(m.sum(), np.float32), (K.row[m], K.col[m])), shape=K.shape)
    def roc(self, keep, top=None, quant=True, power=1.0):
        cen = self.cen.multiply(keep).tocsr(); cen.eliminate_zeros()
        if power != 1.0: cen.data = cen.data ** power
        if top:
            for j in range(NJ):
                s, e = cen.indptr[j], cen.indptr[j + 1]
                if e - s > top: d = cen.data[s:e]; th = np.partition(d, -top)[-top]; d[d < th] = 0
            cen.eliminate_zeros()
        if quant:
            mx = np.asarray(cen.max(1).todense()).ravel(); mx[mx == 0] = 1; rowmx = np.repeat(mx, np.diff(cen.indptr))
            cen.data = np.maximum(1, np.minimum(255, np.round(cen.data / rowmx * 255))) * rowmx / 255
        nr = np.sqrt(np.asarray(cen.multiply(cen).sum(1)).ravel()); nr[nr == 0] = 1
        return (sp.diags(1 / nr) @ cen).T.tocsr()
    def bm25(self, keep, k1=1.2, b=0.75, mode='tf', kappa=0, cap=255):
        bidf = np.log(1 + (self.N - self.jdf + 0.5) / (self.jdf + 0.5)).astype(np.float32)
        if mode == 'tf':
            T = self.TF.multiply(keep).tocoo(); tf = np.minimum(T.data, cap)
            avgdl = self.dlen[self.has].mean(); K = k1 * (1 - b + b * self.dlen / avgdl); d = tf * (k1 + 1) / (tf + K[T.row]) * bidf[T.col]
        elif mode == 'tfn':                                      # fréquence ramenée à 100 articles (invariante à la taille)
            T = self.TF.multiply(keep).tocoo(); tf = T.data * 100 / (self.nart[T.row] + kappa)
            d = tf * (k1 + 1) / (tf + k1) * bidf[T.col]
        elif mode == 'dfn':                                      # % d'articles de la revue contenant le terme
            T = self.DF.multiply(keep).tocoo(); tf = T.data * 100 / (self.nart[T.row] + kappa)
            d = tf * (k1 + 1) / (tf + k1) * bidf[T.col]
        return sp.csr_matrix((d.astype(np.float32), (T.col, T.row)), shape=(NV, NJ))
    def lm(self, keep, lam=0.5):
        T = self.TF.multiply(keep).tocoo(); pc = self.ctf / self.ctf.sum()
        d = np.log(1 + (1 - lam) / lam * (T.data / self.dlen[T.row]) / pc[T.col])
        return sp.csr_matrix((d.astype(np.float32), (T.col, T.row)), shape=(NV, NJ))
    def qw(self, Q, qmult=None, sub=False):
        W = Q.copy(); W.data = 1 + np.log(W.data); W = (W @ sp.diags(self.idf)).tocsr(); W.eliminate_zeros()
        F = W.copy(); F.data[:] = 1
        if qmult is not None: W = (W @ sp.diags(qmult)).tocsr(); F = (F @ sp.diags(qmult)).tocsr()
        nr = np.sqrt(np.asarray(W.multiply(W).sum(1)).ravel()); nr[nr == 0] = 1
        return (sp.diags(1 / nr) @ W).tocsr(), F
def norm(a):
    m = a.max(1, keepdims=True); m[m == 0] = 1; return a / m
def dense(Wq, M): return np.asarray((Wq @ M).todense())

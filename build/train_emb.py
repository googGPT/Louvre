"""Plongements appris sur le corpus de l'Atlas (régression logistique multinomiale de rang réduit, type fastText supervisé ; Joulin et al., 2017) :
   texte -> somme pondérée TF-IDF des vecteurs de termes (E) -> score par revue (W). Appris pour prédire la revue d'un article.
   Correction du déséquilibre par ajustement des logits (Menon et al., 2021) : on apprend avec + log(nb d'articles), on peut le retirer ensuite.
   usage : train_emb.py <dim> <nb_termes_max> <epochs> <sortie.npz> [all]   (all = articles d'évaluation inclus, pour la version livrée)"""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from exp2 import *
D = int(sys.argv[1]); VMAX = int(sys.argv[2]); EPOCHS = int(sys.argv[3]); OUTF = sys.argv[4]; ALL = len(sys.argv) > 5 and sys.argv[5] == 'all'
DROP = float(os.environ.get('DROP', 0.3)); LR = float(os.environ.get('LR', 0.002)); WD = float(os.environ.get('WD', 0.0)); BS = 2048
rng = np.random.default_rng(0)
sel = sel_final() if ALL else (sel_final() & ~ev)
B = Base(sel)
# vocabulaire du modèle : termes les plus répandus (nb de revues qui les emploient ≥ 2 fois), unigrammes d'abord à égalité
T2 = B.TF.copy(); T2.data = (T2.data >= 2).astype(np.float32); dfj = np.asarray(T2.sum(0)).ravel() * B.ok
order = np.argsort(-dfj, kind='stable'); mv = order[:VMAX]; mv = mv[dfj[mv] >= 4]; mv.sort()
print('termes du modèle', len(mv), 'df min', dfj[mv].min(), 'unigrammes', sum('_' not in vocab[t] for t in mv), flush=True)
def feats(A):
    A = A[:, mv].tocsr(); nr = np.sqrt(np.asarray(A.multiply(A).sum(1)).ravel()); nr[nr == 0] = 1
    return (sp.diags(1 / nr) @ A).tocsr().astype(np.float32)
Xin = feats(B.A); y = B.js; n = Xin.shape[0]
cls = np.flatnonzero(B.has); cmap = -np.ones(NJ, int); cmap[cls] = np.arange(len(cls)); yc = cmap[y]; C = len(cls)
logn = np.log(B.nart[cls]).astype(np.float32)
names = ['reg', 'regv']; S = {k: load_set(k) for k in names}
Qf = {k: feats(B.qw(qmatrix(S[k], stop=STOP_EN, accents=False))[0]) for k in names}
E = (rng.standard_normal((len(mv), D)) * 0.05).astype(np.float32); W = np.zeros((C, D), np.float32); bias = np.zeros(C, np.float32)
P = [E, W, bias]; M1_ = [np.zeros_like(p) for p in P]; V1_ = [np.zeros_like(p) for p in P]; step = 0
def evalq(beta=0.0):
    out = []
    for k in names:
        lg = (Qf[k] @ E) @ W.T + bias + beta * logn; sc = np.zeros((len(S[k]), NJ), np.float32); sc[:, cls] = lg - lg.min() + 1
        out.append(metr(ranks(S[k], sc)))
    return out
t0 = time.time(); nsteps = EPOCHS * (n // BS)
for ep in range(EPOCHS):
    perm = rng.permutation(n); tot = 0
    for s in range(0, n - BS + 1, BS):
        idx = np.sort(perm[s:s + BS]); xb = Xin[idx]
        if DROP > 0: xb = xb.copy(); xb.data *= (rng.random(len(xb.data)) > DROP) / (1 - DROP)
        H = xb @ E; lg = H @ W.T + bias + logn
        lg -= lg.max(1, keepdims=True); p = np.exp(lg); p /= p.sum(1, keepdims=True)
        tot += -np.log(p[np.arange(BS), yc[idx]] + 1e-9).sum()
        p[np.arange(BS), yc[idx]] -= 1; p /= BS
        g = [xb.T @ (p @ W), p.T @ H, p.sum(0)]
        step += 1; lr = LR * min(1, step / 200) * (0.5 * (1 + np.cos(np.pi * step / nsteps)) * 0.95 + 0.05)
        for q, (prm, gr) in enumerate(zip(P, g)):
            gr = np.asarray(gr, np.float32)
            if WD and q < 2: gr = gr + WD * prm
            M1_[q] = 0.9 * M1_[q] + 0.1 * gr; V1_[q] = 0.999 * V1_[q] + 0.001 * gr * gr
            prm -= lr * (M1_[q] / (1 - 0.9 ** step)) / (np.sqrt(V1_[q] / (1 - 0.999 ** step)) + 1e-8)
    m0 = evalq(0.0); m5 = evalq(0.5)
    print(f"ép {ep+1} perte {tot/n:.3f} {round(time.time()-t0)}s | beta=0 reg {m0[0]['top10']} {m0[0]['mrr']} regv {m0[1]['top10']} {m0[1]['mrr']} | beta=.5 reg {m5[0]['top10']} {m5[0]['mrr']} regv {m5[1]['top10']} {m5[1]['mrr']}", flush=True)
np.savez(OUTF, E=E, W=W, bias=bias, mv=mv, cls=cls, logn=logn, idf=B.idf[mv])

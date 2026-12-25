# Nettoyage des données du site, rejoué à chaque mise à jour (update.sh, après build_data.py et appliquer_corrections.py).
# Corrige site/data/journaux.json, guides.json et appels.json d'après des règles (guides/regles_nettoyage.json)
# et la fiche OpenAlex du jour (work/enriched.json si update.sh vient de le produire, sinon guides/cache_openalex.json).
# Peut être relancé sans risque : le résultat est le même. Ne devine jamais une valeur : ce qui n'est pas
# vérifiable est signalé « à vérifier » (encadré « Correction » de la fiche) et listé dans guides/a_verifier.json.
# Usage : python3 guides/nettoyage.py [dossier_data]      (par défaut site/data du dépôt)
import json, os, re, sys, base64, datetime, difflib, unicodedata, collections   # bibliothèques standard uniquement

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # dossier du dépôt
DATA = sys.argv[1] if len(sys.argv) > 1 else os.path.join(BASE, "site/data")   # dossier des fichiers du site
R = json.load(open(os.path.join(BASE, "guides/regles_nettoyage.json")))         # règles éditables
TODAY = datetime.date.today().isoformat()                                         # date du jour (filtre des appels)
PJ, PG, PA = (os.path.join(DATA, f) for f in ("journaux.json", "guides.json", "appels.json"))
D = json.load(open(PJ)); J = D["J"]                                               # fiches revues
G = json.load(open(PG))                                                           # fiches « consignes »
A = json.load(open(PA)) if os.path.exists(PA) else {"appels": {}}                 # appels à contributions
CORR = json.load(open(os.path.join(BASE, "guides/corrections_acces.json")))["revues"]   # corrections d'accès vérifiées à la main (prioritaires)
N = collections.Counter()                                                         # compteur des corrections par règle
AV = collections.defaultdict(list)                                                # « à vérifier » par revue

# ---------- Fiche OpenAlex du jour ----------
def load_src():
    p = os.path.join(BASE, "work/enriched.json")                                  # produit par enrich.py pendant update.sh
    if os.path.exists(p):
        return {k.rsplit("/", 1)[-1]: v for k, v in json.load(open(p))["src"].items()}, "work/enriched.json"
    c = json.load(open(os.path.join(BASE, "guides/cache_openalex.json")))
    return c["src"], "cache OpenAlex du " + c["date"]
SRC, SRC_NAME = load_src()
src = lambda j: SRC.get(j.get("oaid") or "") or {}

def norm(t):                                                                      # titre comparable (sans accents, ponctuation, « the »)
    t = unicodedata.normalize("NFKD", t or "").encode("ascii", "ignore").decode().lower().replace("&", " and ")
    return re.sub(r"[^a-z0-9]+", " ", re.sub(r"^the ", "", t)).strip()
def same_title(j, s):                                                             # la fiche OpenAlex désigne-t-elle bien la même revue ?
    names = [s.get("display_name") or ""] + (s.get("alternate_titles") or [])
    return max((difflib.SequenceMatcher(None, norm(j["t"]), norm(n)).ratio() for n in names), default=0) >= 0.85

def note(j, txt):                                                                 # ajoute une phrase à l'encadré « Correction » (une seule fois)
    cur = j.get("nt") or ""
    if txt not in cur: j["nt"] = (cur.rstrip(" .") + ". " + txt) if cur else txt
def verif(j, txt):                                                                # point « à vérifier » : note visible + liste de suivi
    note(j, txt); AV[str(j["i"])].append(txt)

# ---------- 1. ISSN : somme de contrôle (modulo 11) ----------
def issn_ok(s):
    if not re.fullmatch(r"\d{4}-\d{3}[\dX]", s or ""): return False
    d = s.replace("-", ""); ck = (11 - sum(int(c) * (8 - k) for k, c in enumerate(d[:7])) % 11) % 11
    return d[7] == ("X" if ck == 10 else str(ck))
def dist(a, b): return sum(x != y for x, y in zip(a, b)) + abs(len(a) - len(b))   # nombre de caractères différents
for j in J:
    bad = [s for s in j.get("is", []) if not issn_ok(s)]
    if not bad: continue
    s = src(j); cand = [x for x in (s.get("issn") or []) if issn_ok(x) and x not in j["is"]] if s and same_title(j, s) else []
    for b in bad:
        k = j["is"].index(b)
        best = min(cand, key=lambda x: dist(x, b), default=None)                  # ISSN OpenAlex le plus proche de la valeur fautive
        if best and dist(best, b) <= 2:
            j["is"][k] = best; cand.remove(best); N["1 ISSN remplacé (OpenAlex)"] += 1
            note(j, f"ISSN {b} (somme de contrôle invalide) remplacé par {best} (OpenAlex)")
        else:
            j["is"][k] = None; N["1 ISSN invalide retiré"] += 1
            removed = j.setdefault("_rm", []); removed.append(b)
    j["is"] = [x for x in dict.fromkeys(j["is"]) if x]
    for b in j.pop("_rm", []):
        if j["is"]: note(j, f"ISSN {b} retiré : ce n'est pas un ISSN valide (somme de contrôle)")
        else: verif(j, f"ISSN {b} retiré : ce n'est pas un ISSN valide (somme de contrôle) ; ISSN correct à vérifier")
    if not j["is"]: del j["is"]

# ---------- 2 et 12. Frais de soumission : une seule valeur affichée ----------
AMT = lambda t: [int(x) for x in re.findall(r"(\d+) USD", t or "")]                # montants en USD cités dans un texte
for j in J:
    g = G.get(str(j["i"])); fs = (g or {}).get("frais_soumission") or ""
    if not g: continue
    m = re.match(r"^(\d+) USD", fs)
    if j.get("fee") is None and m:                                                # montant connu par le guide seulement (le site faisait déjà ce report)
        j["fee"] = int(m.group(1)); j["feeg"] = 1; N["2 frais repris du guide (fiche vide)"] += 1
    elif j.get("fee") and not j.get("feeg") and m and int(m.group(1)) != j["fee"]:
        if j["fee"] in AMT(fs):                                                   # deux tarifs (membre / non-membre) cohérents : on met d'abord celui de la fiche
            parts = [p.strip() for p in re.split(r",\s*(?=\d+ USD)", fs.split(" ; ")[0])]
            first = [p for p in parts if p.startswith(f"{j['fee']} USD")]
            if first:
                rest = [p for p in parts if p not in first]
                g["frais_soumission"] = " ; ".join(first + rest + fs.split(" ; ")[1:]); N["2 frais : tarifs cohérents réordonnés"] += 1
        else:                                                                     # vrai désaccord : la page des consignes (datée) est plus récente
            old, src_ = j["fee"], ("page officielle consultée en novembre 2026" if j.get("fees") == "officiel" else "compilation publique d'avril 2026")
            j["fee"] = int(m.group(1)); j["feeg"] = 1
            j["feed"] = f"Montant affiché relevé sur la page des consignes le {g.get('verifie_le', '')} ; ancien montant {old} $ ({src_}{' : ' + j['feed'] if j.get('feed') and not j['feed'].startswith('Montant affiché') else ''})"
            N["2 frais : deux montants -> le plus récent"] += 1
    elif j.get("fee") and not j.get("feeg") and fs.startswith("aucun (indiqué"):  # la revue dit « aucun frais » sur sa page datée : elle prime
        old = j["fee"]; j["fee"] = 0; j["feeg"] = 1
        j["feed"] = f"Aucun frais d'après la page de la revue relevée le {g.get('verifie_le', '')} ; ancien montant {old} $ (compilation antérieure)"
        N["2 frais : page « aucun » plus récente"] += 1
    elif j.get("fee") and not j.get("feeg") and fs.startswith("aucun mentionné"):  # 12. la page ne dit rien : on écrit le montant sourcé de la fiche
        g["frais_soumission"] = f"{j['fee']} USD (montant de la source citée sous la fiche ; la page des consignes ne le précise pas)"
        N["12 guide « aucun mentionné » -> montant"] += 1

# ---------- 3. Accès : « Diamant » contredit par un APC (et inverse) ----------
def model(s):                                                                     # même règle que build_data.py
    apc = s.get("apc_usd")
    if s.get("is_in_doaj") or s.get("is_oa"):
        if apc: return "Accès ouvert (APC)"
        if s.get("is_in_doaj"): return "Diamant (OA sans frais)"
        return "Accès ouvert (frais inconnus)"
    return "Abonnement / hybride"
for j in J:
    k = str(j["i"]); g = G.get(k) or {}; s = src(j); ga = str(g.get("apc") or "")
    if k in CORR: continue                                                        # déjà recoupé à la main avec le DOAJ
    guide_apc = bool(re.match(r"^\d", ga) and float(re.match(r"[\d.]+", ga).group()) > 0)
    guide_none = ga.startswith("aucun (indiqué")
    diam_conflict = (j.get("oa", "").startswith("Diamant") and (guide_apc or j.get("apc")))
    inv_conflict = (j.get("apc") and guide_none)
    if not (diam_conflict or inv_conflict) or not s: continue
    fresh = model(s); fapc = s.get("apc_usd")
    if diam_conflict and fapc:                                                    # APC confirmé par la fiche OpenAlex du jour
        j["oa"], j["apc"] = fresh, fapc; N["3 Diamant -> APC confirmé (OpenAlex)"] += 1
        note(j, f"Modèle d'accès corrigé : APC de {fapc} USD confirmé par OpenAlex ({SRC_NAME})")
    elif inv_conflict and not fapc and s.get("is_in_doaj"):                      # la revue et OpenAlex disent « sans APC »
        j["oa"] = fresh; j["apc"] = 0; N["3 APC -> sans APC (revue + OpenAlex)"] += 1
        note(j, f"APC retiré : la page de la revue et OpenAlex ({SRC_NAME}) n'indiquent aucun APC")
    elif diam_conflict:
        if j.get("apc") and not fapc: j["apc"] = 0                                 # « Diamant » + montant : on suit la base (0) et on signale
        verif(j, f"Modèle d'accès à vérifier : la page de la revue indique un APC ({ga or str(j.get('apc')) + ' USD'}) alors qu'OpenAlex et le DOAJ n'en indiquent pas")
        N["3 Diamant/APC à vérifier"] += 1
    else:
        verif(j, f"APC à vérifier : la page de la revue indique « aucun » alors qu'OpenAlex indique {fapc} USD")
        N["3 APC/aucun à vérifier"] += 1

# ---------- 4 et 8. Adresses des sites ----------
DEAD = ["emeraldinsight.com", "journals.elsevier.com", "interscience.wiley.com", "blackwellpublishing.com", "blackwell-synergy.com", "informaworld.com",
        "metapress.com", "springerlink.com", "jstor.org/journals", "ingentaconnect.com/content", "oxfordjournals.org", "journals.cambridge.org", "wiley.com/bw/",
        "wiley.com/WileyCDA", "sagepub.com/journals/Journal", "mitpressjournals.org", "bepress.com", "elsevier.com/wps/", "elsevier.com/locate", "tandf.co.uk",
        "palgrave-journals.com", "onlinelibrary.wiley.com/journal/10.", "muse.jhu.edu/journals/", "books.google."]
is_dead = lambda u: any(d in (u or "") for d in DEAD)
URL_OK = re.compile(r"^https?://[A-Za-z0-9.-]+\.[A-Za-z]{2,}(:\d+)?(/\S*)?$")
JUNK = re.compile(r"books\.google|openurl|hathitrust|serialssolutions|exlibris|primo|catalog|discover\.|library", re.I)
PUBDOM = ("sciencedirect.com elsevier.com wiley.com tandfonline.com taylorandfrancis.com springer.com springeropen.com sagepub.com emerald.com "
          "emeraldgrouppublishing.com oup.com cambridge.org jstor.org mdpi.com inderscience.com degruyter.com degruyterbrill.com informs.org aeaweb.org "
          "uchicago.edu mit.edu nature.com palgrave.com worldscientific.com nowpublishers.com annualreviews.org cairn.info apa.org aom.org aaahq.org "
          "igi-global.com iospress.com ieee.org bristoluniversitypress.co.uk frontiersin.org hindawi.com scielo.br econometricsociety.org jhu.edu "
          "ingentaconnect.com kluwerlawonline.com openedition.org erudit.org persee.fr routledge.com akjournals.com").split()
HTTPS = re.compile(r"^http://(?:[a-z0-9-]+\.)*(?:" + "|".join(re.escape(d) for d in PUBDOM) + r")(?::\d+)?(?:/|$)", re.I)   # domaine d'éditeur connu (https assuré)

def from_guide(page):                                                             # adresse de la revue déduite d'une page de consignes relevée dans un navigateur
    p = page or ""
    for rx, out in [(r"tandfonline\.com/.*journalCode=([a-z0-9]+)", "https://www.tandfonline.com/journals/{}"),
                    (r"tandfonline\.com/toc/([a-z0-9]+)/", "https://www.tandfonline.com/journals/{}"),
                    (r"(?:www\.cambridge\.org|cambridgecore\.org)/core/journals/([a-z0-9-]+)", "https://www.cambridge.org/core/journals/{}"),
                    (r"academic\.oup\.com/([a-z0-9]+)/", "https://academic.oup.com/{}"),
                    (r"sciencedirect\.com/journal/([a-z0-9-]+)", "https://www.sciencedirect.com/journal/{}"),
                    (r"link\.springer\.com/journal/(\d+)", "https://link.springer.com/journal/{}"),
                    (r"onlinelibrary\.wiley\.com/page/journal/(\d{7}[\dX])/", "https://onlinelibrary.wiley.com/journal/{}"),
                    (r"journals\.sagepub\.com/author-instructions/([A-Za-z0-9]+)", "https://journals.sagepub.com/home/{}")]:
        m = re.search(rx, p)
        if m: return out.format(m.group(1).lower() if "sagepub" in out else m.group(1))
    return None
FAM = {"Wiley": "wiley", "Taylor & Francis": "tandf|taylorandfrancis|routledge", "SAGE Publishing": "sagepub", "Oxford University Press": "oup\\.com|oxfordjournals",
       "Cambridge University Press": "cambridge", "Elsevier BV": "elsevier|sciencedirect", "Springer Science+Business Media": "springer",
       "Palgrave Macmillan": "palgrave", "De Gruyter": "degruyter", "Emerald Publishing Limited": "emerald"}
on_pub = lambda u, pub: bool(FAM.get(pub) and re.search(FAM[pub], u or "", re.I))

def fix_dead(j):                                                                  # règles sûres pour les domaines retirés
    u = j.get("url") or ""; s = src(j); g = G.get(str(j["i"])) or {}
    m = re.match(r"^https?://(?:www\.)?journals\.elsevier\.com/([a-z0-9-]+)/?$", u)
    if m: return "https://www.sciencedirect.com/journal/" + m.group(1)
    m = re.match(r"^https?://([a-z0-9]+)\.oxfordjournals\.org/?$", u)
    if m and m.group(1) != "www": return "https://academic.oup.com/" + m.group(1)
    m = re.match(r"^https?://onlinelibrary\.wiley\.com/journal/10\.\d+/(?:\(ISSN\)|%28ISSN%29)(\d{4})-(\d{3}[\dX])", u, re.I)
    if m: return f"https://onlinelibrary.wiley.com/journal/{m.group(1)}{m.group(2)}"
    m = re.match(r"^https?://(?:www\.|info\.)?emeraldinsight\.com/", u)
    if m:
        q = re.search(r"issn=(\d{4}-\d{3}[\dX])", u)
        iss = q.group(1) if q else (s.get("issn_l") if issn_ok(s.get("issn_l") or "") and same_title(j, s) else None) or next(iter(j.get("is") or []), None)
        if iss: return "https://www.emerald.com/insight/publication/issn/" + iss
    m = re.match(r"^https?://(?:www\.)?mitpressjournals\.org/loi/([a-z0-9]+)", u)
    if m: return "https://direct.mit.edu/" + m.group(1)
    h = s.get("homepage_url")                                                     # sinon : site actuel donné par OpenAlex
    if h and h != u and not is_dead(h) and URL_OK.match(h): return h
    return from_guide(g.get("page"))                                              # sinon : site déduit de la page des consignes

for j in J:
    u = j.get("url")
    if u and not URL_OK.match(u):                                                 # 4. adresse malformée (liste de liens collés)
        c = [x.strip("{} ") for x in u.split(",")]
        c = [x for x in c if URL_OK.match(x) and not JUNK.search(x)]
        key = norm(j["t"]).replace(" ", "")
        best = sorted(c, key=lambda x: (key[:12] not in x.lower().replace("-", ""), not x.startswith("https")))
        if best: j["url"] = best[0]
        else: del j["url"]
        N["4 adresse malformée corrigée"] += 1
for k, r in R["editeurs_transferts"].items():                                     # 9. transferts d'éditeur confirmés
    if k.startswith("_"): continue
    j = J[int(k)]
    if norm(j["t"]) != norm(r["t"]): sys.exit(f"Titre inattendu pour {k} : {j['t']} (attendu : {r['t']}). Corriger regles_nettoyage.json.")
    if j.get("pub") == r["ancien"]:
        j["pub"] = r["nouveau"]; N["9 éditeur transféré"] += 1
        note(j, f"Éditeur mis à jour : {r['nouveau']} (auparavant {r['ancien']}) ; source : OpenAlex et {r['preuve']}")
    if j.get("url") and not on_pub(j["url"], r["nouveau"]) and on_pub(j["url"], r["ancien"]) or is_dead(j.get("url")):
        new = r.get("url") or (from_guide((G.get(k) or {}).get("page")) if on_pub((G.get(k) or {}).get("page"), r["nouveau"]) else None)
        if new and new != j.get("url"): j["url"] = new; N["9 adresse chez le nouvel éditeur"] += 1
    if j.get("url") and on_pub(j["url"], r["ancien"]) and not on_pub(j["url"], r["nouveau"]):
        verif(j, f"Adresse du site encore chez l'ancien éditeur ({r['ancien']}) : nouvelle adresse chez {r['nouveau']} à vérifier")
for k, r in R["editeurs_exceptions"].items():
    if k.startswith("_"): continue
    j = J[int(k)]; j["pub"] = r["garder"]; verif(j, r["note"]); N["9 exception éditeur (à vérifier)"] += 1
def rewrite_only(u, j):                                                           # réécritures sûres sans source externe (pour les pages de consignes)
    jj = dict(j, url=u, oaid=None); g0 = G.pop(str(j["i"]), None)                 # pas de repli OpenAlex / page de consignes ici
    try: return fix_dead(jj)
    finally:
        if g0 is not None: G[str(j["i"])] = g0
for j in J:
    old = j.get("url"); g = G.get(str(j["i"])) or {}
    if is_dead(old):                                                              # 8. domaines retirés
        new = fix_dead(j)
        if new and new != old: j["url"] = new; N["8 adresse sur domaine retiré remplacée"] += 1
        else: N["8 adresse sur domaine retiré conservée (pas d'alternative sûre)"] += 1
    if is_dead(g.get("page")):                                                    # page « consignes » sur le même domaine retiré
        new = j.get("url") if g["page"] == old and not is_dead(j.get("url")) else rewrite_only(g["page"], j)
        if new and new != g["page"]: g["page"] = new; N["8 page des consignes sur domaine retiré remplacée"] += 1
def https(u):
    if u and HTTPS.match(u):
        N["8 http -> https"] += 1; return "https://" + u[7:]
    return u
for j in J:
    if j.get("url"): j["url"] = https(j["url"])
    if j.get("feeu"): j["feeu"] = https(j["feeu"])
for g in G.values():
    if g.get("page"): g["page"] = https(g["page"])

# ---------- 9 (suite). Variantes d'un même éditeur ----------
for j in J:
    p = j.get("pub"); v = R["editeurs_variantes"].get(p)
    if v: j["pub"] = v; N["9 variante d'éditeur unifiée"] += 1
    s = src(j); op = s.get("host_organization_name")
    if p and op and op != p and norm(op) == norm(p) and op != v:                   # même nom à l'accent près : forme OpenAlex accentuée
        j["pub"] = op; N["9 variante d'éditeur unifiée"] += 1

# ---------- 5. Notes fixes ----------
for k, r in R["notes"].items():
    if k.startswith("_"): continue
    j = J[int(k)]
    if norm(j["t"]) != norm(r["t"]): sys.exit(f"Titre inattendu pour {k} : {j['t']}")
    verif(j, r["note"]); N["5 note fixe"] += 1

# ---------- 6 et 7. Mots-clés propres au journal (affichage) ----------
# Le ciblage n'utilise pas ce champ (il lit corpus.json et corpus-index.txt) : on le corrige pour l'affichage et la recherche texte.
def stem(w):                                                                      # copie de la racinisation de build_data.py
    for suf, rep in (('ational', 'ate'), ('ization', 'ize'), ('isation', 'ize'), ('fulness', 'ful'), ('ousness', 'ous'), ('iveness', 'ive'),
                     ('ities', 'ity'), ('ments', 'ment'), ('ings', ''), ('ing', ''), ('ies', 'y'), ('sses', 'ss'), ('ed', ''), ('es', 'e'), ('s', '')):
        if w.endswith(suf) and len(w) - len(suf) >= 3:
            w = w[: len(w) - len(suf)] + rep; break
    if w.endswith('ss') is False and w.endswith('e') and len(w) > 4: w = w[:-1]
    return w
CP = os.path.join(DATA, "corpus.json")
KW_DONE = D["meta"].get("kw_nettoyes") == D["meta"].get("built")                 # build_data.py régénère kw à chaque build : ne traiter qu'une fois
if os.path.exists(CP) and not KW_DONE:
    C = json.load(open(CP)); vocab_ids = C["vocab"]
    gl = collections.Counter(); loc = collections.defaultdict(collections.Counter)  # mots des titres d'articles : global et par revue
    WORD = re.compile(r"[a-zà-öø-ÿœ]+")                                          # mots avec accents (build_data.py coupe « étude » en « tude »)
    for i, arts in C["art"].items():
        for a in arts:
            ws = WORD.findall(a[0].lower()); gl.update(ws); loc[int(i)].update(ws)
    for j in J:
        gl.update({w: 3 for w in WORD.findall((j["t"] + " " + " ".join(x[0] + " " + x[1] for x in j.get("top", []))).lower())})
    by_stem = collections.defaultdict(list); piece = collections.defaultdict(list)   # racine -> mots ; morceau ASCII -> mots accentués
    for w in gl:
        if len(w) > 2 and w.isascii(): by_stem[stem(w)].append(w)
        if not w.isascii():
            for pc in re.findall(r"[a-z]+", w):
                if len(pc) > 2: piece[pc].append(w); piece[stem(pc)].append(w)
    words = sorted(gl)
    import bisect
    def full(tok, i):                                                             # racine -> mot complet le plus fréquent (titres de la revue, puis corpus)
        c = by_stem.get(tok) or []
        if gl[tok] >= 3 and gl[tok] >= 0.2 * max((gl[w] for w in c), default=0): return tok   # c'est déjà un mot courant (pas une forme rare : « climat » < « climate »)
        c = c + piece.get(tok, [])                                                # morceau d'un mot accentué (« sultats » -> « résultats »)
        if not c:                                                                 # repli : mots qui commencent par la racine
            k = bisect.bisect_left(words, tok)
            while k < len(words) and words[k].startswith(tok): c.append(words[k]); k += 1
        return max(c, key=lambda w: (loc[i][w], gl[w])) if c else tok
    BL = [re.compile(x) for x in R["motcles_liste_noire"]["motifs"]]
    BL2 = [re.compile(x) for x in R["motcles_liste_noire"]["motifs_si_formules"]]
    MV = set(R["motcles_liste_noire"]["mots_vides_autres_langues"]); MV |= {stem(w) for w in MV if len(w) > 3}   # « cette » -> « cett »
    def title_phrase(kw, j):                                                      # bigramme qui reprend le nom de la revue (« management scienc »)
        tw = [stem(w) for w in re.findall(r"[a-z]+", j["t"].lower()) if len(w) > 2]
        bg = {tw[k] + " " + tw[k + 1] for k in range(len(tw) - 1)}
        return " " in kw and kw in bg
    # termes de chaque revue classés par poids de Rocchio (index binaire), pour remplacer les mots-clés retirés
    raw = base64.b64decode(open(os.path.join(DATA, "corpus-index.txt")).read()) if os.path.exists(os.path.join(DATA, "corpus-index.txt")) else b""
    jx = {r[0]: r for r in C.get("jx", [])}
    def ranked(i):
        r = jx.get(i)
        if not r: return []
        _, off, n, _, _ = r; ids = []; p = off; prev = 0
        for _ in range(n):
            v = 0; sh = 0
            while True:
                b = raw[p]; p += 1; v |= (b & 127) << sh; sh += 7
                if b < 128: break
            prev += v; ids.append(prev)
        w = raw[p:p + n]
        return [vocab_ids[t].replace("_", " ") for t, _ in sorted(zip(ids, w), key=lambda x: -x[1])]
    STEMMED = re.compile(r"^[a-z ]+$")
    for j in J:
        kw = j.get("kw") or []
        if not kw: continue
        bl = BL + BL2 if any(b.search(k) for k in kw for b in BL) else BL          # termes ambigus retirés seulement en présence de formules
        sw = sum(1 for k in kw if set(k.split()) & MV or {full(w, j["i"]) for w in k.split()} & MV) >= 2   # revue non anglophone : mots grammaticaux à retirer
        bad = lambda k: any(b.search(k) for b in bl) or title_phrase(k, j) or (sw and bool(set(k.split()) & MV))
        keep = [k for k in kw if not bad(k)]
        if len(keep) < len(kw):
            N["7 revues avec mots-clés parasites retirés"] += 1
            for t in ranked(j["i"]):                                              # compléter jusqu'à 12 avec les termes suivants de la revue
                if len(keep) >= len(kw): break
                if t not in keep and not bad(t): keep.append(t)
        out = []
        for k in keep:
            ws = [full(w, j["i"]) for w in k.split()]
            if len(ws) == 2 and ws[0] == ws[1]: ws = ws[:1]                       # « introduction introduction » -> « introduction »
            d = " ".join(ws)
            if sw and set(ws) & MV: continue                                      # mot grammatical visible seulement après réécriture (« dans »)
            if d not in out: out.append(d)
        if out != kw: N["6 revues avec mots-clés réécrits en mots complets"] += 1
        j["kw"] = out

# ---------- 10. Valeurs aberrantes des consignes ----------
for k, g in G.items():
    j = J[int(k)] if k.isdigit() and int(k) < len(J) else None
    if j is None: continue
    dl = g.get("delais_jours") or {}; notes = []
    d1 = dl.get("premiere_decision_j")
    if isinstance(d1, (int, float)) and d1 < 3:
        notes.append(f"1re décision en {d1} j : moyenne publiée qui inclut les rejets sans évaluation (desk reject)"); N["10 délai 1re décision < 3 j étiqueté"] += 1
    for dk, lab in (("acceptation_j", "soumission → acceptation"), ("decision_apres_revue_j", "décision après évaluation"), ("publication_en_ligne_j", "acceptation → en ligne")):
        v = dl.get(dk)
        if isinstance(v, (int, float)) and v > 730:
            notes.append(f"délai {lab} de {v} j : à vérifier"); N["10 délai > 730 j à vérifier"] += 1
    if notes:
        g["delais_note"] = " ; ".join(notes)
        for t in notes: (verif if "vérifier" in t else note)(j, t[0].upper() + t[1:])
    ta = g.get("taux_acceptation") or ""
    m = re.match(r"^(\d+) ?%", ta)
    if m and int(m.group(1)) > 60 and "à vérifier" not in ta:
        g["taux_acceptation"] = ta + " (à vérifier : taux inhabituellement élevé)"; N["10 taux d'acceptation > 60 % à vérifier"] += 1
        AV[k].append("taux d'acceptation " + ta)
    rm = g.get("resume_mots")
    if isinstance(rm, (int, float)) and rm <= 40:
        g["resume_mots"] = f"{rm} (à vérifier : limite inhabituellement basse)"; N["10 résumé ≤ 40 mots à vérifier"] += 1
        AV[k].append(f"résumé {rm} mots")
    # mots_max < 2 000 : déjà signalé par le site et les pages statiques (« limite basse ») ; rien à ajouter.

# ---------- 11. Appels à contributions ----------
AP = A["appels"]; before = sum(len(v) for v in AP.values())
for k, lst in list(AP.items()):                                                   # appels qui ne sont pas des numéros spéciaux
    rules = R["appels_a_retirer"].get(k, [])
    keep = []
    for a in lst:
        t = a.get("titre") or ""; u = a.get("url") or ""
        if any(re.search(r["motif"], t) for r in rules): N["11 appel de conférence retiré"] += 1; continue
        if re.search(r"\b(conference|workshop|symposium)\b", t, re.I) and not re.search(r"special[_ -]?issue", u + " " + t, re.I):
            N["11 appel de conférence retiré"] += 1; continue
        if a.get("date_limite") and a["date_limite"] < TODAY: N["11 appel expiré retiré"] += 1; continue
        keep.append(a)
    AP[k] = keep
grp = collections.defaultdict(list)                                               # même appel rattaché à deux revues
for k, lst in AP.items():
    for a in lst: grp[(norm(a.get("titre")), a.get("date_limite"))].append((k, a))
def specific(a):                                                                  # l'adresse désigne-t-elle cet appel (et pas la page d'accueil de la revue) ?
    words = [w for w in norm(a.get("titre")).split() if len(w) > 4][:6]
    path = norm(re.sub(r"^https?://[^/]+", "", a.get("url") or ""))
    return sum(w in path for w in words) >= 2
for key, items in grp.items():
    if len({k for k, _ in items}) < 2: continue
    spec = [x for x in items if specific(x[1])]
    if spec:
        for k, a in items:
            if (k, a) not in spec:
                AP[k] = [x for x in AP[k] if x is not a]; N["11 appel en double retiré (adresse générique)"] += 1
                AV[k].append(f"appel « {a['titre'][:60]}… » retiré : même appel publié par {', '.join(J[int(x)]['t'] for x, _ in spec)} ; appel conjoint possible")
A["appels"] = {k: v for k, v in AP.items() if v}

# ---------- 13. Types et casse ----------
for j in J:
    if isinstance(j.get("y0"), str) and j["y0"].strip().isdigit(): j["y0"] = int(j["y0"]); N["13 y0 converti en entier"] += 1
    new = R["titres"].get(j["t"])
    t = new or j["t"]
    t = re.sub(r"(?<![A-Za-z])([dl]) (?=[aeiouyhéèêAEIOUYHÉ])", r"\1'", t) if re.search(r"\b(Revue|Journal de|Systèmes|Vie|gestion|management)\b", t) else t   # apostrophe française perdue
    t = re.sub(r"\(([a-z]{3,6})\)", lambda m: "(" + m.group(1).upper() + ")", t)   # sigle entre parenthèses
    if t != j["t"]: j["t"] = t; N["13 titre corrigé (casse/apostrophe)"] += 1

# ---------- Écriture ----------
D["meta"]["kw_nettoyes"] = D["meta"].get("built")                                # marque : mots-clés de ce build déjà traités
D["meta"]["sources"]["Nettoyage"] = f"règles guides/regles_nettoyage.json et {SRC_NAME}, appliquées le {TODAY}"
json.dump(D, open(PJ, "w"), ensure_ascii=False, separators=(",", ":"), allow_nan=False)
json.dump(G, open(PG, "w"), ensure_ascii=False, separators=(",", ":"))
if os.path.exists(PA) or AP: json.dump(A, open(PA, "w"), ensure_ascii=False, separators=(",", ":"))
PAV = os.path.join(BASE, "guides/a_verifier.json")
if KW_DONE and os.path.exists(PAV):                                               # relance sur le même build : garder les points déjà relevés
    for k, v in json.load(open(PAV)).get("revues", {}).items(): AV[k] = v["points"] + AV.get(k, [])
json.dump({"date": TODAY, "revues": {k: {"t": J[int(k)]["t"], "points": list(dict.fromkeys(v))} for k, v in sorted(AV.items(), key=lambda x: int(x[0]))}},
          open(PAV, "w"), ensure_ascii=False, indent=1)
for k, v in sorted(N.items()): print(f"{v:6d}  {k}")
print(len(AV), "revues avec des points « à vérifier » -> guides/a_verifier.json")

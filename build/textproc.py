"""Découpage en termes : même racinisation que le site, plus (nouveau) suppression des accents et mots vides français."""
import re, unicodedata
STOP_EN = set("""a about above after again against all also am an and any are as at be because been before being below between both but by
can could did do does doing down during each few for from further had has have having he her here hers herself him himself his how i if in into
is it its itself just me more most my myself no nor not now of off on once only or other our ours ourselves out over own same she should so some
such than that the their theirs them themselves then there these they this those through to too under until up very was we were what when where
which while who whom why will with would you your yours yourself yourselves using use used based study paper article research results result
find findings show shows suggest suggests provide provides evidence effect effects analysis data model approach also however may new two one first
within among across whether thus therefore furthermore moreover via toward towards per paper's examine examines investigate investigates literature
implications findings purpose design methodology originality value practical theoretical contribution contributions extant prior current recent
www http https doi org et al""".split())
# Mots vides français (sans accents, car les accents sont retirés avant) ; on évite les mots qui existent aussi en anglais avec un sens utile (car, plus, court, site…).
STOP_FR = set("""le la les un une des du de au aux ce cet cette ces mon son notre nos votre vos leur leurs je tu il elle nous vous ils elles on se sa ses
ne pas ni que qui quoi dont ou mais donc ainsi comme dans par pour sur sous vers avec sans entre chez depuis pendant avant apres lors selon afin
est sont etait etaient ete etre ont avait avaient avoir fait font faire peut peuvent permet permettent montre montrent propose proposons
cet aussi tres bien tout tous toute toutes autre autres meme memes quel quelle quels quelles lequel laquelle auquel
cependant toutefois alors lorsque puis encore deja peu moins tant tel telle tels telles chaque plusieurs certains certaines
article etude recherche resultats resultat analyse donnees modele approche travail travaux papier objectif partir travers
nous notre celui celle ceux celles ici cela ceci elles eux deux trois
une aux qu jusqu aujourd hui etc via""".split())
STOP = STOP_EN | STOP_FR
SUF = (('ational', 'ate'), ('ization', 'ize'), ('isation', 'ize'), ('fulness', 'ful'), ('ousness', 'ous'), ('iveness', 'ive'),
       ('ities', 'ity'), ('ments', 'ment'), ('ings', ''), ('ing', ''), ('ies', 'y'), ('sses', 'ss'), ('ed', ''), ('es', 'e'), ('s', ''))
_cache = {}
def stem(w):
    r = _cache.get(w)
    if r is not None: return r
    o = w
    for suf, rep in SUF:
        if w.endswith(suf) and len(w) - len(suf) >= 3:
            w = w[: len(w) - len(suf)] + rep
            break
    if w.endswith('ss') is False and w.endswith('e') and len(w) > 4: w = w[:-1]
    _cache[o] = w
    return w
_tok = re.compile(r'[a-z][a-z\-]+')
def deaccent(s):
    if s.isascii(): return s
    return unicodedata.normalize('NFD', s.replace('œ', 'oe').replace('Œ', 'oe').replace('æ', 'ae')).encode('ascii', 'ignore').decode('ascii')
def terms(text, stop=STOP, accents=True, bigrams=True):
    s = (text or '').lower().replace('-', ' ').replace("'", ' ').replace('’', ' ')
    if accents: s = deaccent(s)
    toks = [t for t in _tok.findall(s) if len(t) > 2 and t not in stop]
    st = [stem(t) for t in toks]
    return st + [st[i] + '_' + st[i + 1] for i in range(len(st) - 1)] if bigrams else st

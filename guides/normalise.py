"""Transforme les phrases repérées dans les guides aux auteurs en fiches courtes (faits seulement, pas de texte recopié)."""
import json, re, sys

NUM = r'(\d{1,2}[,. ]?\d{3}|\d{3,5})'

def num(s):
    return int(re.sub(r'[^\d]', '', s))

def amount(sents):
    """Premier montant monétaire trouvé dans les phrases, ex. « 160 USD »."""
    for s in sents:
        m = re.search(r'(A\$|AU\$|C\$|US\$|\$|USD|EUR|€|GBP|£)\s?([\d][\d,.]*)', s) or re.search(r'([\d][\d,.]*)\s?(USD|EUR|GBP|€|£)', s)
        if m:
            g = m.groups()
            cur, val = (g[0], g[1]) if not g[0][0].isdigit() else (g[1], g[0])
            cur = {'$': 'USD', 'US$': 'USD', 'A$': 'AUD', 'AU$': 'AUD', 'C$': 'CAD', '€': 'EUR', '£': 'GBP'}.get(cur, cur)
            v = re.sub(r'[.,](?=\d{3}\b)', '', val).rstrip('.,')
            return f"{v} {cur}"
    return None

def fiche(rec):
    g, ins = rec.get('g', {}), rec.get('ins', {}) or {}
    f = {}
    # Longueur : plus grand nombre de mots cité pour un article (hors résumé), et types d'articles
    longs = [s for s in g.get('longueur', []) + g.get('types_articles', []) if 'abstract' not in s.lower() and not re.search(r'book review|short (paper|article|communication)|comments?\b|letters?\b|brief report|research note|appendix|forum', s, re.I)]
    cands = []
    for s in longs:
        for m in re.finditer(NUM + r'\s*(?:-|–|to)?\s*(?:' + NUM + r')?\s*words', s, re.I):
            for x in m.groups():
                if x:
                    v = num(x)
                    if 1000 <= v <= 25000: cands.append(v)
    if cands: f['mots_max'] = max(cands)
    pg = [int(m.group(1) or m.group(2)) for x in g.get('longueur', []) + g.get('mise_en_forme', []) if not re.search(r'appendix|comments?\b|short|brief|letters?\b|\bnotes?\b', x, re.I) for m in [re.search(r'(?:exceed|up to|maximum of|no more than|no longer than|limited to|less than|equivalent to|length is)\s*(\d{2})\s*(?:double-spaced\s*)?(?:typewritten\s*)?pages|\b(\d{2}) pages max', x, re.I)] if m]
    if pg: f['pages_max'] = max(pg)
    if any(re.search(r'no (formal |fixed |strict )?(upper )?(word|page) limit|no word limits?|no hard upper', s, re.I) for s in g.get('longueur', [])):
        f['mots_max'] = f.get('mots_max') or 'pas de limite stricte'
    types = []
    for s in g.get('types_articles', []) + g.get('longueur', []):
        m = re.search(r'(research note|short (?:paper|communication)|review article|perspective|commentary|letter)s?[^.]{0,40}?' + NUM + r'\s*words', s, re.I)
        if m: types.append(f"{m.group(1).lower()} : {num(m.group(2))} mots")
    if types: f['autres_formats'] = sorted(set(types))
    # Résumé
    for s in g.get('resume', []):
        m = re.search(r'\b(\d{2,3})\s*words', s, re.I)
        if m and 40 <= int(m.group(1)) <= 400: f['resume_mots'] = int(m.group(1)); break
    if g.get('resume_structure'): f['resume_structure'] = 'mentionné'
    # Mots-clés
    W2N = {'one':'1','two':'2','three':'3','four':'4','five':'5','six':'6','seven':'7','eight':'8','ten':'10'}
    for s in [re.sub(r'\b(one|two|three|four|five|six|seven|eight|ten)\b', lambda m: W2N[m.group(1).lower()], x, flags=re.I) for x in g.get('mots_cles', [])]:
        m = re.search(r'\b(\d{1,2})\s*(?:to|-|–|and)\s*(\d{1,2})\b', s) or re.search(r'(?:maximum of|up to|no more than|at most)\s*(\w+)', s, re.I) or re.search(r'\b(\d)\b', s)
        if m and all(x.isdigit() and 1 <= int(x) <= 20 for x in m.groups()) and ((len(m.groups()) == 1 and int(m.group(1)) >= 3) or (len(m.groups()) == 2 and int(m.group(1)) < int(m.group(2)))):
            f['mots_cles'] = '-'.join(m.groups()) if len(m.groups()) == 2 else f"jusqu'à {m.group(1)}"; break
    if g.get('jel'): f['codes_jel'] = 'demandés ou mentionnés'
    def niveau(key):
        s = ' '.join(g.get(key, [])).lower()
        if not s: return None
        if re.search(r'mandatory|required|must', s): return 'obligatoire'
        if re.search(r'encouraged|recommended', s): return 'encouragé'
        if 'optional' in s: return 'optionnel'
        return 'mentionné'
    if niveau('highlights'): f['highlights'] = niveau('highlights')
    if niveau('resume_graphique'): f['resume_graphique'] = niveau('resume_graphique')
    # Références
    s = ' '.join(g.get('references', []))
    s = re.sub(r'Chicago,? IL|University of Chicago|Chicago:|Harvard Business|Harvard University', ' ', s)
    m = re.search(r'\b(APA|Harvard|Chicago|Vancouver)\b', s)
    if m: f['references'] = m.group(1)
    elif re.search(r'any (reference )?style', s, re.I): f['references'] = 'style libre à la soumission'
    # Évaluation
    s = ' '.join(g.get('evaluation', [])).lower()
    if re.search(r'triple', s): f['evaluation'] = 'triple anonyme'
    elif re.search(r'double', s): f['evaluation'] = 'double anonyme'
    elif re.search(r'single', s): f['evaluation'] = 'simple anonyme'
    elif 'open peer' in s: f['evaluation'] = 'ouverte'
    # Frais
    fs = g.get('frais_soumission', [])
    neg = re.compile(r'(does not|do not|doesn.t) charge (a |any )?submission|no submission fees?|there are no submission fees|without (a )?submission fee', re.I)
    pos = [x for x in fs if not neg.search(x)]
    a = amount(pos)
    if a:
        f['frais_soumission'] = a
        if any(re.search(r'not be refunded|non-refundable|nonrefundable|no refunds', x, re.I) for x in fs): f['frais_soumission'] += ', non remboursables'
        if any(re.search(r'member', x, re.I) for x in fs): f['frais_soumission'] += ' (tarif différent ou gratuit pour les membres)'
    elif any(re.search(r'tiered|fee schedule', x, re.I) for x in pos):
        f['frais_soumission'] = 'oui, barème par paliers'
    elif any(re.search(r'(attract|charge|require|accompanied by|introduc|pay)[^.]{0,40}submission fee|submission fee (of|is)|refunds? of submission fees|submission fee is refunded', x, re.I) for x in pos):
        f['frais_soumission'] = 'oui (montant à vérifier)'
    elif any(re.search(r'no submission fee for (current )?members', x, re.I) for x in fs):
        f['frais_soumission'] = 'gratuit pour les membres de l\'association (sinon à vérifier)'
    elif any(neg.search(x) for x in fs):
        f['frais_soumission'] = 'aucun (indiqué par la revue)'
    elif any(re.search(r'refunded the submission fee|the submission fee|submission fees? (will|must|are|is)', x, re.I) for x in pos):
        f['frais_soumission'] = 'oui (montant à vérifier)'
    else:
        f['frais_soumission'] = 'aucun mentionné'
    a = amount(g.get('apc', []))
    if a: f['apc'] = a
    s = ' '.join(x for x in g.get('modele_acces', []) if 'journal' in x.lower() or 'open access' in x.lower()).lower()
    if 'fully open access' in s or 'open access journal' in s: f['modele_acces'] = 'libre accès complet'
    elif 'supports open access' in s or 'hybrid' in s: f['modele_acces'] = 'hybride (libre accès optionnel)'
    elif 'subscription' in s: f['modele_acces'] = 'abonnement'
    if g.get('prepublication'): f['preprints'] = 'politique mentionnée'
    s = ' '.join(g.get('donnees', []))
    if s: f['donnees'] = 'déclaration de disponibilité' if re.search(r'statement', s, re.I) else 'politique de données'
    if g.get('ia'): f['ia'] = 'déclaration d\'usage de l\'IA générative'
    s = ' '.join(g.get('credit_orcid', []))
    if 'CRediT' in s: f['credit'] = 'déclaration CRediT'
    if 'ORCID' in s: f['orcid'] = 'mentionné'
    s = ' '.join(g.get('lettre_reviewers', [])).lower()
    if 'cover letter' in s: f['lettre_accompagnement'] = 'mentionnée'
    if 'reviewer' in s: f['suggestion_evaluateurs'] = 'mentionnée'
    if g.get('page_titre'): f['page_titre_separee'] = 'oui'
    if any('latex' in x.lower() for x in g.get('latex', [])): f['latex'] = 'modèle ou consignes LaTeX'
    s = ' '.join(g.get('langue', []))
    if re.search(r'American or British|British or American', s): f['anglais'] = 'britannique ou américain (cohérent)'
    elif 'British' in s or 'UK English' in s: f['anglais'] = 'britannique'
    elif 'American' in s or 'US English' in s: f['anglais'] = 'américain'
    s = ' '.join(g.get('systeme', []))
    m = re.search(r'Editorial Manager|ScholarOne|Manuscript Central|Editorial Express|Wiley Authors|Research Exchange', s)
    if m: f['systeme_soumission'] = m.group(0).replace('Manuscript Central', 'ScholarOne')
    if g.get('numeros_speciaux'): f['appels_a_contributions'] = 'mentionnés'
    if g.get('frais_couleur'): f['frais_couleur_ou_pages'] = 'mentionnés'
    d = {k: ins.get(k) for k in ('premiere_decision_j', 'decision_apres_revue_j', 'acceptation_j', 'publication_en_ligne_j') if ins.get(k)}
    if d: f['delais_jours'] = {k: int(v) for k, v in d.items()}
    if ins.get('taux_acceptation'): f['taux_acceptation'] = ins['taux_acceptation']
    f['page'] = rec.get('page')
    f['verifie_le'] = '2026-12-24'
    return f

if __name__ == '__main__':
    raw = json.load(open(sys.argv[1]))
    print(json.dumps({k: fiche(v) for k, v in raw.items()}, ensure_ascii=False, indent=1))

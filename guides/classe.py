"""Classe les phrases brutes (atlas_one_*.json) dans les mêmes champs que l'extracteur de page, puis en fait des fiches."""
import json, re, glob, sys
sys.path.insert(0, '/home/claude/work/guides')
from normalise import fiche
F = {
 'longueur': r'\b\d{1,2}[,.]?\d{3}\s*(-|–|to)?\s*(\d{1,2}[,.]?\d{3})?\s*words?\b|word (limit|count)|page limit|\b\d{2}\s*(double-spaced )?pages\b',
 'types_articles': r'(research (paper|article)|full.length|research note|review article|short (paper|communication)|perspective|commentary|letter)s?\s*\((approx\.?\s*|up to\s*|max(imum)?\.?\s*)?[\d,. –-]+\s*words',
 'resume': r'abstract[^.]{0,80}(?:approx\.\s*|ca\.\s*)?\b\d{2,3}\s*words|\b\d{2,3}\s*words?[^.]{0,40}abstract',
 'resume_structure': r'structured abstract',
 'mots_cles': r'\b(\d|one|two|three|four|five|six|seven|eight)\b[^.]{0,30}keywords|keywords[^.]{0,40}\b(\d|five|six|seven)\b',
 'jel': r'\bJEL\b',
 'highlights': r'\bhighlights\b[^.]{0,80}(required|mandatory|optional|encouraged|bullet)',
 'resume_graphique': r'graphical abstract[^.]{0,60}(required|mandatory|optional|encouraged)',
 'references': r'\b(APA|Harvard|Chicago|Vancouver)\b|reference style|any (reference )?style',
 'evaluation': r'(double|single|triple)[- ]?(blind|anonymi[sz]ed)|open peer review',
 'frais_soumission': r'submission (fee|charge)|handling (fee|charge)',
 'apc': r'(APC|article (publishing|processing) charge)[^.]{0,120}(\$|USD|EUR|€|GBP|£)\s?[\d,]{3,}|(\$|USD|€|£)\s?[\d,]{3,}[^.]{0,80}(APC|open access)',
 'modele_acces': r'fully open access|supports open access|hybrid|subscription|open access journal',
 'prepublication': r'preprint',
 'donnees': r'data (availability|sharing|statement|policy)|Option [A-D]\b',
 'ia': r'generative AI|AI-assisted|large language model',
 'credit_orcid': r'CRediT|\bORCID\b',
 'lettre_reviewers': r'cover letter|suggest(ed)? (potential )?reviewers',
 'page_titre': r'separate title page|title page \(with author details\)',
 'latex': r'LaTeX template|template',
 'mise_en_forme': r'double[- ]spac|font size|\b1[12][- ]?(pt|point)\b|footnotes|endnotes',
 'langue': r'(British|American|UK|US) English',
 'systeme': r'Editorial Manager|ScholarOne|Manuscript Central|Editorial Express|Research Exchange',
 'numeros_speciaux': r'call for papers',
 'frais_couleur': r'page charges?|colou?r[^.]{0,40}(charge|£|\$|€)',
}
CS = {'jel', 'credit_orcid'}
def classe(rec):
    g = {}
    for k, pat in F.items():
        rx = re.compile(pat) if k in CS else re.compile(pat, re.I)
        lim = 3 if k in ('longueur', 'types_articles', 'frais_soumission') else 1
        m = [s[:200] for s in rec['s'] if rx.search(s)][:lim]
        if m: g[k] = m
    return {'page': rec['page'], 'g': g, 'ins': {}}
if __name__ == '__main__':
    out = {}
    for f in sorted(glob.glob(sys.argv[1])):
        r = json.load(open(f)); out[str(r['id'])] = classe(r)
    json.dump(out, open(sys.argv[2], 'w'), ensure_ascii=False)
    print(len(out), 'revues classées')

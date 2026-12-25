# Version Python de l'extracteur de phrases AJX (identique à extracteur_page.js)
import re
from bs4 import BeautifulSoup
F={'longueur':r'\b\d{1,2}[,.]?\d{3}\s*(-|–|to)?\s*(\d{1,2}[,.]?\d{3})?\s*words?\b|word (limit|count)|page limit|\b\d{2}\s*pages\b',
'types_articles':r'(research (paper|article)|full.length|research note|review article|short (paper|communication)|perspective|commentary)s?\s*\((approx\.?\s*)?[\d,. –-]+\s*words',
'resume':r'abstract[^.]{0,80}\b\d{2,3}\s*words|\b\d{2,3}\s*words?[^.]{0,40}abstract','resume_structure':r'structured abstract',
'mots_cles':r'\b(\d|one|two|three|four|five|six|seven|eight)\b[^.]{0,30}keywords|keywords[^.]{0,40}\b(\d|five|six|seven)\b',
'jel':r'\bJEL\b','highlights':r'\bhighlights\b','resume_graphique':r'graphical abstract',
'references':r'\b(APA|Harvard|Chicago|Vancouver|MLA|AMA)\b|reference style|any (reference )?style',
'evaluation':r'double[- ]?(blind|anonymi[sz]ed)|single[- ]?(blind|anonymi[sz]ed)|open peer review|triple[- ]?(blind|anonymi)',
'frais_soumission':r'submission (fee|charge)|handling (fee|charge)|processing fee at submission',
'apc':r'(APC|article (publishing|processing) charge)[^.]{0,120}(\$|USD|EUR|€|GBP|£)\s?[\d,]{3,}|(\$|USD|€|£)\s?[\d,]{3,}[^.]{0,80}(APC|open access)',
'modele_acces':r'fully open access|gold open access journal|supports open access|hybrid|subscription journal|open access journal',
'prepublication':r'preprint','donnees':r'data (availability|sharing|statement|policy)|research data',
'ia':r'generative AI|AI-assisted|large language model|ChatGPT','credit_orcid':r'CRediT|\bORCID\b',
'lettre_reviewers':r'cover letter|suggest(ed)? (potential )?reviewers','page_titre':r'title page','latex':r'LaTeX|template',
'mise_en_forme':r'double[- ]spac|font size|\b1[12][- ]?(pt|point)\b|margins|footnotes|endnotes','langue':r'(British|American|UK|US) English|spelling',
'systeme':r'Editorial Manager|ScholarOne|Manuscript Central|Editorial Express|Wiley Authors|Research Exchange|Submittable|OJS',
'delais':r'\b\d{1,3}\s*(days|weeks)\b[^.]{0,60}(decision|review|acceptance|publication)|(decision|review|acceptance)[^.]{0,60}\b\d{1,3}\s*(days|weeks)\b|acceptance rate',
'numeros_speciaux':r'special issue|call for papers','frais_couleur':r'colou?r (figures|illustrations)[^.]{0,80}(charge|£|\$|€)|page charges?'}
CS={'jel','credit_orcid'}  # sans drapeau i en JS
def ajx(html):
  s=BeautifulSoup(html,'html.parser')
  for e in s(['script','style','noscript','nav','header','footer']): e.decompose()
  t=re.sub(r'\s+',' ',s.body.get_text() if s.body else '')
  S=[x for x in re.split(r'(?<=[.;!?])\s+(?=[A-Z(•])',t) if 12<len(x)<700]
  out={}
  for k,p in F.items():
    rx=re.compile(p, 0 if k in CS else re.I); m=[]
    for x in S:
      if rx.search(x):
        m.append(x[:230])
        if len(m)>=(4 if k in('longueur','types_articles') else 2): break
    if m: out[k]=m
  out['_n']=len(t); return out

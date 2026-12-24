import json,base64,io,re,sys
sys.path.insert(0,'/home/claude/work/guides')
from classe import classe
from normalise import fiche
from pypdf import PdfReader
d=json.load(open(sys.argv[1]))
out={}
for i,r in d.items():
  txt=''
  if r.get('pdf'):
    pr=PdfReader(io.BytesIO(base64.b64decode(r['pdf'])))
    txt=' '.join((p.extract_text() or '') for p in pr.pages)
    txt=re.sub(r'[\ufffd.]{4,}\s*\d*',' ',txt).replace('\ufffd','.')
  page_txt=r.get('txt','')
  k=page_txt.find('Submission process'); sub=page_txt[k:k+6000] if k>=0 else ''
  T=re.sub(r'\s+',' ',txt+' . '+sub)
  S=[s for s in re.split(r'(?<=[.;!?])\s+(?=[A-Z(•])',T) if 12<len(s)<700]
  f=fiche(classe({'page':r.get('pdfurl') or r['page'],'s':S}))
  f.pop('modele_acces',None)
  if 'manuscriptcentral' in page_txt or 'ScholarOne' in page_txt: f.setdefault('systeme_soumission','ScholarOne')
  if re.search(r'editorialmanager|Editorial Manager',page_txt): f.setdefault('systeme_soumission','Editorial Manager')
  out[i]=f
json.dump(out,open(sys.argv[2],'w'),ensure_ascii=False)
for i,f in out.items(): print(i,len(f),f.get('mots_max'),f.get('resume_mots'),f.get('mots_cles'),f.get('evaluation'))

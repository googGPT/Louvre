import json,glob,re
ALLOWED={
'resume_structure':{"obligatoire","mentionné"},'codes_jel':{"demandés ou mentionnés"},
'highlights':{"obligatoire","optionnel","mentionné"},'resume_graphique':{"obligatoire","optionnel","mentionné"},
'references':{"APA","Harvard","Chicago","Vancouver","IEEE","style libre à la soumission","auteur-date (règles de la revue)"},
'evaluation':{"double anonyme","simple anonyme","triple anonyme","ouverte","double anonyme sur option"},
'modele_acces':{"libre accès complet","hybride (libre accès optionnel)","abonnement"},
'systeme_soumission':{"ScholarOne","Editorial Manager","Editorial Express","Research Exchange","Wiley Authors","par courriel","OJS (site de la revue)"},
'lettre_accompagnement':{"obligatoire","mentionnée"},'suggestion_evaluateurs':{"obligatoire","possible","mentionnée"},
'page_titre_separee':{"oui"},'orcid':{"obligatoire","mentionné"},'credit':{"déclaration CRediT"},
'donnees':{"déclaration de disponibilité","politique de données"},'ia':{"déclaration d'usage de l'IA générative"},
'preprints':{"politique mentionnée"},'anglais':{"britannique","américain","britannique ou américain (cohérent)"},
'latex':{"modèle ou consignes LaTeX"},'frais_couleur_ou_pages':{"mentionnés"},'appels_a_contributions':{"mentionnés"}}
RX={'mots_cles':r"^(jusqu'à \d{1,2}|\d{1,2}-\d{1,2}|\d{1,2})$",
'frais_soumission':r"^(aucun \(indiqué par la revue\)|\d+ (USD|EUR|GBP)(, non remboursables)?|oui \(montant à vérifier\))$",
'apc':r"^\d+ (USD|EUR|GBP)$"}
INT={'mots_max':(1000,30000),'pages_max':(5,120),'resume_mots':(50,500)}
G='/home/claude/louvre/site/data/guides.json'; g=json.load(open(G))
core=lambda v: set(v)-{'apc','modele_acces','page','verifie_le'}
before=sum(1 for v in g.values() if core(v)); add=0; dropped=0
for fn in sorted(glob.glob('res_*.json')):
  try: d=json.load(open(fn))
  except Exception as e: print('ERR',fn,e); continue
  for i,f in d.items():
    if not isinstance(f,dict) or not str(f.get('page','')).startswith('http'): continue
    n={}
    for k,v in f.items():
      if k in ALLOWED: ok=v in ALLOWED[k]
      elif k in RX: ok=isinstance(v,str) and re.match(RX[k],v)
      elif k in INT: ok=isinstance(v,int) and INT[k][0]<=v<=INT[k][1]
      elif k in('page','verifie_le'): ok=True
      else: ok=False
      if ok: n[k]=v
      else: dropped+=1
    n['verifie_le']='2026-12-24'
    if len(core(n))<2: continue
    e=g.get(str(i),{})
    if core(e): continue
    for k in ('apc','modele_acces'):
      if k in e: n[k]=e[k]
    g[str(i)]=n; add+=1
json.dump(g,open(G,'w'),ensure_ascii=False,separators=(',',':'))
print('complètes',before,'->',sum(1 for v in g.values() if core(v)),'| ajoutées',add,'| champs rejetés',dropped)

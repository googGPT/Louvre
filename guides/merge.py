import json,sys
G='/home/claude/louvre/site/data/guides.json'
g=json.load(open(G))
core=lambda v: set(v)-{'apc','modele_acces','page','verifie_le'}
comp=lambda v: len(core(v))>0
before=sum(comp(v) for v in g.values()); add=0
for fn in sys.argv[1:]:
  for i,f in json.load(open(fn)).items():
    e=g.get(i,{})
    if comp(e) and 'manuel' not in fn: continue
    if len(core(f))<2: continue
    n=dict(f)
    for k in ('apc','modele_acces'):
      if k in e: n[k]=e[k]
    g[i]=n; add+=1
json.dump(g,open(G,'w'),ensure_ascii=False,separators=(',',':'))
print('complètes',before,'->',sum(comp(v) for v in g.values()),'| ajoutées',add)

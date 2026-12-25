# Fusionne les appels à contributions trouvés par les agents -> site/data/appels.json
import json,glob,re
A={}
for f in sorted(glob.glob('res_*.json')):
  for k,v in json.load(open(f)).items():
    for c in v:
      if not re.match(r'\d{4}-\d{2}-\d{2}$',c.get('date_limite','')) or c['date_limite']<'2026-12-25' or not str(c.get('url','')).startswith('http'): continue
      if k=='2187': continue  # résumés dus en juin 2026 : appel fermé aux nouveaux auteurs
      A.setdefault(k,[]).append({'titre':c['titre'][:220],'date_limite':c['date_limite'],'url':c['url']})
json.dump({'verifie_le':'2026-12-25','appels':A},open('/home/claude/louvre/site/data/appels.json','w'),ensure_ascii=False,separators=(',',':'))
print(len(A),sum(len(v) for v in A.values()))

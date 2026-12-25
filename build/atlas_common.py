"""Fonctions communes : disciplines (même règle que discOf dans index.html), accès OpenAlex."""
import json, re, time, urllib.request
D_AJG = {"FINANCE":["FIN"],"ACCOUNT":["ACC"],"ECON":["ECO"],"BUS HIST & ECON HIST":["ECO"],"STRAT":["STR"],"ETHICS-CSR-MAN":["STR","RSE"],"REGIONAL STUDIES, PLANNING AND ENVIRONMENT":["RSE"],"ORG STUD":["ORG"],"HRM&EMP":["ORG"],"PSYCH (WOP-OB)":["ORG"],"MKT":["MKT"],"INFO MAN":["SI"],"INNOV":["SI"],"OPS&TECH":["OPS"],"OR&MANSCI":["OPS"],"ENT-SBM":["ENT"],"IB&AREA":["ENT"],"PUB SEC":["PUB"],"MDEV&EDU":["PUB"],"SECTOR":["SEC"],"PSYCH (GENERAL)":["SOC"],"SOC SCI":["SOC"]}
D_FN = {"FIN":["FIN"],"ACC":["ACC"],"GEN MAN":["STR"],"STRAT":["STR"],"MIS":["SI"],"INNOV":["SI"],"MKG":["MKT"],"HRM":["ORG"],"ORG STUD":["ORG"],"PUB MAN":["PUB"],"HLTH":["PUB"],"EDUC":["PUB"],"BUS SOC":["RSE"],"LOG":["OPS"],"INT":["ENT"],"SECTOR":["SEC"],"BUS HIST":["ECO"]}
D_FOR = {"3501":["ACC"],"3502":["FIN"],"3503":["STR"],"3504":["SEC"],"3505":["ORG"],"3506":["MKT"],"3507":["STR"],"3508":["SEC"],"3509":["OPS"],"3599":["STR"],"3801":["ECO"],"3802":["ECO"],"3803":["ECO"],"3899":["ECO"],"4609":["SI"],"4801":["SEC"],"4905":["AUT"]}
D_OA = [(r"financ","FIN"),(r"accounting","ACC"),(r"econom","ECO"),(r"organizational behavior|human resource","ORG"),(r"strategy|business and international|general business|management science","STR"),(r"marketing","MKT"),(r"information|innovation|technology|artificial|computer","SI"),(r"operations|industrial|logistic|transport","OPS"),(r"public|health|education|pediatric|nursing|medic","PUB"),(r"tourism|law","SEC"),(r"planetary|environment|energy|renewable|geograph|ecolog","RSE"),(r"sociolog|psycholog|gender|decision sciences|political|social|anthropolog|philosoph","SOC")]
def disc_of(j):
    d = set(D_AJG.get(j.get('ajgf'), []) + D_FN.get(j.get('fnd'), []) + D_FOR.get(str(j.get('for')), []))
    if not d and j.get('top'):
        sf = j['top'][0][1] or ''
        d.add(next((c for rx, c in D_OA if re.search(rx, sf, re.I)), 'AUT'))
    return d or {'AUT'}
def get(url):
    for k in range(5):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'journal-atlas-research/1.0'})
            with urllib.request.urlopen(req, timeout=90) as r: return json.load(r)
        except Exception: time.sleep(2 + 4 * k)
    return None
def inv(ix):
    pos = {p: w for w, ps in (ix or {}).items() for p in ps}
    return ' '.join(pos[k] for k in sorted(pos))
def ntitle(t): return re.sub(r'[^a-z0-9]+', ' ', (t or '').lower()).strip()

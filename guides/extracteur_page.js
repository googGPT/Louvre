window.AJX = function(html){
  const d = new DOMParser().parseFromString(html,'text/html');
  d.querySelectorAll('script,style,noscript,nav,header,footer').forEach(e=>e.remove());
  const t = (d.body ? d.body.textContent : '').replace(/\s+/g,' ');
  const S = t.split(/(?<=[.;!?])\s+(?=[A-Z(•])/).filter(s=>s.length>12 && s.length<700);
  const F = {
    longueur: /\b\d{1,2}[,.]?\d{3}\s*(-|–|to)?\s*(\d{1,2}[,.]?\d{3})?\s*words?\b|word (limit|count)|page limit|\b\d{2}\s*pages\b/i,
    types_articles: /(research (paper|article)|full.length|research note|review article|short (paper|communication)|perspective|commentary)s?\s*\((approx\.?\s*)?[\d,. –-]+\s*words/i,
    resume: /abstract[^.]{0,80}\b\d{2,3}\s*words|\b\d{2,3}\s*words?[^.]{0,40}abstract/i,
    resume_structure: /structured abstract/i,
    mots_cles: /\b(\d|one|two|three|four|five|six|seven|eight)\b[^.]{0,30}keywords|keywords[^.]{0,40}\b(\d|five|six|seven)\b/i,
    jel: /\bJEL\b/,
    highlights: /\bhighlights\b/i,
    resume_graphique: /graphical abstract/i,
    references: /\b(APA|Harvard|Chicago|Vancouver|MLA|AMA)\b|reference style|any (reference )?style/i,
    evaluation: /double[- ]?(blind|anonymi[sz]ed)|single[- ]?(blind|anonymi[sz]ed)|open peer review|triple[- ]?(blind|anonymi)/i,
    frais_soumission: /submission (fee|charge)|handling (fee|charge)|processing fee at submission/i,
    apc: /(APC|article (publishing|processing) charge)[^.]{0,120}(\$|USD|EUR|€|GBP|£)\s?[\d,]{3,}|(\$|USD|€|£)\s?[\d,]{3,}[^.]{0,80}(APC|open access)/i,
    modele_acces: /fully open access|gold open access journal|supports open access|hybrid|subscription journal|open access journal/i,
    prepublication: /preprint/i,
    donnees: /data (availability|sharing|statement|policy)|research data/i,
    ia: /generative AI|AI-assisted|large language model|ChatGPT/i,
    credit_orcid: /CRediT|\bORCID\b/,
    lettre_reviewers: /cover letter|suggest(ed)? (potential )?reviewers/i,
    page_titre: /title page/i,
    latex: /LaTeX|template/i,
    mise_en_forme: /double[- ]spac|font size|\b1[12][- ]?(pt|point)\b|margins|footnotes|endnotes/i,
    langue: /(British|American|UK|US) English|spelling/i,
    systeme: /Editorial Manager|ScholarOne|Manuscript Central|Editorial Express|Wiley Authors|Research Exchange|Submittable|OJS/i,
    delais: /\b\d{1,3}\s*(days|weeks)\b[^.]{0,60}(decision|review|acceptance|publication)|(decision|review|acceptance)[^.]{0,60}\b\d{1,3}\s*(days|weeks)\b|acceptance rate/i,
    numeros_speciaux: /special issue|call for papers/i,
    frais_couleur: /colou?r (figures|illustrations)[^.]{0,80}(charge|£|\$|€)|page charges?/i
  };
  const out = {};
  for (const [k,re] of Object.entries(F)) { const m=[]; for (const s of S){ if(re.test(s)){ m.push(s.slice(0,230)); if(m.length>=(k==='longueur'||k==='types_articles'?4:2)) break; } } if(m.length) out[k]=m; }
  out._n = t.length;
  return out;
};
'ok'

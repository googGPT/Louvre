// Rang de la vraie revue pour chaque article : node rang_vraie_revue.js <index.html> <dossier données> <sample.json>
// Variables facultatives : CW=30 (poids du prestige, 0 par défaut), OUT=fichier.json (détail par article), METH=1 (remplit le champ méthode avec x.m), NTOP=5.
const fs = require("fs");
const html = fs.readFileSync(process.argv[2], "utf8");
const common = html.slice(html.indexOf("/* ---------------- algorithme de ciblage"), html.indexOf("let VID = null;"));
const block = html.slice(html.indexOf("let VID = null;"), html.indexOf("async function refine(){"));
const S = JSON.parse(fs.readFileSync(process.argv[4], "utf8"));
process.chdir(process.argv[3]);
const J = JSON.parse(fs.readFileSync("journaux.json","utf8")).J; for (const j of J) j._p = 0;
if (process.env.CW) { const PTS = { fn:{"1*":5,"1":4,"2":3,"3":2,"4":1}, ajg:{"4*":5,"4":4,"3":3,"2":2,"1":1}, abdc:{"A*":4,"A":3,"B":2,"C":1} };   // même score de prestige que le site
  for (const j of J) { const p = [PTS.fn[j.fn]||0, PTS.ajg[j.ajg]||0, (PTS.abdc[j.abdc]||0)*1.25].sort((a,b)=>b-a); j._p = p[0] + 0.25*(p[1]+p[2]) + (j.ft?2:0); } }
const corpusRaw = JSON.parse(fs.readFileSync("corpus.json","utf8"));
let vals = {}; const $ = s => ({ get value(){ return vals[s]??""; }, set innerHTML(v){} });
const toast = ()=>{}, esc = x => String(x), rowHTML = () => "", sampleFn = null, refine = null;
const idxTxt = fs.existsSync("corpus-index.txt") ? fs.readFileSync("corpus-index.txt","utf8") : (fs.existsSync("corpus.bin") ? fs.readFileSync("corpus.bin").toString("base64") : ""); const embTxt = fs.existsSync("corpus-emb.txt") ? fs.readFileSync("corpus-emb.txt","utf8") : ""; const fetch = async (u) => ({ json: async () => corpusRaw, text: async () => /corpus-emb/.test(String(u)) ? embTxt : idxTxt });
let CORPUS = null;
const OUT = process.env.OUT;
let B2 = block; for (const [k,v] of Object.entries(JSON.parse(process.env.P||"{}"))) { const re = new RegExp("\\b"+k+" = [^,;]+"); if (!re.test(B2)) throw "param "+k; B2 = B2.replace(re, k+" = "+v); }
eval(common + B2.replace("LAST = { res: res.slice(0,40)", "ALL = res; LAST = { res: res.slice(0,40)") + `
var ALL;
(async () => { const ranks = [], rows = [];
 for (const x of S) {
  vals = { "#ct": x.t, "#ca": x.a, "#ck": x.k || "", "#cm": (process.env.METH && x.m) || "", "#cw": process.env.CW || "0", "#capc": "" }; ALL = null; const t0 = Date.now();
  await runMatch();
  let r = (ALL||[]).findIndex(z => z.i === x.i); r = r < 0 ? 9999 : r + 1; ranks.push(r);
  rows.push({ i: x.i, journal: x.journal, t: x.t, rank: r, ms: Date.now()-t0, top1: (ALL&&ALL[0])?ALL[0].i:-1, top: (ALL||[]).slice(0,(+process.env.NTOP)||3).map(z=>J[z.i].t), topi: (ALL||[]).slice(0,25).map(z=>z.i), rel: (ALL||[]).slice(0,10).map(z=>+z.rel.toFixed(3)), nvois: (typeof LAST!=="undefined"&&LAST&&LAST.arts) ? LAST.arts.filter(a=>a.s>=VOIS_MIN).length : 0, nvois10: (ALL||[]).slice(0,10).filter(z=>z.best&&z.best.some(b=>b.s>=VOIS_MIN)).length });
 }
 const n = ranks.length, at = k => ranks.filter(r=>r<=k).length;
 const med = [...ranks].sort((a,b)=>a-b)[Math.floor(n/2)], mrr = ranks.reduce((s,r)=>s+1/r,0)/n;
 console.log("n="+n, "top1="+at(1), "top5="+at(5), "top10="+at(10), "top25="+at(25), "top100="+at(100), "médiane="+med, "MRR="+mrr.toFixed(3));
 if (OUT) fs.writeFileSync(OUT, JSON.stringify(rows, null, 0));
})();`);

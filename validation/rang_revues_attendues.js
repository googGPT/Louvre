// Rang de pertinence de revues attendues pour des résumés d'essai : node rang_revues_attendues.js <index.html> <dossier données> <cas.json> <attendus.json>
// cas.json : [{id,t,a,k,m}] ; attendus.json : {id: ["Titre de revue", ...]}. Sortie : JSON {id: {revue: rang}}.
const fs = require("fs"), path = require("path");
const html = fs.readFileSync(process.argv[2], "utf8");
const common = html.slice(html.indexOf("/* ---------------- algorithme de ciblage"), html.indexOf("let VID = null;"));
const block = html.slice(html.indexOf("let VID = null;"), html.indexOf("async function refine(){"));
const S = JSON.parse(fs.readFileSync(process.argv[4], "utf8")), EXP = JSON.parse(fs.readFileSync(process.argv[5], "utf8"));
process.chdir(process.argv[3]);
const J = JSON.parse(fs.readFileSync("journaux.json","utf8")).J; for (const j of J) j._p = 0;
const corpusRaw = JSON.parse(fs.readFileSync("corpus.json","utf8"));
let vals = {}; const $ = s => ({ get value(){ return vals[s]??""; }, set innerHTML(v){} });
const toast = ()=>{}, esc = x => String(x), rowHTML = () => "", sampleFn = null, refine = null;
const idxTxt = fs.readFileSync("corpus-index.txt","utf8"), embTxt = fs.existsSync("corpus-emb.txt") ? fs.readFileSync("corpus-emb.txt","utf8") : "";
const fetch = async (u) => ({ json: async () => corpusRaw, text: async () => /corpus-emb/.test(String(u)) ? embTxt : idxTxt });
let CORPUS = null;
eval(common + block.replace("LAST = { res: res.slice(0,40)", "ALL = res; LAST = { res: res.slice(0,40)") + `
var ALL;
(async () => { const out = {};
 const byT = new Map(J.map(j => [j.t.toLowerCase(), j.i]));
 for (const x of S) { if (!EXP[x.id]) continue;
  vals = { "#ct": x.t, "#ca": x.a, "#ck": x.k || "", "#cm": x.m || "", "#cw": "0", "#capc": "" }; ALL = null;
  await runMatch(); out[x.id] = {};
  for (const name of EXP[x.id]) { const i = byT.get(name.toLowerCase()); let r = (ALL||[]).findIndex(z => z.i === i); out[x.id][name] = i == null ? null : (r < 0 ? 9999 : r + 1); }
 }
 console.log(JSON.stringify(out));
})();`);

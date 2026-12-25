"use strict";
/* ============ Outils de soumission : exploitent les fiches « guide aux auteurs » (GUIDES) ============
   1. Filtres par consignes  2. Mon manuscrit passe-t-il tel quel ?  3. Liste de contrôle  4. Cascade  5. Comparateur */
const OT = { tab: "filtres", cmp: [], cas: [], chk: null };
const FN_ORD = ["1*","1","2","3","4"], AJG_ORD = ["4*","4","3","2","1"], ABDC_ORD = ["A*","A","B","C"];
const gOf = i => GUIDES[i] || {};
const isReal = g => g && !g.consignes_en_ligne && !g.source_fiche;
const num = v => (typeof v === "number" ? v : null);
const taux = g => { const m = /^(\d+)%/.exec(g.taux_acceptation || ""); return m ? +m[1] : null; };
const d1 = g => (g.delais_jours || {}).premiere_decision_j ?? null;
const dRev = g => { const d = g.delais_jours || {}; return d.decision_apres_revue_j ?? d.premiere_decision_j ?? (g.publication_semaines ? g.publication_semaines * 7 : null); };
const feeFree = (j, g) => j.fee === 0 || /^aucun/.test(g.frais_soumission || "");
const kwRange = s => { if (!s) return null; let m;
  if ((m = /^jusqu'à (\d+)/.exec(s))) return [1, +m[1]];
  if ((m = /^(\d+)-(\d+)/.exec(s))) return [+m[1], +m[2]];
  if ((m = /^(\d+)$/.exec(s))) return [+m[1], +m[1]]; return null; };
const rankOK = (v, ord, min) => !min || (v && ord.indexOf(v) > -1 && ord.indexOf(v) <= ord.indexOf(min));
const TITLES = () => OT._t || (OT._t = new Map(J.map((j, i) => [j.t.toLowerCase(), i])));
function pickIdx(val){ return TITLES().get(String(val || "").trim().toLowerCase()); }

function outilsShell(){
  const sec = document.getElementById("v-outils"); if (!sec || sec.dataset.ok) return; sec.dataset.ok = 1;
  sec.innerHTML = `
  <div class="hero"><h2>Outils de soumission</h2>
    <p>Ces outils exploitent les consignes aux auteurs de chaque revue : filtrer selon vos contraintes, voir où votre manuscrit passe tel quel, préparer la liste des pièces, estimer le temps d'une suite de soumissions et comparer des revues.</p>
    <div class="quick" id="otabs">
      <button data-ot="filtres">Filtrer par consignes</button><button data-ot="manuscrit">Mon manuscrit passe-t-il ?</button>
      <button data-ot="checklist">Liste de contrôle</button><button data-ot="cascade">Cascade de soumissions</button><button data-ot="comparer">Comparer des revues</button><button data-ot="refus">Après un refus</button><button data-ot="souscote">Revues sous-cotées</button><button data-ot="appels">Appels à contributions</button></div></div>
  <datalist id="otitles">${J.map(j => `<option value="${esc(j.t)}">`).join("")}</datalist>
  <div id="obody"></div>`;
  sec.addEventListener("click", e => { const b = e.target.closest("[data-ot]"); if (b) { OT.tab = b.dataset.ot; renderOutils(); } });
}
function rankSelects(p){
  return `<div class="fgroup"><label>FNEGE au moins</label><select id="${p}fn"><option value="">—</option>${FN_ORD.map(x=>`<option>${x}</option>`).join("")}</select></div>
  <div class="fgroup"><label>AJG au moins</label><select id="${p}ajg"><option value="">—</option>${AJG_ORD.map(x=>`<option>${x}</option>`).join("")}</select></div>
  <div class="fgroup"><label>ABDC au moins</label><select id="${p}abdc"><option value="">—</option>${ABDC_ORD.map(x=>`<option>${x}</option>`).join("")}</select></div>`;
}
const rankPass = (j, p) => rankOK(j.fn, FN_ORD, $("#"+p+"fn").value) && rankOK(j.ajg, AJG_ORD, $("#"+p+"ajg").value) && rankOK(j.abdc, ABDC_ORD, $("#"+p+"abdc").value);

function renderOutils(){
  outilsShell();
  const m = /#outils\/comparer=([\d,]+)/.exec(location.hash);
  if (m && !OT._shared) { OT._shared = 1; OT.tab = "comparer"; OT.cmp.splice(0, 9, ...m[1].split(",").map(Number).filter(i => J[i]).slice(0, 5)); }
  document.querySelectorAll("#otabs button").forEach(b => b.classList.toggle("on", b.dataset.ot === OT.tab));
  const ob = $("#obody"); ob.replaceWith(ob.cloneNode(false));  /* repart d'un conteneur neuf : supprime les anciens écouteurs */
  ({ filtres: oFiltres, manuscrit: oManuscrit, checklist: oChecklist, cascade: oCascade, comparer: oComparer, refus: oRefus, souscote: oSousCote, appels: oAppels })[OT.tab]();
}

/* ---------- 1. Filtres par consignes ---------- */
function oFiltres(){
  $("#obody").innerHTML = `<div class="layout"><aside class="filters">
    <div class="fgroup"><label><input type="checkbox" id="of_free"> Soumission gratuite</label></div>
    <div class="fgroup"><label for="of_apc">APC maximum (USD)</label><input type="number" id="of_apc" min="0" step="500" placeholder="sans limite"></div>
    <div class="fgroup"><label><input type="checkbox" id="of_oa"> Libre accès complet seulement</label></div>
    <div class="fgroup"><label for="of_eval">Évaluation</label><select id="of_eval"><option value="">Peu importe</option><option>double anonyme</option><option>simple anonyme</option><option>triple anonyme</option><option>ouverte</option></select></div>
    <div class="fgroup"><label for="of_words">Mon article fait (mots)</label><input type="number" id="of_words" min="0" step="500" placeholder="ex. 9000"></div>
    <div class="fgroup"><label for="of_d1">1re décision en moins de (jours)</label><input type="number" id="of_d1" min="0" step="10"></div>
    <div class="fgroup"><label for="of_ar">Taux d'acceptation d'au moins (%)</label><input type="number" id="of_ar" min="0" max="100" step="1"></div>
    <div class="fgroup"><label><input type="checkbox" id="of_hl"> Pas de highlights obligatoires</label></div>
    <div class="fgroup"><label><input type="checkbox" id="of_ga"> Pas de résumé graphique obligatoire</label></div>
    <div class="fgroup"><label><input type="checkbox" id="of_known" checked> Seulement les revues avec consignes propres</label></div>
    ${rankSelects("of_")}
    <p class="note">Une case absente sur une fiche veut dire « non trouvé ». Un filtre sur un champ (délai, taux, mots) écarte les revues où ce champ est inconnu.</p>
  </aside><div><div class="bar"><span id="of_count"></span> <button class="btn ghost" id="of_csv">Exporter la liste (CSV)</button></div><div class="list" id="of_list"></div></div></div>`;
  if (window.myCrit && myCrit()) fillCrit("of_", myCrit());
  const go = () => {
    const free = $("#of_free").checked, apc = +$("#of_apc").value || null, oa = $("#of_oa").checked, ev = $("#of_eval").value,
      w = +$("#of_words").value || null, dmax = +$("#of_d1").value || null, ar = +$("#of_ar").value || null,
      hl = $("#of_hl").checked, ga = $("#of_ga").checked, known = $("#of_known").checked;
    const res = J.filter(j => { const g = gOf(j.i);
      if (g.statut_revue) return false;
      if (known && !isReal(g)) return false;
      if (free && !feeFree(j, g)) return false;
      if (apc != null) { const a = j.apc ?? (/^(\d+) USD/.exec(g.apc||"")||[])[1]; if (a != null && +a > apc) return false; }
      if (oa && g.modele_acces !== "libre accès complet" && !(j.oa||"").startsWith("Accès ouvert") && !(j.oa||"").startsWith("Diamant")) return false;
      if (ev && !(g.evaluation||"").startsWith(ev)) return false;
      if (w && !(num(g.mots_max) >= w)) return false;
      if (dmax && !(d1(g) != null && d1(g) <= dmax)) return false;
      if (ar && !(taux(g) != null && taux(g) >= ar)) return false;
      if (hl && g.highlights === "obligatoire") return false;
      if (ga && g.resume_graphique === "obligatoire") return false;
      return rankPass(j, "of_"); }).sort((a, b) => b._p - a._p);
    $("#of_count").textContent = `${res.length} revue(s)`; OT.lastList = res;
    $("#of_list").innerHTML = res.slice(0, 200).map(j => rowHTML(j, miniFacts(j.i))).join("") || `<p class="note">Aucune revue ne remplit toutes ces conditions.</p>`;
  };
  $("#obody").addEventListener("input", go); $("#obody").addEventListener("change", go); go();
  $("#of_csv").onclick = () => exportCSV(OT.lastList || [], "atlas_revues.csv");
}
function exportCSV(list, name){
  const q = v => `"${String(v ?? "").replace(/"/g, '""')}"`;
  const head = ["Revue","ISSN","Éditeur","FNEGE","AJG","ABDC","Scopus","Mots max","Évaluation","Frais de soumission","APC","1re décision (j)","Taux d'acceptation","Guide officiel"];
  const rows = list.map(j => { const g = gOf(j.i); return [j.t, (j.is||[]).join(" / "), j.pub, j.fn, j.ajg, j.abdc, j.q, g.mots_max, g.evaluation, g.frais_soumission, g.apc || (j.apc ? j.apc + " USD" : ""), d1(g), g.taux_acceptation, g.page].map(q).join(";"); });
  const blob = new Blob(["\ufeff" + [head.map(q).join(";"), ...rows].join("\n")], { type: "text/csv;charset=utf-8" });
  const a = document.createElement("a"); a.href = URL.createObjectURL(blob); a.download = name; document.body.appendChild(a); a.click(); a.remove();
}
function miniFacts(i){ const g = gOf(i), out = [];
  if (num(g.mots_max)) out.push(`${g.mots_max} mots max.`); if (g.evaluation) out.push(g.evaluation);
  if (d1(g) != null) out.push(`1re décision ~${d1(g)} j${d1(g) <= 7 ? " (tri éditorial rapide)" : ""}`); if (taux(g) != null) out.push(`${taux(g)} % acceptés`);
  return out.length ? `<div class="note" style="margin-top:4px">${esc(out.join(" · "))}</div>` : ""; }

/* ---------- 2. Mon manuscrit passe-t-il tel quel ? ---------- */
const REFS = ["APA","Harvard","Chicago","Vancouver","IEEE","auteur-date (règles de la revue)"];
function gaps(g, m){
  const out = [];
  if (num(g.mots_max) && m.w > g.mots_max) out.push(`couper ${(m.w - g.mots_max).toLocaleString("fr-FR")} mots (limite ${g.mots_max})`);
  if (num(g.resume_mots) && m.ab > g.resume_mots) out.push(`résumé à ${g.resume_mots} mots (−${m.ab - g.resume_mots})`);
  const kr = kwRange(g.mots_cles); if (kr && m.kw && (m.kw < kr[0] || m.kw > kr[1])) out.push(`${kr[0]}–${kr[1]} mots-clés`);
  if (g.references && m.ref && g.references !== m.ref && !/^style libre/.test(g.references)) out.push(`passer en ${g.references}`);
  if (g.highlights === "obligatoire" && !m.hl) out.push("ajouter des highlights");
  if (g.resume_graphique === "obligatoire" && !m.ga) out.push("ajouter un résumé graphique");
  if (g.resume_structure === "obligatoire" && !m.st) out.push("résumé structuré");
  if (g.codes_jel && !m.jel) out.push("codes JEL");
  return out;
}
function oManuscrit(){
  $("#obody").innerHTML = `<div class="layout"><aside class="filters">
    <div class="fgroup"><label for="om_w">Nombre de mots (texte complet)</label><input type="number" id="om_w" value="9000" step="250"></div>
    <div class="fgroup"><label for="om_ab">Mots du résumé</label><input type="number" id="om_ab" value="200" step="10"></div>
    <div class="fgroup"><label for="om_kw">Nombre de mots-clés</label><input type="number" id="om_kw" value="5"></div>
    <div class="fgroup"><label for="om_ref">Style de références actuel</label><select id="om_ref"><option value="">—</option>${REFS.map(r=>`<option>${r}</option>`).join("")}</select></div>
    <div class="fgroup"><label><input type="checkbox" id="om_hl"> J'ai des highlights</label><label><input type="checkbox" id="om_ga"> J'ai un résumé graphique</label><label><input type="checkbox" id="om_st"> Mon résumé est structuré</label><label><input type="checkbox" id="om_jel"> J'ai des codes JEL</label></div>
    ${rankSelects("om_")}
    <div class="fgroup"><label><input type="checkbox" id="om_free"> Soumission gratuite seulement</label></div>
  </aside><div><div class="summary" id="om_tiles"></div><div id="om_out"></div></div></div>`;
  { const c = window.myCrit && myCrit(); if (c) { $("#om_free").checked = !!c.free; $("#om_fn").value = c.fn || ""; if (c.words) $("#om_w").value = c.words; } }
  const go = () => {
    const m = { w: +$("#om_w").value||0, ab: +$("#om_ab").value||0, kw: +$("#om_kw").value||0, ref: $("#om_ref").value,
      hl: $("#om_hl").checked, ga: $("#om_ga").checked, st: $("#om_st").checked, jel: $("#om_jel").checked };
    const free = $("#om_free").checked;
    const rows = J.filter(j => { const g = gOf(j.i); return isReal(g) && !g.statut_revue && rankPass(j, "om_") && (!free || feeFree(j, g)); })
      .map(j => ({ j, gp: gaps(gOf(j.i), m) })).sort((a, b) => a.gp.length - b.gp.length || b.j._p - a.j._p);
    const b0 = rows.filter(r => !r.gp.length), b1 = rows.filter(r => r.gp.length === 1), b2 = rows.filter(r => r.gp.length >= 2);
    $("#om_tiles").innerHTML = [["Prêt tel quel", b0.length], ["Un seul changement", b1.length], ["Deux changements ou plus", b2.length]]
      .map(([l, n]) => `<div class="tile"><b>${n}</b><span>${l}</span></div>`).join("");
    const blk = (t, arr) => arr.length ? `<h3 style="margin:14px 0 6px">${t}</h3><div class="list">${arr.slice(0, 60).map(r => rowHTML(r.j,
      r.gp.length ? `<div class="note" style="margin-top:4px">À faire : ${esc(r.gp.join(" ; "))}</div>` : `<div class="note" style="margin-top:4px">Aucune modification repérée dans les consignes connues.</div>`)).join("")}</div>` : "";
    $("#om_out").innerHTML = blk("Prêt tel quel", b0) + blk("Un seul changement", b1) + blk("Deux changements ou plus (les plus proches)", b2.slice(0, 30))
      + `<p class="note">Comparaison avec les consignes trouvées sur les pages officielles. Une consigne absente de la fiche n'est pas vérifiée.</p>`;
  };
  $("#obody").addEventListener("input", go); $("#obody").addEventListener("change", go); go();
}

/* ---------- 3. Liste de contrôle avant soumission ---------- */
function oChecklist(){
  $("#obody").innerHTML = `<div class="panel"><label for="oc_q"><b>Revue</b></label>
    <input list="otitles" id="oc_q" placeholder="Tapez le titre de la revue…" value="${OT.chk!=null?esc(J[OT.chk].t):""}" style="padding:9px;border-radius:10px;border:1px solid var(--line)">
    <div id="oc_out"></div></div>`;
  const go = () => { const i = pickIdx($("#oc_q").value); if (i == null) { $("#oc_out").innerHTML = `<p class="note">Choisissez une revue dans la liste.</p>`; return; }
    OT.chk = i; const j = J[i], g = gOf(i), it = [];
    const add = (cond, txt) => { if (cond) it.push(txt); };
    add(num(g.mots_max), `Longueur : ${g.mots_max} mots au maximum`); add(num(g.pages_max), `Longueur : ${g.pages_max} pages au maximum`);
    add(num(g.resume_mots), `Résumé : ${g.resume_mots} mots au maximum${g.resume_structure==="obligatoire"?", structuré":""}`);
    add(g.mots_cles, `Mots-clés : ${g.mots_cles}`); add(g.codes_jel, "Codes JEL");
    add(g.highlights === "obligatoire", "Highlights (points clés)"); add(g.resume_graphique === "obligatoire", "Résumé graphique");
    add(g.references, `Références : ${g.references}`); add(g.anglais, `Anglais : ${g.anglais}`);
    add(g.page_titre_separee, "Page de titre séparée (manuscrit anonymisé)"); add(/anonyme/.test(g.evaluation||""), `Anonymiser le manuscrit (évaluation ${g.evaluation})`);
    add(g.lettre_accompagnement, `Lettre d'accompagnement (${g.lettre_accompagnement})`); add(g.suggestion_evaluateurs, `Suggestion d'évaluateurs (${g.suggestion_evaluateurs})`);
    add(g.orcid, `ORCID (${g.orcid})`); add(g.credit, "Déclaration CRediT des contributions"); add(g.donnees, `Données : ${g.donnees}`);
    add(g.ia, "Déclaration d'usage de l'IA générative"); add(g.latex, "Modèle LaTeX disponible"); add(g.frais_soumission && !/^aucun/.test(g.frais_soumission), `Frais de soumission : ${g.frais_soumission}`);
    add(g.systeme_soumission, `Dépôt : ${g.systeme_soumission}`);
    it.push("Déclaration de conflits d'intérêts et financements"); it.push("Vérifier sur la page officielle que rien n'a changé");
    const letter = `Madame, Monsieur le Rédacteur en chef,\n\nJe vous soumets le manuscrit intitulé « [TITRE] » pour publication dans ${j.t}.\n\n[2–3 phrases : question de recherche, données, résultat principal.]\n\n[1–2 phrases : pourquoi l'article correspond au champ de la revue, en citant un ou deux articles récents de la revue.]\n\nCe manuscrit est original, n'a pas été publié et n'est pas en cours d'évaluation ailleurs.${g.ia?" L'usage éventuel d'outils d'IA générative est déclaré dans le manuscrit.":""}${num(g.mots_max)?` Il compte [N] mots, dans la limite de ${g.mots_max} mots.`:""}\n\nJe vous prie d'agréer, Madame, Monsieur, l'expression de mes salutations distinguées.\n\n[Nom, affiliation, ORCID]`;
    $("#oc_out").innerHTML = `<div class="badges">${badges(j)}</div>
      <h3 style="margin-top:10px">À préparer</h3><ul style="line-height:1.9;list-style:none;padding:0">${it.map(t => `<li><label><input type="checkbox"> ${esc(t)}</label></li>`).join("")}</ul>
      <h3>Squelette de lettre à l'éditeur</h3><textarea style="width:100%;min-height:260px;padding:10px;border-radius:10px;border:1px solid var(--line);font:inherit">${esc(letter)}</textarea>
      <div style="display:flex;gap:8px;flex-wrap:wrap"><button class="btn ghost" id="oc_print">Imprimer</button>${g.page?`<a class="btn ghost" href="${esc(g.page)}" target="_blank" rel="noopener">Ouvrir le guide officiel</a>`:""}</div>`;
    $("#oc_print").onclick = () => window.print();
  };
  $("#oc_q").addEventListener("change", go); $("#oc_q").addEventListener("input", go); go();
}

/* ---------- 4. Cascade de soumissions ---------- */
function picker(listKey, max, onChange){
  return `<div style="display:flex;gap:8px;flex-wrap:wrap"><input list="otitles" id="pk_${listKey}" placeholder="Ajouter une revue…" style="flex:1;min-width:260px;padding:9px;border-radius:10px;border:1px solid var(--line)">
    <button class="btn" id="pkb_${listKey}">Ajouter</button><button class="btn ghost" id="pkf_${listKey}">Ajouter mes favoris</button><button class="btn ghost" id="pkc_${listKey}">Vider</button></div>`;
}
function bindPicker(listKey, max, cb){
  const arr = OT[listKey];
  $("#pkb_"+listKey).onclick = () => { const i = pickIdx($("#pk_"+listKey).value); if (i != null && !arr.includes(i) && arr.length < max) { arr.push(i); cb(); } };
  $("#pk_"+listKey).onchange = () => $("#pkb_"+listKey).click();
  $("#pkf_"+listKey).onclick = () => { for (const i of favs) if (!arr.includes(i) && arr.length < max) arr.push(i); cb(); };
  $("#pkc_"+listKey).onclick = () => { arr.length = 0; cb(); };
}
function cascadeStats(seq){
  let pSurv = 1, eT = 0, t = 0, rows = [];
  for (const i of seq) { const g = gOf(i), p = (taux(g) ?? 0) / 100, dt = dRev(g) ?? 0;
    eT += pSurv * dt; t += dt; const pAcc = pSurv * p; pSurv *= (1 - p);
    rows.push({ i, p, dt, cumP: 1 - pSurv, t, pAcc }); }
  return { rows, eT, pAll: 1 - pSurv };
}
function oCascade(){
  $("#obody").innerHTML = `<div class="panel"><p>Ajoutez 2 à 6 revues dans l'ordre où vous comptez soumettre. Le calcul utilise le taux d'acceptation et le délai de décision publiés par chaque revue (disponibles pour ${Object.values(GUIDES).filter(g=>taux(g)!=null).length} revues).</p>
    ${picker("cas")}<div id="oca_out"></div></div>`;
  const go = () => {
    const seq = OT.cas, miss = seq.filter(i => taux(gOf(i)) == null || dRev(gOf(i)) == null);
    if (!seq.length) { $("#oca_out").innerHTML = ""; return; }
    const tbl = (s, label) => { const st = cascadeStats(s);
      return `<h3 style="margin-top:12px">${label}</h3><div class="tablewrap"><table><thead><tr><th>#</th><th>Revue</th><th>Taux</th><th>Délai (j)</th><th>Accepté à cette étape</th><th>Accepté au plus tard ici</th><th>Jours cumulés si refus</th><th></th></tr></thead><tbody>${
        st.rows.map((r, k) => `<tr><td>${k+1}</td><td>${esc(J[r.i].t)}</td><td>${taux(gOf(r.i)) ?? "?"} %</td><td>${dRev(gOf(r.i)) ?? "?"}</td><td>${(r.pAcc*100).toFixed(0)} %</td><td><b>${(r.cumP*100).toFixed(0)} %</b></td><td>${r.t}</td><td>${label.startsWith("Votre")?`<button class="btn ghost" data-up="${k}" title="Monter">↑</button> <button class="btn ghost" data-rm="${k}" title="Retirer">✕</button>`:""}</td></tr>`).join("")}</tbody></table></div>
      <p>Probabilité d'être accepté dans l'une de ces revues : <b>${(st.pAll*100).toFixed(0)} %</b>. Temps moyen passé en évaluation avant acceptation ou fin de liste : <b>${Math.round(st.eT)} jours</b> (≈ ${(st.eT/30.4).toFixed(1)} mois, hors temps de révision).</p>`; };
    const fast = [...seq].filter(i => taux(gOf(i)) != null && dRev(gOf(i))).sort((a, b) => (taux(gOf(b))/dRev(gOf(b))) - (taux(gOf(a))/dRev(gOf(a))));
    $("#oca_out").innerHTML = tbl(seq, "Votre ordre") + (fast.length > 1 && fast.join() !== seq.join() ? tbl(fast, "Ordre le plus rapide (même liste)") : "")
      + (miss.length ? `<p class="note">Sans taux ou délai publié, comptées comme 0 % et 0 jour : ${miss.map(i => esc(J[i].t)).join(", ")}.</p>` : "")
      + `<p class="note">Hypothèses simplificatrices : chances indépendantes d'une revue à l'autre, taux moyen de la revue appliqué à votre article, délai de décision après évaluation (sinon 1re décision ou délai DOAJ). L'ordre le plus rapide trie les revues par taux d'acceptation divisé par délai ; il ignore le prestige.</p>`;
    $("#oca_out").querySelectorAll("[data-up]").forEach(b => b.onclick = () => { const k = +b.dataset.up; if (k) { [seq[k-1], seq[k]] = [seq[k], seq[k-1]]; go(); } });
    $("#oca_out").querySelectorAll("[data-rm]").forEach(b => b.onclick = () => { seq.splice(+b.dataset.rm, 1); go(); });
  };
  bindPicker("cas", 6, go); go();
}

/* ---------- 5. Comparateur ---------- */
function oComparer(){
  $("#obody").innerHTML = `<div class="panel"><p>Ajoutez jusqu'à 5 revues pour les comparer ligne par ligne.</p>${picker("cmp")}<div id="ocm_out"></div></div>`;
  const go = () => { const L = OT.cmp; if (!L.length) { $("#ocm_out").innerHTML = ""; return; }
    const val = (i, k) => { const g = gOf(i), j = J[i];
      const DK = {d1:"premiere_decision_j", d2:"decision_apres_revue_j", d3:"acceptation_j", d4:"publication_en_ligne_j"};
      if (DK[k]) return (g.delais_jours||{})[DK[k]]; if (k === "fn") return j.fn; if (k === "ajg") return j.ajg; if (k === "abdc") return j.abdc;
      if (k === "q") return j.q; if (k === "pub") return j.pub; return Array.isArray(g[k]) ? g[k].join(" ; ") : g[k]; };
    const rows = [["pub","Éditeur"],["fn","FNEGE"],["ajg","AJG"],["abdc","ABDC"],["q","Quartile Scopus"], ...GLAB.filter(([k]) => !["source_fiche","consignes_en_ligne"].includes(k))];
    const body = rows.map(([k, l]) => { const v = L.map(i => val(i, k)); if (v.every(x => x == null || x === "")) return "";
      const same = v.every(x => String(x) === String(v[0]));
      return `<tr><th>${esc(l)}</th>${v.map(x => `<td${same?"":" style=\"background:var(--paper)\""}>${x == null || x === "" ? `<span class="note">—</span>` : esc(String(x))}</td>`).join("")}</tr>`; }).join("");
    $("#ocm_out").innerHTML = `<div class="tablewrap"><table><thead><tr><th></th>${L.map((i, k) => `<th>${esc(J[i].t)} <button class="btn ghost" data-crm="${k}">✕</button></th>`).join("")}</tr></thead><tbody>${body}</tbody></table></div>
      <p class="note">Les lignes surlignées diffèrent entre les revues. « — » : information non trouvée.</p>
      <div style="display:flex;gap:8px;flex-wrap:wrap"><button class="btn ghost" id="ocm_link">Copier le lien de cette comparaison</button><button class="btn ghost" id="ocm_csv">Exporter (CSV)</button></div>`;
    $("#ocm_link").onclick = () => { const u = location.href.split("#")[0] + "#outils/comparer=" + L.join(","); (navigator.clipboard ? navigator.clipboard.writeText(u) : Promise.reject()).then(() => toast("Lien copié."), () => prompt("Lien à copier :", u)); };
    $("#ocm_csv").onclick = () => exportCSV(L.map(i => J[i]), "atlas_comparaison.csv");
    $("#ocm_out").querySelectorAll("[data-crm]").forEach(b => b.onclick = () => { L.splice(+b.dataset.crm, 1); go(); });
  };
  bindPicker("cmp", 5, go); go();
}

/* ---------- 6. Après un refus : revues où le manuscrit repart avec le moins de reformatage ---------- */
function reformat(a, b){ /* travail pour passer d'un manuscrit prêt pour A à B */
  const out = [];
  if (num(b.mots_max) && num(a.mots_max) && b.mots_max < a.mots_max) out.push(`couper jusqu'à ${a.mots_max - b.mots_max} mots`);
  if (num(b.resume_mots) && num(a.resume_mots) && b.resume_mots < a.resume_mots) out.push(`résumé à ${b.resume_mots} mots`);
  if (b.references && a.references && b.references !== a.references && !/^style libre/.test(b.references)) out.push(`références en ${b.references}`);
  if (b.highlights === "obligatoire" && a.highlights !== "obligatoire") out.push("highlights");
  if (b.resume_graphique === "obligatoire" && a.resume_graphique !== "obligatoire") out.push("résumé graphique");
  if (b.resume_structure === "obligatoire" && a.resume_structure !== "obligatoire") out.push("résumé structuré");
  if (b.codes_jel && !a.codes_jel) out.push("codes JEL");
  if (/anonyme/.test(b.evaluation||"") && !/anonyme/.test(a.evaluation||"")) out.push("anonymiser");
  return out;
}
function oRefus(){
  $("#obody").innerHTML = `<div class="panel"><p>Votre article vient d'être refusé (ou est prêt) pour une revue. Voici les revues où il peut repartir avec le moins de remise en forme, à classement voisin ou meilleur.</p>
    <input list="otitles" id="or_q" placeholder="Revue qui a refusé l'article…" style="padding:9px;border-radius:10px;border:1px solid var(--line)">
    <div class="layout" style="margin-top:8px"><aside class="filters">${rankSelects("or_")}<div class="fgroup"><label><input type="checkbox" id="or_free"> Soumission gratuite seulement</label></div><div class="fgroup"><label><input type="checkbox" id="or_same" checked> Même domaine (FNEGE ou AJG)</label></div></aside><div id="or_out"></div></div></div>`;
  const go = () => { const i = pickIdx($("#or_q").value); if (i == null) { $("#or_out").innerHTML = `<p class="note">Choisissez une revue dans la liste.</p>`; return; }
    const a = gOf(i), ja = J[i], same = $("#or_same").checked, free = $("#or_free").checked;
    if (!isReal(a)) { $("#or_out").innerHTML = `<p class="note">Pas de consignes propres connues pour cette revue : comparaison impossible.</p>`; return; }
    const res = J.filter(j => j.i !== i && isReal(gOf(j.i)) && !gOf(j.i).statut_revue && rankPass(j, "or_") && (!free || feeFree(j, gOf(j.i)))
        && (!same || (ja.fnd && j.fnd === ja.fnd) || (ja.ajgf && j.ajgf === ja.ajgf)))
      .map(j => ({ j, w: reformat(a, gOf(j.i)) })).sort((x, y) => x.w.length - y.w.length || y.j._p - x.j._p).slice(0, 40);
    $("#or_out").innerHTML = `<div class="list">${res.map(r => rowHTML(r.j, `<div class="note" style="margin-top:4px">${r.w.length ? "À changer : " + esc(r.w.join(" ; ")) : "Repart tel quel d'après les consignes connues."}</div>${miniFacts(r.j.i)}`)).join("")}</div>`;
  };
  $("#obody").addEventListener("input", go); $("#obody").addEventListener("change", go); go();
}

/* ---------- 7. Revues sous-cotées : bon classement, taux d'acceptation élevé, réponse rapide ---------- */
function oSousCote(){
  $("#obody").innerHTML = `<div class="layout"><aside class="filters">${rankSelects("os_")}
    <div class="fgroup"><label><input type="checkbox" id="os_free"> Soumission gratuite seulement</label></div>
    <div class="fgroup"><label for="os_dom">Domaine AJG</label><select id="os_dom"><option value="">Tous</option>${[...new Set(J.map(j=>j.ajgf).filter(Boolean))].sort().map(x=>`<option>${esc(x)}</option>`).join("")}</select></div>
    <p class="note">Score = prestige des classements × taux d'acceptation ÷ délai de 1re décision. Ne concerne que les revues qui publient ces chiffres (surtout Taylor & Francis).</p></aside>
    <div><div class="tablewrap" id="os_out"></div></div></div>`;
  const go = () => { const free = $("#os_free").checked, dom = $("#os_dom").value;
    const res = J.filter(j => { const g = gOf(j.i); return taux(g) != null && d1(g) != null && j._p > 0 && rankPass(j, "os_") && (!free || feeFree(j, g)) && (!dom || j.ajgf === dom); })
      .map(j => { const g = gOf(j.i); return { j, s: j._p * taux(g) / Math.max(7, d1(g)) }; }).sort((a, b) => b.s - a.s).slice(0, 60);
    $("#os_out").innerHTML = `<table><thead><tr><th>Revue</th><th>FNEGE</th><th>AJG</th><th>ABDC</th><th>Acceptés</th><th>1re décision</th><th>Frais</th></tr></thead><tbody>${res.map(({ j }) => { const g = gOf(j.i);
      return `<tr class="row" data-i="${j.i}" style="cursor:pointer"><td>${esc(j.t)}</td><td>${esc(j.fn||"")}</td><td>${esc(j.ajg||"")}</td><td>${esc(j.abdc||"")}</td><td>${taux(g)} %</td><td>${d1(g)} j</td><td>${feeFree(j, g) ? "aucun" : esc(g.frais_soumission||"?")}</td></tr>`; }).join("")}</tbody></table>`;
  };
  $("#obody").addEventListener("input", go); $("#obody").addEventListener("change", go); go();
}

/* ---------- 8. Appels à contributions ouverts (numéros spéciaux) ---------- */
let APPELS = null;
async function loadAppels(){ if (APPELS) return APPELS; try { APPELS = await (await fetch("data/appels.json")).json(); } catch(e){ APPELS = { appels: {} }; } return APPELS; }
async function oAppels(){
  $("#obody").innerHTML = `<div class="layout"><aside class="filters">${rankSelects("oa_")}
    <div class="fgroup"><label for="oa_dom">Domaine AJG</label><select id="oa_dom"><option value="">Tous</option>${[...new Set(J.map(j=>j.ajgf).filter(Boolean))].sort().map(x=>`<option>${esc(x)}</option>`).join("")}</select></div>
    <div class="fgroup"><label for="oa_q">Mot du titre de l'appel</label><input type="search" id="oa_q" placeholder="ex. climate, AI"></div>
    <p class="note">Appels relevés sur les pages officielles des éditeurs, des revues ou des sociétés savantes, pour les revues FNEGE 1*, 1, 2 et AJG 4*, 4. Liste partielle : certaines pages d'éditeurs (Elsevier, Wiley) n'ont pas pu être lues. Vérifiez toujours la date sur la page de l'appel.</p></aside>
    <div><div class="bar"><span id="oa_count"></span></div><div class="tablewrap" id="oa_out"></div></div></div>`;
  const A = (await loadAppels()).appels || {}, today = new Date("2026-12-25");
  const go = () => { const dom = $("#oa_dom").value, q = $("#oa_q").value.toLowerCase();
    const rows = []; for (const [k, L] of Object.entries(A)) { const j = J[+k]; if (!j || !rankPass(j, "oa_") || (dom && j.ajgf !== dom)) continue;
      for (const c of L) if (!q || c.titre.toLowerCase().includes(q)) rows.push({ j, c }); }
    rows.sort((a, b) => a.c.date_limite.localeCompare(b.c.date_limite));
    $("#oa_count").textContent = `${rows.length} appel(s)`;
    $("#oa_out").innerHTML = `<table><thead><tr><th>Date limite</th><th>Revue</th><th>Classements</th><th>Numéro spécial</th></tr></thead><tbody>${rows.map(({ j, c }) => {
      const d = Math.round((new Date(c.date_limite) - Date.now()) / 864e5);
      return `<tr><td><b>${esc(c.date_limite)}</b>${d >= 0 && d <= 45 ? ` <span class="b warn">${d} j</span>` : ""}</td><td><a href="#" data-card="${j.i}">${esc(j.t)}</a></td><td>${[j.fn&&"FNEGE "+j.fn, j.ajg&&"AJG "+j.ajg, j.abdc&&"ABDC "+j.abdc].filter(Boolean).map(esc).join(" · ")}</td><td><a href="${esc(c.url)}" target="_blank" rel="noopener">${esc(c.titre)}</a></td></tr>`; }).join("")}</tbody></table>`;
    $("#oa_out").querySelectorAll("[data-card]").forEach(a => a.onclick = e => { e.preventDefault(); openCard(+a.dataset.card); });
  };
  $("#obody").addEventListener("input", go); $("#obody").addEventListener("change", go); go();
}

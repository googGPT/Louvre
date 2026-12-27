"use strict";
/* ============ Outils de soumission : exploitent les fiches « guide aux auteurs » (GUIDES) ============
   1. Filtres par consignes  2. Mon manuscrit passe-t-il tel quel ?  3. Liste de contrôle  4. Cascade  5. Comparateur */
const OT = { tab: "filtres", cmp: [], cas: [], chk: null };
const FN_ORD = ["1*","1","2","3","4"], AJG_ORD = ["4*","4","3","2","1"], ABDC_ORD = ["A*","A","B","C"];
const gOf = i => GUIDES[i] || {};
const isReal = g => g && !g.consignes_en_ligne && !g.source_fiche;
const num = v => (typeof v === "number" ? v : null);
const taux = g => { const m = /^(\d+) ?%/.exec(g.taux_acceptation || ""); return m ? +m[1] : null; };
const d1 = g => (g.delais_jours || {}).premiere_decision_j ?? null;
const dRev = g => { const d = g.delais_jours || {}; return d.decision_apres_revue_j ?? d.premiere_decision_j ?? (g.publication_semaines ? g.publication_semaines * 7 : null); };
/* « Écarter les revues à frais de soumission » : on écarte seulement les revues dont les frais sont connus.
   « aucun mentionné » (la page n'en parle pas) n'est pas une gratuité confirmée, mais la revue n'est pas écartée. */
const feeFree = (j, g) => feeState(j, g) !== "paid";
const feeTxt = (j, g) => { const st = feeState(j, g); return st === "free" ? "aucun" : st === "unknown" ? "non mentionnés" : (j.fee ? j.fee + " $" : (g.frais_soumission || "oui")); };
const coverNote = () => `Délai de 1re décision connu pour ${COVER.d1} revues et taux d'acceptation pour ${COVER.taux} revues sur ${J.length.toLocaleString("fr-FR")}, presque toutes chez Taylor & Francis.`;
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
  <div class="hero slim"><h2>Outils de soumission</h2>
    <p>Ces outils exploitent les consignes aux auteurs de chaque revue : filtrer selon vos contraintes, voir où votre manuscrit passe tel quel, préparer la liste des pièces, estimer le temps d'une suite de soumissions et comparer des revues.</p>
    <div class="quick" id="otabs" role="group" aria-label="Outils">
      <button type="button" data-ot="filtres">Filtrer par consignes</button><button type="button" data-ot="manuscrit">Mon manuscrit passe-t-il ?</button>
      <button type="button" data-ot="checklist">Liste de contrôle</button><button type="button" data-ot="cascade">Cascade de soumissions</button><button type="button" data-ot="comparer">Comparer des revues</button><button type="button" data-ot="refus">Après un refus</button><button type="button" data-ot="souscote">Revues sous-cotées</button><button type="button" data-ot="appels">Appels à contributions</button></div></div>
  <datalist id="otitles" class="noi18n">${J.map(j => `<option value="${esc(j.t)}">`).join("")}</datalist>
  <div id="obody"></div>`;
  sec.addEventListener("click", e => { const b = e.target.closest("[data-ot]"); if (b) { OT.tab = b.dataset.ot; renderOutils(); } });
}
function rankSelects(p){
  return `<div class="fgroup"><label for="${p}fn">FNEGE au moins</label><select id="${p}fn"><option value="">—</option>${FN_ORD.map(x=>`<option value="${x}">${x}</option>`).join("")}</select></div>
  <div class="fgroup"><label for="${p}ajg">AJG au moins</label><select id="${p}ajg"><option value="">—</option>${AJG_ORD.map(x=>`<option value="${x}">${x}</option>`).join("")}</select></div>
  <div class="fgroup"><label for="${p}abdc">ABDC au moins</label><select id="${p}abdc"><option value="">—</option>${ABDC_ORD.map(x=>`<option value="${x}">${x}</option>`).join("")}</select></div>`;
}
const rankPass = (j, p) => rankOK(j.fn, FN_ORD, $("#"+p+"fn").value) && rankOK(j.ajg, AJG_ORD, $("#"+p+"ajg").value) && rankOK(j.abdc, ABDC_ORD, $("#"+p+"abdc").value);

function renderOutils(){
  outilsShell();
  /* Lien de partage du comparateur : morceaux vides ou invalides ignorés, doublons retirés, 5 revues au plus (comme le sélecteur).
     Un nouveau lien (adresse différente) est appliqué à chaque changement d'adresse. */
  const m = /^#outils\/comparer=([^\/#?&]*)$/.exec(location.hash);
  if (m && m[1] !== OT._shared) { OT._shared = m[1]; OT.tab = "comparer";
    const ids = [...new Set(m[1].split(",").map(x => x.trim()).filter(x => /^\d+$/.test(x)).map(Number).filter(i => J[i]))].slice(0, 5);
    OT.cmp.splice(0, OT.cmp.length, ...ids); }
  else if (!m) OT._shared = null;
  document.querySelectorAll("#otabs button").forEach(b => { const on = b.dataset.ot === OT.tab; b.classList.toggle("on", on); b.setAttribute("aria-pressed", String(on)); });
  const ob = $("#obody"); ob.replaceWith(ob.cloneNode(false));  /* repart d'un conteneur neuf : supprime les anciens écouteurs */
  ({ filtres: oFiltres, manuscrit: oManuscrit, checklist: oChecklist, cascade: oCascade, comparer: oComparer, refus: oRefus, souscote: oSousCote, appels: oAppels })[OT.tab]();
}

/* Signature des champs d'un outil : la liste n'est recalculée que si une saisie a changé.
   (Quitter un champ déclenche « change » ; reconstruire la liste à ce moment ferait perdre le clic sur une revue ou un bouton.) */
const formSig = () => [...$("#obody").querySelectorAll("aside input, aside select, #or_q")].map(e => e.type === "checkbox" ? e.checked : e.value).join("|");
/* ---------- 1. Filtres par consignes ---------- */
function oFiltres(){
  $("#obody").innerHTML = `<div class="layout"><aside class="filters">
    <div class="fgroup"><label class="ck"><input type="checkbox" id="of_free"> Écarter les revues à frais de soumission</label></div>
    <div class="fgroup"><label for="of_apc">APC maximum (USD)</label><input type="number" id="of_apc" min="0" step="500" placeholder="sans limite"><small class="note">Les revues en accès ouvert dont l'APC est inconnu sont écartées.</small></div>
    <div class="fgroup"><label class="ck"><input type="checkbox" id="of_oa"> Libre accès complet seulement</label></div>
    <div class="fgroup"><label for="of_eval">Évaluation</label><select id="of_eval"><option value="">Peu importe</option>${EV_OPT.map(x=>`<option value="${x}">${x}</option>`).join("")}</select></div>
    <div class="fgroup"><label for="of_words">Mon article fait (mots)</label><input type="number" id="of_words" min="0" step="500" placeholder="ex. 9000"></div>
    <div class="fgroup"><label for="of_d1">1re décision en moins de (jours)</label><input type="number" id="of_d1" min="0" step="10"></div>
    <div class="fgroup"><label for="of_ar">Taux d'acceptation d'au moins (%)</label><input type="number" id="of_ar" min="0" max="100" step="1"></div>
    <p class="cover" style="margin:0"><span>${coverNote()}</span> <span>Ces deux filtres écartent toutes les autres revues.</span></p>
    <div class="fgroup"><label class="ck"><input type="checkbox" id="of_hl"> Pas de highlights obligatoires</label><label class="ck"><input type="checkbox" id="of_ga"> Pas de résumé graphique obligatoire</label>
    <label class="ck"><input type="checkbox" id="of_known" checked> Seulement les revues avec consignes propres</label></div>
    ${rankSelects("of_")}
    <p class="note">Une case absente sur une fiche veut dire « non trouvé ». Un filtre sur un champ (délai, taux, mots) écarte les revues où ce champ est inconnu.</p>
  </aside><div><div class="bar"><span id="of_count" aria-live="polite" style="font-weight:600;color:var(--ink);margin-right:auto"></span> <button type="button" class="btn ghost" id="of_csv">Exporter la liste (CSV)</button></div><div class="list" id="of_list"></div></div></div>`;
  if (window.myCrit && myCrit()) fillCrit("of_", myCrit());
  let nShow = 50;   /* affichage par pages de 50, comme le catalogue */
  const paint = () => { const res = OT.lastList || [];
    $("#of_list").innerHTML = (res.slice(0, nShow).map(j => rowHTML(j, miniFacts(j.i))).join("") || `<p class="note">Aucune revue ne remplit toutes ces conditions.</p>`)
      + (res.length > nShow ? `<div class="more"><button type="button" class="btn ghost" id="of_more">Afficher 50 de plus</button></div>` : "");
    if ($("#of_more")) $("#of_more").onclick = () => { nShow += 50; paint(); }; };
  let sig;
  const go = () => { const s0 = formSig(); if (s0 === sig) return; sig = s0; nShow = 50;
    const free = $("#of_free").checked, apc = $("#of_apc").value === "" ? null : Math.max(0, +$("#of_apc").value || 0), oa = $("#of_oa").checked, ev = $("#of_eval").value,
      w = +$("#of_words").value || null, dmax = +$("#of_d1").value || null, ar = +$("#of_ar").value || null,
      hl = $("#of_hl").checked, ga = $("#of_ga").checked, known = $("#of_known").checked;
    const res = J.filter(j => { const g = gOf(j.i);
      if (g.statut_revue) return false;
      if (known && !isReal(g)) return false;
      if (free && !feeFree(j, g)) return false;
      if (apcExcl(j, apc)) return false;   /* même règle que le catalogue et « Trouver mon journal » */
      if (oa && g.modele_acces !== "libre accès complet" && !(j.oa||"").startsWith("Accès ouvert") && !(j.oa||"").startsWith("Diamant")) return false;
      if (ev && !(g.evaluation||"").startsWith(ev)) return false;
      if (w && !(wmax(g) >= w)) return false;
      if (dmax && !(d1(g) != null && d1(g) <= dmax)) return false;
      if (ar && !(taux(g) != null && taux(g) >= ar)) return false;
      if (hl && g.highlights === "obligatoire") return false;
      if (ga && g.resume_graphique === "obligatoire") return false;
      return rankPass(j, "of_"); }).sort((a, b) => b._p - a._p);
    $("#of_count").textContent = plur(res.length, "revue", "revues"); OT.lastList = res; paint();
  };
  $("#obody").addEventListener("input", go); $("#obody").addEventListener("change", go); go();
  $("#of_csv").onclick = () => exportCSV(OT.lastList || [], "atlas_revues.csv");
}
function exportCSV(list, name){
  /* Sécurité : un texte qui commence par = + - ou @ serait lu comme une formule par Excel ; on le fait précéder d'une apostrophe. Les nombres ne changent pas. */
  const q = v => { let x = String(v ?? ""); if (typeof v === "string" && /^[=+@\t\r]|^-(?!\d+([.,]\d+)?$)/.test(x)) x = "'" + x; return `"${x.replace(/"/g, '""')}"`; };
  const head = ["Revue","ISSN","Éditeur","FNEGE","AJG","ABDC","Scopus","Mots max","Évaluation","Frais de soumission","APC","1re décision (j)","Taux d'acceptation","Guide officiel"];
  const rows = list.map(j => { const g = gOf(j.i); return [j.t, (j.is||[]).join(" / "), j.pub, j.fn, j.ajg, j.abdc, j.q, g.mots_max, g.evaluation, g.frais_soumission, g.apc || (j.apc ? j.apc + " USD" : ""), d1(g), g.taux_acceptation, g.page].map(q).join(";"); });
  saveFile(name, [head.map(q).join(";"), ...rows].join("\n"));
}
function miniFacts(i){ const g = gOf(i), out = [];
  if (wmax(g)) out.push(`${nf(g.mots_max)} mots max.`); if (g.evaluation) out.push(g.evaluation);
  if (d1(g) != null) out.push(`1re décision ~${d1(g)} j${d1(g) <= 7 ? " (tri éditorial rapide)" : ""}`); if (taux(g) != null) out.push(`${taux(g)} % acceptés`);
  return out.length ? `<div class="note" style="margin-top:4px">${esc(out.join(" · "))}</div>` : ""; }

/* ---------- 2. Mon manuscrit passe-t-il tel quel ? ---------- */
const REFS = ["APA","Harvard","Chicago","Vancouver","IEEE","auteur-date (règles de la revue)"];
function gaps(g, m){
  const out = [];
  if (wmax(g) && m.w > g.mots_max) out.push(`couper ${(m.w - g.mots_max).toLocaleString("fr-FR")} mots (limite ${nf(g.mots_max)})`);
  if (num(g.resume_mots) && m.ab > g.resume_mots) out.push(`résumé à ${g.resume_mots} mots (−${m.ab - g.resume_mots})`);
  const kr = kwRange(g.mots_cles); if (kr && m.kw && (m.kw < kr[0] || m.kw > kr[1])) out.push(kr[0] === kr[1] ? `${kr[0]} mots-clés` : `${kr[0]}–${kr[1]} mots-clés`);
  if (g.references && m.ref && g.references !== m.ref && !/^style libre/.test(g.references)) out.push(`passer en ${g.references}`);
  if (g.highlights === "obligatoire" && !m.hl) out.push("ajouter des highlights");
  if (g.resume_graphique === "obligatoire" && !m.ga) out.push("ajouter un résumé graphique");
  if (g.resume_structure === "obligatoire" && !m.st) out.push("résumé structuré");
  if (g.codes_jel && !m.jel) out.push("codes JEL");
  return out;
}
function oManuscrit(){
  $("#obody").innerHTML = `<div class="layout"><aside class="filters">
    <div class="fgroup"><label for="om_w">Nombre de mots (texte complet)</label><input type="number" id="om_w" value="9000" step="250" min="0"></div>
    <div class="fgroup"><label for="om_ab">Mots du résumé</label><input type="number" id="om_ab" value="200" step="10" min="0"></div>
    <div class="fgroup"><label for="om_kw">Nombre de mots-clés</label><input type="number" id="om_kw" value="5" min="0"></div>
    <div class="fgroup"><label for="om_ref">Style de références actuel</label><select id="om_ref"><option value="">—</option>${REFS.map(r=>`<option value="${esc(r)}">${esc(r)}</option>`).join("")}</select></div>
    <div class="fgroup"><label class="ck"><input type="checkbox" id="om_hl"> J'ai des highlights</label><label class="ck"><input type="checkbox" id="om_ga"> J'ai un résumé graphique</label><label class="ck"><input type="checkbox" id="om_st"> Mon résumé est structuré</label><label class="ck"><input type="checkbox" id="om_jel"> J'ai des codes JEL</label></div>
    ${rankSelects("om_")}
    <div class="fgroup"><label class="ck"><input type="checkbox" id="om_free"> Écarter les revues à frais de soumission</label></div>
  </aside><div><div class="summary" id="om_tiles"></div><div id="om_out"></div></div></div>`;
  { const c = window.myCrit && myCrit(); if (c) { $("#om_free").checked = !!c.free; $("#om_fn").value = c.fn || ""; if (c.words) $("#om_w").value = c.words; } }
  let nShow = 50, groups = [];   /* affichage par pages de 50, comme le catalogue */
  const paint = () => { let left = nShow;
    const blk = (t, arr) => { const part = arr.slice(0, Math.max(0, left)); left -= part.length; return part.length ? `<h3 style="margin:14px 0 6px">${t}</h3><div class="list">${part.map(r => rowHTML(r.j,
      r.gp.length ? `<div class="note" style="margin-top:4px">À faire : ${esc(r.gp.join(" ; "))}</div>` : `<div class="note" style="margin-top:4px">Aucune modification repérée dans les consignes connues.</div>`)).join("")}</div>` : ""; };
    const total = groups.reduce((a, g) => a + g[1].length, 0);
    $("#om_out").innerHTML = groups.map(([t, arr]) => blk(t, arr)).join("")
      + (total > nShow ? `<div class="more"><button type="button" class="btn ghost" id="om_more">Afficher 50 de plus</button></div>` : "")
      + `<p class="note">Comparaison avec les consignes trouvées sur les pages officielles. Une consigne absente de la fiche n'est pas vérifiée.</p>`;
    if ($("#om_more")) $("#om_more").onclick = () => { nShow += 50; paint(); }; };
  let sig;
  const go = () => { const s0 = formSig(); if (s0 === sig) return; sig = s0; nShow = 50;
    const m = { w: +$("#om_w").value||0, ab: +$("#om_ab").value||0, kw: +$("#om_kw").value||0, ref: $("#om_ref").value,
      hl: $("#om_hl").checked, ga: $("#om_ga").checked, st: $("#om_st").checked, jel: $("#om_jel").checked };
    const free = $("#om_free").checked;
    const rows = J.filter(j => { const g = gOf(j.i); return isReal(g) && !g.statut_revue && rankPass(j, "om_") && (!free || feeFree(j, g)); })
      .map(j => ({ j, gp: gaps(gOf(j.i), m) })).sort((a, b) => a.gp.length - b.gp.length || b.j._p - a.j._p);
    const b0 = rows.filter(r => !r.gp.length), b1 = rows.filter(r => r.gp.length === 1), b2 = rows.filter(r => r.gp.length >= 2);
    $("#om_tiles").innerHTML = [["Prêt tel quel", b0.length], ["Un seul changement", b1.length], ["Deux changements ou plus", b2.length]]
      .map(([l, n]) => `<div class="tile"><b>${n}</b><span>${l}</span></div>`).join("");
    groups = [["Prêt tel quel", b0], ["Un seul changement", b1], ["Deux changements ou plus (les plus proches)", b2]]; paint();
  };
  $("#obody").addEventListener("input", go); $("#obody").addEventListener("change", go); go();
}

/* ---------- 3. Liste de contrôle avant soumission ---------- */
function oChecklist(){
  $("#obody").innerHTML = `<div class="panel"><label for="oc_q"><b>Revue</b></label>
    <input type="text" list="otitles" id="oc_q" placeholder="Tapez le titre de la revue…" value="${OT.chk!=null?esc(J[OT.chk].t):""}">
    <div id="oc_out"></div></div>`;
  let shownI;   /* revue affichée : on ne reconstruit la liste que si la revue change (sinon le 1er clic sur « Copier » serait perdu) */
  const go = () => { const i = pickIdx($("#oc_q").value); if (i === shownI) return; shownI = i;
    if (i == null) { $("#oc_out").innerHTML = `<p class="note">Choisissez une revue dans la liste.</p>`; return; }
    OT.chk = i; const j = J[i], g = gOf(i), it = [];
    const add = (cond, txt) => { if (cond) it.push(txt); };
    add(wmax(g), `Longueur : ${nf(g.mots_max)} mots au maximum`); add(num(g.pages_max), `Longueur : ${nf(g.pages_max)} pages au maximum`);
    add(num(g.resume_mots), `Résumé : ${g.resume_mots} mots au maximum${g.resume_structure==="obligatoire"?", structuré":""}`);
    add(g.mots_cles, `Mots-clés : ${g.mots_cles}`); add(g.codes_jel, "Codes JEL");
    add(g.highlights === "obligatoire", "Highlights (points clés)"); add(g.resume_graphique === "obligatoire", "Résumé graphique");
    add(g.references, `Références : ${g.references}`); add(g.anglais, `Anglais : ${g.anglais}`);
    add(g.page_titre_separee, "Page de titre séparée (manuscrit anonymisé)"); add(/anonyme/.test(g.evaluation||""), `Anonymiser le manuscrit (évaluation ${g.evaluation})`);
    add(g.lettre_accompagnement, `Lettre d'accompagnement (${g.lettre_accompagnement})`); add(g.suggestion_evaluateurs, `Suggestion d'évaluateurs (${g.suggestion_evaluateurs})`);
    add(g.orcid, `ORCID (${g.orcid})`); add(g.credit, "Déclaration CRediT des contributions"); add(g.donnees, `Données : ${g.donnees}`);
    add(g.ia, "Déclaration d'usage de l'IA générative"); add(g.latex, "Modèle LaTeX disponible"); if (j.fee > 0 && !j.feeg && /^(aucun mentionné|oui)/.test(g.frais_soumission || "")) it.push(`Frais de soumission : ${j.fee} $`); else add(g.frais_soumission && !/^aucun/.test(g.frais_soumission), `Frais de soumission : ${g.frais_soumission}`);
    add(g.systeme_soumission, `Dépôt : ${g.systeme_soumission}`);
    it.push("Déclaration de conflits d'intérêts et financements"); it.push("Vérifier sur la page officielle que rien n'a changé");
    /* Lettre en anglais (langue de la plupart des revues), en français pour les revues francophones de la FNEGE. */
    const letter = j.fr
      ? `Madame, Monsieur le Rédacteur en chef,\n\nJe vous soumets le manuscrit intitulé « [TITRE] » pour publication dans ${j.t}.\n\n[2–3 phrases : question de recherche, données, résultat principal.]\n\n[1–2 phrases : pourquoi l'article correspond au champ de la revue, en citant un ou deux articles récents de la revue.]\n\nCe manuscrit est original, n'a pas été publié et n'est pas en cours d'évaluation ailleurs.${g.ia?" L'usage éventuel d'outils d'IA générative est déclaré dans le manuscrit.":""}${wmax(g)?` Il compte [N] mots, dans la limite de ${g.mots_max} mots.`:""}\n\nJe vous prie d'agréer, Madame, Monsieur, l'expression de mes salutations distinguées.\n\n[Nom, affiliation, ORCID]`
      : `Dear Editor,\n\nPlease find enclosed our manuscript entitled "[TITLE]", which we submit for publication in ${j.t}.\n\n[2–3 sentences: research question, data, main result.]\n\n[1–2 sentences: why the paper fits the journal's scope, citing one or two recent articles from the journal.]\n\nThis manuscript is original, has not been published and is not under review elsewhere.${g.ia?" Any use of generative AI tools is disclosed in the manuscript.":""}${wmax(g)?` It has [N] words, within the journal's limit of ${g.mots_max} words.`:""}\n\nYours sincerely,\n\n[Name, affiliation, ORCID]`;
    $("#oc_out").innerHTML = `<div class="badges">${badges(j)}</div>
      ${isReal(g) ? "" : `<p class="cover">Pas de consignes propres trouvées pour cette revue : la liste ci-dessous ne contient que les pièces habituelles.</p>`}
      <h3 style="margin-top:10px">À préparer</h3><ul id="oc_items" style="line-height:1.9;list-style:none;padding:0;margin:0">${it.map((t, k) => `<li><label class="ck"><input type="checkbox" id="oc_i${k}"> <span>${esc(t)}</span></label></li>`).join("")}</ul>
      <h3><label for="oc_letter">Squelette de lettre à l'éditeur</label></h3><p class="note" style="margin:0">Lettre en anglais, sauf pour les revues francophones.</p><textarea id="oc_letter" style="min-height:260px">${esc(letter)}</textarea>
      <div style="display:flex;gap:8px;flex-wrap:wrap"><button type="button" class="btn ghost" id="oc_copy">Copier la liste et la lettre</button>${IN_CLAUDE() ? "" : `<button type="button" class="btn ghost" id="oc_print">Imprimer</button>`}${safeUrl(g.page)?`<a class="btn ghost" href="${esc(safeUrl(g.page))}" target="_blank" rel="noopener noreferrer">Ouvrir le guide officiel</a>`:""}</div>`;
    $("#oc_copy").onclick = () => copyDialog(j.t, [...document.querySelectorAll("#oc_items span")].map(e => "[ ] " + e.textContent).join("\n") + "\n\n" + $("#oc_letter").value, "");
    if ($("#oc_print")) $("#oc_print").onclick = () => { try { window.print(); } catch(e){} };
  };
  $("#oc_q").addEventListener("change", go); $("#oc_q").addEventListener("input", go); go();
}

/* ---------- 4. Cascade de soumissions ---------- */
function picker(listKey, max, onChange){
  return `<div class="pickrow" style="display:flex;gap:8px;flex-wrap:wrap"><input type="text" class="pick" list="otitles" id="pk_${listKey}" placeholder="Ajouter une revue…" aria-label="Ajouter une revue…">
    <button type="button" class="btn" id="pkb_${listKey}">Ajouter</button><button type="button" class="btn ghost" id="pkf_${listKey}">Ajouter mes favoris</button><button type="button" class="btn ghost" id="pkc_${listKey}">Vider</button></div>`;
}
function bindPicker(listKey, max, cb){
  const arr = OT[listKey];
  $("#pkb_"+listKey).onclick = () => { const el = $("#pk_"+listKey), i = pickIdx(el.value);
    if (i == null) { if (el.value.trim()) toast("Choisissez une revue dans la liste proposée."); return; }
    if (arr.includes(i)) { toast("Cette revue est déjà dans la liste."); return; }
    if (arr.length >= max) { toast("La liste est pleine."); return; }
    arr.push(i); el.value = ""; cb(); };
  $("#pk_"+listKey).onchange = () => $("#pkb_"+listKey).click();
  $("#pkf_"+listKey).onclick = () => { if (!favs.size) { toast("Vous n'avez pas encore de favoris."); return; } for (const i of favs) if (!arr.includes(i) && arr.length < max) arr.push(i); cb(); };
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
  $("#obody").innerHTML = `<div class="panel"><p>Ajoutez 2 à 6 revues dans l'ordre où vous comptez soumettre. Le calcul utilise le taux d'acceptation et le délai de décision publiés par chaque revue .</p>
    <p class="cover" style="margin:0"><span>${coverNote()}</span> <span>Le calcul n'a de sens qu'avec ces revues.</span></p>
    ${picker("cas")}<div id="oca_out"></div></div>`;
  const go = () => {
    const seq = OT.cas, miss = seq.filter(i => taux(gOf(i)) == null || dRev(gOf(i)) == null);
    if (!seq.length) { $("#oca_out").innerHTML = ""; return; }
    const tbl = (s, label) => { const st = cascadeStats(s);
      return `<h3 style="margin-top:12px">${label}</h3><div class="tablewrap"><table><thead><tr><th>#</th><th>Revue</th><th>Taux</th><th>Délai (j)</th><th>Accepté à cette étape</th><th>Accepté au plus tard ici</th><th>Jours cumulés si refus</th><th></th></tr></thead><tbody>${
        st.rows.map((r, k) => `<tr><td>${k+1}</td><td>${esc(J[r.i].t)}</td><td>${esc(taux(gOf(r.i)) ?? "?")} %</td><td>${esc(dRev(gOf(r.i)) ?? "?")}</td><td>${(r.pAcc*100).toFixed(0)} %</td><td><b>${(r.cumP*100).toFixed(0)} %</b></td><td>${r.t}</td><td>${label.startsWith("Votre")?`<button type="button" class="btn ghost" data-up="${k}" title="Monter" aria-label="Monter">↑</button> <button type="button" class="btn ghost" data-rm="${k}" title="Retirer" aria-label="Retirer">✕</button>`:""}</td></tr>`).join("")}</tbody></table></div>
      <p>Probabilité d'être accepté dans l'une de ces revues : <b>${(st.pAll*100).toFixed(0)} %</b>. Temps moyen passé en évaluation avant acceptation ou fin de liste : <b>${Math.round(st.eT)} jours</b> (≈ ${nf(st.eT/30.4, 1)} mois, hors temps de révision).</p>`; };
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
      return `<tr><th>${esc(l)}</th>${v.map(x => `<td${same?"":" style=\"background:var(--paper)\""}>${x == null || x === "" ? `<span class="note">—</span>` : esc(typeof x === "number" ? nf(x) : nsp(x))}</td>`).join("")}</tr>`; }).join("");
    const today = new Date().toLocaleDateString(["fr-FR","en-GB","es-ES"][typeof LANG === "number" ? LANG : 0], { day:"numeric", month:"long", year:"numeric" });
    $("#ocm_out").innerHTML = `<h2 class="printonly">Comparaison de revues · Atlas Journaux</h2><p class="printonly note">Imprimé le <span class="noi18n">${esc(today)}</span> · données indicatives : vérifiez sur le site officiel de chaque revue.</p><div class="tablewrap"><table><thead><tr><th></th>${L.map((i, k) => `<th>${esc(J[i].t)} <button type="button" class="btn ghost" data-crm="${k}" title="Retirer" aria-label="Retirer" style="padding:2px 8px">✕</button></th>`).join("")}</tr></thead><tbody>${body}</tbody></table></div>
      <p class="note">Les lignes surlignées diffèrent entre les revues. « — » : information non trouvée.</p>
      <div style="display:flex;gap:8px;flex-wrap:wrap"><button type="button" class="btn ghost" id="ocm_link">Copier le lien de cette comparaison</button><button type="button" class="btn ghost" id="ocm_csv">Exporter (CSV)</button></div>`;
    $("#ocm_link").onclick = () => { /* dans la page Claude, l'adresse de la page ne se partage pas : on donne le lien du site public */
      const u = (IN_CLAUDE() ? "https://googgpt.github.io/atlas-journaux/" : location.href.split("#")[0]) + "#outils/comparer=" + L.join(",");
      let pr; try { pr = navigator.clipboard.writeText(u); } catch(e){ pr = Promise.reject(); }
      pr.then(() => toast("Lien copié."), () => copyDialog("Lien de cette comparaison", u, "")); };
    $("#ocm_csv").onclick = () => exportCSV(L.map(i => J[i]), "atlas_comparaison.csv");
    $("#ocm_out").querySelectorAll("[data-crm]").forEach(b => b.onclick = () => { L.splice(+b.dataset.crm, 1); go(); });
  };
  bindPicker("cmp", 5, go); go();
}

/* ---------- 6. Après un refus : revues où le manuscrit repart avec le moins de reformatage ---------- */
function reformat(a, b){ /* travail pour passer d'un manuscrit prêt pour A à B */
  const out = [];
  if (wmax(b) && wmax(a) && b.mots_max < a.mots_max) out.push(`couper jusqu'à ${nf(a.mots_max - b.mots_max)} mots`);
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
    <input type="text" list="otitles" id="or_q" placeholder="Revue qui a refusé l'article…" aria-label="Revue qui a refusé l'article…">
    <div class="layout" style="margin-top:8px"><aside class="filters">${rankSelects("or_")}<div class="fgroup"><label class="ck"><input type="checkbox" id="or_free"> Écarter les revues à frais de soumission</label><label class="ck"><input type="checkbox" id="or_same" checked> Même domaine (FNEGE ou AJG)</label></div></aside><div id="or_out"></div></div></div>`;
  let sig;
  const go = () => { const s0 = formSig(); if (s0 === sig) return; sig = s0; const i = pickIdx($("#or_q").value); if (i == null) { $("#or_out").innerHTML = `<p class="note">Choisissez une revue dans la liste.</p>`; return; }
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
    <div class="fgroup"><label class="ck"><input type="checkbox" id="os_free"> Écarter les revues à frais de soumission</label></div>
    <div class="fgroup"><label for="os_dom">Domaine AJG</label><select id="os_dom"><option value="">Tous</option>${[...new Set(J.map(j=>j.ajgf).filter(Boolean))].sort().map(x=>`<option value="${esc(x)}">${esc(x)}</option>`).join("")}</select></div>
    <p class="note">Score = prestige des classements × taux d'acceptation ÷ délai de 1re décision.</p>
    <p class="cover" style="margin:0"><span>${coverNote()}</span> <span>Ce classement ne compare que ces revues.</span></p></aside>
    <div><div class="tablewrap panel" id="os_out" style="padding:8px 12px"></div></div></div>`;
  const go = () => { const free = $("#os_free").checked, dom = $("#os_dom").value;
    const res = J.filter(j => { const g = gOf(j.i); return taux(g) != null && d1(g) != null && j._p > 0 && rankPass(j, "os_") && (!free || feeFree(j, g)) && (!dom || j.ajgf === dom); })
      .map(j => { const g = gOf(j.i); return { j, s: j._p * taux(g) / Math.max(7, d1(g)) }; }).sort((a, b) => b.s - a.s).slice(0, 60);
    $("#os_out").innerHTML = `<table><thead><tr><th>Revue</th><th>FNEGE</th><th>AJG</th><th>ABDC</th><th>Acceptés</th><th>1re décision</th><th>Frais</th></tr></thead><tbody>${res.map(({ j }) => { const g = gOf(j.i);
      return `<tr class="row" data-i="${j.i}" style="cursor:pointer"><td><button type="button" class="rt">${esc(j.t)}</button></td><td>${esc(j.fn||"")}</td><td>${esc(j.ajg||"")}</td><td>${esc(j.abdc||"")}</td><td>${esc(taux(g))} %</td><td>${esc(d1(g))} j</td><td data-fem>${esc(feeTxt(j, g))}</td></tr>`; }).join("")}</tbody></table>` + (res.length ? "" : `<p class="note">Aucune revue ne remplit toutes ces conditions.</p>`);
  };
  $("#obody").addEventListener("input", go); $("#obody").addEventListener("change", go); go();
}

/* ---------- 8. Appels à contributions ouverts (numéros spéciaux) ---------- */
let APPELS = null;
const AP_DATE = () => APPELS && APPELS.verifie_le ? `Relevé du ${APPELS.verifie_le}` : "";
async function loadAppels(){ if (APPELS) return APPELS; try { APPELS = await (await fetch("data/appels.json")).json(); } catch(e){ APPELS = { appels: {} }; } return APPELS; }
async function oAppels(){
  const AP = await loadAppels(); if (OT.tab !== "appels" || !$("#obody")) return;
  $("#obody").innerHTML = `<div class="layout"><aside class="filters">${rankSelects("oa_")}
    <div class="fgroup"><label for="oa_dom">Domaine AJG</label><select id="oa_dom"><option value="">Tous</option>${[...new Set(J.map(j=>j.ajgf).filter(Boolean))].sort().map(x=>`<option value="${esc(x)}">${esc(x)}</option>`).join("")}</select></div>
    <div class="fgroup"><label for="oa_q">Mot du titre de l'appel</label><input type="search" id="oa_q" placeholder="ex. climate, AI"></div>
    <p class="note">Appels relevés sur les pages officielles des éditeurs, des revues ou des sociétés savantes, pour les revues FNEGE 1*, 1, 2 et AJG 4*, 4. Liste partielle : certaines pages d'éditeurs (Elsevier, Wiley) n'ont pas pu être lues. Vérifiez toujours la date sur la page de l'appel.</p></aside>
    <div><div class="bar"><span id="oa_count" aria-live="polite" style="font-weight:600;color:var(--ink)"></span><span>${AP_DATE()}</span></div><div class="tablewrap panel" id="oa_out" style="padding:8px 12px"></div></div></div>`;
  const A = AP.appels || {}, today = new Date().toISOString().slice(0, 10);   /* les appels dont la date limite est passée ne sont plus affichés */
  const go = () => { const dom = $("#oa_dom").value, q = $("#oa_q").value.toLowerCase();
    const rows = []; for (const [k, L] of Object.entries(A)) { const j = J[+k]; if (!j || !rankPass(j, "oa_") || (dom && j.ajgf !== dom)) continue;
      for (const c of L) if (c.date_limite >= today && (!q || c.titre.toLowerCase().includes(q))) rows.push({ j, c }); }
    rows.sort((a, b) => a.c.date_limite.localeCompare(b.c.date_limite));
    $("#oa_count").textContent = plur(rows.length, "appel ouvert", "appels ouverts");
    $("#oa_out").innerHTML = `<table><thead><tr><th>Date limite</th><th>Revue</th><th>Classements</th><th>Numéro spécial</th></tr></thead><tbody>${rows.map(({ j, c }) => {
      const d = Math.round((new Date(c.date_limite) - Date.now()) / 864e5);
      return `<tr><td><b>${esc(c.date_limite)}</b>${d >= 0 && d <= 45 ? ` <span class="b warn">${d} j</span>` : ""}</td><td><button type="button" class="rt" data-card="${j.i}" style="color:var(--accent)">${esc(j.t)}</button></td><td>${[j.fn&&"FNEGE "+j.fn, j.ajg&&"AJG "+j.ajg, j.abdc&&"ABDC "+j.abdc].filter(Boolean).map(esc).join(" · ")}</td><td class="noi18n">${safeUrl(c.url)?`<a href="${esc(safeUrl(c.url))}" target="_blank" rel="noopener noreferrer">${esc(c.titre)}</a>`:esc(c.titre)}</td></tr>`; }).join("")}</tbody></table>` + (rows.length ? "" : `<p class="note">Aucun appel ouvert ne correspond à ces filtres.</p>`);
    $("#oa_out").querySelectorAll("[data-card]").forEach(a => a.onclick = e => { e.preventDefault(); openCard(+a.dataset.card); });
  };
  $("#obody").addEventListener("input", go); $("#obody").addEventListener("change", go); go();
}

/* Adresse de contact : absente du code HTML en clair (contre les robots qui ramassent les adresses).
   Les deux parties sont écrites à l'envers dans data-u et data-d ; le script les remet à l'endroit et rend le lien cliquable. */
document.querySelectorAll("a.mel").forEach(a => {
  const r = t => [...(t || "")].reverse().join(""), m = r(a.dataset.u) + "@" + r(a.dataset.d);
  a.href = "mailto:" + m; a.textContent = m;
});

"""Applique les changements du ciblage à site/index.html (à partir de la version du 25 déc. 2026). Chaque remplacement doit trouver son texte une fois."""
import sys, os, re
P = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '../site/index.html')
s = open(P, encoding='utf-8', newline='').read()
def rep(old, new, count=1):
    global s
    if s.count(old) != count: sys.exit(f"texte attendu {count} fois, trouvé {s.count(old)} fois : {old[:90]!r}")
    s = s.replace(old, new)
# 1. Découpage en termes : accents retirés, apostrophes séparées, mots vides français (les revues francophones sont indexées avec leurs résumés en français).
rep('const SUF = [["ational","ate"]',
    '''/* Mots vides français (sans accents) : les résumés des revues francophones sont indexés en français. */
for (const w of `le la les un une des du de au aux ce cet cette ces mon son notre nos votre vos leur leurs je tu il elle nous vous ils elles on se sa ses ne pas ni que qui quoi dont ou mais donc ainsi comme dans par pour sur sous vers avec sans entre chez depuis pendant avant apres lors selon afin est sont etait etaient ete etre ont avait avaient avoir fait font faire peut peuvent permet permettent montre montrent propose proposons aussi tres bien tout tous toute toutes autre autres meme memes quel quelle quels quelles lequel laquelle auquel cependant toutefois alors lorsque puis encore deja peu moins tant tel telle tels telles chaque plusieurs certains certaines article etude recherche resultats resultat analyse donnees modele approche travail travaux papier objectif partir travers celui celle ceux celles ici cela ceci eux deux trois qu jusqu aujourd hui etc via`.split(/\\s+/)) STOP.add(w);
const deacc = s => s.replace(/œ/g,"oe").replace(/æ/g,"ae").normalize("NFD").replace(/[^\\x00-\\x7f]/g,"");
const SUF = [["ational","ate"]''')
rep('const toks = (String(text||"").toLowerCase().replace(/-/g," ").match(/[a-z][a-z-]+/g)||[])',
    'const toks = (deacc(String(text||"").toLowerCase().replace(/[-\'’]/g," ")).match(/[a-z][a-z-]+/g)||[])')
# 2. Modèle appris (data/corpus-emb.txt) : vecteurs de termes E et de revues W, 1 octet par valeur.
rep('const CORPUS_FILES = ["data/corpus.json", "data/corpus-index.txt"];', 'const CORPUS_FILES = ["data/corpus.json", "data/corpus-index.txt", "data/corpus-emb.txt"];')
rep('''    const [r1, r2] = await Promise.all(CORPUS_FILES.map(fetchCached));
    const C = await r1.json();''', '''    const [r1, r2, r3] = await Promise.all(CORPUS_FILES.map(fetchCached));
    const C = await r1.json();
    const unb64 = t => { const raw = atob(t.trim()), a = new Uint8Array(raw.length); for (let k=0; k<raw.length; k++) a[k] = raw.charCodeAt(k); return a; };
    EMB = null;
    if (C.emb) { const b = unb64(await r3.text()), m = C.emb, nE = m.n*m.d;
      if (m.bits === 4) { const E = new Int8Array(nE), h = nE >> 1; for (let k=0; k<h; k++){ const x = b[k]; E[2*k] = (x >> 4) - 8; E[2*k+1] = (x & 15) - 8; }   /* 2 valeurs par octet */
        EMB = { E, W: new Int8Array(b.buffer, h, m.cls.length*m.d) }; }
      else EMB = { E: new Int8Array(b.buffer, 0, nE), W: new Int8Array(b.buffer, nE, m.cls.length*m.d) }; }''')
rep('''let INV = null;
const BM_K1 = 1.2, BM_B = 0.75;''', '''let INV = null, EMB = null;
const BM_K1 = 1.2, BM_B = 0.75;
/* Modèle appris sur le corpus (régression logistique multinomiale de rang réduit, type fastText supervisé ; Joulin et al., 2017) :
   le texte devient la somme pondérée (TF-IDF) des vecteurs de ses termes, comparée au vecteur de chaque revue. Il reconnaît
   une revue même sans mot commun exact. L'ajustement beta × log(nombre d'articles) corrige le déséquilibre entre petites
   et grandes revues (Menon et al., 2021). Renvoie exp((score − meilleur score) / T) par revue, ou null. */
const W_EMB = 0.5;
function embScores(q, kept){
  if (!EMB || !CORPUS.emb) return null;
  const { d, n, sE, sW, cls, bias, logn, beta, T } = CORPUS.emb, h = new Float32Array(d); let n2 = 0;
  for (const [id,w] of q) if (id < n) n2 += w*w;
  if (!n2) return null;
  const nr = Math.sqrt(n2), E = EMB.E, W = EMB.W;
  for (const [id,w] of q) if (id < n){ const o = id*d, x = w/nr; for (let k=0; k<d; k++) h[k] += x*E[o+k]; }
  const out = new Float32Array(J.length), lg = new Float32Array(cls.length), sc = sE*sW, ok = new Uint8Array(J.length); let mx = -Infinity;
  for (const i of kept) ok[i] = 1;
  for (let c=0; c<cls.length; c++){ let v = 0; const o = c*d; for (let k=0; k<d; k++) v += h[k]*W[o+k]; lg[c] = v*sc + bias[c] + beta*logn[c]; if (ok[cls[c]] && lg[c] > mx) mx = lg[c]; }
  for (let c=0; c<cls.length; c++) if (ok[cls[c]]) out[cls[c]] = Math.exp((lg[c]-mx)/T);
  return out;
}''')
# 3. runMatch : résumé en français accepté ; mélange lexical + modèle appris ; prestige multiplicatif.
old_fr = s[s.index('  if (nFR > nEN && nFR >= 3) {'):s.index('  const q = queryVec(text, mtext);')]
rep(old_fr, '  const isFR = nFR > nEN && nFR >= 3;   /* résumé en français : comparé surtout aux revues francophones, indexées avec leurs résumés en français */\n')
rep('''  let cand = kept.map(i => ({ i, rel: W_ROC*roc[i]/mR + (1-W_ROC)*bm[i]/mB })).filter(r => r.rel > 0).sort((x,y)=>y.rel-x.rel).slice(0, 400);''',
    '''  const em = embScores(q, kept), wL = em ? 1-W_EMB : 1;   /* pertinence = 50 % score lexical + 50 % modèle appris */
  let cand = kept.map(i => ({ i, rel: wL*(W_ROC*roc[i]/mR + (1-W_ROC)*bm[i]/mB) + (em ? W_EMB*em[i] : 0) })).filter(r => r.rel > 0 && roc[i_ok(r.i)] >= 0).sort((x,y)=>y.rel-x.rel).slice(0, 400);''')
s = s.replace('.filter(r => r.rel > 0 && roc[i_ok(r.i)] >= 0)', '.filter(r => r.rel > 0)')
rep('if (L) L.push([t, W_ROC*w*INV.pr[p]/mR + (1-W_ROC)*f*INV.pb[p]/mB]); } }', 'if (L) L.push([t, wL*(W_ROC*w*INV.pr[p]/mR + (1-W_ROC)*f*INV.pb[p]/mB)]); } }')
rep('''  /* Score global = (1 − poids du prestige) × pertinence + poids × prestige, avec les mêmes nombres que les colonnes affichées :
     à 0 % de prestige, score global = pertinence (l'ordre est celui de la pertinence, comme avant). */
  for (const r of res) { r.relN = r.rel/maxRel; r.score = (1-wP)*r.rel + wP*(J[r.i]._p/maxP); }''',
    '''  /* Score global = pertinence × (1 − poids + poids × prestige) : le prestige module la pertinence au lieu de s'y ajouter,
     donc une revue prestigieuse mais peu pertinente ne peut plus dépasser sa propre pertinence.
     À 0 % de prestige, score global = pertinence. */
  for (const r of res) { r.relN = r.rel/maxRel; r.score = r.rel * (1 - wP + wP*(J[r.i]._p/maxP)); }''')
rep('''<span class="note">${nComp.toLocaleString("fr-FR")} journaux comparés · ${q.size} termes reconnus dans votre texte.</span>''',
    '''<span class="note">${nComp.toLocaleString("fr-FR")} journaux comparés · ${q.size} termes reconnus dans votre texte.</span>${isFR ? `<span class="note fl">Résumé en français : les revues francophones ressortent en premier. Pour les revues internationales, écrivez le titre, le résumé et les mots-clés en anglais.</span>` : ""}''')
rep('''`<p class="note">Aucun mot reconnu : écrivez le résumé en anglais.</p>`''', '''`<p class="note">Aucun mot reconnu : écrivez le résumé en anglais ou en français.</p>`''')
rep('''Le tableau est trié par score global (sur 100) : la pertinence et le prestige affichés, pondérés selon le curseur ; à 0 % de prestige, le score global est égal à la pertinence. Une revue mieux classée peut donc passer devant une revue plus pertinente. La pertinence (sur 100) mesure la proximité lexicale avec votre texte ; elle n'est pas rapportée à la 1re revue.''',
    '''Le tableau est trié par score global (sur 100) : la pertinence, modulée par le prestige selon le curseur (score global = pertinence × (1 − poids + poids × prestige)) ; à 0 % de prestige, le score global est égal à la pertinence. Une revue mieux classée peut passer devant une revue un peu plus pertinente, mais pas devant une revue nettement plus pertinente. La pertinence (sur 100) combine la proximité lexicale avec votre texte et un modèle appris sur les articles de chaque revue ; elle n'est pas rapportée à la 1re revue.''')
open(P, 'w', encoding='utf-8', newline='').write(s)
print('index.html modifié')

# ---------------------------------------------------------------------------------------------------------------------
# 4. Cache du navigateur : nouvelle clé, sinon un ancien corpus.json gardé en cache serait lu avec le nouveau modèle.
s = open(P, encoding='utf-8', newline='').read()
rep('''const ver = (typeof META !== "undefined" && META && META.built) ? META.built : "0";''', '''const ver = ((typeof META !== "undefined" && META && META.built) ? META.built : "0") + "-c2";   /* c2 : format du corpus de déc. 2026 (modèle appris) */''')
rep("Chargement du corpus d'articles (environ 27 Mo, gardé ensuite dans votre navigateur)…", "Chargement du corpus d'articles (environ 38 Mo, gardé ensuite dans votre navigateur)…")
# 5. Mode d'emploi (français, anglais, espagnol) : lignes entières remplacées.
def line(marker, new):
    global s
    ls = s.split('\n'); hit = [k for k, l in enumerate(ls) if marker in l]
    if len(hit) != 1: sys.exit(f"ligne attendue une fois, trouvée {len(hit)} fois : {marker[:80]!r}")
    ind = ls[hit[0]][:len(ls[hit[0]]) - len(ls[hit[0]].lstrip())]; ls[hit[0]] = ind + new; s = '\n'.join(ls)
line("<li><b>Recherche par résumé</b> : mélange à parts égales", "<li><b>Recherche par résumé</b> : la pertinence mélange à parts égales un score lexical — similarité cosinus au centroïde de Rocchio de chaque revue (Rocchio, 1971 ; pondération TF-IDF de Salton et Buckley, 1988) et score BM25 (Robertson et Zaragoza, 2009) — et un modèle appris pour reconnaître la revue d'un article (classifieur linéaire à vecteurs de mots, de type fastText ; Joulin et al., 2017). Les deux sont calculés sur les articles publiés depuis 2021 dont le résumé figure dans OpenAlex (jusqu'à 1 000 par revue : les plus cités et un échantillon aléatoire).</li>")
line("<li><b>Abstract-based search</b>: an equal blend", "<li><b>Abstract-based search</b>: relevance is an equal blend of a lexical score — cosine similarity to each journal's Rocchio centroid (Rocchio, 1971; TF-IDF weighting, Salton and Buckley, 1988) and the BM25 score (Robertson and Zaragoza, 2009) — and a model trained to recognise an article's journal (a fastText-style linear classifier on word vectors; Joulin et al., 2017). Both are computed on articles published since 2021 whose abstract is available in OpenAlex (up to 1,000 per journal: the most cited and a random sample).</li>")
line("<li><b>Búsqueda por resumen</b>: mezcla a partes iguales", "<li><b>Búsqueda por resumen</b>: la pertinencia mezcla a partes iguales una puntuación léxica — similitud del coseno con el centroide de Rocchio de cada revista (Rocchio, 1971; ponderación TF-IDF de Salton y Buckley, 1988) y puntuación BM25 (Robertson y Zaragoza, 2009) — y un modelo entrenado para reconocer la revista de un artículo (clasificador lineal con vectores de palabras, de tipo fastText; Joulin et al., 2017). Ambas se calculan con los artículos publicados desde 2021 cuyo resumen figura en OpenAlex (hasta 1 000 por revista: los más citados y una muestra aleatoria).</li>")
line("<li>Score de pertinence = 50 % cosinus + 50 % BM25", "<li>Score lexical = 50 % cosinus + 50 % BM25, chacun rapporté au meilleur score. Un modèle appris sur les articles de chaque revue (classifieur linéaire à vecteurs de mots, de type fastText ; Joulin et al., 2017 ; déséquilibre entre petites et grandes revues corrigé par l'ajustement des logits de Menon et al., 2021) donne un second score, qui reconnaît une revue même sans mot commun exact. Pertinence = 50 % score lexical + 50 % modèle appris. Le curseur module ensuite la pertinence par le prestige : score global = pertinence × (1 − poids + poids × prestige).</li>")
line("<li>Relevance score = 50% cosine + 50% BM25", "<li>Lexical score = 50% cosine + 50% BM25, each relative to the best score. A model trained on each journal's articles (a fastText-style linear classifier on word vectors; Joulin et al., 2017; the imbalance between small and large journals is corrected with the logit adjustment of Menon et al., 2021) gives a second score, which recognises a journal even without an exact word in common. Relevance = 50% lexical score + 50% trained model. The slider then modulates relevance by prestige: overall score = relevance × (1 − weight + weight × prestige).</li>")
line("<li>Puntuación de pertinencia = 50 % coseno + 50 % BM25", "<li>Puntuación léxica = 50 % coseno + 50 % BM25, cada una relativa a la mejor puntuación. Un modelo entrenado con los artículos de cada revista (clasificador lineal con vectores de palabras, de tipo fastText; Joulin et al., 2017; el desequilibrio entre revistas pequeñas y grandes se corrige con el ajuste de logits de Menon et al., 2021) da una segunda puntuación, que reconoce una revista incluso sin una palabra exacta en común. Pertinencia = 50 % puntuación léxica + 50 % modelo entrenado. El control deslizante modula después la pertinencia por el prestigio: puntuación global = pertinencia × (1 − peso + peso × prestigio).</li>")
line('<p class="note"><b>Test (novembre 2026)</b>', '<p class="note"><b>Test (décembre 2026)</b> : 500 articles publiés en 2026, tirés au hasard dans 500 revues de l\'atlas et retirés des données de l\'outil pendant le test. Plusieurs approches ont été comparées sur les mêmes articles : TF-IDF seul, centroïde de Rocchio, BM25, vraisemblance avec lissage de Dirichlet (Zhai et Lafferty, 2001), plus proches voisins (Yang, 1999), modèle appris de type fastText (Joulin et al., 2017) et leurs mélanges. Le mélange retenu place la vraie revue parmi les 10 premières propositions pour 60 % des articles (50 % avec la version précédente), parmi les 25 premières pour 75 % (63 %), avec un rang médian de 6,5 (10). Sur 400 autres articles publiés en novembre et décembre 2026 : 64 % parmi les 10 premières (47 %). La vraie revue n\'est pas toujours la meilleure cible : ce test mesure surtout que l\'outil reconnaît le domaine d\'un article. Les réglages ont été choisis sur 400 autres articles.</p>')
line('<p class="note"><b>Test (November 2026)</b>', '<p class="note"><b>Test (December 2026)</b>: 500 articles published in 2026, drawn at random from 500 atlas journals and removed from the tool\'s data during the test. Several approaches were compared on the same articles: TF-IDF alone, Rocchio centroid, BM25, query likelihood with Dirichlet smoothing (Zhai and Lafferty, 2001), nearest neighbours (Yang, 1999), a fastText-style trained model (Joulin et al., 2017) and blends of these. The retained blend places the actual journal among the top 10 suggestions for 60% of articles (50% with the previous version) and among the top 25 for 75% (63%), with a median rank of 6.5 (10). On 400 other articles published in November and December 2026: 64% in the top 10 (47%). The actual journal is not always the best target: this test mainly shows that the tool recognises an article\'s field. Settings were chosen on 400 other articles.</p>')
line('<p class="note"><b>Prueba (noviembre de 2026)</b>', '<p class="note"><b>Prueba (diciembre de 2026)</b>: 500 artículos publicados en 2026, extraídos al azar de 500 revistas del atlas y retirados de los datos de la herramienta durante la prueba. Se compararon varios enfoques con los mismos artículos: TF-IDF solo, centroide de Rocchio, BM25, verosimilitud con suavizado de Dirichlet (Zhai y Lafferty, 2001), vecinos más cercanos (Yang, 1999), modelo entrenado de tipo fastText (Joulin et al., 2017) y sus mezclas. La mezcla elegida sitúa la revista real entre las 10 primeras propuestas para el 60 % de los artículos (50 % con la versión anterior) y entre las 25 primeras para el 75 % (63 %), con un puesto mediano de 6,5 (10). Con otros 400 artículos publicados en noviembre y diciembre de 2026: 64 % entre las 10 primeras (47 %). La revista real no siempre es el mejor objetivo: esta prueba muestra sobre todo que la herramienta reconoce el campo de un artículo. Los ajustes se eligieron con otros 400 artículos.</p>')
open(P, 'w', encoding='utf-8', newline='').write(s)
# 6. Traductions des nouveaux textes (i18n.js, même dossier que index.html).
PI = os.path.join(os.path.dirname(os.path.abspath(P)), 'i18n.js'); t = open(PI, encoding='utf-8', newline='').read()
import json as _j
NEW = {
 "Résumé en français : les revues francophones ressortent en premier. Pour les revues internationales, écrivez le titre, le résumé et les mots-clés en anglais.": ["Abstract in French: French-language journals come first. For international journals, write the title, abstract and keywords in English.", "Resumen en francés: las revistas francófonas aparecen primero. Para las revistas internacionales, escriba el título, el resumen y las palabras clave en inglés."],
 "Aucun mot reconnu : écrivez le résumé en anglais ou en français.": ["No word recognised: write the abstract in English or French.", "Ninguna palabra reconocida: escriba el resumen en inglés o en francés."],
 "Le tableau est trié par score global (sur 100) : la pertinence, modulée par le prestige selon le curseur (score global = pertinence × (1 − poids + poids × prestige)) ; à 0 % de prestige, le score global est égal à la pertinence. Une revue mieux classée peut passer devant une revue un peu plus pertinente, mais pas devant une revue nettement plus pertinente. La pertinence (sur 100) combine la proximité lexicale avec votre texte et un modèle appris sur les articles de chaque revue ; elle n'est pas rapportée à la 1re revue.": ["The table is sorted by overall score (out of 100): relevance, modulated by prestige according to the slider (overall score = relevance × (1 − weight + weight × prestige)); at 0% prestige, the overall score equals relevance. A better-ranked journal can move ahead of a slightly more relevant one, but not ahead of a clearly more relevant one. Relevance (out of 100) combines lexical closeness to your text and a model trained on each journal's articles; it is not relative to the first journal.", "La tabla se ordena por puntuación global (sobre 100): la pertinencia, modulada por el prestigio según el control deslizante (puntuación global = pertinencia × (1 − peso + peso × prestigio)); con 0 % de prestigio, la puntuación global es igual a la pertinencia. Una revista mejor clasificada puede pasar por delante de otra un poco más pertinente, pero no de una claramente más pertinente. La pertinencia (sobre 100) combina la proximidad léxica con su texto y un modelo entrenado con los artículos de cada revista; no es relativa a la primera revista."],
 "Chargement du corpus d'articles (environ 38 Mo, gardé ensuite dans votre navigateur)…": ["Loading the article corpus (about 38 MB, then kept in your browser)…", "Cargando el corpus de artículos (unos 38 MB, que luego se guarda en su navegador)…"],
}
head = 'const I18N_DICT = {\n'
if head not in t: sys.exit('i18n.js : début du dictionnaire introuvable')
add = ''.join(_j.dumps(k, ensure_ascii=False) + ':' + _j.dumps(v, ensure_ascii=False) + ',\n' for k, v in NEW.items() if _j.dumps(k, ensure_ascii=False) + ':' not in t)
open(PI, 'w', encoding='utf-8', newline='').write(t.replace(head, head + add, 1))
print('mode d\'emploi et traductions mis à jour')

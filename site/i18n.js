/* Traduction de l'interface : français (langue source), anglais, espagnol.
   Principe : chaque texte affiché en français est remplacé à la volée par sa traduction ;
   le texte d'origine est gardé en mémoire pour pouvoir revenir au français. */
"use strict";
const I18N_DICT = {
"Résumé en français : les revues francophones ressortent en premier. Pour les revues internationales, écrivez le titre, le résumé et les mots-clés en anglais.":["Abstract in French: French-language journals come first. For international journals, write the title, abstract and keywords in English.", "Resumen en francés: las revistas francófonas aparecen primero. Para las revistas internacionales, escriba el título, el resumen y las palabras clave en inglés."],
"Aucun mot reconnu : écrivez le résumé en anglais ou en français.":["No word recognised: write the abstract in English or French.", "Ninguna palabra reconocida: escriba el resumen en inglés o en francés."],
"Le tableau est trié par score global (sur 100) : la pertinence, modulée par le prestige selon le curseur (score global = pertinence × (1 − poids + poids × prestige)) ; à 0 % de prestige, le score global est égal à la pertinence. Une revue mieux classée peut passer devant une revue un peu plus pertinente, mais pas devant une revue nettement plus pertinente. La pertinence (sur 100) combine la proximité lexicale avec votre texte et un modèle appris sur les articles de chaque revue ; elle n'est pas rapportée à la 1re revue.":["The table is sorted by overall score (out of 100): relevance, modulated by prestige according to the slider (overall score = relevance × (1 − weight + weight × prestige)); at 0% prestige, the overall score equals relevance. A better-ranked journal can move ahead of a slightly more relevant one, but not ahead of a clearly more relevant one. Relevance (out of 100) combines lexical closeness to your text and a model trained on each journal's articles; it is not relative to the first journal.", "La tabla se ordena por puntuación global (sobre 100): la pertinencia, modulada por el prestigio según el control deslizante (puntuación global = pertinencia × (1 − peso + peso × prestigio)); con 0 % de prestigio, la puntuación global es igual a la pertinencia. Una revista mejor clasificada puede pasar por delante de otra un poco más pertinente, pero no de una claramente más pertinente. La pertinencia (sobre 100) combina la proximidad léxica con su texto y un modelo entrenado con los artículos de cada revista; no es relativa a la primera revista."],
"Chargement du corpus d'articles (environ 38 Mo, gardé ensuite dans votre navigateur)…":["Loading the article corpus (about 38 MB, then kept in your browser)…", "Cargando el corpus de artículos (unos 38 MB, que luego se guarda en su navegador)…"],
"Revues francophones":["French-language journals","Revistas francófonas"],
"Sources et mentions":["Sources and credits", "Fuentes y créditos"],
"Trouvez la bonne revue pour votre article":["Find the right journal for your article", "Encuentre la revista adecuada para su artículo"],
"Classements FNEGE, AJG/ABS, ABDC et FT50, indicateurs Scopus et OpenAlex, frais de soumission et accès ouvert, réunis sur une seule fiche par revue.":["FNEGE, AJG/ABS, ABDC and FT50 rankings, Scopus and OpenAlex indicators, submission fees and open access, gathered on a single card per journal.", "Clasificaciones FNEGE, AJG/ABS, ABDC y FT50, indicadores Scopus y OpenAlex, tasas de envío y acceso abierto, reunidos en una sola ficha por revista."],
"FNEGE 1* et 1":["FNEGE 1* and 1", "FNEGE 1* y 1"],
"AJG 4* et 4":["AJG 4* and 4", "AJG 4* y 4"],
"Accès ouvert sans frais":["Open access, no fees", "Acceso abierto sin tasas"],
"Trouver mon journal à partir de mon résumé →":["Find my journal from my abstract →", "Encontrar mi revista a partir de mi resumen →"],
"Essayer avec un exemple":["Try an example", "Probar con un ejemplo"],
"Le texte est analysé dans votre navigateur ; il n'est ni enregistré ni envoyé, sauf si vous cliquez sur « Affiner avec Claude ».":["The text is analysed in your browser; it is neither saved nor sent, unless you click “Refine with Claude”.", "El texto se analiza en su navegador; no se guarda ni se envía, salvo si pulsa «Afinar con Claude»."],
"Données indicatives : vérifiez toujours sur le site officiel de la revue.":["Indicative data: always check on the journal's official site.", "Datos indicativos: verifique siempre en el sitio oficial de la revista."],
"Titre de votre article (en anglais)":["Your article title (in English)", "Título de su artículo (en inglés)"],
"Collez le résumé de votre article (en anglais)":["Paste your article's abstract (in English)", "Pegue el resumen de su artículo (en inglés)"],
"mot-clé 1; mot-clé 2; …":["keyword 1; keyword 2; …", "palabra clave 1; palabra clave 2; …"],
"OpenAlex n'indexe aucun article de cette revue depuis 2018 : citations, pays des auteurs et articles proches sont absents ou anciens.":["OpenAlex has indexed no article from this journal since 2018: citations, author countries and similar articles are missing or old.","OpenAlex no ha indexado ningún artículo de esta revista desde 2018: las citas, los países de los autores y los artículos similares faltan o son antiguos."],
"120 AUD hors Australie":["AUD 120 outside Australia", "120 AUD fuera de Australia"],
"125 € ; TVA pour auteurs UE":["€125; VAT for EU authors", "125 €; IVA para autores de la UE"],
"275 $ remboursés si rejet sans évaluation":["$275 refunded if desk-rejected", "275 $ reembolsados si hay rechazo sin evaluación"],
"350 € non-membre EFA / 300 € membre ; moitié remboursée si décision après 120 jours":["€350 non-EFA member / €300 member; half refunded if decision after 120 days", "350 € no miembro EFA / 300 € miembro; mitad reembolsada si la decisión llega después de 120 días"],
"55 € ; exonéré via transfert":["€55; waived for transfers", "55 €; exento por transferencia"],
"75 CAD + adhésion CEA":["CAD 75 + CEA membership", "75 CAD + afiliación a la CEA"],
"75 £ + TVA 20 %":["£75 + 20% VAT", "75 £ + IVA del 20 %"],
"75 € ; membres EALE exemptés":["€75; EALE members exempt", "75 €; miembros de EALE exentos"],
"Abonné 150 $ ; non-abonné 200 $":["Subscriber $150; non-subscriber $200", "Suscriptor 150 $; no suscriptor 200 $"],
"Abonné 75 $":["Subscriber $75", "Suscriptor 75 $"],
"Abonné 85 $ ; pas de remboursement depuis 2026":["Subscriber $85; no refunds since 2026", "Suscriptor 85 $; sin reembolso desde 2026"],
"Auteurs de pays en développement exemptés":["Authors from developing countries exempt", "Autores de países en desarrollo exentos"],
"Barème membres ; non-membre environ 285 $ ; TVA":["Member rates; non-member about $285; VAT", "Tarifa de miembros; no miembro unos 285 $; IVA"],
"Depuis 2019":["Since 2019", "Desde 2019"],
"Depuis le 1er janvier 2025":["Since 1 January 2025", "Desde el 1 de enero de 2025"],
"Exemptions possibles":["Waivers possible", "Exenciones posibles"],
"Exonérations pour certains auteurs":["Waivers for some authors", "Exenciones para algunos autores"],
"Exonéré pour certaines resoumissions / transferts":["Waived for some resubmissions / transfers", "Exento para algunas reenvíos / transferencias"],
"Exonéré pour membres INFORMS et cas de difficulté":["Waived for INFORMS members and hardship cases", "Exento para miembros de INFORMS y casos de dificultad"],
"Facturé en CHF":["Charged in CHF", "Facturado en CHF"],
"Gratuit avec abonnement individuel de l'année":["Free with an individual subscription for the year", "Gratis con suscripción individual del año"],
"Gratuit pour membres EHA":["Free for EHA members", "Gratis para miembros de EHA"],
"Gratuit pour membres SoFiE":["Free for SoFiE members", "Gratis para miembros de SoFiE"],
"Gratuit via transfert d'article":["Free via article transfer", "Gratis mediante transferencia del artículo"],
"Gratuit via transfert d'article ; non remboursé en cas de rejet sans évaluation":["Free via article transfer; not refunded on desk rejection", "Gratis mediante transferencia del artículo; no reembolsado si hay rechazo sin evaluación"],
"Manuscrits non sollicités ; remboursement partiel (400 $) sur certains rejets sans évaluation":["Unsolicited manuscripts; partial refund ($400) on some desk rejections", "Manuscritos no solicitados; reembolso parcial (400 $) en algunos rechazos sin evaluación"],
"Membre 100 $ ; non-membre plus élevé":["Member $100; non-member higher", "Miembro 100 $; no miembro más alto"],
"Membre 125 $ ; étudiant 50 $ ; non-membre plus élevé":["Member $125; student $50; non-member higher", "Miembro 125 $; estudiante 50 $; no miembro más alto"],
"Membre AAA 250 $ ; non-membre 600 $":["AAA member $250; non-member $600", "Miembro AAA 250 $; no miembro 600 $"],
"Membre AEA 200 $ ; non-membre 300 $":["AEA member $200; non-member $300", "Miembro AEA 200 $; no miembro 300 $"],
"Membre FMA 250 $ ; non-membre 350 $":["FMA member $250; non-member $350", "Miembro FMA 250 $; no miembro 350 $"],
"Membre SEA 60 $ ; non-membre 200 $":["SEA member $60; non-member $200", "Miembro SEA 60 $; no miembro 200 $"],
"Membre SOLE 100 $ ; non-membre 175 $":["SOLE member $100; non-member $175", "Miembro SOLE 100 $; no miembro 175 $"],
"Membre WEAI 120 $ ; non-membre 180 $":["WEAI member $120; non-member $180", "Miembro WEAI 120 $; no miembro 180 $"],
"Membre WEAI 90 $ ; non-membre 100 $":["WEAI member $90; non-member $100", "Miembro WEAI 90 $; no miembro 100 $"],
"Montant exact non vérifié":["Exact amount not verified", "Importe exacto no verificado"],
"Non remboursable":["Non-refundable", "No reembolsable"],
"Non remboursable ; TVA pour auteurs UE":["Non-refundable; VAT for EU authors", "No reembolsable; IVA para autores de la UE"],
"Non remboursé en cas de rejet sans évaluation":["Not refunded on desk rejection", "No reembolsado si hay rechazo sin evaluación"],
"Non vérifié":["Not verified", "No verificado"],
"Non vérifié : confirmer auprès de la revue":["Not verified: check with the journal", "No verificado: confirmar con la revista"],
"Non-abonné 250 $ ; abonné 125 $":["Non-subscriber $250; subscriber $125", "No suscriptor 250 $; suscriptor 125 $"],
"Page Elsevier à vérifier":["Elsevier page to be checked", "Página de Elsevier por verificar"],
"Paiement PayPal":["Payment by PayPal", "Pago por PayPal"],
"Pas de frais de soumission":["No submission fee", "Sin tasa de envío"],
"Pas de frais de soumission (140 $ = adhésion)":["No submission fee ($140 = membership)", "Sin tasa de envío (140 $ = afiliación)"],
"Pas de frais de soumission ; APC optionnel":["No submission fee; optional APC", "Sin tasa de envío; APC opcional"],
"Pas de frais de soumission ; APC seulement si accès ouvert":["No submission fee; APC only for open access", "Sin tasa de envío; APC solo si es acceso abierto"],
"Pas de frais pour resoumission ou transfert":["No fee for resubmission or transfer", "Sin tasa por reenvío o transferencia"],
"Pas de frais pour une révision":["No fee for a revision", "Sin tasa por una revisión"],
"Pays à revenu élevé : membre AFA 400 $, non-membre 525 $ ; revenu intermédiaire 100 $ / 150 $ ; revenu faible gratuit ; remboursé si décision après 100 jours ; appel 600 $":["High-income countries: AFA member $400, non-member $525; middle income $100 / $150; low income free; refunded if decision after 100 days; appeal $600", "Países de ingreso alto: miembro AFA 400 $, no miembro 525 $; ingreso medio 100 $ / 150 $; ingreso bajo gratis; reembolsado si la decisión llega después de 100 días; apelación 600 $"],
"Pays à revenu élevé : membre SFS 400 $, non-membre 460 $ ; revenu intermédiaire 260 $ / 320 $ ; revenu faible gratuit ; appel 860 $":["High-income countries: SFS member $400, non-member $460; middle income $260 / $320; low income free; appeal $860", "Países de ingreso alto: miembro SFS 400 $, no miembro 460 $; ingreso medio 260 $ / 320 $; ingreso bajo gratis; apelación 860 $"],
"Réduction pour membres CAAA ; barème à vérifier":["Discount for CAAA members; rates to be checked", "Descuento para miembros de CAAA; tarifas por verificar"],
"Réduit à 120 $ pour étudiants et certains auteurs":["Reduced to $120 for students and some authors", "Reducido a 120 $ para estudiantes y algunos autores"],
"Sans exception":["No exceptions", "Sin excepciones"],
"Tarif non-membre, pays à revenu élevé":["Non-member rate, high-income countries", "Tarifa de no miembro, países de ingreso alto"],
"Variable selon le pays ; propositions de survey 250 $":["Varies by country; survey proposals $250", "Variable según el país; propuestas de survey 250 $"],
"Wiley / EFMA":["Wiley / EFMA", "Wiley / EFMA"],
"Étudiants 82,50 $":["Students $82.50", "Estudiantes 82,50 $"],
"Frais :":["Fees:", "Tasas:"],
"Ancien nom":["Former name","Nombre anterior"],
"Accès ouvert (frais inconnus)":["Open access (fees unknown)","Acceso abierto (tasas desconocidas)"],"Filtres":["Filters","Filtros"],
"Revue non couverte par OpenAlex : pas de métriques de citations, d'auteurs ni d'articles.":["Journal not covered by OpenAlex: no citation, author or article metrics.","Revista no cubierta por OpenAlex: sin métricas de citas, autores ni artículos."],
"Trop peu d'articles pour calculer":["Too few articles to compute","Demasiado pocos artículos para calcular"],
"Votre résumé semble écrit en français. Les revues sont comparées à des articles en anglais : écrivez le titre, le résumé et les mots-clés en anglais pour obtenir des résultats fiables.":["Your abstract seems to be in French. Journals are compared with English-language articles: write the title, abstract and keywords in English to get reliable results.","Su resumen parece estar en francés. Las revistas se comparan con artículos en inglés: escriba el título, el resumen y las palabras clave en inglés para obtener resultados fiables."],
"La lecture des fichiers Excel n'a pas pu se charger : rechargez la page, ou enregistrez le fichier en CSV.":["The Excel reader could not load: reload the page, or save the file as CSV.","No se pudo cargar el lector de Excel: recargue la página o guarde el archivo en CSV."],
"Journaux":["Journals","Revistas"],"Trouver mon journal":["Find my journal","Encontrar mi revista"],
"Mes favoris et soumissions":["My favourites and submissions","Mis favoritos y envíos"],"Actualiser les classements":["Update rankings","Actualizar clasificaciones"],
"Mode d'emploi":["User guide","Guía de uso"],"Recherche":["Search","Búsqueda"],"Titre, ISSN, éditeur, thème…":["Title, ISSN, publisher, topic…","Título, ISSN, editorial, tema…"],
"Quartile Scopus (SJR)":["Scopus quartile (SJR)","Cuartil Scopus (SJR)"],"Listes":["Lists","Listas"],"Modèle économique":["Business model","Modelo económico"],
"Frais de soumission":["Submission fee","Tasa de envío"],"APC maximum (USD)":["Maximum APC (USD)","APC máximo (USD)"],"sans limite":["no limit","sin límite"],
"Domaine FNEGE":["FNEGE field","Área FNEGE"],"Champ AJG":["AJG field","Campo AJG"],"Tous":["All","Todos"],"Effacer les filtres":["Clear filters","Borrar filtros"],
"Trier par":["Sort by","Ordenar por"],"Prestige (classements)":["Prestige (rankings)","Prestigio (clasificaciones)"],"Citations moyennes à 2 ans":["2-year mean citations","Citas medias a 2 años"],
"APC croissant":["APC ascending","APC ascendente"],"Frais de soumission croissants":["Submission fee ascending","Tasa de envío ascendente"],
"Délai de 1re décision (saisi)":["Time to 1st decision (entered)","Plazo hasta la 1.ª decisión (introducido)"],"Part d'auteurs en France":["Share of authors in France","Proporción de autores en Francia"],
"Croissance du volume publié":["Growth in output","Crecimiento del volumen publicado"],"Part en accès ouvert":["Open access share","Proporción en acceso abierto"],"Titre A–Z":["Title A–Z","Título A–Z"],
"Afficher 50 de plus":["Show 50 more","Mostrar 50 más"],"journaux":["journals","revistas"],"classés FNEGE":["ranked FNEGE","clasificadas FNEGE"],"classés AJG":["ranked AJG","clasificadas AJG"],
"classés ABDC":["ranked ABDC","clasificadas ABDC"],"indexés Scopus":["indexed in Scopus","indexadas en Scopus"],"en accès ouvert":["open access","en acceso abierto"],
"Francophone FNEGE":["French-language (FNEGE)","Francófona (FNEGE)"],"Francophone":["French-language","Francófona"],"Gratuite":["Free","Gratuita"],"Payante":["Paid","De pago"],
"Montant connu":["Amount known","Importe conocido"],"Abonnement / hybride":["Subscription / hybrid","Suscripción / híbrida"],"Accès ouvert (APC)":["Open access (APC)","Acceso abierto (APC)"],
"Diamant (OA sans frais)":["Diamond (fee-free OA)","Diamante (AA sin tasas)"],"Soumission gratuite":["No submission fee","Envío gratuito"],"ex-FT50":["ex-FT50","ex-FT50"],
"Retiré du FT50 en avril 2026":["Removed from the FT50 in April 2026","Retirada del FT50 en abril de 2026"],"Éditeur inconnu":["Unknown publisher","Editorial desconocida"],
"Ajouter aux favoris":["Add to favourites","Añadir a favoritos"],"Retirer des favoris":["Remove from favourites","Quitar de favoritos"],
"Aucun journal ne correspond à ces filtres.":["No journal matches these filters.","Ninguna revista coincide con estos filtros."],
"Fermer":["Close","Cerrar"],"FNEGE (2019 → 2022 → 2025)":["FNEGE (2019 → 2022 → 2025)","FNEGE (2019 → 2022 → 2025)"],"AJG / ABS (2018 → 2021 → 2024)":["AJG / ABS (2018 → 2021 → 2024)","AJG / ABS (2018 → 2021 → 2024)"],
"ABDC (2022 → 2025)":["ABDC (2022 → 2025)","ABDC (2022 → 2025)"],"Oui (liste 2026)":["Yes (2026 list)","Sí (lista 2026)"],"Retiré en avril 2026":["Removed in April 2026","Retirada en abril de 2026"],
"Scopus (SCImago)":["Scopus (SCImago)","Scopus (SCImago)"],"Non trouvé":["Not found","No encontrada"],"Oui":["Yes","Sí"],"Accès et frais":["Access and fees","Acceso y tasas"],
"h-index":["h-index","índice h"],"Articles l'an dernier":["Articles last year","Artículos el año pasado"],"Articles au total":["Total articles","Artículos en total"],"Éditeur":["Publisher","Editorial"],
"Pays · création":["Country · founded","País · fundación"],"Société savante":["Learned society","Sociedad científica"],"Inconnus (voir les instructions aux auteurs)":["Unknown (see author guidelines)","Desconocida (ver normas para autores)"],
"Aucun":["None","Ninguna"],"Articles depuis 2021":["Articles since 2021","Artículos desde 2021"],"Croissance du volume (3 ans)":["Output growth (3 years)","Crecimiento del volumen (3 años)"],
"Articles en accès ouvert":["Open access articles","Artículos en acceso abierto"],"Articles avec un auteur en France":["Articles with an author in France","Artículos con un autor en Francia"],
"Articles rétractés (total)":["Retracted articles (total)","Artículos retractados (total)"],"Source":["Source","Fuente"],
"page officielle consultée en novembre 2026":["official page checked in November 2026","página oficial consultada en noviembre de 2026"],
"compilation publique consultée en avril 2026, à vérifier avant de soumettre":["public compilation checked in April 2026, verify before submitting","recopilación pública consultada en abril de 2026, verificar antes de enviar"],
"Pays des auteurs":["Authors' countries","Países de los autores"],"(part des articles 2021+ avec au moins un auteur du pays)":["(share of 2021+ articles with at least one author from the country)","(proporción de artículos 2021+ con al menos un autor del país)"],
"Thèmes les plus publiés":["Most published topics","Temas más publicados"],"Mots-clés propres au journal":["Journal-specific keywords","Palabras clave propias de la revista"],
"(calculés sur ses articles 2021+)":["(computed from its 2021+ articles)","(calculadas a partir de sus artículos 2021+)"],"Articles récents les plus cités":["Most cited recent articles","Artículos recientes más citados"],
"Délais et taux publiés par la revue":["Turnaround times and rates published by the journal","Plazos y tasas publicados por la revista"],
"Recopiez ici les chiffres de la page « Journal insights » ou « About this journal » de l'éditeur : ils restent enregistrés dans votre navigateur.":["Copy here the figures from the publisher's \"Journal insights\" or \"About this journal\" page: they stay saved in your browser.","Copie aquí las cifras de la página «Journal insights» o «About this journal» de la editorial: se guardan en su navegador."],
"Jours jusqu'à la 1re décision":["Days to 1st decision","Días hasta la 1.ª decisión"],"Jours jusqu'à la décision après évaluation":["Days to post-review decision","Días hasta la decisión tras evaluación"],
"Jours soumission → acceptation":["Days submission → acceptance","Días envío → aceptación"],"Jours acceptation → publication en ligne":["Days acceptance → online publication","Días aceptación → publicación en línea"],
"Taux d'acceptation (%)":["Acceptance rate (%)","Tasa de aceptación (%)"],"Taux de rejet sans évaluation (%)":["Desk rejection rate (%)","Tasa de rechazo sin evaluación (%)"],
"Impact factor (Clarivate)":["Impact factor (Clarivate)","Factor de impacto (Clarivate)"],"Source et date":["Source and date","Fuente y fecha"],"Page éditeur, nov. 2026":["Publisher page, Nov 2026","Página de la editorial, nov. 2026"],
"Enregistrer ces chiffres":["Save these figures","Guardar estas cifras"],"Mon suivi de soumission":["My submission log","Mi seguimiento de envío"],
"Notez vos dates : l'atlas calcule vos délais réels (visibles par vous seul).":["Enter your dates: the atlas computes your real turnaround times (visible to you only).","Anote sus fechas: el atlas calcula sus plazos reales (visibles solo para usted)."],
"Soumis le":["Submitted on","Enviado el"],"1re décision le":["1st decision on","1.ª decisión el"],"Décision":["Decision","Decisión"],"Rejet sans évaluation":["Desk rejection","Rechazo sin evaluación"],
"Rejet après évaluation":["Rejection after review","Rechazo tras evaluación"],"Révision majeure":["Major revision","Revisión mayor"],"Révision mineure":["Minor revision","Revisión menor"],"Acceptation":["Acceptance","Aceptación"],
"Révision renvoyée le":["Revision resubmitted on","Revisión reenviada el"],"Accepté le":["Accepted on","Aceptado el"],"Publié en ligne le":["Published online on","Publicado en línea el"],
"Aucune date saisie.":["No dates entered.","Ninguna fecha introducida."],"Mes notes sur ce journal":["My notes on this journal","Mis notas sobre esta revista"],
"Délais, retours d'éditeurs, numéros spéciaux…":["Turnaround, editor feedback, special issues…","Plazos, comentarios de editores, números especiales…"],
"Site du journal (aims & scope)":["Journal website (aims & scope)","Web de la revista (objetivos y alcance)"],"Fiche OpenAlex":["OpenAlex record","Ficha OpenAlex"],
"Expériences SciRev":["SciRev experiences","Experiencias SciRev"],"Outil de l'éditeur pour cibler une revue":["Publisher's journal finder","Buscador de revistas de la editorial"],"Web of Science (Clarivate)":["Web of Science (Clarivate)","Web of Science (Clarivate)"],
"Titre de mon article":["My article title","Título de mi artículo"],"Résumé":["Abstract","Resumen"],"Mots-clés":["Keywords","Palabras clave"],"Garder seulement":["Keep only","Conservar solo"],
"Classé FNEGE":["FNEGE-ranked","Clasificada FNEGE"],"AJG 3 et plus":["AJG 3 and above","AJG 3 o más"],"ABDC A ou A*":["ABDC A or A*","ABDC A o A*"],"Sans APC obligatoire":["No mandatory APC","Sin APC obligatorio"],
"Pertinence ← → prestige :":["Relevance ← → prestige:","Pertinencia ← → prestigio:"],"prestige":["prestige","prestigio"],"Trouver les journaux":["Find journals","Encontrar revistas"],
"L'exemple pré-rempli est fictif : remplacez-le par votre titre et votre résumé (en anglais).":["The pre-filled example is fictitious: replace it with your title and abstract (in English).","El ejemplo precargado es ficticio: sustitúyalo por su título y resumen (en inglés)."],
"Le corpus de comparaison (articles 2021 et après, environ 100 par journal) se charge à la première recherche.":["The comparison corpus (articles from 2021 on, about 100 per journal) loads on the first search.","El corpus de comparación (artículos desde 2021, unos 100 por revista) se carga en la primera búsqueda."],
"Chargement du corpus d'articles…":["Loading the article corpus…","Cargando el corpus de artículos…"],"Affiner avec Claude":["Refine with Claude","Afinar con Claude"],"Claude réfléchit…":["Claude is thinking…","Claude está pensando…"],
"Journaux cibles":["Target journals","Revistas objetivo"],"Articles les plus proches du vôtre":["Articles closest to yours","Artículos más cercanos al suyo"],"Article":["Article","Artículo"],"Journal":["Journal","Revista"],
"Année":["Year","Año"],"Proximité":["Similarity","Proximidad"],"Pertinence":["Relevance","Pertinencia"],"Classement affiné par Claude":["Ranking refined by Claude","Clasificación afinada por Claude"],
"très adapté":["very good fit","muy adecuada"],"adapté":["good fit","adecuada"],"peu adapté":["weak fit","poco adecuada"],
"Avis généré par Claude à partir des thèmes et articles affichés : vérifiez les aims & scope avant de soumettre.":["Opinion generated by Claude from the topics and articles shown: check the aims & scope before submitting.","Opinión generada por Claude a partir de los temas y artículos mostrados: verifique sus objetivos y alcance (aims & scope) antes de enviar."],
"L'accès à Claude n'a pas été autorisé pour cette page.":["Access to Claude was not granted for this page.","No se autorizó el acceso a Claude para esta página."],"Claude n'a pas pu répondre. Réessayez dans un moment.":["Claude could not answer. Try again shortly.","Claude no pudo responder. Inténtelo de nuevo en un momento."],
"Écrivez au moins un titre et un résumé.":["Enter at least a title and an abstract.","Escriba al menos un título y un resumen."],"Aucun mot reconnu : écrivez le résumé en anglais.":["No word recognised: write the abstract in English.","Ninguna palabra reconocida: escriba el resumen en inglés."],
"Le corpus n'a pas pu être chargé : rechargez la page puis réessayez.":["The corpus could not be loaded: reload the page and try again.","No se pudo cargar el corpus: recargue la página e inténtelo de nuevo."],
"Mes soumissions en cours":["My ongoing submissions","Mis envíos en curso"],"Mes favoris":["My favourites","Mis favoritos"],"Revue":["Journal","Revista"],"Soumis":["Submitted","Enviado"],"1re décision":["1st decision","1.ª decisión"],
"Jours":["Days","Días"],"Acceptation (jours)":["Acceptance (days)","Aceptación (días)"],"en attente":["pending","pendiente"],
"Aucune soumission suivie : ouvrez la fiche d'une revue et remplissez « Mon suivi de soumission ».":["No tracked submission: open a journal card and fill in \"My submission log\".","Ningún envío seguido: abra la ficha de una revista y rellene «Mi seguimiento de envío»."],
"Cliquez sur ☆ à côté d'un journal pour le suivre ici.":["Click ☆ next to a journal to follow it here.","Haga clic en ☆ junto a una revista para seguirla aquí."],
"Actualiser un classement":["Update a ranking","Actualizar una clasificación"],"Quel classement ?":["Which ranking?","¿Qué clasificación?"],"Autre liste (nouvelle colonne)":["Other list (new column)","Otra lista (nueva columna)"],
"FT50 (liste de titres)":["FT50 (list of titles)","FT50 (lista de títulos)"],"Nom affiché (ex. FNEGE 2028)":["Display name (e.g. FNEGE 2028)","Nombre mostrado (p. ej. FNEGE 2028)"],"Fichier Excel ou CSV":["Excel or CSV file","Archivo Excel o CSV"],
"Classements importés":["Imported rankings","Clasificaciones importadas"],"Aucun pour l'instant.":["None yet.","Ninguna por ahora."],"Sources de cette version":["Sources of this version","Fuentes de esta versión"],
"Colonne du titre":["Title column","Columna del título"],"Colonne ISSN (facultatif)":["ISSN column (optional)","Columna ISSN (opcional)"],"Colonne du rang":["Rank column","Columna del rango"],"Aucune":["None","Ninguna"],
"Appliquer ce classement":["Apply this ranking","Aplicar esta clasificación"],"Enregistrés dans ce navigateur seulement (seul le propriétaire peut les partager).":["Saved in this browser only (only the owner can share them).","Guardadas solo en este navegador (solo el propietario puede compartirlas)."],
"Chiffres enregistrés dans ce navigateur.":["Figures saved in this browser.","Cifras guardadas en este navegador."],"Chiffres enregistrés pour tous les lecteurs.":["Figures saved for all readers.","Cifras guardadas para todos los lectores."],
"Les classements changent : FNEGE et AJG sont révisés tous les trois ans environ (FNEGE 2019, 2022, 2025 ; AJG 2018, 2021, 2024), l'ABDC a publié sa liste 2025 et le FT50 a été révisé en avril 2026. Quand une nouvelle liste sort, importez le fichier ici : l'atlas l'applique aussitôt dans votre navigateur.":["Rankings change: FNEGE and AJG are revised about every three years (FNEGE 2019, 2022, 2025; AJG 2018, 2021, 2024), ABDC published its 2025 list and the FT50 was revised in April 2026. When a new list comes out, import the file here: the atlas applies it at once in your browser.","Las clasificaciones cambian: FNEGE y AJG se revisan aproximadamente cada tres años (FNEGE 2019, 2022, 2025; AJG 2018, 2021, 2024), ABDC publicó su lista 2025 y el FT50 se revisó en abril de 2026. Cuando salga una nueva lista, importe el archivo aquí: el atlas la aplica de inmediato en su navegador."],
"chargement…":["loading…","cargando…"],"données introuvables : rechargez la page":["data not found: reload the page","datos no encontrados: recargue la página"],
"2025 (fichier fourni)":["2025 (file provided)","2025 (archivo proporcionado)"],"2024 (fichier fourni)":["2024 (file provided)","2024 (archivo proporcionado)"],"2025 (liste officielle, version mai 2026)":["2025 (official list, May 2026 version)","2025 (lista oficial, versión de mayo de 2026)"],
"liste révisée avril 2026":["list revised April 2026","lista revisada en abril de 2026"],"métriques, accès ouvert, APC, thèmes, articles 2021+":["metrics, open access, APC, topics, 2021+ articles","métricas, acceso abierto, APC, temas, artículos 2021+"],
"Autres outils pour choisir une revue":["Other tools for choosing a journal","Otras herramientas para elegir revista"],
"Comptabilité, audit":["Accounting, auditing","Contabilidad, auditoría"],"Banque, finance, investissement":["Banking, finance, investment","Banca, finanzas, inversión"],"Systèmes d'information de gestion":["Business information systems","Sistemas de información de gestión"],
"Services commerciaux":["Commercial services","Servicios comerciales"],"RH et relations sociales":["HR and industrial relations","RR. HH. y relaciones laborales"],"Marketing":["Marketing","Marketing"],
"Stratégie, management, comportement organisationnel":["Strategy, management, organisational behaviour","Estrategia, gestión, comportamiento organizacional"],"Tourisme":["Tourism","Turismo"],
"Transport, logistique, supply chain":["Transport, logistics, supply chain","Transporte, logística, cadena de suministro"],"Autres (commerce, management)":["Other (commerce, management)","Otros (comercio, gestión)"],
"Économie appliquée":["Applied economics","Economía aplicada"],"Économétrie":["Econometrics","Econometría"],"Théorie économique":["Economic theory","Teoría económica"],"Autres (économie)":["Other (economics)","Otros (economía)"],
"Méthode (facultatif)":["Method (optional)", "Método (opcional)"],"ex. large language models; text analysis; difference-in-differences":["e.g. large language models; text analysis; difference-in-differences", "p. ej. large language models; text analysis; difference-in-differences"],"Ces mots comptent 4 fois moins : ils décrivent votre méthode, pas votre sujet.":["These words count 4 times less: they describe your method, not your topic.", "Estas palabras cuentan 4 veces menos: describen su método, no su tema."],"Disciplines":["Disciplines", "Disciplinas"],"Ma discipline (recommandé)":["My discipline (recommended)", "Mi disciplina (recomendado)"],"Choisir sa discipline améliore nettement les propositions. Aucune sélection : toutes les disciplines.":["Choosing your discipline clearly improves the suggestions. No selection: all disciplines.", "Elegir su disciplina mejora claramente las propuestas. Sin selección: todas las disciplinas."],"Aucune sélection : toutes les disciplines.":["No selection: all disciplines.", "Sin selección: todas las disciplinas."],"Finance":["Finance", "Finanzas"],"Comptabilité, audit, contrôle":["Accounting, auditing, control", "Contabilidad, auditoría, control"],"Économie":["Economics", "Economía"],"Stratégie et management":["Strategy and management", "Estrategia y gestión"],"Éthique, RSE, environnement":["Ethics, CSR, environment", "Ética, RSC, medio ambiente"],"RH et comportement organisationnel":["HR and organisational behaviour", "RR. HH. y comportamiento organizacional"],"Systèmes d'information et innovation":["Information systems and innovation", "Sistemas de información e innovación"],"Opérations, logistique, recherche opérationnelle":["Operations, logistics, operational research", "Operaciones, logística, investigación operativa"],"Entrepreneuriat et international":["Entrepreneurship and international business", "Emprendimiento y negocios internacionales"],"Secteur public, santé, éducation":["Public sector, health, education", "Sector público, salud, educación"],"Secteurs, tourisme, droit":["Sectors, tourism, law", "Sectores, turismo, derecho"],"Psychologie et sciences sociales":["Psychology and social sciences", "Psicología y ciencias sociales"],"Autres disciplines":["Other disciplines", "Otras disciplinas"],"Comparer les 5 premières revues":["Compare the top 5 journals", "Comparar las 5 primeras revistas"],"Accès":["Access", "Acceso"],"Solidité":["Robustness", "Solidez"],"fragile":["fragile", "frágil"],"solide":["robust", "sólida"],"Classement fragile : cette revue doit surtout son rang à un seul article proche du vôtre.":["Fragile ranking: this journal owes its rank mainly to a single article close to yours.", "Clasificación frágil: esta revista debe su puesto sobre todo a un solo artículo cercano al suyo."],"« Fragile » : la revue doit surtout son rang à un seul article proche du vôtre ; vérifiez ses aims & scope.":["\"Fragile\": the journal owes its rank mainly to a single article close to yours; check its aims & scope.", "«Frágil»: la revista debe su puesto sobre todo a un solo artículo cercano al suyo; verifique sus objetivos y alcance (aims & scope)."],"Aucune revue ne correspond à ces filtres : retirez une discipline ou un filtre.":["No journal matches these filters: remove a discipline or a filter.", "Ninguna revista coincide con estos filtros: quite una disciplina o un filtro."],
"Connexion à Claude…":["Connecting to Claude…","Conectando con Claude…"],
"« Affiner avec Claude » fonctionne seulement dans la version Claude du site (":["\"Refine with Claude\" works only in the Claude version of the site (","«Afinar con Claude» solo funciona en la versión Claude del sitio ("],
"), avec un compte Claude connecté.":["), with a signed-in Claude account.","), con una cuenta de Claude conectada."],
"Guide aux auteurs : l'essentiel":["Author guidelines: key facts", "Guía para autores: lo esencial"],"Ouvrir le guide officiel":["Open the official guidelines", "Abrir la guía oficial"],"Longueur maximale (mots)":["Maximum length (words)", "Extensión máxima (palabras)"],"Longueur maximale (pages)":["Maximum length (pages)", "Extensión máxima (páginas)"],"Autres formats":["Other formats", "Otros formatos"],"Résumé (mots max.)":["Abstract (max. words)", "Resumen (máx. palabras)"],"Résumé structuré":["Structured abstract", "Resumen estructurado"],"Codes JEL":["JEL codes", "Códigos JEL"],"Highlights":["Highlights", "Aspectos destacados (highlights)"],"Résumé graphique":["Graphical abstract", "Resumen gráfico"],"Style de références":["Reference style", "Estilo de referencias"],"Évaluation":["Peer review", "Evaluación"],"APC (libre accès)":["APC (open access)", "APC (acceso abierto)"],"Modèle d'accès":["Access model", "Modelo de acceso"],"Délais publiés":["Published timelines", "Plazos publicados"],"Taux d'acceptation":["Acceptance rate", "Tasa de aceptación"],"Système de soumission":["Submission system", "Sistema de envío"],"Lettre d'accompagnement":["Cover letter", "Carta de presentación"],"Suggestion d'évaluateurs":["Suggested reviewers", "Sugerencia de evaluadores"],"Page de titre séparée":["Separate title page", "Página de título separada"],"Contributions des auteurs":["Author contributions", "Contribuciones de los autores"],"Données":["Data", "Datos"],"IA générative":["Generative AI", "IA generativa"],"Prépublications":["Preprints", "Preprints"],"Anglais":["English", "Inglés"],"Frais de couleur ou de pages":["Colour or page charges", "Cargos por color o páginas"],"Appels à contributions":["Calls for papers", "Convocatorias"],"100 EUR":["100 EUR", "100 EUR"],"200 USD par page au-delà de la limite":["USD 200 per page over the limit", "200 USD por página por encima del límite"],"250 USD (125 USD abonnés) ; 500 USD (375 USD abonnés) dès le 1er janvier 2027":["USD 250 (USD 125 subscribers); USD 500 (USD 375 subscribers) from 1 January 2027", "250 USD (125 USD suscriptores); 500 USD (375 USD suscriptores) desde el 1 de enero de 2027"],"500 caractères (FR + EN)":["500 characters (FR + EN)", "500 caracteres (FR + EN)"],"Impact Statement ≤150 mots":["Impact Statement ≤150 words", "Impact Statement ≤150 palabras"],"anglais ou français (traduction en anglais à la charge des auteurs après acceptation)":["English or French (translation into English at the authors' expense after acceptance)", "inglés o francés (traducción al inglés a cargo de los autores tras la aceptación)"],"français ou anglais (traduction en anglais à la charge des auteurs après acceptation)":["French or English (translation into English at the authors' expense after acceptance)", "francés o inglés (traducción al inglés a cargo de los autores tras la aceptación)"],"anonyme":["anonymous", "anónima"],"anonyme (2 évaluateurs au moins)":["anonymous (at least 2 reviewers)", "anónima (al menos 2 evaluadores)"],"articles en anglais (résumé français à la publication)":["articles in English (French abstract at publication)", "artículos en inglés (resumen en francés al publicar)"],"aucun":["none", "ninguno"],"auteur-date (règles de la revue)":["author-date (journal's own rules)", "autor-fecha (normas de la revista)"],"auteur-date (style AJS)":["author-date (AJS style)", "autor-fecha (estilo AJS)"],"britannique":["British", "británico"],"déclaration de limites ≤200 mots après le résumé":["limitations statement ≤200 words after the abstract", "declaración de limitaciones ≤200 palabras tras el resumen"],"format ACM":["ACM format", "formato ACM"],"français ou anglais":["French or English", "francés o inglés"],"gratuit pour les membres de l'association (sinon à vérifier)":["free for association members (otherwise to be checked)", "gratuito para miembros de la asociación (si no, por verificar)"],"libre accès (CC BY-NC)":["open access (CC BY-NC)", "acceso abierto (CC BY-NC)"],"nombre de mots dans la lettre":["word count in the cover letter", "número de palabras en la carta"],"nombre de mots sur la page de titre":["word count on the title page", "número de palabras en la página de título"],"notes de fin, Chicago":["endnotes, Chicago", "notas finales, Chicago"],"obligatoire (100 % libre accès ACM, APC 2027)":["required (100% ACM open access, APC 2027)", "obligatorio (100 % acceso abierto ACM, APC 2027)"],"optionnel (APC ou dépôt « vert »)":["optional (APC or green deposit)", "opcional (APC o depósito verde)"],"optionnel (APC, voir page Elsevier)":["optional (APC, see Elsevier page)", "opcional (APC, ver página de Elsevier)"],"optionnel, APC 3 900 USD (depuis 2026)":["optional, APC USD 3,900 (since 2026)", "opcional, APC 3 900 USD (desde 2026)"],"oui":["yes", "sí"],"oui (montant à vérifier)":["yes (amount to be checked)", "sí (importe por verificar)"],"oui, barème par paliers":["yes, tiered rates", "sí, tarifas por tramos"],"oui, selon l'adhésion AEA et le pays ; 50 % remboursés si rejet sans évaluation":["yes, by AEA membership and country; 50% refunded if rejected without review", "sí, según la afiliación a la AEA y el país; 50 % reembolsado si se rechaza sin evaluación"],"page de titre séparée":["separate title page", "página de título separada"],"par courriel":["by email", "por correo electrónico"],"pas de limite (20-40 pages habituelles)":["no limit (usually 20-40 pages)", "sin límite (habitualmente 20-40 páginas)"],"pas de limite (relecture plus longue au-delà de 18 000)":["no limit (longer review beyond 18,000)", "sin límite (revisión más larga por encima de 18 000)"],"pas de limite formelle (intro + discussion ≤3 500 à 5 000 mots selon la section)":["no formal limit (intro + discussion ≤3,500 to 5,000 words depending on the section)", "sin límite formal (intro + discusión ≤3 500 a 5 000 palabras según la sección)"],"possible":["possible", "posible"],"proposition courte d'abord (pas d'article complet)":["short proposal first (not a full paper)", "primero una propuesta breve (no un artículo completo)"],"résumé graphique (encouragé)":["graphical abstract (encouraged)", "resumen gráfico (recomendado)"],"style libre à la soumission (cohérent)":["any style at submission (consistent)", "estilo libre en el envío (coherente)"],"texte alternatif des figures":["alt text for figures", "texto alternativo de las figuras"],"titre, résumé et mots-clés en français et en anglais":["title, abstract and keywords in French and English", "título, resumen y palabras clave en francés e inglés"],"voir guide PDF de l'AAA":["see the AAA PDF guide", "ver la guía PDF de la AAA"],"≈10 000 (note de recherche 3 000-5 000)":["≈10,000 (research note 3,000-5,000)", "≈10 000 (nota de investigación 3 000-5 000)"],"essai ou Business Voice : 8000 mots":["essay or Business Voice: 8000 words", "ensayo o Business Voice: 8000 palabras"],"article court : 1800 mots":["short article: 1800 words", "artículo corto: 1800 palabras"],"article court, section Frontières : 5000-6000 mots":["short article, Frontières section: 5000-6000 words", "artículo corto, sección Frontières: 5000-6000 palabras"],"français":["French", "francés"],"français, anglais ou espagnol":["French, English or Spanish", "francés, inglés o español"],"400 USD membres SFS, 460 USD non-membres (pays à revenu élevé) ; tarifs réduits selon le pays":["USD 400 SFS members, USD 460 non-members (high-income countries); reduced rates by country", "400 USD miembros SFS, 460 USD no miembros (países de renta alta); tarifas reducidas según el país"],"240 USD membres SFS, 300 USD non-membres (pays à revenu élevé) ; tarifs réduits selon le pays":["USD 240 SFS members, USD 300 non-members (high-income countries); reduced rates by country", "240 USD miembros SFS, 300 USD no miembros (países de renta alta); tarifas reducidas según el país"],"Fast Track : réponse en 2 semaines pour 1000 USD":["Fast Track: 2-week answer for USD 1000", "Fast Track: respuesta en 2 semanas por 1000 USD"],"100 USD par figure en couleur":["USD 100 per colour figure", "100 USD por figura en color"],"déclaration de pertinence et de contribution : 300 mots":["relevance and contribution statement: 300 words", "declaración de relevancia y contribución: 300 palabras"],"subventionné (voir la page de la revue)":["subsidised (see the journal page)","subvencionado (ver la página de la revista)"],"américain":["American","americano"],"obligatoire (4 experts)":["required (4 experts)","obligatorio (4 expertos)"],"Inderscience Submissions":["Inderscience Submissions","Inderscience Submissions"],"ouverte":["open", "abierta"],"double anonyme sur option":["double-anonymous on request", "doble anónimo opcional"],"ouverte (double anonyme sur option)":["open (double-anonymous on request)", "abierta (doble anónimo opcional)"],"article court, section Forum : 3000 mots":["short article, Forum section: 3000 words", "artículo corto, sección Forum: 3000 palabras"],"OJS (site de la revue)":["OJS (journal website)", "OJS (sitio de la revista)"],"eEditorial Discovery":["eEditorial Discovery","eEditorial Discovery"],"longueur minimale : 5000 mots":["minimum length: 5000 words","extensión mínima: 5000 palabras"],"Source de la fiche":["Source of this summary","Fuente de la ficha"],"Consignes en ligne":["Online guidelines","Normas en línea"],"consignes communes de l'éditeur (à confirmer sur la page de la revue)":["publisher-wide guidelines (check the journal page)","normas comunes del editor (verificar en la página de la revista)"],"non trouvées (recherche du 24/12/2026)":["not found (search of 24/12/2026)","no encontradas (búsqueda del 24/12/2026)"],"DOAJ (déclaration de la revue)":["DOAJ (journal's own declaration)","DOAJ (declaración de la revista)"],"consignes communes de l'éditeur (à confirmer sur la page de la revue) ; DOAJ (déclaration de la revue)":["publisher-wide guidelines (check the journal page); DOAJ (journal's own declaration)","normas comunes del editor (verificar en la página de la revista); DOAJ (declaración de la revista)"],"Site de la revue":["Journal website","Sitio de la revista"],"Dernier article indexé":["Last indexed article","Último artículo indexado"],"Soumission → publication (semaines, DOAJ)":["Submission → publication (weeks, DOAJ)","Envío → publicación (semanas, DOAJ)"],"Statut de la revue":["Journal status","Estado de la revista"],"a cessé de paraître (selon la page de l'éditeur)":["ceased publication (according to the publisher's page)","dejó de publicarse (según la página del editor)"],"n'accepte plus de soumissions sous ce titre (selon la page de l'éditeur)":["no longer accepts submissions under this title (according to the publisher's page)","ya no acepta envíos con este título (según la página del editor)"],"À vérifier : ":["To check: ","Por verificar: "],"double anonyme":["double-anonymous", "doble anónimo"],"simple anonyme":["single-anonymous", "simple anónimo"],"triple anonyme":["triple-anonymous", "triple anónimo"],"aucun mentionné":["none mentioned", "ninguno mencionado"],"aucun (indiqué par la revue)":["none (stated by the journal)", "ninguno (indicado por la revista)"],"obligatoire":["required", "obligatorio"],"encouragé":["encouraged", "recomendado"],"optionnel":["optional", "opcional"],"mentionné":["mentioned", "mencionado"],"mentionnée":["mentioned", "mencionada"],"mentionnés":["mentioned", "mencionados"],"déclaration de disponibilité":["availability statement", "declaración de disponibilidad"],"politique de données":["data policy", "política de datos"],"déclaration d'usage de l'IA générative":["generative AI use statement", "declaración de uso de IA generativa"],"politique mentionnée":["policy mentioned", "política mencionada"],"déclaration CRediT":["CRediT statement", "declaración CRediT"],"modèle ou consignes LaTeX":["LaTeX template or instructions", "plantilla o instrucciones LaTeX"],"britannique ou américain (cohérent)":["British or American (consistent)", "británico o americano (coherente)"],"hybride (libre accès optionnel)":["hybrid (optional open access)", "híbrida (acceso abierto opcional)"],"libre accès complet":["fully open access", "acceso abierto completo"],"abonnement":["subscription", "suscripción"],"style libre à la soumission":["any style at submission", "estilo libre en el envío"],"demandés ou mentionnés":["required or mentioned", "exigidos o mencionados"],"pas de limite stricte":["no strict limit", "sin límite estricto"],
"1re décision (jours)":["First decision (days)","Primera decisión (días)"],"Décision après évaluation (jours)":["Decision after review (days)","Decisión tras evaluación (días)"],"Soumission → acceptation (jours)":["Submission → acceptance (days)","Envío → aceptación (días)"],"Acceptation → en ligne (jours)":["Acceptance → online (days)","Aceptación → en línea (días)"],
};
const I18N_COUNTRIES = {"États-Unis":["United States","Estados Unidos"],"Chine":["China","China"],"Royaume-Uni":["United Kingdom","Reino Unido"],"France":["France","Francia"],"Allemagne":["Germany","Alemania"],
"Australie":["Australia","Australia"],"Canada":["Canada","Canadá"],"Italie":["Italy","Italia"],"Espagne":["Spain","España"],"Pays-Bas":["Netherlands","Países Bajos"],"Inde":["India","India"],"Corée du Sud":["South Korea","Corea del Sur"],
"Japon":["Japan","Japón"],"Brésil":["Brazil","Brasil"],"Suisse":["Switzerland","Suiza"],"Suède":["Sweden","Suecia"],"Taïwan":["Taiwan","Taiwán"],"Hong Kong":["Hong Kong","Hong Kong"],"Singapour":["Singapore","Singapur"],
"Belgique":["Belgium","Bélgica"],"Pakistan":["Pakistan","Pakistán"],"Malaisie":["Malaysia","Malasia"],"Tunisie":["Tunisia","Túnez"],"Norvège":["Norway","Noruega"],"Danemark":["Denmark","Dinamarca"],"Finlande":["Finland","Finlandia"],
"Portugal":["Portugal","Portugal"],"Iran":["Iran","Irán"],"Turquie":["Turkey","Turquía"],"Arabie saoudite":["Saudi Arabia","Arabia Saudí"],"Émirats arabes unis":["United Arab Emirates","Emiratos Árabes Unidos"],
"Afrique du Sud":["South Africa","Sudáfrica"],"Nouvelle-Zélande":["New Zealand","Nueva Zelanda"],"Autriche":["Austria","Austria"],"Irlande":["Ireland","Irlanda"],"Pologne":["Poland","Polonia"],"Grèce":["Greece","Grecia"],
"Viêt Nam":["Vietnam","Vietnam"],"Indonésie":["Indonesia","Indonesia"],"Russie":["Russia","Rusia"],"Mexique":["Mexico","México"],"Chili":["Chile","Chile"],"Colombie":["Colombia","Colombia"],"Nigeria":["Nigeria","Nigeria"],
"Égypte":["Egypt","Egipto"],"Maroc":["Morocco","Marruecos"],"Israël":["Israel","Israel"]};
const I18N_PATTERNS = [
  [/^([\d\s\u202f\u00a0.,]+) journaux$/, (m,L)=>`${m[1]} ${["journals","revistas"][L]}`],
  [/^([01]) journal$/, (m,L)=>`${m[1]} ${["journal","revista"][L]}`],
  [/^([\d\s\u202f\u00a0.,]+) journaux · données du (.+)$/, (m,L)=>[`${m[1]} journals · data of ${m[2]}`,`${m[1]} revistas · datos del ${m[2]}`][L]],
  [/^([\d\s\u202f\u00a0.,]+) journaux comparés · (\d+) termes reconnus dans votre texte\.$/, (m,L)=>[`${m[1]} journals compared · ${m[2]} terms recognised in your text.`,`${m[1]} revistas comparadas · ${m[2]} términos reconocidos en su texto.`][L]],
  [/^([\d\s\u202f\u00a0.,]+) journal\(aux\) suivi\(s\)\. Les notes s'ouvrent dans chaque fiche\.$/, (m,L)=>[`${m[1]} journal(s) followed. Notes open in each card.`,`${m[1]} revista(s) seguida(s). Las notas se abren en cada ficha.`][L]],
  [/^pertinence (\d+) %$/, (m,L)=>[`relevance ${m[1]}%`,`pertinencia ${m[1]} %`][L]],
  [/^Faits relevés automatiquement sur la page officielle le (.+?)\. Une case absente veut dire « non trouvé », pas « non exigé »\. Vérifiez toujours sur le guide officiel\.$/, (m,L)=>[`Facts extracted automatically from the official page on ${m[1]}. A missing field means "not found", not "not required". Always check the official guidelines.`,`Datos extraídos automáticamente de la página oficial el ${m[1]}. Un campo ausente significa «no encontrado», no «no exigido». Verifique siempre la guía oficial.`][L]],
  [/^jusqu'à (\d+)$/, (m,L)=>[`up to ${m[1]}`,`hasta ${m[1]}`][L]],
  [/^([\w ]+?) : (\d+) mots$/, (m,L)=>[`${m[1]}: ${m[2]} words`,`${m[1]}: ${m[2]} palabras`][L]],
  [/^(\d+ (?:USD|AUD|EUR)), non remboursables( \(tarif différent ou gratuit pour les membres\))?$/, (m,L)=>[`${m[1]}, non-refundable${m[2]?" (different rate or free for members)":""}`,`${m[1]}, no reembolsable${m[2]?" (tarifa distinta o gratuita para miembros)":""}`][L]],
  [/^(\d+ (?:USD|AUD|EUR)) \(tarif membre AAA\)$/, (m,L)=>[`${m[1]} (AAA member rate)`,`${m[1]} (tarifa de miembro AAA)`][L]],
  [/^(\d+ (?:USD|AUD|EUR)) \(tarif différent ou gratuit pour les membres\)$/, (m,L)=>[`${m[1]} (different rate or free for members)`,`${m[1]} (tarifa distinta o gratuita para miembros)`][L]],
  [/^(.+) \(guide aux auteurs\)$/, (m,L)=>[`${m[1]} (author guidelines)`,`${m[1]} (guía para autores)`][L]],
  [/^termes communs : (.+)$/, (m,L)=>[`shared terms: ${m[1].replace(/\(méthode\)/g,"(method)")}`,`términos comunes: ${m[1].replace(/\(méthode\)/g,"(método)")}`][L]],
  [/^Soumission ([\d\s\u202f\u00a0]+) \$$/, (m,L)=>[`Submission $${m[1]}`,`Envío ${m[1]} $`][L]],
  [/^1re décision ~(\d+) j$/, (m,L)=>[`1st decision ~${m[1]} d`,`1.ª decisión ~${m[1]} d`][L]],
  [/^1re décision en (\d+) jours$/, (m,L)=>[`1st decision in ${m[1]} days`,`1.ª decisión en ${m[1]} días`][L]],
  [/^révision renvoyée (\d+) jours après la décision$/, (m,L)=>[`revision resubmitted ${m[1]} days after the decision`,`revisión reenviada ${m[1]} días después de la decisión`][L]],
  [/^acceptation en (\d+) jours \(([\d.,]+) mois\)$/, (m,L)=>[`acceptance in ${m[1]} days (${m[2]} months)`,`aceptación en ${m[1]} días (${m[2]} meses)`][L]],
  [/^publication en ligne (\d+) jours après acceptation$/, (m,L)=>[`online publication ${m[1]} days after acceptance`,`publicación en línea ${m[1]} días después de la aceptación`][L]],
  [/^(\d+) \(en cours\)$/, (m,L)=>[`${m[1]} (ongoing)`,`${m[1]} (en curso)`][L]],
  [/^Frais : (.*)$/, (m,L)=>[`Fees: ${m[1]}`,`Tasas: ${m[1]}`][L]],
  [/^OpenAlex n'indexe plus les articles de cette revue depuis (\d{4}) : citations, pays des auteurs et articles proches sont incomplets\.$/, (m,L)=>[`OpenAlex has not indexed this journal's articles since ${m[1]}: citations, author countries and similar articles are incomplete.`,`OpenAlex no indexa los artículos de esta revista desde ${m[1]}: citas, países de los autores y artículos cercanos están incompletos.`][L]],
  [/^Correction : (.*)$/, (m,L)=>[`Correction: ${m[1]}`,`Corrección: ${m[1]}`][L]],
  [/^Filtres \((\d+)\)$/, (m,L)=>[`Filters (${m[1]})`,`Filtros (${m[1]})`][L]],
  [/^\(part des ([\d\s\u202f\u00a0]+) articles 2021\+ avec au moins un auteur du pays\)$/, (m,L)=>[`(share of the ${m[1]} articles since 2021 with at least one author from the country)`,`(proporción de los ${m[1]} artículos desde 2021 con al menos un autor del país)`][L]],
  [/^Note : (.*)$/, (m,L)=>[`Note: ${m[1]}`,`Nota: ${m[1]}`][L]],
  [/^APC ([\d\s\u202f\u00a0]+) \$$/, (m,L)=>`APC ${m[1]} $`],
  [/^(.+) ([\d,]+)[ \u00a0\u202f]%$/, (m,L)=> I18N_COUNTRIES[m[1]] ? `${I18N_COUNTRIES[m[1]][L]} ${m[2]}\u00a0%` : null],
  [/^([\d\s\u202f\u00a0]+) lignes lues\. Vérifiez les colonnes puis appliquez\.$/, (m,L)=>[`${m[1]} rows read. Check the columns, then apply.`,`${m[1]} filas leídas. Compruebe las columnas y aplique.`][L]],
  [/^(\d+) journaux mis à jour, (\d+) titres non trouvés dans l'atlas \((.+)\)\.$/, (m,L)=>[`${m[1]} journals updated, ${m[2]} titles not found in the atlas.`,`${m[1]} revistas actualizadas, ${m[2]} títulos no encontrados en el atlas.`][L]],
  [/^(.+) · (\d+) journaux · importé le (.+)$/, (m,L)=>[`${m[1]} · ${m[2]} journals · imported on ${m[3]}`,`${m[1]} · ${m[2]} revistas · importada el ${m[3]}`][L]],
];
let LANG = 0; /* 0 = français, 1 = anglais, 2 = espagnol */
const I18N_ORIG = new WeakMap();
function trOne(s){
  if (!LANG) return s;
  const k = s.trim(); if (!k) return s;
  const d = I18N_DICT[k]; if (d) return s.replace(k, d[LANG-1]);
  if (k.startsWith("· ")) { const r = trOne(k.slice(2)); if (r !== k.slice(2)) return s.replace(k, "· " + r.trim()); }
  for (const [re, fn] of I18N_PATTERNS){ const m = k.match(re); if (m){ const r = fn(m, LANG-1); if (r != null) return s.replace(k, r); } }
  if (k.includes(" · ")) { const parts = k.split(" · "); const out = parts.map(p => trOne(p)); if (out.some((p,i)=>p!==parts[i])) return s.replace(k, out.join(" · ")); }
  if (k.includes(" ; ")) { const parts = k.split(" ; "); const out = parts.map(p => trOne(p)); if (out.some((p,i)=>p!==parts[i])) return s.replace(k, out.join("; ")); }
  if (k.includes(" → ")) return s;
  return s;
}
/* ---------- Compléments (décembre 2026) : outils de soumission, fiches en sections, messages ---------- */
Object.assign(I18N_DICT, {
"Aller au contenu":["Skip to content","Ir al contenido"],"Langue":["Language","Idioma"],"Rubriques":["Sections","Secciones"],"Outils":["Tools","Herramientas"],
"Outils de soumission":["Submission tools","Herramientas de envío"],"Outils de soumission →":["Submission tools →","Herramientas de envío →"],
"Classements FNEGE, AJG/ABS, ABDC et FT50, indicateurs Scopus et OpenAlex, consignes aux auteurs, frais de soumission et accès ouvert, réunis sur une seule fiche par revue.":["FNEGE, AJG/ABS, ABDC and FT50 rankings, Scopus and OpenAlex indicators, author guidelines, submission fees and open access, gathered on a single card per journal.","Clasificaciones FNEGE, AJG/ABS, ABDC y FT50, indicadores Scopus y OpenAlex, normas para autores, tasas de envío y acceso abierto, reunidos en una sola ficha por revista."],
"Délai de 1re décision (quand il est connu)":["Time to 1st decision (when known)","Plazo de 1.ª decisión (cuando se conoce)"],
"Filtres et contraintes (facultatif)":["Filters and constraints (optional)","Filtros y condiciones (opcional)"],
"Contraintes de soumission (consignes des revues)":["Submission constraints (journal guidelines)","Condiciones de envío (normas de las revistas)"],
"Écarter les revues à frais de soumission":["Exclude journals with a submission fee","Excluir las revistas con tasa de envío"],
"FNEGE au moins":["FNEGE at least","FNEGE como mínimo"],"AJG au moins":["AJG at least","AJG como mínimo"],"ABDC au moins":["ABDC at least","ABDC como mínimo"],
"Mon article fait (mots)":["My article length (words)","Mi artículo tiene (palabras)"],"ex. 9000":["e.g. 9000","p. ej. 9000"],
"Pas de highlights obligatoires":["No mandatory highlights","Sin highlights obligatorios"],"Pas de résumé graphique obligatoire":["No mandatory graphical abstract","Sin resumen gráfico obligatorio"],
"Enregistrer comme mes critères":["Save as my criteria","Guardar como mis criterios"],
"Une revue dont la consigne est inconnue n'est pas écartée.":["A journal whose guideline is unknown is not excluded.","Una revista cuya norma se desconoce no se excluye."],
"Critères enregistrés : ils s'appliqueront aussi dans les outils.":["Criteria saved: they also apply in the tools.","Criterios guardados: también se aplican en las herramientas."],
"Articles voisins à prendre comme modèle :":["Neighbouring articles to use as models:","Artículos cercanos que tomar como modelo:"],
"Peu importe":["Any","Indiferente"],
"Ces outils exploitent les consignes aux auteurs de chaque revue : filtrer selon vos contraintes, voir où votre manuscrit passe tel quel, préparer la liste des pièces, estimer le temps d'une suite de soumissions et comparer des revues.":["These tools use each journal's author guidelines: filter by your constraints, see where your manuscript fits as it is, prepare the list of documents, estimate the time of a sequence of submissions and compare journals.","Estas herramientas usan las normas para autores de cada revista: filtrar según sus condiciones, ver dónde encaja su manuscrito tal cual, preparar la lista de documentos, estimar el tiempo de una serie de envíos y comparar revistas."],
"Filtrer par consignes":["Filter by guidelines","Filtrar por normas"],"Mon manuscrit passe-t-il ?":["Does my manuscript fit?","¿Encaja mi manuscrito?"],"Liste de contrôle":["Checklist","Lista de control"],
"Cascade de soumissions":["Submission cascade","Cascada de envíos"],"Comparer des revues":["Compare journals","Comparar revistas"],"Après un refus":["After a rejection","Tras un rechazo"],
"Revues sous-cotées":["Underrated journals","Revistas infravaloradas"],"Appels à contributions":["Calls for papers","Convocatorias de artículos"],
"Libre accès complet seulement":["Full open access only","Solo acceso abierto completo"],"1re décision en moins de (jours)":["1st decision within (days)","1.ª decisión en menos de (días)"],
"Taux d'acceptation d'au moins (%)":["Acceptance rate of at least (%)","Tasa de aceptación de al menos (%)"],
"Ces deux filtres écartent toutes les autres revues.":["These two filters exclude all other journals.","Estos dos filtros excluyen todas las demás revistas."],
"Seulement les revues avec consignes propres":["Only journals with their own guidelines","Solo revistas con normas propias"],
"Une case absente sur une fiche veut dire « non trouvé ». Un filtre sur un champ (délai, taux, mots) écarte les revues où ce champ est inconnu.":["A missing box on a card means \"not found\". A filter on a field (turnaround, rate, words) excludes journals where that field is unknown.","Una casilla ausente en una ficha significa «no encontrado». Un filtro sobre un campo (plazo, tasa, palabras) excluye las revistas donde ese campo se desconoce."],
"Exporter la liste (CSV)":["Export the list (CSV)","Exportar la lista (CSV)"],"Exporter (CSV)":["Export (CSV)","Exportar (CSV)"],"Exporter mes favoris (CSV)":["Export my favourites (CSV)","Exportar mis favoritos (CSV)"],
"Aucune revue ne remplit toutes ces conditions.":["No journal meets all these conditions.","Ninguna revista cumple todas estas condiciones."],
"Les 200 premières revues sont affichées. L'export CSV contient toute la liste.":["The first 200 journals are shown. The CSV export contains the whole list.","Se muestran las 200 primeras revistas. La exportación CSV contiene toda la lista."],
"Nombre de mots (texte complet)":["Word count (full text)","Número de palabras (texto completo)"],"Mots du résumé":["Words in the abstract","Palabras del resumen"],"Nombre de mots-clés":["Number of keywords","Número de palabras clave"],
"Style de références actuel":["Current reference style","Estilo de referencias actual"],"J'ai des highlights":["I have highlights","Tengo highlights"],"J'ai un résumé graphique":["I have a graphical abstract","Tengo un resumen gráfico"],
"Mon résumé est structuré":["My abstract is structured","Mi resumen es estructurado"],"J'ai des codes JEL":["I have JEL codes","Tengo códigos JEL"],
"Prêt tel quel":["Ready as it is","Listo tal cual"],"Un seul changement":["One change","Un solo cambio"],"Deux changements ou plus":["Two changes or more","Dos cambios o más"],"Deux changements ou plus (les plus proches)":["Two changes or more (closest first)","Dos cambios o más (los más cercanos)"],
"Aucune modification repérée dans les consignes connues.":["No change needed according to the known guidelines.","Ningún cambio detectado según las normas conocidas."],
"Comparaison avec les consignes trouvées sur les pages officielles. Une consigne absente de la fiche n'est pas vérifiée.":["Comparison with the guidelines found on the official pages. A guideline missing from the card is not checked.","Comparación con las normas encontradas en las páginas oficiales. Una norma ausente de la ficha no se comprueba."],
"auteur-date (règles de la revue)":["author-date (journal's rules)","autor-fecha (reglas de la revista)"],
"ajouter des highlights":["add highlights","añadir highlights"],"ajouter un résumé graphique":["add a graphical abstract","añadir un resumen gráfico"],"résumé structuré":["structured abstract","resumen estructurado"],
"codes JEL":["JEL codes","códigos JEL"],"highlights":["highlights","highlights"],"résumé graphique":["graphical abstract","resumen gráfico"],"anonymiser":["anonymise","anonimizar"],
"Tapez le titre de la revue…":["Type the journal title…","Escriba el título de la revista…"],"Choisissez une revue dans la liste.":["Choose a journal from the list.","Elija una revista de la lista."],
"Pas de consignes propres trouvées pour cette revue : la liste ci-dessous ne contient que les pièces habituelles.":["No guidelines of its own found for this journal: the list below only contains the usual documents.","No se encontraron normas propias de esta revista: la lista siguiente solo contiene los documentos habituales."],
"À préparer":["To prepare","Que preparar"],"Codes JEL":["JEL codes","Códigos JEL"],"Highlights (points clés)":["Highlights (key points)","Aspectos destacados (highlights)"],
"Page de titre séparée (manuscrit anonymisé)":["Separate title page (anonymised manuscript)","Página de título separada (manuscrito anonimizado)"],
"Déclaration CRediT des contributions":["CRediT author contribution statement","Declaración CRediT de contribuciones"],"Déclaration d'usage de l'IA générative":["Statement on the use of generative AI","Declaración de uso de IA generativa"],
"Modèle LaTeX disponible":["LaTeX template available","Plantilla LaTeX disponible"],"Déclaration de conflits d'intérêts et financements":["Declaration of competing interests and funding","Declaración de conflictos de intereses y financiación"],
"Vérifier sur la page officielle que rien n'a changé":["Check on the official page that nothing has changed","Comprobar en la página oficial que nada ha cambiado"],
"Squelette de lettre à l'éditeur":["Cover letter skeleton","Esquema de carta al editor"],"Lettre en anglais, sauf pour les revues francophones.":["Letter in English, except for French-language journals.","Carta en inglés, salvo para las revistas francófonas."],
"Copier la liste et la lettre":["Copy the list and the letter","Copiar la lista y la carta"],"Imprimer":["Print","Imprimir"],"Copier":["Copy","Copiar"],"Copié.":["Copied.","Copiado."],
"Texte sélectionné : copiez-le avec Ctrl+C.":["Text selected: copy it with Ctrl+C.","Texto seleccionado: cópielo con Ctrl+C."],"Fichier enregistré.":["File saved.","Archivo guardado."],
"Le téléchargement direct n'est pas possible dans cette page : copiez ce contenu, puis collez-le dans un tableur.":["Direct download is not possible in this page: copy this content, then paste it into a spreadsheet.","La descarga directa no es posible en esta página: copie este contenido y péguelo en una hoja de cálculo."],
"Ajoutez 2 à 6 revues dans l'ordre où vous comptez soumettre. Le calcul utilise le taux d'acceptation et le délai de décision publiés par chaque revue .":["Add 2 to 6 journals in the order you plan to submit. The calculation uses the acceptance rate and decision time published by each journal.","Añada de 2 a 6 revistas en el orden en que piensa enviar. El cálculo usa la tasa de aceptación y el plazo de decisión publicados por cada revista."],
"Le calcul n'a de sens qu'avec ces revues.":["The calculation only makes sense with these journals.","El cálculo solo tiene sentido con estas revistas."],
"Ajouter":["Add","Añadir"],"Ajouter mes favoris":["Add my favourites","Añadir mis favoritos"],"Vider":["Clear","Vaciar"],"Ajouter une revue…":["Add a journal…","Añadir una revista…"],
"Monter":["Move up","Subir"],"Retirer":["Remove","Quitar"],
"Choisissez une revue dans la liste proposée.":["Choose a journal from the suggested list.","Elija una revista de la lista propuesta."],"Cette revue est déjà dans la liste.":["This journal is already in the list.","Esta revista ya está en la lista."],
"La liste est pleine.":["The list is full.","La lista está llena."],"Vous n'avez pas encore de favoris.":["You have no favourites yet.","Aún no tiene favoritos."],
"Votre ordre":["Your order","Su orden"],"Ordre le plus rapide (même liste)":["Fastest order (same list)","Orden más rápido (misma lista)"],"Taux":["Rate","Tasa"],"Délai (j)":["Time (d)","Plazo (d)"],
"Accepté à cette étape":["Accepted at this step","Aceptado en esta etapa"],"Accepté au plus tard ici":["Accepted by this step","Aceptado como muy tarde aquí"],"Jours cumulés si refus":["Cumulative days if rejected","Días acumulados si hay rechazo"],
"Probabilité d'être accepté dans l'une de ces revues :":["Probability of being accepted in one of these journals:","Probabilidad de ser aceptado en una de estas revistas:"],
". Temps moyen passé en évaluation avant acceptation ou fin de liste :":[". Mean time spent under review before acceptance or the end of the list:",". Tiempo medio en evaluación antes de la aceptación o del final de la lista:"],
"Hypothèses simplificatrices : chances indépendantes d'une revue à l'autre, taux moyen de la revue appliqué à votre article, délai de décision après évaluation (sinon 1re décision ou délai DOAJ). L'ordre le plus rapide trie les revues par taux d'acceptation divisé par délai ; il ignore le prestige.":["Simplifying assumptions: independent chances from one journal to the next, the journal's average rate applied to your article, decision time after review (otherwise 1st decision or DOAJ time). The fastest order sorts journals by acceptance rate divided by time; it ignores prestige.","Supuestos simplificadores: probabilidades independientes de una revista a otra, tasa media de la revista aplicada a su artículo, plazo de decisión tras la evaluación (si no, 1.ª decisión o plazo DOAJ). El orden más rápido ordena las revistas por tasa de aceptación dividida por plazo; ignora el prestigio."],
"Ajoutez jusqu'à 5 revues pour les comparer ligne par ligne.":["Add up to 5 journals to compare them line by line.","Añada hasta 5 revistas para compararlas línea por línea."],
"Les lignes surlignées diffèrent entre les revues. « — » : information non trouvée.":["Highlighted lines differ between journals. \"—\": information not found.","Las líneas resaltadas difieren entre revistas. «—»: información no encontrada."],
"Copier le lien de cette comparaison":["Copy the link to this comparison","Copiar el enlace de esta comparación"],"Lien copié.":["Link copied.","Enlace copiado."],"Lien de cette comparaison":["Link to this comparison","Enlace de esta comparación"],
"Quartile Scopus":["Scopus quartile","Cuartil Scopus"],
"Votre article vient d'être refusé (ou est prêt) pour une revue. Voici les revues où il peut repartir avec le moins de remise en forme, à classement voisin ou meilleur.":["Your article has just been rejected by (or is ready for) a journal. Here are the journals where it can go with the least reformatting, at a similar or better ranking.","Su artículo acaba de ser rechazado por (o está listo para) una revista. Estas son las revistas a las que puede ir con el menor cambio de formato, con una clasificación similar o mejor."],
"Revue qui a refusé l'article…":["Journal that rejected the article…","Revista que rechazó el artículo…"],"Même domaine (FNEGE ou AJG)":["Same field (FNEGE or AJG)","Mismo campo (FNEGE o AJG)"],
"Repart tel quel d'après les consignes connues.":["Can go as it is according to the known guidelines.","Puede ir tal cual según las normas conocidas."],
"Pas de consignes propres connues pour cette revue : comparaison impossible.":["No guidelines of its own known for this journal: comparison impossible.","No se conocen normas propias de esta revista: comparación imposible."],
"Score = prestige des classements × taux d'acceptation ÷ délai de 1re décision.":["Score = ranking prestige × acceptance rate ÷ time to 1st decision.","Puntuación = prestigio de las clasificaciones × tasa de aceptación ÷ plazo de 1.ª decisión."],
"Ce classement ne compare que ces revues.":["This ranking only compares these journals.","Esta clasificación solo compara esas revistas."],
"Domaine AJG":["AJG field","Campo AJG"],"Acceptés":["Accepted","Aceptados"],"Frais":["Fees","Tasas"],"non mentionnés":["not mentioned","no mencionadas"],"1re décision":["1st decision","1.ª decisión"],
"Mot du titre de l'appel":["Word in the call's title","Palabra del título de la convocatoria"],"ex. climate, AI":["e.g. climate, AI","p. ej. climate, AI"],
"Appels relevés sur les pages officielles des éditeurs, des revues ou des sociétés savantes, pour les revues FNEGE 1*, 1, 2 et AJG 4*, 4. Liste partielle : certaines pages d'éditeurs (Elsevier, Wiley) n'ont pas pu être lues. Vérifiez toujours la date sur la page de l'appel.":["Calls recorded from the official pages of publishers, journals or learned societies, for FNEGE 1*, 1, 2 and AJG 4*, 4 journals. Partial list: some publisher pages (Elsevier, Wiley) could not be read. Always check the date on the call's page.","Convocatorias recogidas en las páginas oficiales de editoriales, revistas o sociedades científicas, para las revistas FNEGE 1*, 1, 2 y AJG 4*, 4. Lista parcial: algunas páginas de editoriales (Elsevier, Wiley) no pudieron leerse. Verifique siempre la fecha en la página de la convocatoria."],
"Date limite":["Deadline","Fecha límite"],"Numéro spécial":["Special issue","Número especial"],"Aucun appel ouvert ne correspond à ces filtres.":["No open call matches these filters.","Ninguna convocatoria abierta coincide con estos filtros."],
"Accès et coûts":["Access and costs","Acceso y costes"],"Activité et influence":["Activity and influence","Actividad e influencia"],"Identité":["Identity","Identidad"],
"Manuscrit":["Manuscript","Manuscrito"],"Soumission et évaluation":["Submission and peer review","Envío y evaluación"],"Frais et accès":["Fees and access","Tasas y acceso"],
"Délais et sélectivité":["Turnaround and selectivity","Plazos y selectividad"],"Autres informations":["Other information","Otra información"],
"Consignes aux auteurs : l'essentiel":["Author guidelines: key facts","Normas para autores: lo esencial"],"Règle commune à l'éditeur":["Publisher-wide rule","Regla común de la editorial"],
"La page n'en parle pas : à confirmer":["The page is silent: to be confirmed","La página no lo menciona: por confirmar"],
"Aucun mentionné sur la page de la revue (à confirmer)":["None mentioned on the journal's page (to be confirmed)","Ninguna mencionada en la página de la revista (por confirmar)"],
"Cadre en pointillés : règle identique pour presque toutes les revues de cet éditeur dans l'atlas. Elle vient du modèle de l'éditeur ; la revue peut ajouter ses propres exigences.":["Dashed frame: the same rule for nearly all of this publisher's journals in the atlas. It comes from the publisher's template; the journal may add its own requirements.","Marco punteado: la misma regla para casi todas las revistas de esta editorial en el atlas. Procede del modelo de la editorial; la revista puede añadir sus propias exigencias."],
"À vérifier":["To check","Por verificar"],"Signaler une erreur":["Report an error","Señalar un error"],"Statut de la revue :":["Journal status:","Estado de la revista:"],
"Les bases (OpenAlex, DOAJ) classent la revue en accès ouvert sans frais, mais sa page affiche un APC. Il arrive qu'une institution paie ces frais à la place des auteurs : vérifiez sur la page de la revue.":["The databases (OpenAlex, DOAJ) list the journal as fee-free open access, but its page shows an APC. An institution sometimes pays these charges in place of the authors: check on the journal's page.","Las bases (OpenAlex, DOAJ) clasifican la revista como acceso abierto sin tasas, pero su página muestra un APC. A veces una institución paga esas tasas en lugar de los autores: compruébelo en la página de la revista."],
"La revue est classée « Diamant » (sans frais), mais sa page indique des frais de soumission.":["The journal is listed as \"Diamond\" (no fees), but its page states a submission fee.","La revista está clasificada como «Diamante» (sin tasas), pero su página indica una tasa de envío."],
"La page de la revue annonce un libre accès complet ; OpenAlex et le DOAJ ne le confirment pas.":["The journal's page announces full open access; OpenAlex and DOAJ do not confirm it.","La página de la revista anuncia acceso abierto completo; OpenAlex y DOAJ no lo confirman."],
"Saisir les délais et taux publiés par la revue":["Enter the turnaround and rates published by the journal","Introducir los plazos y tasas publicados por la revista"],
"Préparer ma soumission (liste de contrôle)":["Prepare my submission (checklist)","Preparar mi envío (lista de control)"],"Ajouter au comparateur":["Add to the comparison","Añadir al comparador"],
"Ajoutée au comparateur (Outils de soumission).":["Added to the comparison (Submission tools).","Añadida al comparador (Herramientas de envío)."],"Déjà dans le comparateur.":["Already in the comparison.","Ya está en el comparador."],
"Le comparateur est plein (5 revues).":["The comparison is full (5 journals).","El comparador está lleno (5 revistas)."],
"A cessé de paraître":["Ceased publication","Dejó de publicarse"],"N'accepte plus de soumissions":["No longer accepts submissions","Ya no acepta envíos"],
"Contrôle des accès":["Access check","Control del acceso"],"OpenAlex (mise à jour hebdomadaire)":["OpenAlex (weekly update)","OpenAlex (actualización semanal)"],"L'ordre suit le score global, qui mêle la pertinence et le prestige selon le curseur : une revue mieux classée peut passer devant une revue plus pertinente.":["The order follows the overall score, which blends relevance and prestige according to the slider: a better-ranked journal can come before a more relevant one.","El orden sigue la puntuación global, que mezcla pertinencia y prestigio según el control deslizante: una revista mejor clasificada puede pasar por delante de otra más pertinente."],
"Limite basse : elle concerne peut-être un autre format que l'article":["Low limit: it may apply to a format other than the article","Límite bajo: quizá se refiere a otro formato distinto del artículo"],
"Chargement du corpus d'articles (environ 27 Mo, une seule fois par visite)…":["Loading the article corpus (about 27 MB, once per visit)…","Cargando el corpus de artículos (unos 27 MB, una sola vez por visita)…"],
"Lecture du fichier…":["Reading the file…","Leyendo el archivo…"],
"liste officielle Elsevier du 2 déc. 2026":["official Elsevier list of 2 Dec. 2026","lista oficial de Elsevier del 2 dic. 2026"],"listes officielles Wiley du 23 déc. 2026":["official Wiley lists of 23 Dec. 2026","listas oficiales de Wiley del 23 dic. 2026"],
"listes officielles Sage 2026":["official Sage lists 2026","listas oficiales de Sage 2026"],"listes officielles Springer Nature 2026 (avril 2026)":["official Springer Nature lists 2026 (April 2026)","listas oficiales de Springer Nature 2026 (abril de 2026)"],
});
/* Morceaux réutilisés dans la source d'une correction d'accès (champ « av » des revues). */
const I18N_AV = [["exonérations possibles",["waivers available","exenciones posibles"]],["et autres frais",["and other charges","y otras tasas"]],
  ["(même montant que la page de la revue)",["(same amount as the journal's page)","(mismo importe que la página de la revista)"]],
  ["revue en accès ouvert, comme l'indique sa page",["open access journal, as its page states","revista en acceso abierto, como indica su página"]],
  ["page de la revue relue le 25 déc. 2026",["journal's page re-read on 25 Dec. 2026","página de la revista releída el 25 dic. 2026"]],
  ["accès ouvert, frais pris en charge par l'université éditrice pour une partie des articles",["open access, charges covered by the publishing university for part of the articles","acceso abierto, tasas cubiertas por la universidad editora para parte de los artículos"]],
  ["libre accès optionnel",["optional open access","acceso abierto opcional"]],["(25 déc. 2026)",["(25 Dec. 2026)","(25 dic. 2026)"]],[" : ",[": ",": "]]];
const trSub = (x, L) => { const save = LANG; LANG = L + 1; const r = trOne(x); LANG = save; return r; };
const NUM = "[\\d\\s\\u202f\\u00a0]+";
I18N_PATTERNS.unshift(
  [/^Recoupé : (.*) \(vérifié le (.+)\)$/, (m,L)=>{ let x = m[1]; for (const [f,t] of I18N_AV) x = x.split(f).join(t[L]); return [`Cross-checked: ${x} (checked on ${m[2]})`,`Contrastado: ${x} (verificado el ${m[2]})`][L]; }],
  [/^DOAJ et OpenAlex, (.+) \((\d+) revues corrigées\)$/, (m,L)=>[`DOAJ and OpenAlex, ${m[1]} (${m[2]} journals corrected)`,`DOAJ y OpenAlex, ${m[1]} (${m[2]} revistas corregidas)`][L]],
  [new RegExp(`^(${NUM}) (journal|journaux)$`), (m,L)=>[`${m[1]} ${m[2]==="journal"?"journal":"journals"}`,`${m[1]} ${m[2]==="journal"?"revista":"revistas"}`][L]],
  [new RegExp(`^(${NUM}) (revue|revues)$`), (m,L)=>[`${m[1]} ${m[2]==="revue"?"journal":"journals"}`,`${m[1]} ${m[2]==="revue"?"revista":"revistas"}`][L]],
  [new RegExp(`^(${NUM}) (appel ouvert|appels ouverts)$`), (m,L)=>[`${m[1]} open ${/^appel /.test(m[2])?"call":"calls"}`,`${m[1]} ${/^appel /.test(m[2])?"convocatoria abierta":"convocatorias abiertas"}`][L]],
  [new RegExp(`^(${NUM}) (journal suivi|journaux suivis)\\. Les notes s'ouvrent dans chaque fiche\\.$`), (m,L)=>[`${m[1]} ${/^journal /.test(m[2])?"journal":"journals"} followed. Notes open in each card.`,`${m[1]} ${/^journal /.test(m[2])?"revista seguida":"revistas seguidas"}. Las notas se abren en cada ficha.`][L]],
  [new RegExp(`^Délai de 1re décision connu pour (\\d+) revues et taux d'acceptation pour (\\d+) revues sur (${NUM}), presque toutes chez Taylor & Francis\\.$`), (m,L)=>[`Time to 1st decision known for ${m[1]} journals and acceptance rate for ${m[2]} journals out of ${m[3]}, nearly all at Taylor & Francis.`,`Plazo de 1.ª decisión conocido para ${m[1]} revistas y tasa de aceptación para ${m[2]} revistas de ${m[3]}, casi todas de Taylor & Francis.`][L]],
  [/^Cette revue ne publie pas ses délais ni son taux d'acceptation sur sa page\. Ces chiffres sont connus pour (\d+) revues seulement, presque toutes chez Taylor & Francis\.$/, (m,L)=>[`This journal does not publish its turnaround or its acceptance rate on its page. These figures are known for ${m[1]} journals only, nearly all at Taylor & Francis.`,`Esta revista no publica sus plazos ni su tasa de aceptación en su página. Estas cifras solo se conocen para ${m[1]} revistas, casi todas de Taylor & Francis.`][L]],
  [/^Deux montants d'APC différents : (\d+) USD dans les bases, (\d+) USD sur la page de la revue\.$/, (m,L)=>[`Two different APC amounts: USD ${m[1]} in the databases, USD ${m[2]} on the journal's page.`,`Dos importes de APC distintos: ${m[1]} USD en las bases, ${m[2]} USD en la página de la revista.`][L]],
  [/^Ces consignes viennent d'une page commune à (\d+) revues du même éditeur, pas d'une page propre à cette revue\.$/, (m,L)=>[`These guidelines come from a page shared by ${m[1]} journals of the same publisher, not from a page specific to this journal.`,`Estas normas proceden de una página común a ${m[1]} revistas de la misma editorial, no de una página propia de esta revista.`][L]],
  [/^Relevé du (.+)$/, (m,L)=>[`Recorded on ${m[1]}`,`Recogido el ${m[1]}`][L]],
  [new RegExp(`^(${NUM}) mots max\\.$`), (m,L)=>[`${m[1]} words max.`,`${m[1]} palabras máx.`][L]],
  [/^1re décision ~(\d+) j \(tri éditorial rapide\)$/, (m,L)=>[`1st decision ~${m[1]} d (fast editorial screening)`,`1.ª decisión ~${m[1]} d (cribado editorial rápido)`][L]],
  [/^(\d+) % acceptés$/, (m,L)=>[`${m[1]}% accepted`,`${m[1]} % aceptados`][L]],
  [/^(\d+) j$/, (m,L)=>`${m[1]} d`],
  [/^(\d+) jours$/, (m,L)=>[`${m[1]} days`,`${m[1]} días`][L]],
  [/^\(≈ ([\d.,]+) mois, hors temps de révision\)\.$/, (m,L)=>[`(≈ ${m[1]} months, excluding revision time).`,`(≈ ${m[1]} meses, sin contar el tiempo de revisión).`][L]],
  [/^Sans taux ou délai publié, comptées comme 0 % et 0 jour : (.*)\.$/, (m,L)=>[`No published rate or time, counted as 0% and 0 days: ${m[1]}.`,`Sin tasa o plazo publicado, contadas como 0 % y 0 días: ${m[1]}.`][L]],
  [/^(À faire|À changer) : (.*)$/, (m,L)=>[(m[1]==="À faire"?"To do: ":"To change: "),(m[1]==="À faire"?"Por hacer: ":"Por cambiar: ")][L] + m[2].split(" ; ").map(x=>trSub(x,L)).join("; ")],
  [new RegExp(`^couper (${NUM}) mots \\(limite (${NUM})\\)$`), (m,L)=>[`cut ${m[1]} words (limit ${m[2]})`,`recortar ${m[1]} palabras (límite ${m[2]})`][L]],
  [new RegExp(`^couper jusqu'à (${NUM}) mots$`), (m,L)=>[`cut up to ${m[1]} words`,`recortar hasta ${m[1]} palabras`][L]],
  [/^résumé à (\d+) mots(?: \(−(\d+)\))?$/, (m,L)=>[`abstract down to ${m[1]} words${m[2]?` (−${m[2]})`:""}`,`resumen de ${m[1]} palabras${m[2]?` (−${m[2]})`:""}`][L]],
  [/^(\d+)(?:–(\d+))? mots-clés$/, (m,L)=>[`${m[1]}${m[2]?"–"+m[2]:""} keywords`,`${m[1]}${m[2]?"–"+m[2]:""} palabras clave`][L]],
  [/^(passer en|références en) (.+)$/, (m,L)=>[`switch references to ${trSub(m[2],L)}`,`pasar las referencias a ${trSub(m[2],L)}`][L]],
  [new RegExp(`^Longueur : (${NUM}) (mots|pages) au maximum$`), (m,L)=>[`Length: ${m[1]} ${m[2]==="mots"?"words":"pages"} at most`,`Extensión: ${m[1]} ${m[2]==="mots"?"palabras":"páginas"} como máximo`][L]],
  [/^Résumé : (\d+) mots au maximum(, structuré)?$/, (m,L)=>[`Abstract: ${m[1]} words at most${m[2]?", structured":""}`,`Resumen: ${m[1]} palabras como máximo${m[2]?", estructurado":""}`][L]],
  [/^(Mots-clés|Références|Anglais|Données|Dépôt|Frais de soumission) : (.+)$/, (m,L)=>({"Mots-clés":["Keywords","Palabras clave"],"Références":["References","Referencias"],"Anglais":["English","Inglés"],"Données":["Data","Datos"],"Dépôt":["Submit via","Envío por"],"Frais de soumission":["Submission fee","Tasa de envío"]})[m[1]][L] + ": " + (m[1] === "Frais de soumission" && m[2] === "aucun" && L === 1 ? "ninguna" : trSub(m[2],L))],
  [/^Anonymiser le manuscrit \(évaluation (.+)\)$/, (m,L)=>[`Anonymise the manuscript (${trSub(m[1],L)} review)`,`Anonimizar el manuscrito (evaluación ${trSub(m[1],L)})`][L]],
  [/^(Lettre d'accompagnement|Suggestion d'évaluateurs|ORCID) \((.+)\)$/, (m,L)=>({"Lettre d'accompagnement":["Cover letter","Carta de presentación"],"Suggestion d'évaluateurs":["Suggested reviewers","Sugerencia de evaluadores"],"ORCID":["ORCID","ORCID"]})[m[1]][L] + ` (${trSub(m[2],L)})`],
);

/* ---------- Corrections après tests (décembre 2026) ---------- */
Object.assign(I18N_DICT, {
"Classements":["Rankings","Clasificaciones"],
"Aller aux résultats":["Skip to results","Ir a los resultados"],
"Les revues en accès ouvert dont l'APC est inconnu sont écartées.":["Open-access journals whose APC is unknown are excluded.","Se excluyen las revistas de acceso abierto cuyo APC se desconoce."],
"Aucun résultat : la recherche porte sur les titres en caractères latins, les ISSN et les éditeurs.":["No results: the search covers titles in Latin characters, ISSNs and publishers.","Sin resultados: la búsqueda abarca los títulos en caracteres latinos, los ISSN y las editoriales."],
"Collez le résumé de votre article : il suffit, le titre et les mots-clés sont facultatifs.":["Paste your article's abstract: that is enough, the title and keywords are optional.","Pegue el resumen de su artículo: basta con eso, el título y las palabras clave son opcionales."],
"Montant repris de « Frais de soumission » plus haut (source citée sous la fiche) : la page des consignes ne le précise pas":["Amount taken from “Submission fee” above (source cited below the card): the guidelines page does not state it","Importe tomado de «Tasa de envío» más arriba (fuente citada bajo la ficha): la página de normas no lo indica"],
"Score global":["Overall score","Puntuación global"],"Prestige":["Prestige","Prestigio"],
"Le tableau est trié par score global (sur 100), qui mêle la pertinence et le prestige selon le curseur : une revue mieux classée peut passer devant une revue plus pertinente. La pertinence (sur 100) mesure la proximité lexicale avec votre texte ; elle n'est pas rapportée à la 1re revue.":["The table is sorted by overall score (out of 100), which blends relevance and prestige according to the slider: a better-ranked journal can come ahead of a more relevant one. Relevance (out of 100) measures lexical closeness to your text; it is not relative to the first journal.","La tabla está ordenada por puntuación global (sobre 100), que combina pertinencia y prestigio según el cursor: una revista mejor clasificada puede quedar por delante de otra más pertinente. La pertinencia (sobre 100) mide la proximidad léxica con su texto; no se calcula respecto a la primera revista."],
"Recherche de Claude en cours…":["Looking for Claude…","Buscando a Claude…"],"Claude compare les revues…":["Claude is comparing the journals…","Claude está comparando las revistas…"],
});
I18N_PATTERNS.push(
  [/^score global (\d+)\/100$/, (m,L)=>[`overall score ${m[1]}/100`,`puntuación global ${m[1]}/100`][L]],
  [/^pertinence (\d+)\/100$/, (m,L)=>[`relevance ${m[1]}/100`,`pertinencia ${m[1]}/100`][L]],
);
/* Nombres selon la langue (texte déjà traduit). La page écrit les nombres à la française : virgule décimale,
   espace fine insécable (U+202F) entre les milliers, « 18 % ».
   - anglais : 3 178 → 3,178 ; 0,74 → 0.74 ; 18 % → 18% ; 4 650 $ → $4,650 ;
   - espagnol : comme le français (4 170 USD à espace normale → espace fine ; 59% → 59 % ; 10000 → 10 000).
   Ne touche pas aux ISSN (0001-4273), aux années (2019, 2022), aux plages d'années ni aux DOI (précédés de « . » ou « / »).
   num = vrai si le texte est un nombre écrit par la page (classe .num) : toute virgule décimale y est convertie. */
const BIG = /(^|[\s(≈~])(\d{5,})(?![\d\-\/.,])/g;
const group = (n, sep) => n.replace(/\B(?=(\d{3})+(?!\d))/g, sep);
const numFix = (v, num) => {
  if (!LANG || typeof v !== "string" || !/\d/.test(v)) return v;
  if (LANG === 1) {
    if (num) v = v.replace(/(\d),(\d)/g, "$1.$2");
    else v = v.replace(/(\d),(\d{1,2})(?!\d)/g, "$1.$2");
    return v
      .replace(/(\d)[ \u202f\u00a0](?=\d{3}(?!\d))/g, "$1,")
      .replace(BIG, (m, a, n) => a + group(n, ","))
      .replace(/(\d)[ \u00a0\u202f]%/g, "$1%")
      .replace(/(\d[\d,.]*)[ \u00a0\u202f]\$(?![\w{])/g, "$$$1");
  }
  return v
    .replace(/(\d)[ \u00a0](?=\d{3}(?!\d))/g, "$1\u202f")
    .replace(BIG, (m, a, n) => a + group(n, "\u202f"))
    .replace(/(\d) ?%/g, "$1\u00a0%");
};
function trNode(n){
  if (n.nodeType === 3){
    const p = n.parentElement; if (!p || p.closest("script,style,textarea,.noi18n")) return;
    let orig = I18N_ORIG.get(n);
    if (orig === undefined || (n.nodeValue !== orig && n.nodeValue !== n.__tr)) { orig = n.nodeValue; I18N_ORIG.set(n, orig); }
    /* « aucun » dans une colonne de frais (data-fem) : accord féminin en espagnol (tasa → ninguna) */
    const t = (LANG === 2 && orig.trim() === "aucun" && p.closest("[data-fem]")) ? orig.replace("aucun", "ninguna") : trOne(orig);
    const v = numFix(t, !!p.closest(".num")); n.__tr = v; if (n.nodeValue !== v) n.nodeValue = v;
  } else if (n.nodeType === 1){
    if (n.matches && n.matches("script,style,.noi18n")) return;
    for (const a of ["placeholder","aria-label","title"]){
      if (!n.hasAttribute || !n.hasAttribute(a)) continue;
      const key = "data-o-"+a; if (!n.hasAttribute(key) || n.getAttribute(a) !== n.__tra?.[a]) n.setAttribute(key, n.getAttribute(a));
      const v = numFix(trOne(n.getAttribute(key)), false); n.__tra = Object.assign(n.__tra||{}, {[a]: v}); if (n.getAttribute(a) !== v) n.setAttribute(a, v);
    }
    for (const c of n.childNodes) trNode(c);
  }
}
function applyLang(l){
  l = +l; if (![0,1,2].includes(l)) l = 0;   /* langue hors bornes (7, -1, texte) : français */
  LANG = l; document.documentElement.lang = ["fr","en","es"][l];
  document.querySelectorAll("[data-lang]").forEach(e => e.hidden = e.dataset.lang !== ["fr","en","es"][l]);
  trNode(document.body);
  try { localStorage.setItem("aj-lang", String(l)); } catch(e){}
  window.dispatchEvent(new Event("langchange"));
}

/* ---------- Corrections après la 2e série de tests (décembre 2026) ---------- */
Object.assign(I18N_DICT, {
"Poids du prestige dans le score :":["Weight of prestige in the score:","Peso del prestigio en la puntuación:"],
"pertinence faible":["low relevance","pertinencia baja"],
"Articles proches publiés dans la revue :":["Similar articles published in the journal:","Artículos similares publicados en la revista:"],
"Le tableau est trié par score global (sur 100) : la pertinence et le prestige affichés, pondérés selon le curseur ; à 0 % de prestige, le score global est égal à la pertinence. Une revue mieux classée peut donc passer devant une revue plus pertinente. La pertinence (sur 100) mesure la proximité lexicale avec votre texte ; elle n'est pas rapportée à la 1re revue.":["The table is sorted by overall score (out of 100): the relevance and prestige shown, weighted by the slider; at 0% prestige, the overall score equals relevance. A better-ranked journal can therefore come ahead of a more relevant one. Relevance (out of 100) measures lexical closeness to your text; it is not relative to the first journal.","La tabla está ordenada por puntuación global (sobre 100): la pertinencia y el prestigio mostrados, ponderados según el cursor; con un 0 % de prestigio, la puntuación global es igual a la pertinencia. Por eso una revista mejor clasificada puede quedar por delante de otra más pertinente. La pertinencia (sobre 100) mide la proximidad léxica con su texto; no se calcula respecto a la primera revista."],
"« Pertinence faible » : moins de 40/100, la revue n'est proposée que faute de mieux ; vérifiez ses aims & scope.":["“Low relevance”: below 40/100, the journal is suggested only for lack of a better match; check its aims & scope.","«Pertinencia baja»: por debajo de 40/100, la revista solo se propone a falta de algo mejor; verifique sus objetivos y alcance (aims & scope)."],
"Aucun article assez proche du vôtre dans le corpus.":["No article in the corpus is close enough to yours.","Ningún artículo del corpus es lo bastante cercano al suyo."],
"Chargement du corpus d'articles (environ 27 Mo, gardé ensuite dans votre navigateur)…":["Loading the article corpus (about 27 MB, then kept in your browser)…","Cargando el corpus de artículos (unos 27 MB, que luego se guarda en su navegador)…"],
"sans frais de soumission":["no submission fee","sin tasa de envío"],
"sans highlights obligatoires":["no mandatory highlights","sin aspectos destacados (highlights) obligatorios"],
"Fichier trop volumineux (5 Mo au plus) : enregistrez seulement la feuille du classement, ou un CSV.":["File too large (5 MB at most): save only the ranking sheet, or a CSV.","Archivo demasiado grande (5 MB como máximo): guarde solo la hoja de la clasificación, o un CSV."],
"Comparaison de revues · Atlas Journaux":["Journal comparison · Atlas Journaux","Comparación de revistas · Atlas Journaux"],
"Imprimé le":["Printed on","Impreso el"],
"données indicatives : vérifiez sur le site officiel de chaque revue.":["indicative data: check on each journal's official site.","datos indicativos: verifique en el sitio oficial de cada revista."],
"Cette page a besoin de JavaScript pour filtrer les revues et chercher à partir d'un résumé.":["This page needs JavaScript to filter journals and search from an abstract.","Esta página necesita JavaScript para filtrar las revistas y buscar a partir de un resumen."],
"Consulter l'index statique des revues":["Browse the static journal index","Consultar el índice estático de revistas"],
"Défiler le menu":["Scroll the menu","Desplazar el menú"],
});
Object.assign(I18N_DICT, {
"rejets sans évaluation inclus":["desk rejections included","rechazos sin evaluación incluidos"],
"à vérifier":["to be checked","por verificar"],
});
I18N_PATTERNS.push(
  [new RegExp(`^1re décision en (${NUM}) j : moyenne publiée qui inclut les rejets sans évaluation \\(desk reject\\)$`), (m,L)=>[`1st decision in ${m[1]} d: published average that includes desk rejections`,`1.ª decisión en ${m[1]} d: media publicada que incluye los rechazos sin evaluación (desk reject)`][L]],
  [new RegExp(`^délai (soumission → acceptation|soumission → 1re décision|acceptation → en ligne) de (${NUM}) j : (.+)$`), (m,L)=>{ const k={"soumission → acceptation":["submission → acceptance time","plazo envío → aceptación"],"soumission → 1re décision":["submission → 1st decision time","plazo envío → 1.ª decisión"],"acceptation → en ligne":["acceptance → online time","plazo aceptación → en línea"]}[m[1]][L]; const r=trSub(m[3],L); return `${k} ${L?"de":"of"} ${m[2]} d: ${r}`; }],
  [new RegExp(`^≤ (${NUM}) mots$`), (m,L)=>[`≤ ${m[1]} words`,`≤ ${m[1]} palabras`][L]],
);
/* Frais par moment de paiement (rubrique de la fiche et filtre « Aucun frais obligatoire connu ») */
Object.assign(I18N_DICT, {
"Frais : quand et combien":["Fees: when and how much","Tasas: cuándo y cuánto"],
"À la soumission":["At submission","En el envío"],
"Après acceptation (obligatoire)":["After acceptance (mandatory)","Tras la aceptación (obligatorias)"],
"Optionnels (accès ouvert, couleur…)":["Optional (open access, colour…)","Opcionales (acceso abierto, color…)"],
"APC obligatoire (revue en accès ouvert)":["Mandatory APC (open-access journal)","APC obligatorio (revista de acceso abierto)"],
"Non mentionné sur la page":["Not mentioned on the page","No mencionado en la página"],
"Relevé le":["Checked on","Consultado el"],
"Frais après acceptation : non vérifiés":["Fees after acceptance: not checked","Tasas tras la aceptación: no verificadas"],
"La page de la revue indique qu'il n'y a ni frais de soumission ni frais de publication obligatoires.":["The journal's page states that there is no submission fee and no mandatory publication fee.","La página de la revista indica que no hay tasa de envío ni tasa de publicación obligatoria."],
"Diamant : accès ouvert sans frais pour les auteurs et les lecteurs (voir le Mode d’emploi)":["Diamond: open access with no fees for authors or readers (see the User guide)","Diamante: acceso abierto sin tasas para autores ni lectores (ver la Guía de uso)"],
"💎 Accès ouvert sans frais":["💎 Fee-free open access","💎 Acceso abierto sin tasas"],
"Rédaction en chef :":["Editors-in-chief:","Dirección editorial:"],
"Classement CAS :":["CAS ranking:","Clasificación CAS:"],
"Vues du texte intégral (2024) :":["Full-text views (2024):","Vistas del texto completo (2024):"],
"Consignes aux auteurs":["Author guidelines","Normas para autores"],
"Selon Wiley":["According to Wiley","Según Wiley"],
"1re décision :":["1st decision:","1.ª decisión:"],
"Taux d'acceptation :":["Acceptance rate:","Tasa de aceptación:"],
"APC :":["APC:","APC:"],
"Source :":["Source:","Fuente:"],
"Frais seulement après acceptation (rien à la soumission)":["Fees only after acceptance (nothing at submission)","Tasas solo después de la aceptación (nada en el envío)"],
"Aucun frais obligatoire connu (ni avant ni après acceptation)":["No known mandatory fee (neither before nor after acceptance)","Ninguna tasa obligatoria conocida (ni antes ni después de la aceptación)"],
"aucun frais obligatoire connu":["no known mandatory fee","ninguna tasa obligatoria conocida"],
});
I18N_PATTERNS.push(
  [new RegExp(`^Aucun frais obligatoire connu : frais vérifiés \\(avant et après acceptation\\) pour (${NUM}) revues sur (${NUM}), dont (${NUM}) sans frais obligatoire\\. Les revues non vérifiées sont écartées par ce filtre\\.$`),
   (m,L)=>[`No known mandatory fee: fees checked (before and after acceptance) for ${m[1].trim()} journals out of ${m[2].trim()}, of which ${m[3].trim()} have no mandatory fee. Unchecked journals are excluded by this filter.`,
           `Ninguna tasa obligatoria conocida: tasas verificadas (antes y después de la aceptación) para ${m[1].trim()} revistas de ${m[2].trim()}, de las cuales ${m[3].trim()} sin tasa obligatoria. Las revistas no verificadas quedan excluidas por este filtro.`][L]],
);
const I18N_OBS = new MutationObserver(ms => { if (!LANG) { for (const m of ms) for (const n of m.addedNodes) if (n.nodeType===3) I18N_ORIG.set(n, n.nodeValue); return; } for (const m of ms){ if (m.type === "characterData") trNode(m.target); else m.addedNodes.forEach(trNode); } });
I18N_OBS.observe(document.body, { childList:true, subtree:true, characterData:true });

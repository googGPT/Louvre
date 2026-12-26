# Relevé des frais par moment de paiement (Atlas Journaux)

Pour chaque revue du lot (champ `page` = page des consignes ou page de la revue), déterminer TOUS les frais facturés aux auteurs et LE MOMENT où ils sont dus :

- `soumission` : frais payés à la soumission (ou à l'entrée en évaluation), montant + devise.
- `apres_acceptation_obligatoire` : frais OBLIGATOIRES dus après acceptation, même sans accès ouvert : « publication fee », « article handling fee », « page charges », frais par page au-delà d'une limite, frais de mise en page, etc. Montant + règle (ex. « 50 USD par page au-delà de 25 pages »).
- `optionnels` : frais seulement si l'auteur le choisit : APC d'accès ouvert dans une revue hybride, figures en couleur à l'impression, etc.
- `apc_obligatoire` : APC dû pour toute publication (revue tout en accès ouvert).
- `aucun_frais_obligatoire` : true si la page dit explicitement qu'il n'y a ni frais de soumission ni frais de publication obligatoires.
- `citation` : la ou les phrases exactes de la page qui justifient (≤ 40 mots chacune), `source` = URL lue, `lu_le` = date du jour.
- `statut` : "lu" (page lue), "bloque" (anti-robot, 403, 503 : ne JAMAIS contourner, ne pas réessayer en boucle), "introuvable".

Méthode : WebFetch de `page` (si la page est la page d'accueil, cherche la page « Instructions for authors / Guide for authors / Submission guidelines » de la revue via WebFetch/WebSearch). Une seule source fiable par revue suffit ; n'invente RIEN : si la page ne dit rien d'un type de frais, laisse le champ à null. Les règles générales d'un éditeur (ex. page « fees » de l'éditeur) ne s'appliquent à une revue que si la page de la revue y renvoie. Pas d'email dans les requêtes. Rythme raisonnable (pas plus d'une requête par seconde vers un même site).

Sortie : `res_<lot>.json` dans /home/claude/tests/frais/ : liste d'objets {i, journal, statut, soumission, apres_acceptation_obligatoire, optionnels, apc_obligatoire, aucun_frais_obligatoire, citation, source, lu_le}. Écris le fichier au fur et à mesure (toutes les 20 revues) pour ne rien perdre. Ne modifie aucun autre fichier, aucun commit.

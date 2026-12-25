# Compléter des fiches existantes — consignes pour un lot

Chaque revue du lot a déjà une fiche et une page officielle connue (`page`) ; il manque certains champs
(`champs_manquants`). But : relire CETTE page et trouver UNIQUEMENT les champs manquants.

## Méthode
1. 1 WebFetch de `page` (au plus 1 WebFetch de plus si la page renvoie clairement vers un guide détaillé
   de la même revue, ex. PDF « instructions for authors »). Pas de WebSearch sauf si la page est morte.
2. Prompt du type : « Extract tersely, only if explicitly stated for full research articles: word limit,
   abstract max words, peer review type, reference style, submission system ». Ne rien déduire.
3. Si un site refuse ou montre un contrôle anti-robot : passer (ne jamais contourner).
4. Ne jamais copier de phrase ; seulement les valeurs autorisées ci-dessous.

## Format de sortie
Écrire au fur et à mesure (toutes les 10 revues) `res_<lot>.json` dans ce dossier :
{ "<id>": { <seulement les champs trouvés parmi champs_manquants> } }. Une revue sans nouveau champ : absente.

Champs et valeurs AUTORISÉS (copier exactement ces chaînes françaises) :
- "mots_max": entier (limite des articles complets, pas des notes/commentaires)
- "pages_max": entier
- "resume_mots": entier
- "resume_structure": "obligatoire" | "mentionné"
- "mots_cles": "jusqu'à N" | "N-M" | "N" (N entier)
- "codes_jel": "demandés ou mentionnés"
- "highlights": "obligatoire" | "optionnel" | "mentionné"
- "resume_graphique": "obligatoire" | "optionnel" | "mentionné"
- "references": "APA" | "Harvard" | "Chicago" | "Vancouver" | "IEEE" | "style libre à la soumission" | "auteur-date (règles de la revue)"
- "evaluation": "double anonyme" | "simple anonyme" | "triple anonyme" | "ouverte" | "double anonyme sur option"
- "frais_soumission": "aucun (indiqué par la revue)" | "N USD" | "N EUR" | "N GBP" | "N USD, non remboursables" | "oui (montant à vérifier)"
- "apc": "N USD" | "N EUR" | "N GBP" (montant officiel seulement)
- "modele_acces": "libre accès complet" | "hybride (libre accès optionnel)" | "abonnement"
- "systeme_soumission": "ScholarOne" | "Editorial Manager" | "Editorial Express" | "Research Exchange" | "Wiley Authors" | "par courriel" | "OJS (site de la revue)"
- "lettre_accompagnement": "obligatoire" | "mentionnée"
- "suggestion_evaluateurs": "obligatoire" | "possible" | "mentionnée"
- "page_titre_separee": "oui"
- "orcid": "obligatoire" | "mentionné"
- "credit": "déclaration CRediT"
- "donnees": "déclaration de disponibilité" | "politique de données"
- "ia": "déclaration d'usage de l'IA générative"
- "preprints": "politique mentionnée"
- "anglais": "britannique" | "américain" | "britannique ou américain (cohérent)"
- "latex": "modèle ou consignes LaTeX"
- "frais_couleur_ou_pages": "mentionnés"
- "appels_a_contributions": "mentionnés"
- "page": URL exacte de la page officielle utilisée (obligatoire)
- "verifie_le": "2026-12-24" (obligatoire)

Exemple :
{"1234": {"mots_max": 8000, "resume_mots": 150, "mots_cles": "jusqu'à 6", "references": "APA",
 "evaluation": "double anonyme", "frais_soumission": "aucun (indiqué par la revue)",
 "systeme_soumission": "ScholarOne", "page": "https://...", "verifie_le": "2026-12-24"}}

À la fin, répondre en une ligne : nombre de revues traitées / nombre de fiches écrites.

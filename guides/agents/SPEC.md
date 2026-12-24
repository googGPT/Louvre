# Fiches « guide aux auteurs » — consignes pour un lot

But : pour chaque revue du lot, trouver la page OFFICIELLE des consignes aux auteurs
(site de l'éditeur ou de la revue) et en tirer des faits courts. Ne rien copier mot à mot,
ne rien inventer : un champ inconnu est simplement absent.

## Méthode
1. Pour chaque revue : WebSearch « <titre> author guidelines » (ou « submission guidelines »,
   « instructions for authors »), puis WebFetch de la page officielle avec un prompt du type :
   « Extract tersely: word limit for full articles, page limit, abstract max words, structured abstract?,
   keywords count, JEL codes?, highlights?, graphical abstract?, reference style, peer review type,
   submission fee (exact amount and currency), APC (exact amount), access model, submission system,
   cover letter, suggested reviewers, separate title page, ORCID, CRediT, data statement/policy,
   AI policy, preprints, British/American English, LaTeX template, colour/page charges. »
2. Vérifier que la page concerne bien CETTE revue (titre). Sites interdits : n'utiliser que
   WebSearch/WebFetch (pas de navigateur). Si un site refuse ou montre un contrôle anti-robot,
   passer à la revue suivante (ne jamais contourner).
3. Maximum 2 WebFetch par revue. Si rien de fiable : sauter la revue.
4. Revues de droit (law review), revues disparues ou introuvables : sauter.

## Format de sortie
Écrire au fur et à mesure (toutes les 5 revues) le fichier `res_<lot>.json` dans ce même dossier :
un objet JSON { "<id>": fiche, ... }. N'y mettre que des revues avec au moins 2 champs sûrs.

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

# Revérification mensuelle des fiches (1er janvier 2027)

Pour chaque revue du lot (`verif_lot_N.json`) : ouvrir la page officielle indiquée (`page`) avec WebFetch
(au plus 2 WebFetch par revue ; une WebSearch permise si la page a déménagé, mais seulement vers le site
officiel de l'éditeur ou de la revue). Si le site refuse, renvoie une erreur 403/429 ou montre un contrôle
anti-robot : ne jamais contourner, noter "bloque" et passer à la suivante. Si un domaine a refusé deux fois,
ne plus l'essayer pour le reste du lot (marquer ses revues "bloque").

Comparer avec les valeurs actuelles du lot et relever, si la page les donne :
- "frais_soumission" : "aucun (indiqué par la revue)" | "N USD" | "N EUR" | "N GBP" | "N USD, non remboursables" | "oui (montant à vérifier)"
- "apc" : "N USD" | "N EUR" | "N GBP" (montant officiel)
- "mots_max" : entier (articles complets)
- "evaluation" : "double anonyme" | "simple anonyme" | "triple anonyme" | "ouverte" | "double anonyme sur option"
- "statut_revue" : seulement si la page dit clairement que la revue a cessé de paraître, n'accepte plus de
  soumissions, ou a changé de titre. Valeurs : "a cessé de paraître (selon la page de l'éditeur)" |
  "n'accepte plus de soumissions sous ce titre (selon la page de l'éditeur)" |
  "nouveau titre : <titre> (selon la page de l'éditeur)"
- "page" : nouvelle URL officielle si la page a déménagé.

Ne rien inventer ; n'indiquer un champ que si la page l'énonce. Un champ absent de la page = ne pas le mettre.

Sortie : écrire `res_verif_N.json` dans ce dossier (mettre à jour toutes les 5 revues) :
{ "<id>": {"etat": "lu" | "bloque" | "introuvable", "frais_soumission": ..., "apc": ..., "mots_max": ...,
  "evaluation": ..., "statut_revue": ..., "page": ..., "note": "très court, facultatif"} }
"etat":"lu" signifie que la page officielle a été lue et concerne bien cette revue.
Fin : une ligne « lues : N / bloquées : M / changements : K ».

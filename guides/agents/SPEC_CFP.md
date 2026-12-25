# Appels à contributions ouverts — consignes pour un lot
But : pour chaque revue du lot, trouver les appels à contributions (numéros spéciaux, « call for papers ») ENCORE OUVERTS au 25/12/2026, sur le site OFFICIEL de l'éditeur ou de la revue.
Méthode : 1 WebSearch « <titre> call for papers special issue 2027 » ; au plus 2 WebFetch (page « special issues » / « call for papers » de la revue chez l'éditeur). Uniquement WebSearch/WebFetch ; jamais de contournement d'anti-robot (passer la revue).
Garder seulement les appels dont la date limite de soumission est postérieure au 25/12/2026 et qui viennent d'une page officielle (éditeur, revue, société savante). Pas de sites agrégateurs douteux.
Ne rien copier mot à mot sauf le titre exact du numéro spécial.
Sortie : écrire `res_<lot>.json` dans ce dossier, au fur et à mesure : { "<id>": [ {"titre": "titre du numéro spécial", "date_limite": "AAAA-MM-JJ", "url": "page officielle de l'appel"} ] }. Revue sans appel ouvert trouvé : absente.
Fin : une ligne « traitées : N / revues avec appels : M / appels : K ».

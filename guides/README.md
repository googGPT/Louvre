# Fiches « guide aux auteurs »

- `site/data/guides.json` : une fiche courte par revue (faits seulement : longueurs, résumé, mots-clés, références, évaluation, frais, APC, données, IA, délais…), avec le lien vers le guide officiel et la date de relevé.
- `brut/` : phrases repérées dans chaque guide par `extracteur_page.js` (exécuté dans Chrome sur le site de chaque éditeur).
- `normalise.py brut/atlas_guides_X.json` : transforme ces phrases en fiches.
- Relevé du 24 décembre 2026 : revues FNEGE 1*, 1 et 2 (Wiley, Sage, Taylor & Francis, Springer, Oxford, Elsevier en partie). Une case absente = « non trouvé », pas « non exigé ».
- Ces fiches ne sont pas régénérées par `update.sh` (les éditeurs bloquent la lecture automatique hors navigateur).

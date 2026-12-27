# Atlas Journaux

Site d'aide au choix d'une revue (classements FNEGE, AJG/ABS, ABDC, FT50, indicateurs SCImago et OpenAlex, frais, recherche par résumé).
Site publié : https://claude.ai/artifact/SkNR9du8en4tkeXEnxmwDE (artefact `d082a59b-f0ff-4056-b9e2-2da7f8f3e60d`, public).


> **IMPORTANT pour la publication (depuis le 25 novembre 2026)** : la recherche par résumé utilise aussi `site/data/corpus-index.txt`.
> À chaque publication, envoyer **index.html, i18n.js, data/journaux.json, data/corpus.json, data/corpus-index.txt ET data/corpus-emb.txt** (les trois ensemble, depuis le 25 déc. 2026)
> (artefact Claude et dépôt googGPT/atlas-journaux). Un corpus-index.txt d'une autre date que corpus.json fausse les résultats.
> Contrôle de qualité après mise à jour : `node validation/rang_vraie_revue.js site/index.html site/data validation/test_100_articles_2026.json`
> doit donner top10 ≥ 85 (91 le 25 déc. 2026 avec le corpus élargi et le modèle appris ; référence honnête, articles tests retirés : 65/100 ; score optimiste car certains articles tests sont dans les données : simple contrôle anti-régression).

## Publication (depuis le 25 décembre 2026)
Fichiers à publier : `index.html`, `outils.js`, `i18n.js`, `data/journaux.json`, `data/guides.json`, `data/appels.json`, `data/corpus.json`, `data/corpus-index.txt`, `data/corpus-emb.txt`.
0. Si un script de `index.html` a changé : `python3 validation/csp.py` (met à jour les empreintes de la CSP).
1. Contrôle de la recherche par résumé : la commande ci-dessus doit donner top10 ≥ 85 (91 le 25 déc. 2026).
2. Contrôle dans un navigateur sans tête : `cd site && python3 -m http.server 8765`, puis `python3 validation/controle_navigateur.py` → « ERRORS: 0 » et aucune phrase française non traduite en anglais ou en espagnol.
3. Dépôt googGPT/atlas-journaux (GitHub Pages) : copier les fichiers, puis `python3 guides/pages_revues.py <clone>` (pages par revue et sitemap), commit, push.
4. Artefact Claude : publier les fichiers modifiés (capacités déclarées : `sample`, `downloads`).

## Sécurité (audit du 25 décembre 2026)
- **Aucun secret dans le site** : la page est statique, tout ce qu'elle contient est lisible par n'importe quel visiteur. Ne jamais y mettre de clé, de jeton ni de mot de passe. Des « variables d'environnement » n'ont de sens que sur un serveur ou dans GitHub Actions (Settings → Secrets and variables → Actions).
- **Politique de sécurité du contenu (CSP)** : la balise `<meta http-equiv="Content-Security-Policy">` de `index.html` liste l'empreinte de chaque script écrit dans la page. **Après toute modification d'un script de `index.html`, lancer `python3 validation/csp.py`** (sinon la page reste vide ; `python3 validation/csp.py --verifie` et le contrôle navigateur le détectent). Pas d'attribut `onclick=` dans le HTML : brancher les événements en JavaScript.
- **Texte venu des données ou de l'utilisateur** : toujours passer par `esc()` avant de l'écrire avec `innerHTML` ; tout lien venu des données passe par `safeUrl()` (http/https seulement) ; tout lien externe porte `rel="noopener noreferrer"`.
- **Classements importés** : `cleanImported()` n'accepte que les colonnes `fn`, `ajg`, `abdc`, `ft`, `custom` et des valeurs courtes.
- **Bibliothèque Excel** : version figée (0.18.5) avec empreinte `integrity` ; pour changer de version, recalculer l'empreinte (`openssl dgst -sha512 -binary fichier | openssl base64 -A`) et mettre à jour `XLSX` dans `validation/csp.py`.
- **Pas de base partagée** dans l'artefact Claude (capacité `db` non déclarée et non demandée) : favoris, notes et imports restent dans le navigateur de chaque lecteur.

Règles de l'interface :
- Tout texte français ajouté dans `index.html` ou `outils.js` doit avoir sa traduction dans `i18n.js` (dictionnaire, ou motif si le texte contient un nombre).
- La page doit fonctionner sans `window.claude` (GitHub Pages). Dans la page Claude, pas de `prompt()`, `print()` ni téléchargement direct : utiliser `saveFile()` et `copyDialog()`.
- « aucun mentionné » (frais de soumission) n'est pas une gratuité : passer par `feeState()`. Une limite de mots sous 2 000 n'est pas utilisée par les filtres : passer par `wmax()`.
- `guides/corrections_acces.json` : corrections d'accès et d'APC recoupées avec DOAJ et OpenAlex, appliquées par `guides/appliquer_corrections.py` (lancé à la fin de `update.sh`).

## Contenu
- `sources/` : fichiers fournis à la main — `fnege.xlsx` (FNEGE 2025), `abs.xlsx` (AJG 2024), `fees.json` (frais de soumission).
- `merge.py` → fusion des classements (+ corrections manuelles d'ISSN dans `MANUAL`).
- `enrich.py` → OpenAlex (éditeur, citations, accès ouvert, APC) ; `SID_OVERRIDE` force le bon rattachement de certaines revues.
- `works.py`, `extra_metrics.py`, `years.py` → articles, pays des auteurs, rétractations, articles par année (OpenAlex).
- `sjr.py` → SJR, quartile, h-index (dépôt GitHub SCImagoJournalRankIndicators).
- `build_data.py` → `site/data/journaux.json`, `site/data/corpus.json` et `site/data/corpus-index.txt` (index Rocchio + BM25).
- `validation/` → échantillons d'articles réels et comparaison des algorithmes (voir son README).
- `site/` → la page publiée (`index.html`, `i18n.js`, `data/`).

## Mise à jour
Deux rythmes :
- **Chaque semaine (automatique, ≈ 2 min)** : `guides/maj_legere.py` rafraîchit les indicateurs OpenAlex (citations, indice h, articles par an, accès ouvert), puis les corrections, le nettoyage et les frais sont rejoués. Lancé par GitHub Actions (dépôt googGPT/atlas-journaux, `.github/workflows/mise-a-jour.yml`), qui ne publie que si `validation/controle_donnees.py --hebdo` et le contrôle du ciblage passent. Ne touche ni aux classements ni au corpus du ciblage.
- **Tous les six mois (complète, plus de 5 h)** : `bash update.sh` (classements, OpenAlex, corpus du ciblage). Les fichiers intermédiaires vont dans `work/`, les sources externes dans `ext/` (non versionnés).

Garde-fous de la mise à jour complète (27 déc. 2026) :
- `guides/ancrage.py` : chaque revue garde son **numéro** (`i`) d'une édition à l'autre (référence : `guides/ancrage.json`). Fiches, appels, corrections, frais et pages `revue/<numéro>-…` sont rangés par numéro : sans cela, une revue ajoutée dans un classement décalerait toutes les suivantes. Le script s'arrête si une revue connue a disparu (décision humaine).
- `guides/apc_officiels.py` : remet les 897 APC relevés dans les listes de prix des éditeurs (`guides/apc_officiels.json`), que la reconstruction depuis OpenAlex effacerait.
- `validation/controle_donnees.py <ancien> site/data` : rapport « avant / après » champ par champ ; à lire après chaque mise à jour complète pour repérer une donnée saisie à la main qui aurait disparu.
- Règle : **ne plus modifier `site/data/journaux.json` à la main** ; toute correction passe par un fichier rejouable (`guides/corrections_acces.json`, `guides/regles_nettoyage.json`, `guides/apc_officiels.json`, `guides/frais_soumission_corrections.json`).

Contrôles après la mise à jour : nombre de revues proche du précédent (±3 %), 889 FNEGE, ~1 821 AJG, ~2 649 ABDC, 50 FT50, aucune valeur NaN.

## Nouvelle édition d'un classement
- FNEGE / AJG : remplacer le fichier dans `sources/` (même structure de colonnes) et relancer `update.sh`. AJG demande un compte sur charteredabs.org : à faire par le propriétaire.
- ABDC : récupéré automatiquement ; si les noms d'onglets changent (`2025 JQL`, `2022 JQL`), adapter `merge.py`.
- FT50 : liste écrite dans `merge.py`.
- Le quartile SJR est recalculé par domaine (ex aequo au rang le plus bas) ; il peut différer de SCImago pour environ 0,2 % des revues.

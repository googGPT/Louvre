# Politique de sécurité du contenu (CSP) de site/index.html.
# Le navigateur n'exécute que : les fichiers du site (i18n.js, outils.js), les scripts écrits dans la page dont l'empreinte
# (sha256) figure dans la balise <meta http-equiv="Content-Security-Policy">, et la bibliothèque Excel (version figée).
# Polices : hébergées sur le site (site/fonts/), d'où font-src 'self' ; plus aucun appel à Google Fonts.
# Un script injecté par un tiers (attribut onerror, balise <script> ajoutée, lien javascript:) est donc refusé.
# À LANCER APRÈS CHAQUE MODIFICATION d'un script écrit dans index.html, sinon la page reste vide :
#   python3 validation/csp.py            (met à jour la balise)
#   python3 validation/csp.py --verifie  (échoue si la balise n'est pas à jour)
import re, sys, hashlib, base64, os
ICI = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(ICI, "../site/index.html")
XLSX = "https://cdnjs.cloudflare.com/ajax/libs/xlsx/0.18.5/xlsx.full.min.js"
def politique(html):
    inl = re.findall(r"<script(?![^>]*\bsrc=)[^>]*>(.*?)</script>", html, flags=re.S)
    h = " ".join("'sha256-" + base64.b64encode(hashlib.sha256(x.encode("utf-8")).digest()).decode() + "'" for x in inl)
    return ("default-src 'none'; script-src 'self' " + h + " " + XLSX + "; style-src 'self' 'unsafe-inline'; "
            "font-src 'self'; img-src 'self' data:; connect-src 'self'; base-uri 'none'; form-action 'none'; object-src 'none'")
html = open(PAGE, encoding="utf-8", newline="").read()
if "\r" in html: sys.exit("index.html contient des fins de ligne Windows (\\r) : les empreintes seraient fausses dans le navigateur.")
balise = '<meta http-equiv="Content-Security-Policy" content="' + politique(html) + '">'
m = re.search(r'<meta http-equiv="Content-Security-Policy" content="[^"]*">', html)
if "--verifie" in sys.argv:
    if not m or m.group(0) != balise: sys.exit("CSP PAS À JOUR : lancer python3 validation/csp.py")
    print("CSP à jour"); sys.exit(0)
if m: html = html.replace(m.group(0), balise)
else: html = html.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n' + balise + '\n<meta name="referrer" content="strict-origin-when-cross-origin">', 1)
open(PAGE, "w", encoding="utf-8", newline="").write(html)
print("CSP écrite :", balise[:200], "…")

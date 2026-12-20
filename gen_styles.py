"""Génère les sept variantes d’accueil et le sélecteur de styles."""
import importlib
import shutil
from pathlib import Path

from build import home_data
from st_lib import NAMES, DEFAULT, E, asset_url, style_href

OUT = Path("styles")
shutil.copytree("styles_src", OUT, dirs_exist_ok=True)
for n in NAMES:
    if n == DEFAULT:
        # L’ancienne URL du prototype reste utilisable dans les liens partagés.
        content = f"""<!doctype html><html lang="fr"><meta charset="utf-8">
<meta http-equiv="refresh" content="0;url={style_href(n)}">
<title>Méteren — {NAMES[n]}</title><a href="{style_href(n)}">Accueil de Méteren</a></html>"""
    else:
        content = importlib.import_module(f"st{n}").render(home_data)
    (OUT / f"style-{n}.html").write_text(content, encoding="utf-8")

DESC = {
    1: "La première proposition, avec un grand menu par rubrique, une photo panoramique et des accès rapides.",
    2: "Sobre et officiel, inspiré du Système de design de l'État : marine, rouge du blason, angles nets. Méga-menu pleine largeur ouvert au clic, recherche visible dans l'en-tête.",
    3: "Chaleureux et local : crème, brique et vert bocage, typographie à empattements. Menu centré à petits menus déroulants, recherche posée sur la photo du village.",
    4: "Esprit journal municipal : grands titres à empattements, filets noirs, mise en page « à la une ». Menu texte et bouton « Tout le site » ouvrant un menu plein écran.",
    5: "Reprend les couleurs du site actuel (vert d'eau, bleu ciel, marine) en version moderne et arrondie. Barre de menu marine avec icônes et panneaux pastel.",
    6: "Grille de tuiles « bento » sur fond grège, accent jaune : tout est visible d'un coup d'œil. En-tête flottant en pilule et méga-menu en carte.",
    7: "Rompt avec l'organisation actuelle : paysage illustré des Monts de Flandre, fil « En bref » défilant, entrée par profil (« Vous êtes… »), agenda en billets, découverte en cartes postales. Une couleur par rubrique.",
    8: "Identité faïence bleu de Flandre sur porcelaine. Recherche en phrase « Bonjour, je cherche… », assiette de Delft qui tourne pour explorer les rubriques, actualités en accordéon, vrai calendrier cliquable et sommaire en tiroir.",
}
cards = ""
for n in [DEFAULT, *(i for i in sorted(NAMES) if i != DEFAULT)]:
    badge = '<strong class="badge">Style par défaut · Site complet</strong>' if n == DEFAULT else ""
    cards += (f'<a class="c" href="{style_href(n)}"><img src="{asset_url(f"thumbs/style-{n}.png")}" alt="">'
              f'<span><b>Style {n} · {E(NAMES[n])}</b>{badge}<em>{E(DESC[n])}</em></span></a>')
total = len(NAMES)
open(f"{OUT}/index.html", "w", encoding="utf-8").write(f"""<!doctype html><html lang="fr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Méteren — {total} styles d'accueil</title>
<style>
body{{margin:0;font:16px/1.5 system-ui,-apple-system,'Segoe UI',sans-serif;background:#f3f3f1;color:#1b1b1b}}
main{{max-width:1240px;margin:0 auto;padding:48px 24px}}
h1{{margin:0 0 6px;font-size:32px}} p.l{{margin:0 0 30px;color:#555}} p.l a{{color:#1f3a68}}
.g{{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(360px,100%),1fr));gap:22px}}
.c{{display:flex;flex-direction:column;background:#fff;border-radius:14px;overflow:hidden;text-decoration:none;color:inherit;box-shadow:0 1px 3px rgba(0,0,0,.08);transition:transform .2s,box-shadow .2s}}
.c:hover{{transform:translateY(-3px);box-shadow:0 14px 34px rgba(0,0,0,.12)}}
.c img{{width:100%;aspect-ratio:16/10;object-fit:cover;object-position:top;border-bottom:1px solid #eee}}
.c span{{padding:16px 18px 20px;display:flex;flex-direction:column;gap:6px}} .c em{{font-style:normal;color:#555;font-size:15px}}
.badge{{align-self:flex-start;padding:3px 10px;background:#e7efe9;color:#254b35;border-radius:999px;font-size:13px}}
</style></head><body><main>
<h1>Méteren — {total} propositions de style</h1>
<p class="l">Le site complet utilise le <a href="{style_href(DEFAULT)}">style {DEFAULT} — {E(NAMES[DEFAULT])}</a>. Les sept autres propositions présentent chacune un accueil et un menu qui mènent aux pages du site complet.</p>
<div class="g">{cards}</div></main></body></html>""")
print("Styles générés", sorted(NAMES))

# Projet de site pour la mairie de Méteren

Prototype statique de refonte du site de la commune de Méteren. Il comprend une proposition complète et sept variantes de page d'accueil et de menu.

## Consulter les propositions

Depuis la racine du dépôt, démarrer un serveur local :

```sh
python3 -m http.server 8000 --bind 127.0.0.1
```

Ouvrir [le site complet](http://localhost:8000/site/index.html) ou [la sélection des styles](http://localhost:8000/styles/index.html). Les élus ont retenu le style 3 « Terroir flamand ». Les autres propositions conservent leur numéro et proposent chacune une page d’accueil et un menu. Leurs liens ouvrent les pages du style 3.

Le prototype est également consultable sur GitHub Pages via [le site complet](https://tanguynicolas.github.io/website-mairie-project/site/index.html) et [la sélection des styles](https://tanguynicolas.github.io/website-mairie-project/styles/index.html).

## Organisation

- `site/` contient les 273 pages du thème 3 et l’index de recherche.
- `styles/` contient le sélecteur, les ressources partagées et les variantes 1, 2 et 4 à 8. L’ancien lien `styles/style-3.html` redirige vers `site/index.html`.
- `build.py` prépare les données communes à partir des captures de `pages/` et génère le site complet. `st3.py` définit l’accueil, l’en-tête et le pied de page. Les styles et interactions des pages intérieures se trouvent dans `assets/`.
- `gen_styles.py` génère les variantes et la sélection à partir des modules `stN.py`, de `st_lib.py` et de `styles_src/`. Ce dernier dossier comprend les ressources communes et la feuille de style de l’accueil Terroir flamand.

## Régénérer les pages

La génération nécessite Python 3.12 ou plus récent et Beautiful Soup :

```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

La commande suivante régénère les variantes, les ressources partagées et la sélection.

```sh
.venv/bin/python gen_styles.py
```

Après modification du thème 3 ou des données de `pages/`, reconstruire l’ensemble.

```sh
.venv/bin/python build.py
.venv/bin/python gen_styles.py
```

**Attention :** `build.py` supprime puis reconstruit le dossier `site/`. Sauvegarder au préalable toute modification manuelle de ce dossier. Servir les deux dossiers `site/` et `styles/` ensemble.

Les contenus correspondent à une capture du site existant et peuvent être datés. Les images et documents municipaux restent principalement hébergés sur les services d'origine ; les polices et la carte utilisent également des services externes. Le formulaire de contact du prototype ouvre la messagerie de l'utilisateur : il n'envoie pas de message depuis un serveur.

# Contexte pour agents IA

> Fichier dupliqué dans `AGENTS.md` (Codex) et `.github/copilot-instructions.md` (GitHub Copilot). Modifier les deux à l'identique.

Tenir à jour ce fichier au fil du projet et des demandes utilisateur, uniquement dans les parties suivantes : "Projet", "Carte rapide du code", "Commandes", "Pièges connus".

## Projet

Prototype **statique** de refonte du site de la commune de Méteren (Nord), actuellement https://www.ville-meteren.fr/fr/. Pas de framework, pas de backend, pas de build JS : HTML/CSS/JS générés par des scripts Python.

- Le **style 3 « Terroir flamand »** est le thème par défaut retenu par les élus. Il couvre tout le site dans `site/` (273 pages).
- Les styles **1, 2 et 4 à 8** conservent leur numéro et proposent un accueil et un menu dans `styles/style-N.html`. Le style 1 « Classique contemporain » reste disponible sous cette forme. Les liens internes des variantes mènent au style 3.
- `styles/style-3.html` redirige vers `site/index.html` pour préserver les liens partagés.
- `styles/index.html` : récapitulatif des styles avec vignettes. Un sélecteur de styles flottant est présent sur toutes les pages (y compris `site/`).

## Attentes du porteur du projet (à respecter)

- Répondre en **français**.
- **Conserver au moins en partie le contenu** du site actuel (le fond) ; la forme, le menu et l'organisation peuvent être réorganisés tant que cela reste logique.
- Ne pas casser le style 1 : c'est la base validée.
- Illustrations (par exemple SVG du style 7) : **fidèles à la réalité** et cohérentes avec la patte graphique existante. Se documenter (photos de référence) avant de dessiner un élément réel.
- Vérifier visuellement (desktop ~1440 px et mobile ~390 px) avant d'annoncer qu'un rendu est créé, corrigé, modifié.

## Règles Git

- Tous les commits doivent utiliser l'adresse personnelle **`***********@outlook.fr`** (auteur et committer). Des hooks locaux non versionnés (`.git/hooks/pre-commit`, `pre-push`) le contrôlent ; ne jamais les contourner (`--no-verify`) ni modifier la config Git globale.
- Messages au format `type(scope): description`, ex. `feat(skip): …`, `fix(skip): …` (types : feat, fix, docs, style, refactor, perf, test, chore, revert, …) (scopes : style 1, style 5, …).
- Commit et push à chaque demande de modification, après avoir vérifié le bon fonctionnement et la non regréssion.

## Carte rapide du code

| Besoin | Où regarder |
|---|---|
| Site complet | `build.py` lit `pages/*.html` et écrit `site/`. Menu dans `NAV`, données communes dans `home_data`, photos des rubriques dans `BANNERS`, rendu par type dans `build_*()`. |
| Style 3 | `st3.py` partage `header()`, `footer()` et `page_site()` entre l’accueil et les pages intérieures. Base dans `styles_src/common.css`, `styles_src/common.js` et `styles_src/style-3.css`. Compléments dans `assets/style.css`, `assets/main.js` copiés vers `site/assets/`. |
| Variantes et sélection | `gen_styles.py` importe `home_data` depuis `build.py` sans réécrire `site/`, copie `styles_src/` vers `styles/`, appelle `stN.render(d)` et génère `styles/index.html`. Descriptions dans `DESC`. |
| Style 1 | `st1.py`, `styles_src/style-1.css`, `styles_src/style-1.js` et `styles_src/selector.css`. |
| Ajouter un style N | Créer `stN.py` (fonction `render(d)`), `styles_src/style-N.css` (+ `.js` éventuel), ajouter le nom dans `NAMES` de `st_lib.py` et la description dans `DESC`, puis une vignette `styles_src/thumbs/style-N.png`. |
| Helpers communs aux variantes | `st_lib.py` : `NAMES`, `DEFAULT`, coordonnées mairie (`ADDR`, `TEL`, `HOURS`…), `page()`, `proto_bar()`, `nav_items()`, `mega_cols()`, `asset_url()` (versionnement par hash SHA-256 contre le cache). |
| Style 7 | `st7.py` (SVG du paysage : moulin animé, antenne `.antenna` avec balises clignotantes, houblonnière `.hop-field`), `styles_src/style-7.css` (`@keyframes beacon-blink`…), `styles_src/style-7.js` (onglets profils, carrousel). |
| Style 8 | `st8.py` (assiette de Delft SVG `.plate-turn` + onglets `[data-dial]`, accordéon `.acc`, calendrier mensuel généré `[data-cal]`/`[data-day]`, sommaire en tiroir `#drawer`), `styles_src/style-8.css`, `styles_src/style-8.js`. |

**Toujours éditer les sources** (`assets/`, `styles_src/`, `*.py`) et régénérer, jamais directement `site/` ou `styles/` (écrasés à la génération).

## Commandes

```sh
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt   # Python ≥ 3.12, beautifulsoup4
.venv/bin/python gen_styles.py                                       # variantes + récap + ressources partagées
.venv/bin/python build.py && .venv/bin/python gen_styles.py          # tout reconstruire
python3 -m http.server 8000 --bind 127.0.0.1                         # servir la RACINE du dépôt
# puis http://localhost:8000/site/index.html ou http://localhost:8000/styles/index.html
```

- ⚠️ `build.py` **supprime puis recrée `site/`** ; relancer `gen_styles.py` ensuite pour synchroniser les ressources versionnées et les variantes.
- Servir la racine (pas `site/` ni `styles/`), sinon les liens croisés `../site/` cassent.
- Pas de suite de tests : valider par régénération, contrôle des liens locaux et vérification visuelle.

## Pièges connus

- **Vignettes du récap** (`styles_src/thumbs/style-N.png`) : captures d'écran faites à la main (navigateur headless), non générées par les scripts. Les refaire après toute modification visible d'un style ou renumérotation, sinon elles ne correspondent plus.
- **Cache navigateur** : les URL de CSS/JS/vignettes passent par `asset_url()` (suffixe `?v=hash`). L'utiliser pour toute nouvelle ressource.
- **Cartes OpenStreetMap (iframe)** : les contraindre dans leur conteneur (`width/height/max-width: 100%`, ratio fixé) ; un bug de carte « géante » a déjà eu lieu sur les styles 5 et 6.
- Images et documents municipaux restent hébergés chez Neopse (`static.neopse.com`) ; polices Google Fonts + Material Symbols ; formulaire de contact = `mailto:` (pas de serveur).
- Le contenu est une capture datée du site d'origine.
- **Captures mobiles** : Chrome headless impose une largeur de fenêtre minimale (~500 px) ; pour un vrai rendu à 390 px, capturer une page hôte contenant une `<iframe>` de 390 px de large.
- **Idempotence** — une seconde génération sans modification des sources doit donner les mêmes fichiers. Le sélecteur est inclus par les gabarits.
- **Actualités** — la rubrique et la liste utilisent toutes deux `actualites.html`. Conserver uniquement la liste à cette adresse, y compris dans l’index de recherche.

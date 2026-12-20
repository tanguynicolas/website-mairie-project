"""Accueil classique conservé pour comparaison."""
from st_lib import *


def header(d):
    items = []
    for item in d["nav"]:
        sid = item["id"]
        cols = mega_cols(item, title_cls="mega-title").replace('class="dd-col"', 'class="mega-col"')
        name = E(item["label"])
        items.append(f'''<li class="nav-item">
  <button class="nav-btn" aria-expanded="false" aria-controls="mega-{sid}">{name}<span class="ms chev" aria-hidden="true">expand_more</span></button>
  <div class="mega" id="mega-{sid}"><div class="mega-inner">
    <a class="mega-intro" href="{item['href']}">{ms(item['icon'])}<strong>{name}</strong><span>{E(item['desc'])}</span><em>Tout voir {ms("arrow_forward")}</em></a>
    {cols}
  </div></div>
</li>''')
    return f'''<a class="skip" href="#contenu">Aller au contenu</a>
<div class="topbar"><div class="wrap">
  <span>{ms("location_on")} Place César Herreman, 59270 Méteren</span>
  <span class="hide-sm">{ms("schedule")} Mairie ouverte du lundi au samedi, 8h30–12h</span>
  <a href="tel:+33328490408">{ms("call")} 03 28 49 04 08</a>
</div></div>
<header class="site-header">
  <div class="wrap header-inner">
    <a class="brand" href="style-1.html"><img src="{d["logo"]}" alt="Logo de Méteren"><span><strong>Méteren</strong><small>Commune des Flandres</small></span></a>
    <nav class="main-nav" aria-label="Navigation principale"><ul>{''.join(items)}</ul></nav>
    <div class="header-actions">
      <button class="icon-btn" data-open-search aria-label="Rechercher">{ms("search")}</button>
      <a class="btn btn-primary hide-sm" href="{U_CONTACT}">{ms("mail")} Contact</a>
      <button class="icon-btn burger" aria-label="Menu" aria-expanded="false">{ms("menu")}</button>
    </div>
  </div>
</header>
<div class="search-overlay" hidden>
  <div class="search-panel" role="dialog" aria-label="Recherche">
    <div class="search-field">{ms("search")}<input type="search" placeholder="Rechercher une démarche, un service, une association…" aria-label="Rechercher"><button class="icon-btn" data-close-search aria-label="Fermer">{ms("close")}</button></div>
    <ul class="search-results"></ul>
  </div>
</div>'''

def footer(d):
    links = footer_links(d)
    return f'''<footer class="site-footer">
  <div class="wrap footer-grid">
    <div>
      <a class="brand brand-light" href="style-1.html"><img src="{d["logo"]}" alt=""><span><strong>Commune de Méteren</strong></span></a>
      <p>Place César Herreman<br>59270 Méteren – France</p>
      <p><a href="tel:+33328490408">{ms("call")} +33 3 28 49 04 08</a><br><a href="mailto:contact@ville-meteren.fr">{ms("mail")} contact@ville-meteren.fr</a></p>
      <p><a class="btn btn-light" href="{U_CONTACT}">Nous écrire</a> <a class="btn btn-ghost" href="{d["facebook"]}" target="_blank" rel="noopener">Facebook</a></p>
    </div>
    <div>
      <h2>Horaires d'ouverture</h2>
      <p><strong>La mairie</strong><br>Du lundi au samedi de 8h30 à 12h<br>Le mercredi de 8h30 à 12h et de 14h à 17h<br><small>(sauf durant les vacances scolaires, fermé le mercredi après-midi)</small></p>
      <p><strong>Agence postale</strong><br>Du lundi au vendredi de 8h30 à 11h45<br>Samedi de 9h à 11h45</p>
    </div>
    <div>
      <h2>Liens</h2>
      <ul class="plain">{links["ext"]}</ul>
    </div>
    <div><h2>Labels</h2><ul class="labels">{links["labels"]}</ul></div>
  </div>
  <div class="wrap footer-bottom">
    <span>© Commune de Méteren</span>
    <nav aria-label="Liens légaux">{links["legal"]}</nav>
  </div>
</footer>
'''

def page_classic(d, body):
    return f'''<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Méteren — Style 1 · Classique contemporain</title>
<link rel="stylesheet" href="{asset_url('selector.css')}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Material+Symbols+Rounded:opsz,wght,FILL@20..48,400,0..1&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{asset_url('style-1.css')}">
<link rel="icon" href="{d["logo"]}">
</head>
<body class="home">
{header(d)}
<main id="contenu">
{body}
</main>
{footer(d)}
{proto_bar(1)}
<script src="{SITE}assets/search-index.js"></script>
<script src="{asset_url('style-1.js')}"></script>
</body>
</html>'''

def render(d):
    def card(c):
        meta = f'<p class="card-meta">{ms("event")} {E(c["date"])}</p>' if c.get("date") else ""
        return (f'<a class="card" href="{c["href"]}"><div class="card-media"><img src="{E(c["img"])}" alt="" loading="lazy"></div>'
                f'<div class="card-body">{meta}<h3>{E(c["title"])}</h3><p>{E(c["desc"])}</p></div></a>')

    quick_html = "".join(f'<a class="quick" href="{x["href"]}">{ms(x["icon"])}<span>{E(x["label"])}</span></a>' for x in d["quick"])
    news_html = "".join(map(card, d["news"]))
    news_more = "".join(f'<li><a href="{x["href"]}"><span class="card-meta">{x["date"]}</span>{E(x["title"])}</a></li>' for x in d["briefs"])
    ev_html = "".join(f'<a class="event compact" href="{x["href"]}"><div class="event-date"><strong>{x["day"]}</strong><span>{x["month"]}</span></div><div><h3>{E(x["title"])}</h3><p>{E(x["desc"])}</p></div></a>' for x in d["events"])
    disc_html = "".join(map(card, d["discover"]))
    j = d["journal"]
    home = f'''<section class="hero" style="--hero:url('{d["hero"]}')">
  <div class="wrap hero-inner">
    <p class="hero-kicker">Bienvenue à</p>
    <h1>Méteren</h1>
    <p class="hero-lead">Petite bourgade tranquille des Flandres intérieures, au cœur des Monts.</p>
    <button class="hero-search" data-open-search>{ms("search")}<span>Que recherchez-vous ? Démarche, service, association…</span></button>
  </div>
</section>
<section class="wrap quick-grid" aria-label="Accès rapides">{quick_html}</section>

<section class="wrap home-split">
  <div>
    <div class="section-title"><h2>Actualités</h2><a href="{U_NEWS}">Toutes les actualités {ms("arrow_forward")}</a></div>
    <div class="cards cards-3">{news_html}</div>
    <ul class="news-list">{news_more}</ul>
  </div>
  <aside>
    <div class="section-title"><h2>Agenda</h2><a href="{U_AGENDA}">Tout l'agenda {ms("arrow_forward")}</a></div>
    <div class="events">{ev_html}</div>
  </aside>
</section>

<section class="band">
  <div class="wrap journal-band">
    <a class="journal-cover" href="{j["href"]}"><img src="{E(j['img'])}" alt="Couverture du {E(j['title'])}"></a>
    <div>
      <p class="kicker">Journal municipal</p>
      <h2>« Contact », le journal de Méteren</h2>
      <p>{E(j["text"])}</p>
      <p>{a(j["pdf"], ms("download") + " Lire le dernier numéro", "btn btn-primary")} {a(U_JOURNAL, "Tous les numéros", "btn btn-ghost-dark")}</p>
    </div>
  </div>
</section>

<section class="wrap">
  <div class="section-title"><h2>Découvrir Méteren</h2></div>
  <div class="cards cards-4">{disc_html}</div>
</section>

<section class="wrap infos">
  <div class="box">
    <h2>{ms("account_balance")} Mairie de Méteren</h2>
    <p>Place César Herreman<br>59270 Méteren</p>
    <p><a href="tel:+33328490408">{ms("call")} 03 28 49 04 08</a><br><a href="mailto:contact@ville-meteren.fr">{ms("mail")} contact@ville-meteren.fr</a></p>
    <h3>Horaires de la mairie</h3>
    <p>Du lundi au samedi de 8h30 à 12h<br>Le mercredi de 8h30 à 12h et de 14h à 17h<br><small>(sauf vacances scolaires : fermé le mercredi après-midi)</small></p>
    <h3>Agence postale</h3>
    <p>Du lundi au vendredi de 8h30 à 11h45<br>Samedi de 9h à 11h45</p>
    <a class="btn btn-primary" href="{U_CONTACT}">Nous contacter</a>
  </div>
  <div class="map"><iframe title="Plan d'accès à la mairie de Méteren" loading="lazy" src="https://www.openstreetmap.org/export/embed.html?bbox=2.6830%2C50.7360%2C2.7030%2C50.7450&amp;layer=mapnik&amp;marker=50.7406%2C2.6930"></iframe></div>
</section>'''
    return page_classic(d, home)

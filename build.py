import st3
import st_lib
from st_lib import SITE
import re, glob, os, json, html, shutil, datetime
from bs4 import BeautifulSoup, NavigableString, Comment

SRC = "pages"
OUT = "site"
ORIGIN = "https://www.ville-meteren.fr"

LOGO = "https://static.neopse.com/medias/p/1297/site/cc/fc/99/ccfc999b506d1617832c9f2e2923d479e750db24.png"
HERO = "https://static.neopse.com/medias/p/1297/site/58/77/63/587763ecbed68ebcb8a5b7bd7007d52539e86058.jpg?v=v1"

# ---------------------------------------------------------------- navigation
P = {
    "presentation": "/fr/rb/427130/presentation-46",
    "conseil": "/fr/tb/731980/conseil-municipal-112",
    "commissions": "/fr/rb/1522913/commissions-81",
    "cr": "/fr/rp/731512/comptes-rendus-655",
    "services": "/fr/rb/427260/services-municipaux-45",
    "interco": "/fr/rb/427156/intercommunalite-68",
    "syndicats": "/fr/rb/1014405/syndicats-intercommunaux-6",
    "journal": "/fr/pb/731902/journal-municipal",
    "presse": "/fr/pr/731551/espace-presse-114",
    "formalites": "/fr/rb/982191/formalites-administratives-5",
    "urbanisme": "/fr/rb/427312/habitat-et-urbanisme-1",
    "salles": "/fr/rb/1014366/salles-municipales-60",
    "guide": "/fr/pg/731122/guide-des-demarches-270",
    "poste": "/fr/rb/982100/agence-postale-33",
    "faq": "/fr/rb/1116767/faq-2",
    "portail": "/fr/rb/982542/inscriptions-et-facturation-aux-services",
    "enfance": "/fr/rb/427338/enfance-et-jeunesse-6",
    "cantine": "/fr/rb/982490/menus-cantine-6",
    "seniors": "/fr/rb/427351/seniors-19",
    "social": "/fr/rb/982282/actions-sociales-2",
    "sante": "/fr/rb/1058865/sante-prevention-et-informations",
    "pros_sante": "/fr/he/731356/professionnels-de-sante-2",
    "cadre": "/fr/rb/427429/cadre-de-vie-3",
    "transports": "/fr/rb/982256/transports-108",
    "citoyen": "/fr/rb/1022790/participation-citoyenne-6",
    "paroisse": "/fr/rb/982230/paroisse-et-lieux-de-culte-1",
    "numeros": "/fr/rb/1017486/numeros-utiles-175",
    "assos": "/fr/as/731395/associations-22",
    "equipements": "/fr/rb/427390/equipements-8",
    "mediatheque": "/fr/rb/894779/mediatheque-49",
    "tourisme": "/fr/rb/1061972/tourisme-10",
    "sentiers": "/fr/rb/427650/sentiers-de-randonnee",
    "agenda": "/fr/ev/730303/fetes-et-ceremonies",
    "photos": "/fr/pc/730888/galeries-de-photos-265",
    "videos": "/fr/vd/730849/galerie-de-videos-256",
    "artisans": "/fr/rb/1056525/artisans-50",
    "commercants": "/fr/rb/982022/commercants-2",
    "entreprises": "/fr/rb/982035/entreprises-43",
    "agricoles": "/fr/rb/1056330/exploitations-agricoles-2",
    "marche": "/fr/rb/1056317/marche-13",
    "actus": "/fr/nw/730264/actualites-561",
    "contact": "/fr/ct/730186/contacts-535",
    "mentions": "/fr/li/730225/mentions-legales-590",
    "confidentialite": "/fr/730225/politique-confidentialite",
    "accessibilite": "/fr/accessibilite",
}

NAV = [
    ("mairie", "Mairie", "account_balance", "Votre commune, vos élus et la vie municipale.", [
        ("La commune", ["presentation"]),
        ("Vie municipale", ["conseil", "commissions", "cr", "services"]),
        ("Intercommunalité", ["interco", "syndicats"]),
        ("Publications", ["journal", "presse"]),
    ]),
    ("demarches", "Démarches", "description", "Formalités, urbanisme, location de salles et services en ligne.", [
        ("Formalités", ["formalites", "guide", "faq"]),
        ("Logement & locations", ["urbanisme", "salles"]),
        ("Services", ["portail", "poste"]),
    ]),
    ("vivre", "Vivre à Méteren", "home", "Famille, solidarité, santé et cadre de vie au quotidien.", [
        ("Famille & solidarité", ["enfance", "cantine", "seniors", "social"]),
        ("Santé", ["sante", "pros_sante"]),
        ("Cadre de vie", ["cadre", "transports", "citoyen", "paroisse", "numeros"]),
    ]),
    ("loisirs", "Loisirs & découverte", "park", "Associations, équipements, tourisme et patrimoine.", [
        ("Sortir", ["agenda", "assos", "equipements", "mediatheque"]),
        ("Découvrir", ["tourisme", "sentiers"]),
        ("En images", ["photos", "videos"]),
    ]),
    ("economie", "Économie", "storefront", "Commerces, artisans, entreprises et marché.", [
        ("Acteurs économiques", ["commercants", "artisans", "entreprises", "agricoles", "marche"]),
    ]),
    ("actualites", "Actualités", "campaign", "Informations, arrêtés et agenda de la commune.", [
        ("Actualités", ["actus", "agenda"]),
    ]),
]
# rubrique -> owning section (first occurrence wins, "agenda" belongs to actualites)
OWNER = {}
for sid, _, _, _, groups in NAV:
    for _, keys in groups:
        for k in keys:
            OWNER.setdefault(P[k], sid)
OWNER[P["agenda"]] = "actualites"
OWNER[P["portail"]] = "vivre"

SHORT = {"pros_sante": "Professionnels de santé", "portail": "Portail Famille", "agenda": "Agenda",
         "guide": "Guide des démarches", "sante": "Santé : prévention et informations",
         "actus": "Toutes les actualités", "cr": "Comptes rendus du conseil"}

# ---------------------------------------------------------------- load pages
def fn(p):
    return re.sub(r"[^a-zA-Z0-9]+", "_", p).strip("_")

paths = {"/fr/"}
raw = {}
for f in glob.glob(f"{SRC}/*.html"):
    raw[os.path.basename(f)[:-5]] = open(f).read()
for h in raw.values():
    for u in re.findall(r'href="((?:https?://(?:www\.)?ville-meteren\.(?:neopse-site\.)?fr)?/fr/[^"#?]*)"', h):
        paths.add(re.sub(r"^https?://[^/]+", "", u))
for k in ["/fr/rb/1253943/gite-rural-de-nachtegaal",
          "/fr/pr/731551/11624/meteren-le-grand-chantier-de-rehabilitation-de-la-mairie-debutera-en-septembre"]:
    paths.add(k)
for b, n in [(P["assos"], 2), (P["assos"], 3)] + [(P["cr"], i) for i in range(1, 6)]:
    paths.add(f"{b}/{n}")
fmap = {fn(p): p.rstrip("/") for p in paths}

docs = {}
extra_pages = {}  # base list path -> [soups]
for key, h in raw.items():
    path = fmap.get(key)
    if path is None or path in ("/fr",):
        continue
    m = re.match(r"(/fr/[a-z]+/\d+/[^/]+)/(\d+)$", path)
    if m and m.group(1) in (P["assos"], P["cr"]):
        extra_pages.setdefault(m.group(1), []).append(BeautifulSoup(h, "html.parser"))
        continue
    docs[path] = {"path": path, "soup": BeautifulSoup(h, "html.parser")}

home_soup = BeautifulSoup(raw["fr"], "html.parser")

for d in docs.values():
    s = d["soup"]
    h1 = s.select_one("header.breadcrumb h1")
    d["title"] = re.sub(r"\s+", " ", h1.get_text()).strip() if h1 else ""
    d["crumbs"] = [(re.sub(r"\s+", " ", a.get_text()).strip(), a.get("href")) for a in s.select("nav.ariane a")]
    seg = d["path"].strip("/").split("/")
    d["kind"] = seg[1] if len(seg) > 2 else "static"
    d["is_list"] = d["kind"] != "rb" and len(seg) == 4
    side = s.select_one(".sous-rubriques")
    d["children"] = []
    if d["kind"] == "rb" and side and side.find("h1") and side.find("h1").get_text(strip=True) == d["title"]:
        d["children"] = [a["href"].rstrip("/") for a in side.select("a[href]")]
    cat = s.select_one(".main-content .categories")
    d["cat"] = cat.get_text(" ", strip=True) if cat else ""
    main = s.select_one(".main-content")
    txt = main.get_text(" ", strip=True) if main else ""
    dm = re.search(r"\b(\d{2}/\d{2}/\d{4})\b", txt)
    d["date"] = dm.group(1) if dm else ""
    img = None
    if main:
        for i in main.select("img"):
            if "rdc-logo" not in (i.get("src") or ""):
                img = i.get("src"); break
    d["img"] = img
    real = [h for t, h in d["crumbs"][1:] if h and h.rstrip("/") not in ("", "/fr")]
    real = [h.rstrip("/") for h in real]
    d["root"] = real[0] if real else d["path"]
    d["parent"] = real[-2] if len(real) >= 2 and real[-1] == d["path"] else None

# fix titles from home for legal pages etc.
for p in (P["mentions"], P["confidentialite"], P["accessibilite"]):
    if p in docs and not docs[p]["title"]:
        docs[p]["title"] = {P["mentions"]: "Mentions légales", P["confidentialite"]: "Politique de confidentialité",
                            P["accessibilite"]: "Accessibilité"}[p]

if P["agenda"] in docs:
    docs[P["agenda"]]["title"] = "Agenda"

# ---------------------------------------------------------------- slugs
SPECIAL = {P["actus"]: "actualites", P["agenda"]: "agenda", P["contact"]: "contact", P["assos"]: "associations",
           P["conseil"]: "conseil-municipal", P["cr"]: "comptes-rendus", P["journal"]: "journal-municipal",
           P["presse"]: "espace-presse", P["pros_sante"]: "professionnels-de-sante", P["photos"]: "galeries-photos",
           P["videos"]: "videos", P["guide"]: "guide-des-demarches", P["faq"]: "faq",
           P["mentions"]: "mentions-legales", P["confidentialite"]: "confidentialite", P["accessibilite"]: "accessibilite"}
used = {"index", "plan-du-site", "recherche"} | {s[0] for s in NAV}
for p in sorted(docs, key=lambda x: (len(x), x)):
    if p in SPECIAL:
        s = SPECIAL[p]
    else:
        last = p.rstrip("/").split("/")[-1]
        s = re.sub(r"-\d+$", "", last)
        if s in used:
            s = last
        if s in used:
            s = p.split("/")[-2] + "-" + last
    used.add(s)
    docs[p]["slug"] = s

def url_for(path):
    path = path.rstrip("/")
    if path in docs:
        return docs[path]["slug"] + ".html"
    m = re.match(r"(/fr/[a-z]+/\d+/[^/]+)/\d+$", path)
    if m and m.group(1) in docs:
        return docs[m.group(1)]["slug"] + ".html"
    if path in ("", "/fr"):
        return "index.html"
    return None

def section_of(d):
    return OWNER.get(d["root"]) or OWNER.get(d["path"]) or None

# children tree from breadcrumbs (fallback when no sidebar)
for d in docs.values():
    if d["parent"] and d["parent"] in docs and d["kind"] == "rb":
        par = docs[d["parent"]]
        if d["path"] not in par["children"]:
            par["children"].append(d["path"])

# ---------------------------------------------------------------- content cleaning
KEEP_ATTR = {"a": ["href"], "img": ["src", "alt"], "iframe": ["src", "title", "allowfullscreen"],
             "td": ["colspan", "rowspan"], "th": ["colspan", "rowspan"], "span": ["class"], "div": ["class"],
             "ol": ["start"]}
URL_RE = re.compile(r"(https?://[^\s<>\"]+)")

def fix_href(href):
    if not href:
        return None
    href = href.strip()
    if href.startswith("//"):
        href = "https:" + href
    m = re.match(r"https?://(?:www\.)?ville-meteren\.(?:neopse-site\.)?fr(/.*)?$", href)
    if m:
        href = m.group(1) or "/"
    if href.startswith("/fr") or href == "/":
        u = url_for(href.split("#")[0].split("?")[0])
        return u or ORIGIN + href
    if href.startswith("/"):
        return ORIGIN + href
    return href

def clean(node, soup):
    for sel in ["script", "style", "form", ".modal", "button", "input", "select", "textarea", ".sous-rubriques",
                "nav", "header", ".pagination", ".categories", "noscript", "svg", "hr"]:
        for e in node.select(sel):
            e.decompose()
    for c in node.find_all(string=lambda t: isinstance(t, Comment)):
        c.extract()
    for a in node.select('a[data-toggle="modal"]'):
        p = a.find_parent("p")
        (p or a).decompose()
    # youtube
    for y in node.select(".youtube_player[videoid]"):
        ifr = soup.new_tag("iframe", src=f"https://www.youtube-nocookie.com/embed/{y['videoid']}",
                           title=y.get("title", "Vidéo"), allowfullscreen="")
        wrap = soup.new_tag("div", attrs={"class": "video"})
        wrap.append(ifr)
        (y.find_parent(class_="embed-responsive") or y).replace_with(wrap)
    # galleries
    for g in node.select(".splide"):
        wrap = soup.new_tag("div", attrs={"class": "gallery"})
        for im in g.select("img"):
            a = soup.new_tag("a", href=im.get("src"))
            a["data-lightbox"] = "1"
            im2 = soup.new_tag("img", src=im.get("src"), alt=im.get("alt", ""))
            a.append(im2)
            wrap.append(a)
        (g.find_parent(class_="bloc-diapo") or g).replace_with(wrap)
    # icons
    for i in node.select("i.material-icons, i.material-icons-outlined"):
        name = i.get_text(strip=True)
        if name in ("keyboard_arrow_right", "remove_red_eye"):
            i.decompose(); continue
        sp = soup.new_tag("span", attrs={"class": "ms", "aria-hidden": "true"})
        sp.string = name
        i.replace_with(sp)
    # empty coordinates ("-")
    for blk in node.select(".col-md-4"):
        inf = blk.select_one(".info")
        if inf and inf.get_text(strip=True) == "-":
            blk.decompose()
    # association roles -> dl
    for box in node.select(".event-coordonnees .d-flex > .d-flex"):
        cols = box.find_all("div", recursive=False)
        if len(cols) == 2:
            labels = [p.get_text(" ", strip=True) for p in cols[0].find_all("p")]
            vals = [p.get_text(" ", strip=True) for p in cols[1].find_all("p")]
            dl = soup.new_tag("dl", attrs={"class": "roles"})
            for l, v in zip(labels, vals):
                if v and v != "-":
                    dt = soup.new_tag("dt"); dt.string = l.rstrip(":")
                    dd = soup.new_tag("dd"); dd.string = v
                    dl.append(dt); dl.append(dd)
            outer = box.find_parent(class_="d-flex")
            if len(dl.contents):
                outer.replace_with(dl)
            else:
                outer.decompose()
    # grids
    for r in node.select(".row"):
        cols = [c for c in r.find_all("div", recursive=False) if any("col" in x for x in c.get("class", []))]
        if len(cols) >= 2:
            r["class"] = ["grid"]
    for e in node.select(".info-background, .event-infos#lieu, #lieu"):
        e["class"] = ["box"]
    for e in node.select(".ckeditor_info, .photo-panel, .text-right"):
        pass
    for e in node.select("p.text-right"):
        if re.fullmatch(r"\s*\d{2}/\d{2}/\d{4}\s*", e.get_text()):
            e.decompose()
    for e in node.select(".event-thumbnail-wrapper > img, .col-12.col-md-4 > img.card-img-top"):
        e["class"] = ["aside-img"]
    # attributes
    for t in node.find_all(True):
        if t.name in ("font", "u", "center"):
            t.unwrap(); continue
        if t.name == "span" and "ms" not in (t.get("class") or []):
            t.unwrap(); continue
        cls = [c for c in (t.get("class") or []) if c in ("grid", "box", "gallery", "video", "ms", "roles", "aside-img")]
        allowed = KEEP_ATTR.get(t.name, [])
        for a in list(t.attrs):
            if a in ("data-lightbox", "aria-hidden"):
                continue
            if a == "class":
                continue
            if a not in allowed:
                del t[a]
        if cls:
            t["class"] = cls
        elif "class" in t.attrs:
            del t["class"]
        if t.name == "a":
            h = fix_href(t.get("href"))
            if h:
                t["href"] = h
                if h.startswith("http") and not h.startswith(ORIGIN):
                    t["target"] = "_blank"; t["rel"] = "noopener"
                if re.search(r"/files/download/|\.(pdf|docx?|xlsx?)$", h, re.I):
                    t["class"] = (t.get("class") or []) + ["file"]
            elif "href" in t.attrs:
                del t["href"]
        if t.name == "img":
            src = t.get("src") or ""
            if src.startswith("//"):
                t["src"] = "https:" + src
            elif src.startswith("/"):
                t["src"] = ORIGIN + src
            t["loading"] = "lazy"
        if t.name in ("h1",):
            t.name = "h2"
    # autolink bare URLs
    for tn in list(node.find_all(string=URL_RE)):
        if tn.find_parent("a"):
            continue
        parts = URL_RE.split(str(tn))
        new = []
        for i, part in enumerate(parts):
            if i % 2:
                a = soup.new_tag("a", href=part, target="_blank", rel="noopener")
                a.string = part
                new.append(a)
            elif part:
                new.append(NavigableString(part))
        for n in new:
            tn.insert_before(n)
        tn.extract()
    # empty info fields ("-") and label-only blocks
    for t in node.find_all(["p", "span", "div"]):
        if t.get_text(strip=True) == "-":
            t.decompose()
    for t in node.find_all("div"):
        kids = [c for c in t.find_all(True, recursive=False)]
        if kids and all(c.name in ("h3", "h4") or "ms" in (c.get("class") or []) for c in kids) \
                and not t.find(["img", "iframe", "a"]) \
                and not "".join(c for c in t.children if isinstance(c, NavigableString)).strip():
            t.decompose()
    for a in node.select('a[href^="#"]'):
        if not node.find(id=a["href"][1:]):
            a.unwrap()
    # prune empties
    changed = True
    while changed:
        changed = False
        for t in node.find_all(["p", "div", "h2", "h3", "h4", "h5", "li", "ul", "strong", "em", "b", "a"]):
            if t.find(["img", "iframe", "br"]) and t.get_text(strip=True) == "" and t.find(["img", "iframe"]):
                continue
            if t.get_text(strip=True) == "" and not t.find(["img", "iframe"]):
                t.decompose(); changed = True
    # unwrap meaningless divs
    for t in node.find_all("div"):
        if not t.get("class") and len([c for c in t.children if not (isinstance(c, NavigableString) and not c.strip())]) == 1 \
                and t.find(True, recursive=False) is not None and t.find(True, recursive=False).name in ("div", "p", "a", "img", "table", "ul"):
            t.unwrap()
    out = node.decode_contents()
    out = re.sub(r"(<br/>\s*){3,}", "<br/><br/>", out)
    out = re.sub(r"\n\s*\n+", "\n", out)
    return re.sub(r"[ \t]+$", "", out.strip(), flags=re.M)

def content_of(d):
    s = d["soup"]
    main = s.select_one(".main-content")
    if not main:
        main = s.select_one("section.wrapper")
    if not main:
        return ""
    import copy
    return clean(copy.copy(main), s)

def text_of(htmlfrag):
    return re.sub(r"\s+", " ", BeautifulSoup(htmlfrag, "html.parser").get_text(" ")).strip()

for d in docs.values():
    d["html"] = content_of(d)
    if d["path"] == "/fr/rb/1253943/gite-rural-de-nachtegaal" and not d["title"]:
        # La capture est une page 404. Le nom figure dans la liste des hébergements.
        d["title"] = "Gîte Rural de Nachtegaal"
        d["html"] = '<p>Cette fiche est indisponible. <a href="gites-chambres-dhotes.html">Voir les gîtes et chambres d’hôtes</a></p>'
    if not d["html"] and not d["children"] and d["kind"] == "rb":
        d["html"] = '<p>Pour tout renseignement sur cette rubrique, <a href="contact.html">contactez la mairie</a>.</p>'
    d["text"] = text_of(d["html"])

# ---------------------------------------------------------------- layout
def esc(s):
    return html.escape(s or "", quote=True)

def ms(name):
    return f'<span class="ms" aria-hidden="true">{name}</span>'

def label(k):
    p = P[k]
    return SHORT.get(k) or (docs[p]["title"] if p in docs else k)

def page(title, body, active=None, desc=""):
    return st3.page_site(home_data, title, body, active, desc)


def crumbs_html(items):
    parts = ['<a href="index.html">Accueil</a>']
    for t, u in items:
        parts.append(f'<a href="{u}">{esc(t)}</a>' if u else f'<span aria-current="page">{esc(t)}</span>')
    return '<nav class="crumbs" aria-label="Fil d\'Ariane">' + f'{ms("chevron_right")}'.join(parts) + "</nav>"

def sec_meta(sid):
    for n in NAV:
        if n[0] == sid:
            return n
    return None

# Photos de la commune présentes dans les galeries et les fiches municipales.
BANNERS = {
    "mairie": "7c/ea/b8/7ceab8b61f5e2f2b096b24ff1429bc83cc1680dc.jpg",
    "demarches": "d9/3d/bf/d93dbfa5eee5abba992a33c06667712cb8682d22.JPG",
    "vivre": "2a/75/bf/2a75bf7fcd4c824be60b5c482104cfd47f8a57de.JPG",
    "loisirs": "36/ee/3c/36ee3ca5abdc1ceacaaea1615a5ab6589ec91950.JPG",
    "economie": "d3/33/bf/d333bf65b320d9cff527c0df4d6be33e63a9d6c9.jpg",
    "actualites": "30/1d/95/301d9556ddd33f9fa657bed1ad6fe87ddd4ec3f6.jpg",
}

def page_head(title, crumbs, meta="", lead="", sid=None):
    photo = "https://static.neopse.com/medias/p/1297/site/" + BANNERS.get(sid, BANNERS["mairie"]) + "?v=v1"
    return f'''<section class="page-head" style="--photo:url('{photo}')"><div class="wrap"><div class="heading">
{crumbs_html(crumbs)}
<h1><span class="orn" aria-hidden="true"></span>{esc(title)}</h1>{f'<div class="page-meta">{meta}</div>' if meta else ''}{f'<p class="lead">{lead}</p>' if lead else ''}
</div></div></section>'''

def sidebar(sid, current_path):
    meta = sec_meta(sid)
    if not meta:
        return ""
    chain = set()
    p = current_path
    while p in docs:
        chain.add(p)
        p = docs[p]["parent"]
    out = [f'<aside class="side"><nav aria-label="Dans cette rubrique"><a class="side-title" href="{sid}.html">{ms(meta[2])} {esc(meta[1])}</a>']
    for gname, keys in meta[4]:
        group = f'<p class="side-group">{esc(gname)}</p>' if gname != meta[1] else ""
        out.append(group + "<ul>")
        for k in keys:
            path = P[k]
            u = url_for(path)
            if not u:
                continue
            act = ' aria-current="page"' if path == current_path else (" class=\"open\"" if path in chain else "")
            out.append(f'<li><a href="{u}"{act}>{esc(label(k))}</a>')
            if path in chain and path in docs and docs[path]["kind"] == "rb":
                out.append(sub_tree(path, chain, current_path))
            out.append("</li>")
        out.append("</ul>")
    out.append("</nav></aside>")
    return "".join(out)

def sub_tree(path, chain, current):
    ch = [c for c in docs[path]["children"] if c in docs]
    if not ch:
        return ""
    s = "<ul>"
    for c in ch:
        act = ' aria-current="page"' if c == current else ""
        s += f'<li><a href="{url_for(c)}"{act}>{esc(docs[c]["title"])}</a>'
        if c in chain:
            s += sub_tree(c, chain, current)
        s += "</li>"
    return s + "</ul>"

def breadcrumb_for(d):
    sid = section_of(d)
    items = []
    meta = sec_meta(sid)
    if meta:
        items.append((meta[1], f"{sid}.html"))
    chain = []
    p = d["parent"]
    while p and p in docs:
        chain.insert(0, p)
        p = docs[p]["parent"]
    if d["kind"] != "rb" and not d["is_list"]:
        lst = "/".join(d["path"].split("/")[:5])
        if lst in docs and lst not in chain:
            chain = [lst]
    for c in chain:
        if not items or items[-1][1] != url_for(c):
            items.append((docs[c]["title"], url_for(c)))
    if items and items[-1][1] == url_for(d["path"]):
        items.pop()
    items.append((d["title"], None))
    return items

def card(href, title, img=None, meta="", text="", icon=None, extra_cls=""):
    media = f'<div class="card-media"><img src="{esc(img)}" alt="" loading="lazy"></div>' if img else (
        f'<div class="card-icon">{ms(icon)}</div>' if icon else "")
    return f'''<a class="card {extra_cls}" href="{esc(href)}">{media}<div class="card-body">{f'<p class="card-meta">{meta}</p>' if meta else ''}<h3>{esc(title)}</h3>{f'<p>{esc(text)}</p>' if text else ''}</div></a>'''

def excerpt(t, n=150):
    t = t or ""
    return t if len(t) <= n else t[:n].rsplit(" ", 1)[0] + "…"

def write(name, content):
    content = re.sub(r'<span[^>]*class="ms"[^>]*>\s*file_download\s*</span>\s*', '', content)
    content = content.replace("file_download ", "")
    content = re.sub(r'(<a class="file"[^>]*>)\s*(?:<span class="ms"[^>]*>\s*file_download\s*</span>|file_download)\s*', r'\1', content)
    with open(os.path.join(OUT, name), "w") as f:
        f.write(content)

# ---------------------------------------------------------------- list builders
MONTHS = ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."]
def dkey(d):
    try:
        return datetime.datetime.strptime(d, "%d/%m/%Y")
    except Exception:
        return datetime.datetime(1900, 1, 1)

def details_of(listpath):
    pre = listpath.rsplit("/", 1)[0] + "/"
    return [d for d in docs.values() if d["path"].startswith(pre) and not d["is_list"] and d["path"] != listpath]

def list_cards_from(soup, listpath):
    """subtitle text from cards in listing pages (home + list)"""
    out = {}
    pre = listpath.rsplit("/", 1)[0] + "/"
    for a in soup.select(f'a[href^="{pre}"]'):
        h = a["href"].rstrip("/")
        h3 = a.find(["h3", "h2", "h4"])
        if not h3:
            continue
        t = h3.get_text(" ", strip=True)
        rest = [x for x in a.stripped_strings if x not in (t, "!")]
        out[h] = " ".join(rest)
    return out

def news_items(d):
    subs = list_cards_from(d["soup"], d["path"])
    subs.update({k: v for k, v in list_cards_from(home_soup, d["path"]).items() if v})
    items = sorted(details_of(d["path"]), key=lambda x: dkey(x["date"]), reverse=True)
    for it in items:
        it["subtitle"] = subs.get(it["path"], "")
    return items

def build_actus(items):
    cards = "".join(card(url_for(i["path"]), i["title"], i["img"], f'{ms("event")} {i["date"]}', i["subtitle"]) for i in items)
    return f'<div class="cards cards-3">{cards}</div>'

def ev_date(it):
    m = re.search(r"date_range\s*</span>\s*([^<]+)", it["html"])
    return re.sub(r"\s+", " ", m.group(1)).strip() if m else ""

def build_agenda(d):
    subs = list_cards_from(d["soup"], d["path"])
    subs.update({k: v for k, v in list_cards_from(home_soup, d["path"]).items() if v})
    items = details_of(d["path"])
    rows = []
    for it in items:
        it["subtitle"] = re.sub(r"^\d+\s+\S+\s*(\d{1,2}:\d{2} à \d{1,2}:\d{2})?\s*", "", subs.get(it["path"], ""))
        it["when"] = ev_date(it)
    for it in items:
        m = re.match(r"(\d{1,2})", it["when"])
        mo = next((i for i, x in enumerate(["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"]) if x in it["when"].lower()), 0)
        day = m.group(1) if m else ""
        it["sort"] = (int(re.search(r"(\d{4})", it["when"]).group(1)) if re.search(r"(\d{4})", it["when"]) else 0, mo, int(day or 0))
        it["badge"] = (day.zfill(2), MONTHS[mo])
    items.sort(key=lambda x: x["sort"])
    for it in items:
        rows.append(f'''<a class="event" href="{url_for(it['path'])}">
<div class="event-date"><strong>{it['badge'][0]}</strong><span>{it['badge'][1]}</span></div>
{f'<img src="{esc(it["img"])}" alt="" loading="lazy">' if it['img'] else ''}
<div><p class="card-meta">{esc(it['cat'])} · {esc(it['when'])}</p><h3>{esc(it['title'])}</h3><p>{esc(excerpt(it['subtitle'], 160))}</p></div></a>''')
    return f'<div class="events">{"".join(rows)}</div>', items

def build_conseil(d):
    out = []
    for g in d["soup"].select(".main-content .contenu > .mb-3"):
        h = g.find("h2")
        cards = []
        for a in g.select("a[href]"):
            img = a.find("img")
            name = a.find("h3").get_text(" ", strip=True) if a.find("h3") else ""
            role = a.find("p").get_text(" ", strip=True) if a.find("p") else ""
            cards.append(f'''<a class="person" href="{url_for(a['href'])}"><img src="{esc(img['src'] if img else '')}" alt="" loading="lazy"><div><h3>{esc(name)}</h3><p>{esc(role)}</p></div></a>''')
        out.append(f'<h2>{esc(h.get_text(strip=True) if h else "")}</h2><div class="people">{"".join(cards)}</div>')
    return "".join(out)

def attachments(it):
    s = BeautifulSoup(it["html"], "html.parser")
    return [(a.get_text(" ", strip=True), a["href"]) for a in s.select("a.file")]

def build_cr(d):
    items = sorted(details_of(d["path"]), key=lambda x: dkey(x["date"]), reverse=True)
    by = {}
    for it in items:
        by.setdefault(it["date"][-4:] or "Autres", []).append(it)
    years = sorted(by, reverse=True)
    chips = "".join(f'<a class="chip" href="#y{y}">{y}</a>' for y in years)
    blocks = []
    for y in years:
        rows = []
        for it in by[y]:
            files = "".join(f'<a class="file" href="{esc(h)}" target="_blank" rel="noopener">{esc(t)}</a>' for t, h in attachments(it))
            rows.append(f'<tr><td class="nowrap">{it["date"]}</td><td><a href="{url_for(it["path"])}">{esc(it["title"])}</a></td><td>{files or "—"}</td></tr>')
        blocks.append(f'<h2 id="y{y}">{y}</h2><div class="table-wrap"><table><thead><tr><th>Date</th><th>Séance</th><th>Documents</th></tr></thead><tbody>{"".join(rows)}</tbody></table></div>')
    return f'<div class="chips">{chips}</div>' + "".join(blocks)

JOURNAL_IMGS = {}
def journal_items(d):
    imgs = JOURNAL_IMGS
    for a in home_soup.select('a[href^="/fr/pb/731902/"]') + d["soup"].select('a[href^="/fr/pb/731902/"]'):
        i = a.find("img")
        if i:
            imgs[a["href"].rstrip("/")] = i["src"]
    items = details_of(d["path"])
    def num(x):
        m = re.search(r"(\d+)", x["title"]); return int(m.group(1)) if m else 0
    return sorted(items, key=num, reverse=True)

def build_journal(items):
    imgs = JOURNAL_IMGS
    cards = []
    for it in items:
        files = attachments(it)
        cards.append(f'''<div class="issue"><a href="{url_for(it['path'])}" class="issue-cover">{f'<img src="{esc(imgs.get(it["path"]) or it["img"] or "")}" alt="Couverture {esc(it["title"])}" loading="lazy">' if (imgs.get(it["path"]) or it["img"]) else ms("menu_book")}</a>
<h3>{esc(it['title'])}</h3><p class="card-meta">{it['date']}</p>{f'<a class="btn btn-small" href="{esc(files[0][1])}" target="_blank" rel="noopener">{ms("download")} Télécharger</a>' if files else ''}</div>''')
    return f'<div class="latest"><p class="kicker">Dernier numéro</p>{cards[0]}</div><h2>Archives du journal</h2><div class="issues">{"".join(cards[1:])}</div>'

def build_presse(d):
    items = sorted(details_of(d["path"]), key=lambda x: dkey(x["date"]), reverse=True)
    rows = []
    for it in items:
        src = BeautifulSoup(it["html"], "html.parser").find("p")
        rows.append(card(url_for(it["path"]), it["title"], None, f'{ms("newspaper")} {it["date"]}', src.get_text(" ", strip=True) if src else "", None, "card-row"))
    return f'<div class="list">{"".join(rows)}</div>'

def contact_bits(it):
    s = BeautifulSoup(it["html"], "html.parser")
    tel = s.select_one('a[href^="tel:"]')
    addr = None
    for sp in s.select("span.ms"):
        if sp.get_text() == "location_on":
            par = sp.parent
            addr = re.sub(r"\s+", " ", par.get_text(" ", strip=True).replace("location_on", "")).strip()
            break
    return (tel.get_text(strip=True) if tel else ""), addr or ""

def build_directory(d, with_filter=True):
    items = details_of(d["path"])
    items.sort(key=lambda x: x["title"].lower())
    cats = sorted({i["cat"] for i in items if i["cat"]})
    out = []
    if with_filter:
        out.append('<div class="filters"><div class="search-field small">' + ms("search") +
                   '<input type="search" placeholder="Filtrer par nom…" data-filter-input aria-label="Filtrer"></div>'
                   '<div class="chips"><button class="chip" aria-pressed="true" data-cat="">Tout afficher</button>' +
                   "".join(f'<button class="chip" aria-pressed="false" data-cat="{esc(c)}">{esc(c)}</button>' for c in cats) + "</div></div>")
    cards = []
    for it in items:
        tel, addr = contact_bits(it)
        meta = esc(it["cat"])
        txt = " · ".join(x for x in [addr, tel] if x)
        c = card(url_for(it["path"]), it["title"], it["img"], meta, txt, None, "card-row")
        cards.append(c.replace('<a class="card', f'<a data-cat="{esc(it["cat"])}" data-name="{esc(it["title"].lower())}" class="card', 1))
    out.append(f'<p class="count" data-count role="status">{len(items)} résultats</p>')
    out.append(f'<div class="cards cards-2" data-filter-list>{"".join(cards)}</div>')
    return "".join(out)

def build_photos(d):
    items = sorted(details_of(d["path"]), key=lambda x: dkey(x["date"]), reverse=True)
    # cover images from list sidebar
    covers = {}
    for a in d["soup"].select("a[href]"):
        dv = a.find(style=re.compile("background-image"))
        if dv:
            m = re.search(r"url\(([^)]+)\)", dv["style"])
            covers[a["href"].rstrip("/")] = m.group(1).strip() if m else None
    return '<div class="cards cards-3">' + "".join(
        card(url_for(i["path"]), i["title"], covers.get(i["path"]) or i["img"], f'{ms("photo_library")} {i["date"]}') for i in items) + "</div>"

def build_videos(d):
    items = sorted(details_of(d["path"]), key=lambda x: dkey(x["date"]), reverse=True)
    out = []
    for i in items:
        m = re.search(r"embed/([\w-]+)", i["html"])
        img = f"https://img.youtube.com/vi/{m.group(1)}/hqdefault.jpg" if m else None
        out.append(card(url_for(i["path"]), i["title"], img, f'{ms("play_circle")} Vidéo', "", None, "card-video"))
    return '<div class="cards cards-3">' + "".join(out) + "</div>"

def build_guide(d):
    return '''<p>Retrouvez toutes les informations officielles et à jour sur vos droits et démarches, fournies par Service-Public.fr.</p>
<div class="cards cards-3">''' + \
        card("https://www.service-public.fr/particuliers/vosdroits", "Particuliers", None, "Service-Public.fr", "Retrouvez dans cet espace tous vos droits et démarches", "person") + \
        card("https://entreprendre.service-public.fr/", "Professionnels", None, "Service-Public.fr", "Retrouvez dans cet espace tous vos droits et démarches concernant votre entreprise", "work") + \
        card("https://www.service-public.fr/associations", "Associations", None, "Service-Public.fr", "Retrouvez dans cet espace tous vos droits et démarches concernant votre association", "groups") + \
        "</div>"

def build_contact(d):
    return f'''<div class="contact-grid">
<div class="office">
  <h2>Mairie de Méteren</h2>
  <p>{ms("location_on")} Place César Herreman<br>59270 Méteren – France</p>
  <p>{ms("call")} <a href="tel:+33328490408">+33 3 28 49 04 08</a></p>
  <p>{ms("mail")} <a href="mailto:contact@ville-meteren.fr">contact@ville-meteren.fr</a></p>
  <h3>Horaires de la mairie</h3>
  <dl>{st_lib.hours_dl(st_lib.HOURS)}</dl>
  <p class="note">{st_lib.HOURS_NOTE}</p>
  <h3>Agence postale</h3>
  <dl>{st_lib.hours_dl(st_lib.POSTE)}</dl>
</div>
<form class="box form" data-mailto="contact@ville-meteren.fr">
  <h2>Écrire à la mairie</h2>
  <label>Nom et prénom<input name="nom" required></label>
  <label>Adresse e-mail<input type="email" name="email" required></label>
  <label>Objet<input name="objet" required></label>
  <label>Message<textarea name="message" rows="6" required></textarea></label>
  <button class="btn btn-primary" type="submit">{ms("send")} Envoyer</button>
  <p class="hint">Prototype : l'envoi ouvre votre messagerie.</p>
</form>
</div>
<div class="map"><iframe title="Plan d'accès à la mairie de Méteren" loading="lazy" src="https://www.openstreetmap.org/export/embed.html?bbox=2.6830%2C50.7360%2C2.7030%2C50.7450&amp;layer=mapnik&amp;marker=50.7406%2C2.6930"></iframe></div>'''

# Les variantes et le site utilisent les mêmes données, sans relire le HTML généré.
actus = news_items(docs[P["actus"]])
agenda_html, agenda_items = build_agenda(docs[P["agenda"]])
jitems = journal_items(docs[P["journal"]])
latest = jitems[0]
latest_files = attachments(latest)
quick = [("contact_phone", "Numéros utiles", "numeros"), ("family_restroom", "Portail Famille", "portail"),
         ("restaurant", "Menus cantine", "cantine"), ("architecture", "Urbanisme", "urbanisme"),
         ("assignment", "Formalités", "formalites"), ("event", "Agenda", "agenda"),
         ("groups_2", "Associations", "assos"), ("meeting_room", "Salles municipales", "salles")]
discover = [("presentation", "Découvrir Méteren", "Histoire, patrimoine et chiffres clés de la commune."),
            ("tourisme", "Tourisme", "Gîtes, chambres d'hôtes et étang des 4 fils Aymon."),
            ("sentiers", "Sentiers de randonnée", "Partez à la découverte des Monts de Flandre."),
            ("equipements", "Équipements", "Salle de sport, terrain synthétique, city stade…")]

def summary(item):
    return dict(title=item["title"], href=SITE + url_for(item["path"]), img=item["img"] or "",
                date=item["date"], desc=excerpt(item["subtitle"], 110))

home_data = {
    "logo": LOGO, "hero": HERO,
    "nav": [dict(id=sid, label=name, icon=icon, desc=desc, href=SITE + sid + ".html",
                 cols=[dict(title=g, links=[(label(k), SITE + url_for(P[k])) for k in keys if P[k] in docs])
                       for g, keys in groups]) for sid, name, icon, desc, groups in NAV],
    "quick": [dict(icon=i, label=t, href=SITE + url_for(P[k])) for i, t, k in quick],
    "news": [summary(x) for x in actus[:3]],
    "briefs": [summary(x) for x in actus[3:7]],
    "events": [dict(day=x["badge"][0], month=x["badge"][1], title=x["title"],
                    desc=excerpt(x["subtitle"], 80), href=SITE + url_for(x["path"])) for x in agenda_items[:3]],
    "journal": dict(title=latest["title"], img=JOURNAL_IMGS.get(latest["path"]) or latest["img"] or "",
                    href=SITE + url_for(latest["path"]), pdf=latest_files[0][1] if latest_files else SITE + url_for(latest["path"]),
                    text=f'Le dernier numéro ({latest["title"]}) est disponible. Retrouvez toutes les informations de la vie communale.'),
    "discover": [dict(title=t, href=SITE + url_for(P[k]), desc=x, img=docs[P[k]]["img"] or "") for k, t, x in discover],
    "ext": [("Cœur de Flandre Agglo", "https://cc-flandreinterieure.fr/fr/"),
            ("Conseil régional Hauts-de-France", "https://www.hautsdefrance.fr/"),
            ("Département du Nord", "https://lenord.fr/jcms/j_6/accueil"),
            ("Préfecture du Nord", "https://www.nord.gouv.fr/")],
    "labels": [("local_florist", "Villes et villages fleuris"), ("military_tech", "Mission Centenaire 14-18"),
               ("visibility", "Voisins vigilants et solidaires")],
    "legal": [(t, SITE + u + ".html") for t, u in [("Mentions légales", "mentions-legales"),
              ("Politique de confidentialité", "confidentialite"), ("Accessibilité", "accessibilite"),
              ("Plan du site", "plan-du-site"), ("FAQ", "faq")]],
    "facebook": "https://www.facebook.com/Commune-de-M%C3%A9teren-110030343958746",
}

if __name__ == "__main__":
    # ---------------------------------------------------------------- render pages
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT + "/assets")
    for f in ("style.css", "main.js"):
        shutil.copy(f"assets/{f}", f"{OUT}/assets/{f}")

    for d in docs.values():
        sid = section_of(d)
        meta = ""
        body = ""
        lead = ""
        p = d["path"]
        if p == P["actus"]:
            body = build_actus(actus)
        elif p == P["agenda"]:
            body = agenda_html
        elif p == P["conseil"]:
            body = build_conseil(d)
        elif p == P["cr"]:
            body = build_cr(d)
        elif p == P["journal"]:
            lead = "Retrouvez tous les numéros de « Contact », le journal municipal de Méteren."
            body = build_journal(jitems)
        elif p == P["presse"]:
            body = build_presse(d)
        elif p == P["assos"]:
            body = build_directory(d)
        elif p == P["pros_sante"]:
            body = build_directory(d)
        elif p == P["photos"]:
            body = build_photos(d)
        elif p == P["videos"]:
            body = build_videos(d)
        elif p == P["guide"]:
            body = build_guide(d)
        elif p == P["contact"]:
            body = build_contact(d)
        else:
            body = f'<div class="prose">{d["html"]}</div>'
            if d["kind"] in ("nw", "pr", "pb", "rp", "pc") and d["date"]:
                meta = f'{ms("event")} {d["date"]}'
            if d["cat"]:
                meta = f'<span class="tag">{esc(d["cat"])}</span>' + (f" {meta}" if meta else "")
            kids = [c for c in d["children"] if c in docs]
            linked = set(re.findall(r'href="([^"]+)"', d["html"]))
            missing = [c for c in kids if url_for(c) not in linked]
            if missing:
                body += '<div class="cards cards-3 subpages">' + "".join(
                    card(url_for(c), docs[c]["title"], docs[c]["img"], "", excerpt(docs[c]["text"], 110), None if docs[c]["img"] else "arrow_forward") for c in kids) + "</div>"
        d["list_html"] = body
        side = sidebar(sid, p) if sid else ""
        layout = f'<div class="wrap layout{" no-side" if not side else ""}"><article class="content">{body}</article>{side}</div>'
        write(d["slug"] + ".html", page(d["title"], page_head(d["title"], breadcrumb_for(d), meta, lead, sid) + layout, sid,
                                        excerpt(d["text"], 155)))

    # ---------------------------------------------------------------- section landing pages
    for sid, name, icon, desc, groups in NAV:
        if sid == "actualites":  # La liste des articles est déjà la page de rubrique.
            continue
        blocks = []
        for gname, keys in groups:
            cs = []
            for k in keys:
                pth = P[k]
                if pth not in docs:
                    continue
                cs.append(card(url_for(pth), label(k), None, "", "", {
                    "presentation": "info", "commissions": "forum", "conseil": "groups", "cr": "gavel", "services": "badge", "interco": "hub",
                    "syndicats": "handshake", "journal": "menu_book", "presse": "newspaper", "formalites": "assignment",
                    "guide": "travel_explore", "faq": "help", "urbanisme": "architecture", "salles": "meeting_room",
                    "portail": "family_restroom", "poste": "local_post_office", "enfance": "child_care", "cantine": "restaurant",
                    "seniors": "elderly", "social": "volunteer_activism", "sante": "health_and_safety", "pros_sante": "medical_services",
                    "cadre": "nature", "transports": "directions_bus", "citoyen": "diversity_3", "paroisse": "church",
                    "numeros": "contact_phone", "agenda": "event", "assos": "groups_2", "equipements": "sports_soccer",
                    "mediatheque": "local_library", "tourisme": "explore", "sentiers": "hiking", "photos": "photo_library",
                    "videos": "smart_display", "artisans": "construction", "commercants": "storefront", "entreprises": "business",
                    "agricoles": "agriculture", "marche": "shopping_basket", "actus": "campaign"}.get(k, "arrow_forward")))
            blocks.append(f'<section class="group"><h2><span class="orn" aria-hidden="true"></span>{esc(gname)}</h2><div class="paths">{"".join(cs)}</div></section>')
        write(f"{sid}.html", page(name, page_head(name, [(name, None)], "", esc(desc), sid) +
                                  f'<div class="wrap section-page">{"".join(blocks)}</div>', sid, desc))

    # ---------------------------------------------------------------- site map
    sm = []
    for sid, name, icon, desc, groups in NAV:
        def tree(pth):
            if pth not in docs:
                return ""
            kids = [c for c in docs[pth]["children"] if c in docs] if docs[pth]["kind"] == "rb" else []
            return f'<li><a href="{url_for(pth)}">{esc(docs[pth]["title"])}</a>' + (
                "<ul>" + "".join(tree(c) for c in kids) + "</ul>" if kids else "") + "</li>"
        sm.append(f'<div class="box"><h2><a href="{sid}.html">{esc(name)}</a></h2><ul>' +
                  "".join(tree(P[k]) for _, ks in groups for k in ks) + "</ul></div>")
    sm.append('<div class="box"><h2>Informations</h2><ul><li><a href="contact.html">Contact</a></li><li><a href="mentions-legales.html">Mentions légales</a></li><li><a href="confidentialite.html">Politique de confidentialité</a></li><li><a href="accessibilite.html">Accessibilité</a></li></ul></div>')
    write("plan-du-site.html", page("Plan du site", page_head("Plan du site", [("Plan du site", None)]) +
                                    f'<div class="wrap sitemap">{"".join(sm)}</div>'))

    write("index.html", st3.render(home_data))

    # ---------------------------------------------------------------- search index
    idx = []
    for d in docs.values():
        sid = section_of(d)
        meta = sec_meta(sid)
        idx.append({"t": d["title"], "u": url_for(d["path"]), "s": meta[1] if meta else "",
                    "x": (text_of(d["list_html"]) if d["is_list"] else d["text"])[:1500]})
    for sid, name, *_ in NAV:
        if sid == "actualites":
            continue
        idx.append({"t": name, "u": f"{sid}.html", "s": "Rubrique", "x": ""})
    with open(f"{OUT}/assets/search-index.js", "w") as f:
        f.write(("window.SEARCH_INDEX=" + json.dumps(idx, ensure_ascii=False) + ";").replace("file_download ", ""))

    print("Pages générées", len(glob.glob(f"{OUT}/*.html")))

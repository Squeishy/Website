"""What the search engines and the share previews read: canonical and language links, Open Graph,
structured data (JSON-LD), the share pictures, the sitemap and robots.txt."""
import html
import json
import os
import re

SITE_URL = "https://lusinecanard.fr/"
LINKEDIN = "https://www.linkedin.com/in/jordan-septier-b2b409335/"
STEAM = "https://store.steampowered.com/app/4908140/Dashing_Krew/"
TODAY = "2026-12-18"
OG_W, OG_H = 1200, 630

JORDAN = {"@type": "Person", "name": "Jordan Septier", "url": SITE_URL, "sameAs": [LINKEDIN]}


def page_url(file, lang):
    return SITE_URL + ("en/" if lang == "en" else "") + file


def block(src, page, file, lang, game, facts, site):
    en = lang == "en"
    title = re.search(r"<title>(.*?)</title>", src, re.S).group(1).strip()
    desc = re.search(r'<meta name="description" content="([^"]*)"', src).group(1)
    url = page_url(file, lang)
    fr_url, en_url = page_url(file, "fr"), page_url(file, "en")
    image = SITE_URL + "img/og/" + og_picture(src, page, site)

    plain_title, plain_desc = html.unescape(title), html.unescape(desc)
    home = page_url("", lang)
    if game is None:
        data = [
            {"@type": "Organization", "@id": SITE_URL + "#studio", "name": "L'Usine Canard", "url": SITE_URL,
             "logo": SITE_URL + "img/favicon.png", "founder": JORDAN,
             "address": {"@type": "PostalAddress", "addressLocality": "Troyes", "addressCountry": "FR"},
             "sameAs": [LINKEDIN, STEAM]},
            {"@type": "WebSite", "name": "L'Usine Canard", "url": home, "inLanguage": lang,
             "description": plain_desc, "publisher": {"@id": SITE_URL + "#studio"}},
        ]
    else:
        platforms, genres = facts
        g = {"@type": "VideoGame", "name": html.unescape(game[1]), "url": url, "description": plain_desc,
             "image": image, "author": JORDAN, "gamePlatform": platforms, "genre": genres, "inLanguage": lang}
        if page == "dashing-krew":
            g["sameAs"] = [STEAM]
        if page == "muve":
            g["author"] = [JORDAN, {"@type": "Person", "name": "Théo Armaghan"}]
            g["publisher"] = {"@type": "Organization", "name": "MUVE", "url": "https://www.muve.fr"}
        crumbs = {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "L'Usine Canard", "item": home},
            {"@type": "ListItem", "position": 2, "name": "Games" if en else "Jeux", "item": home + "#jeux"},
            {"@type": "ListItem", "position": 3, "name": html.unescape(game[1]), "item": url}]}
        data = [g, crumbs]
    ld = json.dumps({"@context": "https://schema.org", "@graph": data}, ensure_ascii=False, separators=(",", ":"))
    ld = ld.replace("</", "<\\/")
    return f"""<link rel="canonical" href="{url}">
  <link rel="alternate" hreflang="fr" href="{fr_url}">
  <link rel="alternate" hreflang="en" href="{en_url}">
  <link rel="alternate" hreflang="x-default" href="{fr_url}">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="L'Usine Canard">
  <meta property="og:locale" content="{'en_GB' if en else 'fr_FR'}">
  <meta property="og:locale:alternate" content="{'fr_FR' if en else 'en_GB'}">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{desc}">
  <meta property="og:url" content="{url}">
  <meta property="og:image" content="{image}">
  <meta property="og:image:width" content="{OG_W}">
  <meta property="og:image:height" content="{OG_H}">
  <meta name="twitter:card" content="summary_large_image">
  <script type="application/ld+json">{ld}</script>"""


# ---------- Paths of an English page: one folder up (pages link to each other in en/)
PATH_ATTR = re.compile(r'\b(src|href|poster|data-src)="([^"]*)"')


def up_one(src):
    def fix(m):
        v = m.group(2)
        if (not v or v.startswith(("#", "http:", "https:", "//", "mailto:", "tel:", "data:", "@@", "../"))
                or re.match(r"^[\w-]+\.html(#.*)?$", v)):
            return m.group(0)
        return f'{m.group(1)}="../{v}"'
    def part(p):
        if not p.startswith("<script"):
            return PATH_ATTR.sub(fix, p)
        tag, rest = p.split(">", 1)              # a script's own src, not its code
        return PATH_ATTR.sub(fix, tag) + ">" + rest
    parts = re.split(r"(<script\b.*?</script>)", src, flags=re.S)
    return "".join(part(p) for p in parts)


# ---------- The share pictures: 1200 x 630, made once from the page's first picture
def og_picture(src, page, site):
    name = page + ".jpg"
    out = os.path.join(site, "img", "og", name)
    if os.path.exists(out):
        return name
    from PIL import Image, ImageDraw
    os.makedirs(os.path.dirname(out), exist_ok=True)
    if page == "index":
        # the duck over a row of the games' cards, on the gradient
        canvas = gradient()
        cards = ["busting-monsters", "dashing-krew", "muve", "xarius", "crazy-cabs", "tankerz"]
        size, gap = 176, 14
        x0 = (OG_W - (len(cards) * size + (len(cards) - 1) * gap)) // 2
        for i, c in enumerate(cards):
            card = Image.open(os.path.join(site, "img", "cards", c + ".webp")).convert("RGB")
            canvas.paste(card.resize((size, size), Image.LANCZOS), (x0 + i * (size + gap), 370))
        logo = Image.open(os.path.join(site, "img", "logo-usine-canard.png")).convert("RGBA")
        logo = logo.resize((logo.width * 2, logo.height * 2), Image.LANCZOS)
        canvas.paste(logo, ((OG_W - logo.width) // 2, 70), logo)
    elif page == "dashing-krew":
        pic = Image.open(os.path.join(site, "img", "dk", "key-art.webp")).convert("RGB")
        canvas = pic.resize((OG_W, OG_H), Image.LANCZOS)
    elif page == "muve":
        # its robots, whole, on the gradient
        canvas = gradient()
        for f, h, x in (("robot-jump.webp", 560, 215), ("robot-showing-off.webp", 440, 565)):
            r = Image.open(os.path.join(site, "img", "muve", f)).convert("RGBA")
            r = r.resize((round(r.width * h / r.height), h), Image.LANCZOS)
            canvas.paste(r, (x, OG_H - 35 - h), r)
    else:
        m = (re.search(r'class="slider__slide[^"]*"><img src="([^"]+)"', src)
             or re.search(r'poster="([^"]+)"', src))
        pic = Image.open(os.path.join(site, m.group(1).replace("../", ""))).convert("RGB")
        if pic.width / pic.height < 1.5:
            # a square picture: whole, on the site's gradient
            canvas = gradient()
            h = OG_H - 60
            pic = pic.resize((round(pic.width * h / pic.height), h), Image.LANCZOS)
            canvas.paste(pic, ((OG_W - pic.width) // 2, 30))
        else:
            k = max(OG_W / pic.width, OG_H / pic.height)
            pic = pic.resize((round(pic.width * k), round(pic.height * k)), Image.LANCZOS)
            x, y = (pic.width - OG_W) // 2, (pic.height - OG_H) // 2
            canvas = pic.crop((x, y, x + OG_W, y + OG_H))
    canvas.convert("RGB").save(out, quality=86, optimize=True, progressive=True)
    return name


def gradient():
    """The site's gradient at 135°, with its grid of tiles (30 across)."""
    from PIL import Image, ImageDraw
    stops = [(0, (255, 133, 151)), (0.45, (255, 189, 166)), (1, (149, 118, 227))]
    img = Image.new("RGB", (OG_W, OG_H))
    px = img.load()
    for y in range(OG_H):
        for x in range(OG_W):
            t = (x + y) / (OG_W + OG_H)
            for (a, ca), (b, cb) in zip(stops, stops[1:]):
                if t <= b:
                    f = (t - a) / (b - a)
                    px[x, y] = tuple(round(ca[i] + (cb[i] - ca[i]) * f) for i in range(3))
                    break
    over = Image.new("RGBA", (OG_W, OG_H), (0, 0, 0, 0))
    d = ImageDraw.Draw(over)
    step = OG_W / 30
    for i in range(31):
        d.rectangle([round(i * step), 0, round(i * step) + 1, OG_H], fill=(255, 255, 255, 56))
    for j in range(int(OG_H / step) + 1):
        d.rectangle([0, round(j * step), OG_W, round(j * step) + 1], fill=(255, 255, 255, 56))
    return Image.alpha_composite(img.convert("RGBA"), over)


# ---------- The sitemap (both languages, each page with its other language) and robots.txt
def sitemap(site, pages):
    rows = []
    for page in pages:
        file = "" if page == "index" else page + ".html"
        for lang in ("fr", "en"):
            rows.append(f"""  <url>
    <loc>{page_url(file, lang)}</loc>
    <xhtml:link rel="alternate" hreflang="fr" href="{page_url(file, 'fr')}"/>
    <xhtml:link rel="alternate" hreflang="en" href="{page_url(file, 'en')}"/>
    <xhtml:link rel="alternate" hreflang="x-default" href="{page_url(file, 'fr')}"/>
    <lastmod>{TODAY}</lastmod>
  </url>""")
    xml = ('<?xml version="1.0" encoding="UTF-8"?>\n'
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
           + "\n".join(rows) + "\n</urlset>\n")
    with open(os.path.join(site, "sitemap.xml"), "w", encoding="utf-8", newline="\n") as f:
        f.write(xml)


def robots(site):
    with open(os.path.join(site, "robots.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write("User-agent: *\nAllow: /\n\n"
                f"Sitemap: {SITE_URL}sitemap.xml\n"
                f"Sitemap: {SITE_URL}dashingkrew/sitemap.xml\n")

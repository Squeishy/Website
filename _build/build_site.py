# Generates the static pages of lusinecanard-site (plain HTML out, nothing needed to serve them).
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(HERE)   # the site is the folder above _build
sys.path.insert(0, HERE)
import seo, i18n
TABLE = i18n.load(os.path.join(HERE, "en.json"))
MISSING = set()
PAGES = []

def ratio_of(src):
    from PIL import Image
    with Image.open(os.path.join(SITE, src)) as im:
        return im.width / im.height

NEW = ' target="_blank" rel="noopener"'
NEWTAB = '<span class="sr-only"> (nouvel onglet)</span>'

STEAM = "https://store.steampowered.com/app/4908140/Dashing_Krew/"
DISCORD = "https://discord.gg/jjFBdRGgBC"
LINKEDIN = "https://www.linkedin.com/in/jordan-septier-b2b409335/"
PRESS = "https://drive.google.com/drive/folders/1a10ISqsN8Gcxg-CAN1_c1VxujOY3oi8q?usp=sharing"
DK_SITE = "https://lusinecanard.fr/dashingkrew/fr/"
DK_SITE_EN = "https://lusinecanard.fr/dashingkrew/"
BM_TRAILER = "video/bm-trailer.mp4"     # the real trailer, behind the news card's play button
# The heroes' videos: gameplay with no text on it
BM_VIDEO = "video/bm-hero.mp4"
DK_VIDEO = "video/dk-hero.mp4"
MUVE_VIDEO = "video/muve-hero.mp4"

# The screenshots of the Steam page (served by Steam itself)
STEAM_SHOTS = ["ff65981ede8a11fe453ad106ab5de5b19647848e", "e44fad60329066021a514a3c2883870890a5a2ce",
               "da20bd84a2842970d2f7a8c53b87a8ea81e026d6", "632db0d0d157325a27c9de50b59a2e73af9af277",
               "ec21dd91097b10199b3e3659100f9ad33e1ac1cd"]
def steam_shot(i, size):
    s = STEAM_SHOTS[i]
    return f"https://shared.fastly.steamstatic.com/store_item_assets/steam/apps/4908140/{s}/ss_{s}.{size}.jpg"

# slug, name, one line for the grid, its category
GAMES = [
    ("busting-monsters", "Busting Monsters", "Un tower defense coopératif en réalité virtuelle.", "new"),
    ("dashing-krew", "Dashing Krew", "De la plateforme et des OVNIs loufoques. Sur Steam.", "new"),
    ("muve", "MUVE", "Un jeu de motricité pour les enfants, où le corps sert de manette. Cofondé avec Théo Armaghan.", "new"),
    ("xarius", "Xarius", "Une course spatiale entre amis. 1er prix au Festival MMI 2025.", "small"),
    ("crazy-cabs", "Crazy Cabs", "Roulez sur les étudiants avec vos taxis, votre téléphone, c'est la manette&nbsp;!", "small"),
    ("tankerz", "Tankerz", "Un jeu d'arcade où l'on est un tank.", "small"),
    ("ducky-tales", "Ducky Tales", "Le petit canard en plastique qui a lancé l'usine.", "small"),
    ("space-invader-3d", "Space Invader 3D", "Fait en Python, sans Pygame, sur un moteur 3D fait maison.", "flop"),
    ("haw", "HAW", "Une guerre d'électroménager où il faut pousser tout le monde&nbsp;!", "flop"),
    ("esf4kd60fps", "ESF4KD60FPS", "Une bataille de boules de neige sur borne d'arcade&nbsp;!", "flop"),
]
GROUPS = [("new", "Les plus récents"), ("small", "Petits projets"), ("flop", "Les ratés")]
GAME_COUNT = len(GAMES)

# For the search engines: what each game runs on, and its kind
GAME_FACTS = {
    "busting-monsters": (["Meta Quest", "PC VR", "PC"], ["Tower defense", "VR", "Co-op"]),
    "dashing-krew": (["PC"], ["Platformer"]),
    "muve": (["Tablet"], ["Motor skills", "Kids"]),
    "xarius": (["Arcade cabinet", "PC"], ["Racing"]),
    "crazy-cabs": (["PC", "Smartphone"], ["Party game", "Driving"]),
    "tankerz": (["Arcade cabinet", "PC"], ["Arcade", "Action"]),
    "ducky-tales": (["Android"], ["Adventure"]),
    "space-invader-3d": (["PC"], ["Shooter"]),
    "esf4kd60fps": (["Arcade cabinet"], ["Arcade", "Versus"]),
    "haw": (["PC"], ["Multiplayer", "Party game"]),
}


def finish(src, page, lang):
    """One language's page: the SEO block, the language links, and in English the paths
    one folder up and the English site of Dashing Krew."""
    en = lang == "en"
    file = "" if page == "index" else page + ".html"
    other = ("../" if en else "en/") + page + ".html"
    marks = {
        "@@FR_HREF@@": ("../" if en else "") + page + ".html",
        "@@EN_HREF@@": ("" if en else "en/") + page + ".html",
        "@@FR_CUR@@": "" if en else ' aria-current="true"',
        "@@EN_CUR@@": ' aria-current="true"' if en else "",
        "@@OTHER_HREF@@": other,
        "@@OTHER_LANG@@": "fr" if en else "en",
        "@@OTHER_CODE@@": "FR" if en else "EN",
        "@@OTHER_NAME@@": "Version française" if en else "English version",
    }
    if en:
        src = src.replace('<html lang="fr">', '<html lang="en">', 1)
        src = src.replace(DK_SITE, DK_SITE_EN)
        src = seo.up_one(src)
    game = next((g for g in GAMES if g[0] == page), None)
    facts = GAME_FACTS.get(page)
    src = src.replace("<!--SEO-->", seo.block(src, page, file, lang, game, facts, SITE), 1)
    for k, v in marks.items():
        src = src.replace(k, v)
    return src


# Applies the accessibility settings before the first paint (main.js shows and changes them).
A11Y_BOOT = ("(function(d){var r=d.documentElement,p={};r.classList.add('js');"
             "try{p=JSON.parse(localStorage.getItem('uc-a11y'))||{}}catch(e){}"
             "if(p.motion==='off')r.classList.add('a11y-still');"
             "if(p.contrast==='high')r.classList.add('a11y-contrast');"
             "if(p.text>1)r.classList.add('a11y-text-'+p.text);"
             "if(p.dys)r.classList.add('a11y-dys');"
             "if(p.spacing)r.classList.add('a11y-spacing')})(document);")


def head(title, desc, path):
    return f"""<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>
  <meta name="description" content="{desc}">
  <meta name="theme-color" content="#141414">
  <!--SEO-->
  <link rel="icon" href="img/favicon.ico">
  <link rel="apple-touch-icon" href="img/apple-touch-icon.png">
  <script>{A11Y_BOOT}</script>

  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Bungee&family=Space+Grotesk:wght@400;500;600;700&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="css/style.css">
</head>
<body>
  <canvas class="tiles" aria-hidden="true" data-tiles></canvas>
  <a class="skip" href="#contenu">Aller au contenu</a>
"""


A11Y_PANEL = """
      <div class="a11y" data-a11y>
        <button class="icon-btn" type="button" aria-expanded="false" aria-controls="a11y-panel" title="Accessibilité" data-a11y-toggle>
          <svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="4.4" r="2.3" fill="currentColor" stroke="none"/><path d="M4.5 9.2l7.5 1.6 7.5-1.6M12 10.8v4M12 14.8l-3.6 6.4M12 14.8l3.6 6.4"/></svg>
          <span class="sr-only">Accessibilité</span>
        </button>
        <div class="a11y__panel" id="a11y-panel" role="group" aria-labelledby="a11y-title" hidden>
          <p class="a11y__title" id="a11y-title">Accessibilité</p>
          <div class="a11y__set" role="group" aria-labelledby="a11y-lang">
            <p class="a11y__name" id="a11y-lang">Langue</p>
            <div class="a11y__opts">
              <a href="@@FR_HREF@@" hreflang="fr" lang="fr"@@FR_CUR@@>Français</a>
              <a href="@@EN_HREF@@" hreflang="en" lang="en"@@EN_CUR@@>English</a>
            </div>
          </div>
          <fieldset class="a11y__set">
            <legend class="a11y__name">Animations</legend>
            <div class="a11y__opts">
              <label><input type="radio" name="a11y-motion" value="on"><span>Oui</span></label>
              <label><input type="radio" name="a11y-motion" value="off"><span>Non</span></label>
            </div>
          </fieldset>
          <fieldset class="a11y__set">
            <legend class="a11y__name">Contraste</legend>
            <div class="a11y__opts">
              <label><input type="radio" name="a11y-contrast" value="normal"><span>Normal</span></label>
              <label><input type="radio" name="a11y-contrast" value="high"><span>Renforcé</span></label>
            </div>
          </fieldset>
          <fieldset class="a11y__set">
            <legend class="a11y__name">Taille du texte</legend>
            <div class="a11y__opts">
              <label><input type="radio" name="a11y-text" value="1"><span><span aria-hidden="true">A</span><span class="sr-only">Normale</span></span></label>
              <label><input type="radio" name="a11y-text" value="2"><span><span aria-hidden="true">A+</span><span class="sr-only">Grande</span></span></label>
              <label><input type="radio" name="a11y-text" value="3"><span><span aria-hidden="true">A++</span><span class="sr-only">Très grande</span></span></label>
            </div>
          </fieldset>
          <fieldset class="a11y__set">
            <legend class="a11y__name">Police pour la dyslexie</legend>
            <div class="a11y__opts">
              <label><input type="radio" name="a11y-dys" value="off"><span>Non</span></label>
              <label><input type="radio" name="a11y-dys" value="on"><span>Oui</span></label>
            </div>
          </fieldset>
          <fieldset class="a11y__set">
            <legend class="a11y__name">Espacement du texte</legend>
            <div class="a11y__opts">
              <label><input type="radio" name="a11y-spacing" value="off"><span>Normal</span></label>
              <label><input type="radio" name="a11y-spacing" value="on"><span>Large</span></label>
            </div>
          </fieldset>
          <button class="a11y__reset" type="button" data-a11y-reset>Tout remettre par défaut</button>
        </div>
      </div>
"""


def header(page):
    home = page == "index"
    h = "" if home else "index.html"
    brand = "#haut" if home else "index.html"
    items = []
    last = GAMES[0][3]
    for slug, name, _, group in GAMES:
        if group != last:
            items.append("            <hr>")
            last = group
        cur = ' aria-current="page"' if slug == page else ""
        items.append(f'            <a href="{slug}.html"{cur}>{name}</a>')
    games = "\n".join(items)
    btn_cur = "" if home else " data-current"
    return f"""
  <header class="site-header">
    <div class="wrap site-header__inner">
      <a class="brand" href="{brand}" aria-label="L'Usine Canard, accueil">
        <img src="img/logo-usine-canard.png" alt="" width="62" height="32">
        <span>L'Usine Canard</span>
      </a>

      <nav class="site-nav" id="menu" aria-label="Navigation principale" data-nav>
        <div class="nav-drop" data-drop>
          <button class="nav-drop__btn" type="button" aria-expanded="false" aria-controls="menu-jeux"{btn_cur}>Jeux</button>
          <div class="nav-drop__menu" id="menu-jeux">
            <a href="{h}#jeux">Tous les jeux</a>
            <hr>
{games}
          </div>
        </div>
        <a href="{h}#actu">Actu</a>
        <a href="{h}#commandes">Commandes</a>
        <a href="{h}#jordan">Qui suis-je</a>
        <a class="site-nav__cta" href="{h}#contact">Contact</a>
      </nav>

      <a class="lang-link" href="@@OTHER_HREF@@" hreflang="@@OTHER_LANG@@" lang="@@OTHER_LANG@@" title="@@OTHER_NAME@@">@@OTHER_CODE@@<span class="sr-only"> @@OTHER_NAME@@</span></a>
{A11Y_PANEL}
      <button class="icon-btn" type="button" aria-pressed="true" data-sound title="Son des cases">
        <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9h4l5-4v14l-5-4H4z"/><path class="wave" d="M16 8.5a5 5 0 0 1 0 7M18.5 6a8.5 8.5 0 0 1 0 12"/><path class="cross" d="M16 9l6 6M22 9l-6 6"/></svg>
        <span class="sr-only">Son des cases</span>
      </button>
      <button class="icon-btn nav-toggle" type="button" aria-expanded="false" aria-controls="menu" data-nav-toggle>
        <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 6h18M3 12h18M3 18h18"/></svg>
        <span class="sr-only">Menu</span>
      </button>
    </div>
  </header>
"""


def footer(page):
    brand = "#haut" if page == "index" else "index.html"
    return f"""
  <footer class="site-footer">
    <div class="wrap site-footer__inner">
      <a class="brand" href="{brand}">
        <img src="img/logo-usine-canard.png" alt="" width="62" height="32">
        <span>L'Usine Canard</span>
      </a>
      <ul class="site-footer__links">
        <li><a href="{LINKEDIN}"{NEW}>LinkedIn{NEWTAB}</a></li>
        <li><a href="{STEAM}"{NEW}>Steam{NEWTAB}</a></li>
        <li><a href="{PRESS}"{NEW}>Kit presse{NEWTAB}</a></li>
      </ul>
      <p class="site-footer__legal">© <span data-year>2026</span> L'Usine Canard · Des jeux vidéo faits à la main, à Troyes.</p>
    </div>
  </footer>

  <div class="lightbox" role="dialog" aria-modal="true" aria-label="Agrandissement" data-lightbox hidden>
    <button class="lightbox__close" type="button" data-lightbox-close>Fermer</button>
    <div class="lightbox__body" data-lightbox-body></div>
  </div>
  <div class="toast" role="status" aria-live="polite" data-toast></div>
  <script src="js/main.js"></script>
</body>
</html>
"""


def game_card(slug, name, line, tag="h3"):
    return f"""          <li class="game reveal">
            <a href="{slug}.html">
              <div class="game__pic"><img src="img/cards/{slug}.webp" alt="" width="480" height="480" loading="lazy"></div>
              <{tag}>{name}</{tag}>
              <p>{line}</p>
            </a>
          </li>"""


def game_grid(skip=None, grouped=False):
    """Every game but `skip`; on the home page, by category, each under its name."""
    if not grouped:
        cards = [game_card(g[0], g[1], g[2]) for g in GAMES if g[0] != skip]
        return '        <ul class="games">\n' + "\n".join(cards) + "\n        </ul>"
    out = []
    for key, title in GROUPS:
        cards = [game_card(g[0], g[1], g[2], "h4") for g in GAMES if g[3] == key]
        out.append(f"""        <div class="games-group">
          <h3 class="games-group__title reveal">{title}</h3>
          <ul class="games games--{key}">
{chr(10).join(cards)}
          </ul>
        </div>""")
    return "\n".join(out)


def labels(items, light=True):
    c = "labels labels--light" if light else "labels"
    return f'<ul class="{c} rise" aria-label="En bref">' + "".join(f"<li>{i}</li>" for i in items) + "</ul>"


def save(name, html):
    path = os.path.join(SITE, name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(html)


def write(name, html):
    page = name[:-5]
    save(name, finish(html, page, "fr"))
    save("en/" + name, finish(i18n.translate(html, TABLE, MISSING), page, "en"))
    PAGES.append(page)
    print("wrote", name, "and en/" + name)


# ---------- The stage (the top of every page) ----------

CTRL_PLAY = """<button class="ctrl ctrl--play" type="button" aria-label="Pause" title="Pause" data-stage-play>
                <svg viewBox="0 0 24 24" aria-hidden="true"><path class="pause" d="M8.5 5v14M15.5 5v14"/><path class="play" d="M7 4.5l12 7.5-12 7.5z"/></svg>
              </button>"""
CTRL_SOUND = """<button class="ctrl" type="button" aria-pressed="false" aria-label="Mettre le son" title="Mettre le son" data-stage-sound>
                <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9h4l5-4v14l-5-4H4z"/><path class="wave" d="M16 8.5a5 5 0 0 1 0 7M18.5 6a8.5 8.5 0 0 1 0 12"/><path class="cross" d="M16 9l6 6M22 9l-6 6"/></svg>
              </button>"""
CTRL_FULL = """<button class="ctrl" type="button" aria-label="Plein écran" title="Plein écran" data-stage-full>
                <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9V4h5M15 4h5v5M20 15v5h-5M9 20H4v-5"/></svg>
              </button>"""
SEEK = """<div class="seek" data-stage-seek role="slider" tabindex="0" aria-label="Avancer dans la vidéo" aria-valuemin="0" aria-valuemax="100" aria-valuenow="0">
                <span class="seek__track"><i></i><b></b></span>
              </div>"""


def player(name=None, href=None, more="Voir le jeu"):
    """The trailer's bar: its name (which changes with it), one seek bar, sound and fullscreen in the corner."""
    head = ""
    if name:
        head = f"""
            <div class="player__head">
              <span class="player__name"><span data-stage-name>{name}</span></span>
              <a class="player__link" data-stage-link href="{href}">{more}</a>
            </div>"""
    return f"""          <div class="player rise">{head}
            <div class="player__row">
              {CTRL_PLAY}
              {SEEK}
              {CTRL_SOUND}
              {CTRL_FULL}
            </div>
          </div>"""


def video(src, poster, label, first=False, loop=False, audio=True, name=None, href=None, more=None):
    cls = "stage__src is-on" if first else "stage__src"
    extra = (" loop" if loop else "") + ("" if audio else ' data-audio="0"')
    if name:
        extra += f' data-name="{name}" data-href="{href}"' + (f' data-more="{more}"' if more else "")
    pre = "auto" if first else "metadata"
    return (f'      <video class="{cls}" muted playsinline preload="{pre}" poster="{poster}" aria-label="{label}"{extra}>'
            f'<source src="{src}" type="video/mp4"></video>')


def stage(sources, shade=True):
    s = "\n".join(sources)
    sh = '\n      <div class="stage__shade"></div>' if shade else ""
    return f"""    <div class="stage" data-stage>
{s}
      <canvas class="stage__fx" aria-hidden="true"></canvas>{sh}
    </div>"""


def full_hero(sources, title, labels_html, lead, actions):
    return f"""
    <section class="hero hero--full" id="haut">
{stage(sources)}
      <div class="wrap hero__inner">
        <h1 class="hero__title hero__title--game rise">{title}</h1>
        {labels_html}
        <div class="hero__row">
          <div class="rise">
            <p class="hero__lead">{lead}</p>
            <div class="actions">{actions}</div>
          </div>
{player()}
        </div>
      </div>
    </section>
"""


def slider(images):
    """The pictures of a small game, one at a time, with a dot for each. The frame takes the
    first picture's shape; a picture of another shape is shown whole inside it."""
    ratio = ratio_of(images[0][0])
    slides = []
    for i, (src, alt) in enumerate(images):
        fit = "" if abs(ratio_of(src) - ratio) / ratio < 0.08 else " slider__slide--whole"
        slides.append(f'          <li class="slider__slide{fit}"><img src="{src}" alt="{alt}"{"" if i == 0 else ' loading="lazy"'}></li>')
    dots = ""
    if len(images) > 1:
        dots = "\n        <div class=\"slider__dots\" role=\"group\" aria-label=\"Choisir une image\">\n" + "\n".join(
            f'          <button type="button" aria-label="Image {i + 1} sur {len(images)}"{" aria-current=\"true\"" if i == 0 else ""}></button>'
            for i in range(len(images))) + "\n        </div>"
    return f"""      <div class="slider rise" data-slider role="region" aria-roledescription="carrousel" aria-label="Images du jeu" style="--ratio: {ratio:.4f}">
        <ul class="slider__track">
{chr(10).join(slides)}
        </ul>{dots}
      </div>"""


def split_hero(images, title, labels_html, lead, actions=""):
    act = f'\n          <div class="actions rise">{actions}</div>' if actions else ""
    return f"""
    <section class="hero hero--split" id="haut">
      <div class="wrap hero__inner">
        <div>
          <h1 class="hero__title hero__title--game rise">{title}</h1>
          {labels_html}
          <p class="hero__lead rise">{lead}</p>{act}
        </div>
{slider(images)}
      </div>
    </section>
"""


# ============================== ACCUEIL ==============================

index = head(
    "L'Usine Canard · Studio de jeux vidéo de Jordan Septier",
    "Le studio de jeux vidéo de Jordan Septier à Troyes : Dashing Krew sur Steam, Busting Monsters en VR, MUVE pour les enfants, et des jeux sur commande.",
    "index.html") + header("index") + f"""
  <main id="contenu">

    <section class="hero hero--full" id="haut">
{stage([
    video(BM_VIDEO, "video/bm-hero-poster.webp", "Busting Monsters en jeu", first=True,
          name="Busting Monsters", href="busting-monsters.html"),
    video(DK_VIDEO, "video/dk-hero-poster.webp", "Dashing Krew en jeu",
          name="Dashing Krew", href="dashing-krew.html"),
    video(MUVE_VIDEO, "video/muve-hero-poster.webp", "Les mini-jeux de MUVE, joués avec le corps", audio=False,
          name="MUVE", href="muve.html", more="Voir MUVE"),
])}
      <div class="wrap hero__inner">
        <h1 class="hero__title">
          <span class="line"><span>Des jeux pleins</span></span>
          <span class="line"><span>de couleurs,</span></span>
          <span class="line"><span class="grad">fabriqués à la main.</span></span>
        </h1>
        <div class="hero__row">
          <div class="rise">
            <p class="hero__lead">L'Usine Canard, c'est mon studio de jeux vidéo, à Troyes. Des jeux sur Steam, en réalité virtuelle, <strong>MUVE</strong>, un jeu qui fait bouger les enfants, et des jeux sur commande.</p>
            <div class="actions">
              <a class="btn btn--light" href="#jeux">Voir les jeux</a>
              <a class="btn btn--line-light" href="#contact">Me contacter</a>
            </div>
          </div>
{player("Busting Monsters", "busting-monsters.html")}
        </div>
      </div>
    </section>

    <section class="band" id="jeux">
      <div class="wrap">
        <header class="head reveal">
          <h2>Les jeux de l'usine</h2>
          <ul class="facts" aria-label="En bref">
            <li><b>{GAME_COUNT}</b><span>jeux</span></li>
            <li><b>1</b><span>sur Steam</span></li>
            <li><b>+</b><span>d'autres projets, non montrés</span></li>
          </ul>
        </header>
{game_grid(grouped=True)}
      </div>
    </section>

    <section class="open" id="actu">
      <div class="wrap">
        <header class="head reveal">
          <h2>Quoi de neuf à l'usine&nbsp;?</h2>
        </header>

        <div class="news">
          <article class="card card--big reveal">
            <div class="card__media">
              <button class="trailer" type="button" data-trailer data-src="{BM_TRAILER}" aria-label="Lire la bande-annonce de Busting Monsters">
                <img src="img/bm/news.webp" alt="" loading="lazy">
                <span class="trailer__play" aria-hidden="true"></span>
              </button>
            </div>
            <div class="card__body">
              <time datetime="2026-12">Décembre 2026</time>
              <h3>Busting Monsters a sa bande-annonce</h3>
              <p>Un tower defense coopératif en réalité virtuelle, casque sur la tête ou devant un PC. Il sort bientôt&nbsp;!</p>
              <a class="more" href="busting-monsters.html">Voir le jeu</a>
            </div>
          </article>

          <article class="card reveal">
            <div class="card__media"><img src="img/muve/prix/pepite-laureats.jpg" alt="Les lauréats du Prix Pépite Champagne-Ardenne 2026, trophées en main" loading="lazy"></div>
            <div class="card__body">
              <time datetime="2026-11">Novembre 2026</time>
              <h3>MUVE lauréat du Prix Pépite</h3>
              <p>MUVE fait partie des quatre lauréats du Prix Pépite Champagne-Ardenne 2026. J'étais sur scène pour représenter Baptiste et présenter le projet.</p>
              <a class="more" href="muve.html#prix">Voir MUVE</a>
            </div>
          </article>

          <article class="card reveal">
            <div class="card__media"><img src="img/muve/prix/aube-palmares.jpg" alt="Les lauréats du Concours des Entrepreneurs de l'Aube 2026 sur scène" loading="lazy"></div>
            <div class="card__body">
              <time datetime="2026-10">Octobre 2026</time>
              <h3>MUVE au palmarès du Concours des Entrepreneurs de l'Aube</h3>
              <p>Un Prix Starter pour MUVE, au concours organisé par Initiative Aube.</p>
              <a class="more" href="muve.html#prix">Voir MUVE</a>
            </div>
          </article>

          <article class="card reveal">
            <div class="card__media"><img src="img/dk/key-art.webp" alt="Dashing Krew, son logo et son équipage d'aliens sur la Lune" loading="lazy"></div>
            <div class="card__body">
              <time datetime="2026-09-18">18 septembre 2026</time>
              <h3>Dashing Krew sort sur Steam</h3>
              <p>Après plus de deux ans de travail, mon premier jeu sur Steam&nbsp;: un petit alien qui rentre chez lui d'OVNI en OVNI.</p>
              <a class="more" href="dashing-krew.html">Voir le jeu</a>
            </div>
          </article>

          <article class="card reveal">
            <div class="card__media"><img src="img/mmi/groupe.webp" alt="Moi en chemise et bob canard, avec l'équipe de Xarius et des canards en plastique, au Festival MMI 2025" loading="lazy"></div>
            <div class="card__body">
              <time datetime="2025-06-04">4 juin 2025</time>
              <h3>1er prix au Festival MMI 2025</h3>
              <p>Premier prix Multimédia interactif avec Xarius, récupéré en chemise canard, bob canard et Crocs. Et grâce à ça, le Festival MMI 2026 est venu à Troyes.</p>
              <a class="more" href="xarius.html">Voir le jeu</a>
            </div>
          </article>
        </div>
      </div>
    </section>

    <section class="band" id="commandes">
      <div class="wrap">
        <header class="head reveal">
          <h2>L'usine prend des commandes</h2>
          <p class="lead">Vous avez une idée de jeu, un message à faire passer ou un salon à animer&nbsp;? Je conçois et développe des jeux sur mesure, de A à Z, à un prix qui reste raisonnable.</p>
        </header>

        <ul class="services reveal">
          <li>
            <h3>Jeux sur mesure</h3>
            <p>De l'idée au jeu publié, je m'occupe de tout&nbsp;: game design, code, 3D, son. Avec Unity, pour PC, Android, le navigateur ou la réalité virtuelle.</p>
          </li>
          <li>
            <h3>Prototypes &amp; game design</h3>
            <p>Une idée à tester vite&nbsp;? Je monte un prototype jouable, je cherche les mécaniques qui marchent, et on fait évoluer ensemble.</p>
          </li>
          <li>
            <h3>Jeux sérieux &amp; advergames</h3>
            <p>Former, sensibiliser, faire connaître une marque&nbsp;: un jeu se retient mieux qu'une plaquette.</p>
          </li>
          <li>
            <h3>Expériences interactives</h3>
            <p>Des téléphones qui servent de manettes, une caméra qui lit les mouvements, une borne pour un événement&nbsp;: tout ce qui sort de l'écran classique.</p>
          </li>
        </ul>

        <div class="order window reveal">
          <p>Basé à Troyes, en local ou à distance. Un projet en tête&nbsp;? Racontez-le-moi, la réponse est gratuite.</p>
          <a class="btn" href="#contact">Me contacter</a>
        </div>
      </div>
    </section>

    <section class="band band--vivid" id="jordan">
      <div class="wrap about">
        <figure class="about__photo reveal">
          <img src="img/jordan.webp" alt="Moi, sur scène, micro en main" width="463" height="463" loading="lazy">
        </figure>
        <div class="about__text reveal">
          <h2>Salut, moi c'est Jordan, et je suis le gars derrière L'Usine Canard&nbsp;!</h2>
          <p>Je fabrique des jeux vidéo depuis mes 14 ans. J'ai créé L'Usine Canard pour sortir mes jeux pour de vrai, avec l'aide de la Technopole de Troyes&nbsp;: Ducky Tales sur Android, Dashing Krew sur Steam, Busting Monsters en VR. Je suis auto-entrepreneur, étudiant à l'IUT de Troyes, et j'ai cofondé <a href="muve.html">MUVE</a> avec Théo Armaghan, où je suis lead game developer.</p>
          <p>Je fais un peu de tout&nbsp;: le code, la 3D, le game design, et même la musique quand il faut. Et si vous voyez un truc drôle qui n'a rien à faire là dans un de mes jeux, c'est sûrement fait exprès.</p>
          <ul class="awards" aria-label="Récompense">
            <li><b>1er prix Multimédia interactif</b><span>Festival MMI 2025, avec <a href="xarius.html">Xarius</a>. Récupéré en chemise canard, bob canard et Crocs.</span></li>
          </ul>
        </div>
      </div>
    </section>

    <section class="band" id="contact">
      <div class="wrap">
        <header class="head reveal">
          <h2>On fabrique quelque chose ensemble&nbsp;?</h2>
          <p class="lead">Un jeu à commander, une salle VR à équiper, un article, une question, ou juste dire bonjour&nbsp;: écrivez-moi.</p>
        </header>
        <div class="actions reveal">
          <a class="btn btn--big" href="mailto:septierjordan5@gmail.com">septierjordan5@gmail.com</a>
          <button class="btn btn--line btn--big" type="button" data-copy="septierjordan5@gmail.com">Copier l'adresse</button>
        </div>
      </div>
    </section>
  </main>
""" + footer("index")
write("index.html", index)


# ============================== PAGES DES JEUX ==============================

def game_page(slug, title, desc, hero, body=""):
    html = head(title, desc, slug + ".html") + header(slug) + f"""
  <main id="contenu">
{hero}
    <section class="band">
      <div class="wrap">
{body}
        <h2 class="subhead reveal" id="autres">Les autres jeux</h2>
{game_grid(skip=slug)}
      </div>
    </section>
  </main>
""" + footer(slug)
    write(slug + ".html", html)


def play_block(src, title_img, name, bg, bg_pos=None):
    pos = f' style="object-position: {bg_pos}"' if bg_pos else ""
    return f"""        <div class="play" id="jouer" data-play>
          <img class="play__bg" src="{bg}" alt="" loading="lazy"{pos}>
          <button class="play__start" type="button" data-src="{src}">
            <img src="{title_img}" alt="{name}">
            <span>Lancer le jeu</span>
          </button>
          <button class="btn play__full" type="button" data-fullscreen>Plein écran</button>
        </div>
        <p class="play__phone">Ce jeu se joue sur un ordinateur, au clavier.</p>
        <p class="note">Le jeu se charge ici même. Cliquez dedans pour qu'il réponde au clavier.</p>
"""


# ---- Dashing Krew
shots = []
for i in range(len(STEAM_SHOTS)):
    thumb = steam_shot(i, "1920x1080" if i == 0 else "600x338")
    shots.append(f'          <a class="shot" href="{steam_shot(i, "1920x1080")}" data-shot><img src="{thumb}" alt="Dashing Krew, capture {i + 1}" loading="lazy"></a>')
shots = "\n".join(shots)

game_page(
    "dashing-krew",
    "Dashing Krew · L'Usine Canard",
    "Dashing Krew, un jeu de plateforme sur Steam (PC) : un petit alien rentre chez lui grâce aux pouvoirs loufoques des OVNIs de son équipage.",
    full_hero(
        [video(DK_VIDEO, "video/dk-hero-poster.webp", "Dashing Krew en jeu", first=True, loop=True)],
        '<img class="hero__logo" src="img/dk/logo.webp" alt="Dashing Krew" width="319" height="379">',
        labels(["Disponible sur Steam", "PC (Windows)", "Français et anglais"]),
        "Après un terrible crash, un petit alien doit retrouver le vaisseau-mère en utilisant les pouvoirs loufoques des OVNIs de son équipage.",
        f"""
              <a class="btn btn--light" href="{STEAM}"{NEW}>Acheter sur Steam{NEWTAB}</a>
              <a class="btn btn--line-light" href="{DK_SITE}"{NEW}>Le site du jeu{NEWTAB}</a>
              <a class="btn btn--line-light" href="{DISCORD}"{NEW}>Le Discord{NEWTAB}</a>
            """),
    f"""        <aside class="strip reveal" aria-labelledby="dk-site">
          <img class="strip__logo" src="img/dk/logo.webp" alt="" width="319" height="379">
          <div class="strip__text">
            <h3 id="dk-site">Dashing Krew a son propre site</h3>
            <p>Tout sur le jeu, son équipage et son éditeur de niveaux, en français et en anglais.</p>
          </div>
          <a class="btn btn--light" href="{DK_SITE}"{NEW}>Visiter le site{NEWTAB}</a>
        </aside>

        <h2 class="subhead reveal">Ce qu'il y a dedans</h2>
        <ul class="features features--4 reveal">
          <li><h3>Une campagne faite main</h3><p>Des niveaux pleins de salles secrètes, à traverser d'OVNI en OVNI.</p></li>
          <li><h3>Des OVNIs loufoques</h3><p>Bombes, rebonds, téléporteurs, et bien d'autres&nbsp;: chacun a son pouvoir.</p></li>
          <li><h3>Un éditeur de niveaux</h3><p>Complet, pour construire les siens et les publier en ligne.</p></li>
          <li><h3>Des chapeaux</h3><p>Et des couleurs, pour que son alien ne ressemble à aucun autre.</p></li>
        </ul>

        <h2 class="subhead reveal">Les captures</h2>
        <div class="gallery reveal">
{shots}
        </div>
        <p class="note">Clavier, souris ou manette · Musiques&nbsp;: Lauren Lamoureux · <a href="{DISCORD}"{NEW}>Le Discord{NEWTAB}</a></p>

        <h2 class="subhead reveal">Les nouvelles</h2>
        <ol class="log reveal">
          <li>
            <time datetime="2026-10-03">3 octobre 2026</time>
            <div><h3>Mise à jour 1.1.0</h3><p>Le redimensionnement arrive dans l'éditeur de niveaux&nbsp;: n'importe quel OVNI, plus petit ou jusqu'à quatre fois plus gros.</p></div>
          </li>
          <li>
            <time datetime="2026-09-18">18 septembre 2026</time>
            <div><h3>Sortie sur Steam</h3><p>Après plus de deux ans de travail, mon premier jeu sur Steam.</p></div>
          </li>
        </ol>
""")

# ---- Busting Monsters
game_page(
    "busting-monsters",
    "Busting Monsters · L'Usine Canard",
    "Busting Monsters, un tower defense coopératif en réalité virtuelle, de 1 à 4 joueurs, sur Meta Quest, PC VR et PC.",
    full_hero(
        [video(BM_VIDEO, "video/bm-hero-poster.webp", "Busting Monsters en jeu", first=True, loop=True)],
        "Busting Monsters",
        labels(["En développement", "Meta Quest", "PC VR", "PC", "1 à 4 joueurs"]),
        "Un tower defense coopératif en réalité virtuelle. Chacun perché sur sa tour, une arme à la main, toute l'équipe défend la tour centrale contre des vagues de monstres de plus en plus absurdes. Casques et PC jouent ensemble.",
        """
              <a class="btn btn--line-light" href="#salles">Pour les salles VR</a>
            """),
    """        <ul class="features features--4 reveal">
          <li>
            <h3>4 joueurs</h3>
            <p>En local ou en ligne, sur PC ou en VR, ou les deux ensemble.</p>
          </li>
          <li>
            <h3>2 modes de jeu</h3>
            <p><b>Normal</b> pour défendre la tour à coups d'armes (et sa <b>Lune Noire</b> pour souffrir un peu plus), <b>Royal Crash</b> pour poser des pièges sans arme.</p>
          </li>
          <li>
            <h3>Des armes qui grandissent</h3>
            <p>Du lance-pierre au canon, en passant par l'arbalète et le harpon. Entre deux vagues, l'équipe vote pour une amélioration commune.</p>
          </li>
          <li>
            <h3>Du fun, que du fun</h3>
            <p>Explosif, vif, absurde. Et en deux mots&nbsp;: juste génial.</p>
          </li>
        </ul>

        <aside class="strip reveal" id="salles" aria-labelledby="pro-title">
          <div class="strip__text">
            <h3 id="pro-title">Vous gérez une salle VR ou un complexe de loisirs&nbsp;?</h3>
            <p>Une édition de Busting Monsters pensée pour les salles est en préparation&nbsp;: parties courtes, lancée en un clic, 2&nbsp;m × 2&nbsp;m par joueur, pour les familles comme pour les équipes.</p>
          </div>
          <a class="btn btn--light" href="index.html#contact">Parlons-en</a>
        </aside>
""")

# ---- MUVE
game_page(
    "muve",
    "MUVE · L'Usine Canard",
    "MUVE est un jeu vidéo de motricité pour les enfants, fait de mini-jeux : sur une tablette, le corps devient la manette. Cofondé avec Théo Armaghan.",
    full_hero(
        [video(MUVE_VIDEO, "video/muve-hero-poster.webp", "Les mini-jeux de MUVE, joués avec le corps", first=True, loop=True, audio=False)],
        '<img class="hero__logo hero__logo--muve" src="img/muve/logo-muve.svg" alt="MUVE" width="214" height="110"><span class="hero__sub">L\'exercice devient un jeu d\'enfant.</span>',
        labels(["Tablette", "Jeu de motricité", "Cofondé avec Théo Armaghan"]),
        "Sur une simple tablette, le corps devient la manette&nbsp;: la caméra repère 33 points du corps en temps réel, sans aucun capteur.",
        f"""
              <a class="btn btn--light" href="https://www.muve.fr"{NEW}>Découvrir MUVE{NEWTAB}</a>
              <a class="btn btn--line-light" href="#prix">Les prix</a>
            """),
    """        <p class="intro reveal">MUVE est un jeu vidéo de motricité pour les enfants, fait de plein de mini-jeux. Chaque saut, bras levé ou inclinaison devient une action dans le jeu&nbsp;: les kinés gagnent des enfants motivés séance après séance, et les enfants oublient l'effort.</p>
        <p class="intro reveal">Je l'ai cofondé avec Théo Armaghan, et j'y suis lead game developer&nbsp;: les petits robots et les mini-jeux.</p>

        <h2 class="subhead reveal">Les mini-jeux</h2>
        <ul class="muve-games">
          <li class="reveal"><img src="img/muve/run-bot.webp" alt="" loading="lazy"><span>Run Bot</span></li>
          <li class="reveal"><img src="img/muve/headball.webp" alt="" loading="lazy"><span>Headball</span></li>
          <li class="reveal"><img src="img/muve/pose-moi.webp" alt="" loading="lazy"><span>Pose-moi</span></li>
          <li class="reveal"><img src="img/muve/botathon.webp" alt="" loading="lazy"><span>Botathon</span></li>
          <li class="reveal"><img src="img/muve/folies-spatiales.webp" alt="" loading="lazy"><span>Folies spatiales</span></li>
          <li class="reveal"><img src="img/muve/un-contre-tous.webp" alt="" loading="lazy"><span>Un contre tous</span></li>
        </ul>

        <h2 class="subhead reveal" id="prix">Les prix</h2>
        <div class="prizes">
          <article class="prize reveal">
            <div class="prize__pics prize__pics--two">
              <img src="img/muve/prix/pepite-laureats.jpg" alt="Les lauréats du Prix Pépite Champagne-Ardenne 2026, trophées en main" loading="lazy">
              <img src="img/muve/prix/pepite-scene.jpg" alt="Moi, présentant MUVE sur scène" loading="lazy">
            </div>
            <div class="prize__body">
              <time datetime="2026-11">Novembre 2026</time>
              <h3>Prix Pépite Champagne-Ardenne 2026</h3>
              <p>MUVE fait partie des quatre lauréats régionaux. Le prix est au nom de Baptiste Ismedon&nbsp;; j'étais sur scène pour le représenter et présenter le projet.</p>
            </div>
          </article>
          <article class="prize reveal">
            <div class="prize__pics">
              <img src="img/muve/prix/aube-palmares.jpg" alt="Les lauréats du Concours des Entrepreneurs de l'Aube 2026 sur scène, devant le palmarès" loading="lazy">
            </div>
            <div class="prize__body">
              <time datetime="2026-10">Octobre 2026</time>
              <h3>Concours des Entrepreneurs de l'Aube 2026</h3>
              <p>MUVE, porté par Théo Armaghan, au palmarès dans la catégorie Prix Starter. Un concours organisé par Initiative Aube.</p>
              <small>Photo&nbsp;: CCI Troyes et Aube</small>
            </div>
          </article>
        </div>

        <h2 class="subhead reveal">L'équipe</h2>
        <ul class="team reveal">
          <li><b>Théo Armaghan</b><span>Cofondateur</span></li>
          <li><b>Jordan Septier</b><span>Cofondateur, lead game developer</span></li>
          <li><b>Baptiste Ismedon</b><span>Lauréat du Prix Pépite 2026, a quitté le projet pour ses études</span></li>
        </ul>
""")

# ---- Xarius
game_page(
    "xarius",
    "Xarius · L'Usine Canard",
    "Xarius, une course spatiale à défier entre amis, sur borne d'arcade et PC. 1er prix Multimédia interactif au Festival MMI 2025.",
    split_hero(
        [("img/games/xarius-2.webp", "Un vaisseau file entre des anneaux près d'une planète"),
         ("img/games/xarius-3.webp", ""), ("img/games/xarius-4.webp", ""),
         ("img/games/xarius-5.webp", ""), ("img/games/xarius-6.webp", "")],
        "Xarius",
        labels(["Borne d'arcade", "PC", "1 à 4 joueurs", "1er prix · Festival MMI 2025"], light=False),
        "Une course spatiale endiablée, à défier entre amis. Premier prix Multimédia interactif au Festival MMI 2025, récupéré en chemise canard, bob canard et Crocs.",
        '<a class="btn" href="#jouer">Jouer</a>'),
    play_block("https://squeishy.github.io/XariusWebGame/", "img/old/xarius-title.webp", "Xarius", "img/old/xarius-thumbnail.webp", "50% 78%"))

# ---- Crazy Cabs
game_page(
    "crazy-cabs",
    "Crazy Cabs · L'Usine Canard",
    "Crazy Cabs, des taxis à plusieurs pour amener des élèves à l'école, sur PC, chacun avec son téléphone pour volant.",
    split_hero(
        [("img/old/crazy-cabs-thumbnail.webp", "Un taxi jaune devant une explosion")],
        "Crazy Cabs",
        labels(["PC", "Téléphones en manette", "1 à 4 joueurs"], light=False),
        "Amener des élèves à l'école en taxi, jusqu'à quatre, chacun avec son téléphone pour volant.",
        '<a class="btn" href="#jouer">Jouer</a>'),
    play_block("https://lusinecanard.fr/TESTCONTROLLER/CrazyCabs/index.html", "img/old/crazy-cabs-title.webp", "Crazy Cabs", "img/old/crazy-cabs-thumbnail.webp"))

# ---- Tankerz
game_page(
    "tankerz",
    "Tankerz · L'Usine Canard",
    "Tankerz, un jeu d'arcade où l'on est un tank, sur borne d'arcade et PC.",
    split_hero(
        [("img/games/tankerz-1.webp", "Un tank dans un désert de pyramides"),
         ("img/games/tankerz-3.webp", ""), ("img/games/tankerz-5.webp", "")],
        "Tankerz",
        labels(["Borne d'arcade", "PC", "1 à 2 joueurs"], light=False),
        "Un jeu d'arcade où l'on est un tank. Rien de plus, rien de moins.",
        '<a class="btn" href="#jouer">Jouer</a>'),
    play_block("https://squeishy.github.io/TankerzWebGame/", "img/old/tankerz-title.webp", "Tankerz", "img/games/tankerz-1.webp"))

# ---- Space Invader 3D
game_page(
    "space-invader-3d",
    "Space Invader 3D · L'Usine Canard",
    "Space Invader 3D, sur PC : fait en Python, sans Pygame, sur un moteur 3D fait maison.",
    split_hero(
        [("img/games/space-invader-6.webp", "Des envahisseurs en formes géométriques colorées au-dessus d'une ville"),
         ("img/games/space-invader-7.webp", ""), ("img/games/space-invader-8.webp", ""),
         ("img/games/space-invader-10.webp", ""), ("img/games/space-invader-12.webp", "")],
        "Space Invader 3D",
        labels(["PC (Windows)", "Python, sans Pygame", "Moteur 3D fait maison"], light=False),
        "Fait en Python, sans Pygame&nbsp;: le moteur 3D aussi, fait maison. Et trois boss au bout.",
        f'<a class="btn" href="https://drive.google.com/drive/folders/1et-A36n3nEX4gVnTWWRvca5-O8ZlBRmF?usp=sharing"{NEW}>Télécharger{NEWTAB}</a>'))

# ---- Ducky Tales
game_page(
    "ducky-tales",
    "Ducky Tales · L'Usine Canard",
    "Ducky Tales, les aventures d'un petit canard en plastique sur Android : le premier jeu de L'Usine Canard.",
    split_hero(
        [("img/games/ducky-tales-3.webp", "Un canard en plastique au pied d'une plante"),
         ("img/games/ducky-tales-2.webp", ""), ("img/games/ducky-tales-4.webp", ""),
         ("img/games/ducky-tales-7.webp", ""), ("img/games/ducky-tales-8.webp", "")],
        "Ducky Tales",
        labels(["Android", "Plus disponible"], light=False),
        "Les aventures d'un petit canard en plastique. Le jeu qui a lancé l'usine, et qui lui a donné son nom. Il n'est plus disponible sur le Play Store."))

# ---- ESF4KD60FPS
game_page(
    "esf4kd60fps",
    "ESF4KD60FPS · L'Usine Canard",
    "ESF4KD60FPS (Epic Snow Fighter 4K Deluxe 60 FPS), une bataille de boules de neige à deux sur borne d'arcade.",
    split_hero(
        [("img/games/esf-1.webp", "Deux joueurs en écran partagé se lancent des boules de neige"),
         ("img/games/esf-2.webp", ""), ("img/games/esf-3.webp", ""),
         ("img/games/esf-4.webp", ""), ("img/games/esf-5.webp", "")],
        "ESF4KD60FPS",
        labels(["Borne d'arcade", "2 joueurs", "4 cartes"], light=False),
        "Epic Snow Fighter 4K Deluxe 60 FPS&nbsp;: une bataille de boules de neige sur borne d'arcade&nbsp;! Trois vies chacun, de l'eau glacée tout autour, des boîtes mystère pleines de pouvoirs, et une musique qui suit la partie. Mon tout premier jeu de borne, avant Tankerz et Xarius."))

# ---- HAW
game_page(
    "haw",
    "HAW · L'Usine Canard",
    "HAW (Home Appliance War), une guerre d'électroménager en ligne où il faut pousser tout le monde dans le vide.",
    split_hero(
        [("img/games/haw-1.webp", "Des personnages en capuche orange dans une ville en 3D"),
         ("img/games/haw-2.webp", ""), ("img/games/haw-3.webp", ""),
         ("img/games/haw-4.webp", ""), ("img/games/haw-5.webp", "")],
        "HAW",
        labels(["PC", "Multijoueur en ligne", "Jamais terminé"], light=False),
        "Home Appliance War&nbsp;: une guerre d'électroménager où il faut pousser tout le monde&nbsp;! Grille-pain, ventilateur, aspirateur ou frigo, tout est bon pour envoyer les autres dans le vide. Mon premier vrai projet, commencé à 15 ans, refait quatre fois et jamais fini, mais il m'a appris presque tout."))


seo.sitemap(SITE, PAGES)
seo.robots(SITE)
if MISSING:
    import json
    with open(os.path.join(HERE, "missing.json"), "w", encoding="utf-8") as f:
        json.dump(sorted(MISSING), f, ensure_ascii=False, indent=1)
    print(len(MISSING), "texts without English: see missing.json")
else:
    print("every text translated")

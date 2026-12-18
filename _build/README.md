# Générer le site

Les pages (`*.html` et `en/*.html`), `sitemap.xml` et `robots.txt` sont écrites par ces scripts : modifier les
textes ici, pas dans les pages, puis relancer depuis la racine du dépôt :

    python _build/build_site.py

- `build_site.py` : le contenu et la mise en page de chaque page (en français).
- `en.json` : la traduction anglaise de chaque texte ; un texte nouveau ou changé sans traduction est listé dans
  `_build/missing.json` après la génération.
- `seo.py` : les balises pour les moteurs de recherche et les partages, le sitemap ; une image de partage
  (`img/og/<page>.jpg`) n'est refaite que si on la supprime.
- `i18n.py` : remplace les textes français par l'anglais pour les pages de `en/`.

Besoin de Python 3 et de Pillow (`pip install pillow`) pour les images de partage.

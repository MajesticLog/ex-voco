"""Image d'aperçu des liens partagés et icônes PNG (version tour Jean-sans-Peur, 2026-12-22).

    uv run --system-certs --with playwright==1.65.3 python outils/hebergement/capturer_apercu.py

Écrit, à partir de la page locale (Chromium) :
- site/images/apercu.jpg : l'accueil en français, 1200 x 630 (taille attendue par Open Graph, WhatsApp, X…) ;
- site/images/favicon.png (32 x 32, transparent) et site/images/apple-touch-icon.png (180 x 180, fond papier) : tirées
  de favicon.svg, pour les navigateurs qui ignorent les icônes SVG et pour l'écran d'accueil de l'iPhone.
À relancer quand l'accueil change (nouveaux portraits) ; l'aperçu est servi par GitHub (voir index.html) : pousser
ensuite la branche.
"""

import mimetypes
from pathlib import Path

from playwright.sync_api import sync_playwright

RACINE = Path(__file__).resolve().parents[2]
IMAGES = RACINE / "site" / "images"
HOTE = "http://projet.local"
PAPIER = "#ebe5d5"


def servir(route):
    f = (RACINE / route.request.url[len(HOTE):].split("?")[0].lstrip("/")).resolve()
    if RACINE not in f.parents or not f.is_file():
        return route.fulfill(status=404)
    route.fulfill(status=200, body=f.read_bytes(), content_type=mimetypes.guess_type(f.name)[0] or "application/octet-stream")


with sync_playwright() as pw:
    nav = pw.chromium.launch()
    page = nav.new_page(viewport={"width": 1200, "height": 630})
    page.route(f"{HOTE}/**", servir)
    page.goto(f"{HOTE}/site/index.html")
    page.wait_for_load_state("networkidle")
    page.wait_for_timeout(1500)  # polices et défilement du carrousel
    page.screenshot(path=str(IMAGES / "apercu.jpg"), type="jpeg", quality=85)
    page.close()
    svg = (IMAGES / "favicon.svg").read_text(encoding="utf-8")
    for nom, cote, fond, marge in (("favicon.png", 32, "transparent", 0), ("apple-touch-icon.png", 180, PAPIER, 18)):
        page = nav.new_page(viewport={"width": cote, "height": cote})
        page.set_content(f"<html><body style='margin:0;background:{fond}'>"
                         f"<div style='box-sizing:border-box;width:{cote}px;height:{cote}px;padding:{marge}px'>"
                         f"{svg.replace('<svg ', '<svg width=\"100%\" height=\"100%\" ', 1)}</div></body></html>")
        page.screenshot(path=str(IMAGES / nom), omit_background=fond == "transparent")
        page.close()
    nav.close()
for nom in ("apercu.jpg", "favicon.png", "apple-touch-icon.png"):
    print(nom, f"{(IMAGES / nom).stat().st_size / 1000:.0f} ko")

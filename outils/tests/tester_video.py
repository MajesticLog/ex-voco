"""Teste la vidéo projetée de la page du musée (Chromium et Firefox, bureau et téléphone) avec Playwright :
clique sur « Écouter le buste », vérifie que la vidéo avance, fait des captures pendant qu'il parle, attend la fin
et vérifie que le bouton revient (« Écouter encore »). Relève les erreurs de console.

    uv run --system-certs --with playwright python outils/tests/tester_video.py SORTIE_DOSSIER [PAGE]

Code de sortie 1 en cas d'échec ou d'erreurs de console.
"""

import mimetypes
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

RACINE = Path(__file__).resolve().parents[2]
HOTE = "http://projet.local"
FORMATS = {"bureau": {"width": 1280, "height": 800}, "telephone": {"width": 390, "height": 844}}


def servir(route):
    chemin = route.request.url[len(HOTE):].split("?")[0].lstrip("/")
    f = (RACINE / chemin).resolve()
    if RACINE not in f.parents or not f.is_file():
        route.fulfill(status=404)
        return
    route.fulfill(status=200, body=f.read_bytes(), content_type=mimetypes.guess_type(f.name)[0] or "application/octet-stream")


sortie = Path(sys.argv[1])
page_url = f"{HOTE}/{sys.argv[2] if len(sys.argv) > 2 else 'site/index.html'}"
sortie.mkdir(parents=True, exist_ok=True)
echecs = 0
with sync_playwright() as pw:
    for nom in ("chromium", "firefox"):
        nav = getattr(pw, nom).launch()
        for fmt, taille in FORMATS.items():
            page = nav.new_page(viewport=taille)
            page.route(f"{HOTE}/**", servir)
            erreurs = []
            page.on("console", lambda m: erreurs.append(m.text) if m.type == "error" else None)
            page.on("pageerror", lambda e: erreurs.append(str(e)))
            page.goto(page_url)
            page.wait_for_function("window.__pret === true", timeout=120000, polling=500)
            source = page.evaluate("window.__video.currentSrc.split('/').pop()")
            page.click("#ecouter")
            ok = True
            try:
                for t in (1, 4, 7):
                    page.wait_for_function(f"window.__video.currentTime > {t}", timeout=30000, polling=100)
                    page.screenshot(path=str(sortie / f"{nom}_{fmt}_parle_{t}s.png"))
                duree = page.evaluate("window.__video.duration")
                page.wait_for_function("window.__video.ended", timeout=int(duree * 1000) + 30000, polling=200)
                page.wait_for_timeout(300)
                texte = page.inner_text("#ecouter")
                actif = page.evaluate("!document.getElementById('ecouter').disabled")
                page.screenshot(path=str(sortie / f"{nom}_{fmt}_fin.png"))
                ok = texte == "Écouter encore" and actif
                print(f"{nom:8} {fmt:9} source {source} ; durée {duree:.1f} s ; lue jusqu'au bout ; bouton : « {texte} » "
                      f"{'actif' if actif else 'INACTIF'} ; erreurs console : {len(erreurs)}")
            except Exception as e:  # la vidéo n'avance pas, ou ne finit pas
                ok = False
                print(f"{nom:8} {fmt:9} source {source} ; ÉCHEC : {str(e).splitlines()[0]} ; "
                      f"temps vidéo {page.evaluate('window.__video.currentTime'):.2f} s")
            for e in erreurs:
                print("   ERREUR :", e)
            echecs += (not ok) + len(erreurs)
            page.close()
        nav.close()
print(f"Échecs et erreurs : {echecs}")
sys.exit(1 if echecs else 0)

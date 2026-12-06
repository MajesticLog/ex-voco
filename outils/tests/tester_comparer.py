"""Teste la page de comparaison AURA sur tableaux (Chromium et Firefox, bureau et téléphone) avec Playwright :
chaque vidéo doit charger (durée connue), et la première doit avancer quand on la lance. Relève les erreurs de console.

    uv run --system-certs --with playwright python outils/tests/tester_comparer.py SORTIE_DOSSIER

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
    from urllib.parse import unquote
    chemin = unquote(route.request.url[len(HOTE):].split("?")[0]).lstrip("/")
    f = (RACINE / chemin).resolve()
    if RACINE not in f.parents or not f.is_file():
        route.fulfill(status=404)
        return
    route.fulfill(status=200, body=f.read_bytes(), content_type=mimetypes.guess_type(f.name)[0] or "application/octet-stream")


sortie = Path(sys.argv[1])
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
            page.goto(f"{HOTE}/essais/tableaux/comparer.html")
            ok = True
            try:
                page.evaluate("document.querySelectorAll('video').forEach(v => v.load())")
                page.wait_for_function("[...document.querySelectorAll('video')].every(v => v.readyState >= 1)",
                                       timeout=120000, polling=500)
                infos = page.evaluate("[...document.querySelectorAll('video')].map(v => [v.dataset.v, v.duration])")
                images = page.evaluate("[...document.images].filter(i => !i.naturalWidth).length")
                page.evaluate("const v = document.querySelector('video'); v.muted = true; v.play()")
                page.wait_for_function("document.querySelector('video').currentTime > 1", timeout=30000, polling=100)
                page.screenshot(path=str(sortie / f"{nom}_{fmt}.png"))
                ok = images == 0 and all(d > 1 for _, d in infos)
                print(f"{nom:8} {fmt:9} vidéos chargées : {len(infos)} ({min(d for _, d in infos):.1f}–"
                      f"{max(d for _, d in infos):.1f} s) ; images manquantes : {images} ; lecture OK ; "
                      f"erreurs console : {len(erreurs)}")
            except Exception as e:
                ok = False
                print(f"{nom:8} {fmt:9} ÉCHEC : {str(e).splitlines()[0]}")
            for e in erreurs:
                print("   ERREUR :", e)
            echecs += (not ok) + len(erreurs)
            page.close()
        nav.close()
print(f"Échecs et erreurs : {echecs}")
sys.exit(1 if echecs else 0)

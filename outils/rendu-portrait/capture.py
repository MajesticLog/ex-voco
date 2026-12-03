"""Capture le rendu du buste avec Playwright, dans Chromium et Firefox, et relève les erreurs de console.

Les fichiers du projet sont servis par Playwright lui-même (pas de serveur local : sur cette machine,
le transfert du scan depuis `python -m http.server` était coupé par intermittence). Lancer depuis la racine :
    uv run --with playwright python outils/rendu-portrait/capture.py SORTIE_DOSSIER "angle=0&hauteur=0.72" [...]

Chaque jeu de réglages donne une image par navigateur : SORTIE_DOSSIER/<navigateur>_<n>.png
"""

import mimetypes
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

RACINE = Path(__file__).resolve().parents[2]
HOTE = "http://projet.local"
URL = f"{HOTE}/outils/rendu-portrait/index.html"


def servir(route):
    """Répond aux requêtes vers HOTE avec les fichiers du projet."""
    chemin = route.request.url[len(HOTE) :].split("?")[0].lstrip("/")
    fichier = (RACINE / chemin).resolve()
    if RACINE not in fichier.parents or not fichier.is_file():
        route.fulfill(status=404)
        return
    type_mime = mimetypes.guess_type(fichier.name)[0] or "application/octet-stream"
    route.fulfill(status=200, body=fichier.read_bytes(), content_type=type_mime)


sortie = Path(sys.argv[1])
reglages = sys.argv[2:] or [""]
sortie.mkdir(parents=True, exist_ok=True)
erreurs_total = 0

with sync_playwright() as pw:
    for nom in ("chromium", "firefox"):
        navigateur = getattr(pw, nom).launch()
        for i, r in enumerate(reglages):
            taille = 1024
            for morceau in r.split("&"):
                if morceau.startswith("taille="):
                    taille = int(morceau.split("=")[1])
            page = navigateur.new_page(viewport={"width": taille, "height": taille})
            page.route(f"{HOTE}/**", servir)
            erreurs = []
            page.on("console", lambda m: erreurs.append(m.text) if m.type == "error" else None)
            page.on("pageerror", lambda e: erreurs.append(str(e)))
            page.goto(f"{URL}?{r}")
            page.wait_for_function("window.__pret === true", timeout=120000, polling=500)
            fichier = sortie / f"{nom}_{i}.png"
            page.locator("canvas").screenshot(path=str(fichier))
            infos = page.evaluate("window.__infos")
            print(f"{nom} [{r}] -> {fichier} ; erreurs console : {len(erreurs)} ; boîte : {infos}")
            for e in erreurs:
                print("   ERREUR :", e)
            erreurs_total += len(erreurs)
            page.close()
        navigateur.close()

print(f"Total erreurs console : {erreurs_total}")

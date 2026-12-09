"""Teste la page du musée dans Chromium et Firefox (format bureau et format téléphone) avec Playwright :
attend que la page soit prête, relève les erreurs de console, fait une capture par cas.

    uv run --system-certs --with playwright python outils/tests/tester_site.py SORTIE_DOSSIER [PAGE] [SUFFIXE]

PAGE : chemin depuis la racine du projet, site/index.html par défaut (paramètres d'adresse permis).
SUFFIXE : ajouté au nom des captures.
Les fichiers sont servis par Playwright (voir outils/rendu-portrait/capture.py : pas de serveur local).
Code de sortie 1 s'il y a des erreurs de console.
"""

import mimetypes
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

RACINE = Path(__file__).resolve().parents[2]
HOTE = "http://projet.local"
FORMATS = {"bureau": {"width": 1280, "height": 800}, "telephone": {"width": 390, "height": 844}}


def servir(route):
    chemin = route.request.url[len(HOTE) :].split("?")[0].lstrip("/")
    fichier = (RACINE / chemin).resolve()
    if RACINE not in fichier.parents or not fichier.is_file():
        route.fulfill(status=404)
        return
    type_mime = mimetypes.guess_type(fichier.name)[0] or "application/octet-stream"
    route.fulfill(status=200, body=fichier.read_bytes(), content_type=type_mime)


sortie = Path(sys.argv[1])
page_url = f"{HOTE}/{sys.argv[2] if len(sys.argv) > 2 else 'site/index.html?langue=fr&ecran=scene'}"  # la scène, sans l'accueil
suffixe = sys.argv[3] if len(sys.argv) > 3 else ""
sortie.mkdir(parents=True, exist_ok=True)
total = 0

with sync_playwright() as pw:
    for nom in ("chromium", "firefox"):
        navigateur = getattr(pw, nom).launch()
        for fmt, taille in FORMATS.items():
            page = navigateur.new_page(viewport=taille)
            page.route(f"{HOTE}/**", servir)
            erreurs = []
            page.on("console", lambda m: erreurs.append(m.text) if m.type == "error" else None)
            page.on("pageerror", lambda e: erreurs.append(str(e)))
            page.goto(page_url)
            page.wait_for_function("window.__pret === true", timeout=120000, polling=500)
            fichier = sortie / f"{nom}_{fmt}{suffixe}.png"
            page.screenshot(path=str(fichier))
            print(f"{nom} {fmt} -> {fichier} ; erreurs console : {len(erreurs)}")
            for e in erreurs:
                print("   ERREUR :", e)
            total += len(erreurs)
            page.close()
        navigateur.close()

print(f"Total erreurs console : {total}")
sys.exit(1 if total else 0)

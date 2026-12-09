"""Teste les réponses projetées de la page du musée (Chromium et Firefox, bureau et téléphone) avec Playwright :
1. clique la première question en français, vérifie que la vidéo avance, fait des captures pendant qu'il parle ;
2. clique une autre question pendant qu'il parle (interruption) : la nouvelle vidéo doit démarrer ;
3. passe en anglais, pose la quatrième question, attend la fin : plus aucun bouton marqué « en cours ».
Relève les erreurs de console.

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
page_url = f"{HOTE}/{sys.argv[2] if len(sys.argv) > 2 else 'site/index.html?langue=fr&questions=1&ecran=scene'}"  # questions : secours seulement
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
            ok = True
            etapes = []
            try:
                def poser(selecteur, attendu):
                    page.click(selecteur)
                    page.wait_for_function(f"window.__video.currentSrc.includes('{attendu}') && window.__video.currentTime > 1",
                                           timeout=30000, polling=100)
                    etapes.append(attendu)
                poser("#questions button:nth-child(1)", "qui_fr")
                page.wait_for_function("window.__video.currentTime > 3", timeout=30000, polling=100)
                page.screenshot(path=str(sortie / f"{nom}_{fmt}_parle.png"))
                poser("#questions button:nth-child(3)", "cristal_fr")  # interruption
                page.click("#b-langue"); page.click('#menu-langues [data-l="en"]')  # menu de langue
                texte_en = page.inner_text("#questions button:nth-child(4)")
                poser("#questions button:nth-child(4)", "tete_en")
                duree = page.evaluate("window.__video.duration")
                page.wait_for_function("window.__video.ended", timeout=int(duree * 1000) + 30000, polling=200)
                page.wait_for_timeout(300)
                en_cours = page.evaluate("document.querySelectorAll('#questions .en-cours').length")
                page.screenshot(path=str(sortie / f"{nom}_{fmt}_fin.png"))
                ok = en_cours == 0 and texte_en == "I have a headache…"
                print(f"{nom:8} {fmt:9} lues : {', '.join(etapes)} ; « {texte_en} » ; tete_en {duree:.1f} s jusqu'au bout ; "
                      f"boutons en cours à la fin : {en_cours} ; erreurs console : {len(erreurs)}")
            except Exception as e:
                ok = False
                print(f"{nom:8} {fmt:9} ÉCHEC après {etapes} : {str(e).splitlines()[0]} ; "
                      f"source {page.evaluate('window.__video.currentSrc')} temps {page.evaluate('window.__video.currentTime'):.2f} s")
            for e in erreurs:
                print("   ERREUR :", e)
            echecs += (not ok) + len(erreurs)
            page.close()
        nav.close()
print(f"Échecs et erreurs : {echecs}")
sys.exit(1 if echecs else 0)

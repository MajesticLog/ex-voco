"""Réponses enregistrées et visiteur sans clé (2026-12-08), Chromium et Firefox, bureau et téléphone.

    uv run --system-certs --with playwright python outils/tests/tester_reponses.py SORTIE_DOSSIER

La page est servie sous un nom non local (http://projet.local), comme le site en ligne, sans ?cle= :
- buste : « Parler » ne demande pas le micro (getUserMedia jamais appelé), message « réservée aux invités »,
  4 réponses enregistrées ;
- chaque tableau : même chose, 2 questions ; les 4 vidéos reponse_*_{fr,en} existent ; une réponse se joue avec le son
  et le visage visible, avec la mention « animé par AURA », une autre question l'interrompt, à la fin le visage et la
  mention se cachent ; en anglais, questions anglaises.
Code de sortie 1 en cas d'échec, d'erreur console ou de fichier absent.
"""

import mimetypes
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

RACINE = Path(__file__).resolve().parents[2]
HOTE = "http://projet.local"
FORMATS = {"bureau": {"width": 1280, "height": 800}, "telephone": {"width": 390, "height": 844}}
TABLEAUX = ("charles7", "pisanello", "fayoum_homme", "fayoum_femme")
# Compte les demandes de micro : il ne doit y en avoir aucune sans clé.
ESPION = """window.__micro = 0;
const original = navigator.mediaDevices?.getUserMedia?.bind(navigator.mediaDevices);
if (original) navigator.mediaDevices.getUserMedia = (...a) => { window.__micro++; return original(...a); };"""


def servir(route):
    chemin = route.request.url[len(HOTE):].split("?")[0].lstrip("/")
    f = (RACINE / chemin).resolve()
    if RACINE not in f.parents or not f.is_file():
        route.fulfill(status=404)
        return
    route.fulfill(status=200, body=f.read_bytes(), content_type=mimetypes.guess_type(f.name)[0] or "application/octet-stream")


sortie = Path(sys.argv[1]); sortie.mkdir(parents=True, exist_ok=True)
echecs = 0
with sync_playwright() as pw:
    for nom in ("chromium", "firefox"):
        nav = (pw.chromium.launch(args=["--autoplay-policy=no-user-gesture-required"]) if nom == "chromium"
               else pw.firefox.launch(firefox_user_prefs={"media.autoplay.default": 0}))
        for fmt, taille in FORMATS.items():
            page = nav.new_page(viewport=taille)
            page.add_init_script(ESPION)
            page.route(f"{HOTE}/**", servir)
            erreurs, absents, notes, ok = [], [], [], True
            page.on("console", lambda m: erreurs.append(m.text) if m.type == "error" else None)
            page.on("pageerror", lambda e: erreurs.append(str(e)))
            page.on("response", lambda r: absents.append(r.url) if r.status >= 400 else None)
            try:
                page.goto(f"{HOTE}/site/index.html?langue=fr&ecran=scene")
                page.wait_for_function("window.__pret === true", timeout=120000, polling=500)
                page.click("#parler")
                page.wait_for_function("document.querySelectorAll('#questions button').length === 4", timeout=30000)
                message = page.inner_text("#etat-direct")
                assert "invités" in message, f"message buste : {message!r}"
                assert not page.is_visible("#b-questions"), "buste : lien affiché en secours"
                notes.append("buste : 4 réponses")
                for oeuvre in TABLEAUX:
                    page.goto(f"{HOTE}/site/index.html?langue=fr&ecran={oeuvre}")
                    page.wait_for_function("window.__tableau && document.getElementById('t-image').naturalWidth > 0",
                                           timeout=30000)
                    page.click("#parler")
                    page.wait_for_function("document.querySelectorAll('#questions button').length === 2", timeout=30000)
                    assert "invités" in page.inner_text("#etat-direct"), "message tableau"
                    assert not page.is_visible("#b-questions"), "tableau : lien affiché en secours"
                    for ident in ("qui_fr", "fait_fr", "qui_en", "fait_en"):
                        for ext in ("mp4", "webm"):
                            f = RACINE / "site" / "tableaux" / oeuvre / f"reponse_{ident}.{ext}"
                            assert f.is_file(), f"absent : {f.relative_to(RACINE)}"
                    boutons = page.locator("#questions button")
                    boutons.nth(0).click()
                    page.wait_for_function("window.__tableau.reponse && !window.__tableau.visage.muted && "
                                           "window.__tableau.visage.currentTime > 0.3 && "
                                           "window.__tableau.visage.classList.contains('parle')", timeout=15000)
                    assert page.is_visible("#mention-aura"), "mention AURA absente pendant la réponse"
                    boutons.nth(1).click()  # interrompt la première
                    page.wait_for_function("window.__tableau.visage.src.includes('reponse_fait_fr') && "
                                           "window.__tableau.visage.currentTime > 0.3", timeout=15000)
                    if oeuvre == "charles7":
                        page.screenshot(path=str(sortie / f"{nom}_{fmt}_{oeuvre}.png"))
                    page.wait_for_function("!window.__tableau.reponse && "
                                           "!window.__tableau.visage.classList.contains('parle')", timeout=60000)
                    assert page.is_hidden("#mention-aura"), "mention AURA restée après la réponse"
                    notes.append(f"{oeuvre} : 2 questions, réponse jouée et finie, mention AURA")
                page.goto(f"{HOTE}/site/index.html?ecran=pisanello&langue=en")
                page.wait_for_function("window.__tableau && document.getElementById('t-image').naturalWidth > 0", timeout=30000)
                page.click("#parler")
                page.wait_for_function("document.querySelectorAll('#questions button').length === 2", timeout=30000)
                assert page.inner_text("#questions button >> nth=0") == "Who are you?"
                assert "invited" in page.inner_text("#etat-direct")
                notes.append("anglais")
                micro = page.evaluate("window.__micro")
                assert micro == 0, f"micro demandé {micro} fois"
                notes.append("micro jamais demandé")
            except Exception as e:
                ok = False
                notes.append(f"ÉCHEC : {str(e).splitlines()[0]}")
            print(f"{nom:8} {fmt:9} {' ; '.join(notes)} ; erreurs console : {len(erreurs)} ; fichiers absents : {len(absents)}")
            for e in erreurs + absents:
                print("    ", e)
            echecs += (not ok) + len(erreurs) + len(absents)
            page.close()
        nav.close()
print(f"Échecs et erreurs : {echecs}")
sys.exit(1 if echecs else 0)

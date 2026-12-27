"""Version tour Jean-sans-Peur (branche tour-jean-sans-peur, 2026-12-22) : Chromium et Firefox, bureau et téléphone.

    uv run --system-certs --with playwright==1.65.3 python outils/tests/tester_tour.py SORTIE_DOSSIER [ADRESSE]

ADRESSE : site en ligne à tester (ex. https://potiron-ex-voco-tour.static.hf.space) ; sans elle, la copie locale.

Critères (écrits avant le test) :
- accueil en français par défaut ; les portraits BIENTOT ont leur vignette, sont marqués « Bientôt » et ne s'ouvrent pas ; aucun « Kyutai » visible ; pied de page avec « Zoé Caudron » et un lien vers
  https://lifeasaplant.com ; une œuvre par entrée de OEUVRES ;
- « Mode d'emploi » : s'ouvre, 3 étapes, lien « Crédits » vers le CREDITS.md de la branche ; se ferme par Échap et par
  un clic ;
- chaque tableau : 3 questions (qui, fait, porte), les 6 vidéos reponse_*_{fr,en} existent, et sa vignette ; une réponse se joue avec le son, le visage
  visible et la mention AURA ; une autre question l'interrompt ; à la fin, visage et mention cachés ;
- anglais (?langue=en) : bouton « How it works », questions et pied de page en anglais ;
- micro jamais demandé ; rien de chargé depuis three.js (cdn.jsdelivr.net) ni depuis 3D/ ;
- 0 erreur console, 0 fichier absent.
Code de sortie 1 en cas d'échec. Captures : accueil et mode d'emploi, dans SORTIE_DOSSIER.
"""

import mimetypes
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

RACINE = Path(__file__).resolve().parents[2]
HOTE = "http://projet.local"
EN_LIGNE = sys.argv[2].rstrip("/") if len(sys.argv) > 2 else None
PAGE = f"{EN_LIGNE}/index.html" if EN_LIGNE else f"{HOTE}/site/index.html"
FORMATS = {"bureau": {"width": 1280, "height": 800}, "telephone": {"width": 390, "height": 844}}
OEUVRES = ("jean_sans_peur",)  # portraits prêts (vidéos produites)
BIENTOT = ("marguerite_de_baviere", "philippe_le_hardi", "philippe_le_bon", "isabelle_de_portugal")
ESPION = """window.__micro = 0;
const original = navigator.mediaDevices?.getUserMedia?.bind(navigator.mediaDevices);
if (original) navigator.mediaDevices.getUserMedia = (...a) => { window.__micro++; return original(...a); };"""
PRET = "window.__tableau && document.getElementById('t-image').naturalWidth > 0"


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
            if not EN_LIGNE:
                page.route(f"{HOTE}/**", servir)
            erreurs, absents, interdits, notes, ok = [], [], [], [], True
            page.on("console", lambda m: erreurs.append(m.text) if m.type == "error" else None)
            page.on("pageerror", lambda e: erreurs.append(str(e)))
            page.on("response", lambda r: absents.append(r.url) if r.status >= 400 else None)
            page.on("request", lambda q: interdits.append(q.url) if "jsdelivr" in q.url or "/3D/" in q.url else None)
            try:
                # Accueil
                page.goto(f"{PAGE}")
                page.wait_for_load_state("networkidle")
                assert page.evaluate("document.documentElement.lang") == "fr", "langue par défaut"
                texte = page.inner_text("#accueil")
                assert "kyutai" not in texte.lower(), "Kyutai visible sur l'accueil"
                assert "Zoé Caudron" in page.inner_text(".pied"), "nom absent du pied de page"
                lien = page.get_attribute(".pied a", "href")
                assert lien == "https://lifeasaplant.com", f"lien du pied de page : {lien!r}"
                assert page.is_visible(".pied"), "pied de page caché"
                n = page.locator("#piste .medaillon").count()
                assert n == len(OEUVRES) + len(BIENTOT), f"{n} œuvres sur l'accueil"
                for o in BIENTOT:
                    assert (RACINE / "site" / "images" / f"vignette_{o}.jpg").is_file(), f"vignette absente : {o}"
                    page.click(f"#o-{o}")  # la ramène au centre
                    page.wait_for_function(f"document.getElementById('o-{o}').classList.contains('actif')", timeout=5000)
                    assert page.inner_text("#c-tech").lower() == "bientôt", "mention « Bientôt »"
                    page.click(f"#o-{o}")  # au centre : ne doit pas s'ouvrir
                    page.wait_for_timeout(300)
                    assert page.is_visible("#accueil") and page.is_hidden("#tableau"), f"{o} s'ouvre"
                page.click("#o-jean_sans_peur"); page.wait_for_timeout(600)
                page.screenshot(path=str(sortie / f"{nom}_{fmt}_accueil.png"))
                notes.append("accueil")
                # Icônes et aperçu des liens partagés (2026-12-22) : fichiers présents, image 1200 x 630 à une adresse
                # absolue sur la branche, aucun « Kyutai » dans les balises.
                meta = lambda cle: page.get_attribute(f"meta[property='{cle}'], meta[name='{cle}']", "content")
                for cle in ("og:title", "og:description", "og:image", "twitter:card", "twitter:image", "description"):
                    assert meta(cle), f"balise absente : {cle}"
                    assert "kyutai" not in meta(cle).lower(), f"Kyutai dans {cle}"
                apercu = "https://raw.githubusercontent.com/MajesticLog/ex-voco/tour-jean-sans-peur/site/images/apercu.jpg"
                assert meta("og:image") == apercu and meta("twitter:image") == apercu, "adresse de l'aperçu"
                for lien in page.locator("link[rel='icon'], link[rel='apple-touch-icon']").all():
                    href = lien.get_attribute("href")
                    assert (RACINE / "site" / href).is_file(), f"icône absente : {href}"
                dims = page.evaluate("""async () => { const i = new Image(); i.src = 'images/apercu.jpg';
                                        await i.decode(); return [i.naturalWidth, i.naturalHeight]; }""")
                assert dims == [1200, 630], f"aperçu {dims}"
                notes.append("icônes et aperçu")
                # Mode d'emploi
                page.click("#b-aide")
                assert page.is_visible("#aide"), "mode d'emploi non ouvert"
                assert page.locator("#aide li").count() == 3, "3 étapes attendues"
                credits = page.get_attribute("#aide-credits", "href")
                assert credits.endswith("/blob/tour-jean-sans-peur/CREDITS.md"), f"crédits : {credits}"
                page.screenshot(path=str(sortie / f"{nom}_{fmt}_mode_emploi.png"))
                page.keyboard.press("Escape")
                assert page.is_hidden("#aide"), "Échap ne ferme pas"
                page.click("#b-aide"); page.click(".aide-boite h2")
                assert page.is_hidden("#aide"), "un clic ne ferme pas"
                notes.append("mode d'emploi")
                # Tableaux
                for oeuvre in OEUVRES:
                    page.goto(f"{PAGE}?ecran={oeuvre}")
                    page.wait_for_function(PRET, timeout=30000)
                    page.wait_for_function("document.querySelectorAll('#questions button').length === 3", timeout=10000)
                    for ident in ("qui_fr", "fait_fr", "porte_fr", "qui_en", "fait_en", "porte_en"):
                        for ext in ("mp4", "webm"):
                            f = RACINE / "site" / "tableaux" / oeuvre / f"reponse_{ident}.{ext}"
                            assert f.is_file(), f"absent : {f.relative_to(RACINE)}"
                    assert (RACINE / "site" / "images" / f"vignette_{oeuvre}.jpg").is_file(), "vignette absente"
                    boutons = page.locator("#questions button")
                    boutons.nth(0).click()
                    page.wait_for_function("window.__tableau.reponse && !window.__tableau.visage.muted && "
                                           "window.__tableau.visage.currentTime > 0.3 && "
                                           "window.__tableau.visage.classList.contains('parle')", timeout=15000)
                    assert page.is_visible("#mention-aura"), "mention AURA absente pendant la réponse"
                    boutons.nth(1).click()  # interrompt la première
                    page.wait_for_function("window.__tableau.visage.src.includes('reponse_fait_fr') && "
                                           "window.__tableau.visage.currentTime > 0.3", timeout=15000)
                    if oeuvre == "jean_sans_peur":
                        page.screenshot(path=str(sortie / f"{nom}_{fmt}_{oeuvre}.png"))
                    page.wait_for_function("!window.__tableau.reponse && "
                                           "!window.__tableau.visage.classList.contains('parle')", timeout=60000)
                    assert page.is_hidden("#mention-aura"), "mention AURA restée après la réponse"
                    notes.append(oeuvre)
                # Retour à l'accueil depuis un tableau
                page.click("#retour")
                assert page.is_visible("#accueil") and page.is_hidden("#tableau"), "retour à l'accueil"
                # Anglais
                page.goto(f"{PAGE}?langue=en&ecran=jean_sans_peur")
                page.wait_for_function(PRET, timeout=30000)
                assert page.inner_text("#questions button >> nth=0") == "Who are you?"
                assert page.inner_text("#b-aide").lower() == "how it works"
                page.click("#retour")
                assert "A proposal for" in page.inner_text(".pied"), "pied de page anglais"
                notes.append("anglais")
                micro = page.evaluate("window.__micro")
                assert micro == 0, f"micro demandé {micro} fois"
                assert not interdits, f"chargé : {interdits[0]}"
                notes.append("ni micro ni 3D")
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

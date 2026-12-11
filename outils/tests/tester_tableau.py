"""Teste la vue d'un tableau (Charles VII) et la conversation en direct, avec un faux relais local, Playwright.

Sans carte graphique ni serveur : le faux relais (dans ce script) répond comme outils/direct/relais.py
(« pret », puis une voix enregistrée en temps réel, puis « fin_reponse ») et note l'œuvre et la langue demandées.
Chromium et Firefox, bureau et téléphone. Vérifie :
- accueil : le médaillon de Charles VII et sa vignette ;
- vue du tableau : image chargée, carré du visage à sa place (visage.json), légende ;
- « Parler » : le relais reçoit « charles7 » ; la voix joue ; le visage animé apparaît, puis disparaît au silence ;
  « Arrêter » ;
- anglais : légende en anglais, le relais reçoit « en » ;
- relais injoignable : message « indisponible », pas de réponses enregistrées ;
- Mostaert et Pisanello : vignette, image, carré du visage, légende, « Parler » -> le relais reçoit le nom, visage animé ;
- accueil : quatre portraits (Charles VII, Mostaert, Pisanello ; Fayoum « bientôt », non cliquable) ;
- le buste n'a pas changé : retour, buste, « Parler » -> le relais reçoit « buste », vidéo AURA muette ;
- bonjour (2026-12-09) : rien à l'ouverture ; au premier « Parler », bonjour avec le son, puis la conversation ;
  pas de second bonjour ; « Arrêter » pendant le bonjour coupe tout ; buste par lien direct : bonjour puis conversation.
Relève les erreurs de console. Captures dans SORTIE_DOSSIER.

    uv run --system-certs --with playwright --with websockets python outils/tests/tester_tableau.py SORTIE_DOSSIER

Code de sortie 1 en cas d'échec ou d'erreurs de console.
"""

import asyncio
import json
import mimetypes
import sys
import threading
import time
import wave
from pathlib import Path

import websockets
from playwright.sync_api import sync_playwright

RACINE = Path(__file__).resolve().parents[2]
HOTE = "http://localhost:8123"
PORT_RELAIS, INJOIGNABLE = 8797, "ws://localhost:8799"
VOIX = RACINE / "essais/tableaux/site_charles7/parle_1/voix.wav"  # 24 kHz, mono, int16 (Pocket TTS)
FORMATS = {"bureau": {"width": 1280, "height": 800}, "telephone": {"width": 390, "height": 844}}
recus = []  # messages « debut » reçus par le faux relais



def ouvrir(page, selecteur):
    """Accueil en carrousel : un premier clic amène l'œuvre au centre, un second l'ouvre."""
    for _ in range(8):  # flèches, comme un visiteur, jusqu'à ce que l'œuvre soit au centre
        ecart = page.evaluate(f"""(() => {{ const l = [...document.querySelectorAll('#piste > *')];
            return l.indexOf(document.querySelector('{selecteur}')) - l.findIndex((e) => e.classList.contains('actif')); }})()""")
        if ecart == 0:
            break
        page.click("#car-suiv" if ecart > 0 else "#car-prec")
        page.wait_for_timeout(900)
    page.wait_for_timeout(300)
    page.click(selecteur)

def servir(route):  # même principe que tester_direct.py
    chemin = route.request.url[len(HOTE):].split("?")[0].lstrip("/")
    f = (RACINE / chemin).resolve()
    if RACINE not in f.parents or not f.is_file():
        route.fulfill(status=404)
        return
    route.fulfill(status=200, body=f.read_bytes(), content_type=mimetypes.guess_type(f.name)[0] or "application/octet-stream")


# --- Faux relais : une réponse (voix enregistrée, 8 s) au début de la conversation.
with wave.open(str(VOIX)) as w:
    PCM = w.readframes(w.getnframes())


async def conversation(page):
    debut = json.loads(await page.recv())
    recus.append(debut)
    if debut.get("oeuvre", "buste") not in ("buste", "charles7", "mostaert", "pisanello", "fayoum_homme", "fayoum_femme"):
        await page.send(json.dumps({"type": "erreur", "message": "œuvre inconnue"}))
        return
    await page.send(json.dumps({"type": "pret"}))
    if ERREUR_UNMUTE:  # erreur d'Unmute en cours de conversation : le vrai relais n'envoie plus le texte brut
        await asyncio.sleep(0.5)
        await page.send(json.dumps({"type": "erreur"}))

    async def ecouter():  # le son du micro : ignoré
        async for _ in page:
            pass

    async def parler():
        await asyncio.sleep(0.5)
        for i in range(0, len(PCM), 3840):  # 1920 échantillons int16, en temps réel
            await page.send(PCM[i:i + 3840])
            await asyncio.sleep(0.08)
        await page.send(json.dumps({"type": "fin_reponse"}))
        await asyncio.Future()

    taches = [asyncio.create_task(ecouter()), asyncio.create_task(parler())]
    await asyncio.wait(taches, return_when=asyncio.FIRST_COMPLETED)
    for t in taches:
        t.cancel()


ERREUR_UNMUTE = []  # non vide : le faux relais envoie une erreur après « pret »


def relais():
    async def principal():
        async with websockets.serve(conversation, "127.0.0.1", PORT_RELAIS, max_size=None):
            await asyncio.Future()
    asyncio.run(principal())


threading.Thread(target=relais, daemon=True).start()
time.sleep(1)

sortie = Path(sys.argv[1])
sortie.mkdir(parents=True, exist_ok=True)
silence = sortie / "silence.wav"
with wave.open(str(silence), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(48000); w.writeframes(bytes(48000 * 2 * 20))
R = f"relais=ws://localhost:{PORT_RELAIS}"
compter = "(t) => window.__tableau.conv.journal.filter((e) => e[1] === t).length"
echecs = 0
with sync_playwright() as pw:
    for nom in ("chromium", "firefox"):
        if nom == "chromium":
            nav = pw.chromium.launch(args=["--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream",
                                           f"--use-file-for-fake-audio-capture={silence}",
                                           "--autoplay-policy=no-user-gesture-required",
                                           "--disable-features=LocalNetworkAccessChecks"])
        else:
            nav = pw.firefox.launch(firefox_user_prefs={"media.navigator.streams.fake": True,
                                                        "media.navigator.permission.disabled": True,
                                                        "media.autoplay.default": 0})
        for fmt, taille in FORMATS.items():
            page = nav.new_page(viewport=taille)
            page.route(f"{HOTE}/**", servir)
            erreurs, absents = [], []
            page.on("console", lambda m: erreurs.append(m.text) if m.type == "error" else None)
            page.on("pageerror", lambda e: erreurs.append(str(e)))
            page.on("response", lambda r: absents.append(r.url) if r.status >= 400 else None)
            ok, notes = True, []
            try:
                # Accueil : médaillon de Charles VII.
                page.goto(f"{HOTE}/site/index.html?langue=fr&{R}")
                page.wait_for_selector("#o-charles7", state="visible", timeout=10000)
                assert "Des œuvres d'art" in page.inner_text(".devise") and "Unmute" in page.inner_text(".recherche"), "sous-titre"
                assert "projection mapping" in page.inner_text("#c-tech").lower(), "mention projection mapping"
                assert "médical" not in page.inner_text("#accueil"), "mention médicale sur l'accueil"
                page.screenshot(path=str(sortie / f"{nom}_{fmt}_accueil.png"))
                notes.append("accueil")
                # Vue du tableau.
                ouvrir(page, "#o-charles7")
                page.wait_for_function("document.getElementById('t-image').complete && "
                                       "document.getElementById('t-image').naturalWidth > 0", timeout=10000)
                assert page.is_visible("#tableau") and page.is_visible("#parler"), "vue du tableau"
                img = page.locator("#t-image").bounding_box()
                vis = page.locator("#t-visage").bounding_box()
                pos = json.loads((RACINE / "site/tableaux/charles7/visage.json").read_text())
                ecart = max(abs(vis["x"] - img["x"] - pos["x"] / pos["largeur"] * img["width"]),
                            abs(vis["y"] - img["y"] - pos["y"] / pos["hauteur"] * img["height"]),
                            abs(vis["width"] - pos["cote"] / pos["largeur"] * img["width"]), abs(vis["height"] - vis["width"]))
                assert ecart < 1.5, f"carré du visage mal placé ({ecart:.1f} px)"
                assert img["y"] + img["height"] < page.locator("#etat-direct, #parler").last.bounding_box()["y"], \
                    "le tableau passe sous le bouton"
                # Légende courte depuis le 2026-12-08 (Zoé) : peintre, titre, date ; musée et modèles dans « À propos ».
                leg = page.inner_text("#t-legende")
                assert "Fouquet" in leg and "Unmute" not in leg and "Louvre" not in leg, f"légende : {leg}"
                # Mise en page : cadre au trait sous les boutons du haut et dans l'écran ; légende au-dessus de l'état.
                cadre = page.locator(".cadre-trait").bounding_box()
                leg = page.locator("#t-legende").bounding_box()
                haut = max(page.locator("#retour").bounding_box()["y"] + page.locator("#retour").bounding_box()["height"],
                           page.locator("#coin").bounding_box()["y"] + page.locator("#coin").bounding_box()["height"])
                assert cadre["y"] > haut, f"cadre sous les boutons du haut ({cadre['y']:.0f} <= {haut:.0f})"
                assert cadre["x"] > 0 and cadre["x"] + cadre["width"] < taille["width"], "cadre hors de l'écran"
                assert leg["y"] > cadre["y"] + cadre["height"], "légende dans le cadre"
                assert leg["y"] + leg["height"] + 30 < page.locator("#parler").bounding_box()["y"], "légende sur l'état ou le bouton"
                notes.append(f"tableau {img['width']:.0f}×{img['height']:.0f}, visage à {ecart:.1f} px")
                # Conversation.
                n = len(recus)
                page.click("#parler")
                page.wait_for_function(f"({compter})('pret') > 0", timeout=20000, polling=100)
                assert recus[n].get("oeuvre") == "charles7" and recus[n].get("langue") == "fr", f"début reçu : {recus[n]}"
                page.wait_for_function("window.__tableau.conv.sources.size > 0", timeout=10000, polling=50)
                page.wait_for_function("document.getElementById('t-visage').classList.contains('parle') && "
                                       "!window.__tableau.visage.paused && window.__tableau.visage.currentTime > 0.5",
                                       timeout=10000, polling=50)
                assert not page.is_visible("#etat-direct"), f"état affiché : {page.inner_text('#etat-direct')}"  # plus d'« écoute »/« parle »
                page.screenshot(path=str(sortie / f"{nom}_{fmt}_parle.png"))
                notes.append("relais : charles7 fr ; visage animé")
                page.wait_for_function(f"({compter})('fin_reponse') > 0", timeout=20000, polling=100)
                page.wait_for_function("!document.getElementById('t-visage').classList.contains('parle') && "
                                       "window.__tableau.visage.paused", timeout=5000, polling=50)
                assert not page.is_visible("#etat-direct"), "état affiché au silence"
                notes.append("visage caché au silence")
                page.click("#parler")  # « Arrêter »
                page.wait_for_timeout(300)
                assert not page.evaluate("window.__tableau.conv.actif") and page.inner_text("#parler") == "Parler", "arrêt"
                notes.append("arrêt")
                # « À propos » en surimpression (2026-12-11) : trois flèches (6 traits) sur l'œuvre ; un clic sur le voile
                # ferme. Bug du 2026-12-09 : un retour à l'accueil doit aussi le fermer (retour déclenché par le script,
                # le bouton étant caché sous la surimpression).
                page.click("#b-apropos")
                page.wait_for_selector("#apropos", state="visible", timeout=3000)
                assert page.evaluate("document.querySelectorAll('#ap-fleches path').length") == 6, "flèches de « À propos »"
                assert page.get_attribute("#b-apropos", "aria-expanded") == "true", "aria-expanded ouvert"
                page.mouse.click(taille["width"] // 2, 5 + taille["height"] // 3)
                assert not page.is_visible("#apropos") and page.get_attribute("#b-apropos", "aria-expanded") == "false", "fermé par un clic"
                page.click("#b-apropos")
                page.wait_for_selector("#apropos", state="visible", timeout=3000)
                page.evaluate("document.getElementById('retour').click()")
                assert page.is_visible("#accueil"), "retour à l'accueil"
                assert not page.is_visible("#apropos"), "« À propos » resté ouvert"
                assert page.get_attribute("#b-apropos", "aria-expanded") == "false", "aria-expanded du bouton « À propos »"
                ouvrir(page, "#o-charles7")
                notes.append("« À propos » fermé au retour")
                # Les autres tableaux : même vue, leur image, leur visage, leur nom envoyé au relais.
                for o, peintre in (("pisanello", "Pisanello"), ("fayoum_homme", "Fayoum, homme"), ("fayoum_femme", "manteau bleu")):
                    page.click("#retour")
                    assert page.evaluate(f"getComputedStyle(document.querySelector('#o-{o} svg')).display") != "none"
                    ouvrir(page, f"#o-{o}")
                    page.wait_for_function("document.getElementById('t-image').complete && "
                                           f"document.getElementById('t-image').src.includes('{o}/') && "
                                           "document.getElementById('t-image').naturalWidth > 0", timeout=10000)
                    img = page.locator("#t-image").bounding_box()
                    vis = page.locator("#t-visage").bounding_box()
                    pos = json.loads((RACINE / f"site/tableaux/{o}/visage.json").read_text())
                    ecart = max(abs(vis["x"] - img["x"] - pos["x"] / pos["largeur"] * img["width"]),
                                abs(vis["y"] - img["y"] - pos["y"] / pos["hauteur"] * img["height"]),
                                abs(vis["width"] - pos["cote"] / pos["largeur"] * img["width"]))
                    assert ecart < 1.5, f"{o} : carré du visage mal placé ({ecart:.1f} px)"
                    assert peintre in page.inner_text("#t-legende"), f"{o} : légende"
                    n = len(recus)
                    page.click("#parler")
                    for _ in range(200):  # le journal garde la conversation précédente : on attend le faux relais
                        if len(recus) > n:
                            break
                        page.wait_for_timeout(100)
                    assert len(recus) > n and recus[n].get("oeuvre") == o, f"début reçu : {recus[n:]}"
                    page.wait_for_function("document.getElementById('t-visage').classList.contains('parle') && "
                                           f"window.__tableau.visage.src.includes('{o}/parle_') && "
                                           "!window.__tableau.visage.paused && window.__tableau.visage.currentTime > 0.5",
                                           timeout=10000, polling=50)
                    page.screenshot(path=str(sortie / f"{nom}_{fmt}_{o}_parle.png"))
                    page.click("#parler")
                    page.wait_for_timeout(500)
                    notes.append(f"{o} : visage à {ecart:.1f} px, relais « {o} », visage animé")
                # Retour, puis le buste : inchangé.
                page.click("#retour")
                assert page.is_visible("#accueil"), "retour"
                page.wait_for_function("window.__pret === true", timeout=120000, polling=500)
                ouvrir(page, "#buste")
                page.wait_for_selector("#parler", state="visible", timeout=10000)
                n = len(recus)
                page.click("#parler")
                page.wait_for_function("window.__direct.journal.some((e) => e[1] === 'pret')", timeout=20000, polling=100)
                assert recus[n].get("oeuvre") == "buste", f"début reçu : {recus[n]}"
                page.wait_for_function("!window.__video.paused && window.__video.muted && window.__video.currentTime > 0.5",
                                       timeout=10000, polling=50)
                page.screenshot(path=str(sortie / f"{nom}_{fmt}_buste.png"))
                page.click("#parler")
                page.wait_for_timeout(500)  # laisser la conversation se fermer avant de changer de page
                notes.append("buste : relais « buste », visage animé")
                # Anglais, langue par défaut depuis le 2026-12-09 (adresse sans « langue= »).
                n = len(recus)
                page.goto(f"{HOTE}/site/index.html?ecran=charles7&{R}")
                page.wait_for_selector("#tableau", state="visible", timeout=10000)
                assert "King of France" in page.inner_text("#t-legende") and page.inner_text("#parler") == "Talk", "anglais"
                assert page.evaluate("document.documentElement.lang") == "en", "anglais par défaut"
                # « À propos » en anglais, fermé par Échap.
                page.click("#b-apropos")
                page.wait_for_selector("#apropos", state="visible", timeout=3000)
                texte = page.inner_text("#apropos")
                assert "Three Kyutai models bring this work to life" in texte and "Credits" in texte and "Crédits" not in texte                     and "Pocket TTS" in texte, "« À propos » en anglais"
                page.keyboard.press("Escape")
                assert not page.is_visible("#apropos"), "Échap ferme « À propos »"
                page.click("#parler")
                page.wait_for_function(f"({compter})('pret') > 0", timeout=20000, polling=100)
                assert recus[n].get("langue") == "en" and recus[n].get("oeuvre") == "charles7", f"début reçu : {recus[n]}"
                page.click("#parler")
                page.wait_for_timeout(500)
                notes.append("anglais par défaut")
                # Questions visibles d'emblée au-dessus de « ou Parler » (2026-12-10) : sans micro ; cachées pendant le
                # bonjour et la conversation, de retour après « Arrêter ».
                page.goto(f"{HOTE}/site/index.html?langue=fr&ecran=charles7&{R}")
                page.wait_for_selector("#tableau", state="visible", timeout=10000)
                assert page.evaluate("document.querySelectorAll('#questions button').length") == 2, "questions absentes à l'ouverture"
                assert page.is_visible("#ou") and page.inner_text("#ou") == "ou", "« ou » absent"
                n = len(recus)
                page.click("#questions button")
                page.wait_for_function("window.__tableau.reponse && !window.__tableau.visage.paused && "
                                       "!window.__tableau.visage.muted && window.__tableau.visage.currentTime > 0.3",
                                       timeout=15000, polling=50)
                assert not page.evaluate("window.__tableau.conv.flux") and len(recus) == n, "micro ou relais sollicités par une question"
                page.screenshot(path=str(sortie / f"{nom}_{fmt}_questions.png"))
                page.click("#parler")  # premier « Parler » : bonjour, puis conversation
                assert not page.is_visible("#questions") and not page.is_visible("#ou"), "questions pendant le bonjour"
                page.wait_for_function(f"({compter})('pret') > 0 && window.__tableau.conv.actif", timeout=30000, polling=100)
                assert not page.is_visible("#questions") and not page.is_visible("#ou"), "questions pendant la conversation"
                page.click("#parler")  # « Arrêter »
                page.wait_for_timeout(500)
                assert page.evaluate("document.querySelectorAll('#questions button').length") == 2                     and page.is_visible("#ou"), "questions après « Arrêter »"
                notes.append("questions visibles, « ou Parler » : sans micro, cachées pendant bonjour et conversation")
                # Le buste : quatre questions d'emblée, en anglais « or ».
                page.goto(f"{HOTE}/site/index.html?langue=en&ecran=scene&{R}")
                page.wait_for_function("window.__pret === true", timeout=120000, polling=500)
                assert page.evaluate("document.querySelectorAll('#questions button').length") == 4, "buste : 4 questions"
                assert page.inner_text("#ou") == "or", "buste : « or » absent"
                page.click("#questions button")
                page.wait_for_function("!window.__video.paused && !window.__video.muted && window.__video.currentTime > 0.3",
                                       timeout=15000, polling=50)
                assert not page.evaluate("window.__direct.flux"), "buste : micro demandé par une question"
                page.screenshot(path=str(sortie / f"{nom}_{fmt}_buste_questions.png"))
                page.goto("about:blank")
                notes.append("buste : 4 questions, « or »")
                # Bonjour au premier « Parler » (2026-12-09) : rien à l'ouverture du tableau.
                page.goto(f"{HOTE}/site/index.html?langue=fr&{R}")
                ouvrir(page, "#o-charles7")
                page.wait_for_selector("#tableau", state="visible", timeout=10000)
                page.wait_for_timeout(2500)
                assert not page.evaluate("window.__tableau.salue") and page.evaluate("window.__tableau.visage.paused"),                     "bonjour sans « Parler »"
                notes.append("pas de bonjour à l'ouverture")
                # « Parler » : le bonjour, avec le son ; pas de conversation pendant ; puis la conversation s'ouvre.
                n = len(recus)
                page.click("#parler")
                page.wait_for_function("window.__tableau.salue && !window.__tableau.visage.paused && "
                                       "!window.__tableau.visage.muted && window.__tableau.visage.currentTime > 0.5 && "
                                       "document.getElementById('t-visage').classList.contains('parle') && "
                                       "window.__tableau.visage.src.includes('salut_fr')", timeout=10000, polling=50)
                assert page.inner_text("#parler") == "Arrêter", f"bouton pendant le bonjour : {page.inner_text('#parler')}"
                assert not page.evaluate("window.__tableau.conv.actif") and len(recus) == n, "conversation ouverte pendant le bonjour"
                page.screenshot(path=str(sortie / f"{nom}_{fmt}_salut.png"))
                page.wait_for_function(f"({compter})('pret') > 0 && window.__tableau.conv.actif", timeout=30000, polling=100)
                assert len(recus) == n + 1 and not page.evaluate("window.__tableau.salue"), "conversation après le bonjour"
                page.click("#parler")  # « Arrêter »
                page.wait_for_timeout(500)
                notes.append("« Parler » : bonjour puis conversation")
                # « Parler » de nouveau : pas de second bonjour.
                n = len(recus)
                page.click("#parler")
                page.wait_for_timeout(300)
                assert not page.evaluate("window.__tableau.salue"), "second bonjour"
                for _ in range(100):
                    if len(recus) > n:
                        break
                    page.wait_for_timeout(100)
                assert len(recus) == n + 1, "conversation directe au second « Parler »"
                page.click("#parler")
                page.wait_for_timeout(500)
                notes.append("pas de second bonjour")
                # « Arrêter » pendant le bonjour : ni bonjour ni conversation.
                page.goto(f"{HOTE}/site/index.html?langue=fr&ecran=pisanello&{R}")
                page.wait_for_selector("#tableau", state="visible", timeout=10000)
                n = len(recus)
                page.click("#parler")
                page.wait_for_function("window.__tableau.salue && !window.__tableau.visage.paused", timeout=10000, polling=50)
                page.click("#parler")
                page.wait_for_timeout(2500)
                assert not page.evaluate("window.__tableau.salue") and page.evaluate("window.__tableau.visage.paused")                     and not page.evaluate("window.__tableau.conv.actif") and len(recus) == n                     and page.inner_text("#parler") == "Parler", "« Arrêter » pendant le bonjour"
                notes.append("bonjour coupé par « Arrêter »")
                # Buste, par lien direct : « Parler » -> bonjour avec le son, puis la conversation.
                page.goto(f"{HOTE}/site/index.html?langue=fr&ecran=scene&{R}")
                page.wait_for_function("window.__pret === true", timeout=120000, polling=500)
                n = len(recus)
                page.click("#parler")
                page.wait_for_function("window.__salutBuste() && window.__video.src.includes('salut_fr') && "
                                       "!window.__video.paused && !window.__video.muted && window.__video.currentTime > 0.5",
                                       timeout=10000, polling=50)
                assert not page.evaluate("window.__direct.actif") and len(recus) == n, "buste : conversation pendant le bonjour"
                page.wait_for_function("window.__direct.journal.some((e) => e[1] === 'pret')", timeout=30000, polling=100)
                assert recus[n].get("oeuvre") == "buste" and not page.evaluate("window.__salutBuste()"), "buste : conversation après le bonjour"
                page.click("#parler")
                page.wait_for_timeout(500)
                page.goto("about:blank")
                notes.append("buste : bonjour puis conversation")
                # Erreur d'Unmute pendant la conversation (2026-12-09) : message de la page, pas le texte d'Unmute.
                ERREUR_UNMUTE.append(1)
                try:
                    page.goto(f"{HOTE}/site/index.html?langue=fr&ecran=charles7&{R}")
                    page.wait_for_selector("#tableau", state="visible", timeout=10000)
                    page.click("#parler")
                    page.wait_for_function("document.getElementById('etat-direct').textContent.includes('incident')",
                                           timeout=30000, polling=100)
                    texte = page.inner_text("#etat-direct")
                    assert "Complain" not in texte and "Kyutai" not in texte, f"message d'erreur : {texte}"
                    page.click("#parler")  # arrêter avant de quitter (Firefox signale sinon « Navigated away »)
                    page.wait_for_timeout(500)
                finally:
                    ERREUR_UNMUTE.clear()
                    page.goto("about:blank")
                notes.append("erreur d'Unmute : message de la page")
                # Relais injoignable.
                page.goto(f"{HOTE}/site/index.html?langue=fr&ecran=charles7&relais={INJOIGNABLE}")
                page.wait_for_selector("#tableau", state="visible", timeout=10000)
                page.click("#parler")
                page.wait_for_function("document.getElementById('etat-direct').textContent.includes('indisponible')",
                                       timeout=30000, polling=100)
                # Depuis le 2026-12-08, les tableaux ont des réponses enregistrées : 2 questions en secours.
                n_questions = page.evaluate("document.querySelectorAll('#questions button').length")
                assert n_questions == 2 and page.inner_text("#parler") == "Parler", f"secours : {n_questions} questions"
                notes.append("relais absent : message, 2 questions")
            except Exception as e:
                ok = False
                notes.append(f"ÉCHEC : {(str(e).splitlines() or [repr(e)])[0]} ({e.__traceback__.tb_lineno})")
            erreurs[:] = [e for e in erreurs if "localhost:8799" not in e]  # échec attendu du relais absent
            absents = [a for a in absents if "favicon" not in a]
            print(f"{nom:8} {fmt:9} {' ; '.join(notes)} ; erreurs console : {len(erreurs)} ; fichiers absents : {len(absents)}")
            for e in erreurs + absents:
                print("   ERREUR :", e)
            echecs += (not ok) + len(erreurs) + len(absents)
            page.close()
        nav.close()
print(f"Échecs et erreurs : {echecs}")
sys.exit(1 if echecs else 0)

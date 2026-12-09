"""Teste la conversation en direct de la page (« Parler au buste ») avec Playwright, bureau et téléphone.

Il faut : Unmute et le relais en marche sur la machine de la carte graphique, et le tunnel
    ssh -N -L 8765:localhost:8767 root@51.159.143.186   (relais sur le port 8767 de la L40S depuis le 2026-12-07)
- Chromium : micro simulé par un fichier (MICRO.wav : silence, une question, puis une autre qui coupe la réponse).
  Vérifie : connexion, salutation jouée, visage animé (vidéo AURA muette), réponse, interruption, fin.
- Firefox : micro simulé par un son de test (pas de parole). Vérifie : connexion, salutation, visage animé, fin.
- Les deux : accueil -> clic sur le buste -> scène, sans réponses enregistrées au départ ; relais injoignable ->
  message et les quatre réponses enregistrées en secours.
Relève les erreurs de console.

    uv run --system-certs --with playwright python outils/tests/tester_direct.py SORTIE_DOSSIER MICRO.wav

Code de sortie 1 en cas d'échec ou d'erreurs de console.
"""

import mimetypes
import os
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

RACINE = Path(__file__).resolve().parents[2]
HOTE = "http://localhost:8123"  # « localhost » : le navigateur autorise le micro
FORMATS = {"bureau": {"width": 1280, "height": 800}, "telephone": {"width": 390, "height": 844}}


# Pages fournies par Playwright (comme les autres tests). Chromium tient alors la page pour non locale et
# lui interdit de joindre le relais sur localhost (ERR_BLOCKED_BY_LOCAL_NETWORK_ACCESS_CHECKS) : on désactive
# cette vérification pour le test. En usage réel, la page est servie depuis localhost et n'est pas bloquée.
# (Un vrai serveur Python a été essayé : coupures de connexion intermittentes sous Windows, voir CARNET.md.)
def servir(route):
    chemin = route.request.url[len(HOTE):].split("?")[0].lstrip("/")
    f = (RACINE / chemin).resolve()
    if RACINE not in f.parents or not f.is_file():
        route.fulfill(status=404)
        return
    route.fulfill(status=200, body=f.read_bytes(), content_type=mimetypes.guess_type(f.name)[0] or "application/octet-stream")


sortie, micro = Path(sys.argv[1]), Path(sys.argv[2]).resolve()
sortie.mkdir(parents=True, exist_ok=True)
# Relais absent pour le secours. Le navigateur note toujours l'échec de connexion dans la console : attendu.
INJOIGNABLE = "ws://localhost:8799"
# Clé d'accès du relais (variable CLE_ACCES, comme sur le serveur ; vide si le relais n'en demande pas).
CLE = os.environ.get("CLE_ACCES", "")
compter = "(t) => window.__direct.journal.filter((e) => e[1] === t).length"
echecs = 0
with sync_playwright() as pw:
    for nom in ("chromium", "firefox"):
        if nom == "chromium":
            nav = pw.chromium.launch(args=["--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream",
                                           f"--use-file-for-fake-audio-capture={micro}",
                                           "--autoplay-policy=no-user-gesture-required",
                                           "--disable-features=LocalNetworkAccessChecks"])
        else:
            nav = pw.firefox.launch(firefox_user_prefs={"media.navigator.streams.fake": True,
                                                        "media.navigator.permission.disabled": True,
                                                        "media.autoplay.default": 0})
        for fmt, taille in FORMATS.items():
            page = nav.new_page(viewport=taille)
            page.route(f"{HOTE}/**", servir)
            erreurs = []
            page.on("console", lambda m: erreurs.append(m.text) if m.type == "error" else None)
            page.on("pageerror", lambda e: erreurs.append(str(e)))
            page.goto(f"{HOTE}/site/index.html?langue=fr&cle={CLE}")
            page.wait_for_function("window.__pret === true", timeout=120000, polling=500)
            ok, notes = True, []
            try:
                assert page.is_visible("#accueil") and not page.is_visible("#parler"), "accueil absent au départ"
                page.click("#buste")
                page.wait_for_selector("#parler", state="visible", timeout=10000)
                depart = page.evaluate("document.querySelectorAll('#questions button').length")
                assert depart == 0, f"{depart} réponses enregistrées au départ au lieu de 0"
                notes.append("accueil -> scène")
                page.click("#parler")
                page.wait_for_function(f"({compter})('pret') > 0", timeout=20000, polling=100)
                notes.append("connecté")
                # Première réponse : l'œuvre ne parle plus en premier (Unmute modifié, 2026-12-07) : elle répond à la
                # parole du micro simulé (Chromium), ou relance après 10 s de silence (Firefox). Le visage s'anime.
                page.wait_for_function("window.__direct.sources.size > 0", timeout=40000, polling=50)
                # Réponse parfois très courte (« Je suis là. ») ou coupée : on vérifie que la vidéo muette a joué.
                page.wait_for_function("window.__video.muted && window.__video.played.length > 0 && window.__video.currentTime > 0",
                                       timeout=10000, polling=50)
                notes.append("première réponse, visage animé")
                page.screenshot(path=str(sortie / f"{nom}_{fmt}_parle.png"))
                page.wait_for_function(f"({compter})('fin_reponse') > 0", timeout=30000, polling=100)
                page.wait_for_function("window.__video.paused", timeout=5000, polling=50)
                notes.append("visage fixe au silence")
                if nom == "chromium":
                    page.wait_for_function(f"({compter})('interrompue') > 0 && ({compter})('fin_reponse') > 1",
                                           timeout=60000, polling=100)
                    notes.append(f"réponse et interruption ({len(page.evaluate('window.__direct.journal'))} événements)")
                sous_titre = page.inner_text("#etat-direct")
                page.screenshot(path=str(sortie / f"{nom}_{fmt}_fin.png"))
                page.click("#parler")  # « Arrêter »
                page.wait_for_timeout(500)
                boutons = page.evaluate("document.querySelectorAll('#questions button').length")
                actif = page.evaluate("window.__direct.actif")
                ok = boutons == 0 and not actif and page.inner_text("#parler") == "Parler"
                notes.append(f"terminé, {boutons} boutons")
                # Secours : relais injoignable -> réponses enregistrées.
                page.goto(f"{HOTE}/site/index.html?langue=fr&ecran=scene&relais={INJOIGNABLE}")
                page.wait_for_function("window.__pret === true", timeout=120000, polling=500)
                page.click("#parler")
                page.wait_for_function("document.querySelectorAll('#questions button').length === 4", timeout=10000, polling=100)
                message = page.inner_text("#etat-direct")
                ok = ok and "indisponible" in message
                notes.append(f"secours : « {message[:40]}… », 4 réponses")
                erreurs[:] = [e for e in erreurs if "localhost:8799" not in e]  # échec attendu du relais absent
                print(f"{nom:8} {fmt:9} {' ; '.join(notes)} ; état « {sous_titre} » ; erreurs console : {len(erreurs)}")
            except Exception as e:
                ok = False
                print(f"{nom:8} {fmt:9} ÉCHEC après {notes} : {str(e).splitlines()[0]} ; "
                      f"journal {page.evaluate('window.__direct.journal.map((e) => e[1])')}")
            erreurs[:] = [e for e in erreurs if "localhost:8799" not in e]
            for e in erreurs:
                print("   ERREUR :", e)
            echecs += (not ok) + len(erreurs)
            page.close()
        nav.close()
print(f"Échecs et erreurs : {echecs}")
sys.exit(1 if echecs else 0)

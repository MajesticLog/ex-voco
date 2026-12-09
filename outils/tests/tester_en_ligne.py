"""Test du site en ligne (ts.net, ou le Space avec son adresse), dans Chromium et Firefox, bureau et téléphone.

Usage : uv run --system-certs --with playwright python outils/tests/tester_en_ligne.py DOSSIER [adresse]
adresse : https://ex-voco.tailabaf03.ts.net par défaut (Space : https://potiron-ex-voco.static.hf.space).
Avec CLE_ACCES définie, la page reçoit ?cle=… et on vérifie que la conversation démarre (« pret ») ; sans clé, que le secours s'affiche.
Vérifie : accueil, buste 3D (glb chargé depuis /3D/), un tableau, aucun fichier absent, aucune erreur console
(hors échec attendu du relais quand il est injoignable).
"""

import os
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

sortie = Path(sys.argv[1]); sortie.mkdir(parents=True, exist_ok=True)
ADRESSE = (sys.argv[2] if len(sys.argv) > 2 else "https://ex-voco.tailabaf03.ts.net").rstrip("/")
CLE = os.environ.get("CLE_ACCES", "")
FORMATS = {"bureau": {"width": 1280, "height": 800}, "telephone": {"width": 390, "height": 844}}
echecs = 0
with sync_playwright() as pw:
    for nom in ("chromium", "firefox"):
        if nom == "chromium":
            nav = pw.chromium.launch(args=["--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream"])
        else:
            nav = pw.firefox.launch(firefox_user_prefs={"media.navigator.streams.fake": True,
                                                        "media.navigator.permission.disabled": True})
        for fmt, taille in FORMATS.items():
            page = nav.new_page(viewport=taille)
            erreurs, absents = [], []
            page.on("console", lambda m: erreurs.append(m.text) if m.type == "error" else None)
            page.on("pageerror", lambda e: erreurs.append(str(e)))
            page.on("response", lambda r: absents.append(r.url) if r.status >= 400 else None)
            notes, ok = [], True
            try:
                page.goto(f"{ADRESSE}/?ecran=scene" + (f"&cle={CLE}" if CLE else ""))
                page.wait_for_function("window.__pret === true", timeout=120000, polling=500)
                notes.append("buste 3D chargé")
                page.screenshot(path=str(sortie / f"{nom}_{fmt}_buste.png"))
                page.click("#parler")
                if CLE:
                    page.wait_for_function("window.__direct.journal.some((e) => e[1] === 'pret')", timeout=30000)
                    notes.append("conversation prête")
                    page.click("#parler")
                else:
                    page.wait_for_function("document.querySelectorAll('#questions button').length === 4", timeout=60000)
                    notes.append(f"secours : « {page.inner_text('#etat-direct')[:45]}… »")
                page.goto(f"{ADRESSE}/?ecran=charles7")
                page.wait_for_function("document.getElementById('t-image').complete && "
                                       "document.getElementById('t-image').naturalWidth > 0", timeout=30000)
                notes.append("tableau affiché")
                page.screenshot(path=str(sortie / f"{nom}_{fmt}_tableau.png"))
            except Exception as e:
                ok = False
                notes.append(f"ÉCHEC : {str(e).splitlines()[0]}")
            # Relais injoignable (sans clé, ou port fermé) : le navigateur note l'échec de connexion, attendu.
            erreurs = [e for e in erreurs if "relais" not in e and "WebSocket" not in e and "websocket" not in e.lower()]
            print(f"{nom:8} {fmt:9} {' ; '.join(notes)} ; erreurs console : {len(erreurs)} ; fichiers absents : {len(absents)}")
            for e in erreurs + absents:
                print("   ", e)
            echecs += (not ok) + len(erreurs) + len(absents)
            page.close()
        nav.close()
print(f"Échecs et erreurs : {echecs}")
sys.exit(1 if echecs else 0)

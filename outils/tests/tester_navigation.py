"""Teste les bornes de la navigation de la page du musée (Chromium et Firefox, format bureau) avec Playwright :
glisser fort à gauche, à droite, en haut, en bas, molette en avant et en arrière, puis relève l'angle,
la distance et la hauteur de la caméra. Ils doivent rester dans la zone (±45°, 0,8 à 2,5 m, angle vertical 78 à 92°).

    uv run --system-certs --with playwright python outils/tests/tester_navigation.py

Code de sortie 1 si une borne est dépassée ou s'il y a des erreurs de console.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.sync_api import sync_playwright  # noqa: E402

RACINE = Path(__file__).resolve().parents[2]
HOTE = "http://projet.local"


def servir(route):
    import mimetypes
    chemin = route.request.url[len(HOTE):].split("?")[0].lstrip("/")
    f = (RACINE / chemin).resolve()
    if RACINE not in f.parents or not f.is_file():
        route.fulfill(status=404)
        return
    route.fulfill(status=200, body=f.read_bytes(), content_type=mimetypes.guess_type(f.name)[0] or "application/octet-stream")


ETAT = """() => { const c = window.__controles; return {
  azimut: c.getAzimuthalAngle() * 180 / Math.PI, polaire: c.getPolarAngle() * 180 / Math.PI,
  distance: c.getDistance(), oeil: c.object.position.y }; }"""
echecs = 0
with sync_playwright() as pw:
    for nom in ("chromium", "firefox"):
        nav = getattr(pw, nom).launch()
        page = nav.new_page(viewport={"width": 1280, "height": 800})
        page.route(f"{HOTE}/**", servir)
        erreurs = []
        page.on("console", lambda m: erreurs.append(m.text) if m.type == "error" else None)
        page.on("pageerror", lambda e: erreurs.append(str(e)))
        page.goto(f"{HOTE}/site/index.html?langue=fr&ecran=scene")  # sans l'accueil par-dessus
        page.wait_for_function("window.__pret === true", timeout=120000, polling=500)
        def glisser(x0, y0, x1, y1, fois=4):
            # gestes répétés, toujours dans la fenêtre (Firefox gère mal un glisser qui en sort)
            for _ in range(fois):
                page.mouse.move(x0, y0)
                page.mouse.down()
                page.mouse.move(x1, y1, steps=15)
                page.mouse.up()

        def molette(dy):
            page.mouse.move(640, 400)  # la molette agit sous la souris : au centre de la page
            for _ in range(25):
                page.mouse.wheel(0, dy)
                page.wait_for_timeout(30)

        gestes = {
            "glisser à gauche": lambda: glisser(1200, 400, 80, 400),
            "glisser à droite": lambda: glisser(80, 400, 1200, 400),
            "glisser en haut": lambda: glisser(640, 780, 640, 20),
            "glisser en bas": lambda: glisser(640, 20, 640, 780),
            "molette en avant": lambda: molette(-300),
            "molette en arrière": lambda: molette(300),
        }
        for geste, faire in gestes.items():
            faire()
            page.wait_for_timeout(1500)  # laisse l'amortissement finir
            e = page.evaluate(ETAT)
            ok = (abs(e["azimut"]) <= 45.01 and 0.799 <= e["distance"] <= 2.501 and 77.99 <= e["polaire"] <= 92.01)
            echecs += not ok
            print(f"{nom:8} {geste:20} azimut {e['azimut']:6.1f}°  polaire {e['polaire']:5.1f}°  distance {e['distance']:4.2f} m  œil {e['oeil']:4.2f} m  {'ok' if ok else 'HORS ZONE'}")
        page.screenshot(path=str(RACINE / f"essais/etape2/2.2/{nom}_apres_gestes.png"))
        print(f"{nom} erreurs console : {len(erreurs)}")
        echecs += len(erreurs)
        nav.close()
sys.exit(1 if echecs else 0)

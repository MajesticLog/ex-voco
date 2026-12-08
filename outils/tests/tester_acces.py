"""Test des règles d'accès du relais (2026-12-08) : clé et nombre de conversations simultanées.

Usage : CLE_ACCES=… uv run --system-certs --with websockets python outils/tests/tester_acces.py [adresse]
adresse : ws://localhost:8765 (tunnel, par défaut) ou wss://…/relais (en ligne).
Vérifie : sans clé -> refus « cle » ; clé fausse -> refus « cle » ; bonne clé -> « pret » ;
avec MAX conversations ouvertes (2), la suivante -> refus « occupe », puis acceptée quand une se ferme.
"""

import asyncio
import json
import os
import sys

import websockets

ADRESSE = sys.argv[1] if len(sys.argv) > 1 else "ws://localhost:8765"
CLE = os.environ["CLE_ACCES"]
MAX = int(os.environ.get("MAX_CONVERSATIONS", "2"))


async def ouvrir(cle):
    """Ouvre une conversation ; rend (connexion, premier message reçu)."""
    url = ADRESSE + (f"?cle={cle}" if cle is not None else "")
    ws = await websockets.connect(url, max_size=None)
    await ws.send(json.dumps({"type": "debut", "langue": "fr", "oeuvre": "charles7"}))
    while True:
        m = await asyncio.wait_for(ws.recv(), 30)
        if isinstance(m, str):
            return ws, json.loads(m)


async def main():
    echecs = 0

    def verifier(nom, recu, attendu):
        nonlocal echecs
        ok = recu.get("type") == attendu if attendu == "pret" else recu.get("code") == attendu
        echecs += not ok
        print(f"{'ok   ' if ok else 'ÉCHEC'} {nom} : {recu}")

    for nom, cle in (("sans clé", None), ("clé fausse", "x" + CLE)):
        ws, m = await ouvrir(cle)
        verifier(nom, m, "cle")
        await ws.close()
    ouvertes = []
    for i in range(MAX):
        ws, m = await ouvrir(CLE)
        verifier(f"conversation {i + 1}/{MAX}", m, "pret")
        ouvertes.append(ws)
    ws, m = await ouvrir(CLE)
    verifier(f"conversation {MAX + 1} (au-delà)", m, "occupe")
    await ws.close()
    await ouvertes.pop().close()
    await asyncio.sleep(1)
    ws, m = await ouvrir(CLE)
    verifier("après une fermeture", m, "pret")
    ouvertes.append(ws)
    for ws in ouvertes:
        await ws.close()
    print(f"Échecs : {echecs}")
    sys.exit(1 if echecs else 0)


asyncio.run(main())

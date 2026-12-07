"""Teste le relais comme le ferait la page : son brut en temps réel, puis interruption.

    uv run --with sphn==0.2.* --with websockets --with numpy python tester_relais.py Q1.wav Q2.wav [fr|en] [OEUVRE]
OEUVRE : « buste » par défaut, ou « charles7 » (le relais choisit la consigne et la voix).
Adresse du relais : variable RELAIS (ws://127.0.0.1:8765 par défaut ; sur la L40S, ws://127.0.0.1:8767).
Q1 est posée, puis Q2 coupe la réponse 2 s après son début. Écrit statue.wav (voix reçue) et
affiche les événements avec leur heure.
"""

import asyncio
import json
import os
import sys
import time

import numpy as np
import sphn
import websockets

SR, TRAME = 24000, 1920


def lire(chemin):
    a, _ = sphn.read(chemin, sample_rate=SR)
    return (np.clip(a[0], -1, 1) * 32767).astype(np.int16)


async def main(q1, q2, langue, oeuvre):
    t0 = time.monotonic()
    t = lambda: round(time.monotonic() - t0, 2)
    recu, evts = [], []
    etat = {"parle": None, "derniere": None}
    a_envoyer = asyncio.Queue()
    async with websockets.connect(os.environ.get("RELAIS", "ws://127.0.0.1:8765"), max_size=None) as ws:
        await ws.send(json.dumps({"type": "debut", "langue": langue, "oeuvre": oeuvre}))

        async def emettre():
            n, courant = 0, np.zeros(0, np.int16)
            while True:
                if courant.size == 0 and not a_envoyer.empty():
                    courant = a_envoyer.get_nowait()
                trame, courant = courant[:TRAME], courant[TRAME:]
                await ws.send(np.pad(trame, (0, TRAME - trame.size)).tobytes())
                n += 1
                await asyncio.sleep(max(0, n * TRAME / SR - (time.monotonic() - t0)))

        async def recevoir():
            async for m in ws:
                if isinstance(m, bytes):
                    recu.append(np.frombuffer(m, np.int16))
                    etat["derniere"] = t()
                    if etat["parle"] is None:
                        etat["parle"] = t()
                        evts.append((t(), "audio_statue"))
                else:
                    d = json.loads(m)
                    if d["type"] in ("texte", "ecoute"):
                        continue
                    evts.append((t(), d["type"]))
                    if d["type"] in ("fin_reponse", "interrompue"):
                        etat["parle"] = None

        taches = [asyncio.create_task(emettre()), asyncio.create_task(recevoir())]
        # salutation de la statue, puis Q1
        while not any(e[1] == "fin_reponse" for e in evts):
            await asyncio.sleep(0.05)
        await asyncio.sleep(1)
        await a_envoyer.put(lire(q1)); evts.append((t(), "Q1 envoyée"))
        await asyncio.sleep(1)
        etat["parle"] = None
        while etat["parle"] is None:
            await asyncio.sleep(0.02)
        await asyncio.sleep(2)
        await a_envoyer.put(lire(q2)); evts.append((t(), "Q2 envoyée (interruption)"))
        await asyncio.sleep(15)
        for x in taches:
            x.cancel()
    sphn.write_wav("statue.wav", np.concatenate(recu).astype(np.float32) / 32768, SR)
    for e in evts:
        print(*e)
    print(f"voix reçue : {sum(len(r) for r in recu) / SR:.1f} s")


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "fr",
                     sys.argv[4] if len(sys.argv) > 4 else "buste"))

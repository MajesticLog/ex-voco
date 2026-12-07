"""Relais entre la page du musée et Unmute : son brut côté page, Opus côté Unmute.

Pourquoi : Unmute échange du son compressé en Opus ; le navigateur ne sait pas l'encoder sans
bibliothèque. Le relais fait la conversion, la page n'a besoin d'aucune dépendance.

Lancé sur la machine de la carte graphique (hors des conteneurs) :
    uv run --with sphn==0.2.* --with websockets --with numpy python relais.py
Écoute sur 127.0.0.1:8765 (accès par tunnel SSH). Une conversation par connexion.

Protocole page <-> relais (WebSocket) :
- page -> relais, texte : {"type": "debut", "langue": "fr"|"en", "oeuvre": "buste"|"charles7"} une fois
  au départ (« oeuvre » absent : le buste ; œuvre hors de la liste OEUVRES : erreur, conversation refusée) ;
- page -> relais, binaire : son du micro, int16 mono 24 kHz (paquets de 1920 échantillons conseillés) ;
- relais -> page, binaire : voix de la statue, int16 mono 24 kHz ;
- relais -> page, texte : {"type": "pret"}, {"type": "texte", "delta": "..."}, {"type": "fin_reponse"},
  {"type": "interrompue"}, {"type": "ecoute", "delta": "..."} (transcription du visiteur),
  {"type": "erreur", "message": "..."}.
"""

import asyncio
import base64
import json
import logging
import os
import sys
from pathlib import Path

import numpy as np
import sphn
import websockets

SR = 24000
TRAME = 1920
UNMUTE = os.environ.get("UNMUTE_URL", "ws://127.0.0.1:80/api/v1/realtime")
CONSIGNE = Path(os.environ.get("CONSIGNE", "/root/statues/instructions.md"))
# Consignes des autres œuvres : copies de personnage/consignes/*.md (assemblées par outils/personnage/assembler.py).
CONSIGNES = Path(os.environ.get("CONSIGNES", "/root/statues/consignes"))
# Liste fixée : la page ne choisit qu'un nom d'œuvre, jamais un chemin de fichier ni une voix.
OEUVRES = {
    "buste": (CONSIGNE, "cml-tts/fr/1406_1028_000009-0003_enhanced.wav"),
    "charles7": (CONSIGNES / "charles7.md", "cml-tts/fr/4193_3103_000004-0001_enhanced.wav"),
    "mostaert": (CONSIGNES / "mostaert.md", "cml-tts/fr/9834_9697_000150-0003_enhanced.wav"),  # voix choisie par Zoé, 2026-12-07
    "pisanello": (CONSIGNES / "pisanello.md", "cml-tts/fr/12205_11650_000004-0002_enhanced.wav"),
    "fayoum_homme": (CONSIGNES / "fayoum_homme.md", "cml-tts/fr/4482_3103_000063-0001_enhanced.wav"),
    "fayoum_femme": (CONSIGNES / "fayoum_femme.md", "cml-tts/fr/7591_6742_000149-0002_enhanced.wav"),  # idem
}

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
log = logging.getLogger("relais")


def consigne(chemin: Path) -> str:
    return chemin.read_text(encoding="utf-8").split("\n---\n", 1)[1].strip()


async def conversation(page):
    debut = json.loads(await page.recv())
    langue = "en" if debut.get("langue") == "en" else "fr"
    oeuvre = debut.get("oeuvre", "buste")
    if oeuvre not in OEUVRES:
        log.info("œuvre inconnue refusée : %r", oeuvre)
        await page.send(json.dumps({"type": "erreur", "message": "œuvre inconnue"}))
        return
    chemin, voix = OEUVRES[oeuvre]
    log.info("nouvelle conversation (%s, %s)", oeuvre, langue)
    async with websockets.connect(UNMUTE, subprotocols=[websockets.Subprotocol("realtime")],
                                  max_size=None) as unmute:
        await unmute.send(json.dumps({"type": "session.update", "session": {
            "instructions": {"type": "statue", "text": consigne(chemin), "language": langue},
            "voice": voix, "allow_recording": False}}))
        await page.send(json.dumps({"type": "pret"}))

        async def vers_unmute():
            ecrivain = sphn.OpusStreamWriter(SR)
            reste = np.zeros(0, dtype=np.float32)
            async for msg in page:
                if not isinstance(msg, bytes):
                    continue
                pcm = np.frombuffer(msg, dtype=np.int16).astype(np.float32) / 32768
                reste = np.concatenate([reste, pcm])
                while reste.size >= TRAME:
                    trame, reste = reste[:TRAME], reste[TRAME:]
                    octets = ecrivain.append_pcm(trame)
                    if octets:
                        await unmute.send(json.dumps({"type": "input_audio_buffer.append",
                                                      "audio": base64.b64encode(octets).decode()}))

        # Journal de test (Zoé, 2026-12-07) : ce qu'Unmute a compris du visiteur (« entendu ») et ce que l'œuvre
        # a répondu (« dit »), une ligne par tour, pour diagnostiquer les incompréhensions. Contient les phrases
        # des testeurs : effacer relais.log après les tests.
        entendu, dit = [], []

        def noter():
            if entendu:
                log.info("entendu : %s", " ".join(entendu).strip()); entendu.clear()
            if dit:
                log.info("dit : %s", " ".join(dit).strip()); dit.clear()

        async def vers_page():
            lecteur = sphn.OpusStreamReader(SR)
            async for brut in unmute:
                m = json.loads(brut)
                t = m.get("type")
                if t == "response.audio.delta":
                    pcm = lecteur.append_bytes(base64.b64decode(m["delta"]))
                    if pcm.size:
                        await page.send((np.clip(pcm, -1, 1) * 32767).astype(np.int16).tobytes())
                elif t == "response.text.delta":
                    if entendu: noter()
                    dit.append(m["delta"])
                    await page.send(json.dumps({"type": "texte", "delta": m["delta"]}))
                elif t == "response.audio.done":
                    noter()
                    await page.send(json.dumps({"type": "fin_reponse"}))
                elif t == "unmute.interrupted_by_vad":
                    if dit: dit.append(" [interrompue]")
                    noter()
                    await page.send(json.dumps({"type": "interrompue"}))
                elif t == "conversation.item.input_audio_transcription.delta":
                    if dit: noter()
                    entendu.append(m["delta"])
                    await page.send(json.dumps({"type": "ecoute", "delta": m["delta"]}))
                elif t == "error":
                    await page.send(json.dumps({"type": "erreur", "message": m["error"]["message"]}))

        taches = [asyncio.create_task(vers_unmute()), asyncio.create_task(vers_page())]
        _, en_cours = await asyncio.wait(taches, return_when=asyncio.FIRST_COMPLETED)
        for t in en_cours:
            t.cancel()
        noter()
    log.info("conversation terminée")


async def main(port: int):
    async with websockets.serve(conversation, "127.0.0.1", port, max_size=None):
        log.info("relais prêt sur 127.0.0.1:%d -> %s", port, UNMUTE)
        await asyncio.Future()


if __name__ == "__main__":
    asyncio.run(main(int(sys.argv[1]) if len(sys.argv) > 1 else 8765))

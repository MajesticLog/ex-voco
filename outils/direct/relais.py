"""Relais entre la page du musée et Unmute : son brut côté page, Opus côté Unmute.

Pourquoi : Unmute échange du son compressé en Opus ; le navigateur ne sait pas l'encoder sans
bibliothèque. Le relais fait la conversion, la page n'a besoin d'aucune dépendance.

Lancé sur la machine de la carte graphique (hors des conteneurs) :
    uv run --with sphn==0.2.* --with websockets --with numpy python relais.py
Écoute sur 127.0.0.1:8765 ; en ligne, Caddy le rend joignable en wss://…/relais (voir outils/direct/serveur/).
Une conversation par connexion.

Accès (hébergement, 2026-12-08) :
- clé : si la variable d'environnement CLE_ACCES est définie, la page doit la donner dans l'adresse
  (wss://…/relais?cle=…) ; sinon la conversation est refusée ({"type": "erreur", "code": "cle"}) ;
- au plus MAX_CONVERSATIONS conversations à la fois (2 par défaut : une seule carte graphique) ; au-delà,
  {"type": "erreur", "code": "occupe"} ;
- le journal ne note les phrases des visiteurs que si JOURNAL_PHRASES=1 (tests seulement).

Protocole page <-> relais (WebSocket) :
- page -> relais, texte : {"type": "debut", "langue": "fr"|"en", "oeuvre": "buste"|"charles7"} une fois
  au départ (« oeuvre » absent : le buste ; œuvre hors de la liste OEUVRES : erreur, conversation refusée) ;
- page -> relais, binaire : son du micro, int16 mono 24 kHz (paquets de 1920 échantillons conseillés) ;
- relais -> page, binaire : voix de la statue, int16 mono 24 kHz ;
- relais -> page, texte : {"type": "pret"}, {"type": "texte", "delta": "..."}, {"type": "fin_reponse"},
  {"type": "interrompue"}, {"type": "ecoute", "delta": "..."} (transcription du visiteur),
  {"type": "erreur", "message": "..."} ou {"type": "erreur", "code": "cle"|"occupe"} (refus avant « pret »).
"""

import asyncio
import base64
import hmac
import json
import logging
import os
import sys
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import numpy as np
import sphn
import websockets

SR = 24000
TRAME = 1920
UNMUTE = os.environ.get("UNMUTE_URL", "ws://127.0.0.1:8081/api/v1/realtime")
CONSIGNE = Path(os.environ.get("CONSIGNE", "/root/statues/instructions.md"))
# Consignes des autres œuvres : copies de personnage/consignes/*.md (assemblées par outils/personnage/assembler.py).
CONSIGNES = Path(os.environ.get("CONSIGNES", "/root/statues/consignes"))
# Liste fixée : la page ne choisit qu'un nom d'œuvre, jamais un chemin de fichier ni une voix.
# (consigne, voix en français, voix en anglais). Anglais : accent britannique (VCTK, CC BY 4.0) pour les œuvres non
# françaises ; Charles VII garde sa voix française (Zoé, 2026-12-08).
OEUVRES = {
    "buste": (CONSIGNE, "cml-tts/fr/1406_1028_000009-0003_enhanced.wav", "vctk/p227_023.wav"),
    "charles7": (CONSIGNES / "charles7.md", "cml-tts/fr/4193_3103_000004-0001_enhanced.wav",
                 "cml-tts/fr/4193_3103_000004-0001_enhanced.wav"),
    # Mostaert retiré le 2026-12-08 (Zoé) : l'œuvre bloquait en répétant qu'elle est le portrait d'un homme africain.
    # Pour le remettre : "mostaert": (CONSIGNES / "mostaert.md", "cml-tts/fr/9834_9697_000150-0003_enhanced.wav",
    #                                 "vctk/p232_023.wav"),
    "pisanello": (CONSIGNES / "pisanello.md", "cml-tts/fr/12205_11650_000004-0002_enhanced.wav", "vctk/p229_023.wav"),
    "fayoum_homme": (CONSIGNES / "fayoum_homme.md", "cml-tts/fr/4482_3103_000063-0001_enhanced.wav", "vctk/p243_023.wav"),
    "fayoum_femme": (CONSIGNES / "fayoum_femme.md", "cml-tts/fr/7591_6742_000149-0002_enhanced.wav",  # idem
                     "vctk/p231_023.wav"),
}

CLE_ACCES = os.environ.get("CLE_ACCES", "")
MAX_CONVERSATIONS = int(os.environ.get("MAX_CONVERSATIONS", "2"))
JOURNAL_PHRASES = os.environ.get("JOURNAL_PHRASES") == "1"
en_cours = 0  # conversations ouvertes

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
log = logging.getLogger("relais")


def consigne(chemin: Path) -> str:
    return chemin.read_text(encoding="utf-8").split("\n---\n", 1)[1].strip()


def cle_valide(page) -> bool:
    if not CLE_ACCES:
        return True
    donnee = parse_qs(urlsplit(page.request.path).query).get("cle", [""])[0]
    return hmac.compare_digest(donnee.encode(), CLE_ACCES.encode())


async def conversation(page):
    global en_cours
    if not cle_valide(page):
        log.info("conversation refusée : clé absente ou fausse")
        await page.send(json.dumps({"type": "erreur", "code": "cle"}))
        return
    if en_cours >= MAX_CONVERSATIONS:
        log.info("conversation refusée : déjà %d en cours", en_cours)
        await page.send(json.dumps({"type": "erreur", "code": "occupe"}))
        return
    en_cours += 1
    try:
        await converser(page)
    finally:
        en_cours -= 1


async def converser(page):
    debut = json.loads(await page.recv())
    langue = "en" if debut.get("langue") == "en" else "fr"
    oeuvre = debut.get("oeuvre", "buste")
    if oeuvre not in OEUVRES:
        log.info("œuvre inconnue refusée : %r", oeuvre)
        await page.send(json.dumps({"type": "erreur", "message": "œuvre inconnue"}))
        return
    chemin, voix_fr, voix_en = OEUVRES[oeuvre]
    voix = voix_en if langue == "en" else voix_fr
    # Consigne anglaise (2026-12-11) : OEUVRE.en.md à côté de la française, si elle existe. En anglais, le modèle suit
    # mieux une consigne écrite en anglais (il finissait ses réponses par « I'm just a painting »).
    if langue == "en" and chemin.with_name(chemin.stem + ".en.md").is_file():
        chemin = chemin.with_name(chemin.stem + ".en.md")
    log.info("nouvelle conversation (%s, %s, %s)", oeuvre, langue, chemin.name)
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
        # a répondu (« dit »), une ligne par tour, pour diagnostiquer les incompréhensions. Seulement si
        # JOURNAL_PHRASES=1 : en ligne, on ne garde pas les phrases des visiteurs (vie privée).
        entendu, dit = [], []

        def noter():
            if not JOURNAL_PHRASES:
                entendu.clear(); dit.clear(); return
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
                    # Le texte d'Unmute (« Internal server error :( Complain to Kyutai »…) reste dans le journal du
                    # serveur ; la page affiche son propre message, traduit (2026-12-09).
                    log.warning("erreur d'Unmute : %s", m["error"].get("message"))
                    await page.send(json.dumps({"type": "erreur"}))

        taches = [asyncio.create_task(vers_unmute()), asyncio.create_task(vers_page())]
        _, en_cours = await asyncio.wait(taches, return_when=asyncio.FIRST_COMPLETED)
        for t in en_cours:
            t.cancel()
        noter()
    log.info("conversation terminée")


async def main(port: int):
    async with websockets.serve(conversation, "127.0.0.1", port, max_size=None):
        log.info("relais prêt sur 127.0.0.1:%d -> %s (clé : %s, %d conversations au plus, phrases notées : %s)",
                 port, UNMUTE, "oui" if CLE_ACCES else "non", MAX_CONVERSATIONS, JOURNAL_PHRASES)
        await asyncio.Future()


if __name__ == "__main__":
    asyncio.run(main(int(sys.argv[1]) if len(sys.argv) > 1 else 8765))

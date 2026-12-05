"""Client de test pour Unmute : simule un visiteur qui parle à la statue, sans micro.

Lancé DANS le conteneur `backend` d'Unmute (il réutilise le code d'Unmute pour le protocole) :
    docker compose exec backend uv run --no-dev python /app/unmute/dialogue_unmute.py SCENARIO.json SORTIE/

Le scénario est une liste de tours : {"audio": "question.wav", "quand": "apres"} ou
{"audio": "...", "quand": "pendant", "delai": 2.0} (interruption : la question part 2 s après
le début de la réponse de la statue).

Sorties : conversation.wav (stéréo, gauche = visiteur, droite = statue), journal.json (textes,
délais, interruptions).
"""

import asyncio
import base64
import json
import sys
import time
from pathlib import Path

import numpy as np
import sphn
import websockets
from pydantic import TypeAdapter, Field
from typing import Annotated

import unmute.openai_realtime_api_events as ora
from unmute.llm.system_prompt import StatueInstructions

SR = 24000
TRAME = 1920  # 80 ms
URL = "ws://localhost:80/v1/realtime"


def lire(chemin: Path) -> np.ndarray:
    audio, _ = sphn.read(chemin, sample_rate=SR)
    return audio[0].astype(np.float32)


async def dialogue(scenario: dict, sortie: Path):
    tours = [dict(t, pcm=lire(Path(scenario["dossier"]) / t["audio"])) for t in scenario["tours"]]
    journal = {"tours": [], "evenements": []}
    t0 = time.monotonic()
    now = lambda: time.monotonic() - t0

    piste_visiteur = np.zeros(SR * 600, dtype=np.float32)
    piste_statue = np.zeros(SR * 600, dtype=np.float32)
    curseur_statue = 0

    etat = {"parle": False, "debut_reponse": None, "fin_reponse": None, "derniere_audio": None,
            "fin_question": None, "fin": False, "historique": []}
    a_envoyer: asyncio.Queue = asyncio.Queue()

    async with websockets.connect(URL, subprotocols=[websockets.Subprotocol("realtime")],
                                  max_size=None) as ws:
        await ws.send(ora.SessionUpdate(session=ora.SessionConfig(
            instructions=StatueInstructions(text=scenario["consigne"], language="fr"),
            voice=scenario["voix"], allow_recording=False)).model_dump_json())

        async def emettre():
            ecrivain = sphn.OpusStreamWriter(SR)
            n = 0
            courant = np.zeros(0, dtype=np.float32)
            while not etat["fin"]:
                if courant.size == 0 and not a_envoyer.empty():
                    courant = a_envoyer.get_nowait()
                if courant.size:
                    trame, courant = courant[:TRAME], courant[TRAME:]
                    trame = np.pad(trame, (0, TRAME - trame.size))
                    if courant.size == 0:
                        etat["fin_question"] = now() + TRAME / SR
                else:
                    trame = np.zeros(TRAME, dtype=np.float32)
                debut = n * TRAME
                piste_visiteur[debut:debut + TRAME] = trame
                octets = ecrivain.append_pcm(trame)
                if octets:
                    await ws.send(ora.InputAudioBufferAppend(
                        audio=base64.b64encode(octets).decode()).model_dump_json())
                n += 1
                await asyncio.sleep(max(0, n * TRAME / SR - now()))  # temps réel

        async def recevoir():
            nonlocal curseur_statue
            lecteur = sphn.OpusStreamReader(SR)
            adapt = TypeAdapter(Annotated[ora.ServerEvent, Field(discriminator="type")])
            async for brut in ws:
                m = adapt.validate_json(brut)
                if isinstance(m, ora.ResponseAudioDelta):
                    if not etat["parle"]:
                        etat.update(parle=True, debut_reponse=now())
                        journal["evenements"].append({"t": round(now(), 2), "quoi": "debut_audio_statue"})
                    etat["derniere_audio"] = now()
                    pcm = lecteur.append_bytes(base64.b64decode(m.delta))
                    if pcm.size:
                        curseur_statue = max(curseur_statue, int(now() * SR) - pcm.size)
                        piste_statue[curseur_statue:curseur_statue + pcm.size] = pcm[: piste_statue.size - curseur_statue]
                        curseur_statue += pcm.size
                elif isinstance(m, ora.ResponseAudioDone):
                    etat.update(parle=False, fin_reponse=now())
                    journal["evenements"].append({"t": round(now(), 2), "quoi": "fin_audio_statue"})
                elif isinstance(m, ora.UnmuteInterruptedByVAD):
                    etat["parle"] = False
                    journal["evenements"].append({"t": round(now(), 2), "quoi": "interrompue"})
                elif isinstance(m, ora.UnmuteAdditionalOutputs):
                    etat["historique"] = m.args.get("chat_history", etat["historique"])
                elif isinstance(m, ora.Error):
                    journal["evenements"].append({"t": round(now(), 2), "quoi": "erreur", "detail": m.error.message})

        async def piloter():
            # Attendre que la statue ait fini sa première prise de parole (ou 20 s de silence)
            await attendre_fin(25)
            for i, tour in enumerate(tours):
                if tour.get("quand") == "pendant":
                    # La question précédente vient de partir : attendre que sa vraie réponse
                    # ait commencé (après la fin de la question), puis couper la parole.
                    while not (etat["parle"] and etat["fin_question"]
                               and etat["debut_reponse"] and etat["debut_reponse"] > etat["fin_question"]):
                        await asyncio.sleep(0.02)
                    await asyncio.sleep(tour.get("delai", 2.0))
                    envoi = now()
                    n_evt = len(journal["evenements"])
                    await a_envoyer.put(tour["pcm"])
                    await asyncio.sleep(len(tour["pcm"]) / SR + 1.0)
                    coupe = [e for e in journal["evenements"][n_evt:] if e["quoi"] in ("interrompue", "fin_audio_statue")]
                    tour_j = {"audio": tour["audio"], "quand": "pendant", "envoi": round(envoi, 2),
                              "statue_coupee_apres": round(coupe[0]["t"] - envoi, 2) if coupe else None,
                              "evenement": coupe[0]["quoi"] if coupe else None}
                else:
                    etat["fin_question"] = None
                    await a_envoyer.put(tour["pcm"])
                    tour_j = {"audio": tour["audio"], "quand": "apres", "envoi": round(now(), 2)}
                etat["debut_reponse"] = None
                etat["parle"] = False
                if i + 1 < len(tours) and tours[i + 1].get("quand") == "pendant":
                    journal["tours"].append(tour_j)
                    continue  # pas d'attente : la question suivante coupe cette réponse
                fin = await attendre_fin(45)
                tour_j["delai_reponse"] = (round(etat["debut_reponse"] - etat["fin_question"], 2)
                                           if etat["debut_reponse"] and etat["fin_question"] else None)
                tour_j["fini"] = fin
                journal["tours"].append(tour_j)
            await asyncio.sleep(1.0)
            etat["fin"] = True
            await ws.close()

        async def attendre_fin(limite):
            debut = now()
            vu = False
            while now() - debut < limite:
                if etat["parle"]:
                    vu = True
                # fin = plus d'audio depuis 1,5 s après avoir parlé
                if vu and not etat["parle"] and etat["derniere_audio"] and now() - etat["derniere_audio"] > 1.5:
                    return True
                await asyncio.sleep(0.05)
            return False

        taches = [asyncio.create_task(c()) for c in (emettre, recevoir)]
        try:
            await piloter()
        finally:
            for t in taches:
                t.cancel()

    duree = int((now() + 1) * SR)
    stereo = np.stack([piste_visiteur[:duree], piste_statue[:duree]])
    sortie.mkdir(parents=True, exist_ok=True)
    sphn.write_wav(sortie / "conversation.wav", stereo, SR)
    journal["historique"] = etat["historique"]
    (sortie / "journal.json").write_text(json.dumps(journal, ensure_ascii=False, indent=2))
    print(json.dumps(journal, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    scenario = json.loads(Path(sys.argv[1]).read_text())
    asyncio.run(dialogue(scenario, Path(sys.argv[2])))

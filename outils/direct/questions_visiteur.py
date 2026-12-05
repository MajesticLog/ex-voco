"""Fait lire les questions du visiteur par le TTS d'Unmute (voix différente de celle de la statue).

Lancé dans le conteneur `backend` d'Unmute :
    docker compose exec backend uv run --no-dev python /app/unmute/questions_visiteur.py SCENARIOS.json DOSSIER/
Écrit un WAV par question (nom = id de la question).
"""

import asyncio
import json
import sys
from pathlib import Path

import numpy as np
import sphn

from unmute.tts.text_to_speech import TextToSpeech, TTSAudioMessage, TTSClientEosMessage

VOIX = {"fr": "cml-tts/fr/10087_11650_000028-0002_enhanced.wav", "en": "vctk/p225_023.wav"}


async def lire(texte: str, voix: str) -> np.ndarray:
    tts = TextToSpeech(voice=voix)
    await tts.start_up()
    for mot in texte.split(" "):
        await tts.send(mot)
    await tts.send(TTSClientEosMessage())
    morceaux = [m.pcm for m in [m async for m in tts] if isinstance(m, TTSAudioMessage)]
    return np.concatenate(morceaux).astype(np.float32)


async def main(questions: dict, dossier: Path):
    dossier.mkdir(parents=True, exist_ok=True)
    for qid, q in questions.items():
        sortie = dossier / f"{qid}.wav"
        if sortie.exists():
            continue
        audio = await lire(q["texte"], VOIX[q["langue"]])
        sphn.write_wav(sortie, audio, 24000)
        print(qid, f"{len(audio) / 24000:.1f} s", q["texte"])


if __name__ == "__main__":
    asyncio.run(main(json.loads(Path(sys.argv[1]).read_text())["questions"], Path(sys.argv[2])))

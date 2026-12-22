"""Pocket TTS se lance avec les versions épinglées des scripts de production (2026-12-22).

    python outils/tests/tester_pocket_tts.py [--sans-epinglage]

Bug du 2026-12-22 : tokenizers 1.0.0 (pris par défaut par uvx) a retiré get_vocab_size ; pocket-tts 4.0.1 plantait
(« AttributeError: 'tokenizers.Tokenizer' object has no attribute 'get_vocab_size' »).
Critère : une phrase courte donne un fichier WAV de plus de 0,5 s, en français et en anglais, avec la commande des
scripts (outils/tableaux/produire_visages.py). --sans-epinglage : l'ancienne commande, qui doit échouer.
"""

import os
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

VOIX = next(Path("D:/HILDEGARDE-outils/hf-cache/models--kyutai--tts-voices/snapshots").glob(
    "*/cml-tts/fr/4193_3103_000004-0001_enhanced.wav"))
COMMANDE = ["uvx", "--system-certs", "--with", "tokenizers==0.23.3", "pocket-tts==4.0.1", "generate"]
if "--sans-epinglage" in sys.argv:
    COMMANDE = ["uvx", "--system-certs", "pocket-tts", "generate"]
env = dict(os.environ, PYTHONIOENCODING="utf-8")
env.pop("SSLKEYLOGFILE", None)
echecs = 0
with tempfile.TemporaryDirectory() as tmp:
    for langue, texte in (("french", "Bonjour, je suis un portrait."), ("english", "Hello, I am a portrait.")):
        wav = Path(tmp) / f"{langue}.wav"
        r = subprocess.run([*COMMANDE, "--language", langue, "--voice", str(VOIX), "--text", texte,
                            "--output-path", str(wav)], env=env, capture_output=True, text=True, encoding="utf-8")
        if r.returncode or not wav.exists():
            derniere = (r.stderr.strip().splitlines() or ["?"])[-1]
            print(f"{langue} : ÉCHEC ({derniere})")
            echecs += 1
            continue
        with wave.open(str(wav)) as w:
            duree = w.getnframes() / w.getframerate()
        ok = duree > 0.5
        print(f"{langue} : {duree:.1f} s {'ok' if ok else 'ÉCHEC (trop court)'}")
        echecs += not ok
print(f"Échecs : {echecs}")
sys.exit(1 if echecs else 0)

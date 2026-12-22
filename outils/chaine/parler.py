"""Chaîne complète, pour une question : réponse du LLM -> voix Pocket TTS -> vidéo AURA.

    python outils/chaine/parler.py NOM LANGUE "QUESTION"

NOM    : nom du dossier de sortie, dans essais/parler/NOM/
LANGUE : fr, en, es, de (langue de la voix Pocket TTS ; le LLM répond dans la langue de la question)

Sorties : question.txt, reponse.txt, voix.wav, video.mp4 (les .wav et .mp4 ne vont pas dans git).
Bibliothèque standard seulement ; Pocket TTS et AURA sont lancés comme commandes externes.
"""

import json
import os
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
OUTILS = Path("D:/HILDEGARDE-outils")
OLLAMA = "http://127.0.0.1:11434"
MODELE = "gemma4:e4b"
VOIX = OUTILS / "hf-cache/models--kyutai--tts-voices/snapshots"
PORTRAIT = RACINE / "essais/etape0/portrait_polychrome.png"
LANGUES = {"fr": "french", "en": "english", "es": "spanish", "de": "german"}

nom, langue, question = sys.argv[1], sys.argv[2], sys.argv[3]
dossier = RACINE / "essais" / "parler" / nom
dossier.mkdir(parents=True, exist_ok=True)
(dossier / "question.txt").write_text(question, encoding="utf-8")


def post(chemin, corps):
    req = urllib.request.Request(OLLAMA + chemin, json.dumps(corps).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as r:
        return json.load(r)


# 1. Réponse du LLM, avec les instructions du personnage (même lecture que le script des questions pièges).
t0 = time.time()
texte = (RACINE / "personnage" / "instructions.md").read_text(encoding="utf-8")
instructions = texte.split("\n---\n", 1)[1].strip()
rep = post("/v1/chat/completions", {
    "model": MODELE,
    "messages": [{"role": "system", "content": instructions}, {"role": "user", "content": question}],
    "temperature": 0.5,
})["choices"][0]["message"]["content"].strip()
(dossier / "reponse.txt").write_text(rep, encoding="utf-8")
print(f"[LLM {time.time() - t0:.1f} s] {rep}")

# Libère la carte graphique : AURA a besoin d'environ 12 Go.
post("/api/generate", {"model": MODELE, "keep_alive": 0})

# 2. Voix : Pocket TTS, voix cml-tts/fr 1406 (CC BY 4.0), sur le processeur.
t0 = time.time()
voix = next(VOIX.glob("*/cml-tts/fr/1406_1028_000009-0003_enhanced.wav"))
wav = dossier / "voix.wav"
env = dict(os.environ)
env.pop("SSLKEYLOGFILE", None)
subprocess.run(
    ["uvx", "--system-certs", "--with", "tokenizers==0.23.3", "pocket-tts==4.0.1", "generate", "--language", LANGUES[langue], "--voice", str(voix),
     "--text", rep, "--output-path", str(wav)],
    check=True, env=env,
)
print(f"[voix {time.time() - t0:.1f} s] {wav}")

# 3. Vidéo : AURA en local (T5 sur processeur, bf16, décodage VAE image par image).
t0 = time.time()
env.update({
    "NO_TORCH_COMPILE": "1",
    "HF_HUB_CACHE": str(OUTILS / "hf-cache"),
    "HF_HUB_OFFLINE": "1",
    "REQUESTS_CA_BUNDLE": str(OUTILS / "ca-bundle.pem"),
    "SSL_CERT_FILE": str(OUTILS / "ca-bundle.pem"),
    "PYTHONIOENCODING": "utf-8",
})
mp4 = dossier / "video.mp4"
subprocess.run(
    ["uv", "run", "--system-certs", "--project", "aura", "python", "essai_memoire.py",
     str(PORTRAIT), str(wav), str(mp4), "--bf16", "--vae1"],
    check=True, env=env, cwd=OUTILS,
)
print(f"[vidéo {time.time() - t0:.1f} s] {mp4}")

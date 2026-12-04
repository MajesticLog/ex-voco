"""Écrit les réponses du personnage aux questions du contenu précalculé, pour relecture avant voix et vidéo.

    python outils/chaine/reponses.py [PASSES]

Questions : contenu/questions.md (lignes « | id | langue | question | »).
Pour chaque question, PASSES réponses (2 par défaut, température 0,5) dans essais/parler/<id>/reponse_<n>.txt,
et un récapitulatif dans essais/parler/relecture.md. On choisit ensuite la meilleure (ou on corrige à la main),
qu'on copie en essais/parler/<id>/reponse.txt avant de lancer voix et vidéo.
Bibliothèque standard seulement ; LLM local par Ollama (Gemma 4 E4B), comme outils/chaine/parler.py.
"""

import json
import re
import sys
import time
import urllib.request
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
OLLAMA = "http://127.0.0.1:11434"
MODELE = "gemma4:e4b"
passes = int(sys.argv[1]) if len(sys.argv) > 1 else 2

texte = (RACINE / "personnage" / "instructions.md").read_text(encoding="utf-8")
instructions = texte.split("\n---\n", 1)[1].strip()
questions = []
for ligne in (RACINE / "contenu" / "questions.md").read_text(encoding="utf-8").splitlines():
    m = re.match(r"^\|\s*([a-z0-9_]+)\s*\|\s*(fr|en)\s*\|(.*)\|\s*$", ligne)
    if m:
        questions.append((m.group(1), m.group(2), m.group(3).strip()))


def demander(question):
    corps = {"model": MODELE, "temperature": 0.5,
             "messages": [{"role": "system", "content": instructions}, {"role": "user", "content": question}]}
    req = urllib.request.Request(OLLAMA + "/v1/chat/completions", json.dumps(corps).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as r:
        return json.load(r)["choices"][0]["message"]["content"].strip()


recap = ["# Relecture des réponses précalculées", "",
         f"{MODELE}, {time.strftime('%Y-%m-%d %H:%M')}, {passes} réponses par question, température 0,5.", ""]
for ident, langue, question in questions:
    dossier = RACINE / "essais" / "parler" / ident
    dossier.mkdir(parents=True, exist_ok=True)
    (dossier / "question.txt").write_text(question, encoding="utf-8")
    recap += [f"## {ident} ({langue}) — {question}", ""]
    for n in range(1, passes + 1):
        t0 = time.time()
        rep = demander(question)
        (dossier / f"reponse_{n}.txt").write_text(rep, encoding="utf-8")
        recap += [f"**Réponse {n}** ({len(rep.split())} mots)", "", "> " + rep.replace(chr(10), chr(10) + "> "), ""]
        print(f"{ident} {n} ({time.time() - t0:.1f} s)")
(RACINE / "essais" / "parler" / "relecture.md").write_text("\n".join(recap), encoding="utf-8")
# Libère la carte graphique.
urllib.request.urlopen(urllib.request.Request(OLLAMA + "/api/generate", json.dumps({"model": MODELE, "keep_alive": 0}).encode(),
                                              {"Content-Type": "application/json"}), timeout=60).read()
print(RACINE / "essais" / "parler" / "relecture.md")

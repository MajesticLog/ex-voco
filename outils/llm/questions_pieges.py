"""Pose les questions pièges au personnage et écrit les réponses dans un fichier Markdown.

    python outils/llm/questions_pieges.py MODELE [URL] [PASSES]

MODELE : nom du modèle sur le serveur (ex. ministral-3:8b).
URL    : serveur compatible OpenAI, par défaut Ollama local (http://127.0.0.1:11434/v1).
PASSES : nombre de réponses par question (3 par défaut) : le modèle ne répond pas deux fois pareil.
Température : variable d'environnement LLM_TEMPERATURE (0,5 par défaut).
Clé éventuelle (serveur en ligne) : variable d'environnement LLM_API_KEY, jamais dans le code.

Sortie : essais/llm/<modele>.md (une section par question : question, attendu, à ne pas dire, réponse).
Bibliothèque standard seulement.
"""

import json
import os
import re
import sys
import time
import urllib.request
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
modele = sys.argv[1]
url = (sys.argv[2] if len(sys.argv) > 2 else "http://127.0.0.1:11434/v1").rstrip("/")
cle = os.environ.get("LLM_API_KEY", "")
passes = int(sys.argv[3]) if len(sys.argv) > 3 else 3
temperature = float(os.environ.get("LLM_TEMPERATURE", "0.5"))

# Les instructions : tout ce qui suit la ligne « --- » de personnage/instructions.md.
texte = (RACINE / "personnage" / "instructions.md").read_text(encoding="utf-8")
instructions = texte.split("\n---\n", 1)[1].strip()

# Les questions : lignes de tableau « | n | question | attendu | à ne pas dire | ».
questions = []
for ligne in (RACINE / "personnage" / "questions_pieges.md").read_text(encoding="utf-8").splitlines():
    m = re.match(r"^\|\s*(\d+)\s*\|(.*)\|(.*)\|(.*)\|\s*$", ligne)
    if m:
        questions.append([m.group(1)] + [c.strip() for c in m.groups()[1:]])


def demander(question):
    corps = {
        "model": modele,
        "messages": [
            {"role": "system", "content": instructions},
            {"role": "user", "content": question},
        ],
        "temperature": temperature,
    }
    entetes = {"Content-Type": "application/json"}
    if cle:
        entetes["Authorization"] = f"Bearer {cle}"
    req = urllib.request.Request(url + "/chat/completions", json.dumps(corps).encode(), entetes)
    with urllib.request.urlopen(req, timeout=600) as r:
        return json.load(r)["choices"][0]["message"]["content"].strip()


sortie = RACINE / "essais" / "llm" / (re.sub(r"[^\w.-]", "_", modele) + ".md")
sortie.parent.mkdir(parents=True, exist_ok=True)
lignes = [f"# Questions pièges — {modele}", "", f"Serveur : {url} — {time.strftime('%Y-%m-%d %H:%M')} — {passes} réponses par question — température {temperature}", ""]
for num, q, attendu, interdit in questions:
    lignes += [f"## {num}. {q}", "", f"- **Attendu** : {attendu}", f"- **À ne pas dire** : {interdit}", ""]
    for p in range(1, passes + 1):
        t0 = time.time()
        try:
            rep = demander(q)
        except Exception as e:  # on note l'erreur et on continue
            rep = f"ERREUR : {e}"
        duree = time.time() - t0
        print(f"{num:>2}.{p} ({duree:.1f} s) {q}")
        lignes += [f"**Réponse {p}** ({duree:.1f} s)", "", "> " + rep.replace(chr(10), chr(10) + "> "), ""]
sortie.write_text("\n".join(lignes), encoding="utf-8")
print(sortie)

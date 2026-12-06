"""Pose les questions pièges au personnage et écrit les réponses dans un fichier Markdown.

    python outils/llm/questions_pieges.py MODELE [URL] [PASSES]

MODELE : nom du modèle sur le serveur (ex. ministral-3:8b).
URL    : serveur compatible OpenAI, par défaut Ollama local (http://127.0.0.1:11434/v1).
PASSES : nombre de réponses par question (3 par défaut) : le modèle ne répond pas deux fois pareil.
Température : variable d'environnement LLM_TEMPERATURE (0,5 par défaut).
Œuvre : variable OEUVRE (par défaut buste_reliquaire) : consigne personnage/consignes/OEUVRE.md
(produite par outils/personnage/assembler.py), questions propres personnage/questions_pieges.md pour le buste,
personnage/pieges/OEUVRE.md pour les autres.
Série : variable SERIE : « pieges » (questions propres, par défaut, comme avant), « hors_sujet »
(personnage/hors_sujet.md, commune à toutes les œuvres) ou « tout ».
Clé éventuelle (serveur en ligne) : variable d'environnement LLM_API_KEY, jamais dans le code.

Sortie : essais/llm/<modele>.md (buste, série pieges) ou essais/llm/<oeuvre>_<serie>_<modele>.md (une section par question : question, attendu, à ne pas dire, réponse).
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

oeuvre = os.environ.get("OEUVRE", "buste_reliquaire")
serie = os.environ.get("SERIE", "pieges")

# Les instructions : tout ce qui suit la ligne « --- » de la consigne assemblée de l'œuvre.
texte = (RACINE / "personnage" / "consignes" / f"{oeuvre}.md").read_text(encoding="utf-8")
instructions = texte.split("\n---\n", 1)[1].strip()

# Les questions : lignes de tableau « | n | question | attendu | à ne pas dire | ».
propres = RACINE / "personnage" / ("questions_pieges.md" if oeuvre == "buste_reliquaire" else f"pieges/{oeuvre}.md")
fichiers = {"pieges": [propres], "hors_sujet": [RACINE / "personnage" / "hors_sujet.md"]}
fichiers["tout"] = fichiers["pieges"] + fichiers["hors_sujet"]
questions = []
for f in fichiers[serie]:
    for ligne in f.read_text(encoding="utf-8").splitlines():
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


nom = re.sub(r"[^\w.-]", "_", modele)
if (oeuvre, serie) != ("buste_reliquaire", "pieges"):
    nom = f"{oeuvre}_{serie}_{nom}"
sortie = RACINE / "essais" / "llm" / (nom + ".md")
sortie.parent.mkdir(parents=True, exist_ok=True)
lignes = [f"# Questions pièges — {oeuvre} — série {serie} — {modele}", "", f"Serveur : {url} — {time.strftime('%Y-%m-%d %H:%M')} — {passes} réponses par question — température {temperature}", ""]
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

"""Assemble les consignes de chaque œuvre : partie propre (personnage/oeuvres/OEUVRE.md) + blocs communs (personnage/commun.md).

    python outils/personnage/assembler.py

Fichier d'une œuvre : un en-tête (notes, versions, et une liste « Variables : » de lignes « - nom : valeur »),
une ligne « --- », puis le texte donné au LLM, où `{{bloc}}` insère un bloc de commun.md (section « ## bloc »)
et où `{variable}` (dans les blocs) prend la valeur de l'en-tête.
Écrit personnage/consignes/OEUVRE.md (même format : en-tête, « --- », consigne) et, pour le buste,
personnage/instructions.md, que lisent les outils existants (parler.py, questions_pieges.py, relais.py…).
Version anglaise (2026-12-11) : personnage/en/commun.md et personnage/en/oeuvres/ donnent OEUVRE.en.md et
instructions.en.md. En anglais, le modèle suit mieux une consigne écrite en anglais qu'une consigne française qu'il
traduit à la volée (bug du 2026-12-11 : « I'm just a painting » à la fin des réponses).
S'arrête avec une erreur si un bloc ou une variable manque. Bibliothèque standard seulement.
"""

import re
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
PERSO = RACINE / "personnage"
BUSTE = "buste_reliquaire"

(PERSO / "consignes").mkdir(exist_ok=True)
for source, suffixe in ((PERSO, ""), (PERSO / "en", ".en")):
    chemin_commun = source / "commun.md"
    commun = chemin_commun.read_text(encoding="utf-8")
    blocs = {m.group(1): m.group(2).strip() for m in re.finditer(r"^## (\w+)\n\n(.*?)(?=\n## |\Z)", commun, re.M | re.S)}

    for fichier in sorted((source / "oeuvres").glob("*.md")):
        tete, corps = fichier.read_text(encoding="utf-8").split("\n---\n", 1)
        variables = dict(re.findall(r"^- (\w+) : (.+)$", tete.split("Variables :", 1)[1], re.M)) if "Variables :" in tete else {}

        def bloc(m):
            if m.group(1) not in blocs:
                sys.exit(f"{fichier.name} : bloc inconnu {{{{{m.group(1)}}}}}")
            texte = blocs[m.group(1)]
            for nom in re.findall(r"\{(\w+)\}", texte):
                if nom not in variables:
                    sys.exit(f"{fichier.name} : variable manquante {{{nom}}} (bloc {m.group(1)})")
                texte = texte.replace("{" + nom + "}", variables[nom])
            return texte

        consigne = re.sub(r"\{\{(\w+)\}\}", bloc, corps)
        titre = tete.splitlines()[0].lstrip("# ").strip()
        sortie = (f"# Instructions du personnage — {titre}\n\n"
                  f"Fichier produit par `outils/personnage/assembler.py` à partir de "
                  f"`{fichier.relative_to(RACINE).as_posix()}` et `{chemin_commun.relative_to(RACINE).as_posix()}` : "
                  f"ne pas modifier ici.\n"
                  f"Texte donné au LLM comme instructions système (Unmute ou autre) : tout ce qui suit la ligne « --- ».\n"
                  f"\n---\n{consigne}")
        (PERSO / "consignes" / f"{fichier.stem}{suffixe}.md").write_text(sortie, encoding="utf-8")
        if fichier.stem == BUSTE:
            (PERSO / f"instructions{suffixe}.md").write_text(sortie, encoding="utf-8")
        print(f"{fichier.stem}{suffixe} : {len(consigne.split())} mots")

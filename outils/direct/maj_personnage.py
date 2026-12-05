"""Recopie la consigne du personnage dans Unmute (voices.yaml) et dans les scénarios de test.

Lancé sur la machine, dans ~/statues/unmute, après avoir copié personnage/instructions.md
dans ~/statues/instructions.md :
    python3 unmute/maj_personnage.py
Puis redémarrer le backend : docker compose restart backend
"""

import json
from pathlib import Path

import yaml

consigne = Path("/root/statues/instructions.md").read_text().split("\n---\n", 1)[1].strip()

voix = yaml.safe_load(Path("voices.yaml").read_text())
for v in voix:
    if v["name"] == "Buste-reliquaire":
        v["instructions"]["text"] = consigne
Path("voices.yaml").write_text(yaml.safe_dump(voix, allow_unicode=True, sort_keys=False))

sc = json.loads(Path("unmute/scenarios.json").read_text())
for nom, tours in sc["scenarios"].items():
    Path(f"unmute/sc_{nom}.json").write_text(json.dumps(
        {"dossier": "/app/unmute/questions", "consigne": consigne,
         "voix": "cml-tts/fr/1406_1028_000009-0003_enhanced.wav", "tours": tours}, ensure_ascii=False))
print("consigne :", consigne.count("Kyutai"), "mention(s) de Kyutai ;", len(sc["scenarios"]), "scénarios")

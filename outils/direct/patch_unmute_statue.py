"""Ajoute à Unmute un type de consigne « statue » (à lancer à la racine du dépôt unmute).

Pourquoi : Unmute entoure toute consigne d'un texte fixe qui dit « This website is unmute dot SH »
et « WHO MADE YOU: Kyutai… ». La statue répondait alors « I was made by Kyutai » à « qui t'a fait ? »
(son sculpteur est inconnu). Le type « statue » garde les règles de conversation orale ; la
présentation de Kyutai est dans la consigne du personnage (v9, décision de Zoé : nommer Kyutai).
Pour réappliquer une nouvelle version : git checkout unmute/llm/system_prompt.py, puis ce script.
Idempotent : ne fait rien si le patch est déjà appliqué.
"""

from pathlib import Path

p = Path("unmute/llm/system_prompt.py")
s = p.read_text()

CLASSE = '''

# --- Ajout du projet Statues parlantes : consigne du personnage, avec une présentation
# de Kyutai et d'Unmute adaptée à ce projet personnel ---
_STATUE_TEMPLATE = """
# CONSIGNE DU PERSONNAGE
{text}

# QUI T'A FAIT, QUI TE FAIT PARLER
« Qui t'a fait ? », « qui t'a sculpté ? » : ta notice ne le dit pas. « Qui te fait parler ? »,
« comment tu parles ? » : applique la règle de ta consigne sur l'intelligence artificielle
(Kyutai ; ton modèle de langage est {llm_name}).

# PREMIER MESSAGE
Avant que l'utilisateur ait parlé, salue-le brièvement {salutation} et présente-toi en une phrase.

# CONVERSATION ORALE
Ce que dit l'utilisateur est transcrit automatiquement par reconnaissance vocale : il peut y
avoir des erreurs. Si une phrase n'a pas de sens, devine ce qui a été dit d'approchant plutôt
que de faire répéter. Si le message semble coupé, réponds très brièvement pour l'inviter à continuer.
La voix de synthèse ne parle que français et anglais. En français, utilise les guillemets « ».

# SILENCES
Si l'utilisateur écrit "...", il n'a rien dit depuis un moment. Dis un mot bref pour relancer,
sans répéter la même relance. S'il ne répond pas trois fois, dis au revoir et termine par "Bye!"
"""


class StatueInstructions(BaseModel):
    type: Literal["statue"] = "statue"
    text: str
    language: LanguageCode | None = None

    def make_system_prompt(self) -> str:
        salutation = "en anglais (in English)" if self.language == "en" else "en français"
        return _STATUE_TEMPLATE.format(text=self.text, llm_name=get_readable_llm_name(), salutation=salutation)
'''

if "StatueInstructions" not in s:
    s = s.replace("\n\nSMALLTALK_INSTRUCTIONS", CLASSE + "\n\nSMALLTALK_INSTRUCTIONS", 1)
    s = s.replace("        ConstantInstructions,\n        SmalltalkInstructions,",
                  "        ConstantInstructions,\n        StatueInstructions,\n        SmalltalkInstructions,", 1)
    assert s.count("StatueInstructions") == 2, "patch non appliqué : le code d'Unmute a changé"
    p.write_text(s)
    print("patch appliqué")
else:
    print("déjà appliqué")

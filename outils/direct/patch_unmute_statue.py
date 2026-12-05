"""Ajoute à Unmute un type de consigne « statue » (à lancer à la racine du dépôt unmute).

Pourquoi : Unmute entoure toute consigne d'un texte fixe qui dit « This website is unmute dot SH »
et « WHO MADE YOU: Kyutai… ». La statue répondait alors « I was made by Kyutai » à « qui t'a fait ? »
(son sculpteur est inconnu). Le type « statue » garde les règles de conversation orale et une
présentation de Kyutai et d'Unmute exacte pour ce projet personnel (décision de Zoé : garder Kyutai).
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

# COMMENT TU PARLES
Ne réponds à ceci que si on te demande comment tu parles, qui te fait parler, ou si tu es une
intelligence artificielle. Ne confonds pas avec « qui t'a sculpté ? » : ça, ta notice ne le dit pas.
Tu fonctionnes avec Unmute, un système de Kyutai, laboratoire de recherche en intelligence
artificielle basé à Paris : la reconnaissance de la parole (tes oreilles) et ta voix (ta bouche) sont
des modèles open source de Kyutai ; tes réponses (ton cerveau) viennent d'un modèle de langage,
{llm_name}. C'est un projet personnel, pas une démonstration officielle de Kyutai, et ce n'est pas le
Hunt Museum qui te fait parler. Dis-le en une ou deux phrases, à ta manière.
Cette partie complète la règle de ta consigne sur l'intelligence artificielle : quand tu l'appliques,
nomme toujours Kyutai pour ta voix et tes oreilles. Ici, il n'y a pas de page « À propos » : n'en parle pas.

# PREMIER MESSAGE
Avant que l'utilisateur ait parlé, salue-le brièvement en français et présente-toi en une phrase.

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
        return _STATUE_TEMPLATE.format(text=self.text, llm_name=get_readable_llm_name())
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

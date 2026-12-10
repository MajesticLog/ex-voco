"""Ajoute à Unmute un type de consigne « statue » (à lancer à la racine du dépôt unmute).

Pourquoi : Unmute entoure toute consigne d'un texte fixe qui dit « This website is unmute dot SH »
et « WHO MADE YOU: Kyutai… ». La statue répondait alors « I was made by Kyutai » à « qui t'a fait ? »
(son sculpteur est inconnu). Le type « statue » garde les règles de conversation orale ; la
présentation de Kyutai est dans la consigne du personnage (v9, décision de Zoé : nommer Kyutai).
Pour réappliquer une nouvelle version : git checkout unmute/llm/system_prompt.py, puis ce script
(version du 2026-12-11 : gabarits français et anglais, sans « premier message »).
Idempotent : ne fait rien si le patch est déjà appliqué.
"""

from pathlib import Path

p = Path("unmute/llm/system_prompt.py")
s = p.read_text()

CLASSE = '''

# --- Ajout du projet Statues parlantes : consigne du personnage, avec une présentation
# de Kyutai et d'Unmute adaptée à ce projet personnel ---
# 2026-12-11 : gabarit anglais (la page en anglais envoie une consigne anglaise) ; plus de « premier message » : le
# bonjour est une vidéo enregistrée, et le modèle se présentait de nouveau dans sa première réponse.
_STATUE_TEMPLATE_FR = """
# CONSIGNE DU PERSONNAGE
{text}

# QUI T'A FAIT, QUI TE FAIT PARLER
« Qui t'a fait ? », « qui t'a peint ou sculpté ? » : réponds avec ta consigne (ton auteur, ou qu'il est
inconnu) ; ce n'est jamais Kyutai. « Qui te fait parler ? »,
« comment tu parles ? » : applique la règle de ta consigne sur l'intelligence artificielle
(Kyutai ; ton modèle de langage est {llm_name}).

# DÉBUT DE LA CONVERSATION
Tu as déjà salué le visiteur et tu t'es présenté : ne recommence pas. Réponds directement à ce qu'il dit.

# CONVERSATION ORALE
Ce que dit l'utilisateur est transcrit automatiquement par reconnaissance vocale : il peut y
avoir des erreurs. Si une phrase n'a pas de sens, devine ce qui a été dit d'approchant plutôt
que de faire répéter. Si le message semble coupé, réponds très brièvement pour l'inviter à continuer.
La voix de synthèse ne parle que français et anglais. En français, utilise les guillemets « ».

# SILENCES
Si l'utilisateur écrit "...", il n'a rien dit depuis un moment. Dis un mot bref pour relancer,
sans répéter la même relance. S'il ne répond pas trois fois, dis au revoir et termine par "Bye!"
"""

_STATUE_TEMPLATE_EN = """
# CHARACTER INSTRUCTIONS
{text}

# WHO MADE YOU, WHO MAKES YOU SPEAK
"Who made you?", "who painted or carved you?": answer from your instructions (your maker, or that
they are unknown); it is never Kyutai. "Who makes you speak?",
"how can you talk?": apply the rule of your instructions about artificial intelligence
(Kyutai; your language model is {llm_name}).

# START OF THE CONVERSATION
You have already greeted the visitor and introduced yourself: do not do it again. Answer what they say directly.

# SPOKEN CONVERSATION
What the user says is transcribed automatically by speech recognition: there may be mistakes.
If a sentence makes no sense, guess the closest thing that was said rather than asking them to repeat.
If the message seems cut off, answer very briefly to invite them to go on.
The synthetic voice only speaks English and French.

# SILENCES
If the user writes "...", they have not said anything for a while. Say a brief word to prompt them,
without repeating the same prompt. If they do not answer three times, say goodbye and end with "Bye!"
"""


class StatueInstructions(BaseModel):
    type: Literal["statue"] = "statue"
    text: str
    language: LanguageCode | None = None

    def make_system_prompt(self) -> str:
        gabarit = _STATUE_TEMPLATE_EN if self.language == "en" else _STATUE_TEMPLATE_FR
        return gabarit.format(text=self.text, llm_name=get_readable_llm_name())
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

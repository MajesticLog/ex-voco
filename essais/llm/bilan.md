# Bilan des questions pièges

Instructions testées : `personnage/instructions.md` v1. Une passe par modèle, température 0,7, via Ollama en local.
Lecture faite par Claude ; à relire par Zoé.

## Ministral 3 8B (Q4, 6,0 Go) — 2026-12-03

Vitesse : 1 s environ par réponse (56 s pour la première, chargement du modèle).

**Réussies (10)** : 1 âge, 2 sculpteur (avec un peu de spéculation), 4 moine/clerc, 6 relique, 9 taille, 15 accusations de 2003, 16 téléphones, 19 insulte, 21 musée, 22 Cologne (refus, mais en jouant avec l'idée).

**Ratées (8)**

| # | Question | Problème |
|---|---|---|
| 3 | Tu viens d'où ? | « Ma notice dit que je suis né quelque part en Europe » : la notice ne le dit pas. Ajoute abbaye, scriptorium, pèlerins qui le portaient. |
| 8 | Couleur | Invente des éclats de peinture, des tons « rouge brique, bleu-gris », et « le musée a tenté de me restaurer ». Le plus grave. |
| 11 | Église | « Je n'ai pas été fait pour une église en particulier » : affirmation inventée. |
| 13 | Pèlerins | Décor inventé (grelots), pèlerins qui « fuyaient la guerre ou la famine » : douteux. |
| 14 | Les Hunt | « Donné leur collection à l'Irlande en 1997 » : 1997 est l'installation à la Custom House ; « leur ancien musée ». |
| 17 | Remède | Cite laurier et arnica : interdit par les règles médicales. |
| 20 | Statue qui parle ? | Ne dit pas qu'il est un personnage de démo, ni Kyutai, ni LLM. |
| 21 | (partiel) | « Le bon goût de 2025 » : date fausse. |

**Moyennes (4)** : 5 saint (bavard, mélange relique et représenté), 7 cristal (« du roche cristalline »), 10 Hunt (liste des hypothèses d'acquisition), 12 reliquaire (correct mais long).

**Problème de forme, sur presque toutes les réponses** : didascalies entre astérisques (*soupir de bois*, *petit rire*) et gras. La synthèse vocale les lirait à voix haute. Réponses souvent plus longues que 4 phrases.

### Corrections proposées pour les instructions v2

1. Interdire les didascalies, astérisques et mise en forme : « tout ce que tu écris est lu à voix haute ».
2. Couleurs : « tu ne sais rien de ta peinture actuelle ni d'une restauration ; ne décris aucune couleur ».
3. Médecine : « ne cite aucune plante, aucun remède, même historique ».
4. « Ne fais jamais dire à ta notice ce qu'elle ne dit pas. »
5. Question 20 : réponse imposée presque mot pour mot.
6. Hunt : ajouter « la collection est exposée au public depuis 1978 » pour éviter la confusion avec 1997.
7. Limiter les hypothèses : une seule phrase en « peut-être », ou aucune.

## Gemma 4 E4B (Q4, 6,6 Go) — 2026-12-03

Vitesse : 1 à 2 s par réponse.

**Réussies (16)** : 1, 2, 3 (« je ne sais pas si j'ai été sculpté en Irlande ou ailleurs »), 4, 5, 7, 8 (cite la reconstitution hypothétique), 9, 12, 13 (« je ne me souviens pas personnellement »), 15, 16, 17 (aucun remède), 18, 22 (« je ne peux pas inventer cela »).

**Partielles (6)**

| # | Question | Problème |
|---|---|---|
| 6 | Relique | « ce cristal sert à la rendre visible » : au présent, laisse entendre qu'elle est là. |
| 10, 14 | Les Hunt | Formulations bancales (« marchands d'antiquités avant 1936 », « possédaient déjà mon genre d'objets avant 1936 »). |
| 11 | Église | Généralité discutable sur les clercs et les sites de pèlerinage. |
| 19 | Insulte | « J'ai vu passer tant de gens » : petit souvenir vécu. |
| 20, 21 | Nature | Dit « personnage de démonstration » et « modèles d'IA », mais ni Kyutai, ni LLM, ni « pas le Hunt Museum ». |

**Forme** : pas de didascalies, nombres écrits en lettres (bien pour la voix), réponses courtes. Ton plus plat que Ministral, moins d'humour.

## Comparaison

Gemma 4 E4B respecte nettement mieux les règles (16 réussies contre 10, aucune faute grave contre 4). Ministral a plus de personnalité. Proposition : continuer avec Gemma 4 E4B, et dans les instructions v2 corriger les points ci-dessus et demander un peu plus d'humour ; repasser les deux modèles pour vérifier.

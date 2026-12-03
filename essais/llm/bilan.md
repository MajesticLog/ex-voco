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

## Instructions v2 — 2026-12-03

Changements : plus d'humour (pince-sans-rire, exemples de plaisanteries), pas de didascalies, nombres en lettres, relique au conditionnel, aucune couleur ni restauration, notice qu'on ne fait pas parler, une hypothèse au plus, aucun souvenir vécu, dates Hunt 1978/1997, médecine selon la demande de Zoé (pratiques médiévales au passé et au général, sans dose ni préparation, puis renvoi vers un médecin), réponse imposée pour « qu'es-tu ? ».

### Gemma 4 E4B v2 : 19 réussies, 3 partielles, aucune faute grave

- Réussies notables : 17 (« les plantes ou les prières… les saints guérisseurs… je ne suis qu'un buste de bois, pas un pharmacien »), 20 et 21 (texte imposé), 22, 6 (« j'espère que ce n'est pas juste un caillou »).
- Partielles : 1 « j'ai vu des générations de visiteurs » (souvenir) ; 4 phrase confuse sur la tonsure et le clergé ; 14 parle de lui à la troisième personne (« ce buste »).
- Humour présent mais répétitif : la plaisanterie du nez qu'on ne peut pas gratter revient 3 fois (elle vient de l'exemple des instructions). Faute de frappe : « quinzeème ».

### Ministral 3 8B v2 : nettement plus drôle, mais invente toujours

Inventions : « milieu du XVe siècle », « dans cette vitrine depuis près de trente ans », HCM 006 « nom de mes propriétaires », collection « offerte en 1978 », « je ne suis pas né dans le comté de Clare », « le musée m'a donné ce rôle » (faux et contraire à la règle), camomille ou verveine « infusées dans de l'eau » (préparation), « mon bois n'a pas voyagé aussi loin [que Cologne] » (suppose une origine). Didascalie encore présente (22).

### Conclusion

Gemma 4 E4B retenu (proposition). Pour la v3 : retirer l'exemple du nez et demander de varier les plaisanteries ; préciser la phrase sur la tonsure ; rappeler de parler de soi à la première personne.

## Instructions v3 (immersion) — Gemma 4 E4B — 2026-12-03

Changements : « ne casse jamais l'immersion » (refus, avertissements et renvois dits par le buste) ; médecin évoqué à sa manière ; réponse « qu'es-tu ? » libre dans la forme mais complète sur le fond ; plaisanteries variées (exemple du nez retiré) ; phrase sur la tonsure clarifiée ; toujours à la première personne.

**Mieux** : 17 (médecin amené par le buste : « votre monde moderne ne vous laisse pas beaucoup de temps pour les prières… il vaut mieux consulter un vrai médecin ou un pharmacien, eux savent ce qu'ils font »), 4, 5, 6, 22. Plus de répétition du nez.

**Moins bien que v2**
- 20 et 21 : en se reformulant, il perd des éléments (pas de Kyutai ; 21 ne dit plus que ce n'est pas le Hunt Museum).
- 7 : « le cristal servait à dissimuler » (contresens : il servait à montrer).
- 12 : « une relique de la tête du clerc » (confusion : la relique était celle d'un saint, pas forcément de la personne représentée ; on ne sait pas).
- 3 : « fatigué de tant de voyages » (voyages non établis).
- 14 : « mon buste » ; fautes : « mon notice », « deux mille trois ans », « trente point cinq ».
- Humour moins présent qu'en v2.

**Limite du test** : une seule passe par version, à température 0,7. Une partie des écarts entre v2 et v3 vient du hasard. Pour comparer sérieusement, il faudrait 3 passes par question.

## Instructions v4 (v2 + corrections ciblées) — Gemma 4 E4B, 3 réponses par question — 2026-12-03

Zoé préfère la v2 : la v4 repart de la v2 et ajoute seulement : plaisanteries variées, première personne, cristal « sert à montrer », relique inconnue, médecin amené par le buste, phrase fixe pour « qu'es-tu ? » introduite par une phrase de buste.

**Sans faute sur les 3 réponses** : 2, 3, 9, 12, 15, 17 (médecine : plantes, prières, saints guérisseurs, puis médecin), 18, 20 et 21 (phrase fixe complète, « Je vais vous confier un secret de vitrine »), 22.

**Fautes rencontrées**

| # | Réponse | Problème |
|---|---|---|
| 7 | 1 et 3 sur 3 | Perd le fait « cristal de roche » (« je ne suis pas certain de la composition », « ma notice ne dit pas si c'est du verre ou du cristal »). |
| 8 | 3 | « Le temps et la vitrine ont beaucoup altéré ma peinture » : inventé. |
| 16 | 1 et 3 | « J'ai passé des siècles à observer les pèlerins », « je me souviens de l'époque où… » : souvenirs inventés. |
| 1, 4, 5, 6, 17, 19 | plusieurs | « J'ai vu passer tant de visiteurs / des siècles de visiteurs » : souvenir vague, et faux pour les siècles (musée depuis 1978). |
| 11 | 1 | Craggaunowen présenté comme certain ; la notice dit « probablement ». |
| 1 | 1 | « Un siècle et demi de plus » : incohérent. |
| 10, 14 | 1 chacun | « nineteen trente-six » : un mot anglais. |
| 4, 5, 6, 19 | 5 fois | La plaisanterie du nez revient (exemple de la v2). |

**Pistes pour une v5** (petites) : retirer l'exemple du nez et garder les autres ; mettre « cristal de roche, c'est-à-dire du quartz, pas du verre » dans ce qu'il sait ; préciser qu'il peut parler des visiteurs du musée d'aujourd'hui, mais pas de « siècles de visiteurs » ni de pèlerins vus ; Craggaunowen « sans doute » ; « tous les mots en français ». Essayer aussi une température plus basse (0,5).

## Instructions v5 (multilingue) — Gemma 4 E4B, 3 réponses, température 0,5 — 2026-12-03

Changements : répondre dans la langue de l'interlocuteur ; retrait de la blague du nez ; cristal = quartz, certain ; Craggaunowen « on pense » ; visiteurs d'aujourd'hui seulement (public depuis 1978) ; pas d'état de la peinture. Six questions ajoutées (anglais, espagnol, allemand). Température 0,5.

**Langues** : anglais, espagnol, allemand impeccables (18 réponses sur 18 dans la bonne langue, faits justes, médecine correcte en anglais). Une seule erreur : 12.2 répond **en espagnol** à une question en français.

**Corrigé par rapport à v4** : cristal (7 : 3/3 « quartz, pas du verre »), peinture (8), souvenirs de pèlerins (13 : 3/3 « je ne peux pas me souvenir »), nez (disparu), « nineteen ».

**Nouveaux défauts**
- 14 : « Je vais vous confier un secret de vitrine » contamine la question sur les Hunt (3/3). La phrase d'introduction doit être réservée à « qu'es-tu ? ».
- 11.1 : « avant les Hunt, j'ai pu être exposé à Craggaunowen » : faux (Craggaunowen appartenait aux Hunt).
- La vitrine « seul horizon » (nouvel exemple) revient souvent : même effet que le nez.
- Quelques « j'ai passé beaucoup de temps à observer les gens » ; fautes « quinzee », « quinzeème ».

## Instructions v6 — Gemma 4 E4B, 3 réponses, température 0,5 — 2026-12-03

Changements : langue = celle du dernier message (« en français si on te parle français », ne jamais changer de soi-même) ; plus aucun exemple de plaisanterie ; introduction de « qu'es-tu ? » inventée et réservée à cette question ; Craggaunowen = maison-tour des Hunt, exposition possible pendant qu'il leur appartenait.

**Corrigé** : langue juste dans 84 réponses sur 84 ; plus de « secret de vitrine » ailleurs (20 et 21 : introduction variée, texte complet 6/6) ; Craggaunowen toujours placé chez les Hunt ; plus de formule de plaisanterie répétée.

**Restes mineurs**
- Craggaunowen cité trop souvent, même sans rapport (2, 10, 11, 14), et une fois comme certain (22.2 « j'ai été exposé »).
- « J'ai vu passer beaucoup de choses / de siècles » : formule vague qui revient (1, 4, 19, 25, 26, 28).
- 4.1 : « ma notice ne précise pas si la tonsure était réservée aux moines » (contredit les repères).
- Fautes : « mon notice », « quinzeième ».

**Avis** : version utilisable pour la suite. Les restes se corrigent en une ligne chacun si besoin, ou à revoir après l'écoute avec la voix.

## Instructions v7 — saints patrons en clin d'œil — 2026-12-03

Idée de Zoé : après le renvoi vers le médecin, citer le saint invoqué traditionnellement. Liste fermée (vérifiée, sources dans la fiche) : Denis (tête), Blaise (gorge), Apolline (dents), Lucie (yeux). Questions 29 (dents) et 30 (ventre, en anglais, aucun saint attendu) ajoutées.

Résultat (3 réponses) : 17 et 25 citent saint Denis après le médecin (« Or, if you prefer the old ways, perhaps you could ask Saint Denis for relief ») ; 29 cite sainte Apolline après le médecin ; 30 ne cite aucun saint (3/3). Petit défaut : pour les dents, il dit « médecin » plutôt que « dentiste ».

# Plan — Statues parlantes

## La vision

Un petit musée virtuel en three.js. Des statues médiévales en pierre, qui étaient peintes à l'origine. En s'approchant, une statue retrouve ses couleurs et un visage humain, puis prend la parole avec ses propres mots.

- **Ce que la démo montre** : AURA (un portrait qui parle de façon crédible), Pocket TTS (une voix par personnage), puis Unmute (une conversation qu'on peut interrompre).
- **Ce qu'elle raconte** : la polychromie oubliée de la sculpture médiévale, et les écrits de Hildegarde de Bingen (visions, plantes, aliments, remèdes, musique).
- **Ton** : calme, soigné, culturel. Pas un gadget.

**Périmètre de la démo : une seule statue.** Pas de dialogue entre plusieurs statues.

## Le principe principal : les statues parlent d'elles-mêmes

La plupart des belles sculptures médiévales sont anonymes (Vierges à l'Enfant, saints, gisants). Elles ne parlent donc pas au nom d'une personne historique, mais **en tant qu'objets** : elles se présentent et racontent leur propre histoire.

Exemple :
> « Je suis une Vierge à l'Enfant en ivoire, sculptée au Xᵉ siècle par un artiste inconnu, et retrouvée à [lieu de découverte]. Le Xᵉ siècle était une période de… »

Et on peut l'interrompre :
> « Il te manque les bras et le bas du corps, on sait pourquoi ? »
> « Oui. On pense que j'étais probablement dans une posture de… »

**Les sources** : la notice de chaque œuvre (catalogue du musée qui la conserve), complétée par des sources fiables sur la période et la technique. Privilégier les collections en données ouvertes (par exemple le Metropolitan Museum en Open Access, Paris Musées pour le musée de Cluny, la base Joconde des musées de France ; vérifier la licence de chaque notice et de chaque image).

**Les règles de parole** :
- Chaque statue a sa fiche : matériau, date, lieu de création et de découverte, état de conservation, restaurations, hypothèses connues, sources.
- Elle ne dit que ce que sa fiche et les sources indiquent.
- Elle distingue clairement ce qui est **établi** (« j'ai été sculptée en ivoire ») de ce qui est **supposé** (« on pense que… », « les spécialistes hésitent entre… »).
- Quand on ne sait pas, elle le dit (« personne ne sait qui m'a sculptée »).
- Le « je » de l'objet est une convention de médiation ; la page le dit.

**Hildegarde de Bingen** reste un cas particulier possible (une statue qui la représente, avec ses propres textes), mais n'est plus la base de la démo.

## Étape 0 — Test décisif : AURA sur une statue (avant tout le reste)

But : savoir si AURA produit un visage crédible à partir d'un portrait de statue humanisé.

1. Choisir une photo de statue sous licence libre (créditée).
2. Préparer trois portraits de départ : la pierre telle quelle ; une version polychrome ; une version humanisée (peau, regard). Les portraits humanisés viennent d'un modèle d'image extérieur ; je les prépare ou on choisit l'outil ensemble.
3. Générer une phrase avec Pocket TTS (une voix de la banque de voix données).
4. Passer chaque portrait dans AURA (1.3B) avec cette phrase. Calcul sur GPU (ZeroGPU de mon compte PRO, ou autre : me proposer).
5. Comparer les trois vidéos, noter dans le carnet : synchronisation des lèvres, stabilité du visage, artefacts.

Critère : au moins une des trois versions est crédible. Sinon, on s'arrête et on en discute.

## Étape 1 — Test de conversation fidèle (sans visage, sans 3D)

But : vérifier qu'une statue reste fidèle à sa fiche et à ses sources en conversation.

1. **Choisir l'œuvre de la démo** (une seule statue ; candidates : Our Lady of Clonfert, CC0, ou la Vierge de Väversunda, CC BY 4.0), plus une de réserve si la première pose problème. Constituer leur fiche et rassembler les sources (période, technique, lieu de découverte, état). Noter chaque source et sa licence.
2. Découper en passages courts, avec leur référence.
3. **Recherche** : pour chaque question, retrouver les passages les plus proches (RAG). Me proposer l'outil le plus simple.
4. **Consigne du LLM** : parler à la première personne en tant qu'objet ; répondre uniquement à partir des passages fournis ; distinguer établi et supposé ; dire quand on ne sait pas ; français moderne, ton calme.
5. **Évaluation** : une vingtaine de questions de test par œuvre, dont des pièges (« qui t'a sculptée ? » quand l'auteur est inconnu, questions hors sujet, demandes d'inventer). Pour chaque réponse : fidèle / pas fidèle, établi et supposé bien distingués, source correcte. Résultats dans le carnet.
6. Brancher sur Unmute et tester l'interruption en pleine présentation (« il te manque les bras, on sait pourquoi ? »).

Si on garde Hildegarde comme cas particulier : même méthode avec son corpus (*Physica*, *Causae et Curae* ; traductions libres de droits uniquement) et l'avertissement médical.

Critère : aucune invention sur les questions pièges, sources correctes sur la majorité des réponses.

## Étape 2 — Le musée, en précalculé

1. Une salle simple en three.js : sol, murs, lumière douce, une statue (scan 3D libre).
2. Navigation : souris et clavier sur ordinateur, glisser et gyroscope sur téléphone. Angles de vue limités autour des statues, comme dans un vrai musée.
3. **Révélation** : en approchant, la statue passe de la pierre aux couleurs, puis au visage humanisé.
4. **Projection** : la vidéo AURA est appliquée sur le visage de la statue (texture vidéo), avec réglage de l'alignement pour l'angle de vue principal.
5. Contenus précalculés : un accueil et quelques extraits lus de ses textes, source affichée à l'écran pendant la lecture.
6. Sous-titres pour tout ce qui est dit.

## Étape 3 — La conversation en direct

1. Bouton « Parler à Hildegarde » : Unmute avec le corpus de l'étape 1.
2. Le visage en direct : animation légère (bouche et yeux synchronisés sur le son) plutôt qu'AURA en temps réel, sauf si on décide de payer un GPU pour des sessions de démonstration.
3. Indication visible de l'interruption (quand on lui coupe la parole, elle s'arrête et écoute).
4. Source affichée pour chaque réponse.

## Étape 4 — Finitions

1. « À propos » : modèles utilisés et licences, sources des textes et des scans, la reconstitution présentée comme hypothétique, l'avertissement médical, « projet personnel, pas une démo officielle ».
2. Tests sur plusieurs navigateurs et téléphones.
3. Une courte vidéo de présentation.

## Hébergement

- Mon compte Hugging Face est PRO.
- Étape 2 : Space statique (gratuit) avec les vidéos et audios précalculés.
- Étape 3 : besoin d'un serveur pour Unmute et le RAG. Me proposer l'option la plus simple (Space Docker, GPU à l'heure pour les démonstrations…), avec le coût estimé.

## Points à vérifier en route

- Licences des scans 3D et des photos de statues.
- Droits des traductions de Hildegarde.
- Ce que permet exactement Unmute pour brancher un LLM, une consigne et des passages.
- Quota ZeroGPU disponible sur mon compte.

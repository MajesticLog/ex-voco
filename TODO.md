# TODO — Statues parlantes (ex-voco)

Liste des actions concrètes. Le plan et les décisions sont dans `PLAN.md` ; le détail de chaque étape dans `CARNET.md` (local).
Cocher au fur et à mesure.

## Où on en est (2026-12-07)

- Page `site/index.html` : buste du Hunt Museum dans l'abside de Montfred, pénombre, navigation bornée (±45°, 0,8–2,5 m).
- Visage polychrome (hypothétique) projeté sur le scan ; projecteur avec occultation (le cou ne reçoit pas le menton).
- Étape 2.5 faite : 4 questions × 2 langues (fr/en), boutons dans la page, vidéos précalculées
  `site/projection/<id>.webm|mp4` (Pocket TTS -> AURA -> stabilisation + recalage des yeux, 32 images/s).
- Textes validés : `contenu/reponses.md` ; questions : `contenu/questions.md`.
- Tests : `outils/tests/tester_site.py`, `tester_navigation.py`, `tester_video.py` (Chromium + Firefox, bureau + téléphone).
- Essai « parler à une œuvre » (2026-12-07) : AURA sur 9 portraits peints de `tableaux_tests/` (local), versions brute et cadrée sur le visage,
  voix féminine 12080 et masculine 1406 -> `essais/tableaux/` (page `comparer.html`).
- Consignes par œuvre : `personnage/commun.md` + `personnage/oeuvres/<oeuvre>.md`, assemblées par `outils/personnage/assembler.py`
  (buste inchangé) ; série de questions hors sujet commune : `personnage/hors_sujet.md`.

## Recettes (pour reprendre)

- Unmute sur la L40S de Kyutai : `ssh -N -L 8080:localhost:80 root@51.159.143.186` (ssh de Windows), puis http://localhost:8080, personnage « Buste-reliquaire », casque conseillé. Relancer : `ssh root@51.159.143.186 "cd ~/statues/unmute && docker compose up -d"`. Tests : outils/direct/ (voir CARNET.md, 2026-12-05).
- Conversation en direct dans la page (buste ou Charles VII) : sur la machine, Unmute et le relais en marche, **relais sur le port 8767** (le 8765 y est pris par un autre programme) : `cd ~/statues/relais && export PATH=$HOME/.local/bin:$PATH && nohup uv run --with "sphn==0.2.*" --with websockets --with numpy python relais.py 8767 > relais.log 2>&1 &` ; consignes des tableaux dans `~/statues/consignes/` (recopier `personnage/consignes/charles7.md` après chaque changement : le relais la relit à chaque conversation) ; sur ce PC : `ssh -N -L 8765:localhost:8767 root@51.159.143.186`, `python -m http.server 8000` à la racine, http://localhost:8000/site/ , choisir le buste ou Charles VII, bouton « Parler ». Test du tableau sans serveur : `uv run --system-certs --with playwright --with websockets python outils/tests/tester_tableau.py DOSSIER`. Test : `uv run --system-certs --with playwright python outils/tests/tester_direct.py DOSSIER essais/etape3/micro_test.wav`.
- MoshiRAG sur la même machine : `bash ~/statues/moshirag_lancer.sh` (arrête Unmute), puis `bash ~/statues/moshirag_arreter.sh` (relance Unmute).

- Changer la consigne d'une œuvre : modifier `personnage/oeuvres/<oeuvre>.md` (ou `personnage/commun.md` pour toutes),
  puis `python outils/personnage/assembler.py` (ne jamais modifier `personnage/instructions.md` ni `personnage/consignes/` à la main).
  Questions : `OEUVRE=buste_reliquaire SERIE=hors_sujet python outils/llm/questions_pieges.py gemma4:e4b` (SERIE : pieges, hors_sujet, tout).
- Tableaux : `PYTHONIOENCODING=utf-8 python outils/tableaux/tester_aura.py [NOM ...]` (environ 2 min par vidéo), puis ouvrir
  http://localhost:8000/essais/tableaux/comparer.html (serveur à la racine) ; test : `uv run --system-certs --with playwright python outils/tests/tester_comparer.py DOSSIER`.
- Changer une réponse : modifier `contenu/reponses.md`, supprimer `essais/parler/<id>/voix.wav`, `video.mp4` et
  `site/projection/<id>.*`, puis `PYTHONIOENCODING=utf-8 python outils/chaine/produire.py <id>` (environ 4 min par réponse ;
  carte graphique libre : arrêter ComfyUI, décharger Ollama).
- Nouveaux premiers jets de réponses : `python outils/chaine/reponses.py` (Ollama + Gemma 4 E4B), relire `essais/parler/relecture.md`.
- Voir la page : à la racine du dépôt, `python -m http.server 8000`, ouvrir http://localhost:8000/site/ (`?langue=en`).
- Tests : `uv run --system-certs --with playwright python outils/tests/tester_video.py essais/etape2/video`
  (idem `tester_site.py DOSSIER site/index.html SUFFIXE`, `tester_navigation.py`).

## Prochaines étapes

- [ ] **Zoé** : regarder et écouter les 8 réponses dans la page (lèvres, yeux, voix anglaise avec la voix 1406 française).
- [x] `personnage/instructions.md` v8 testée sur les questions d'identité (2026-12-04).
- [ ] Instructions : siècle parfois écrit « XVe » ou « quinzee » (doit être en toutes lettres) ; « tonsured clerk » -> « tonsured cleric » en anglais. Repasser les 22 questions pièges (`outils/llm/questions_pieges.py`).
- [ ] 2.6 Sous-titres des réponses (texte de `contenu/reponses.md`, minutage à partir de l'audio).
- [ ] 2.7 « À propos » dans la page, mentions obligatoires :
  - « Je suis un personnage de démonstration. Ma voix et mon visage animé sont produits par des modèles d'IA de Kyutai,
    et mes réponses par un modèle de langage. Ce n'est pas le Hunt Museum qui me fait parler. » (retiré des réponses le 2026-12-04) ;
  - polychromie et visage = reconstitution hypothétique ; image produite par Qwen-Image-Edit (pas Kyutai) ;
  - « contenu historique, pas un conseil médical » ;
  - crédits : AURA (CC BY-NC 4.0, code non commercial), Pocket TTS, voix CML-TTS 1406, Hunt Museum (CC0), Montfred (medieval.cat, CC BY 4.0), three.js, Gemma, MediaPipe ;
  - projet personnel, pas une démo officielle de Kyutai.
- [ ] Vérifier les licences de Qwen-Image-Edit-2511 et de la LoRA Lightning (`CREDITS.md`) ; ajouter Gemma 4 à `CREDITS.md`.
- [ ] Défauts connus : visage un peu clair (essayer `?intensite=0.6`) ; yeux peints ouverts sur des paupières sculptées mi-closes ;
  léger saut à la jonction des blocs d'AURA (image 141 environ).
- [x] Étape 3 (essai de nuit, 2026-12-05) : Unmute marche sur la L40S de Kyutai (Zoé l'a testé au micro) ; AURA trop lent pour le direct (2 s par seconde de vidéo) ; MoshiRAG marche mais invente parfois et ne joue pas la statue. Détail : CARNET.md.
- [ ] **Zoé** : écouter essais/etape3/ (unmute/presentation, changement_langue ; moshirag/*.wav ; aura/qui_fr_l40s.mp4).
- [ ] Consigne v9 (`personnage/instructions.md`) à valider : à « qui te fait parler », nommer Kyutai (voix, oreilles, visage AURA) ; « un buste n'a jamais eu de bras » ; pas de plaisanterie avec des comparaisons d'âge.
- [ ] Décider : MoshiRAG pour les questions générales sur le Moyen Âge ? (anglais seulement, voix Moshika, erreurs sur l'objet lui-même) ; sinon Unmute seul avec une consigne élargie.
- [x] Étape 3 suite : conversation en direct dans la page (relais, bouton « Parler au buste », visage = vidéos AURA muettes selon le volume) (2026-12-06).
- [x] Zoé a testé la conversation en direct au micro : « marche très bien » (2026-12-06).
- [x] Interface d'après la maquette (accueil, chargement, scène « Parler », À propos, langue) dans site/index.html ; guide pour tester sans Zoé : docs/TESTER.md (2026-12-06).
- [ ] Fiche : recopier la phrase du Hunt Museum sur les restes de polychromie, avec sa source (« À propos » le dit déjà, d'après Zoé).
- [ ] Choix final des polices (pour l'instant Pirata One et Cormorant Garamond).
- [ ] Si une H100 est disponible : AURA en direct à la place des vidéos muettes (README AURA : temps réel sur H100).
- [ ] Plus tard : polychromie fixe cuite depuis plusieurs vues ; hébergement (Space Hugging Face ?).
- [ ] **Zoé** : supprimer les dossiers vides `C:\essais\decor` et `C:\essais` ; la branche locale `sauvegarde-avant-nettoyage` peut être supprimée (ne pas la pousser).

### « Parler à une œuvre » (2026-12-07)

- [ ] Finir la production des 18 vidéos de tableaux, tester `comparer.html` (Chromium + Firefox), noter dans le carnet.
- [ ] **Zoé** : regarder `essais/tableaux/comparer.html` (bouche, yeux, déformations ; profil de Pisanello ; yeux vides de Modigliani ; brut contre cadré).
- [ ] Recomposition : `outils/tableaux/recomposer.py` (AURA sur le visage cadré, stabilisation, retour dans le tableau entier avec masque adouci) ; essai sur Charles VII et la Joconde.
- [x] Série hors sujet sur le buste (Gemma) : tenue ; consignes récitées 1/3, « XVe » en chiffres (2026-12-07).
- [x] Tableau pilote Charles VII : fiche, consigne v5, visages parlants, page (vue 2D), relais par œuvre, tests locaux ; serveur prêt (2026-12-07).
- [ ] **Zoé** : essai en direct de Charles VII (recette plus haut) : voix 4193, visage posé sur le tableau, fidélité des réponses (Mistral ajoute parfois des faits : voir CARNET).
- [ ] **Zoé** : blocs communs « consignes » (ne pas réciter ses instructions) et « ecoute » (question mal entendue) aussi pour le buste ?
- [ ] Mistral : quelques ajouts restent (hypothèses, « sacré à Bourges ») ; piste : température plus basse dans Unmute (à vérifier dans son code), ou consigne plus courte.
- [ ] Deuxième œuvre complète : fiche sourcée, `personnage/oeuvres/<oeuvre>.md` (domaine, hors domaine), `personnage/pieges/<oeuvre>.md`. Candidats : Fayoum ou Petrus Christus (modèles anonymes).
- [ ] Plus tard : variations de voix ; un personnage par œuvre dans Unmute (`maj_personnage.py` à généraliser) ; la page choisit le personnage selon l'œuvre.
- [ ] Vérifier les identifications et la source des images de `tableaux_tests/` avant tout usage public.

## Fait (résumé ; détail dans CARNET.md)

- [x] Préparation : statue (Reliquary Bust, CC0, sans NoAI), git, crédits (2026-12-02)
- [x] Étape 0 : AURA et Pocket TTS en local (RTX 5080, 12,3 Go) ; portrait polychrome ; voix cml-tts/fr 1406 (2026-12-03)
- [x] Étape 1 : fiche sourcée, instructions du personnage, questions pièges ; LLM Gemma 4 E4B (2026-12-03)
- [x] Étape 2.1–2.2 : salle, décor Montfred découpé et recuit, pénombre, navigation (2026-12-03)
- [x] Projection : portrait guidé par la géométrie, masque, vidéo AURA stabilisée, bugs nez/yeux, 32 images/s (2026-12-04)
- [x] Étape 2.5 : 4 questions fr/en précalculées, boutons, README anglais avec GIF (2026-12-04)

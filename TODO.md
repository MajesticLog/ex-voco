# TODO — Statues parlantes (ex-voco)

Liste des actions concrètes. Le plan et les décisions sont dans `PLAN.md` ; le détail de chaque étape dans `CARNET.md` (local).
Cocher au fur et à mesure.

## Où on en est (2026-12-07, fin de session)

- **Accueil** (`site/index.html`) : carrousel d'œuvres (une au centre, plus grande ; flèches d'une œuvre à la fois),
  sous chaque œuvre sa technique (projection mapping / tableau animé) et les modèles (AURA, Unmute) ; sous-titre
  « Des œuvres d'art prennent la parole. Parlez-leur pour découvrir leur histoire. » ; pied de page en bas.
- **Buste-reliquaire** (3D, chapelle de Montfred) : visage projeté (yeux, nez, bouche seulement :
  `site/projection/masque_centre.png`), indice « Faites glisser pour tourner autour du buste », 4 réponses
  précalculées fr/en en secours.
- **Cinq tableaux** en vue 2D : Charles VII (Fouquet), Homme africain (Mostaert), Princesse d'Este (Pisanello),
  Homme du Fayoum, Femme du Fayoum. Visage AURA recomposé dans le tableau ; salut enregistré après 10 s sans « Parler ».
- **Direct** (Unmute sur la L40S de Kyutai, Mistral Small 3.2) : marche pour les six œuvres.
  - L'œuvre ne parle plus en premier ; elle relance après 10 s de silence (patch d'Unmute, `outils/direct/serveur/LISEZMOI.md`).
  - Plus d'« L'œuvre écoute / parle » ; la phrase comprise s'affiche.
  - Consignes : faits sur l'œuvre stricts, époque en général libre ; noms de la personne représentée variés.
  - Le relais note « entendu » / « dit » dans `relais.log` (phrases des testeurs : à effacer après les tests).
- **Voix anglaises : reportées** (choix de Zoé, budget de temps). En anglais, les œuvres gardent leur voix française
  (accent français). Présélection prête si on y revient : voir « Plus tard ».
- Tout est poussé sur GitHub (dernier commit de code : 1dc3ab3) ; reste à pousser la mise à jour des documents.

## Prochaine étape : l'hébergement

- [ ] Attendre la réponse sur la machine d'hébergement (machine, adresse, durée ; contacts dans notes/).
- [ ] Plan à proposer à Zoé avant tout changement :
  - page servie en https (le micro l'exige hors de localhost) ;
  - relais en `wss://` derrière un proxy (plus de tunnel SSH) ;
  - jeton d'accès dans une variable d'environnement, jamais dans le code ;
  - limite de conversations simultanées (une carte graphique) ;
  - effacer `relais.log` ou ne plus y noter les phrases des visiteurs (vie privée).

## Recettes (pour reprendre)

- **Tunnels depuis ce PC** (à rouvrir s'ils tombent : symptôme « Conversation indisponible ») :
  `ssh -N -o ServerAliveInterval=20 -L 8765:localhost:8767 -L 18002:localhost:8002 root@51.159.143.186`
  (ssh de Windows : celui de Git Bash n'a pas la clé). 8765 -> relais, 18002 -> Mistral.
- **Voir la page** : à la racine, `python -m http.server 8000`, ouvrir http://localhost:8000/site/ (`?langue=en`,
  `?ecran=charles7`…). Unmute brut : `ssh -N -L 8080:localhost:80 root@51.159.143.186`, http://localhost:8080.
- **Relais** (serveur, port 8767 : le 8765 y est pris) : PID par `ss -ltnp | grep 127.0.0.1:8767`, `kill`, puis
  `cd /root/statues/relais && export PATH=$HOME/.local/bin:$PATH && (nohup uv run --with sphn==0.2.* --with websockets --with numpy python relais.py 8767 >> relais.log 2>&1 &)`.
  Depuis PowerShell, échapper les `$` avec un accent grave. Copier `outils/direct/relais.py` par `scp` avant.
  Journal : `ssh root@51.159.143.186 "grep -E 'entendu|dit :' /root/statues/relais/relais.log | tail -30"`.
- **Unmute** : `ssh root@51.159.143.186 "cd ~/statues/unmute && docker compose up -d"`. Patch « ne parle pas en
  premier » et retour en arrière : `outils/direct/serveur/LISEZMOI.md`.
- **Nouvelle voix sur le serveur** : `uvx hf download kyutai/tts-voices --local-dir voix <wav> <wav>.1e68beda@240.safetensors`
  dans `/root/statues`, puis `docker compose restart tts` (une voix inconnue retombe sans erreur sur la voix par défaut).
  Essai direct du TTS : `/root/statues/tts_essai.py` (IP du conteneur tts : 172.18.0.5).
- **Changer une consigne** : modifier `personnage/oeuvres/<oeuvre>.md` (ou `personnage/commun.md`), puis
  `python outils/personnage/assembler.py`, puis copier `personnage/consignes/<oeuvre>.md` dans `/root/statues/consignes/`
  (relue à chaque conversation). Ne jamais modifier `personnage/consignes/` ni `personnage/instructions.md` à la main.
  Questions pièges avec Mistral (tunnel 18002) :
  `OEUVRE=x SERIE=tout python outils/llm/questions_pieges.py mistral-small-3.2-24b http://127.0.0.1:18002/v1`
  (SERIE : pieges, hors_sujet, tout).
- **Visages d'un tableau** : `PYTHONIOENCODING=utf-8 python outils/tableaux/produire_visages.py OEUVRE` (étapes déjà
  faites sautées ; pour refaire, supprimer `site/tableaux/OEUVRE/parle_*` ou `salut_*` et le dossier correspondant
  dans `essais/tableaux/site_OEUVRE/`).
- **Réponses du buste** : modifier `contenu/reponses.md`, supprimer `essais/parler/<id>/voix.wav`, `video.mp4` et
  `site/projection/<id>.*`, puis `PYTHONIOENCODING=utf-8 python outils/chaine/produire.py <id>` (≈ 4 min par réponse ;
  carte graphique libre).
- **Tests** (Chromium + Firefox, bureau + téléphone) :
  - `uv run --system-certs --with playwright --with websockets python outils/tests/tester_tableau.py DOSSIER` ;
  - `uv run --system-certs --with playwright python outils/tests/tester_video.py DOSSIER` ;
  - `uv run --system-certs --with playwright python outils/tests/tester_direct.py DOSSIER essais/etape3/micro_test.wav`
    (tunnel ouvert) ; aussi `tester_site.py`, `tester_navigation.py`.

## À valider par Zoé

- [ ] Saluts des tableaux (brouillons de Claude) : Mostaert, Pisanello, Homme et Femme du Fayoum (`outils/tableaux/produire_visages.py`).
- [ ] « Ce qu'on voit » dans `fiche/fayoum_homme.md` et `fiche/fayoum_femme.md`.
- [ ] Écouter les deux Fayoum en direct (voix, visage) ; une conversation sur l'époque avec l'Homme africain ;
  le silence de 10 s après « Parler ».
- [ ] « Charles Quint » : si la mauvaise prononciation revient, lire les lignes « dit » du journal du relais.
- [ ] « Ne comprend pas » : après les tests, lire les lignes « entendu » du journal ; essayer au casque (écho probable).

## Améliorations possibles (non urgentes)

- [ ] Consignes : Mostaert dit encore souvent « la personne que je représente » ; la relance après silence est sèche
  (« Je suis là. ») ; Charles se présente à la première question ; Fayoum homme « peut-être symbole de richesse ».
- [ ] Relire les pages du Met et du Brooklyn Museum (erreurs 429 le 2026-12-07) ; compléter les fiches Fayoum.
- [ ] Buste : siècle parfois en chiffres (« XVe ») ; « tonsured clerk » -> « tonsured cleric ».
- [ ] Vérifier les licences de Qwen-Image-Edit-2511 et de la LoRA Lightning (`CREDITS.md`) ; ajouter Gemma 4 et Mistral à `CREDITS.md`.
- [ ] Défauts connus du buste : visage un peu clair ; yeux peints ouverts sur des paupières mi-closes ; léger saut vers l'image 141.
- [ ] Choix final des polices.
- [ ] Tunnel qui se relance seul (petite boucle sur ce PC), si l'hébergement tarde.

## Plus tard

- [ ] **Voix anglaises** (reporté le 2026-12-07, budget de temps de Zoé). Présélection faite, VCTK (CC BY 4.0, accent
  britannique, empreinte pour Unmute disponible), la plus proche en hauteur de chaque voix française : buste p227,
  Charles VII p254, Homme africain p232, Homme du Fayoum p243, Princesse p229, Femme du Fayoum p231.
  Échantillons : `essais/voix_en/` (page `ecouter.html`). Travail : le relais choisit la voix selon la langue
  (3e élément dans OEUVRES), voix sur le serveur + `restart tts`, refaire `parle_3` et `salut_en` des tableaux
  (`voix_en` dans `produire_visages.py`) et les 5 réponses `_en` du buste (`produire.py`), crédits VCTK.
- [ ] AURA en direct à la place des vidéos muettes si une H100 est disponible.
- [ ] Polychromie fixe cuite depuis plusieurs vues.
- [ ] Vérifier les identifications et la source des images de `tableaux_tests/` avant tout usage public.
- [ ] **Zoé** : supprimer `C:\essais\decor` et `C:\essais` (vides) ; la branche locale `sauvegarde-avant-nettoyage` peut être supprimée.

## Fait (résumé ; détail dans CARNET.md)

- [x] Préparation : statue (Reliquary Bust, CC0, sans NoAI), git, crédits (2026-12-02)
- [x] Étape 0 : AURA et Pocket TTS en local (RTX 5080, 12,3 Go) ; portrait polychrome ; voix cml-tts/fr 1406 (2026-12-03)
- [x] Étape 1 : fiche sourcée, instructions du personnage, questions pièges ; LLM Gemma 4 E4B (2026-12-03)
- [x] Étape 2.1–2.2 : salle, décor Montfred découpé et recuit, pénombre, navigation (2026-12-03)
- [x] Projection : portrait guidé par la géométrie, masque, vidéo AURA stabilisée, bugs nez/yeux, 32 images/s (2026-12-04)
- [x] Étape 2.5 : 4 questions fr/en précalculées, boutons, README anglais avec GIF (2026-12-04)
- [x] Étape 3 : Unmute sur la L40S de Kyutai ; conversation en direct dans la page, relais (2026-12-05 / 06)
- [x] Interface d'après la maquette ; guide `docs/TESTER.md` (2026-12-06)
- [x] Tableaux : Charles VII (pilote), Mostaert, Pisanello, Homme et Femme du Fayoum ; consignes par œuvre,
  questions pièges, Mistral Small 3.2 (2026-12-07)
- [x] Carrousel, projection du visage seul, indice 3D, Unmute qui attend le visiteur, consignes « époque libre » (2026-12-07)

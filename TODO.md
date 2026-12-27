# TODO — Statues parlantes (ex-voco)

Liste des actions concrètes. Le plan et les décisions sont dans `PLAN.md` ; le détail de chaque étape dans `CARNET.md` (local).
Cocher au fur et à mesure.

## Version tour Jean-sans-Peur (branche `tour-jean-sans-peur`, depuis le 2026-12-22)

Kyutai a répondu non. Proposition à la tour Jean-sans-Peur (contact : Agnès Lavoye) : version gratuite, QR code,
Space statique `Potiron/ex-voco-tour`. La version Kyutai reste sur `main`.
« Fini » pour la phase 1 : un Space public avec 4 portraits liés à Jean sans Peur qui répondent chacun à 2-3
questions (français et anglais), un QR code imprimable, tests verts.

### À faire, dans l'ordre

- [x] Branche, retrait du buste et du direct, pied de page (Zoé, lifeasaplant.com), « Mode d'emploi », français par
  défaut. Test : `outils/tests/tester_tour.py` (2026-12-22).
- [x] **Choisir et vérifier les portraits** (2026-12-22) : Jean sans Peur (KMSKA), Philippe le Hardi (KHM),
  Philippe le Bon (Berlin), Marguerite de Bavière (MSK Gand, recadrée), Isabelle de Portugal (Getty). Détails :
  `essais/tour/candidats/LISEZMOI.md` (local). À reporter dans `CREDITS.md` avec les fiches.
- [ ] **Fiches et réponses** (impact haut, coût moyen ; risque : fait inventé ; ≈ 1 h par portrait) : `fiche/`,
  `contenu/reponses_tableaux.md` ; une question sur le vêtement, en lien avec « La Mode au Moyen Âge ».
- [ ] **Visages et voix** (impact haut, coût moyen ; ≈ 30 min de calcul par portrait, carte graphique du PC) :
  `outils/tableaux/produire_visages.py`.
- [ ] Remplacer les 4 tableaux actuels dans la page, retirer leurs fichiers de la branche.
- [x] Space `Potiron/ex-voco-tour` créé et publié le 2026-12-23 : https://huggingface.co/spaces/Potiron/ex-voco-tour
  (page : https://potiron-ex-voco-tour.static.hf.space). Test en ligne : `tester_tour.py DOSSIER ADRESSE`.
- [ ] **Produire les 4 autres portraits** (≈ 1 h par portrait de calcul ; fermer les gros programmes : AURA prend
  ≈ 23 Go de mémoire) : `for o in marguerite_de_baviere philippe_le_bon isabelle_de_portugal philippe_le_hardi; do
  PYTHONIOENCODING=utf-8 python outils/tableaux/produire_visages.py $o --reponses; done`, puis retirer `data-bientot`
  de leur médaillon dans `site/index.html`, les ajouter à OEUVRES dans `tester_tour.py`, relancer l'aperçu et publier.
- [ ] Zoé : relire les réponses des 4 autres portraits et l'« observé sur l'image » de chaque fiche ; écouter Jean
  sans Peur sur téléphone.
- [ ] QR code (bibliothèque Python `qrcode`, accord de Zoé le 2026-12-22).
- [x] **Page « ai vfx - hybrid shots » du portfolio Framer**, publiée le 2026-12-26 : https://lifeasaplant.com/ai-vfx
  (créatures, café inondé, tentacules).
- [x] **Plan d'explosion ajouté à la page ai vfx**, en premier, avec la nouvelle vignette ; publié par Zoé le 2026-12-27.
  GroomAI : page à part, plus tard.
- [ ] **Bug : `tester_tour.py` plante sans adresse** (impact moyen, coût bas ; risque : page modifiée sans test local ;
  bloquée par l'accord de Zoé ; ≈ 10 min) : ligne 29, `PAGE` utilisé avant d'exister (NameError, reproduit le
  2026-12-27). Correctif proposé : mettre l'adresse locale servie par le test (`HOTE` + chemin de la page).
- [ ] **Bouches en temps réel : essayer MuseTalk 1.5 et Ditto** (impact moyen, coût moyen ; risque : pas de conversation
  en direct à la tour ; bloquée par l'accord de Zoé pour installer ; 2 h au plus) : plan dans `PLAN_temps_reel.md`.

### En attente de Zoé

- [ ] Droits de l'image du KHM (Philippe le Hardi) : le musée demande une demande de reproduction pour publier ;
  l'image est en PD-Art sur Commons. Trancher : s'appuyer sur le domaine public (directive UE 2019/790, art. 14)
  ou leur écrire.

- [ ] Si Agnès Lavoye est intéressée : demander à Kyutai si l'usage d'AURA (CC BY-NC) à la tour leur convient.
- [ ] Confirmer avec la tour les dates des expositions (« La Mode au Moyen Âge », « La Place du Louvre » : jusqu'au
  7 mars 2027 d'après les agendas en ligne).

### Idées pour plus tard (phase 2)

- [ ] Accélérer la production (≈ 10 min par réponse de 20-25 s). Mesuré le 2026-12-23 sur une réponse : AURA, chargement
  compris, 4 min ; stabilisation et recomposition sur le tableau (points du visage, encodages MP4 et WebM), 6 min.
  Piste principale : la recomposition, pas le chargement d'AURA.
- [ ] Bug trouvé le 2026-12-23 : `produire_visages.py` réutilise un `voix.wav` existant même s'il est tronqué (production
  interrompue pendant Pocket TTS : 0,08 s, vidéo d'une image, échec de recomposer.py). Correctif proposé : écrire la
  voix dans un fichier temporaire puis le renommer, avec un test. Contourné en supprimant le dossier.
- [ ] Reporter sur `main` le correctif de Pocket TTS (commit 7c78d84, versions épinglées).

- [ ] Portrait de dame de Rogier van der Weyden (NGA Washington, accès ouvert) : beau pour la mode, mais aucun
  lien avec Jean sans Peur (écarté le 2026-12-22).

- [ ] Question tapée au clavier : le portrait s'anime et écrit sa réponse en « parlant », même sans le son.
  Carte graphique louée qui ne s'allume qu'à l'usage (serverless) ; accès limité au wifi de la tour (adresse IP
  publique fixe de la tour, à vérifier) pour éviter les appels de l'extérieur. ZeroGPU écarté pour Unmute
  (Gradio seulement, GPU prêté appel par appel).

## Où on en était (2026-12-11, version Kyutai, branche main)

**Au 2026-12-27** : l'adresse ts.net ne répond plus, donc plus de conversation en direct. Le Space `Potiron/ex-voco`
fonctionne avec les réponses enregistrées (`tester_en_ligne.py` : 0 échec). Les recettes « Serveur », « Tunnels »,
« Relais » et « Unmute » plus bas ne servent que si une machine est de nouveau disponible.

- **En ligne** : https://ex-voco.tailabaf03.ts.net (lien principal ; la conversation demande `?cle=…`, clé dans
  `/root/statues/relais/acces.env` sur le serveur ; ne la donner qu'à l'équipe). Servi par la L40S de Kyutai
  (prêtée jusqu'aux entretiens) : Caddy en local (127.0.0.1:8090) + Tailscale Funnel (compte de Zoé), aucun port ouvert.
  Sans clé : réponses enregistrées tout de suite, sans demander le micro.
- **Vitrine statique** : Space Hugging Face https://huggingface.co/spaces/Potiron/ex-voco
  (servi sur potiron-ex-voco.static.hf.space ; bloqué par Avast sur le PC de Zoé). Même page ; la conversation
  y passerait par le relais de ts.net.
- **Œuvres** : le buste (3D, masque ovale rétabli le 2026-12-08) et quatre tableaux (Charles VII, Pisanello, homme
  et femme du Fayoum). **Mostaert retiré** le 2026-12-08 (bloquait en répétant « portrait d'un homme africain » ;
  Zoé en parle à Kyutai) : fichiers dans `archives/mostaert/`, ligne commentée dans `outils/direct/relais.py`.
- Page en anglais par défaut (`?langue=fr`). Sous chaque œuvre : les questions enregistrées d'abord (4 pour le buste,
  2 par tableau, `contenu/reponses_tableaux.md`), puis « ou » et « Parler ». Le premier « Parler » joue « Bonjour ! » /
  « Hello! », puis ouvre la conversation ; astuce « Vous pouvez lui couper la parole » au premier son.
- **À propos** : surimpression fléchée (AURA -> visage, Pocket TTS -> bouche, Unmute -> « Parler ») ; plus aucun
  avertissement affiché ; crédits dans `CREDITS.md`.
- **Voix anglaises** : accent britannique (VCTK) pour les œuvres non françaises ; Charles VII garde sa voix française.
  **Consignes anglaises** (`personnage/en/`, `OEUVRE.en.md`) choisies par le relais pour les pages en anglais.
- **Relais** : clé, 2 conversations au plus (STT et TTS d'Unmute à 2 places, Mistral à 4), phrases des visiteurs non
  notées. Deux conversations simultanées vérifiées le 2026-12-11. Au-delà : message « occupé » et réponses enregistrées.
- Lèvres : synchronisées dans les réponses enregistrées et les bonjours ; boucles en conversation libre (AURA en direct
  demanderait une H100 : 8 images/s mesurées sur la L40S avec --compile, pour 16 nécessaires).

## Prochaines étapes

- [ ] **Relais : libérer les places inutilisées.** Aujourd'hui une conversation n'a aucune limite de durée : un onglet
  laissé ouvert garde une des 2 places. Terminer une conversation après un silence du visiteur (par ex. 2 min) et/ou
  après une durée maximale (par ex. 10 min) ; la page revient aux questions enregistrées. Mesurer d'abord.
- [ ] **Réparer `outils/tests/tester_acces.py`** : sur le serveur, le relais ferme une connexion sans clé avant que le
  test envoie son premier message ; depuis le PC, Python plante sur TLS (« OPENSSL_Uplink… no OPENSSL_Applink »,
  sans doute Avast).
- [x] **Vidéos de démo dans le README** (ordinateur et téléphone, ajoutées par Zoé sur github.com, légendes par Claude ; 2026-12-11).
- [x] Zoé : vidéo de secours d'une vraie conversation (enregistrements ordinateur et téléphone du 2026-12-11).
- [ ] Zoé : tester le lien avec clé sur PC et téléphone (conversation au micro, bonjour, astuce d'interruption).
- [ ] Portraits qui s'arrêtent parfois de s'animer sur mobile : à préciser (lien, téléphone, direct ou réponse enregistrée).
- [ ] Après les entretiens : arrêter Funnel (`tailscale funnel --https=443 off`), rendre la machine.

## Recettes (pour reprendre)

- **Mettre le site en ligne** : `python outils/hebergement/deployer_serveur.py` (depuis PowerShell : ssh de Windows) ;
  Space statique : `uv run --system-certs --with huggingface_hub python outils/hebergement/publier_space.py`.
- **Serveur** : relais `systemctl restart relais-statues` (réglages dans `/root/statues/relais/acces.env`) ;
  Caddy `/etc/caddy/Caddyfile` (copie : `outils/direct/serveur/Caddyfile`) ; Funnel `tailscale funnel status` ;
  Unmute brut : `ssh -N -L 8080:localhost:8081 root@51.159.143.186`. Détails : `outils/direct/serveur/LISEZMOI.md`.
- **Tests en ligne** : `uv run --system-certs --with playwright==1.65.3 python outils/tests/tester_en_ligne.py DOSSIER URL`
  (avec `CLE_ACCES` : conversation) ; règles du relais : `outils/tests/tester_acces.py` (tunnel ouvert) ;
  réponses enregistrées et visiteur sans clé : `outils/tests/tester_reponses.py`.
- **Tunnels depuis ce PC** (à rouvrir s'ils tombent : symptôme « Conversation indisponible ») :
  `ssh -N -o ServerAliveInterval=20 -L 8765:localhost:8767 -L 18002:localhost:8002 root@51.159.143.186`
  (ssh de Windows : celui de Git Bash n'a pas la clé). 8765 -> relais, 18002 -> Mistral.
- **Voir la page** : à la racine, `python -m http.server 8000`, ouvrir http://localhost:8000/site/ (`?langue=en`,
  `?ecran=charles7`…). Unmute brut : `ssh -N -L 8080:localhost:80 root@51.159.143.186`, http://localhost:8080.
- **Relais** (serveur, port 8767) : service systemd `relais-statues` ; après une modification, copier
  `outils/direct/relais.py` par `scp` dans `/root/statues/relais/`, puis `systemctl restart relais-statues`.
- **Unmute** : `ssh root@51.159.143.186 "cd ~/statues/unmute && docker compose up -d"`. Patch « ne parle pas en
  premier » et retour en arrière : `outils/direct/serveur/LISEZMOI.md`.
- **Nouvelle voix sur le serveur** : `uvx hf download kyutai/tts-voices --local-dir voix <wav> <wav>.1e68beda@240.safetensors`
  dans `/root/statues`, puis `docker compose restart tts` (une voix inconnue retombe sans erreur sur la voix par défaut).
  Essai direct du TTS : `/root/statues/tts_essai.py` (IP du conteneur tts : 172.18.0.5).
- **Changer une consigne** : modifier `personnage/oeuvres/<oeuvre>.md` (ou `personnage/commun.md`), et la version
  anglaise dans `personnage/en/`, puis `python outils/personnage/assembler.py`, puis copier
  `personnage/consignes/<oeuvre>.md` et `<oeuvre>.en.md` dans `/root/statues/consignes/` (le buste :
  `personnage/instructions.md` et `instructions.en.md` dans `/root/statues/`) ; relues à chaque conversation. Ne jamais modifier `personnage/consignes/` ni `personnage/instructions.md` à la main.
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
- [ ] Écouter une conversation en anglais (consignes anglaises du 2026-12-11).
- [ ] Surimpression « À propos » sur téléphone : pointes des flèches sur le visage et la bouche de chaque œuvre
  (surtout la bouche du buste et le profil de Pisanello) ; carte Pocket TTS pas trop longue.

## Améliorations possibles (non urgentes)

- [ ] Consignes : Mostaert dit encore souvent « la personne que je représente » ; la relance après silence est sèche
  (« Je suis là. ») ; Charles se présente à la première question ; Fayoum homme « peut-être symbole de richesse ».
- [ ] Relire les pages du Met et du Brooklyn Museum (erreurs 429 le 2026-12-07) ; compléter les fiches Fayoum.
- [ ] Buste : siècle parfois en chiffres (« XVe ») ; « tonsured clerk » -> « tonsured cleric ».
- [ ] Consignes anglaises : Pisanello parle parfois comme la personne peinte (« I'm just a young woman… »), dit
  « they used mirrors » et « perhaps it was the fashion » ; Charles VII dit « my garment ».
- [ ] `tester_tableau.py` : un échec sur trois passages (Chromium bureau, 2026-12-10), entre « À propos » et la
  conversation en anglais ; à surveiller.
- [x] Licences de Qwen-Image-Edit-2511, de la LoRA Lightning, de l'encodeur de texte et du VAE vérifiées (2026-12-09, `CREDITS.md`) ; Mistral y est déjà.
- [ ] Gemma 4 (essais de LLM seulement, pas dans la page) : l'ajouter à `CREDITS.md` si on le mentionne.
- [ ] Défauts connus du buste : visage un peu clair ; yeux peints ouverts sur des paupières mi-closes ; léger saut vers l'image 141.
- [ ] Choix final des polices.
- [ ] Tunnel qui se relance seul (petite boucle sur ce PC), si l'hébergement tarde.

## Plus tard

- [x] **Voix anglaises** : faites le 2026-12-08 (VCTK, accent britannique ; Charles VII garde sa voix française).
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
- [x] Hébergement : relais protégé (clé, 2 conversations), Caddy + Tailscale Funnel, Space statique ; voix britanniques ;
  réponses enregistrées des tableaux ; « Bonjour ! » à l'arrivée ; Mostaert retiré ; masque ovale (2026-12-08)
- [x] Anglais par défaut ; « Bonjour ! » au premier « Parler » ; aperçu de lien ; `CREDITS.md` en anglais (2026-12-09)
- [x] Questions enregistrées d'abord, puis « ou Parler » ; consignes anglaises ; favicon sans losange rouge ;
  « À propos » en surimpression fléchée ; deux conversations simultanées vérifiées (2026-12-10 / 11)

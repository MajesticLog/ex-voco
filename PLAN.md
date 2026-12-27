# PLAN — Statues parlantes

Version de travail du plan. La vision complète et les règles détaillées restent dans `PLAN_statues.md` ; les règles de travail dans `CLAUDE.md`. Ce fichier suit **où on en est** et **ce qui décide du passage à l'étape suivante**.

Légende : ⬜ pas commencé · 🟨 en cours · ✅ fait · ⛔ bloqué

---

## Vue d'ensemble

| Étape | But | Statut | Critère pour passer à la suite |
|---|---|---|---|
| A. Préparation | Choisir la statue, vérifier les licences, mettre en place git et le carnet | ✅ | Une statue choisie, licence vérifiée (CC0/CC BY, pas de NoAI), git initialisé |
| 0. Test AURA | Savoir si AURA donne un visage crédible à partir d'un portrait de statue | ✅ | Au moins un des trois portraits donne une vidéo crédible |
| 1. Conversation fidèle | Vérifier que la statue reste fidèle à sa fiche (texte seul, puis Unmute) | ✅ questions pièges par œuvre (Mistral Small 3.2) ; Unmute testé au micro | Aucune invention sur les questions pièges ; sources correctes sur la majorité |
| 2. Musée précalculé | Salle three.js, révélation, vidéo AURA sur le visage, sous-titres | 🟨 2.1–2.5 et 2.7 « À propos » faits ; quatre tableaux (Mostaert retiré le 2026-12-08) ; 2.6 sous-titres non faits (la phrase comprise s'affiche) | Fonctionne sur Chromium et Firefox, sans erreur console |
| 3. Conversation en direct | Unmute branché dans la page, interruption visible | ✅ sur la L40S de Kyutai, en ligne par Tailscale Funnel ; cinq œuvres ; consignes françaises et anglaises | Interruption fonctionnelle, source affichée pour chaque réponse |
| 4. Finitions | « À propos », tests multi-appareils, hébergement, vidéo de présentation | 🟨 hébergement fait (2026-12-08) ; « À propos » fléché (2026-12-11) ; reste : limite de durée des conversations, vidéos de démo | Crédits et licences complets |

**Depuis le 2026-12-22** : ce tableau décrit la première version (branche `main`), terminée comme vitrine ; son serveur
de conversation ne répond plus (vérifié les 26 et 27 décembre). Le travail continue sur la version tour Jean-sans-Peur :

| Étape (version tour) | Statut | Critère pour passer à la suite |
|---|---|---|
| T1. Page statique, « Mode d'emploi », Space en ligne | ✅ 2026-12-23 | `tester_tour.py` sans échec |
| T2. Quatre portraits qui répondent (français et anglais) | 🟨 Jean sans Peur fait ; fiches et brouillons prêts pour quatre autres | Textes relus par Zoé, vidéos produites, tests verts |
| T3. QR code imprimable | ⬜ | Le code ouvre la page sur un vrai téléphone |
| T4. Bouches en temps réel (exploration, 2 h au plus) | ⬜ plan validé (`PLAN_temps_reel.md`) | Décision écrite |

Où on en est et prochaines actions : `TODO.md` (mis à jour le 2026-12-27).

---

## Étape A — Préparation (nouvelle, avant l'étape 0)

Pourquoi l'ajouter : l'étape 0 a besoin d'une statue déjà choisie et dont la licence est sûre. Autant le régler d'abord.

1. ✅ **Inventaire des fichiers du dossier `3D/`** (2026-12-02, voir tableau ci-dessous).
2. ✅ **Mention « NoAI »** vérifiée par Zoé sur Sketchfab.
3. ✅ **Statue de la démo : Reliquary Bust** (The Hunt Museum, CC0).
4. ✅ **Git initialisé**. Seul `reliquary_bust.glb` est suivi ; les autres `.glb` et les images sont exclus par `.gitignore`.
5. ✅ **Carnet** `CARNET.md` créé.

### La statue retenue

**Reliquary Bust** — The Hunt Museum — CC0 1.0 — https://sketchfab.com/3d-models/reliquary-bust-68d977cec19c423e869fa911f5ca1a2f

Raisons : licence CC0, fichier léger (6 Mo), un buste dont le visage est bien visible de face, et plus facile à intégrer dans une photo de fond peu éclairée pour les premiers tests three.js.

Conséquence : sa fiche (matériau, date, lieu, état, sources) est à constituer à partir de la notice du Hunt Museum. Pour l'instant on ne sait rien de vérifié sur l'œuvre elle-même.

### Inventaire des modèles 3D (licences lues dans les métadonnées des fichiers)

| Fichier | Titre | Auteur | Licence | Utilisable ? |
|---|---|---|---|---|
| `our_lady_of_clonfert_-_13th_c_madonna_and_child.glb` (49 Mo) | Our Lady of Clonfert – 13th C Madonna and Child | galway3d | **CC0** | ✅ Oui, si pas de NoAI. Candidate principale. |
| `reliquary_bust.glb` (6 Mo) | Reliquary Bust | The Hunt Museum | **CC0** | ✅ Oui, si pas de NoAI. Bonne réserve : un buste, visage bien visible, léger. |
| `tomb_effigy_of_a_woman.glb` (37 Mo) | Tomb effigy of a woman | Migo's Workshop | **CC BY 4.0** | ✅ Oui avec crédit, si pas de NoAI. Gisant : visage vu d'en haut, moins pratique. |
| `virgin_and_child.glb` (18 Mo) | Virgin and child | The British Museum | CC BY-NC-SA 4.0 | ❌ Écarté (décision du 2026-12-02). |
| `statue_de_vierge_a_lenfant_medievale..glb` (21 Mo) | Statue de vierge à l'enfant médiévale | AnDeNan | CC BY-NC-SA 4.0 | ❌ Écarté (décision du 2026-12-02). |
| `vierge_a_lenfant.glb` (26 Mo) | Vierge à l'enfant | Alienor.org, Conseil des musées | CC BY-NC-ND 4.0 | ❌ « ND » = pas de modification. Recolorer ou humaniser serait une modification. À écarter. |
| `moulage_du_gisant_dalienor_daquitaine.glb` (51 Mo) | Moulage du gisant d'Aliénor d'Aquitaine | Alienor.org, Conseil des musées | CC BY-NC-ND 4.0 | ❌ Même raison. |

### Images du dossier `3D/`

| Fichier | Contenu | Licence | Utilisable ? |
|---|---|---|---|
| `117405893_…_n.jpeg` | Vierge à l'Enfant en ivoire, rehauts dorés, Enfant sans tête | Inconnue (nom de fichier type Facebook) | ❓ Retrouver l'œuvre et la source d'origine avant usage |
| `23-534321_web_.jpg` | Buste-reliquaire féminin, cheveux dorés | Inconnue | ❓ Idem. À ne pas confondre avec le scan du Hunt Museum sans vérifier |
| `effigy-of-eleanor-…-DXA206.jpg` | Gravure en couleur du gisant d'Aliénor | Alamy (filigrane), sous droits | ❌ Ne pas utiliser. Peut servir de référence visuelle privée pour la polychromie, pas dans la démo |

### Remarque sur les candidates de `PLAN_statues.md`
Le choix final (Reliquary Bust) remplace les candidates citées dans `PLAN_statues.md` (Our Lady of Clonfert, Vierge de Väversunda). Clonfert reste disponible en réserve (CC0), mais son fichier de 49 Mo est exclu de git.

---

## Étape 0 — Test AURA (rappel)

1. Portrait de départ : un rendu de face du Reliquary Bust (lumière douce). Avantage : le portrait hérite de la licence CC0 du scan, pas besoin de chercher une photo.
2. Trois versions : pierre / polychrome / humanisée (modèle d'image extérieur, outil à choisir ensemble).
3. Une phrase avec Pocket TTS.
4. AURA sur chaque portrait. GPU : ZeroGPU du compte PRO ou autre option (à proposer avec coût).
5. Comparaison notée dans le carnet.

### Ce qu'on sait (vérifié le 2026-12-02 sur les pages officielles)

**AURA** — https://huggingface.co/kyutai/AURA-1.3B · https://github.com/kyutai-labs/aura
- Poids : CC BY-NC 4.0. **Code : « Snap Inc. Non-Commercial License »** (recherche, non commercial). Compatible avec un projet personnel non commercial.
- Entrée : une image de portrait + un fichier audio de parole. Le visage doit occuper une bonne part du cadre ; l'image est recadrée au centre.
- Sortie : 576×576 ou 768×512, 16 images/s.
- Matériel : GPU CUDA obligatoire. Mémoire GPU nécessaire **non indiquée**. Poids AURA ≈ 6,3 Go, plus des composants de Wan2.1 téléchargés automatiquement.
- Commande : `uv run generate.py --image portrait.jpg --audio speech.wav --output out.mp4`.
- Utilisation responsable : pas d'usurpation d'identité, indiquer que la vidéo est générée par IA.
- **Risques pour notre test** :
  - Entraîné sur des vidéos de vraies personnes ; les portraits non photographiques (statues, peintures) **ne sont pas testés** officiellement.
  - La page d'AURA-5B dit que l'entraînement et l'évaluation sont en **anglais** ; pour 1.3B, rien n'est dit. **Le français n'est pas garanti** : le test de l'étape 0 doit se faire en français.
  - Format et fréquence audio attendus, durée maximale : non indiqués.

**Pocket TTS** — https://github.com/kyutai-labs/pocket-tts · https://huggingface.co/kyutai/pocket-tts
- Code MIT, poids CC BY 4.0. **Dépôt Hugging Face à accès restreint** : il faut accepter les conditions avec ton compte avant de télécharger.
- Le français est pris en charge. Le nom exact de l'option de langue pour le français n'est pas confirmé.
- Tourne sur processeur (CPU), ≈ 100 M de paramètres : pas besoin de GPU.
- Voix françaises : « estelle » (`unmute-prod-website/developpeuse-3.wav`, CC0) ; dossier `cml-tts/fr/` (CC BY 4.0). À éviter : `expresso/` et `ears/` (CC BY-NC).
- Interdit : cloner une voix sans consentement.

**ZeroGPU** — https://huggingface.co/docs/hub/spaces-zerogpu
- PRO : 40 min de GPU par jour, remise à zéro 24 h après la première utilisation ; au-delà, 1 $ pour 10 min.
- GPU : moitié d'une RTX Pro 6000 Blackwell, 48 Go.
- 60 s de GPU par appel par défaut, réglable.
- **Uniquement dans un Space Gradio** ; `torch.compile` non pris en charge. Il faudrait donc écrire un petit Space Gradio pour AURA.
- Ton quota réel est à vérifier dans tes paramètres Hugging Face (la doc dit 40 min, certains messages de forum disent 25).

**Machine locale** (vérifié) : Python 3.13.7, uv 0.11.32, GPU NVIDIA RTX 5080 Laptop (16 Go, pilote 591.74), 62 Go de RAM, 226 Go libres sur D:.

### AURA en local : ce que dit le code (lu le 2026-12-03)

- `pyproject.toml` : Python ≥ 3.10 (3.13 convient). **torch ≥ 2.6 et < 2.9**. Aucune dépendance réservée à Linux listée (pas de flash-attn). Aucun index CUDA configuré : sur Windows, `uv sync` installerait probablement une version de torch sans GPU.
- Tout est chargé sur le GPU en même temps, sans option d'économie de mémoire :
  - encodeur de texte umT5-xxl en bf16 (fichier `models_t5_umt5-xxl-enc-bf16.pth`) : il sert une seule fois, pour encoder la phrase de consigne, puis reste en mémoire ;
  - modèle AURA 1.3B, chargé tel que stocké (fichier fp32 ≈ 6,3 Go) ;
  - VAE de Wan2.1 en bf16 et encodeur audio Mimi.
- Audio : n'importe quel format lisible par librosa (wav, mp3…), converti en mono et rééchantillonné automatiquement. Pas de durée maximale.
- Image : recadrée au centre en 576×576 (ou 512×768 si l'image est en paysage). Un portrait vertical perd le haut et le bas.
- Consigne par défaut : « A person is talking to the camera… ».
- Aucune mention de Windows, de cartes grand public ou du français dans le dépôt ni dans ses tickets.

**Estimation (pas une mesure)** : l'encodeur umT5-xxl seul pèse de l'ordre de 11 Go en bf16 ; avec les 6,3 Go d'AURA, on dépasse probablement les 16 Go du GPU. Tel quel, le code ne devrait donc pas tenir sur la RTX 5080.

**Contournement envisagé** : une petite modification locale du code d'AURA (sans la publier) :
- calculer l'encodage de la consigne sur le processeur, une seule fois (62 Go de RAM suffisent), puis ne garder sur le GPU que le résultat ;
- éventuellement passer AURA en bf16 (≈ 3,2 Go), ce que fait déjà l'inférence via `autocast`.

**Autre point à vérifier sur la machine** : la RTX 5080 (architecture Blackwell) demande une version de torch compilée pour CUDA 12.8. À ma connaissance, c'est disponible depuis torch 2.7, donc compatible avec la limite < 2.9, mais je ne l'ai pas vérifié.

**Plan B** : Space Gradio sur ZeroGPU (48 Go, sans modification de mémoire nécessaire).

**Résultat (2026-12-03)** : AURA tourne en local. Pic à 12,3 Go et 45 s pour 4,3 s de vidéo, une fois trois changements faits : T5 sur CPU, poids en bf16, décodage VAE image par image. Détails et recette dans `CARNET.md`. Le plan B n'est plus nécessaire pour l'étape 0.

---

## Étapes 1 à 4

Inchangées, voir `PLAN_statues.md`. Deux points à corriger dans ce plan quand on y arrivera :
- Étape 2.5 et 3.1 parlent encore de « ses textes » et du bouton « Parler à Hildegarde ». Avec une statue anonyme, ce sera « Parler à la statue » et des contenus tirés de sa fiche.
- Le Reliquary Bust fait 6 Mo : acceptable pour les premiers tests, à alléger peut-être plus tard (je demanderai avant d'ajouter un outil).
- Photo de fond pour les tests three.js (basse lumière) : elle aussi doit avoir une licence libre, notée dans les crédits.

---

## Décisions prises

| Date | Décision | Raison |
|---|---|---|
| 2026-12-02 | Écarter les scans CC BY-NC-ND | « ND » interdit la modification ; la polychromie et l'humanisation en sont |
| 2026-12-02 | Ne pas utiliser l'image Alamy | Image sous droits, filigranée |
| 2026-12-02 | Statue de la démo : Reliquary Bust (Hunt Museum, CC0) | CC0, léger, visage de face, plus simple à fondre dans une photo de fond peu éclairée |
| 2026-12-02 | Écarter les scans CC BY-NC-SA | Choix de Zoé ; contraintes de licence |
| 2026-12-02 | Gros `.glb` et images hors de git (`.gitignore`) | Taille ; seul le modèle retenu est suivi |
| 2026-12-02 | NoAI vérifié | Vérification faite par Zoé sur Sketchfab |
| 2026-12-03 | L'objet est un buste-reliquaire de moine tonsuré (pas un bonnet) | Correction de Zoé ; à confirmer par la notice du musée |
| 2026-12-03 | Portrait retenu : polychromie restaurée (ComfyUI, Qwen-Image-Edit-2511), sans le cristal | Rendu le plus convaincant ; le cristal brouillait les images générées |
| 2026-12-03 | Version humanisée abandonnée | Effet « vallée de l'étrange » trop fort |
| 2026-12-03 | Dépôt GitHub `ex-voco` ; `CLAUDE.md` et `CARNET.md` restent en local | Choix de Zoé |

## Questions ouvertes

- Outil d'image pour les versions polychrome et humanisée : ComfyUI (déjà installé par Zoé). Modèle candidat : **FLUX.2 [klein]**. D'après les sources (à confirmer sur la page officielle avant usage) : 4B en Apache 2.0, 9B sous licence non commerciale FLUX ; les deux font de l'édition d'image avec référence.
- Photo de fond pour les tests three.js : laquelle, sous quelle licence ?
| 2026-12-03 | Voix : cml-tts/fr 1406 (CC BY 4.0) | Choix de Zoé à l'écoute |
| 2026-12-03 | La statue dit « clerc tonsuré », pas « moine » | La notice dit « cleric » ; la tonsure n'était pas réservée aux moines |
| 2026-12-03 | LLM : Gemma 4 E4B (Apache 2.0), via Ollama en local | Questions pièges : aucune faute grave, contre 4 pour Ministral 3 8B |
| 2026-12-03 | Le personnage répond dans la langue de l'interlocuteur | Demande de Zoé ; limite : STT d'Unmute en anglais et français seulement |
| 2026-12-03 | Décor 3D : chapelle Santa Fe de Montfred (medieval.cat, CC BY), pas la chapelle de Cluny | Les deux scans de Cluny portent la mention NoAI (règle de CLAUDE.md) |
| 2026-12-03 | Un seul buste (le reliquaire) | Règle de CLAUDE.md, confirmée par Zoé |
| 2026-12-03 | Navigation : rotation douce devant le visage, pas l'arrière ; on ne garde que la partie visible du décor | Choix de Zoé ; allège le décor |
| 2026-12-03 | Vidéo AURA projetée sur le visage seul ; polychromie fixe cuite dans la texture | Évite les bavures de projection ; permet de tourner autour du buste |
| 2026-12-04 | La projection ne s'éteint pas selon l'angle du visiteur | « Ça n'arriverait pas dans un musée » (Zoé) |
| 2026-12-04 | Vidéo projetée stabilisée et passée à 32 images/s | Yeux qui tressautaient ; clignements brusques à 16 images/s |
| 2026-12-04 | Contenu précalculé : 4 questions fr/en (qui, origine, cristal, mal de tête) ; « Qui étaient les Hunt ? » retirée | N'intéresserait pas les visiteurs (Zoé) |
| 2026-12-04 | Pas de référence à « la notice » dans les réponses ; Hunt Museum mentionné une seule fois | Maladroit et répétitif (Zoé) |
| 2026-12-04 | « Personnage de démonstration » déplacé dans l'« À propos » ; le buste y renvoie (instructions v8) | Casse l'immersion (Zoé) |
| 2026-12-04 | README en anglais avec GIF sur GitHub | Demande de Zoé |
| 2026-12-07 | Essai « parler à une œuvre » : AURA sur 9 portraits peints (local, hors de git), une voix féminine (cml-tts/fr 12080) et une masculine (1406) | Voir si le projet peut se généraliser (Zoé) ; variations de voix plus tard |
| 2026-12-07 | Pour un tableau : AURA sur le visage cadré, puis recomposition dans le tableau entier (seul le visage bouge) | AURA recadre l'image entière : visage trop petit sur les grands tableaux ; même principe que la projection du buste |
| 2026-12-07 | L'œuvre parle en tant qu'objet, jamais à la place de la personne peinte ; pour une version publique, préférer les modèles anonymes | Règle du projet ; usage responsable d'AURA (accord du sujet) |
| 2026-12-07 | Consignes par œuvre = blocs communs (`personnage/commun.md`) + partie propre (`personnage/oeuvres/`), assemblées par script ; le buste reste tel quel (consigne v9 identique) | Limiter chaque œuvre à son domaine (Zoé) ; une seule copie des règles communes |
| 2026-12-07 | Domaine tenu par la consigne seule, mesuré par une série de questions hors sujet commune ; pas de filtre supplémentaire pour l'instant | Un filtre ajouterait du délai à la conversation en direct |
| 2026-12-07 | Périmètre élargi : le buste (3D) et quelques tableaux en vue 2D simple, avec conversation ; remplace « Un seul buste » (2026-12-03) | Décision de Zoé, après les essais d'AURA sur des tableaux ; choix des tableaux après la fin des tests |
| 2026-12-07 | Tableau pilote : portrait de Charles VII par Fouquet (Louvre) ; voix cml-tts/fr 4193 ; image Commons sans le cadre | Choix de Zoé ; recomposition validée (« nickel »), notice du Louvre détaillée, XVe siècle comme le buste |
| 2026-12-07 | Joconde, Bronzino (visages déformés par AURA) : piste « bouche et yeux seuls » plus tard | Choix de Zoé |
| 2026-12-07 | Sous-titre « Des œuvres d'art prennent la parole » ; avertissement médical dans « À propos » seulement (plus sur l'accueil) | Choix de Zoé : plusieurs périodes ; on ne parle pas à une œuvre pour des conseils de santé |
| 2026-12-07 | Tableaux : vue 2D, carré du visage posé sur l'image, code du direct commun au buste et aux tableaux (site/direct.js) ; le relais choisit consigne et voix dans une liste fixée | Une seule conversation à maintenir ; la page ne désigne ni fichier ni voix sur le serveur |
| 2026-12-07 | Accueil en carrousel (une œuvre au centre, plus grande), technique et modèles (AURA, Unmute) sous chaque œuvre | Place pour expliquer chaque œuvre (Zoé) |
| 2026-12-07 | Projection du buste : visage seul (yeux, nez, bouche), plus les oreilles ni le menton | Choix de Zoé |
| 2026-12-07 | Homme et Femme du Fayoum (Brooklyn, Met) ajoutés ; dates des musées (110-140 ; 54-68), pas les dates trouvées en ligne (58, 61) | Les notices des musées font foi ; voix 4482 et 7591 choisies par Zoé |
| 2026-12-07 | Plus d'« L'œuvre écoute / parle » ; la phrase comprise s'affiche | Chevauchait la légende ; pas nécessaire (Zoé) |
| 2026-12-07 | L'œuvre ne parle pas en premier ; relance après 10 s de silence (patch d'Unmute, réversible) | Elle coupait la parole au visiteur (Zoé) |
| 2026-12-07 | Consignes : faits sur l'œuvre stricts, époque en général libre ; noms de la personne représentée variés | Les tableaux refusaient de parler de leur époque ; « la personne que je représente » trop répété (Zoé) |
| 2026-12-07 | Voix anglaises reportées : en anglais, les œuvres gardent leur voix française | Budget de temps personnel de Zoé ; présélection VCTK gardée dans TODO.md |
| 2026-12-07 | Prochaine étape : hébergement | Choix de Zoé |
| 2026-12-08 | Hébergement : relais protégé par clé, 2 conversations au plus ; Caddy + Tailscale Funnel ; Space statique en vitrine | Une seule carte graphique ; aucun port à ouvrir |
| 2026-12-08 | Voix anglaises britanniques (VCTK) pour les œuvres non françaises ; Charles VII garde sa voix française | Choix de Zoé ; remplace le report du 2026-12-07 |
| 2026-12-08 | Mostaert retiré (fichiers dans `archives/mostaert/`) | Bloquait en répétant « portrait d'un homme africain » ; sujet délicat, à discuter avec Kyutai |
| 2026-12-08 | Ce qui part sur GitHub est en anglais ; versions françaises en local | Vitrine pour les entretiens (Zoé) |
| 2026-12-09 | Page en anglais par défaut ; « Bonjour ! » au premier « Parler », puis la conversation | Choix de Zoé ; le clic autorise le son, le micro ne capte pas le bonjour |
| 2026-12-10 | Questions enregistrées visibles d'emblée, puis « ou Parler » | Met AURA en avant (Zoé) |
| 2026-12-10 | « À propos » en surimpression : une flèche de chaque modèle Kyutai vers ce qu'il fait ; pas de cercles ; plus d'avertissement ni de note légale | Demande de Zoé, retours d'Amélou ; « évitons les cercles » |
| 2026-12-11 | Consignes anglaises par œuvre (`personnage/en/`), gabarit d'Unmute en anglais | En anglais, les œuvres répondaient « I'm just a painting » (Zoé) |
| 2026-12-11 | Limite de durée des conversations : à faire plus tard, noté dans TODO | Choix de Zoé |
| 2026-12-22 | Version tour Jean-sans-Peur sur une branche à part ; la première version reste sur `main` | Garder la vitrine intacte |
| 2026-12-22 | Version tour : réponses enregistrées seulement, français par défaut, ni buste ni conversation | Page statique gratuite, sans carte graphique |
| 2026-12-22 | Pied de page « Une proposition pour la tour Jean-sans-Peur » | Pas de partenariat implicite |
| 2026-12-22 | Portraits : Jean sans Peur, Philippe le Hardi, Philippe le Bon, Marguerite de Bavière, Isabelle de Portugal | Choix de Zoé ; portrait de dame de van der Weyden écarté, sans lien avec le duc |
| 2026-12-23 | Portraits non produits montrés avec « Bientôt » | Mettre la page en ligne sans attendre toutes les vidéos |
| 2026-12-26 | Exploration des bouches en temps réel : MuseTalk 1.5 et Ditto, 2 h au plus | Plan validé par Zoé |

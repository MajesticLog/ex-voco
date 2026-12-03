# TODO — Statues parlantes

Liste des actions concrètes. Le plan et les critères sont dans `PLAN.md`.
Cocher au fur et à mesure ; noter chaque étape terminée dans `CARNET.md`.

## Préparation (terminée)

- [x] Inventorier les fichiers de `3D/` et lire les licences des `.glb` (2026-12-02)
- [x] Créer `PLAN.md`, `TODO.md`, `CARNET.md` (2026-12-02)
- [x] Choisir la statue : **Reliquary Bust** (Hunt Museum, CC0) (2026-12-02)
- [x] Vérifier l'absence de mention « NoAI » (fait par Zoé, 2026-12-02)
- [x] Écarter les scans CC BY-NC-SA (2026-12-02)
- [x] Exclure les gros `.glb` et les images de git (`.gitignore`) (2026-12-02)
- [x] Initialiser git, premier commit (2026-12-02)
- [x] Créer `CREDITS.md` (2026-12-02)

## Maintenant — Étape 0 (test AURA)

- [x] Vérifier où sont publiés AURA et Pocket TTS, leurs licences, leurs limites (2026-12-02, détail dans `PLAN.md`)
- [x] Lire la doc ZeroGPU (2026-12-02 : 40 min/jour en PRO, Space Gradio obligatoire)
- [x] **Zoé** : quota ZeroGPU vérifié : 40 min/jour (2026-12-03)
- [x] **Zoé** : conditions de `kyutai/pocket-tts` acceptées (2026-12-03)
- [x] **Zoé** : AURA d'abord en local, ZeroGPU en plan B (2026-12-03)
- [x] Lire le code d'AURA pour estimer la faisabilité locale (2026-12-03, détail dans `PLAN.md`)
- [x] Installer Pocket TTS, générer une phrase française (2026-12-03)
- [x] Installer AURA, vérifier que torch voit la RTX 5080 (2026-12-03)
- [x] Adapter AURA pour 16 Go : 12,3 Go, 45 s pour 4,3 s de vidéo (2026-12-03)
- [ ] **Zoé** : regarder et écouter `essais/etape0/essai3_bf16_vae1.mp4` (lèvres, stabilité, artefacts)
- [ ] **Zoé** : décider si on propose ces changements à Kyutai (ticket ou pull request)
- [ ] Choisir une voix française **masculine** (le buste représente un homme ; estelle est féminine) : chercher dans `cml-tts/fr` (CC BY 4.0) et `voice-donations` (CC0)
- [x] Faire un rendu de face du Reliquary Bust : `essais/etape0/portrait_scan_1024.png` (2026-12-03)
- [x] **Zoé** : outil d'image = ComfyUI (2026-12-03)
- [x] Passer le portrait du scan dans AURA : `essais/etape0/essai4_scan.mp4` (2026-12-03)
- [ ] **Zoé** : regarder et écouter `essai4_scan.mp4`
- [x] Produire les portraits polychrome et humanisé (ComfyUI, Qwen-Image-Edit-2511) : `essais/etape0/portrait_polychrome.png`, `portrait_humanise.png` (2026-12-03)
- [x] Corriger le cristal dans le rendu (2026-12-03)
- [ ] Générer une phrase test avec Pocket TTS
- [x] Passer les trois portraits dans AURA avec une voix masculine : `essai5_*_voixH.mp4` (2026-12-03)
- [x] Portrait retenu : polychrome g5, sans cristal ; version humanisée abandonnée (2026-12-03)
- [x] AURA sur le portrait retenu : `essai6_polychrome_g5.mp4` (2026-12-03)
- [x] Voix choisie : cml-tts/fr 1406 (CC BY 4.0) (2026-12-03)
- [ ] Comparer (lèvres, stabilité, artefacts), noter dans le carnet
- [ ] **Décision** : on continue ou on s'arrête pour en discuter

## En parallèle — la fiche de l'œuvre

- [x] **Zoé** : copier le texte de la notice ; fiche créée : `fiche/reliquary_bust.md` (2026-12-03)
- [x] La photo `3D/23-534321_web_.jpg` montre un **autre** buste (vérifié en comparant avec le scan, 2026-12-03)
- [x] HCM 006 = numéro d'inventaire ; bois polychrome, cristal de roche ; XVe siècle (2026-12-03)
- [ ] Chercher le contexte (bustes-reliquaires du XVe s., tonsure, collection Hunt) dans des sources fiables, les noter dans la fiche
- [x] « Clerc tonsuré », pas « moine » (décision de Zoé, 2026-12-03)

## Plus tard

- [ ] **Zoé** : choisir une photo de fond peu éclairée sous licence libre pour les tests three.js ; l'ajouter à `CREDITS.md`
- [x] Fiche sourcée : `fiche/reliquary_bust.md` (2026-12-03)
- [x] Instructions du personnage (v1) et 22 questions pièges : `personnage/` (2026-12-03)
- [ ] Choisir le LLM et faire passer les questions pièges (résultats dans le carnet)
- [ ] Étape 1 (suite) — RAG si la fiche grossit, Unmute
- [ ] Étape 2 — salle three.js, révélation, vidéo sur le visage, sous-titres
- [ ] Étape 3 — conversation en direct
- [ ] Étape 4 — « À propos », tests, vidéo
- [ ] Mettre à jour `PLAN_statues.md` (statue retenue ; retirer « Parler à Hildegarde » et « ses textes »)

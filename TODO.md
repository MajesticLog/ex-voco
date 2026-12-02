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
- [ ] **Zoé** : vérifier ton quota ZeroGPU réel dans tes paramètres Hugging Face
- [ ] **Zoé** : accepter les conditions d'accès de `kyutai/pocket-tts` sur Hugging Face
- [ ] **Zoé** : choisir où faire tourner AURA (essai local sur la RTX 5080, ou Space Gradio ZeroGPU)
- [ ] Choisir la voix française (estelle, CC0, ou une voix `cml-tts/fr`, CC BY 4.0)
- [ ] Faire un rendu de face du Reliquary Bust (portrait « pierre »)
- [ ] **Zoé** : choisir l'outil d'image pour les versions polychrome et humanisée
- [ ] Produire les portraits polychrome et humanisé
- [ ] Générer une phrase test avec Pocket TTS
- [ ] Passer les trois portraits dans AURA
- [ ] Comparer (lèvres, stabilité, artefacts), noter dans le carnet
- [ ] **Décision** : on continue ou on s'arrête pour en discuter

## En parallèle — la fiche de l'œuvre

- [ ] Retrouver la notice du Reliquary Bust au Hunt Museum (matériau, date, provenance, état, numéro d'inventaire) et la licence de la notice
- [ ] Vérifier si la photo `3D/23-534321_web_.jpg` montre la même œuvre ou une autre (ne pas supposer)

## Plus tard

- [ ] **Zoé** : choisir une photo de fond peu éclairée sous licence libre pour les tests three.js ; l'ajouter à `CREDITS.md`
- [ ] Étape 1 — fiche complète, sources, RAG, questions pièges, Unmute
- [ ] Étape 2 — salle three.js, révélation, vidéo sur le visage, sous-titres
- [ ] Étape 3 — conversation en direct
- [ ] Étape 4 — « À propos », tests, vidéo
- [ ] Mettre à jour `PLAN_statues.md` (statue retenue ; retirer « Parler à Hildegarde » et « ses textes »)

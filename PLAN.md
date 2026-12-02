# PLAN — Statues parlantes

Version de travail du plan. La vision complète et les règles détaillées restent dans `PLAN_statues.md` ; les règles de travail dans `CLAUDE.md`. Ce fichier suit **où on en est** et **ce qui décide du passage à l'étape suivante**.

Légende : ⬜ pas commencé · 🟨 en cours · ✅ fait · ⛔ bloqué

---

## Vue d'ensemble

| Étape | But | Statut | Critère pour passer à la suite |
|---|---|---|---|
| A. Préparation | Choisir la statue, vérifier les licences, mettre en place git et le carnet | ✅ | Une statue choisie, licence vérifiée (CC0/CC BY, pas de NoAI), git initialisé |
| 0. Test AURA | Savoir si AURA donne un visage crédible à partir d'un portrait de statue | ⬜ | Au moins un des trois portraits donne une vidéo crédible |
| 1. Conversation fidèle | Vérifier que la statue reste fidèle à sa fiche (texte seul, puis Unmute) | ⬜ | Aucune invention sur les questions pièges ; sources correctes sur la majorité |
| 2. Musée précalculé | Salle three.js, révélation, vidéo AURA sur le visage, sous-titres | ⬜ | Fonctionne sur Chromium et Firefox, sans erreur console |
| 3. Conversation en direct | Unmute branché dans la page, interruption visible | ⬜ | Interruption fonctionnelle, source affichée pour chaque réponse |
| 4. Finitions | « À propos », tests multi-appareils, vidéo de présentation | ⬜ | Crédits et licences complets |

On suit l'ordre. Si l'étape 0 échoue, on s'arrête et on en discute.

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

**À vérifier avant de commencer** (ne pas supposer) : où sont publiés AURA et Pocket TTS, leurs licences exactes, la résolution et la durée maximales qu'AURA accepte, la mémoire GPU nécessaire, le quota ZeroGPU.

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

## Questions ouvertes

- Outil d'image pour les versions polychrome et humanisée ?
- Photo de fond pour les tests three.js : laquelle, sous quelle licence ?

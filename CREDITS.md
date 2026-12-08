# CRÉDITS

Chaque élément utilisé dans la démo : auteur, source, licence. À reprendre dans l'« à propos ».

## Modèles 3D

| Élément | Auteur | Source | Licence | Vérifications |
|---|---|---|---|---|
| Reliquary Bust (`3D/reliquary_bust.glb`) | The Hunt Museum | https://sketchfab.com/3d-models/reliquary-bust-68d977cec19c423e869fa911f5ca1a2f | CC0 1.0 | Licence lue dans le fichier (2026-12-02) ; pas de NoAI (vérifié par Zoé, 2026-12-02) |
| Capella de Santa Fe de Montfred, Talavera (Segarra), Catalogne (`site/decor/montfred.glb`) : **modifié** (découpé autour de l'abside, mis à l'échelle, retexturé en un seul atlas, compressé ; voir outils/decor/) | medieval.cat · Patrimoni 3D (Jaume Feliu Montgé) | https://sketchfab.com/3d-models/capella-de-santa-fe-de-montfred-69e2d2d1d15f493cb1c75b748a51774d ; https://medieval.cat/capella-de-santa-fe-de-montfred/ | CC BY 4.0 | Licence et étiquettes lues par l'API Sketchfab (2026-12-03) : pas d'étiquette NoAI, pas de clause sur l'IA dans la description |

## Bibliothèques

| Bibliothèque | Source | Licence |
|---|---|---|
| three.js 0.170.0 (par CDN jsDelivr), dont OrbitControls et le décodeur meshopt | https://github.com/mrdoob/three.js | MIT |

## Textes

| Texte | Source | Licence |
|---|---|---|
| Notice de l'objet HCM 006 | Hunt Museum | « PD » indiqué sur la notice |

## Images

| Image | Auteur | Source | Licence |
|---|---|---|---|
| Portrait polychrome (`essais/etape0/portrait_polychrome.png`) : reconstitution hypothétique | rendu du scan, modifié par Qwen-Image-Edit-2511 | ce projet | — |
| Visage projeté sur le buste (`site/projection/portrait.jpg`) : polychromie hypothétique | rendu du scan, repeint par Qwen-Image-Edit-2511 guidé par les cartes de profondeur et de contours du scan | ce projet | — |
| Masque du visage (`site/projection/masque_visage.png`) | tiré des points du visage trouvés par MediaPipe sur le rendu du scan | ce projet | — |
| Vignette du buste et fonds de scène de la maquette (`essais/ui/vignette_buste.jpg`, `essais/ui/scene_*.png`) | captures de la page (scan CC0, chapelle CC BY 4.0, visage reconstitué) | ce projet | — |

## Polices (essais d'interface, pas encore toutes retenues)

Fichiers copiés depuis le dépôt de Google Fonts (github.com/google/fonts, dossier ofl/), licence lue dans chaque fichier OFL le 2026-12-06. Licence du texte complet : `site/fonts/OFL_*.txt`.

| Police | Auteurs | Licence |
|---|---|---|
| Pirata One | Rodrigo Fuenzalida, Nicolas Massi | SIL OFL 1.1 |
| UnifrakturMaguntia | j. 'mach' wust, Peter Wiegel (nom réservé : UnifrakturMaguntia) | SIL OFL 1.1 |
| Grenze Gotisch | The Grenze Gotisch Project Authors (Omnibus-Type) | SIL OFL 1.1 |
| Cormorant Garamond | The Cormorant Project Authors (Christian Thalmann) | SIL OFL 1.1 |
| EB Garamond | The EB Garamond Project Authors (Georg Duffner, Octavio Pardo) | SIL OFL 1.1 |
| Alegreya | The Alegreya Project Authors (Huerta Tipográfica) | SIL OFL 1.1 |

## Modèles d'IA

| Modèle | Auteur | Source | Licence |
|---|---|---|---|
| AURA-1.3B (poids) | Kyutai | https://huggingface.co/kyutai/AURA-1.3B | CC BY-NC 4.0 |
| AURA (code) | Kyutai, sur une base Snap Inc. (TalkVerse), Wan2.2 | https://github.com/kyutai-labs/aura | Snap Inc. Non-Commercial License |
| Pocket TTS (code) | Kyutai | https://github.com/kyutai-labs/pocket-tts | MIT |
| Pocket TTS (poids) | Kyutai | https://huggingface.co/kyutai/pocket-tts | CC BY 4.0 |
| Voix : `cml-tts/fr/1406_1028_000009-0003_enhanced.wav` (locuteur 1406) | Jeu de données CML-TTS, sélection et nettoyage Kyutai | https://huggingface.co/kyutai/tts-voices ; https://openslr.org/146/ | CC BY 4.0 (README du dépôt, lu le 2026-12-03) |
| Voix du portrait de Charles VII : `cml-tts/fr/4193_3103_000004-0001_enhanced.wav` (locuteur 4193) | Jeu de données CML-TTS, sélection et nettoyage Kyutai | https://huggingface.co/kyutai/tts-voices | CC BY 4.0 (même README) |
| Image du portrait de Charles VII par Jean Fouquet (Louvre, INV 9106) : `site/tableaux/charles7/tableau.jpg` (réduite) et vidéos du visage qui en dérivent | Wikimedia Commons, KarlVII.jpg (source Gallerix.ru) | https://commons.wikimedia.org/wiki/File:KarlVII.jpg | Public Domain Mark 1.0, PD-Art (reproduction fidèle d'une œuvre du domaine public ; directive UE 2019/790 art. 14) ; lu le 2026-12-07 ; publication confirmée par Zoé le 2026-12-08 |
| Voix du portrait d'un homme africain (Mostaert) : `cml-tts/fr/9834_9697_000150-0003_enhanced.wav` (locuteur 9834) | Jeu de données CML-TTS, sélection et nettoyage Kyutai | https://huggingface.co/kyutai/tts-voices | CC BY 4.0 |
| Voix du portrait d'une princesse d'Este (Pisanello) : `cml-tts/fr/12205_11650_000004-0002_enhanced.wav` (locuteur 12205) | Jeu de données CML-TTS, sélection et nettoyage Kyutai | https://huggingface.co/kyutai/tts-voices | CC BY 4.0 |
| Voix de l'homme du Fayoum : `cml-tts/fr/4482_3103_000063-0001_enhanced.wav` (locuteur 4482) | Jeu de données CML-TTS, sélection et nettoyage Kyutai | https://huggingface.co/kyutai/tts-voices | CC BY 4.0 |
| Voix de la femme du Fayoum : `cml-tts/fr/7591_6742_000149-0002_enhanced.wav` (locuteur 7591) | Jeu de données CML-TTS, sélection et nettoyage Kyutai | https://huggingface.co/kyutai/tts-voices | CC BY 4.0 |
| Voix anglaises (accent britannique, 2026-12-08) : `vctk/p227_023.wav` (buste), `vctk/p232_023.wav` (Mostaert), `vctk/p229_023.wav` (Pisanello), `vctk/p243_023.wav` (homme du Fayoum), `vctk/p231_023.wav` (femme du Fayoum) ; Charles VII garde sa voix française | Jeu de données VCTK (CSTR, université d'Édimbourg), sélection Kyutai | https://huggingface.co/kyutai/tts-voices ; https://datashare.ed.ac.uk/handle/10283/3443 | CC BY 4.0 (README du dépôt, lu le 2026-12-05) |
| Image du portrait d'un homme africain par Jan Jansz Mostaert (Rijksmuseum, SK-A-4986) : `site/tableaux/mostaert/tableau.jpg` (réduite) et vidéos qui en dérivent | Rijksmuseum, via Wikimedia Commons (« Portret van een Afrikaanse man (Christophle le More?) Rijksmuseum SK-A-4986.jpeg ») | https://www.rijksmuseum.nl/en/collection/SK-A-4986 | Domaine public (Public Domain Mark 1.0, Rijksmuseum) ; lu le 2026-12-07 |
| Image du portrait d'une princesse de la Maison d'Este par Pisanello (Louvre, RF 766) : `site/tableaux/pisanello/tableau.jpg` (réduite) et vidéos qui en dérivent | Wikimedia Commons, Pisanello 016.jpg (The Yorck Project, Directmedia) | https://commons.wikimedia.org/wiki/File:Pisanello_016.jpg | PD-Art (PD-old-auto-expired) ; lu le 2026-12-07 |
| Image de l'homme du Fayoum (Brooklyn Museum, 40.386) : site/tableaux/fayoum_homme, vignette, vidéos | Photo de Sailko, Wikimedia Commons | https://commons.wikimedia.org/wiki/File:Periodo_romano,_ritratto_maschile_per_mummia,_arte_adrianea,_120-130_dc_ca..JPG | CC BY-SA 3.0 (photo) : crédit « Sailko, CC BY-SA 3.0 », image dérivée sous la même licence ; choisie par Zoé le 2026-12-07 |
| Image de la femme du Fayoum (Metropolitan Museum, 2013.438) : site/tableaux/fayoum_femme, vignette, vidéos | Metropolitan Museum of Art, Open Access (DP310140), via Wikimedia Commons | https://commons.wikimedia.org/wiki/File:Panel_painting_of_a_woman_in_a_blue_mantle_MET_DP310140.jpg | CC0 |
| Qwen-Image-Edit-2511 (GGUF Q4_K_M, via ComfyUI) | Qwen (Alibaba) | _(à noter)_ | _(à vérifier, Apache 2.0 supposé)_ |
| LoRA Qwen-Image-Edit-2511-Lightning-4steps | _(à vérifier)_ | _(à noter)_ | _(à vérifier)_ |
| MediaPipe Face Landmarker (`face_landmarker.task`, outil de préparation, pas dans la page) | Google | https://ai.google.dev/edge/mediapipe/solutions/vision/face_landmarker | Apache 2.0 |

## Essais en direct (étape 3, 2026-12-05, carte L40S prêtée par Kyutai ; pas encore dans la page)

| Élément | Auteur | Source | Licence |
|---|---|---|---|
| Unmute (code) | Kyutai | https://github.com/kyutai-labs/unmute (commit c49982e) | MIT |
| Kyutai STT `stt-1b-en_fr-candle` (reconnaissance vocale) | Kyutai | https://huggingface.co/kyutai/stt-1b-en_fr-candle | CC BY 4.0 |
| Kyutai TTS `tts-1.6b-en_fr` (voix d'Unmute) | Kyutai | https://huggingface.co/kyutai/tts-1.6b-en_fr | CC BY 4.0 |
| Voix du visiteur dans les tests : `cml-tts/fr/10087_11650_000028-0002_enhanced.wav`, `vctk/p225_023.wav` | CML-TTS, VCTK, sélection Kyutai | https://huggingface.co/kyutai/tts-voices | CC BY 4.0 (les deux ; README du dépôt, lu le 2026-12-05) |
| Mistral Small 3.2 24B Instruct 2506 (GGUF Q5_K_M), LLM d'Unmute | Mistral AI ; conversion unsloth | https://huggingface.co/unsloth/Mistral-Small-3.2-24B-Instruct-2506-GGUF | Apache 2.0 |
| llama.cpp (serveur du LLM, image `server-cuda`) | ggml-org | https://github.com/ggml-org/llama.cpp | MIT |
| MoshiRAG (code) | Kyutai | https://github.com/kyutai-labs/moshi-rag | MIT / Apache 2.0 |
| MoshiRAG Moshika (poids) | Kyutai | https://huggingface.co/kyutai/moshika-rag-pytorch-bf16 | CC BY 4.0 |
| ARC4_Encoder_Llama (encodeur des références de MoshiRAG) | Kyutai | https://huggingface.co/kyutai/ARC4_Encoder_Llama | CC BY 4.0 |
| Tokenizer Llama 3.2 3B Instruct (fichiers du tokenizer seulement, copie unsloth ; tokenizer_config remis comme l'original) | Meta | https://huggingface.co/unsloth/Llama-3.2-3B-Instruct ; licence : https://github.com/meta-llama/llama-models/blob/main/models/llama3_2/LICENSE | Llama 3.2 Community License — **Built with Llama** |
| Qwen3-4B-Instruct-2507 (GGUF Q8_0), LLM de recherche de MoshiRAG | Qwen (Alibaba) ; conversion unsloth | https://huggingface.co/unsloth/Qwen3-4B-Instruct-2507-GGUF | Apache 2.0 |

# CREDITS

Every element used in the demo: author, source, licence. The page's About panel links here.

## 3D models

| Element | Author | Source | Licence | Checks |
|---|---|---|---|---|
| Reliquary Bust (`3D/reliquary_bust.glb`) | The Hunt Museum | https://sketchfab.com/3d-models/reliquary-bust-68d977cec19c423e869fa911f5ca1a2f | CC0 1.0 | Licence read in the file (2026-12-02); no NoAI (checked by Zoé, 2026-12-02) |
| Capella de Santa Fe de Montfred, Talavera (Segarra), Catalonia (`site/decor/montfred.glb`): **modified** (cut around the apse, rescaled, retextured into a single atlas, compressed; see outils/decor/) | medieval.cat · Patrimoni 3D (Jaume Feliu Montgé) | https://sketchfab.com/3d-models/capella-de-santa-fe-de-montfred-69e2d2d1d15f493cb1c75b748a51774d ; https://medieval.cat/capella-de-santa-fe-de-montfred/ | CC BY 4.0 | Licence and tags read through the Sketchfab API (2026-12-03): no NoAI tag, no clause about AI in the description |

## Libraries

| Library | Source | Licence |
|---|---|---|
| three.js 0.170.0 (from the jsDelivr CDN), including OrbitControls and the meshopt decoder | https://github.com/mrdoob/three.js | MIT |

## Texts

| Text | Source | Licence |
|---|---|---|
| Record of object HCM 006 | Hunt Museum | "PD" stated on the record |

## Images

| Image | Author | Source | Licence |
|---|---|---|---|
| Polychrome portrait (`essais/etape0/portrait_polychrome.png`): hypothetical reconstruction | render of the scan, modified by Qwen-Image-Edit-2511 | this project | — |
| Face projected onto the bust (`site/projection/portrait.jpg`): hypothetical polychromy | render of the scan, repainted by Qwen-Image-Edit-2511 guided by the scan's depth and edge maps | this project | — |
| Face mask (`site/projection/masque_visage.png`) | drawn from the face landmarks found by MediaPipe on the render of the scan | this project | — |
| Bust thumbnail and mock-up scene backgrounds (`essais/ui/vignette_buste.jpg`, `essais/ui/scene_*.png`) | screenshots of the page (CC0 scan, CC BY 4.0 chapel, reconstructed face) | this project | — |

## Fonts (interface trials; the page uses Pirata One and Cormorant Garamond)

Files copied from the Google Fonts repository (github.com/google/fonts, ofl/ folder), licence read in each OFL file on 2026-12-06. Full licence text: `site/fonts/OFL_*.txt`.

| Font | Authors | Licence |
|---|---|---|
| Pirata One | Rodrigo Fuenzalida, Nicolas Massi | SIL OFL 1.1 |
| UnifrakturMaguntia | j. 'mach' wust, Peter Wiegel (reserved name: UnifrakturMaguntia) | SIL OFL 1.1 |
| Grenze Gotisch | The Grenze Gotisch Project Authors (Omnibus-Type) | SIL OFL 1.1 |
| Cormorant Garamond | The Cormorant Project Authors (Christian Thalmann) | SIL OFL 1.1 |
| EB Garamond | The EB Garamond Project Authors (Georg Duffner, Octavio Pardo) | SIL OFL 1.1 |
| Alegreya | The Alegreya Project Authors (Huerta Tipográfica) | SIL OFL 1.1 |

## AI models, voices and painting images

| Model | Author | Source | Licence |
|---|---|---|---|
| AURA-1.3B (weights) | Kyutai | https://huggingface.co/kyutai/AURA-1.3B | CC BY-NC 4.0 |
| AURA (code) | Kyutai, on a Snap Inc. base (TalkVerse), Wan2.2 | https://github.com/kyutai-labs/aura | Snap Inc. Non-Commercial License |
| Pocket TTS (code) | Kyutai | https://github.com/kyutai-labs/pocket-tts | MIT |
| Pocket TTS (weights) | Kyutai | https://huggingface.co/kyutai/pocket-tts | CC BY 4.0 |
| Voice: `cml-tts/fr/1406_1028_000009-0003_enhanced.wav` (speaker 1406) | CML-TTS dataset, selection and cleaning by Kyutai | https://huggingface.co/kyutai/tts-voices ; https://openslr.org/146/ | CC BY 4.0 (repository README, read on 2026-12-03) |
| Voice of the portrait of Charles VII: `cml-tts/fr/4193_3103_000004-0001_enhanced.wav` (speaker 4193) | CML-TTS dataset, selection and cleaning by Kyutai | https://huggingface.co/kyutai/tts-voices | CC BY 4.0 (same README) |
| Image of the portrait of Charles VII by Jean Fouquet (Louvre, INV 9106): `site/tableaux/charles7/tableau.jpg` (reduced) and the face videos derived from it | Wikimedia Commons, KarlVII.jpg (source Gallerix.ru) | https://commons.wikimedia.org/wiki/File:KarlVII.jpg | Public Domain Mark 1.0, PD-Art (faithful reproduction of a public-domain work; EU directive 2019/790 art. 14); read on 2026-12-07; publication confirmed by Zoé on 2026-12-08 |
| Voice of the portrait of an African man (Mostaert; archived, not on the page): `cml-tts/fr/9834_9697_000150-0003_enhanced.wav` (speaker 9834) | CML-TTS dataset, selection and cleaning by Kyutai | https://huggingface.co/kyutai/tts-voices | CC BY 4.0 |
| Voice of the portrait of a princess of the House of Este (Pisanello): `cml-tts/fr/12205_11650_000004-0002_enhanced.wav` (speaker 12205) | CML-TTS dataset, selection and cleaning by Kyutai | https://huggingface.co/kyutai/tts-voices | CC BY 4.0 |
| Voice of the Fayum man: `cml-tts/fr/4482_3103_000063-0001_enhanced.wav` (speaker 4482) | CML-TTS dataset, selection and cleaning by Kyutai | https://huggingface.co/kyutai/tts-voices | CC BY 4.0 |
| Voice of the Fayum woman: `cml-tts/fr/7591_6742_000149-0002_enhanced.wav` (speaker 7591) | CML-TTS dataset, selection and cleaning by Kyutai | https://huggingface.co/kyutai/tts-voices | CC BY 4.0 |
| English voices (British accent, 2026-12-08): `vctk/p227_023.wav` (bust), `vctk/p232_023.wav` (Mostaert), `vctk/p229_023.wav` (Pisanello), `vctk/p243_023.wav` (Fayum man), `vctk/p231_023.wav` (Fayum woman); Charles VII keeps his French voice | VCTK dataset (CSTR, University of Edinburgh), selection by Kyutai | https://huggingface.co/kyutai/tts-voices ; https://datashare.ed.ac.uk/handle/10283/3443 | CC BY 4.0 (repository README, read on 2026-12-05) |
| Image of the portrait of an African man by Jan Jansz Mostaert (Rijksmuseum, SK-A-4986; archived, not on the page): `site/tableaux/mostaert/tableau.jpg` (reduced) and the videos derived from it | Rijksmuseum, via Wikimedia Commons ("Portret van een Afrikaanse man (Christophle le More?) Rijksmuseum SK-A-4986.jpeg") | https://www.rijksmuseum.nl/en/collection/SK-A-4986 | Public domain (Public Domain Mark 1.0, Rijksmuseum); read on 2026-12-07 |
| Image of the portrait of a princess of the House of Este by Pisanello (Louvre, RF 766): `site/tableaux/pisanello/tableau.jpg` (reduced) and the videos derived from it | Wikimedia Commons, Pisanello 016.jpg (The Yorck Project, Directmedia) | https://commons.wikimedia.org/wiki/File:Pisanello_016.jpg | PD-Art (PD-old-auto-expired); read on 2026-12-07 |
| Image of the Fayum man (Brooklyn Museum, 40.386): site/tableaux/fayoum_homme, thumbnail, videos | Photo by Sailko, Wikimedia Commons | https://commons.wikimedia.org/wiki/File:Periodo_romano,_ritratto_maschile_per_mummia,_arte_adrianea,_120-130_dc_ca..JPG | CC BY-SA 3.0 (photo): credit "Sailko, CC BY-SA 3.0", derived image shared under the same licence; chosen by Zoé on 2026-12-07 |
| Image of the Fayum woman (Metropolitan Museum, 2013.438): site/tableaux/fayoum_femme, thumbnail, videos | Metropolitan Museum of Art, Open Access (DP310140), via Wikimedia Commons | https://commons.wikimedia.org/wiki/File:Panel_painting_of_a_woman_in_a_blue_mantle_MET_DP310140.jpg | CC0 |
| Qwen-Image-Edit-2511 (image model, used through ComfyUI to repaint the bust's face) | Qwen (Alibaba) | https://huggingface.co/Qwen/Qwen-Image-Edit-2511 | Apache 2.0 (model card, read on 2026-12-09) |
| Its GGUF Q4_K_M quantisation (`qwen-image-edit-2511-Q4_K_M.gguf`) | unsloth | https://huggingface.co/unsloth/Qwen-Image-Edit-2511-GGUF | Apache 2.0; local file identical to the published one (SHA-256 compared, 2026-12-09) |
| LoRA `Qwen-Image-Edit-2511-Lightning-4steps-V1.0-bf16.safetensors` (4-step generation) | LightX2V | https://huggingface.co/lightx2v/Qwen-Image-Edit-2511-Lightning | Apache 2.0; local file identical (SHA-256, 2026-12-09) |
| Text encoder `qwen_2.5_vl_7b_fp8_scaled.safetensors` and VAE `qwen_image_vae.safetensors` (ComfyUI repackaging of Qwen-Image) | Comfy-Org, from Qwen (Alibaba) | https://huggingface.co/Comfy-Org/Qwen-Image_ComfyUI | Apache 2.0; local files identical (SHA-256, 2026-12-09) |
| MediaPipe Face Landmarker (`face_landmarker.task`, preparation tool, not in the page) | Google | https://ai.google.dev/edge/mediapipe/solutions/vision/face_landmarker | Apache 2.0 |

## Live conversation (step 3, from 2026-12-05, L40S card lent by Kyutai)

| Element | Author | Source | Licence |
|---|---|---|---|
| Unmute (code) | Kyutai | https://github.com/kyutai-labs/unmute (commit c49982e) | MIT |
| Kyutai STT `stt-1b-en_fr-candle` (speech recognition) | Kyutai | https://huggingface.co/kyutai/stt-1b-en_fr-candle | CC BY 4.0 |
| Kyutai TTS `tts-1.6b-en_fr` (Unmute's voice) | Kyutai | https://huggingface.co/kyutai/tts-1.6b-en_fr | CC BY 4.0 |
| Visitor's voice in the tests: `cml-tts/fr/10087_11650_000028-0002_enhanced.wav`, `vctk/p225_023.wav` | CML-TTS, VCTK, selection by Kyutai | https://huggingface.co/kyutai/tts-voices | CC BY 4.0 (both; repository README, read on 2026-12-05) |
| Mistral Small 3.2 24B Instruct 2506 (GGUF Q5_K_M), Unmute's LLM | Mistral AI; conversion by unsloth | https://huggingface.co/unsloth/Mistral-Small-3.2-24B-Instruct-2506-GGUF | Apache 2.0 |
| llama.cpp (LLM server, `server-cuda` image) | ggml-org | https://github.com/ggml-org/llama.cpp | MIT |
| MoshiRAG (code; tried, not used in the page) | Kyutai | https://github.com/kyutai-labs/moshi-rag | MIT / Apache 2.0 |
| MoshiRAG Moshika (weights; tried, not used in the page) | Kyutai | https://huggingface.co/kyutai/moshika-rag-pytorch-bf16 | CC BY 4.0 |
| ARC4_Encoder_Llama (MoshiRAG's reference encoder; tried, not used in the page) | Kyutai | https://huggingface.co/kyutai/ARC4_Encoder_Llama | CC BY 4.0 |
| Llama 3.2 3B Instruct tokenizer (tokenizer files only, unsloth copy; tokenizer_config restored as in the original; for MoshiRAG) | Meta | https://huggingface.co/unsloth/Llama-3.2-3B-Instruct ; licence: https://github.com/meta-llama/llama-models/blob/main/models/llama3_2/LICENSE | Llama 3.2 Community License — **Built with Llama** |
| Qwen3-4B-Instruct-2507 (GGUF Q8_0), MoshiRAG's search LLM (tried, not used in the page) | Qwen (Alibaba); conversion by unsloth | https://huggingface.co/unsloth/Qwen3-4B-Instruct-2507-GGUF | Apache 2.0 |

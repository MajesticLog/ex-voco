# CREDITS — Ex-Voco, Tour Jean-sans-Peur version

Every element used in this version: author, source, licence. The page's "How it works" panel links here.
The Kyutai version (3D bust, live conversation) and its full credits are on the `main` branch.

## Painting images

All five are faithful photographic reproductions of public-domain paintings (PD-Art; EU directive 2019/790, art. 14:
a reproduction of a public-domain work of visual art is not protected unless it is itself original). Each file was
downloaded in full size from Wikimedia Commons on 2026-12-22 and checked against its published SHA-1. On the page:
`site/tableaux/<work>/tableau.jpg` (reduced to 1600 px high), the face videos derived from it, and the thumbnail
`site/images/vignette_<work>.jpg`.

| Work | Museum | Image source | Licence |
|---|---|---|---|
| Unknown painter, Southern Netherlands, *Portrait of John the Fearless, Duke of Burgundy*, 15th century | Royal Museum of Fine Arts Antwerp (KMSKA), inv. 540 | https://commons.wikimedia.org/wiki/File:John_the_Fearless_15th_century.jpg (photo source: lukasweb.be) | Public Domain Mark 1.0, PD-Art |
| Unknown painter, *Philip the Bold in profile*, c. 1500, copy after an early 15th-century original | Kunsthistorisches Museum Vienna, GG 4442 | https://commons.wikimedia.org/wiki/File:Anonymous_-_Herzog_Philipp_der_K%C3%BChne_(1342-1404)_von_Burgund_im_Profil_-_GG_4442_-_Kunsthistorisches_Museum.jpg | PD-Art on Commons; the KHM website restricts downloads to private use (see note) |
| After Rogier van der Weyden, *Portrait of Philip the Good*, c. 1520 | Gemäldegalerie, Berlin, 545A | https://commons.wikimedia.org/wiki/File:Rogier_van_der_Weyden_-_Portrait_of_Philip_the_Good_-_WGA25727.jpg (Web Gallery of Art) | PD-Art |
| Unknown painter, *Portrait of John the Fearless and Margaret of Bavaria*, 1550 (right half shown: Margaret) | Museum of Fine Arts Ghent (MSK), S-97 | https://commons.wikimedia.org/wiki/File:John_The_Fearless_and_Margaret_of_Bavaria.jpg (photo source: lukasweb.be) | PD-Art; "Public Domain" on the MSK record |
| Workshop of Rogier van der Weyden, *Portrait of Isabella of Portugal*, c. 1450 | J. Paul Getty Museum, Los Angeles, 78.PB.3 | https://commons.wikimedia.org/wiki/File:Rogier_van_der_Weyden_(workshop_of)_-_Portrait_of_Isabella_of_Portugal.jpg (Getty Open Content Program) | Getty Open Content, PD-Art |

Note on the Vienna image: Commons lists it as public domain; the Kunsthistorisches Museum asks for a reproduction
request before publication. Open question, noted in TODO.md.

## Texts

The answers (`contenu/reponses_tour.md`) are written for this project from the museum records and, for historical
context, French Wikipedia articles (facts only, rephrased). Sources for each work: `fiche/*.md`.

## AI models and voices

| Element | Author | Source | Licence |
|---|---|---|---|
| AURA-1.3B (weights), animates the faces from the voice | Kyutai | https://huggingface.co/kyutai/AURA-1.3B | CC BY-NC 4.0 (non-commercial) |
| AURA (code) | Kyutai, on a Snap Inc. base (TalkVerse), Wan2.2 | https://github.com/kyutai-labs/aura | Snap Inc. Non-Commercial License |
| Pocket TTS 4.0.1 (code), the voices of the recorded answers | Kyutai | https://github.com/kyutai-labs/pocket-tts | MIT |
| Pocket TTS (weights) | Kyutai | https://huggingface.co/kyutai/pocket-tts | CC BY 4.0 |
| Voice of John the Fearless (French and English): `cml-tts/fr/4193_3103_000004-0001_enhanced.wav` | CML-TTS dataset, selection and cleaning by Kyutai | https://huggingface.co/kyutai/tts-voices | CC BY 4.0 |
| Voices for the coming portraits: `cml-tts/fr/9834_9697_000150-0003`, `4482_3103_000063-0001`, `12205_11650_000004-0002`, `7591_6742_000149-0002` (French); `vctk/p232_023`, `p243_023`, `p229_023`, `p231_023` (English) | CML-TTS and VCTK (CSTR, University of Edinburgh), selection by Kyutai | https://huggingface.co/kyutai/tts-voices | CC BY 4.0 |
| MediaPipe Face Landmarker (preparation tool, not in the page) | Google | https://ai.google.dev/edge/mediapipe/solutions/vision/face_landmarker | Apache 2.0 |

## Fonts

Files from the Google Fonts repository (github.com/google/fonts, ofl/ folder). Full licence text: `site/fonts/OFL_*.txt`.

| Font | Authors | Licence |
|---|---|---|
| Pirata One | Rodrigo Fuenzalida, Nicolas Massi | SIL OFL 1.1 |
| Cormorant Garamond | The Cormorant Project Authors (Christian Thalmann) | SIL OFL 1.1 |

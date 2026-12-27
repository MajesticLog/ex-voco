# ex-voco — portraits that talk back (Tour Jean-sans-Peur version)

Portraits of John the Fearless and of people close to him speak, and visitors ask them questions to learn their
story. This branch is a free version proposed to the Tour Jean-sans-Peur, in Paris, the tower that John the Fearless
had built. It is a **proposal**, not an official project of the tower, nor of Kyutai.

**Try it:** <https://potiron-ex-voco-tour.static.hf.space>
([Hugging Face Space](https://huggingface.co/spaces/Potiron/ex-voco-tour); French by default, `?langue=en` for English)

The first version, with a 3D reliquary bust and a live spoken conversation, is on the
[`main` branch](https://github.com/MajesticLog/ex-voco/tree/main).

## What you see

- **The home page:** a carousel of five portraits. John the Fearless (Antwerp) answers; the four others are marked
  "Coming soon" and do not open yet: Margaret of Bavaria, his wife (Ghent); Philip the Bold, his father (Vienna);
  Philip the Good, his son (Berlin); Isabella of Portugal, his daughter-in-law (Los Angeles).
- **Three questions per portrait:** who it is, how it was made, what it wears. The answers are recorded, in French
  and in English. There is no live conversation in this version, and the page never asks for the microphone.
- **The face:** only the face moves. AURA animates a crop of the face, in sync with the voice, and the result is
  blended back into the whole painting.
- **What it says:** the painting speaks as an object, never as the person depicted. Facts come from sourced record
  sheets (`fiche/`); what is assumed is said as such, and so is what nobody knows.
- **How it works:** a short panel in three steps, with a note on AI and a link to the credits.

## What is generated, and by what

| Part | Model or tool |
|---|---|
| Talking face video, from one portrait and one audio file | [AURA](https://github.com/kyutai-labs/aura) (Kyutai), run locally |
| Voices | [Pocket TTS](https://github.com/kyutai-labs/pocket-tts) (Kyutai), voices from the CML-TTS and VCTK datasets (CC BY 4.0) |
| Answers (`contenu/reponses_tour.md`) | Drafted with Claude from the record sheets, to be reviewed by Zoé |

## Run it locally

The page is static: no build step, no server-side code.

```sh
git clone -b tour-jean-sans-peur https://github.com/MajesticLog/ex-voco.git
cd ex-voco
python -m http.server 8000
```

Then open <http://localhost:8000/site/>. More details: [`docs/TESTER.md`](docs/TESTER.md).

## Repository layout

| Path | Content |
|---|---|
| `site/` | The page, the paintings and the answer videos |
| `fiche/`, `contenu/reponses_tour.md` | Sourced record of each portrait, and the text of the answers |
| `outils/tableaux/` | Production: voice, animated face, blending into the painting, thumbnails |
| `outils/hebergement/` | Publishing to the Space, link preview image |
| `outils/tests/tester_tour.py` | Playwright test of this version |
| `docs/recap/` | Concept, choices, bugs and tests |
| `PLAN.md`, `PLAN_temps_reel.md`, `TODO.md` | Plans and task list |

`personnage/`, `3D/`, `outils/direct/`, `outils/decor/` and `outils/projection/` belong to the first version and are
not used by this page. The working notes and scripts are in French.

## Status (2026-12-27)

- Done: the page, John the Fearless (three answers in two languages), record sheets and draft answers for the four
  other portraits, link preview, publication on the Space.
- Next: review the texts, produce the four other portraits, print a QR code.
- Being explored: a model fast enough to animate the mouth live (`PLAN_temps_reel.md`; not tested yet).

## Credits and licences

See [`CREDITS.md`](CREDITS.md) for every image, model, voice and font.
AURA's weights are licensed CC BY-NC 4.0 and its code under a non-commercial licence: this version is non-commercial.

A personal project by Zoé Caudron: [lifeasaplant.com/ex-voco](https://lifeasaplant.com/ex-voco).

# Ex-Voco — the concept

*Summary as of 2026-12-27. A personal project by Zoé Caudron, not an official Kyutai demo.*

## Two versions

| | First version (`main` branch) | Tour Jean-sans-Peur version (this branch, since 2026-12-22) |
|---|---|---|
| Works | 3D reliquary bust and four paintings | Five portraits around John the Fearless; one answers today, four are coming |
| Answers | Recorded; the live conversation needs a GPU server, no longer reachable since late December 2026 | Recorded only: three questions per portrait, no microphone |
| Language | English by default | French by default |
| Online | [Space `ex-voco`](https://huggingface.co/spaces/Potiron/ex-voco) | [Space `ex-voco-tour`](https://huggingface.co/spaces/Potiron/ex-voco-tour) |
| Status | Finished showcase | A proposal; no partnership with the tower |

The tower version keeps the same principle (the work speaks as an object, facts are sourced, only the face moves)
and the same production tools (Pocket TTS, AURA, blending into the painting). "About" becomes "How it works", in
three steps, and Kyutai is credited in the credits and during the answers rather than on the home page.

**Everything below describes the first version.**

## The idea

A small online museum where old works of art speak. You walk up to a work, pick a recorded question or talk to it
out loud to learn its story. The work speaks **as an object** ("I am a portrait painted on an oak panel"), never in
the name of the person depicted. It separates what is established (the museum record) from what is assumed, and says
when nobody knows.

## What the demo showcases (Kyutai models)

- **AURA**: animates a face from an image and a voice alone.
- **Unmute**: spoken conversation that you can interrupt at any time (Kyutai speech-to-text, text-to-speech and
  turn-taking).
- **Pocket TTS**: the voices of the recorded answers.

Live answers are written by a language model that is not from Kyutai (Mistral Small 3.2): the demo highlights the
voice, interruption and the face, not the language model.

## The works

| Work | Treatment | Why this one |
|---|---|---|
| Reliquary bust of a tonsured cleric, wood, 15th c. (Hunt Museum, CC0 3D scan) | 3D: its painted face, reconstructed then animated by AURA, is projected onto the sculpture like a video projector would (projection mapping), inside a Romanesque chapel in 3D | A once-polychrome statue that "gets its face back" |
| Charles VII, by Jean Fouquet (Louvre) | 2D painting: only the face moves, blended back into the whole image | A famous frontal portrait |
| Princess of the House of Este, by Pisanello (Louvre) | Same; profile face, placed by hand | Shows that AURA also animates a profile |
| Fayum portrait of a man (Brooklyn Museum) | Same | Funerary portrait from Roman Egypt, anonymous sitter |
| Portrait of a woman in a blue mantle, Fayum (Metropolitan Museum of Art) | Same | Same |

Jan Mostaert's *Portrait of an African Man* (Rijksmuseum) was withdrawn on 2026-12-08 (see
`choices_and_reasons.md`); its files are kept in `archives/mostaert/`.

## The visitor's path

1. **Home page**: a carousel of works, the technique and models under each one, and one sentence that explains the
   research ("AURA animates a face from a voice alone; Unmute lets you talk out loud with a work and interrupt it at
   any time").
2. **In front of a work**: recorded questions first (4 for the bust, 2 per painting), then "or" and **Talk**. A
   recorded answer is an AURA video in sync with the voice, with the caption "Face animated by AURA, in sync with
   the voice".
3. **"Talk"**: the first press plays a short recorded "Hello!", then opens the live conversation through the
   microphone (with the link that carries the access key). A hint says you can interrupt the work. During live
   conversation, the face plays precomputed AURA animations while the work speaks (see why in
   `choices_and_reasons.md`).
4. **Without a key, when two conversations are already open, or when conversation is not possible**: a short
   message, and the recorded questions stay available.
5. **About**: an overlay over the work, with an arrow from each Kyutai model to what it does (AURA: the face,
   Pocket TTS: the mouth, Unmute: the **Talk** button), and a link to the credits (`CREDITS.md`).

The page is in English by default (`?langue=fr` for French). In English, each work uses its own English
instructions (`personnage/en/`), and the non-French works speak with a British accent; Charles VII keeps his French
voice.

## How it is built

- **Page**: HTML, CSS and JavaScript with no build tool; three.js for 3D (`site/index.html`, `site/direct.js`).
- **Precomputed content**: Pocket TTS voices and AURA videos produced in advance on a PC (RTX 5080), served as static
  files (`outils/chaine/produire.py`, `outils/tableaux/produire_visages.py`).
- **Live**: Unmute (Docker) and Mistral Small 3.2 (llama.cpp) on an NVIDIA L40S lent by Kyutai. A small Python relay
  converts audio between the page (raw PCM) and Unmute (Opus), picks the work's instructions and voice, checks the
  access key and allows at most two simultaneous conversations (`outils/direct/relais.py`). Two real conversations
  at once were checked on 2026-12-11 (both answered and could be interrupted).
- **Characters**: one set of instructions per work and per language, assembled from shared blocks and a sourced
  record sheet (`personnage/`, `personnage/en/`, `fiche/`).
- **Online**: Caddy on the machine (local only) and Tailscale Funnel for the public https address, with no open port.
  A static copy on a Hugging Face Space serves as a showcase.

## What is reconstructed or generated

- The bust's colours and painted face: a hypothetical reconstruction, generated by an image model outside Kyutai
  (Qwen-Image-Edit).
- The face movements: AURA, from still images; the real paintings do not move.
- What the works say live: generated by a language model from the record sheets; it may contain errors.
